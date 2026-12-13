# Audio decision metrics reference

Metric names are not definitions. Before comparing results, retrieve the exact formula, averaging scheme, positive class, unit of analysis, and confidence-interval procedure from the paper or implementation.

## 1. Classification and decision quality

| Metric | What it measures | Common caveat |
|---|---|---|
| Accuracy | Fraction of correct predictions | Can hide class imbalance |
| Macro-F1 | Unweighted mean of per-class F1 | Sensitive to rare-class support |
| Micro-F1 | Global precision/recall aggregation | Often tracks accuracy in single-label tasks |
| Per-class recall | Fraction of a class recovered | Must show support |
| Confusion matrix | Which classes are confused | Normalize by true class when useful |
| Balanced accuracy | Mean class recall | State exact implementation |

For multi-action decision tasks, report per-class precision/recall and confusion matrices alongside aggregate metrics.

## 2. Calibration

Expected Calibration Error (ECE) is commonly estimated by partitioning predictions into confidence bins:

~~~text
ECE = sum_b (n_b / N) * abs(accuracy_b - confidence_b)
~~~

Record bin count, binning strategy, confidence definition, and whether bins are equal-width or equal-mass. ECE is sample- and bin-sensitive; do not compare values produced with different settings without qualification.

Brier score for multiclass probabilities is commonly:

~~~text
Brier = (1 / N) * sum_i sum_k (p_ik - y_ik)^2
~~~

Some implementations divide or normalize differently. Preserve the paper's exact convention.

Calibration is not accuracy. A model can be well calibrated but inaccurate, or accurate but overconfident.

## 3. Correlation and agreement

For Pearson correlation, report the paired observations, sample size, confidence interval, and whether observations are independent. Correlation does not establish agreement or causation.

For inter-rater or prediction agreement, identify the statistic used and whether chance correction is applied.

## 4. Robustness and mechanism metrics

Possible measures include:

- semantic label-flip rate;
- candidate-order sensitivity;
- target-follow rate;
- audio dependence under silence or audio replacement;
- robustness to noise, chunk boundaries, and transcript delay;
- performance under candidate-set size changes.

These labels are not standardized. Require an explicit definition and denominator. For example, a “flip” must specify the paired condition and which output changes count.

When a paper uses custom labels such as RGCR, GCCR, or target-follow, do not infer the expansion or formula from the acronym. Quote the paper's definition and reproduce its calculation.

## 5. Latency and efficiency

Report units and timing boundary for:

- first-token latency / time to first byte;
- model forward time;
- prefill time;
- decode time;
- end-to-end latency;
- real-time factor;
- throughput (requests/s, chunks/s, or audio-seconds/s);
- peak and steady-state memory;
- energy or cost, if measured.

For p50/p95/p99, state request count, concurrency, warm-up, hardware, precision, runtime, input duration, and timeout/failure treatment.

Do not compare a single-request model-forward measurement with a concurrent end-to-end measurement.

## 6. Statistical uncertainty

State the unit being resampled: utterance, conversation, speaker, session, seed, or model run. If many chunks belong to the same conversation, chunk-level bootstrap may underestimate uncertainty.

For paired conditions, preserve pairing in bootstrap or permutation tests. When evaluating several backbones, endpoints, or ablations, explain multiplicity handling.

## 7. Evaluation protocol checklist

| Item | Required detail |
|---|---|
| Dataset | Name, version, source |
| Split | Train/dev/test/calibration |
| Unit | Utterance, chunk, conversation, speaker |
| Label map | Exact semantic mapping |
| Candidate set | Candidate text and tokenization |
| Candidate order | Fixed, randomized, or counterbalanced |
| Audio preprocessing | Sample rate, channels, normalization |
| Transcript | Source, timing, revision policy |
| Aggregation | Macro/micro, per chunk/per session |
| Calibration | Method, bins, held-out split |
| Latency | Boundary, hardware, concurrency |
| Statistics | Pairing, CI, tests, correction |

## 8. Evidence boundaries

- Offline accuracy does not prove streaming correctness.
- Streaming correctness does not prove duplex interaction quality.
- Low model-forward latency does not prove low end-to-end latency.
- Synthetic weak-label performance does not establish performance on real conversational behavior.
- Candidate-order robustness does not by itself prove audio grounding.
- A high correlation does not establish that one mechanism caused another.
