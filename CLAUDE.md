# CLAUDE.md

## Project Overview

AI Response Fine-Tune Checker — a suite of Python tools for evaluating and fine-tuning AI model responses. Supports OpenAI API and local Ollama backends with both web (Flask) and desktop (Tkinter) interfaces. Evaluates responses on instruction following, Australian English localization, grammar, unit conversion, conciseness, and truthfulness.

## Repository Structure

```
aibot/
├── app.py                      # Flask web application (primary)
├── fine_tune_checker.py         # Desktop app using local Ollama models
├── fine_tune_checker_openai.py  # Desktop app using OpenAI API
├── fine_tune_checker_web.py     # Web-oriented OpenAI checker
├── test_api_key.py              # OpenAI API key validation utility
├── test_openai.py               # OpenAI connection test
├── requirements.txt             # Python dependencies
├── README.md                    # Legacy documentation
├── README.new.md                # Primary documentation
└── .gitignore                   # Python/ML standard ignores
```

Flat structure — no subdirectories, no build system, no CI/CD.

## Development Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Requires a `.env` file with `OPENAI_API_KEY` for OpenAI-based tools. For local models, install and run Ollama separately.

## Running the Application

- **Web app**: `python app.py` (Flask, runs on localhost:5000)
- **Desktop (OpenAI)**: `python fine_tune_checker_openai.py`
- **Desktop (local)**: `python fine_tune_checker.py` (requires Ollama running)

## Key Dependencies

- `flask` — web framework
- `openai` — OpenAI API client
- `language-tool-python` — grammar checking
- `sentence-transformers` — semantic similarity
- `pyenchant` — spell checking
- `ollama` — local model inference
- `python-dotenv` — environment variable management

## Runtime Data Files

These are generated at runtime and git-ignored:
- `feedback_training_data.jsonl` — collected training feedback
- `few_shot_examples.json` — few-shot prompt examples

## Code Conventions

- Python 3.8+ compatibility
- No automated tests or linting configured
- No type hints used in existing code
- Functions tend to be long; follow existing patterns when modifying
- Environment variables loaded via `python-dotenv`
- Never commit `.env` or API keys

## Commit Message Style

Format: `type(scope): description` (e.g., `feat(auth): add upload functionality`, `docs: add docs`)
