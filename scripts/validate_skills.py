#!/usr/bin/env python3
"""Validate the repository's two Codex skills using only the Python standard library.

Checks performed:
  * required repository files exist (README, LICENSE, installers, CI workflow);
  * each SKILL.md has well-formed YAML frontmatter with a matching kebab-case
    name, a bounded description that states when to use the skill, and a body of
    usable length;
  * every reference file linked from SKILL.md exists, and every file under
    references/ is actually linked (no orphan documents);
  * documentation contains no Windows absolute paths, which break other clones.
"""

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
        "references/literature-map.md",
    ],
    "yinpin-paper-reading": [
        "references/audio-llm.md",
        "references/streaming-and-duplex.md",
        "references/metrics.md",
        "references/report-template.md",
        "references/literature-map.md",
    ],
}

REQUIRED_ROOT_FILES = [
    "README.md",
    "LICENSE",
    ".gitignore",
    "install.sh",
    "install.ps1",
    "scripts/validate_skills.py",
    "scripts/fetch_paper.py",
    "scripts/render_report.py",
    "scripts/build_matrix.py",
    "tests/test_skill_structure.py",
    ".github/workflows/ci.yml",
]

MAX_DESCRIPTION = 1024
MIN_SKILL_CHARS = 2500
MIN_REFERENCE_BYTES = 300
# Capabilities the skill contract promises to the reader; a rename that drops
# them silently would change how the skill behaves.
REQUIRED_SKILL_SECTIONS = [
    "## Reading passes and pacing",
    "## Literature map and multi-paper comparison",
    "## Fetching the paper and its figures",
]
# Everything after this marker is the per-question reference index; it must
# list every reference file or the file is unreachable in practice.
INDEX_MARKER = "Load only"
REQUIRED_TEMPLATE_SECTIONS = ["Claim-evidence-verdict"]
WINDOWS_PATH = re.compile(r"[A-Za-z]:\\")
LINKED_REFERENCE = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def check_text_file(path: Path, min_bytes: int = 0) -> str:
    if not path.is_file():
        fail(f"missing {path.relative_to(ROOT)}")
    if path.stat().st_size < min_bytes:
        fail(f"{path.relative_to(ROOT)} looks unexpectedly short")
    raw = path.read_bytes()
    # PowerShell scripts are checked out with CRLF per .gitattributes.
    if b"\r\n" in raw and path.suffix.lower() != ".ps1":
        fail(f"{path.relative_to(ROOT)} uses CRLF line endings")
    if raw and not raw.endswith(b"\n"):
        fail(f"{path.relative_to(ROOT)} does not end with a newline")
    return raw.decode("utf-8")


def parse_frontmatter(name: str, text: str) -> str:
    if not text.startswith("---\n"):
        fail(f"{name}/SKILL.md has no YAML frontmatter")
    closing = text.find("\n---\n", 4)
    if closing < 0:
        fail(f"{name}/SKILL.md has an unterminated YAML frontmatter")
    frontmatter = text[4:closing]
    if "\t" in frontmatter:
        fail(f"{name}/SKILL.md frontmatter contains tabs")

    name_match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", frontmatter)
    if not name_match or name_match.group(1) != name:
        fail(f"{name}/SKILL.md frontmatter name does not match directory")

    desc_match = re.search(r"(?m)^description:\s*(.+)$", frontmatter)
    if not desc_match:
        fail(f"{name}/SKILL.md is missing a description")
    description = desc_match.group(1).strip()
    if len(description) > MAX_DESCRIPTION:
        fail(f"{name}/SKILL.md description exceeds {MAX_DESCRIPTION} characters")
    if "Use when" not in description:
        fail(f"{name}/SKILL.md description does not state when to use the skill")

    return text[closing + len("\n---\n"):]


def validate_skill(name: str, declared: list[str]) -> list[str]:
    skill_dir = ROOT / name
    skill_text = check_text_file(skill_dir / "SKILL.md", MIN_SKILL_CHARS)
    body = parse_frontmatter(name, skill_text)
    if len(body.strip()) < 1200:
        fail(f"{name}/SKILL.md body is too short to be useful")

    linked = LINKED_REFERENCE.findall(skill_text)
    if not linked:
        fail(f"{name}/SKILL.md links no reference files")

    for section in REQUIRED_SKILL_SECTIONS:
        if section not in skill_text:
            fail(f"{name}/SKILL.md is missing the section {section!r}")

    template = skill_dir / "references" / "report-template.md"
    template_text = check_text_file(template, MIN_REFERENCE_BYTES)
    for section in REQUIRED_TEMPLATE_SECTIONS:
        if section.lower() not in template_text.lower():
            fail(f"{name}/references/report-template.md is missing {section!r}")

    for relative in declared:
        check_text_file(skill_dir / relative, MIN_REFERENCE_BYTES)
        if Path(relative).name not in linked:
            fail(f"{name}/SKILL.md does not link {relative}")

    # The closing "load only ..." index is what an agent consults to pick a
    # reference; a file that exists but is absent there is effectively hidden.
    if INDEX_MARKER not in skill_text:
        fail(f"{name}/SKILL.md has no {INDEX_MARKER!r} index")
    index_text = skill_text.split(INDEX_MARKER, 1)[1]
    indexed = set(LINKED_REFERENCE.findall(index_text))
    unindexed = sorted({Path(item).name for item in declared} - indexed)
    if unindexed:
        fail(f"{name}/SKILL.md index is missing: {', '.join(unindexed)}")

    missing = [item for item in linked if not (skill_dir / "references" / item).is_file()]
    if missing:
        fail(f"{name}/SKILL.md links missing references: {', '.join(sorted(set(missing)))}")

    on_disk = {
        path.name for path in (skill_dir / "references").glob("*.md")
    }
    orphans = sorted(on_disk - set(linked))
    if orphans:
        fail(f"{name}/references contains unlinked files: {', '.join(orphans)}")

    return [str((skill_dir / item).relative_to(ROOT)) for item in declared]


def check_docs_for_windows_paths() -> None:
    patterns = ["*.md", "install.sh", "install.ps1"]
    offenders = []
    for pattern in patterns:
        for path in ROOT.rglob(pattern):
            if "scripts" in path.parts or "tests" in path.parts:
                continue
            if path.is_file() and WINDOWS_PATH.search(path.read_text(encoding="utf-8", errors="replace")):
                offenders.append(str(path.relative_to(ROOT)))
    if offenders:
        fail("Windows absolute paths found in: " + ", ".join(sorted(offenders)))


def main() -> int:
    for relative in REQUIRED_ROOT_FILES:
        check_text_file(ROOT / relative)

    readme = check_text_file(ROOT / "README.md")
    for needle in ("opd-paper-reading", "yinpin-paper-reading",
                   "npx skills add", "validate_skills.py", "LICENSE",
                   "fetch_paper.py", "render_report.py", "build_matrix.py"):
        if needle not in readme:
            fail(f"README.md does not mention {needle!r}")

    checked = []
    for name, references in SKILLS.items():
        checked.append(f"{name}/SKILL.md")
        checked.extend(validate_skill(name, references))

    check_docs_for_windows_paths()

    print(f"PASS: validated {len(SKILLS)} skills and {len(checked)} skill files.")
    for item in checked:
        print(f"  - {item}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
