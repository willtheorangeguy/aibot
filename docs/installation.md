# aibot — Installation

## Prerequisites

- **Python 3.8 or newer.** No version is pinned anywhere; 3.8 is what `CLAUDE.md` claims
  and nothing in the code needs more.
- **A Java runtime**, for `language-tool-python`. You do not install this yourself — the
  package downloads a bundled LanguageTool and starts it as a local server the first time
  `LanguageTool('en-AU')` is constructed. The first analysis is therefore much slower than
  the rest, and the download is a few hundred megabytes.
- **An OpenAI API key**, for everything except `fine_tune_checker.py`.
- **[Ollama](https://ollama.com/) running locally with `llama3.1:8b` pulled**, for
  `fine_tune_checker.py` only.

## The dependency list

`requirements.txt` is seven unpinned lines:

```text
flask
openai
language-tool-python
python-dotenv
sentence-transformers
pyenchant
ollama
```

Nothing carries a version constraint, so two installs a month apart can produce different
libraries. That is recorded in [`internal/known-issues.md`](./internal/known-issues.md).

It is also the union of what all four entry points need, not what any one of them needs.
If you only want the web app, four packages are enough:

```bash
pip install flask openai language-tool-python python-dotenv
```

## The two awkward ones

**`pyenchant`** wraps the C library Enchant, and the wheel does not always carry it. On
Windows the wheels are self-contained; on Linux you generally need the system package
first (`apt install libenchant-2-2`), and on macOS `brew install enchant`. The error when
it is missing is `ImportError: The 'enchant' C library was not found`.

Only `fine_tune_checker.py` and `fine_tune_checker_web.py` actually use it.
`fine_tune_checker_openai.py` imports it but its spell-check block is commented out, so
that script requires the library and does nothing with it — see
[`internal/known-issues.md`](./internal/known-issues.md).

**`sentence-transformers`** pulls in PyTorch, which is a large download, and downloads the
`all-MiniLM-L6-v2` model on first run. Only `fine_tune_checker.py` uses it. Skip both if
you are not using the Ollama desktop script.

## Full install

```bash
git clone https://github.com/willtheorangeguy/aibot.git
cd aibot
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Then create `.env` — see [`configuration.md`](./configuration.md).

## Ollama path

For `fine_tune_checker.py`, no API key is needed, but Ollama must be serving:

```bash
ollama pull llama3.1:8b
ollama serve
python fine_tune_checker.py
```

The model name is hardcoded in six places in that file — four live calls and two commented
out — rather than read from
configuration, so pulling a different model is not enough to switch.

## Verifying

```bash
python test_api_key.py
```

This is meant to confirm the key works. It currently reports failure even for a valid key
— it requests `gpt-5-mini` with a `max_tokens` argument that model does not accept. See
[`troubleshooting.md`](./troubleshooting.md) before concluding your key is bad.
