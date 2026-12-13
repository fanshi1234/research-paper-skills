# OPD paper-reading report template

Use only sections relevant to the user's request, but retain explicit “not specified” notes for material missing details in a full review.

# Paper information

- Title:
- Authors:
- Venue / year / version:
- Paper URL:
- Code / data:
- Paper type:
- Reading date:

# 1. Three-minute summary

**One-sentence summary:**

**Problem:**

**Method:**

**Main result:**

**Why it matters:**

**Main caveat:**

# 2. Research question and motivation

- What problem is being solved?
- Why do existing methods fail or underperform?
- What hypothesis does the paper test?
- What is the task and evaluation setting?

# 3. Contributions and novelty

| Claimed contribution | Technical difference from closest prior work | Evidence | Assessment |
|---|---|---|---|
| | | | |

Separate conceptual, algorithmic, architectural, empirical, and systems contributions.

# 4. Method walkthrough

## Pipeline

Describe inputs, teacher, student, rollout source, supervision, objective, optimizer, and inference.

## Key design choices

| Choice | Paper setting | Why it matters | Missing details |
|---|---|---|---|
| Rollout source | | | |
| KL / objective | | | |
| Sampling | | | |
| Token mask | | | |
| Initialization | | | |
| Trainable parameters | | | |

# 5. Equations and notation

For each central equation:

- Equation number and page:
- Exact formula:
- Symbol definitions:
- Sampling distribution:
- Mask and reduction:
- Intuition:
- Role in the method:
- Potential ambiguity:

# 6. Figures and tables

| Figure / table | What it shows | Main observation | What it does not establish |
|---|---|---|---|
| | | | |

# 7. Experimental design

- Models and checkpoints:
- Datasets and splits:
- Baselines:
- Training data and compute:
- Optimizer and hyperparameters:
- Seeds and repetitions:
- Decoding and scoring:
- Statistical method:

# 8. Results and interpretation

| Dataset / metric | Baseline | Method | Absolute change | Uncertainty | Interpretation |
|---|---:|---:|---:|---|---|
| | | | | | |

Distinguish author interpretation from independent analysis.

# 9. Limitations and reproducibility

| Item | Status | Evidence / missing information |
|---|---|---|
| Code | | |
| Data | | |
| Model checkpoints | | |
| Hyperparameters | | |
| Compute | | |
| Evaluation | | |
| Statistical protocol | | |

# 10. Relation to my research

- Directly reusable idea:
- Closest overlap:
- What is genuinely different:
- What should not be copied:
- Relevance to SFT→OPD or OPD Warm-up:
- Potential experiment:

# 11. Critical assessment

**Strongest supported claim:**

**Weakest or unsupported claim:**

**Alternative explanation:**

**Most important missing control:**

**Overall assessment:** Strong / Mixed / Weak evidence, with rationale.

# 12. Follow-up experiments

| Priority | Hypothesis | Experiment | Primary metric | Falsifying outcome |
|---|---|---|---|---|
| | | | | |

# 13. Claim-evidence-verdict

One row per load-bearing claim. Do not merge claims that need different evidence.

| Claim (paraphrase + locator) | Evidence offered | Evidence class | Control that isolates it | Verdict | What would overturn it |
|---|---|---|---|---|---|
| | | paper fact / author interpretation / independent analysis / external | | supported / weak / unsupported | |

A verdict of "supported" requires both an effect and a control that rules out the obvious alternatives (initialization, budget, stronger head, evaluation artifact). When the control is absent, the verdict is "weak" and the missing control is named.

# Source notes

List paper locators and external sources separately. Mark all facts that could not be verified.
