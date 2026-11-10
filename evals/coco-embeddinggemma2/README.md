# CocoIndex Code + EmbeddingGemma 2 trial

Authorized outcome: configure an isolated local embedding/search setup and check
whether it finds the right source files for a few real questions. This is a
retrieval smoke trial, not a Loci comparison, token-saving study or adoption decision.
Do not change the production Loci installation or global agent integrations.

Worktree: `.worktrees/coco-embeddinggemma2-trial`, branch
`experiment/coco-embeddinggemma2-trial`. Primary owns installation, provider,
execution and findings. Runtime/model/index artifacts stay ignored and local.

Acceptance: load EmbeddingGemma 2 successfully with finite normalized 768d
embeddings and appropriate code/document prompts, index real source through
CocoIndex Code, and inspect top-five results for three source-grounded questions.
Retain failures and report unavailable compatibility as a blocker, not a result.
Use Promptfoo with deterministic assertions; no paid APIs or model judges.

Delegation record: `discovery-cases` supplies three untuned natural-language
questions, authoritative source-file expectations and evidence. Scope is only
`cases.json`; default configured subagent model, inherited effort, fork none.
Acceptance: questions contain no target filenames or symbol names; expected
paths come from exact source inspection before retrieval results exist.

Disposition: adopted `discovery_cases`'s three source-grounded cases unchanged.
The primary ran the trial and retained the missing-file result below.

## Result — 10 November 2026

The local setup works with stock CocoIndex Code 0.2.43 / CocoIndex 1.0.26.
EmbeddingGemma 2 revision `f9972ac22e696a105c482202646979e33e4b5a1e` was
loaded with its vision/audio encoders disabled and saved as a local
SentenceTransformers model. This avoids patching CocoIndex's model loader.
All 271,002,624 retained parameters are float32. The initial embedding check
produced finite, normalized 768d vectors and ranked related code above an
unrelated control (0.770 vs 0.579). CocoIndex's own doctor passed both model
checks with `Document` for chunks and `CodeRetrieval` for questions.

The source-only corpus is a hash-recorded copy of `src/loci` at `9655a28`.
All 79 Python files were listed; 77 non-empty files produced 2,339 chunks.
Initial indexing completed without errors in 190.61 seconds on CPU. MPS was
unavailable in this session. The timing is the CLI's wall time, including its
daemon request; CLI process CPU time does not represent daemon compute.

| Fixed question | All required files in first five chunks? | Observation |
| --- | --- | --- |
| Earlier source reference expires or its file changes | No | File-change checks rank first; handle-expiry implementation in `storage/source_refs.py` is missing. |
| Resolver control source changes | Yes | `retrieval_io.py` ranks third. |
| Graph response limits and omitted evidence | Yes | `_retrieval_output.py` ranks first. |

Warm CLI searches took 0.229–0.244 seconds each, including process/request
overhead. Cases were fixed before retrieval results, with no question-specific
path filters. The representative connectivity query repeated the first case
before the scored run; these timings therefore are not cold-search estimates.
There was one scored run, no tuning and no rerun of its failure.

Promptfoo 0.125.1 reported **2 passes, 1 failure, 0 errors**. Scorer calibration
produced the intended one pass and three failures, without execution errors.
The first calibration accidentally expanded array-valued vars into extra cases;
expectations were nested in an object before running the scored suite. Both
calibration artifacts remain local.

This establishes working local embeddings and promising file discovery, with
one incomplete multi-file retrieval. A file hit does not prove complete answer
evidence: the graph-limit hit contains constants, not all omission/packing
logic. These are three developer-authored questions, two concerning related
source-reading paths. No held-out quality estimate, agent task outcome,
token/cost saving or Loci superiority comparison follows from this trial.

## Use the prepared setup

Run from this worktree:

```sh
sh evals/coco-embeddinggemma2/ccc.sh search --json --limit 5 'your question'
sh evals/coco-embeddinggemma2/ccc.sh doctor
```

The wrapper selects private settings, the frozen source snapshot and the
isolated virtualenv. It starts the private daemon on demand. Its ten-minute
idle timeout releases the model; no global MCP registration or skill was added.
The corpus is a frozen snapshot, so later production edits are not reflected.

To reproduce in a new worktree, install Python 3.12 and use:

```sh
uv venv --python 3.12 .trial-venv
uv pip install --python .trial-venv/bin/python -r evals/coco-embeddinggemma2/requirements.txt
.trial-venv/bin/python evals/coco-embeddinggemma2/prepare_model.py
.trial-venv/bin/python evals/coco-embeddinggemma2/setup_trial.py
sh evals/coco-embeddinggemma2/ccc.sh doctor --verbose
sh evals/coco-embeddinggemma2/ccc.sh index
npm --prefix /Users/brummerv/phluxxed/promptfoo run promptfoo -- eval -c "$PWD/evals/coco-embeddinggemma2/promptfooconfig.yaml" --no-cache --no-share -j 1 -o "$PWD/.trial-runtime/retrieval-results-new.json"
```

Setup refuses to overwrite an existing corpus. The macOS/arm64 dependency
freeze is retained in `requirements.txt`; `uv pip check` passed for all 125
installed packages. The multimodal processor dependencies are still required
by SentenceTransformers even for text-only encoder loading. The first two
failed loads (missing image processor, then video processor dependencies) are
retained locally; installing the image/audio extras resolved the imports.

Portable evidence: [results.json](results.json), [cases.json](cases.json),
[corpus-manifest.json](corpus-manifest.json). Raw search responses, Promptfoo
exports, install/model/doctor/index logs, private settings, model weights and
databases remain ignored under `.trial-runtime/` and `.trial-venv/`.

Sources checked on 10 November 2026:
- [Pinned Google model card](https://huggingface.co/google/embeddinggemma-2/blob/f9972ac22e696a105c482202646979e33e4b5a1e/README.md): prompts, text-only loading, dimensions and precision requirements.
- [CocoIndex Code source](https://github.com/cocoindex-io/cocoindex-code): installed package implementation and CLI were inspected before execution.

Brain maintenance: the read-only proposal for these exploratory findings failed
with `INVALID_INPUT: unified maintenance: classification does not match
deterministic proposal contents`. No wiki mutation occurred. The primary's
disposition is no durable production-orientation change: this experiment is
not an adoption decision. If the trial becomes ongoing work, use this report
and `results.json` to retry the Steward proposal with temporal claims; the
read-only tool failure must not be interpreted as accepted knowledge.
