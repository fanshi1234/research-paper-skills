# Audio literature map reference

Use this when several audio papers have to be placed side by side: choosing a
backbone, positioning a readout mechanism, or deciding which evaluation claim is
actually comparable.

## What a map must contain

1. Which decision mechanisms exist (autoregressive answer, native readout,
   classifier head, pointer head, rescoring), and what separates them.
2. For each mechanism, the strongest representative and its evidence.
3. Which numbers are comparable: same backbone, same candidate set, same split,
   same latency boundary.
4. The closest prior work for the user's mechanism and the exact delta.

## Recording fields

~~~json
{
  "topic": "audio multiple-choice readout",
  "papers": [
    {
      "title": "Example audio paper",
      "year": 2025,
      "venue": "Interspeech",
      "url": "https://arxiv.org/abs/0000.00000",
      "family": "native LM readout",
      "method": "candidate-conditioned final position, candidate-token logits",
      "supervision": "cross-entropy on the letter token",
      "backbone": "Qwen2-Audio-7B, 4 datasets",
      "key_result": "+2.8 pp over MLP head at matched steps",
      "caveat": "adapter scope differs between arms",
      "relevance": "closest baseline; share the dataset split"
    }
  ]
}
~~~

## Comparison axes for audio decision work

- task: multiple-choice, ASR, captioning, turn-taking, duplex control;
- backbone and audio frontend: encoder, tokenizer, frame rate, token count;
- decision path: generate-and-parse, constrained decoding, native head, added head;
- conditioning: whether candidates are inside the context or only in the head;
- training scope: adapter, head, full model; parameter count;
- data: corpus, split, candidate count, ordering protocol;
- evaluation: accuracy, F1, ECE, semantic flip rate, follow rate;
- timing: what is inside the measurement boundary (preprocessing, forward, decode);
- hardware and precision, since latency numbers do not transfer.

## Rules for the matrix

- Never put an offline accuracy number next to a streaming latency number as if they
  described the same system; keep them in separate rows with separate verdicts.
- Two backbones agreeing is weak evidence for "architecture-agnostic". Name what was
  re-tuned per backbone.
- Candidate ordering and label mapping must be recorded, because a flip-rate claim is
  unreadable without them.
- Prefer absolute points; report the candidate set size next to any accuracy figure.

## Tooling

~~~bash
python3 scripts/build_matrix.py papers.json -o matrix.md
python3 scripts/render_report.py matrix.md -o matrix.html
~~~

## Output contract

1. one paragraph naming the mechanism families and what distinguishes them;
2. the comparison matrix with comparability notes;
3. a delta table against the closest prior work;
4. a backbone/candidate-set shortlist for the next experiment;
5. gaps: unverifiable protocol details and the measurement that would settle them.
