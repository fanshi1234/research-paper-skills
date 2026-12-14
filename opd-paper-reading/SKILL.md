---
name: opd-paper-reading
description: "Read, explain, compare, and critically analyze research papers on on-policy distillation (OPD), knowledge distillation for reasoning models, SFT-to-OPD pipelines, teacher-student policy learning, rollout-based training, optimization dynamics, checkpoint readiness, and mathematical reasoning benchmarks. Use when the user supplies or names an OPD/distillation paper, asks for a detailed paper walkthrough or equation explanation, compares SFT and OPD methods, evaluates claimed distillation gains, or wants reproducibility and follow-up experiment analysis."
---

# OPD Paper Reading

## Mission

Turn an OPD-related paper into a faithful, technically useful understanding of:

- the exact research question and claimed contribution;
- what the teacher and student do during data generation and optimization;
- the distribution being distilled and the objective actually minimized;
- why the method should work, and what evidence supports that explanation;
- whether the experiments isolate OPD improvement from initialization, SFT recovery, data, compute, or evaluation effects;
- what can be reproduced and what remains underspecified.

This is a paper-reading and research-analysis skill. Do not modify a research repository, launch training, change checkpoints, or submit experiments unless the user separately asks for those actions.

## Source and evidence policy

1. Treat the supplied PDF or paper URL as the primary source. Read the full paper, including appendices and supplementary material when available.
2. Record the exact title, author list, venue or preprint status, year, version, and source URL. Do not infer a venue from an arXiv identifier.
3. For each important claim, preserve a locator: section, equation, figure, table, appendix, or PDF page.
4. Separate four evidence classes:
   - **Paper fact:** explicitly stated or measured in the paper.
   - **Author interpretation:** the authors' explanation of a result.
   - **Independent analysis:** a reasoned interpretation of the reported evidence.
   - **External context:** information retrieved from official code, documentation, or other papers.
5. Use external search when the user requests literature context, when the paper relies on an unexplained method, or when a material fact cannot be resolved from the paper. Label it as external context and cite it.
6. Never invent equations, hyperparameters, benchmark scores, confidence intervals, citations, implementation details, or claims of code availability. Use “not specified” when evidence is absent.
7. If the PDF extraction loses equation layout, symbols, or table structure, inspect the rendered page before interpreting it.

## Fetching the paper and its figures

When the user gives only an arXiv id, a title, or a link, acquire the source before reading it:

~~~bash
python3 scripts/fetch_paper.py 2402.01234 --out papers            # metadata + PDF
python3 scripts/fetch_paper.py 2402.01234 --out papers --images --pages 1-4
python3 scripts/fetch_paper.py 2402.01234 --plan                  # show planned paths first
python3 scripts/fetch_paper.py --url https://aclanthology.org/2024.findings-acl.441.pdf
~~~

These scripts live in the repository root under `scripts/`. A skills-only install copies just the skill directory, so run them from a checkout of this repository (or copy `scripts/` next to your skills) before relying on them.

arXiv mode writes `papers/<id>.json` (title, authors, abstract, abs/pdf URLs) and `papers/<id>.pdf`. ACL Anthology, ISCA Archive, and publisher PDFs work through `--url <direct pdf link> [--name stem]`; that mode stores the PDF only. Page images need a rasterizer (pdftoppm, mutool, ghostscript, or ImageMagick); when none is installed it keeps the PDF, exits 4, and names what to install. When images do exist, open them for architecture figures, table columns, and equation layout instead of trusting extracted text.

If scripts cannot run in the current environment, use whatever fetch and render tools the host provides and say which source was actually read. Never describe a figure you have not seen.

## Workflow

### 1. Establish the paper's identity and scope

Classify the paper as one or more of: online/on-policy distillation, offline distillation, sequence-level KD, token-level KD, reasoning-model training, SFT, reinforcement learning, preference optimization, or a survey.

State the task setting, teacher, student, training data, supervision source, and inference-time behavior. Do not call a method OPD merely because it uses a teacher or generates synthetic data.

### 2. Build a one-page paper map

Extract:

- problem and motivation;
- key hypothesis;
- method in one sentence;
- teacher/student roles;
- training and inference pipeline;
- main objective;
- claimed contributions;
- strongest supporting experiment;
- limitations acknowledged by the authors.

Then explain the paper in a three-minute version before the deep dive.

### 3. Reconstruct the method

Follow the data and probability flow in execution order:

1. What prompts or contexts are sampled?
2. Which policy generates each rollout: teacher, student, or another policy?
3. Are teacher and student distributions evaluated on the same generated tokens?
4. Is supervision token-level, sequence-level, response-level, or reward-based?
5. Which tokens contribute to the loss? How are prompt tokens, padding, and termination handled?
6. What distribution is the target, and which KL direction or divergence is used?
7. How are sampling temperature, top-k/top-p, candidate selection, and teacher logits handled?
8. Which model components are frozen or trainable?
9. What changes at inference time?

Explicitly distinguish the conceptual algorithm from the implementation choices.

### 4. Explain equations carefully

For every central equation:

- reproduce it faithfully when extraction is reliable;
- define every symbol and tensor shape;
- identify the expectation distribution and sampling policy;
- explain masking, normalization, reduction, and stop-gradient behavior;
- show how it becomes a training objective;
- state what changes if the KL direction, sampling policy, or token mask changes.

Do not silently replace a paper's objective with a more familiar one.

### 5. Walk through figures and tables

For each important figure, explain the axes, legend, conditions, groups, and intended message. For each main table, identify the baseline, metric, data split, model scale, and strongest comparison.

Distinguish the result shown by the figure from the explanation given in its caption or surrounding text.

### 6. Audit experimental validity

Check initialization, SFT budget, OPD budget, training tokens, rollout count, teacher access, optimizer, batch size, sequence length, decoding settings, seeds, data contamination, evaluation protocol, and compute.

For SFT-then-OPD papers, inspect whether the comparison isolates:

- the benefit of SFT before OPD;
- the benefit of OPD after a matched SFT checkpoint;
- the benefit of additional training tokens or compute;
- the benefit of a stronger initialization;
- recovery from a weak or collapsed checkpoint.

A higher final score alone does not establish that OPD itself caused the improvement.

### 7. Analyze optimization and generation behavior

When relevant, inspect:

- loss scale and loss reduction;
- gradient norm and direction stability;
- parameter update norm and optimizer behavior;
- rollout length at early and late training stages;
- EOS rate, truncation, and answer extraction;
- format validity and reasoning-length changes;
- collapse incidence and whether collapsed runs were excluded;
- teacher support or coverage, if measured.

Treat custom indicators such as readiness scores or LDG as paper- or project-defined. Find their exact definitions before interpreting them.

### 8. Compare related work

Build a compact taxonomy rather than a list of names. Compare the target method with the closest methods on:

- on-policy versus off-policy data;
- teacher versus student rollout source;
- token versus sequence supervision;
- divergence/objective;
- student initialization;
- training cost;
- inference-time requirements;
- evidence for the claimed mechanism.

Do not claim novelty from a keyword difference. Identify the closest prior method and explain the technical delta.

### 9. Assess reproducibility

List the required models, data, code, hardware, software versions, hyperparameters, evaluation scripts, and missing details. Mark each as available, partially available, unavailable, or not stated.

Separate “the paper is reproducible in principle” from “the public artifacts are sufficient to reproduce the reported result.”

### 10. Produce a research-useful conclusion

End with:

- what is genuinely useful from the paper;
- which claim is strongly supported, weakly supported, or unsupported;
- the most important caveat;
- one or more falsifiable follow-up experiments;
- what should be reused, compared, or avoided in the user's research.

## OPD-specific reasoning rules

- Distinguish supervised fine-tuning from policy distillation. SFT learns from fixed demonstrations; OPD typically matches a teacher distribution on contexts generated by the student policy or another changing policy. Verify the paper's actual sampling procedure.
- Distinguish teacher-generated responses from student-generated responses scored by a teacher. They create different training distributions.
- Distinguish forward KL, reverse KL, Jensen-Shannon, token cross-entropy, and sequence-level objectives. Similar notation does not imply equivalent behavior.
- Check whether the student and teacher probabilities are normalized over the same vocabulary and evaluated at the same token positions.
- Check whether teacher logits are temperature-scaled and whether the loss includes entropy or normalization terms.
- Distinguish benchmark accuracy from valid-answer rate, extraction rate, format compliance, and reasoning quality.
- Do not treat longer chains of thought as automatically better. Inspect correctness, efficiency, and failure modes together.
- Report absolute scores and paired changes. Do not report only relative percentages when the denominator is small.

## Optional project profile: OPD Warm-up

Use this profile only when the user is asking about their OPD Warm-up research or asks to connect a paper to that project. It is context, not a claim about the paper and not a universal protocol.

- Research question: under a matched warm-up budget, can a warm-up or SFT trajectory improve subsequent OPD performance beyond a strong CE/SFT baseline?
- Relevant sequence: Base → SFT/CE checkpoint → OPD, with pure OPD and CE+OPD comparisons kept distinct.
- Common model family in the project: Qwen3 base students and a Qwen3 teacher; check current experiment files before naming exact versions.
- Historical evaluation includes GSM8K, MATH-500, AMC23, AIME, and OlympiadBench. Use only the datasets and scoring rules relevant to the current experiment.
- Seeds 21, 42, and 204 are project conventions when the user is referring to that protocol; do not silently impose them on a paper's experiments.
- OPD budgets such as 32, 64, 96, and 128 are experimental conditions, not interchangeable measures of compute. Verify whether the count refers to steps, batches, rollouts, or another unit.
- Relevant readiness/trajectory measurements may include SFT score, OPD loss, gradient norm, AdamW update norm, gradient stability, rollout length, EOS, truncation, answer extraction, and before/after OPD gain.
- For any checkpoint trajectory, distinguish recovery from collapse from incremental distillation benefit. Keep collapsed runs visible and report the exclusion rule.
- Never assume an old branch, checkpoint, result, or conclusion is current. Read the latest report and configuration supplied for the task.

## Reading passes and pacing

Read in three passes and stop between them instead of dumping the whole analysis at once.

**Pass 1, survey.** Read the title, abstract, figures, tables, and conclusion. Return a three-sentence map (problem, mechanism, evidence) plus the two or three questions that decide whether a deeper pass is worth it. If the user only asked whether the paper is relevant, stop here.

**Pass 2, mechanism.** Read the method and experiment sections closely, one block at a time: problem and prior work, method and objective, experiments, limitations. End each block with a short recap and a question about what to expand.

**Pass 3, reconstruction.** Close the paper and re-derive the method, the objective, and the experiment logic in your own words, then check that against the text. Whatever does not survive the check is either a gap in the paper or a gap in the reading; say which.

Figures and tables carry much of the evidence. For every figure used in an argument, describe axes, legend, conditions, and group sizes, and state what the figure cannot show. When PDF text extraction loses arrows, subscripts, or column alignment, look at the rendered page image before quoting numbers.

Pacing rules: one section per reply, five bullets at most per section, a concrete question at the end of each, and never present a skim as a close read.

## Literature map and multi-paper comparison

For two or more papers, build a map instead of a row of summaries. Record one JSON object per paper with the fields listed in references/literature-map.md, then run:

~~~bash
python3 scripts/build_matrix.py papers.json -o matrix.md
python3 scripts/render_report.py matrix.md -o matrix.html
~~~

Compare only under matched backbone, data, and budget; name the technical delta against the closest prior work; keep "not comparable" visible instead of averaging incompatible numbers. Deliver the state of the field, the matrix, the delta table, the baseline shortlist, and the gaps.

## Output modes

Adapt to the user's requested depth:

- **Quick read:** research question, method, key result, caveat.
- **Guided explanation:** explain each section in plain Chinese, then add technical detail.
- **Full deep read:** section-by-section analysis, equations, figures, tables, related work, experiments, limitations, reproducibility.
- **Paper comparison:** side-by-side method and evidence comparison.
- **Interactive HTML report:** render the Markdown note with `scripts/render_report.py` when a searchable, collapsible page helps review.
- **Research transfer:** what the paper changes for the user's hypothesis, experiment design, and paper storyline.

Unless asked otherwise, use Chinese explanations and preserve original English technical terms on first mention.

## Quality gate

Before answering, check:

- Have I read beyond the abstract?
- Are all central equations and KL directions correctly identified?
- Did I distinguish the paper's claims from my own interpretation?
- Are table comparisons matched on model, data, budget, and evaluation?
- Did I expose missing details and alternative explanations?
- Are recommendations tied to evidence rather than novelty hype?

Load only the reference files needed for the current question:

- Method and objective: references/methodology.md
- Baseline fairness and result interpretation: references/experiment-analysis.md
- Equations and indicators: references/formulas-and-metrics.md
- Multi-paper comparison and baseline choice: references/literature-map.md
- Reading-note structure: references/report-template.md
