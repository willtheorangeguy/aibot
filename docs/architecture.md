# aibot — Architecture

Flat repository, no packages, no build step, no CI. Eight source files at the root plus
one template. The shape worth understanding is not the layout but the fact that the same
evaluation logic exists in four copies that have drifted apart.

## Layout

```text
aibot/
├── app.py                       433 lines — Flask app: routes, OpenAI helpers, feedback store
├── templates/index.html         272 lines — the whole front end, CSS and JS inline
├── fine_tune_checker.py         145 lines — Tkinter + Ollama + sentence-transformers
├── fine_tune_checker_openai.py  254 lines — Tkinter + OpenAI
├── fine_tune_checker_web.py     254 lines — Tkinter + OpenAI, near-identical to the above
├── test_api_key.py               46 lines — key present, valid, and billable
├── test_openai.py                37 lines — can we reach the API
├── requirements.txt               7 lines
└── CLAUDE.md                     68 lines — agent-facing orientation
```

## The one pipeline

Every entry point does the same thing:

```text
prompt + responses[]
        │
        ├─ per response ──────────────────────────────────────────
        │    instruction following  → model call (or embedding similarity)
        │    spell check            → enchant, local        [disabled in 2 of 4]
        │    localisation           → model call
        │    grammar                → LanguageTool, local, filtered to Americanisms
        │    American units         → substring match, local
        │    conciseness            → model call
        │    truthfulness           → model call            [never displayed in 3 of 4]
        │
        └─ per pair ──────────────────────────────────────────────
             verdict on a 7-point scale → model call
             written reason             → model call, fed the findings above
```

The local checks — grammar and units — are identical in all four files, character for
character. The model-backed ones differ in backend, in prompt wording, and in whether the
result is shown.

## How the four diverged

`fine_tune_checker.py` is the original: Tkinter, Ollama, and embedding similarity for
instruction following. `fine_tune_checker_openai.py` is that file ported to the OpenAI
API, at which point similarity was replaced by a model call and the spell check was
commented out rather than removed. `fine_tune_checker_web.py` is a copy of the OpenAI
version with the spell check restored — the three-hunk diff between them is the whole
difference, and neither file is a superset of the other. `app.py` is the port to Flask,
and is the only one with the feedback and fine-tuning machinery.

The name `fine_tune_checker_web.py` predates `app.py` and does not describe it: it is a
desktop Tkinter script, and the web application is `app.py`. `CLAUDE.md` calls it a
"web-oriented OpenAI checker", which is as close as anything gets to explaining it.

There is no shared module. A change to a prompt, a threshold, or the unit list has to be
made in up to four places, and the three-way drift above is what that produces over time.

## Request path in the web app

1. `GET /` renders `templates/index.html`, passing `api_configured=client is not None`.
   That flag drives only a banner; it does not disable the form.
2. `POST /analyze` runs the pipeline synchronously. There is no queue, no background
   worker, and no streaming — the browser waits on one request for the full ten to twenty
   seconds, and Flask's development server handles one at a time.
3. Results are returned as one JSON document and rendered client-side into seven tables by
   inline JavaScript.

`language_tool_python.LanguageTool('en-AU')` is constructed inside the request handler and
never closed, so every analysis leaves a LanguageTool server process behind.

## State

None in memory. The only persistence is two files written by `/provide_feedback` into the
working directory — `few_shot_examples.json` and `feedback_training_data.jsonl` — read
back by `/analyze_improved` and `/export_training_data` respectively. See
[`configuration.md`](./configuration.md).

There is no database, no session, and no authentication. The app is bound to `127.0.0.1`
and assumes a single local user.

## Front end

One HTML file with inline `<style>` and `<script>`, no framework, no build. Results are
built by string concatenation and assigned to `innerHTML`, with no escaping. What goes in
is model output and LanguageTool messages rather than the pasted text itself, and the app
is bound to localhost for one trusted user — so this is a note rather than a finding. It
would become one if the app were ever exposed.
