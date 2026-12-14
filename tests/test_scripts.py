"""Unit tests for the helper scripts (no network, no third-party packages)."""

from pathlib import Path
import importlib.util
import io
import json
import re
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, module)
    spec.loader.exec_module(module)
    return module


fetch_paper = load("fetch_paper")
render_report = load("render_report")
build_matrix = load("build_matrix")


class FetchPaperTests(unittest.TestCase):
    def test_normalizes_ids_and_urls(self):
        cases = {
            "2402.01234": "2402.01234",
            "2402.01234v3": "2402.01234v3",
            "arXiv:2402.01234": "2402.01234",
            "https://arxiv.org/abs/2402.01234": "2402.01234",
            "https://arxiv.org/pdf/2402.01234v2": "2402.01234v2",
            "arxiv.org/abs/2402.01234v1": "2402.01234v1",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(fetch_paper.normalize_arxiv_id(raw), expected)

    def test_rejects_non_arxiv_input(self):
        with self.assertRaises(ValueError):
            fetch_paper.normalize_arxiv_id("https://example.com/paper.pdf")

    def test_parses_page_specs(self):
        self.assertEqual(fetch_paper.parse_pages("1"), [1])
        self.assertEqual(fetch_paper.parse_pages("1-3"), [1, 2, 3])
        self.assertEqual(fetch_paper.parse_pages("1-3,5,2"), [1, 2, 3, 5])
        with self.assertRaises(ValueError):
            fetch_paper.parse_pages("3-1")

    def test_plan_mode_prints_paths_without_network(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = fetch_paper.main(["--plan", "2402.01234", "--out", "papers", "--images", "--pages", "1-2"])
        self.assertEqual(code, 0)
        plan = json.loads(buffer.getvalue())
        self.assertEqual(plan["arxiv_id"], "2402.01234")
        self.assertTrue(plan["pdf"].endswith("2402.01234.pdf"))
        self.assertEqual(len(plan["images"]), 2)

    def test_direct_pdf_url_mode(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = fetch_paper.main([
                "--url", "https://aclanthology.org/2024.findings-acl.441.pdf",
                "--out", "papers", "--plan",
            ])
        self.assertEqual(code, 0)
        plan = json.loads(buffer.getvalue())
        self.assertEqual(plan["pdf"], str(Path("papers") / "2024.findings-acl.441.pdf"))
        self.assertEqual(plan["source_url"], "https://aclanthology.org/2024.findings-acl.441.pdf")

    def test_direct_pdf_url_strips_query_and_uses_name(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            fetch_paper.main([
                "--url", "https://www.isca-archive.org/interspeech_2026/lin26c_interspeech.pdf?download=1",
                "--out", "papers", "--plan",
            ])
        self.assertTrue(json.loads(buffer.getvalue())["pdf"].endswith("lin26c_interspeech.pdf"))

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            fetch_paper.main([
                "--url", "https://example.org/raw", "--name", "zhang2026", "--out", "papers", "--plan",
            ])
        self.assertTrue(json.loads(buffer.getvalue())["pdf"].endswith("zhang2026.pdf"))

    def test_direct_pdf_mode_requires_pdf_magic(self):
        import tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(fetch_paper, "http_get", return_value=b"<html>not a pdf</html>"):
                buffer_err = io.StringIO()
                with redirect_stdout(io.StringIO()), redirect_stderr(buffer_err):
                    code = fetch_paper.main([
                        "--url", "https://example.org/landing-page", "--out", tmp,
                    ])
            self.assertEqual(code, 3)
            self.assertIn("not a PDF", buffer_err.getvalue())

    def test_rasterizer_detection_is_explicit(self):
        found = fetch_paper.find_rasterizer()
        self.assertTrue(found is None or isinstance(found, tuple))

    def test_rasterize_reports_missing_renderer(self):
        original = fetch_paper.find_rasterizer
        fetch_paper.find_rasterizer = lambda: None
        try:
            with self.assertRaises(RuntimeError):
                fetch_paper.rasterize(Path("sample.pdf"), Path("."), [1])
        finally:
            fetch_paper.find_rasterizer = original

    def test_offline_rerender_does_not_need_network(self):
        """With a cached PDF, --images must not fail because the API is down."""
        import tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "2402.01234.pdf").write_bytes(b"%PDF-1.4 fake")
            # Pin the rasterizer lookup: GitHub's Windows runner ships
            # ImageMagick, so "no renderer installed" is not portable.
            with mock.patch.object(fetch_paper, "fetch_metadata", side_effect=OSError("offline")), \
                    mock.patch.object(fetch_paper, "find_rasterizer", return_value=None):
                buffer_err = io.StringIO()
                with redirect_stdout(io.StringIO()), redirect_stderr(buffer_err):
                    code = fetch_paper.main(
                        ["2402.01234", "--out", str(directory), "--images", "--pages", "1"]
                    )
            self.assertEqual(code, 4, buffer_err.getvalue())
            self.assertIn("no PDF rasterizer", buffer_err.getvalue())


class RenderReportTests(unittest.TestCase):
    SAMPLE = """# Title

Intro paragraph with `code` and **bold**.

## Section one

| a | b |
|---|---|
| 1 | 2 |

```python
print("<script>")
```

## Section two

- item one
- item two

> quoted line
"""

    def test_renders_toc_details_and_table(self):
        html = render_report.render(self.SAMPLE, "Demo")
        self.assertIn('id="toc"', html)
        self.assertIn("<details open>", html)
        self.assertIn("<summary>Section one</summary>", html)
        self.assertIn("<table>", html)
        self.assertIn("<li>item one</li>", html)
        self.assertIn("<blockquote>", html)

    def test_escapes_raw_html_and_keeps_scripts_inline(self):
        html = render_report.render(self.SAMPLE, "Demo")
        self.assertNotIn("<script>print(", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotRegex(html, r'<script\s+src=')
        self.assertNotRegex(html, r'<link\s+[^>]*href=')
        self.assertNotIn("http://", html.replace("https://arxiv.org", ""))

    def test_flat_mode_skips_details(self):
        html = render_report.render(self.SAMPLE, "Demo", collapsible=False)
        self.assertNotIn("<details", html)
        self.assertIn("<h2", html)

    def test_language_is_detected_from_content(self):
        self.assertEqual(render_report.detect_language("# 中文报告\n\n内容\n"), "zh")
        self.assertEqual(render_report.detect_language("# English report\n\ncontent\n"), "en")
        html = render_report.render("# 中文\n\n内容\n", "t")
        self.assertIn('<html lang="zh">', html)
        html_en = render_report.render("# English\n\ncontent\n", "t")
        self.assertIn('<html lang="en">', html_en)
        self.assertIn("Filter sections", html_en)

    def test_titles_with_chinese_get_stable_anchors(self):
        html = render_report.render("# 中文标题\n\n## 方法概述\n\n文本\n", "中医")
        anchors = re.findall(r'<h2 id="([^"]+)"', html)
        self.assertEqual(len(anchors), 1)
        self.assertTrue(anchors[0].startswith("sec-"))


class BuildMatrixTests(unittest.TestCase):
    PAPERS = [
        {
            "title": "Older paper",
            "year": 2024,
            "venue": "ICLR",
            "family": "on-policy distillation",
            "method": "student rollouts",
            "supervision": "reverse KL",
            "key_result": "+2.0 pp",
        },
        {
            "title": "Newer | paper",
            "year": 2025,
            "family": "classifier head",
            "method": "MLP head",
        },
    ]

    def test_matrix_sorts_and_escapes(self):
        text = build_matrix.build("demo topic", self.PAPERS)
        self.assertIn("# Literature map: demo topic", text)
        self.assertLess(text.index("Older paper"), text.index("Newer"))
        self.assertIn("Newer \\| paper", text)
        self.assertIn("| Papers |", text) if "| Papers |" in text else self.assertIn("| Paper |", text)

    def test_missing_fields_are_marked_not_invented(self):
        text = build_matrix.build("demo topic", self.PAPERS)
        self.assertIn("not specified", text)
        self.assertIn("## Fields still missing", text)

    def test_families_are_grouped(self):
        text = build_matrix.build("demo topic", self.PAPERS)
        self.assertIn("## Grouped by family", text)
        self.assertIn("### on-policy distillation", text)
        self.assertIn("### classifier head", text)

    def test_escaped_pipes_do_not_shift_table_columns(self):
        """build_matrix escapes '|' as '\\|'; the renderer must not split on it."""
        papers = [{"title": "Paper | with pipe", "year": 2025, "family": "fam", "method": "m"}]
        markdown = build_matrix.build("topic", papers)
        html, _ = render_report.render_blocks(markdown.splitlines())
        rows = re.findall(r"<tr>(.*?)</tr>", html, re.S)
        self.assertGreaterEqual(len(rows), 2)
        header = re.findall(r"<t[dh]>(.*?)</t[dh]>", rows[0], re.S)
        body = re.findall(r"<t[dh]>(.*?)</t[dh]>", rows[1], re.S)
        self.assertEqual(len(body), len(header), "column count changed by an escaped pipe")
        self.assertEqual(body[0], "Paper | with pipe")

    def test_split_row_handles_escapes_and_edges(self):
        self.assertEqual(render_report.split_row("| a | b |"), ["a", "b"])
        self.assertEqual(render_report.split_row("| a \\| b | c |"), ["a | b", "c"])
        self.assertEqual(render_report.split_row("a | b"), ["a", "b"])
        self.assertEqual(render_report.split_row("| only |"), ["only"])

    def test_loads_object_and_list(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "papers.json"
            path.write_text(json.dumps({"topic": "t", "papers": self.PAPERS}), encoding="utf-8")
            topic, papers = build_matrix.load_papers(path)
            self.assertEqual(topic, "t")
            self.assertEqual(len(papers), 2)

            path.write_text(json.dumps(self.PAPERS), encoding="utf-8")
            topic, papers = build_matrix.load_papers(path)
            self.assertEqual(topic, "literature map")
            self.assertEqual(len(papers), 2)


if __name__ == "__main__":
    unittest.main()
