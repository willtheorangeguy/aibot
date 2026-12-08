<!-- Logo -->
<h1 align="center">aibot</h1>

<!-- Tagline -->
<h4 align="center">A grader for AI model responses — instruction following, Australian English, units, conciseness and truthfulness, in a browser or on the desktop.</h4>

<!-- Badges -->
<div align="center">
  <!-- Issues -->
  <img alt="GitHub Issues" src="https://img.shields.io/github/issues/willtheorangeguy/aibot">
  <!-- Pull Requests -->
  <img alt="GitHub Pull Requests" src="https://img.shields.io/github/issues-pr/willtheorangeguy/aibot">
</div>

<!-- Nav -->
<p align="center">
  <a href="#key-features">Key Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#documentation">Documentation</a> •
  <a href="#support">Support</a> •
  <a href="#contributing">Contributing</a> •
  <a href="#license">License</a>
</p>

Paste a prompt and up to three candidate responses. Each response is scored on six axes, and where there is more than one, every pair is compared head to head with a written reason for the call.

It was built for reviewing model output against an Australian English style guide, so the localisation and unit checks look for Americanisms specifically.

## Key Features

* Six checks per response — instruction following, localisation, grammar, American units, conciseness and truthfulness.
* Pairwise comparison of every response against every other, each with a one-sentence justification.
* A Flask web interface (`app.py`) that renders the results as tables, and two Tkinter desktop variants.
* Two backends: the OpenAI API, or a local [Ollama](https://ollama.com/) model with no data leaving the machine.
* Deterministic checks (grammar, units) run locally regardless of backend, so they cost nothing and cannot hallucinate.
* A feedback endpoint that stores corrections as few-shot examples and as an OpenAI fine-tuning `.jsonl`.

## Installation

```bash
pip install -r requirements.txt
echo "OPENAI_API_KEY=sk-..." > .env
```

`docs/installation.md` covers the Ollama path, the `pyenchant` native dependency, and the Java runtime that `language-tool-python` downloads on first use.

## Usage

```bash
python app.py
```

Open <http://127.0.0.1:5000/>, paste a prompt and one to three responses, and press **Analyze**.

For the desktop version, `python fine_tune_checker_openai.py` (OpenAI) or `python fine_tune_checker.py` (Ollama).

Each application script records its release in `__version__` at the top of the file. Update all four scripts to match the release tag before creating it (for example, `1.3.0` for `v1.3.0`).

## Documentation

Full documentation lives in [`docs/`](docs/index.md):
[Quickstart](docs/quickstart.md) · [Installation](docs/installation.md) · [Usage](docs/usage.md) · [Configuration](docs/configuration.md) · [API](docs/api.md) · [Architecture](docs/architecture.md) · [Troubleshooting](docs/troubleshooting.md) · [FAQ](docs/faq.md) · [Roadmap](docs/roadmap.md)

> **Read [`docs/roadmap.md`](docs/roadmap.md) before trusting a score.** Several checks measure something narrower than their label suggests, and one of the four entry points grades instruction following by a method that does not measure it.

## Support

File an [issue](https://github.com/willtheorangeguy/aibot/issues/new/choose).

## Contributing

Contributions welcome. See the org-wide [Contributing Guide](https://github.com/willtheorangeguy/.github/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/willtheorangeguy/.github/blob/main/CODE_OF_CONDUCT.md).

## License

MIT — see [`LICENSE.md`](LICENSE.md).

Responses you paste in are sent to whichever backend you configured. With the OpenAI backend that means OpenAI; with Ollama it stays on your machine.
