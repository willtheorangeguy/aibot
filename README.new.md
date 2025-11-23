# AI Response Fine-Tune Checker

A suite of tools for evaluating and fine-tuning AI model responses, supporting both OpenAI API and local models.

## Table of Contents

- [Background](#background)
- [Install](#install)
- [Usage](#usage)
- [Contributing](#contributing)
- [License](#license)

## Background

This project provides a comprehensive set of tools designed to evaluate and improve the quality of AI-generated text. It allows users to assess AI model responses against various criteria including instruction following, Australian English localization, grammar, American unit usage, conciseness, and truthfulness.

The project features multiple interfaces and model backends:
*   **Web Application (`app.py`)**: A Flask-based web interface utilizing the OpenAI API for evaluations. It includes a feedback mechanism to save user-corrected responses as few-shot examples and training data, facilitating iterative improvement and fine-tuning of OpenAI models.
*   **Desktop Applications (`fine_tune_checker.py`, `fine_tune_checker_openai.py`)**: Two Tkinter-based desktop applications.
    *   `fine_tune_checker.py` uses local models such as `SentenceTransformer` for semantic similarity, `enchant` for spell checking, and `ollama` for localization, conciseness, and truthfulness checks.
    *   `fine_tune_checker_openai.py` (and its duplicate `fine_tune_checker_web.py`) provides similar evaluation capabilities but leverages the OpenAI API for its assessments.

The goal is to empower users to systematically analyze AI outputs, provide targeted feedback, and generate fine-tuning datasets to enhance model performance and alignment with specific requirements.

## Install

### Prerequisites

*   Python 3.8+
*   `pip` (Python package installer)
*   For `fine_tune_checker.py`: [Ollama](https://ollama.com/) must be installed and running if you intend to use local models for certain evaluations.

### Steps

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/willtheorangeguy/aibot.git
    cd aibot
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    # On Windows
    venv\Scripts\activate
    # On macOS/Linux
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up OpenAI API Key (for `app.py` and `fine_tune_checker_openai.py`)**:
    Create a `.env` file in the root directory of the project and add your OpenAI API key:
    ```
    OPENAI_API_KEY="your-openai-api-key-here"
    ```
    Replace `"your-openai-api-key-here"` with your actual OpenAI API key.

## Usage

### Web Application (app.py)

To run the Flask web application:

```bash
python app.py
```

Open your web browser and navigate to `http://127.0.0.1:5000/`.

*   **Analysis**: Input a prompt and multiple AI responses to get evaluations on various criteria.
*   **Feedback**: Provide feedback on responses to generate few-shot examples and training data for OpenAI model fine-tuning.
*   **Export Training Data**: Access a `/export_training_data` endpoint to get instructions and the file path for the generated training data, which can be used with the OpenAI fine-tuning API.

### Desktop Applications

#### Using Local Models (fine_tune_checker.py)

Ensure Ollama is running if you want to use local models for specific checks.

```bash
python fine_tune_checker.py
```

This will open a Tkinter GUI where you can input prompts and responses for evaluation using local SentenceTransformer, enchant, language-tool-python, and Ollama models.

#### Using OpenAI API (fine_tune_checker_openai.py)

Ensure your `OPENAI_API_KEY` is set in the `.env` file.

```bash
python fine_tune_checker_openai.py
```

This will open a Tkinter GUI for prompt and response evaluation, leveraging the OpenAI API for its analysis.

### Utility Scripts

*   **Test OpenAI API Key (`test_api_key.py`)**:
    ```bash
    python test_api_key.py
    ```
    Checks if your OpenAI API key is correctly configured and valid.

*   **Test OpenAI Connection (`test_openai.py`)**:
    ```bash
    python test_openai.py
    ```
    Performs a simple test request to the OpenAI API to confirm connectivity.

## Contributing

Contributions are welcome! If you have suggestions for improvements, new features, or bug fixes, please open an issue or submit a pull request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
