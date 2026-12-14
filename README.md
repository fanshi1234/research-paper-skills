# Research Paper Skills

Two focused, reusable Codex skills for rigorous paper reading in the user's research areas:

- **opd-paper-reading** — on-policy distillation, SFT-to-OPD trajectories, mathematical reasoning distillation, readiness signals, and experiment interpretation.
- **yinpin-paper-reading** — audio-language models, candidate-conditioned native LM readout, streaming inference, duplex interaction, and low-latency evaluation.

The skills share a source-first reading discipline but keep their technical workflows and evaluation criteria separate.

## Install

Install both skills globally for Codex with the Skills CLI:

~~~bash
npx skills add fanshi1234/research-paper-skills --global --agent codex --skill '*' --yes --copy
~~~

Install only one:

~~~bash
npx skills add fanshi1234/research-paper-skills --global --agent codex --skill opd-paper-reading --yes --copy
npx skills add fanshi1234/research-paper-skills --global --agent codex --skill yinpin-paper-reading --yes --copy
~~~

If you manage skills manually, copy either skill directory into your Codex skills directory, normally $CODEX_HOME/skills/ (or ~/.codex/skills/ when CODEX_HOME is not set). Keep the directory name and SKILL.md filename unchanged.

For convenience the repository also ships `install.sh` (bash) and `install.ps1` (PowerShell). They run the same CLI command and fail loudly when `npx` is missing.

The two skill directories are self-contained, but the helper scripts are not copied by `npx skills add`. Clone the repository (or copy `scripts/`) when you want `fetch_paper.py`, `render_report.py`, and `build_matrix.py` available next to the installed skills.

### Other agents

SKILL.md is a portable format; the same two directories work for other harnesses that read a skills folder, for example `~/.agents/skills/` or `~/.claude/skills/`:

~~~bash
cp -r opd-paper-reading yinpin-paper-reading ~/.agents/skills/
~~~

## Use

Examples:

- “Read this OPD paper carefully. Explain its objective, KL direction, sampling policy, and what evidence supports its claims.”
- “Compare this SFT-then-OPD method with plain OPD and identify whether the reported gain is a genuine distillation gain or recovery from a weak starting checkpoint.”
- “Read this audio-language paper and map its architecture to candidate-conditioned native LM readout.”
- “Explain how this paper handles streaming audio, chunk causality, KV cache reuse, and end-to-end latency.”
- “Prepare a paper-reading note with equations, figure walkthroughs, baseline fairness, reproducibility gaps, and follow-up experiments.”

A user may ask for a short explanation, a full section-by-section reading, a comparison across papers, or a reproducibility-focused review. The skills adapt the depth to the request.

## Repository layout

~~~text
research-paper-skills/
├── README.md
├── LICENSE
├── .gitattributes
├── .gitignore
├── .github/
│   └── workflows/
│       └── ci.yml
├── opd-paper-reading/
│   ├── SKILL.md
│   └── references/
│       ├── methodology.md
│       ├── experiment-analysis.md
│       ├── formulas-and-metrics.md
│       ├── literature-map.md
│       └── report-template.md
├── yinpin-paper-reading/
│   ├── SKILL.md
│   └── references/
│       ├── audio-llm.md
│       ├── streaming-and-duplex.md
│       ├── metrics.md
│       ├── literature-map.md
│       └── report-template.md
├── scripts/
│   ├── validate_skills.py
│   ├── fetch_paper.py
│   ├── render_report.py
│   └── build_matrix.py
├── install.sh
├── install.ps1
└── tests/
    ├── test_skill_structure.py
    └── test_scripts.py
~~~

## Reading principles

1. **Paper first.** Treat the supplied paper as the primary source. Do not silently fill gaps with assumptions.
2. **Separate evidence from interpretation.** Distinguish author claims, reported measurements, your analysis, and external context.
3. **Trace every important claim.** Use section, equation, figure, table, appendix, or page references whenever available.
4. **Explain the mechanism, not just the abstract.** Reconstruct inputs, intermediate representations, objectives, training, inference, and decision points.
5. **Check experimental fairness.** Inspect data splits, baselines, compute, tuning budgets, seeds, metrics, and statistical uncertainty.
6. **Do not invent results or citations.** Mark unavailable details as “not specified” and state what evidence would be needed.
7. **Make critique constructive.** Tie each concern to a concrete missing control, alternative explanation, or experiment.

## Domain coverage

### OPD

The OPD skill focuses on the distinction between supervised fine-tuning and on-policy distillation; teacher/student policies; rollout generation; token- and sequence-level objectives; KL direction; sampling and candidate selection; optimization dynamics; checkpoint readiness; collapse, EOS, truncation, and answer extraction; and the validity of claimed gains.

It can analyze SFT-to-OPD trajectories and distinguish genuine OPD improvement from recovery effects, initialization effects, generation collapse, or evaluation artifacts. Project-specific values such as seeds or OPD budgets are treated as context, not universal defaults.

### Yinpin / audio decision research

The Yinpin skill focuses on audio-language model architectures and real-time decision systems, especially candidate-conditioned native LM readout: candidate-conditioned context, a frozen native LM head, last-position candidate logits, and a candidate-set decision without autoregressive answer generation.

It also covers streaming and chunk-causal audio, ASR text alignment, KV-cache behavior, duplex decision states, candidate-order and label-mapping controls, cross-backbone validation, calibration, and latency. It distinguishes offline evaluation from true streaming or real-time evidence.

## Tools

Three standard-library scripts support the skills. None of them need network access at read time.

| Script | Purpose |
| --- | --- |
| `scripts/fetch_paper.py` | Fetch an arXiv paper (metadata + PDF) or any direct PDF URL; render pages to PNG when a rasterizer is available (`--plan` shows paths without touching the network) |
| `scripts/render_report.py` | Turn a Markdown reading note into one standalone HTML page with a table of contents, collapsible sections, and a filter box |
| `scripts/build_matrix.py` | Turn a JSON paper list into a literature map and comparison matrix, grouped by family, with missing fields marked `not specified` |

~~~bash
python3 scripts/fetch_paper.py 2402.01234 --out papers --images --pages 1-4
python3 scripts/fetch_paper.py --url https://aclanthology.org/2024.findings-acl.441.pdf
python3 scripts/build_matrix.py papers.json -o matrix.md
python3 scripts/render_report.py matrix.md -o matrix.html
~~~

Page rendering needs `pdftoppm` (poppler), `mutool`, ghostscript, or ImageMagick. Without one, `fetch_paper.py` keeps the PDF and exits with code 4, naming what to install.

Commands are written with `python3`, which is what the scripts' shebangs use. On Windows the executable is usually `python` or `py -3`.

## Validation

Run the structural checks with Python 3.10+ (no third-party packages):

~~~bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
~~~

The validator checks frontmatter, naming, description bounds, reference link integrity in both directions, required repository files, and line ending hygiene. The tests mirror a subset of those checks as a regression suite.

GitHub Actions runs both commands on Linux, macOS, and Windows for Python 3.10 and 3.12 on every push to `main` and every pull request; see `.github/workflows/ci.yml`.

These checks validate structure, not scholarship. They do not establish the scientific correctness of any paper interpretation.

## Design references

The repository uses the conventional SKILL.md plus on-demand references structure. Its source-first bilingual paper-reading workflow was informed by public paper-reading skill examples, including [Bilingual-Paper-Reading-Skill](https://github.com/manyue001/Bilingual-Paper-Reading-Skill). Its separation of task-specific skills and reusable references is also consistent with the modular approach used by [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills). This repository is an original, domain-specific implementation; it does not copy those projects' skill text.

## Scope and licensing

This repository is released under the MIT License. See [LICENSE](LICENSE).

The skills describe how to read papers, not what those papers conclude. Interpretations produced with them remain the responsibility of whoever uses them.

