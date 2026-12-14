#!/usr/bin/env python3
"""Fetch an arXiv paper's metadata, PDF, and (optionally) page images.

Standard library only. Page rendering needs an external rasterizer
(pdftoppm, mutool, ghostscript, or ImageMagick) or the optional PyMuPDF
module; when none is available the PDF is still kept and the script says
what to install.

Examples:
    python3 scripts/fetch_paper.py 2402.01234 --out papers
    python3 scripts/fetch_paper.py https://arxiv.org/abs/2402.01234 --out papers --images --pages 1-3
    python3 scripts/fetch_paper.py 2402.01234 --plan
    python3 scripts/fetch_paper.py --url https://aclanthology.org/2024.findings-acl.441.pdf --out papers
    python3 scripts/fetch_paper.py --url https://example.org/paper.pdf --name zhang2026 --plan

Exit codes: 0 success, 2 usage error, 3 network or parse failure,
4 PDF kept but page rendering unavailable.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree

USER_AGENT = "research-paper-skills/1.0 (+https://github.com/fanshi1234/research-paper-skills)"
ARXIV_API = "http://export.arxiv.org/api/query?id_list={ids}"
ARXIV_ABS = "https://arxiv.org/abs/{arxiv_id}"
ARXIV_PDF = "https://arxiv.org/pdf/{arxiv_id}"
ATOM = "{http://www.w3.org/2005/Atom}"

ID_PATTERNS = [
    re.compile(r"arxiv\.org/(?:abs|pdf)/(?P<id>[0-9]{4}\.[0-9]{4,5})(?:v(?P<v>[0-9]+))?"),
    re.compile(r"^arXiv:\s*(?P<id>[0-9]{4}\.[0-9]{4,5})(?:v(?P<v>[0-9]+))?$", re.I),
    re.compile(r"^v?(?P<id>[0-9]{4}\.[0-9]{4,5})(?:v(?P<v>[0-9]+))?$"),
]

RASTERIZERS = (
    ("pdftoppm", ["-r", "{dpi}", "-f", "{first}", "-l", "{last}", "-png", "{pdf}", "{stem}"]),
    ("mutool", ["draw", "-r", "{dpi}", "-o", "{stem}-%d.png", "{pdf}", "{first}-{last}"]),
    ("gswin64c", ["-sDEVICE=png16m", "-r{dpi}", "-dFirstPage={first}", "-dLastPage={last}",
                  "-o", "{stem}-%d.png", "{pdf}"]),
    ("gs", ["-sDEVICE=png16m", "-r{dpi}", "-dFirstPage={first}", "-dLastPage={last}",
            "-o", "{stem}-%d.png", "{pdf}"]),
    ("magick", ["-density", "{dpi}", "{pdf}[{first}-{last}]", "{stem}-%d.png"]),
)


def normalize_arxiv_id(value: str) -> str:
    """Return a bare arXiv identifier from an id, abs/pdf URL, or arXiv: prefix."""
    text = value.strip()
    for pattern in ID_PATTERNS:
        match = pattern.search(text)
        if match:
            base = match.group("id")
            version = match.group("v")
            return f"{base}v{version}" if version else base
    raise ValueError(f"not an arXiv identifier or URL: {value!r}")


def parse_pages(spec: str) -> list[int]:
    """Parse '1-3,5' into [1, 2, 3, 5]."""
    pages: list[int] = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            first, last = chunk.split("-", 1)
            start, end = int(first), int(last)
            if start < 1 or end < start:
                raise ValueError(f"bad page range: {chunk!r}")
            pages.extend(range(start, end + 1))
        else:
            page = int(chunk)
            if page < 1:
                raise ValueError(f"bad page number: {chunk!r}")
            pages.append(page)
    return sorted(set(pages))


def http_get(url: str, timeout: float, binary: bool = False):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read()
    return payload if binary else payload.decode("utf-8", errors="replace")


def fetch_metadata(arxiv_id: str, timeout: float) -> dict:
    xml_text = http_get(ARXIV_API.format(ids=arxiv_id), timeout)
    root = ElementTree.fromstring(xml_text)
    entry = root.find(f"{ATOM}entry")
    if entry is None:
        raise ValueError("arXiv API returned no entry")
    title = " ".join((entry.findtext(f"{ATOM}title") or "").split())
    abstract = " ".join((entry.findtext(f"{ATOM}summary") or "").split())
    authors = [a.findtext(f"{ATOM}name") or "" for a in entry.findall(f"{ATOM}author")]
    published = entry.findtext(f"{ATOM}published") or ""
    return {
        "arxiv_id": arxiv_id,
        "title": title,
        "authors": authors,
        "published": published,
        "abstract": abstract,
        "abs_url": ARXIV_ABS.format(arxiv_id=arxiv_id),
        "pdf_url": ARXIV_PDF.format(arxiv_id=arxiv_id),
    }


def find_rasterizer() -> tuple[str, list[str]] | None:
    for name, template in RASTERIZERS:
        path = shutil.which(name)
        if path:
            return name, template
    return None


def rasterize(pdf: Path, out_dir: Path, pages: Iterable[int], dpi: int = 150) -> list[Path]:
    """Render pages to PNG; raises RuntimeError when no rasterizer is usable."""
    page_list = list(pages) or [1]
    stem = out_dir / pdf.stem
    found = find_rasterizer()
    if found is None:
        raise RuntimeError(
            "no PDF rasterizer found; install poppler-utils (pdftoppm), mutool, "
            "ghostscript, or ImageMagick, or read the PDF in a viewer"
        )
    name, template = found
    first, last = page_list[0], page_list[-1]
    command = [
        shutil.which(name) or name,
        *[part.format(dpi=dpi, first=first, last=last, pdf=str(pdf), stem=str(stem))
          for part in template],
    ]
    subprocess.run(command, check=True, capture_output=True)
    return sorted(out_dir.glob(f"{pdf.stem}-*.png"))


def build_plan(arxiv_id: str, out_dir: Path, images: bool, pages: list[int]) -> dict:
    # arXiv ids contain a dot ("2402.01234"), so Path.with_suffix would mangle
    # them into "2402.pdf"; build the names explicitly.
    plan = {
        "arxiv_id": arxiv_id,
        "metadata": str(out_dir / f"{arxiv_id}.json"),
        "pdf": str(out_dir / f"{arxiv_id}.pdf"),
        "images": [str(out_dir / f"{arxiv_id}-{page}.png") for page in pages] if images else [],
        "rasterizer": find_rasterizer()[0] if find_rasterizer() else None,
    }
    return plan


def slug_from_url(url: str) -> str:
    """Derive a safe filename stem from a PDF URL."""
    name = url.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1]
    name = re.sub(r"\.pdf$", "", name, flags=re.I)
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")
    return name or "paper"


def _maybe_render(pdf_path: Path, out_dir: Path, pages: list[int], args) -> int:
    """Render pages when asked; return the process exit code."""
    if not args.images:
        return 0
    try:
        rendered = rasterize(pdf_path, out_dir, pages, dpi=args.dpi)
    except (RuntimeError, subprocess.CalledProcessError) as error:
        print(f"warning: {error}", file=sys.stderr)
        print(f"kept the PDF at {pdf_path}; render pages manually if needed", file=sys.stderr)
        return 4
    for image in rendered:
        print(f"image: {image}")
    if not rendered:
        print("warning: rasterizer produced no images", file=sys.stderr)
        return 4
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch a paper PDF, arXiv metadata, and optional page images."
    )
    parser.add_argument("paper", nargs="?", help="arXiv id, abs URL, or pdf URL")
    parser.add_argument("--url", help="direct PDF URL (ACL Anthology, ISCA Archive, publisher)")
    parser.add_argument("--name", help="filename stem for --url (default: derived from the URL)")
    parser.add_argument("--out", default="papers", help="output directory (default: papers)")
    parser.add_argument("--images", action="store_true", help="also render PDF pages to PNG")
    parser.add_argument("--pages", default="1", help="page range for --images, e.g. 1-3,5")
    parser.add_argument("--dpi", type=int, default=150, help="render DPI (default: 150)")
    parser.add_argument("--timeout", type=float, default=30.0, help="network timeout in seconds")
    parser.add_argument("--plan", action="store_true", help="print the planned files and exit")
    parser.add_argument("--force", action="store_true", help="overwrite existing files")
    args = parser.parse_args(argv)

    if not args.paper and not args.url:
        parser.error("give an arXiv identifier/URL, or --url for a direct PDF")

    try:
        pages = parse_pages(args.pages)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    out_dir = Path(args.out)

    # --- direct PDF mode (non-arXiv venues: ACL Anthology, ISCA, publishers) ---
    if args.url:
        stem = args.name or slug_from_url(args.url)
        stem = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-") or "paper"
        pdf_path = out_dir / f"{stem}.pdf"
        plan = {
            "source_url": args.url,
            "pdf": str(pdf_path),
            "images": [str(out_dir / f"{stem}-{page}.png") for page in pages] if args.images else [],
            "rasterizer": find_rasterizer()[0] if find_rasterizer() else None,
        }
        if args.plan:
            print(json.dumps(plan, indent=2, ensure_ascii=False))
            return 0
        out_dir.mkdir(parents=True, exist_ok=True)
        if pdf_path.exists() and not args.force:
            print(f"pdf: {pdf_path} (kept, use --force to re-download)")
        else:
            try:
                pdf_bytes = http_get(args.url, args.timeout, binary=True)
            except OSError as error:
                print(f"error: could not download PDF: {error}", file=sys.stderr)
                return 3
            if not pdf_bytes.startswith(b"%PDF"):
                print("error: response is not a PDF (check the URL and redirects)", file=sys.stderr)
                return 3
            pdf_path.write_bytes(pdf_bytes)
            print(f"pdf: {pdf_path} ({len(pdf_bytes)} bytes)")
        return _maybe_render(pdf_path, out_dir, pages, args)

    try:
        arxiv_id = normalize_arxiv_id(args.paper)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        print("hint: for a non-arXiv PDF use --url <direct pdf link>", file=sys.stderr)
        return 2

    plan = build_plan(arxiv_id, out_dir, args.images, pages)
    if args.plan:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)
    meta_path = Path(plan["metadata"])
    pdf_path = Path(plan["pdf"])
    pdf_url = ARXIV_PDF.format(arxiv_id=arxiv_id)

    # Metadata is a convenience, not a dependency: with a cached PDF the script
    # still works offline (for example to re-render pages).
    if args.force or not meta_path.exists():
        try:
            metadata = fetch_metadata(arxiv_id, args.timeout)
        except (OSError, ValueError, ElementTree.ParseError) as error:
            if not pdf_path.exists():
                print(f"error: could not fetch metadata for {arxiv_id}: {error}", file=sys.stderr)
                return 3
            print(f"warning: metadata unavailable ({error}); using the cached PDF", file=sys.stderr)
        else:
            meta_path.write_text(
                json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            print(f"metadata: {meta_path}")
    else:
        print(f"metadata: {meta_path} (kept, use --force to refresh)")

    if pdf_path.exists() and not args.force:
        print(f"pdf: {pdf_path} (kept, use --force to re-download)")
    else:
        try:
            pdf_bytes = http_get(pdf_url, args.timeout, binary=True)
        except OSError as error:
            print(f"error: could not download PDF: {error}", file=sys.stderr)
            return 3
        pdf_path.write_bytes(pdf_bytes)
        print(f"pdf: {pdf_path} ({len(pdf_bytes)} bytes)")

    return _maybe_render(pdf_path, out_dir, pages, args)


if __name__ == "__main__":
    sys.exit(main())
