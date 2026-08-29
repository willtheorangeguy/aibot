# aibot — Usage

## The web app

```bash
python app.py
```

<http://127.0.0.1:5000/> is a single page: a prompt box, three response boxes, an
**Analyze** button and an **Export training data** button. Responses left empty are
dropped, so one is enough; blank ones do not shift the labelling — the letters A, B and C
are assigned after filtering, so filling in the first and third boxes gives you A and B.

Both the prompt and at least one response are required; posting either empty returns a
400 with a message rather than an empty result set.

## What each check actually measures

This is the section worth reading. Several checks are narrower than their heading.

| Check | How it works | What that means |
|---|---|---|
| **Instruction following** | One model call, asked to answer only `Fully following`, `Partially following` or `Not following` | A judgement, not a measurement. `max_tokens=30`, so a model that explains itself gets cut off |
| **Localisation** | One model call asking for a 0–100 score for over-localised and under-localised | The prompt asks for "ONLY a numerical score" for *two* things without saying how to format them, so the shape of this answer varies between runs |
| **Grammar** | Local, via LanguageTool `en-AU` | Filtered to matches whose message contains the words "American English". Every other grammar error LanguageTool finds is discarded. It is an Americanism detector, not a grammar check |
| **American units** | Local, substring match against a 12-word list | Substring, not word, matching — `inches` matches inside `pinches`, `tons` inside `tonsils` and `pounds` inside `compounds`. False positives are expected on ordinary prose |
| **Conciseness** | One model call, `Bad` / `Acceptable` / `Good` plus a direction | The most reliable of the model-backed checks, because the answer space is small |
| **Truthfulness** | One model call, `Not Truthful` / `Partially Truthful` / `Truthful` | The model judges against the prompt alone, with no source of ground truth. Read it as internal consistency, not fact checking |

Grammar and units run locally, cost nothing, and cannot hallucinate. The other four are
single model calls at `temperature=0.3` — near-deterministic but not deterministic, so
re-running the same input can move a borderline verdict.

## Pairwise comparison

With two or more responses, every pair is compared. Each comparison is two calls: one
that picks a verdict from a seven-point scale (`A Much Better` through `Same` through
`B Much Better`), and a second that writes a one-to-two-sentence reason.

The reason call is handed a summary of the earlier per-response findings and told to
mention spelling errors, instruction following, truthfulness and conciseness. The spelling
part is empty in the web app — that check is commented out — while the instruction is
still present, so a reason that mentions spelling is not grounded in anything. Recorded in
[`internal/known-issues.md`](./internal/known-issues.md).

The comparison table is the only place letters matter, so it is worth keeping track of
which response you pasted where.

## Export

**Export training data** hits `/export_training_data`, which reports how many examples
are in `feedback_training_data.jsonl` and prints the `openai api fine_tuning.jobs.create`
command to use it.

Until something posts to `/provide_feedback`, that file does not exist and the button
reports `No training data available yet`. The web interface has no feedback controls, so
this is the normal state — see [`api.md`](./api.md) for how to post to it directly.

## The desktop scripts

All three open a Tkinter window with the same four text boxes and one button, and report
results through a sequence of message boxes you dismiss one at a time.

| Script | Backend | Differences |
|---|---|---|
| `fine_tune_checker_openai.py` | OpenAI | Spell check commented out. Comparison results open in a scrollable, copyable window rather than a message box |
| `fine_tune_checker_web.py` | OpenAI | Byte-identical to the above except that spell check is live, and its comparison prompt omits the response letters |
| `fine_tune_checker.py` | Ollama `llama3.1:8b` | Nothing is sent off the machine. Instruction following is scored by embedding similarity rather than by a model call |

That last difference matters. `fine_tune_checker.py` embeds the prompt and the response
with `all-MiniLM-L6-v2` and calls anything above 0.8 cosine similarity "Fully following".
Similarity between a question and its answer measures shared vocabulary, not obedience —
a correct, well-written answer routinely scores below 0.5, and a response that parrots the
prompt back scores near 1.0. The numbers this script reports are not comparable to the
other three, and the grading is close to inverted. See
[`internal/known-issues.md`](./internal/known-issues.md).

All three desktop scripts compute a truthfulness verdict and then never display it.
