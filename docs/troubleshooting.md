# aibot — Troubleshooting

## `test_api_key.py` says the key is invalid but it is not

The most likely message is `❌ Other error:` followed by an unsupported-parameter
complaint about `max_tokens`.

Both diagnostics request `gpt-5-mini` and pass `max_tokens`. The GPT-5 family does not
accept that parameter on the Chat Completions endpoint — it wants `max_completion_tokens`
— so the request is rejected before the key is ever really exercised, and the broad
`except Exception` prints a failure. A budget of 5 or 10 tokens would also be consumed
entirely by reasoning tokens even if the parameter were accepted, leaving empty content.

Nothing here tells you your key is bad. To actually check it, run `python app.py` and
submit a one-response analysis, or edit the model in the script to `gpt-3.5-turbo` — the
model the applications actually use. Recorded in
[`internal/known-issues.md`](./internal/known-issues.md).

## The page loads with a banner about the API key

`app.py` could not construct a client. Three causes, in order of likelihood:

- No `.env` in the directory you ran `python app.py` from. `load_dotenv()` looks relative
  to the working directory, not to the script.
- `.env` contains the literal `your-openai-api-key-here`, which is treated as unset.
- The variable is spelled something other than `OPENAI_API_KEY`.

The app deliberately starts anyway. The form still submits; every model-backed check comes
back as `Error: OpenAI client not configured`.

## Every result cell says `Error: ...`

The OpenAI helper catches exceptions and returns the text of the error as the verdict, so
the message in the table is the real one. Common ones:

| Message contains | Cause |
|---|---|
| `insufficient_quota` | The account has no credit. Billing, not the key |
| `model_not_found` | The account has no access to `gpt-3.5-turbo` |
| `rate limit` | Ten to eighteen calls go out per analysis with no backoff or retry |
| `Connection error` | No network, or a proxy intercepting TLS |

## The first analysis takes minutes, then later ones are fast

`language_tool_python` downloads a bundled LanguageTool and a Java runtime the first time
`LanguageTool('en-AU')` is constructed — a few hundred megabytes, with no progress shown
in the browser. It is cached afterwards.

If it fails, the error mentions Java or a download; installing a JRE and re-running is the
fix.

## Memory climbs the longer the app runs

Each `/analyze` constructs a new `LanguageTool` and never closes it, so every analysis
leaves a Java server process behind. Restart the app to clear them. This is a real leak,
not a misreading — see [`internal/known-issues.md`](./internal/known-issues.md).

## `ImportError: The 'enchant' C library was not found`

`pyenchant` needs the native Enchant library. `apt install libenchant-2-2` on Debian and
Ubuntu, `brew install enchant` on macOS; Windows wheels bundle it.

Only the desktop scripts need it, and `fine_tune_checker_openai.py` imports it without
using it — so if that is the script failing, deleting the import is enough.

## `ollama` connection refused, or the model is missing

`fine_tune_checker.py` calls `llama3.1:8b` directly. `ollama serve` must be running and
`ollama pull llama3.1:8b` must have completed. The name is hardcoded in four live call
sites, so a different local model requires editing the file.

## The desktop window freezes while analysing

Expected. The analysis runs on the Tkinter main loop with no threading, so the window is
unresponsive until every call returns. It is not hung.

## Results appear one message box at a time and truthfulness never appears

Also expected, and half of it is a bug. The desktop scripts show results as a sequence of
message boxes you dismiss in turn. Truthfulness is computed — at the cost of one model
call per response — and then never displayed by any of the three. Recorded in
[`internal/known-issues.md`](./internal/known-issues.md).

## The export button always says there is no training data

`feedback_training_data.jsonl` is only written by `POST /provide_feedback`, and nothing in
the interface calls that endpoint. Until you post to it yourself the file does not exist.
[`api.md`](./api.md) has a working `curl` invocation.

## Grammar finds nothing on text that clearly has errors

By design, though the label hides it. The grammar check keeps only LanguageTool matches
whose message mentions "American English" and discards the rest. It is an Americanism
detector. [`usage.md`](./usage.md) has the full table of what each check measures.
