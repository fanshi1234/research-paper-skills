# OPD experiment analysis reference

## 1. Baseline fairness matrix

Before interpreting gains, construct a matrix.

| Dimension | Method A | Method B | Matched? | Evidence |
|---|---|---|---|---|
| Student architecture and size | | | | |
| Student initialization | | | | |
| Teacher and checkpoint | | | | |
| Training data and prompts | | | | |
| Rollout source and count | | | | |
| Training tokens / steps | | | | |
| Optimizer and schedule | | | | |
| Batch and sequence length | | | | |
| Decoding and sampling | | | | |
| Hardware and wall time | | | | |
| Evaluation split and scorer | | | | |
| Seeds and repetitions | | | | |

A comparison is not “matched” merely because both methods use the same number of optimizer steps. Token exposure, generated response lengths, rollout count, and compute can differ substantially.

## 2. Decompose the gain

For a fixed checkpoint and evaluation protocol:

- Before score: score immediately before OPD.
- After score: score after OPD.
- OPD gain: After minus Before, in percentage points when scores are percentages.

Keep three comparisons separate:

1. **Within-checkpoint OPD gain:** isolates change during the OPD phase, subject to its controls.
2. **Between-initialization gain:** compares different checkpoints before OPD.
3. **Final pipeline gain:** compares complete training pipelines.

Do not describe a large final score as an OPD gain unless the matched pre-OPD baseline supports that claim.

### Recovery versus incremental gain

If a checkpoint begins with unusually low performance or generation collapse and improves sharply after OPD, inspect whether the change is recovery from a broken generation state. Report the initial state, collapse label, and post-training state rather than silently dropping the run.

Useful labels:

- normal generation;
- degraded but answerable;
- generation collapse;
- EOS anomaly;
- truncation-heavy;
- answer-extraction failure.

Define labels operationally before comparing methods.

## 3. Checkpoint trajectory analysis

For each checkpoint, record at least:

- model and checkpoint identity;
- seed and training step;
- SFT/CE score;
- OPD loss and exact reduction;
- gradient norm;
- optimizer update norm, if available;
- gradient stability indicators, if available;
- rollout length distribution;
- EOS, truncation, and answer extraction;
- before-OPD score;
- after-OPD score;
- OPD gain;
- collapse status.

For trajectory plots, show both raw points and aggregate summaries. Avoid smoothing that hides unstable regions. When checkpoints from multiple seeds are combined, show per-seed trajectories and explain whether the aggregate is a mean, median, pooled estimate, or fitted trend.

## 4. Statistical analysis

Prefer paired analysis when the same prompts, checkpoints, or seeds are compared.

Report:

- sample size and unit of analysis;
- mean and standard deviation;
- confidence interval and method;
- paired test or bootstrap procedure;
- effect size in percentage points;
- number of positive, negative, and tied paired outcomes;
- multiplicity correction when testing multiple endpoints.

A confidence interval crossing zero is not evidence of a positive effect. A small p-value does not establish practical importance or causal mechanism.

If the number of seeds is small, say so. Do not present a narrow confidence interval over prompts as if it were uncertainty over training seeds.

## 5. Benchmark integrity

For each benchmark, verify:

- exact dataset/version and split;
- prompt template;
- decoding parameters;
- maximum generation length;
- answer extraction and normalization;
- strict versus relaxed scoring;
- invalid-output handling;
- duplicate or contaminated examples;
- whether the same evaluation prompts were used for tuning.

When a benchmark has multiple accepted answer formats, describe the normalization rule. Keep raw answer validity and final correctness separate.

## 6. Failure and exclusion accounting

Never remove failed runs without reporting them. Provide:

- total planned runs;
- completed runs;
- failed runs;
- retried runs and retry policy;
- excluded runs and predeclared reason;
- results with and without any permitted exclusion.

If exclusion was decided after viewing outcomes, label the analysis exploratory.

## 7. Result table template

| Initialization | Seed | Before OPD | After OPD | OPD Gain | OPD Loss | Grad Norm | Update Norm | Rollout Length | EOS / Extract | Collapse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Base | | | | | | | | | | |
| Early SFT | | | | | | | | | | |
| Middle SFT | | | | | | | | | | |
| Late SFT | | | | | | | | | | |
| Final SFT | | | | | | | | | | |

Only populate columns for which evidence exists. Do not fill missing cells with inferred values.

## 8. Follow-up experiment format

For each proposed experiment, specify:

1. Research question.
2. Competing hypotheses.
3. Independent variable.
4. Controlled variables.
5. Dataset and split.
6. Model/checkpoint and seed.
7. Primary endpoint.
8. Secondary diagnostics.
9. Statistical plan.
10. Compute and storage estimate, if known.
11. Stop rule.
12. Result that would support or falsify each hypothesis.

Keep exploratory analyses separate from confirmatory experiments.
