#!/usr/bin/env python3
"""Render a Markdown paper-reading report as a standalone interactive HTML page.

Standard library only. The output is a single file with inline CSS and JS:
a sidebar table of contents, collapsible sections, and a filter box. No CDN,
no external fonts, no network access at open time.

Examples:
    python scripts/render_report.py report.md -o report.html
    python scripts/render_report.py report.md -o report.html --title "OPD paper note" --flat
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^(#{1,4})\s+(.*)$")
FENCE = re.compile(r"^(```|~~~)(.*)$")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
TABLE_DIVIDER = re.compile(r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?\s*$")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD = re.compile(r"\*\*([^*]+)\*\*")
ITALIC = re.compile(r"(?<!\*)\*([^*\n]+)\*(?!\*)")
CODE = re.compile(r"`([^`]+)`")


def slugify(text: str, index: int) -> str:
    ascii_part = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return f"sec-{index}-{ascii_part}" if ascii_part else f"sec-{index}"


def inline(text: str) -> str:
    """Escape then apply inline Markdown; code spans are protected first."""
    placeholders: list[str] = []

    def keep(match: re.Match[str]) -> str:
        placeholders.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00{len(placeholders) - 1}\x00"

    text = CODE.sub(keep, text)
    text = html.escape(text)
    text = LINK.sub(lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = ITALIC.sub(r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: placeholders[int(m.group(1))], text)


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end > 0:
            return text[end + 5:]
    return text


def split_row(line: str) -> list[str]:
    """Split a table row on unescaped pipes, honouring ``\\|`` inside cells.

    build_matrix.py escapes pipes in cell text, so a naive split would shift
    every following column into the wrong position.
    """
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]

    cells: list[str] = []
    current: list[str] = []
    i = 0
    while i < len(body):
        char = body[i]
        if char == "\\" and i + 1 < len(body) and body[i + 1] == "|":
            current.append("|")
            i += 2
            continue
        if char == "|":
            cells.append("".join(current).strip())
            current = []
            i += 1
            continue
        current.append(char)
        i += 1
    cells.append("".join(current).strip())
    return cells


def render_blocks(lines: list[str]) -> tuple[str, list[tuple[int, str, str]]]:
    """Return (html body, [(level, text, anchor)])."""
    out: list[str] = []
    headings: list[tuple[int, str, str]] = []
    index = 0
    paragraph: list[str] = []
    list_items: list[str] = []
    in_list = False
    i = 0

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            out.append(f"<p>{inline(' '.join(paragraph))}</p>")
            paragraph = []

    def flush_list() -> None:
        nonlocal list_items, in_list
        if in_list:
            items = "".join(f"<li>{inline(item)}</li>" for item in list_items)
            out.append(f"<ul>{items}</ul>")
            list_items = []
            in_list = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        fence = FENCE.match(stripped)
        if fence:
            flush_paragraph()
            flush_list()
            marker = fence.group(1)
            language = fence.group(2).strip()
            body: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(marker):
                body.append(lines[i])
                i += 1
            code = html.escape("\n".join(body))
            out.append(f'<pre><code class="lang-{html.escape(language)}">{code}</code></pre>')
            i += 1
            continue

        heading = HEADING.match(stripped)
        if heading:
            flush_paragraph()
            flush_list()
            level = len(heading.group(1))
            text = heading.group(2).strip()
            index += 1
            anchor = slugify(text, index)
            headings.append((level, text, anchor))
            out.append(f'<h{level} id="{anchor}">{inline(text)}</h{level}>')
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and TABLE_DIVIDER.match(lines[i + 1]):
            flush_paragraph()
            flush_list()
            header = split_row(stripped)
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            head = "".join(f"<th>{inline(cell)}</th>" for cell in header)
            body_html = "".join(
                "<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>"
                for row in rows
            )
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body_html}</tbody></table>")
            continue

        if LIST_ITEM.match(line):
            flush_paragraph()
            in_list = True
            list_items.append(LIST_ITEM.match(line).group(1))
            i += 1
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            flush_list()
            quoted: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quoted.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote>{inline(' '.join(quoted))}</blockquote>")
            continue

        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            flush_paragraph()
            flush_list()
            out.append("<hr>")
            i += 1
            continue

        if not stripped:
            flush_paragraph()
            flush_list()
            i += 1
            continue

        paragraph.append(stripped)
        i += 1

    flush_paragraph()
    flush_list()
    return "\n".join(out), headings


def wrap_sections(body: str) -> str:
    """Wrap each <h2>..next-<h2> range in a collapsible <details>."""
    pattern = re.compile(r'(<h2 id="[^"]+">.*?</h2>)(.*?)(?=<h2 |\Z)', re.S)
    if not pattern.search(body):
        return body

    def wrap(match: re.Match[str]) -> str:
        heading, rest = match.group(1), match.group(2)
        title = re.sub(r"<[^>]+>", "", heading)
        return f'<details open><summary>{html.escape(title)}</summary>{heading}{rest}</details>'

    return pattern.sub(wrap, body)


def build_toc(headings: list[tuple[int, str, str]]) -> str:
    items = []
    for level, text, anchor in headings:
        if level > 3:
            continue
        items.append(
            f'<li class="lvl-{level}"><a href="#{anchor}">{html.escape(text)}</a></li>'
        )
    return "\n".join(items)


STYLE = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { margin: 0; font: 16px/1.65 -apple-system, BlinkMacSystemFont, "Segoe UI",
       "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif; }
#layout { display: grid; grid-template-columns: 300px 1fr; min-height: 100vh; }
#sidebar { border-right: 1px solid #d8dee4; padding: 20px 16px; position: sticky; top: 0;
           height: 100vh; overflow: auto; }
#sidebar h1 { font-size: 15px; margin: 0 0 10px; text-transform: uppercase; letter-spacing: .06em; opacity: .7; }
#filter { width: 100%; padding: 7px 9px; margin-bottom: 14px; border: 1px solid #c7d0d8;
          border-radius: 6px; font: inherit; font-size: 14px; }
#toc { list-style: none; margin: 0; padding: 0; font-size: 14px; }
#toc li { margin: 3px 0; }
#toc .lvl-1 { font-weight: 600; margin-top: 10px; }
#toc .lvl-2 { padding-left: 12px; }
#toc .lvl-3 { padding-left: 26px; opacity: .8; }
#toc a { text-decoration: none; color: inherit; }
#toc a:hover, #toc a.active { text-decoration: underline; }
main { padding: 32px 44px 80px; max-width: 1000px; }
h1, h2, h3, h4 { line-height: 1.3; margin: 1.5em 0 .55em; }
h1 { font-size: 1.9em; }
h2 { font-size: 1.45em; }
details { border: 1px solid #dde3ea; border-radius: 8px; padding: 4px 16px 12px; margin: 18px 0; }
details > summary { cursor: pointer; font-weight: 600; padding: 8px 0; }
details[open] > summary { border-bottom: 1px solid #e6ecf2; margin-bottom: 10px; }
table { border-collapse: collapse; width: 100%; margin: 14px 0; font-size: 14px; }
th, td { border: 1px solid #d8dee4; padding: 6px 9px; text-align: left; vertical-align: top; }
th { background: #f3f6f9; }
pre { background: #0f1720; color: #e6edf3; padding: 14px; border-radius: 8px; overflow: auto; font-size: 13px; }
code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: .92em; }
p > code, li > code, td > code { background: #eef2f6; padding: 1px 5px; border-radius: 4px; }
blockquote { border-left: 3px solid #9db4c8; margin: 12px 0; padding: 2px 14px; opacity: .85; }
hr { border: none; border-top: 1px solid #dde3ea; margin: 22px 0; }
.hidden { display: none !important; }
@media (max-width: 900px) {
  #layout { grid-template-columns: 1fr; }
  #sidebar { position: static; height: auto; border-right: none; border-bottom: 1px solid #d8dee4; }
  main { padding: 20px; }
}
@media print {
  #sidebar { display: none; }
  details { border: none; padding: 0; }
  details > summary { display: none; }
}
"""

SCRIPT = """
(function () {
  var filter = document.getElementById('filter');
  var toc = document.getElementById('toc');
  if (!filter || !toc) return;
  filter.addEventListener('input', function () {
    var q = filter.value.trim().toLowerCase();
    Array.prototype.forEach.call(toc.querySelectorAll('li'), function (li) {
      var hit = !q || li.textContent.toLowerCase().indexOf(q) !== -1;
      li.classList.toggle('hidden', !hit);
    });
    Array.prototype.forEach.call(document.querySelectorAll('main details'), function (box) {
      var title = box.querySelector('summary');
      var text = (title ? title.textContent : '').toLowerCase();
      var bodyHit = !q || text.indexOf(q) !== -1 || box.textContent.toLowerCase().indexOf(q) !== -1;
      box.classList.toggle('hidden', !bodyHit);
      if (q && bodyHit) { box.open = true; }
    });
  });
  filter.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') { filter.value = ''; filter.dispatchEvent(new Event('input')); }
  });
  var links = Array.prototype.slice.call(toc.querySelectorAll('a'));
  var sections = links.map(function (a) {
    return document.getElementById(a.getAttribute('href').slice(1));
  });
  window.addEventListener('scroll', function () {
    var active = 0;
    sections.forEach(function (section, index) {
      if (section && section.getBoundingClientRect().top < 120) { active = index; }
    });
    links.forEach(function (a, index) { a.classList.toggle('active', index === active); });
  }, { passive: true });
})();
"""


CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")


def detect_language(markdown: str) -> str:
    """Pick the document language for the html lang attribute."""
    sample = strip_frontmatter(markdown)[:4000]
    return "zh" if CJK.search(sample) else "en"


def render(markdown: str, title: str, collapsible: bool = True, lang: str | None = None) -> str:
    body, headings = render_blocks(strip_frontmatter(markdown).splitlines())
    if collapsible:
        body = wrap_sections(body)
    toc = build_toc(headings)
    document_title = html.escape(title)
    language = lang or detect_language(markdown)
    sidebar_label = "筛选章节" if language == "zh" else "Filter sections"
    return f"""<!DOCTYPE html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{document_title}</title>
<style>{STYLE}</style>
</head>
<body>
<div id="layout">
<nav id="sidebar">
<h1>{document_title}</h1>
<input id="filter" type="search" placeholder="{sidebar_label}" autocomplete="off">
<ul id="toc">
{toc}
</ul>
</nav>
<main>
{body}
</main>
</div>
<script>{SCRIPT}</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render a Markdown report as interactive HTML.")
    parser.add_argument("source", help="Markdown file to render")
    parser.add_argument("-o", "--out", help="output HTML path (default: source with .html suffix)")
    parser.add_argument("--title", help="page title (default: first heading or file stem)")
    parser.add_argument("--flat", action="store_true", help="disable collapsible sections")
    parser.add_argument("--lang", help="html lang attribute (default: detected from content)")
    args = parser.parse_args(argv)

    source = Path(args.source)
    if not source.is_file():
        print(f"error: no such file: {source}", file=sys.stderr)
        return 2

    markdown = source.read_text(encoding="utf-8-sig")
    title = args.title
    if not title:
        for line in strip_frontmatter(markdown).splitlines():
            heading = HEADING.match(line.strip())
            if heading:
                title = heading.group(2).strip()
                break
    title = title or source.stem

    out = Path(args.out) if args.out else source.with_suffix(".html")
    out.write_text(render(markdown, title, collapsible=not args.flat, lang=args.lang), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
