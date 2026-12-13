# Yinpin audio paper-reading report template

# Paper information

- Title:
- Authors:
- Venue / year / version:
- Paper URL:
- Code / data:
- Model family:
- Reading date:

# 1. Three-minute summary

**Task:**

**Proposed mechanism:**

**Main result:**

**Why it matters:**

**Main caveat:**

# 2. Problem and task definition

- Input modality:
- Input duration / chunking:
- Output type:
- Candidate/action space:
- Decision cadence:
- Offline, streaming, real-time, or duplex:
- Dataset and evaluation unit:

# 3. Architecture walkthrough

| Component | Implementation in the paper | Input / output | Trainable? |
|---|---|---|---|
| Audio frontend | | | |
| Audio encoder | | | |
| Projector / adaptor | | | |
| Language model | | | |
| Candidate context | | | |
| LM head / task head | | | |
| Decision rule | | | |

# 4. Candidate-conditioned readout analysis

- Candidate serialization:
- Candidate tokenization:
- Candidate order:
- Conditioning context:
- Readout position:
- Logits selected:
- Candidate scoring:
- Candidate-only normalization:
- Autoregressive steps:
- Frozen / trainable components:

Compare against generation, constrained decoding, classifier, MLP, and pointer baselines where relevant.

# 5. Equations and figures

| Item | Explanation | Evidence locator | Ambiguity |
|---|---|---|---|
| Equation | | | |
| Architecture figure | | | |
| Timing figure | | | |

# 6. Streaming and duplex analysis

- Causal boundary:
- Audio chunk duration / hop:
- ASR availability:
- Future-context leakage risks:
- KV-cache policy:
- Rolling-window policy:
- Decision timestamp:
- Duplex overlap / interruption handling:
- Offline parity tests:

# 7. Experimental design and fairness

| Dimension | Method | Baseline | Matched? | Evidence |
|---|---|---|---|---|
| Backbone/checkpoint | | | | |
| Audio frontend | | | | |
| Training state | | | | |
| Trainable parameters | | | | |
| Data/split | | | | |
| Candidate set/order | | | | |
| Label mapping | | | | |
| Prompt/context | | | | |
| Compute/runtime | | | | |

# 8. Results

| Backbone / dataset | Metric | Baseline | Method | Change | CI / uncertainty |
|---|---|---:|---:|---:|---|
| | | | | | |

Keep accuracy, macro-F1, calibration, robustness, and latency conclusions separate.

# 9. Deployment and efficiency

- Hardware:
- Runtime and version:
- Precision:
- Batch/concurrency:
- Warm-up:
- Timing boundary:
- E2E p50 / p95 / p99:
- Throughput:
- Memory:
- Correctness parity:

# 10. Limitations and reproducibility

| Item | Status | Evidence / missing information |
|---|---|---|
| Code and weights | | |
| Data provenance | | |
| Audio preprocessing | | |
| Label protocol | | |
| Model configuration | | |
| Training details | | |
| Evaluation scripts | | |
| Latency setup | | |

# 11. Relation to my research

- What transfers directly:
- What is technically different:
- Closest related work:
- Mechanism overlap:
- Cross-backbone implications:
- What should not be claimed:
- Best follow-up experiment:

# 12. Critical assessment

**Strongest supported claim:**

**Weakest or unsupported claim:**

**Alternative explanation:**

**Most important missing control:**

**Overall evidence:** Strong / Mixed / Weak, with rationale.

# 13. Claim-evidence-verdict

One row per load-bearing claim, kept separate when the claims need different evidence.

| Claim (paraphrase + locator) | Evidence offered | Evidence class | Isolation control | Verdict | What would overturn it |
|---|---|---|---|---|---|
| | | paper fact / author interpretation / independent analysis / external | ablation, matched baseline, or timing boundary | supported / weak / unsupported | |

Keep accuracy, robustness, streaming, duplex, and latency claims on separate rows. A claim about real-time behaviour is not supported by an offline accuracy table, and a claim about a readout mechanism is not supported by end-task accuracy alone.

# Source notes

List paper locators, official implementation sources, and external references separately. Mark all unresolved facts.
