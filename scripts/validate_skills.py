#!/usr/bin/env python3
"""Validate the repository's two Codex skills using only the Python standard library."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "opd-paper-reading": [
        "references/methodology.md",
        "references/experiment-analysis.md",
        "references/formulas-and-metrics.md",
        "references/report-template.md",
    ],
    "yinpin-paper-reading": [
        "references/audio-llm.md",
        "references/streaming-and-duplex.md",
        "references/metrics.md",
        "references/report-template.md",
    ],
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def validate_skill(name: str, references: list[str]) -> list[str]:
    skill_dir = ROOT / name
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        fail(f"missing {skill_file.relative_to(ROOT)}")

    text = skill_file.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(f"{name}/SKILL.md has no YAML frontmatter")

    closing = text.find("\n---\n", 4)
    if closing < 0:
        fail(f"{name}/SKILL.md has an unterminated YAML frontmatter")

    frontmatter = text[4:closing]
    name_match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", frontmatter)
    desc_match = re.search(r"(?m)^description:\s*.+$", frontmatter)
    if not name_match or name_match.group(1) != name:
        fail(f"{name}/SKILL.md frontmatter name does not match directory")
    if not desc_match:
        fail(f"{name}/SKILL.md is missing a description")

    if len(text) < 2500:
        fail(f"{name}/SKILL.md looks unexpectedly short")

    for relative in references:
        target = skill_dir / relative
        if not target.is_file():
            fail(f"missing reference {target.relative_to(ROOT)}")
        if target.stat().st_size < 300:
            fail(f"reference looks unexpectedly short: {target.relative_to(ROOT)}")

    return [str((skill_dir / item).relative_to(ROOT)) for item in references]


def main() -> int:
    checked = []
    for name, references in SKILLS.items():
        checked.append(f"{name}/SKILL.md")
        checked.extend(validate_skill(name, references))

    for relative in ("README.md", "install.sh", "install.ps1", "tests/test_skill_structure.py"):
        if not (ROOT / relative).is_file():
            fail(f"missing {relative}")

    print(f"PASS: validated {len(SKILLS)} skills and {len(checked)} skill files.")
    for item in checked:
        print(f"  - {item}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
