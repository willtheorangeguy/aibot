# aibot — Configuration

Configuration is one environment variable. Everything else — model names, the host and
port, the evaluation prompts, the American-unit word list — is a literal in the source.

## Environment

| Variable | Used by | Required | Notes |
|---|---|---|---|
| `OPENAI_API_KEY` | `app.py`, `fine_tune_checker_openai.py`, `fine_tune_checker_web.py`, both test scripts | Yes | Read via `python-dotenv` from `.env` in the working directory |

Create `.env` in the repository root:

```ini
OPENAI_API_KEY=sk-your-real-key
```

There is **no `.env.example`** in the repository, although the old README told you to copy
one. `.env` itself is covered by `.gitignore`.

The literal string `your-openai-api-key-here` is treated as "not set" — all three OpenAI
entry points check for it explicitly. That is left over from the `.env.example` that no
longer exists, and it means a file containing that placeholder behaves as if it were
absent rather than producing an authentication error.

When the key is missing, `app.py` sets `client = None`, prints a message to the terminal,
and still starts. The page then renders a banner and every model-backed check returns the
string `Error: OpenAI client not configured` in place of a result.

## Models

Not configurable. The values in the tree are:

| File | Model | How it is set |
|---|---|---|
| `app.py` | `gpt-3.5-turbo` | Literal, twice |
| `fine_tune_checker_openai.py` | `gpt-3.5-turbo` | Literal |
| `fine_tune_checker_web.py` | `gpt-3.5-turbo` | Literal |
| `fine_tune_checker.py` | `llama3.1:8b` | Literal, four live calls |
| `test_api_key.py`, `test_openai.py` | `gpt-5-mini` | Literal |

The diagnostics therefore test a different model from the one the applications use, so a
passing diagnostic does not establish that an analysis will work, and vice versa. The
superseded README claimed GPT-5-mini was used "for all AI evaluations", which was never
true of the code in this repository.

All OpenAI calls use `temperature=0.3` and a per-call `max_tokens` between 30 and 150,
chosen to match how long each answer should be. A truncated result is the likely cause of
a check that returns a sentence fragment.

## Server

`app.py` ends with:

```python
app.run(debug=True, host='127.0.0.1', port=5000)
```

Bound to localhost, so not reachable from the network, but `debug=True` is on by default —
the Werkzeug debugger executes arbitrary code from the browser on any unhandled exception.
A branch fixing this exists and is unmerged; see
[`internal/known-issues.md`](./internal/known-issues.md).

## Runtime data files

Both are created on demand in the working directory by `/provide_feedback`:

| File | Format | Contents |
|---|---|---|
| `few_shot_examples.json` | JSON object keyed by category | Up to 10 examples per category, sorted by score, each with the prompt, the poor output, the preferred output and a timestamp |
| `feedback_training_data.jsonl` | One JSON object per line | OpenAI fine-tuning format — a `messages` array plus a `metadata` object |

`CLAUDE.md` states these are git-ignored. **They are not** — neither name appears in
`.gitignore`. They hold whatever prompts and responses you pasted in, so they are worth
adding before you use the feedback endpoint. Recorded in
[`internal/known-issues.md`](./internal/known-issues.md).

Only `/provide_feedback` writes them, and nothing in the web interface calls it, so in
practice they stay absent unless you post to the endpoint yourself — see
[`api.md`](./api.md).
