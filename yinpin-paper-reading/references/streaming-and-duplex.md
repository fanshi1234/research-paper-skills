# Streaming, incremental inference, and duplex reference

## 1. Keep four claims separate

| Claim | Minimum evidence |
|---|---|
| Offline audio understanding | Complete recording is available before prediction |
| Chunked inference | Input is divided into chunks; future context may still be visible |
| Streaming inference | Predictions are emitted incrementally under a defined causal information boundary |
| Duplex interaction | Listening and speaking/control can overlap according to a defined interaction policy |

Chunking alone does not prove streaming. Streaming alone does not prove duplex behavior.

## 2. Causality audit

For each decision timestamp, record:

- audio samples available;
- transcript/ASR text available;
- whether future audio or future transcript is visible;
- encoder attention mask;
- temporal pooling behavior;
- whether normalization uses future frames;
- whether any feature extraction is non-causal;
- whether the model recomputes earlier chunks.

A model can use a causal language-model decoder and still leak future information through a bidirectional audio encoder or transcript.

## 3. Chunking protocol

Record:

- chunk duration and hop;
- overlap between chunks;
- buffering delay;
- decision cadence;
- warm-up/context requirement;
- maximum retained history;
- handling of partial words and incomplete utterances;
- behavior at end-of-stream.

Report the effective decision window, not only the nominal chunk size.

## 4. KV-cache and incremental context

For text and audio separately, identify whether each new chunk is:

- appended to the existing cache;
- re-encoded and appended;
- used to recompute the recent window;
- used to recompute the full history.

Check cache position IDs, attention masks, RoPE offsets, audio feature alignment, and whether cache state remains valid when context is truncated or rolled.

A statement such as “uses KV cache” is insufficient. State which tokens are cached and which computations are reused.

## 5. Rolling windows

If the system retains a rolling window, record:

- retained duration;
- number of recent chunks recomputed;
- whether older KV states are preserved;
- how position indices are handled;
- whether the output changes when the same input is processed in one pass versus incremental passes.

Compare the incremental implementation against an offline reference to detect state or cache errors.

## 6. Duplex decision policy

For interactive systems, define the action space precisely. Examples may include continue speaking, continue listening, stop speaking and listen, or respond now. Use the paper's own definitions.

Inspect:

- what state triggers a transition;
- whether actions are mutually exclusive;
- whether decisions can be revised;
- how interruptions and barge-in are handled;
- whether the system predicts user intent, assistant turn state, or both;
- whether evaluation labels represent observed behavior or synthetic policy targets.

Do not infer natural conversation competence from a synthetic action-label benchmark.

## 7. Latency measurement

Separate:

- audio capture and buffering;
- feature extraction;
- audio encoder;
- text/ASR processing;
- prompt construction;
- model prefill;
- model forward/readout;
- post-processing;
- network and queueing;
- end-to-end response.

Report the exact timing boundary and units. For percentile latency, specify request count, warm-up count, concurrency, and whether failures/timeouts are included.

A P95 target is a requirement, not a measured result. Never claim the target is met without a matching run and configuration.

## 8. Streaming correctness tests

Useful tests include:

1. Offline versus incremental output parity on the same causal input.
2. No-future-context test: perturb future chunks and verify earlier decisions do not change.
3. Cache versus recompute parity.
4. Chunk-boundary robustness.
5. Transcript delay and ASR revision sensitivity.
6. Rolling-window boundary behavior.
7. Repeated-chunk and missing-chunk handling.
8. Real-time factor and latency under the intended concurrency.

## 9. Duplex data limitations

Distinguish real recorded overlapping conversations, simulated/synthetic two-channel audio, weakly labeled action sequences, and turn-taking datasets. They support different claims.

If a paper uses synthetic audio or synthetic weak labels, describe how the data was generated, what acoustic/interaction properties are missing, and which claims remain untested on real duplex conversations.

## 10. Deployment comparison checklist

| Dimension | Runtime A | Runtime B |
|---|---|---|
| Model and precision | | |
| Hardware | | |
| Eager / graph mode | | |
| Prefill behavior | | |
| Cache implementation | | |
| Audio encoder placement | | |
| Chunk append semantics | | |
| Concurrency | | |
| Throughput | | |
| E2E p50 / p95 / p99 | | |
| Peak memory | | |
| Correctness parity | | |

A runtime comparison is fair only when model weights, input, timing boundary, warm-up, and load are controlled.
