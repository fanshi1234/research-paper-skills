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
├── opd-paper-reading/
│   ├── SKILL.md
│   └── references/
│       ├── methodology.md
│       ├── experiment-analysis.md
│       ├── formulas-and-metrics.md
│       └── report-template.md
├── yinpin-paper-reading/
│   ├── SKILL.md
│   └── references/
│       ├── audio-llm.md
│       ├── streaming-and-duplex.md
│       ├── metrics.md
│       └── report-template.md
├── scripts/
│   └── validate_skills.py
├── install.sh
├── install.ps1
└── tests/
    └── test_skill_structure.py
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

## Validation

Run the lightweight structural checks with Python 3.10+:

~~~bash
python scripts/validate_skills.py
python -m unittest discover -s tests -v
~~~

These checks validate skill metadata, required references, and repository structure. They do not establish the scientific correctness of any paper interpretation.

## Design references

The repository uses the conventional SKILL.md plus on-demand references structure. Its source-first bilingual paper-reading workflow was informed by public paper-reading skill examples, including [Bilingual-Paper-Reading-Skill](https://github.com/manyue001/Bilingual-Paper-Reading-Skill). Its separation of task-specific skills and reusable references is also consistent with the modular approach used by [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills). This repository is an original, domain-specific implementation; it does not copy those projects' skill text.

## Scope and licensing

No license is included at this stage. The repository is public; reuse permissions should not be inferred from public visibility alone.
