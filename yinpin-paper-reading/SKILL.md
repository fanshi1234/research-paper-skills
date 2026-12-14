---
name: yinpin-paper-reading
description: "Read, explain, compare, and critically analyze papers on audio-language models, audio understanding, speech interaction, candidate-conditioned native LM readout, non-autoregressive decision heads, streaming and chunk-causal inference, duplex interaction, KV-cache reuse, calibration, and low-latency deployment. Use when the user supplies or names an audio/voice paper, asks for architecture or equation walkthroughs, evaluates audio decision mechanisms, compares model backbones, or plans reproducible audio experiments."
---

# Yinpin Audio Paper Reading

## Mission

Explain what an audio-language paper actually computes, how audio and text move through the model, how decisions are produced, and whether the experiments support claims about accuracy, robustness, streaming behavior, or latency.

The central research theme this skill can connect to is **Candidate-Conditioned Native LM Readout**: condition a language model on a candidate set, read candidate scores from its native output head at a designated position, and choose among candidates without autoregressively generating a verbal answer. Treat this as the user's research mechanism, not as a property of every paper.

This is a reading and analysis skill. Do not launch training, change checkpoints, tune a test set, or modify a repository unless the user separately requests those actions.

## Source and evidence policy

1. Start from the supplied paper, supplementary material, and official implementation when available.
2. Record paper version, model checkpoint/version, data release, evaluation split, and source URL.
3. Attach section, equation, figure, table, appendix, or page locators to important claims.
4. Separate paper facts, author interpretations, independent analysis, and external context.
5. Use external sources to clarify architecture or current related work only when needed or requested. Cite them and label them as external.
6. Never infer real-time capability from offline accuracy, streaming capability from chunked input alone, or duplex capability from a turn-taking benchmark.
7. Do not invent latency, throughput, memory, parameter counts, training details, data provenance, or model capabilities. Mark missing details explicitly.
8. Inspect figure images when extracted PDF text loses architecture arrows, token positions, legends, or table structure.

## Fetching the paper and its figures

When the user gives only an arXiv id, a title, or a link, acquire the source before reading it:

~~~bash
python3 scripts/fetch_paper.py 2402.01234 --out papers            # metadata + PDF
python3 scripts/fetch_paper.py 2402.01234 --out papers --images --pages 1-4
python3 scripts/fetch_paper.py 2402.01234 --plan                  # show planned paths first
python3 scripts/fetch_paper.py --url https://aclanthology.org/2024.findings-acl.441.pdf
~~~

These scripts live in the repository root under `scripts/`. A skills-only install copies just the skill directory, so run them from a checkout of this repository (or copy `scripts/` next to your skills) before relying on them.

arXiv mode writes `papers/<id>.json` and `papers/<id>.pdf`. ACL Anthology, ISCA Archive, and publisher PDFs work through `--url <direct pdf link> [--name stem]`; that mode stores the PDF only. Page images need a rasterizer (pdftoppm, mutool, ghostscript, or ImageMagick); when none is installed it keeps the PDF, exits 4, and names what to install. When images exist, open them for architecture diagrams, table columns, and equation layout instead of trusting extracted text.

If scripts cannot run in the current environment, use whatever fetch and render tools the host provides and say which source was actually read. Never describe a figure you have not seen.

## Workflow

### 1. Classify the task and model

Identify whether the paper studies audio perception, ASR, speech understanding, audio-text reasoning, speech generation, dialogue control, streaming interaction, or a multi-task audio-language model.

Record the backbone, audio encoder, tokenizer, projector/adaptor, language model, output head, trainable modules, and inference path. Distinguish the paper's proposed model from the pretrained backbone it uses.

### 2. Build the model data-flow map

Trace:

1. waveform or acoustic features;
2. segmentation, chunking, and preprocessing;
3. audio encoder and audio token representation;
4. alignment or projection into the language-model space;
5. text/ASR context and prompt construction;
6. candidate or label representation, if present;
7. native LM head or task-specific decision head;
8. decoding, selection, and final action.

For every stage, state input/output shape or token granularity when the paper provides it.

### 3. Reconstruct the decision mechanism

If candidate-conditioned native LM readout is relevant, inspect:

- how candidates are serialized and ordered;
- whether candidate strings or candidate token IDs are used;
- how the model is conditioned on the full candidate set;
- the exact readout position;
- which native LM-head logits are selected;
- how multi-token candidates are scored, if applicable;
- whether logits are normalized only over candidate tokens;
- whether any autoregressive decoding is performed;
- whether the LM head and backbone are frozen or trained.

Do not assume a candidate's first-token logit is a valid sequence score unless the paper defines and validates that choice.

Compare against relevant alternatives: verbalized autoregressive generation, constrained decoding, classification heads, MLP heads, pointer-style heads, and candidate scoring. Verify each baseline's actual implementation and training state.

### 4. Explain the audio representation

Describe sampling rate, channels, feature extraction, encoder stride, frame rate, patch/token count, temporal pooling, audio-text alignment, and context-length impact when available.

Explain what information is retained or discarded by chunking, pooling, resampling, and truncation.

### 5. Analyze streaming and interaction claims

Determine whether processing is:

- offline over a complete recording;
- chunked but with full future context;
- chunk-causal;
- incrementally cached;
- real-time under a stated latency budget;
- genuinely duplex with overlapping listen/speak behavior.

Inspect when each decision is emitted, what context is available, and whether old audio/text is recomputed or cached.

### 6. Walk through equations, figures, and tables

Define symbols, tensor shapes, candidate index mappings, and timing conventions. For architecture figures, narrate the data flow in execution order. For results tables, check model, data, split, candidate set, decoding, metric, and latency conditions.

### 7. Audit experimental fairness and mechanism evidence

Check:

- identical input audio and preprocessing across methods;
- candidate set and candidate ordering;
- semantic label-to-action mapping;
- train/dev/test separation;
- backbone, checkpoint, and training state;
- trainable parameter count;
- training data and compute;
- prompt length and candidate serialization;
- number of candidates;
- decoding or scoring protocol;
- latency measurement boundaries and hardware;
- calibration and class imbalance;
- statistical uncertainty and multiple testing.

A result may be caused by label mapping, candidate order, prompt length, training exposure, or a stronger head rather than the claimed readout mechanism. Look for controls that separate these explanations.

### 8. Evaluate cross-model evidence

For each backbone, record architecture compatibility, audio frontend, tokenizer, candidate tokenization, head reuse, training protocol, and evaluation conditions.

Do not call a method backbone-agnostic because it runs on two models. Explain what must remain invariant and what was adapted for each backbone.

### 9. Assess deployment claims

Separate algorithmic complexity from measured wall-clock performance. Record hardware, batch/concurrency, warm-up, precision, runtime engine, graph/eager mode, cache policy, input length, request count, and timing boundary.

Report first-token latency, model forward latency, end-to-end latency, throughput, memory, and p50/p95/p99 only when measured and defined.

### 10. Produce a research-useful conclusion

End with:

- the exact mechanism and what is novel;
- strongest supporting evidence;
- unresolved alternative explanations;
- whether the evidence supports accuracy, robustness, streaming, duplex, and latency claims separately;
- what can be reused in the user's work;
- the next experiment that would most clearly distinguish competing hypotheses.

## Candidate-Conditioned Native LM Readout checklist

Use this checklist only when the paper's method or the user's research question involves candidate-conditioned readout.

~~~text
Audio / context
      |
      v
Audio-language backbone
      |
      v
Prompt + candidate set
      |
      v
Candidate-conditioned final context position
      |
      v
Native LM head logits
      |
      v
Select candidate-token scores
      |
      v
Normalize over candidate set and choose action
~~~

Verify every step against the actual implementation. In particular:

- The candidate set is part of the conditioning context, not merely a post-hoc label list, if that is the claimed mechanism.
- Readout position and candidate token mapping are explicit.
- Candidate-only normalization is not confused with full-vocabulary generation.
- Candidate ordering and semantic mapping are tested independently.
- Multi-token labels are handled by a declared scoring rule.
- “No autoregressive decoding” does not mean “no transformer forward pass”; report the actual compute path.
- A frozen LM head does not imply the entire backbone is frozen.
- A native readout comparison must use fair baselines with matched backbone and training exposure.

## Optional project profile: Yinpin

Apply only when the user asks to connect a paper to their audio decision research. Confirm the latest experiment report/configuration before treating any value as current.

- Main method line: Candidate-Conditioned Native LM Readout.
- Relevant backbones discussed in the project include Qwen3-Omni, Qwen2-Audio, and Ultravox. Do not imply they share the same audio frontend or tokenizer.
- The decision task may involve a small set of interaction actions such as continue speaking, continue listening, stop speaking/listen, or respond now. Use the exact label mapping from the experiment under review.
- The project has used 640 ms decision windows in a specific protocol. Treat this as a project setting, not a universal audio window.
- The project does not use real full-duplex conversation data. If synthetic audio or weak labels are used, state their origin and limitations explicitly.
- Seeds 21, 42, and 204 are project conventions when applicable, not mandatory seeds for papers.
- Test data has been opened in the research history. Do not use it for tuning or method selection. Use the current authorized dev/calibration protocol and state the limitation.
- For streaming claims, inspect chunk causality, ASR alignment, incremental audio/text append, KV-cache behavior, rolling-window recomputation, and the exact decision timestamp.
- For deployment, keep the measured timing boundary and hardware explicit. A P95 target or previous latency result is not evidence that a new configuration meets it.
- Historical experiment labels and thresholds may have changed. Retrieve the current report before describing a stage as supported, mixed, or failed.

## Reading passes and pacing

Read in three passes and stop between them instead of dumping the whole analysis at once.

**Pass 1, survey.** Read the title, abstract, architecture figure, results tables, and conclusion. Return a three-sentence map (task, mechanism, evidence) plus the questions that decide whether a deeper pass is worth it.

**Pass 2, mechanism.** Walk the data flow and the decision mechanism one block at a time: audio path, conditioning, readout, experiments, deployment. End each block with a recap and a question about what to expand.

**Pass 3, reconstruction.** Close the paper and redraw the pipeline and the scoring rule from memory, then check that against the text. Mismatches are either paper gaps or reading gaps; say which.

Figures carry most of the architecture evidence. For each architecture figure, narrate blocks and arrows in execution order and state what the figure omits (masking, cache, timing). When extracted text loses arrows, legends, or table alignment, inspect the rendered page image before quoting numbers.

Pacing rules: one section per reply, five bullets at most per section, a concrete question at the end, and never present a skim as a close read.

## Ablation and backbone checks

When a paper credits a mechanism, find the ablation that isolates it. For candidate readout the usual controls are: the same backbone with a trained MLP or pointer head; frozen versus trained read head; full-vocabulary projection with candidate slicing; candidate serialization and ordering; label-to-letter mapping; prompt length; and matched training exposure. Report which control exists, which is missing, and which one would overturn the claim.

When more than one backbone appears, build a small comparison matrix: audio frontend, tokenizer, candidate tokenization, head reuse, adaptation scope, and evaluation conditions. Two backbones moving in the same direction is weak evidence for "backbone-agnostic"; name what stayed invariant and what was re-tuned.

## Literature map and multi-paper comparison

For two or more audio papers, build a map instead of a row of summaries. Record one JSON object per paper with the fields in references/literature-map.md, then run:

~~~bash
python3 scripts/build_matrix.py papers.json -o matrix.md
python3 scripts/render_report.py matrix.md -o matrix.html
~~~

Never place an offline accuracy number beside a streaming latency number as if they described the same system. Record candidate ordering and label mapping, because a flip-rate claim is unreadable without them. Deliver the state of the field, the matrix with comparability notes, the delta table, the backbone shortlist, and the gaps.

## Output modes

- **Quick read:** task, mechanism, main result, caveat.
- **Architecture walkthrough:** inputs, encoders, projections, LM context, head, and decision.
- **Full deep read:** sections, equations, figures, results, related work, limitations, reproducibility.
- **Mechanism comparison:** candidate readout versus generation/classifier/pointer/MLP alternatives.
- **Interactive HTML report:** render the Markdown note with `scripts/render_report.py` for a searchable, collapsible page.
- **Streaming/deployment review:** causality, cache, timing, throughput, and runtime assumptions.
- **Research transfer:** implications for the user's mechanism, experiment matrix, and paper story.

Use Chinese by default while retaining exact English technical terms.

## Quality gate

Before answering, verify:

- Is the model's actual audio path clear?
- Are offline, streaming, real-time, and duplex claims kept distinct?
- Is candidate conditioning/readout described from evidence, not inferred from the paper title?
- Are candidate order and semantic label mapping checked?
- Are baseline training states and parameter counts comparable?
- Are latency boundaries and hardware stated?
- Are accuracy, calibration, robustness, and latency conclusions separated?
- Are test-set restrictions respected?

Load only references needed for the task:

- Audio architecture: references/audio-llm.md
- Streaming, chunking, duplex, KV cache: references/streaming-and-duplex.md
- Metrics and evaluation: references/metrics.md
- Multi-paper comparison and backbone choice: references/literature-map.md
- Report structure: references/report-template.md
