# aibot — FAQ

### Which of the four scripts should I run?

`app.py`. It is the only one with a readable results view, the only one that shows the
truthfulness verdict, and the only one under active development. The desktop scripts are
earlier iterations of the same idea — see [`architecture.md`](./architecture.md).

Use `fine_tune_checker.py` only if the text must not leave your machine.

### What does it cost?

Four OpenAI calls per response plus two per pair: 4 calls for one response, 10 for two,
18 for three. Each is capped between 30 and 150 output tokens, and the input is your
prompt and responses. On `gpt-3.5-turbo` a three-response run is a fraction of a cent.

`fine_tune_checker.py` costs nothing — it runs against local Ollama.

### Does my text leave my machine?

With the OpenAI backend, yes: the full prompt and every response are sent to OpenAI on
every call. With `fine_tune_checker.py`, no.

In both cases LanguageTool runs locally, though the package downloads its runtime from
`languagetool.org` the first time.

### How accurate are the scores?

Two very different answers depending on the check.

Grammar and American units are deterministic local checks. They are accurate about what
they measure, which is narrower than their names: grammar is filtered to Americanisms
only, and units are matched as substrings, so `pounds` fires inside `compounds`.

The other four are single model calls with a small answer space. They are opinions, and
`temperature=0.3` means a borderline case can move between runs. Truthfulness in
particular has no ground truth to check against — the model is judging consistency with
the prompt, not fact.

[`usage.md`](./usage.md) has the check-by-check table. Read it before quoting a number.

### Why does the localisation result look different every time?

The prompt asks for "ONLY a numerical score (0-100) for over-localized and
under-localized" without saying how to format two numbers. The model picks a format each
time. It is the least structured output in the tool.

### Why is there no spelling column in the web results?

The spell check is commented out in `app.py`. The field is still in the JSON response,
always empty, and is still passed into the prompt that writes the comparison reasons — so
a reason that mentions spelling is not grounded in anything.
[`internal/known-issues.md`](./internal/known-issues.md) covers it.

### Can I use a different model?

Not without editing source. Model names are literals in five files; there is no
environment variable for them. [`configuration.md`](./configuration.md) lists where each
one lives.

### Is the fine-tuning part usable?

The plumbing works — `/provide_feedback` writes valid OpenAI fine-tuning rows, and
`/export_training_data` gives you the command to submit them. What is missing is any way
to reach it: the interface has no feedback controls, so you have to post to the endpoint
yourself. [`api.md`](./api.md) shows how.

### Why does it say Australian English everywhere?

The tool was built to review model output against an Australian style guide. That is why
the grammar filter looks for Americanisms, the unit list is imperial-to-metric, and the
localisation prompt asks about Aussie slang. Adapting it to another locale means changing
`LanguageTool('en-AU')`, `enchant.Dict("en_AU")`, the unit list and the localisation
prompt, in each of the four files that has them.

### Is it safe to run?

On localhost, for yourself, yes. `app.py` runs with `debug=True`, which means the Werkzeug
debugger — and therefore arbitrary code execution from a browser — on any unhandled
exception. It is bound to `127.0.0.1`, so that is only reachable from your own machine.
Do not change the host without turning debug off first. A fix branch exists and is
unmerged; see [`internal/known-issues.md`](./internal/known-issues.md).

### Are there tests?

No. `test_api_key.py` and `test_openai.py` are connectivity diagnostics, not a test suite,
and both currently fail against a working key. There is no CI, no linter and no formatter
configured.
