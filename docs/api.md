# aibot — API

`app.py` exposes four routes. Two are reachable from the interface; two are not called by
anything in the repository and exist only for a client you write yourself.

| Method | Route | Called by the UI | Purpose |
|---|---|---|---|
| `GET` | `/` | — | The single page |
| `POST` | `/analyze` | Yes | Run all six checks and every pairwise comparison |
| `POST` | `/provide_feedback` | **No** | Store a correction as a few-shot example and a fine-tuning row |
| `POST` | `/analyze_improved` | **No** | Instruction following only, with stored examples prepended |
| `GET` | `/export_training_data` | Yes | Report how many fine-tuning rows exist |

## `POST /analyze`

```json
{ "prompt": "Explain photosynthesis to a ten-year-old.",
  "responses": ["Plants eat sunlight...", "Photosynthesis is the process by which..."] }
```

Empty and whitespace-only strings are removed before anything else happens, and the
surviving responses are labelled A, B, C in order. A missing prompt or an empty response
list returns `400` with `{"error": "..."}`.

On success:

```json
{ "success": true,
  "results": {
    "evaluations":            [{"response": "A", "evaluation": "Fully following"}],
    "spell_checks":           [],
    "localization_checks":    [{"response": "A", "analysis": "..."}],
    "grammar_checks":         [{"response": "A", "errors": [], "has_errors": false}],
    "american_units_checks":  [{"response": "A", "units": [], "has_units": false}],
    "conciseness_checks":     [{"response": "A", "evaluation": "Good"}],
    "truthfulness_checks":    [{"response": "A", "evaluation": "Truthful"}],
    "satisfaction_comparisons": [
      {"left_response": "A", "right_response": "B",
       "comparison": "B Better", "reason": "..."}
    ]
  }}
```

`spell_checks` is **always an empty array** — the block that populates it is commented
out. It is still in the response shape, and still passed into the reason-writing prompt.

An unhandled exception anywhere in the loop returns `500` with an `error` string. A
failure inside a single OpenAI call does not: the helper catches it and returns the text
`Error: ...`, which lands in the results as though it were a verdict.

**Cost.** Four model calls per response plus two per pair — 4 calls for one response, 10
for two, 18 for three. A new `language_tool_python.LanguageTool('en-AU')` is constructed
on every request and never closed, so each request also starts a LanguageTool server
process that outlives it.

## `POST /provide_feedback`

Not reachable from the interface. To use it:

```bash
curl -X POST http://127.0.0.1:5000/provide_feedback \
  -H 'Content-Type: application/json' \
  -d '{"category":"instruction_following",
       "original_prompt":"Explain photosynthesis to a ten-year-old.",
       "original_response":"Plants eat sunlight.",
       "corrected_response":"Partially following",
       "score":5}'
```

Two things happen. The example is appended to `few_shot_examples.json` under `category`,
which is then sorted by `score` and truncated to the best ten. And a row is appended to
`feedback_training_data.jsonl` in OpenAI fine-tuning format, with the corrected response
as the assistant turn.

`category` is free text — nothing validates it against the categories the code reads back,
so a typo silently creates a bucket that is written to and never used.

## `POST /analyze_improved`

Same request shape as `/analyze`, but runs **only** instruction following, using
`get_openai_response_with_examples`, which prepends the last three stored examples for the
`instruction_following` category as user/assistant turns before the real query.

Note "last three": the examples list is sorted by score on write and sliced with `[-3:]`
on read, so it takes the three *lowest*-scored of the ten kept. Recorded in
[`internal/known-issues.md`](./internal/known-issues.md).

Returns the same `evaluations` shape plus `"improved": true` on each entry.

## `GET /export_training_data`

Counts non-blank lines in `feedback_training_data.jsonl` and returns the count, the path,
and the `openai api fine_tuning.jobs.create -t ...` command.

If the file does not exist it returns `{"error": "No training data available yet"}` — with
HTTP **200**, not 404, so a client checking the status code sees success.

## Outbound

Every model call goes to `https://api.openai.com/v1/chat/completions` via the `openai`
package, at `temperature=0.3`. Both the prompt and the responses are sent in full. The
grammar and units checks are local; LanguageTool runs on `127.0.0.1` and downloads its
runtime from `languagetool.org` on first use.
