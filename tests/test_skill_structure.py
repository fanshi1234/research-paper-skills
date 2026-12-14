"""Structural regression tests for the two paper-reading skills."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "opd-paper-reading": [
        "methodology.md",
        "experiment-analysis.md",
        "formulas-and-metrics.md",
        "report-template.md",
        "literature-map.md",
    ],
    "yinpin-paper-reading": [
        "audio-llm.md",
        "streaming-and-duplex.md",
        "metrics.md",
        "report-template.md",
        "literature-map.md",
    ],
}

LINKED_REFERENCE = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")
WINDOWS_PATH = re.compile(r"[A-Za-z]:\\")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class SkillStructureTests(unittest.TestCase):
    def test_skill_entrypoints_and_metadata(self):
        for skill_name in SKILLS:
            with self.subTest(skill=skill_name):
                path = ROOT / skill_name / "SKILL.md"
                self.assertTrue(path.is_file())
                text = read(path)
                self.assertTrue(text.startswith("---\n"))
                end = text.find("\n---\n", 4)
                self.assertGreater(end, 0)
                frontmatter = text[4:end]

                match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", frontmatter)
                self.assertIsNotNone(match)
                self.assertEqual(match.group(1), skill_name)

                desc = re.search(r"(?m)^description:\s*(.+)$", frontmatter)
                self.assertIsNotNone(desc)
                self.assertIn("Use when", desc.group(1))
                self.assertLessEqual(len(desc.group(1)), 1024)

                self.assertGreater(len(text), 2500)
                self.assertGreater(len(text[end + 5:].strip()), 1200)

    def test_all_references_exist_and_are_nonempty(self):
        for skill_name, references in SKILLS.items():
            for reference in references:
                with self.subTest(skill=skill_name, reference=reference):
                    path = ROOT / skill_name / "references" / reference
                    self.assertTrue(path.is_file())
                    self.assertGreater(path.stat().st_size, 300)

    def test_references_are_linked_in_both_directions(self):
        for skill_name, references in SKILLS.items():
            with self.subTest(skill=skill_name):
                skill_dir = ROOT / skill_name
                text = read(skill_dir / "SKILL.md")
                linked = LINKED_REFERENCE.findall(text)
                self.assertTrue(linked, "SKILL.md links no references")

                for reference in references:
                    self.assertIn(reference, linked)
                for linked_name in set(linked):
                    self.assertTrue(
                        (skill_dir / "references" / linked_name).is_file(),
                        f"SKILL.md links a missing reference: {linked_name}",
                    )

                on_disk = {path.name for path in (skill_dir / "references").glob("*.md")}
                self.assertEqual(on_disk, set(linked), "reference files and links disagree")

    def test_readme_documents_both_skills_and_installation(self):
        readme = read(ROOT / "README.md")
        for needle in (
            "opd-paper-reading",
            "yinpin-paper-reading",
            "npx skills add",
            "validate_skills.py",
            "LICENSE",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, readme)

    def test_skills_keep_reading_passes_and_verdict_sections(self):
        for skill_name in SKILLS:
            with self.subTest(skill=skill_name):
                skill_text = read(ROOT / skill_name / "SKILL.md")
                self.assertIn("## Reading passes and pacing", skill_text)
                self.assertIn("## Literature map and multi-paper comparison", skill_text)
                self.assertIn("## Fetching the paper and its figures", skill_text)
                template = read(ROOT / skill_name / "references" / "report-template.md")
                self.assertIn("Claim-evidence-verdict", template)

    def test_reference_index_lists_every_reference(self):
        """The closing 'Load only ...' index is the operational entry point."""
        for skill_name in SKILLS:
            with self.subTest(skill=skill_name):
                skill_dir = ROOT / skill_name
                text = read(skill_dir / "SKILL.md")
                self.assertIn("Load only", text)
                index_text = text.split("Load only", 1)[1]
                indexed = set(LINKED_REFERENCE.findall(index_text))
                on_disk = {p.name for p in (skill_dir / "references").glob("*.md")}
                self.assertEqual(on_disk, indexed, "index does not list every reference")

    def test_installer_files_exist(self):
        for relative in (
            "install.sh",
            "install.ps1",
            "LICENSE",
            ".gitattributes",
            ".github/workflows/ci.yml",
        ):
            with self.subTest(file=relative):
                self.assertTrue((ROOT / relative).is_file())

    def test_docs_have_no_windows_absolute_paths(self):
        for path in ROOT.rglob("*.md"):
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(WINDOWS_PATH.search(read(path)))

    def test_text_files_use_lf_and_end_with_newline(self):
        targets = list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.py")) + [ROOT / "install.sh"]
        for path in targets:
            with self.subTest(file=str(path.relative_to(ROOT))):
                raw = path.read_bytes()
                self.assertNotIn(b"\r\n", raw)
                self.assertTrue(raw.endswith(b"\n"))


if __name__ == "__main__":
    unittest.main()
