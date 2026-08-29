# aibot — Quickstart

The shortest path is the Flask app with the OpenAI backend. It needs Python, an API key,
and one `pip install`. Budget five minutes, most of it waiting for
`language-tool-python` to download its Java runtime the first time you run an analysis.

## 1. Install

```bash
git clone https://github.com/willtheorangeguy/aibot.git
cd aibot
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install flask openai language-tool-python python-dotenv
```

Those four are all the web app imports. `requirements.txt` also lists
`sentence-transformers`, `pyenchant` and `ollama`, which only the desktop scripts need —
see [`installation.md`](./installation.md) if you want those.

## 2. Configure

Create `.env` in the repository root:

```ini
OPENAI_API_KEY=sk-your-real-key
```

There is no `.env.example` in the repository, so this file is the whole configuration.

## 3. Run

```bash
python app.py
```

Open <http://127.0.0.1:5000/>. If the key is missing or still the placeholder string
`your-openai-api-key-here`, the page loads with a banner saying so rather than failing —
the analysis calls will then return errors.

## 4. Analyse something

Paste the prompt a model was given, then one to three of its answers. Press **Analyze**.

A run against two responses takes roughly ten to twenty seconds and makes **10 OpenAI
calls** — four per response, plus two per pair. Three responses is 18. Watch the terminal rather than the page
if it seems stuck; errors from individual calls are returned as result strings beginning
`Error:` rather than raised.

## What success looks like

Seven result tables: instruction following, localisation, grammar, American units,
conciseness, truthfulness, and satisfaction comparison. The last one carries a written
reason for each pairing.

An empty **Grammar** or **American units** table means those checks found nothing, which
is the common case for short text — not that they failed.

## Next

- [`usage.md`](./usage.md) — what each of the six checks actually measures, which is
  narrower than the headings suggest.
- [`configuration.md`](./configuration.md) — switching model, and where feedback data lands.
