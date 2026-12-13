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
    ],
    "yinpin-paper-reading": [
        "audio-llm.md",
        "streaming-and-duplex.md",
        "metrics.md",
        "report-template.md",
    ],
}


class SkillStructureTests(unittest.TestCase):
    def test_skill_entrypoints_and_metadata(self):
        for skill_name in SKILLS:
            with self.subTest(skill=skill_name):
                path = ROOT / skill_name / "SKILL.md"
                self.assertTrue(path.is_file())
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                end = text.find("\n---\n", 4)
                self.assertGreater(end, 0)
                frontmatter = text[4:end]
                match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", frontmatter)
                self.assertIsNotNone(match)
                self.assertEqual(match.group(1), skill_name)
                self.assertRegex(frontmatter, r"(?m)^description:\s*.+$")
                self.assertGreater(len(text), 2500)

    def test_all_references_exist_and_are_nonempty(self):
        for skill_name, references in SKILLS.items():
            for reference in references:
                with self.subTest(skill=skill_name, reference=reference):
                    path = ROOT / skill_name / "references" / reference
                    self.assertTrue(path.is_file())
                    self.assertGreater(path.stat().st_size, 300)

    def test_readme_documents_both_skills_and_installation(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("opd-paper-reading", readme)
        self.assertIn("yinpin-paper-reading", readme)
        self.assertIn("npx skills add", readme)

    def test_installer_files_exist(self):
        self.assertTrue((ROOT / "install.sh").is_file())
        self.assertTrue((ROOT / "install.ps1").is_file())


if __name__ == "__main__":
    unittest.main()
