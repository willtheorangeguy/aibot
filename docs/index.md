# aibot — Documentation

`aibot` grades AI model responses. You give it the prompt a model was asked and one to
three candidate answers; it returns six per-response checks and a head-to-head comparison
of every pair. There are four entry points over the same idea — one Flask web app and
three Tkinter desktop scripts — differing in backend and in which checks are enabled.

```text
aibot/
├── app.py                       Flask web app — OpenAI backend, the primary interface
├── templates/index.html         its single page: form, results tables, export button
├── fine_tune_checker.py         desktop, Ollama backend, local embedding similarity
├── fine_tune_checker_openai.py  desktop, OpenAI backend, spell check disabled
├── fine_tune_checker_web.py     desktop, OpenAI backend, spell check enabled
├── test_api_key.py              diagnostic: is OPENAI_API_KEY present and valid
├── test_openai.py               diagnostic: can we reach the API at all
└── requirements.txt             seven unpinned dependencies
```

## Pages

| Page | What it covers |
|---|---|
| [Quickstart](./quickstart.md) | Nothing installed to a first set of scores |
| [Installation](./installation.md) | Every path, including the two awkward native dependencies |
| [Configuration](./configuration.md) | `.env`, models, the runtime data files |
| [Usage](./usage.md) | What each check measures and how to read the output |
| [API](./api.md) | The four Flask routes and the OpenAI calls made per analysis |
| [Architecture](./architecture.md) | The four entry points, what they share, and how they diverged |
| [Troubleshooting](./troubleshooting.md) | Concrete errors and what causes them |
| [FAQ](./faq.md) | Cost, privacy, accuracy, which script to run |
| [Roadmap](./roadmap.md) | Known limitations and what would need doing |

Defects found while writing these pages are recorded in
[`internal/known-issues.md`](./internal/known-issues.md) and were deliberately not fixed.
