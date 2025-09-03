# AI Fine-Tune Checker (OpenAI Version)

This application has been converted from using Ollama to using the OpenAI API for AI-powered text analysis.

## Setup Instructions

### 1. Install Required Dependencies

Make sure you have the following Python packages installed:

```bash
pip install openai python-dotenv sentence-transformers pyenchant language-tool-python tkinter
```

### 2. Configure OpenAI API Key

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Edit the `.env` file and replace `your-openai-api-key-here` with your actual OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

3. Get your OpenAI API key from: https://platform.openai.com/api-keys

### 3. Run the Application

```bash
python fine_tune_checker_openai.py
```

## Features

The application provides the following AI-powered analysis features:

- **Similarity Analysis**: Uses sentence transformers to check how well responses follow the prompt
- **Spell Check**: Australian English spell checking
- **Localization Analysis**: Evaluates Australian English localization using OpenAI GPT-5-mini
- **Grammar Check**: Australian English grammar checking
- **American Units Detection**: Identifies American units that should be converted to metric
- **Conciseness Evaluation**: Rates response conciseness using OpenAI GPT-5-mini
- **Truthfulness Check**: Evaluates response truthfulness using OpenAI GPT-5-mini
- **Response Comparison**: Compares multiple responses for satisfaction using OpenAI GPT-5-mini

## Changes from Ollama Version

- Replaced `ollama` package with `openai` package
- Added environment variable support with `python-dotenv`
- Added error handling for API failures
- Created helper function for consistent API calls
- Uses GPT-5-mini model for all AI evaluations
- Added API key validation

## Usage

1. Enter your prompt in the text area
2. Enter up to 3 responses in the response text areas (leave empty to skip)
3. Click "Store and Display" to run the analysis
4. Review the results in popup dialogs

## Cost Considerations

This application uses OpenAI's GPT-5-mini model, which incurs usage costs. Each analysis may make multiple API calls depending on the number of responses being analyzed. Monitor your OpenAI usage to avoid unexpected charges.

## Troubleshooting

- **"OpenAI API key not set" error**: Make sure your `.env` file contains a valid OpenAI API key
- **Import errors**: Ensure all required packages are installed in your Python environment
- **API errors**: Check your internet connection and verify your OpenAI API key is valid and has sufficient credits
