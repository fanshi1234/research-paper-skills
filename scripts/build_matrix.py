#!/usr/bin/env python3
"""Turn a JSON paper list into a Markdown literature map and comparison matrix.

Standard library only. Missing fields are printed as "not specified" rather than
invented, which matches the skills' evidence policy.

Input (JSON object or bare list):
    {
      "topic": "long-form reasoning distillation",
      "papers": [
        {"title": "...", "year": 2025, "venue": "ICLR", "url": "...",
         "family": "on-policy distillation", "method": "...", "supervision": "token-level KL",
         "backbone": "Qwen3-8B", "key_result": "+4.2 pp GSM8K", "caveat": "...",
         "relevance": "closest baseline"}
      ]
    }

Usage:
    python scripts/build_matrix.py papers.json -o matrix.md
    python scripts/build_matrix.py papers.json --format json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

NOT_SPECIFIED = "not specified"
COLUMNS = [
    ("title", "Paper"),
    ("year", "Year"),
    ("venue", "Venue"),
    ("family", "Family"),
    ("method", "Mechanism"),
    ("supervision", "Supervision"),
    ("backbone", "Backbone / data"),
    ("key_result", "Key result"),
    ("caveat", "Caveat"),
    ("relevance", "Relevance to me"),
]


def load_papers(path: Path) -> tuple[str, list[dict]]:
    # utf-8-sig tolerates the BOM that Windows editors add to JSON files.
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, list):
        return "literature map", data
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object or list of papers")
    topic = str(data.get("topic") or "literature map")
    papers = data.get("papers")
    if not isinstance(papers, list):
        raise ValueError('expected a "papers" list')
    return topic, papers


def cell(value) -> str:
    if value is None or value == "":
        return NOT_SPECIFIED
    text = str(value).replace("|", "\\|").replace("\n", " ")
    return text.strip() or NOT_SPECIFIED


def sort_key(paper: dict) -> tuple[int, str]:
    year = paper.get("year")
    try:
        year_value = int(str(year)[:4])
    except (TypeError, ValueError):
        year_value = 9999
    return year_value, str(paper.get("title") or "").lower()


def table(papers: list[dict], fields: list[tuple[str, str]]) -> list[str]:
    header = "| " + " | ".join(label for _, label in fields) + " |"
    divider = "|" + "|".join("---" for _ in fields) + "|"
    rows = [
        "| " + " | ".join(cell(paper.get(key)) for key, _ in fields) + " |"
        for paper in papers
    ]
    return [header, divider, *rows]


def build(topic: str, papers: list[dict]) -> str:
    ordered = sorted(papers, key=sort_key)
    years = sorted({str(p.get("year")) for p in ordered if p.get("year")})
    lines = [
        f"# Literature map: {topic}",
        "",
        f"- papers: {len(ordered)}",
        f"- years: {years[0]}–{years[-1]}" if len(years) > 1 else f"- year: {years[0] if years else NOT_SPECIFIED}",
        "",
        "## Comparison matrix",
        "",
        *table(ordered, COLUMNS),
        "",
    ]

    families: dict[str, list[dict]] = {}
    for paper in ordered:
        families.setdefault(str(paper.get("family") or NOT_SPECIFIED), []).append(paper)
    if len(families) > 1:
        lines.append("## Grouped by family")
        lines.append("")
        for family in sorted(families):
            lines.append(f"### {family}")
            lines.append("")
            lines.extend(table(families[family], [COLUMNS[0], COLUMNS[5], COLUMNS[8], COLUMNS[9]]))
            lines.append("")

    missing = [paper for paper in ordered if any(
        cell(paper.get(key)) == NOT_SPECIFIED
        for key in ("method", "supervision", "key_result")
    )]
    if missing:
        lines.append("## Fields still missing")
        lines.append("")
        for paper in missing:
            gaps = [
                key for key in ("method", "supervision", "backbone", "key_result", "caveat")
                if cell(paper.get(key)) == NOT_SPECIFIED
            ]
            lines.append(f"- {cell(paper.get('title'))}: {', '.join(gaps)}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a literature map from a JSON paper list.")
    parser.add_argument("source", help="JSON file with papers")
    parser.add_argument("-o", "--out", help="output path (default: stdout)")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args(argv)

    source = Path(args.source)
    if not source.is_file():
        print(f"error: no such file: {source}", file=sys.stderr)
        return 2
    try:
        topic, papers = load_papers(source)
    except (json.JSONDecodeError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if args.format == "json":
        payload = json.dumps(
            {"topic": topic, "papers": sorted(papers, key=sort_key)},
            indent=2, ensure_ascii=False,
        ) + "\n"
    else:
        payload = build(topic, papers)

    if args.out:
        Path(args.out).write_text(payload, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
