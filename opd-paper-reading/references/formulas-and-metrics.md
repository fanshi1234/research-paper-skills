# OPD formulas and metrics reference

This file is a notation guide, not a claim that every paper uses the same objective. Always preserve the paper's exact symbols, masks, sampling distributions, and reduction rules.

## 1. KL divergence

For distributions P and Q over a discrete vocabulary:

~~~text
KL(P || Q) = sum_v P(v) * log(P(v) / Q(v))
~~~

Two argument orders are often confused, and the labels are not standardized across communities:

~~~text
KL(P_teacher || P_student)   # mass-covering; penalizes student mass where teacher is small
KL(P_student || P_teacher)   # mass-seeking; penalizes student mass where teacher is large
~~~

Do not rely on the words "forward" or "reverse": some papers call the first form forward KL, others call the opposite one forward. Record the literal argument order from the equation and check it against the code. State which contexts and tokens are averaged over; the direction changes the weighting of probability mass and cannot be inferred from the term "KL distillation" alone.

## 2. Token-level distillation

A generic teacher-to-student token objective may be written as:

~~~text
L = E_{x, y, t ~ D} [ KL(p_teacher(. | x, y_<t) || p_student(. | x, y_<t)) ]
~~~

This is only a schematic. D must be specified: teacher rollouts, student rollouts, replayed data, or another distribution. Also specify token mask, temperature, vocabulary truncation, and whether the expectation is normalized per token or per sequence.

A teacher-probability cross-entropy and a KL objective differ by the teacher entropy term when teacher targets are fixed. Verify the actual loss and any gradient path through the teacher.

## 3. Temperature

For logits z and temperature T:

~~~text
p_T(v) = softmax(z_v / T)
~~~

Record where temperature is applied: teacher only, student only, both, or sampling only. Do not assume sampling temperature equals distillation temperature.

## 4. Absolute and relative gain

For percentage scores:

~~~text
Absolute gain (pp) = After score - Before score
Relative gain (%) = (After - Before) / Before * 100
~~~

When Before is near zero, relative gain is unstable or undefined. Prefer percentage-point change and show both absolute scores.

## 5. Gradient and update indicators

Common gradient norm:

~~~text
G = ||grad_theta L||_2
~~~

A parameter update norm can be summarized as:

~~~text
U = ||theta_after_update - theta_before_update||_2
~~~

For AdamW, the update includes optimizer moments, adaptive scaling, learning rate, weight decay, and parameter-group choices. A paper or project-specific normalized update metric must be defined exactly before comparison.

Gradient cosine similarity between two vectors:

~~~text
cos(g_i, g_j) = (g_i dot g_j) / (||g_i||_2 * ||g_j||_2)
~~~

State whether vectors are from different microbatches, steps, seeds, or checkpoints, and whether they are computed over all parameters or a selected subset.

## 6. Stability and signal-to-noise

A common empirical gradient SNR form is:

~~~text
SNR = ||mean(g)||_2 / sqrt(mean(||g - mean(g)||_2^2))
~~~

This is one possible definition, not a universal standard. Papers may define SNR per coordinate, by variance, or with another normalization. Record the exact formula and aggregation level.

Gradient variance, cosine consistency, effective rank, top singular value, and participation ratio measure different aspects of geometry. Do not treat them as interchangeable “stability” measures.

## 7. Project-defined readiness indicators

For the OPD Warm-up project, labels such as LDG, readiness, or learnability are project-defined. Before interpreting them, retrieve the current formula from the report, code, or preregistration and record:

- exact inputs and normalization;
- whether computed per checkpoint, batch, seed, or window;
- whether it uses information from future OPD outcomes;
- whether the metric was selected before or after observing gains;
- whether evaluation is out-of-sample.

A metric correlated with OPD gain on the same checkpoints is not automatically a predictor of future gain.

## 8. Generation and answer-quality diagnostics

Report separate rates:

- EOS rate: proportion of generations ending with the expected EOS behavior;
- truncation rate: proportion reaching a length or context limit;
- extraction rate: proportion for which the answer parser extracts a usable answer;
- valid-format rate: proportion satisfying required output format;
- collapse rate: proportion meeting a predeclared collapse definition.

Define denominators and whether these are per prompt, per rollout, or per checkpoint. Extraction success does not imply answer correctness.

## 9. Statistical notation

For paired per-example differences d_i:

~~~text
mean difference = mean(d_i)
standard error = sd(d_i) / sqrt(n)
~~~

This standard error describes variation across the sampled units. If units are prompts nested within a few training seeds, it does not replace seed-level uncertainty. Use hierarchical or seed-level analysis when the scientific claim concerns training-run variability.

## 10. Required formula audit

For each equation in a paper, record:

| Item | Check |
|---|---|
| Distribution | What is sampled and from which policy? |
| Conditioning | Which prompt and prefix are visible? |
| Target | Teacher logits, sampled token, answer, reward, or preference? |
| Divergence | Exact direction and temperature? |
| Mask | Which tokens contribute? |
| Reduction | Token mean, sequence mean, sum, or weighted mean? |
| Gradient | Is teacher frozen? Is any term detached? |
| Approximation | Top-k, truncation, caching, or quantization? |

If any item is unclear, mark it as a reproducibility question rather than filling in a conventional default.
