# OPD literature map reference

Use this when the task is more than one paper: choosing baselines, placing a new
method, or deciding which of several distillation papers is the closest prior work.

## What a map must contain

A list of titles is not a map. A usable map answers four questions:

1. Which mechanism families exist, and what separates them technically?
2. For each family, which paper is the strongest or earliest representative?
3. Under matched budgets, what does each report, and where do the numbers stop
   being comparable?
4. Which paper is the closest prior work for the user's method, and what exactly
   is the delta?

## Recording fields

Keep one JSON object per paper. Unknown fields stay empty; the tooling prints
`not specified` instead of guessing.

~~~json
{
  "topic": "long-form reasoning distillation",
  "papers": [
    {
      "title": "Example OPD paper",
      "year": 2025,
      "venue": "ICLR",
      "url": "https://arxiv.org/abs/0000.00000",
      "family": "on-policy distillation",
      "method": "student rollouts scored by teacher",
      "supervision": "token-level reverse KL",
      "backbone": "Qwen3-8B student, Qwen3-32B teacher",
      "key_result": "+4.2 pp on GSM8K at matched steps",
      "caveat": "no matched-SFT control",
      "relevance": "closest baseline for the warm-up question"
    }
  ]
}
~~~

## Comparison axes for OPD

Record these per paper, because a difference on any of them breaks a naive ranking:

- data source: student rollouts, teacher rollouts, fixed demonstrations, mixed;
- supervision granularity: token, sequence, response, reward;
- objective: forward KL, reverse KL, Jensen-Shannon, cross-entropy, sequence KD;
- student initialization: base, SFT, another distilled checkpoint;
- trainable scope: full model, LoRA, head only;
- budget: steps, tokens, rollouts, teacher queries; state the unit;
- evaluation: dataset, split, answer extraction, seeds, aggregation.

## Rules for the matrix

- Only compare numbers under matched backbone, data, and budget. Otherwise mark the
  row as "not comparable" and say what differs.
- Keep the closest prior work in its own row and write the technical delta in one
  sentence. "Uses a teacher" is not a delta.
- Prefer absolute points and paired differences over relative percentages.
- If two papers disagree, record both numbers and the protocol difference; do not
  average them.

## Tooling

~~~bash
python3 scripts/build_matrix.py papers.json -o matrix.md
python3 scripts/render_report.py matrix.md -o matrix.html
~~~

`build_matrix.py` sorts by year, groups by `family`, and lists papers whose
mechanism, supervision, or key result is still unknown. Fill those gaps before
using the map to justify a baseline choice.

## Output contract

Deliver, in this order:

1. one-paragraph state of the field, naming the two or three families;
2. the comparison matrix;
3. the delta table against the closest prior work;
4. a baseline shortlist with the reason each is included;
5. gaps: papers whose protocol could not be verified, and what would settle it.
