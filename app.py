__version__ = "1.3.0"

from flask import Flask, render_template, request, jsonify
import openai
import language_tool_python
import os
import json
import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Files for storing feedback and training data
FEEDBACK_FILE = 'feedback_training_data.jsonl'
EXAMPLES_FILE = 'few_shot_examples.json'

# Configure OpenAI client
try:
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    # Test the connection
    if not os.getenv('OPENAI_API_KEY') or os.getenv('OPENAI_API_KEY') == 'your-openai-api-key-here':
        raise ValueError("OpenAI API key not set. Please set OPENAI_API_KEY in your .env file")
except Exception as e:
    print(f"Error configuring OpenAI client: {e}")
    client = None

def load_few_shot_examples():
    """Load examples for few-shot learning"""
    try:
        if os.path.exists(EXAMPLES_FILE):
            with open(EXAMPLES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading examples: {e}")
    return {}

def save_few_shot_examples(examples):
    """Save examples for few-shot learning"""
    try:
        with open(EXAMPLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(examples, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving examples: {e}")

def get_openai_response_with_examples(system_message, user_message, category, max_tokens=150):
    """Enhanced helper function with few-shot examples"""
    if not client:
        return "Error: OpenAI client not configured"
    
    try:
        # Load examples for this category
        examples = load_few_shot_examples()
        category_examples = examples.get(category, [])
        
        # Build messages with examples
        messages = [{"role": "system", "content": system_message}]
        
        # Add few-shot examples
        for example in category_examples[-3:]:  # Use last 3 examples
            messages.extend([
                {"role": "user", "content": example["input"]},
                {"role": "assistant", "content": example["preferred_output"]}
            ])
        
        # Add the actual query
        messages.append({"role": "user", "content": user_message})
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

def save_training_data_for_finetuning(prompt, response, feedback, category):
    """Save training data in OpenAI fine-tuning format"""
    training_example = {
        "messages": [
            {"role": "system", "content": f"You are an expert at evaluating {category}."},
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": feedback.get('corrected_response', response)}
        ],
        "metadata": {
            "category": category,
            "original_response": response,
            "feedback_score": feedback.get('score', 0),
            "timestamp": datetime.datetime.now().isoformat()
        }
    }
    
    try:
        with open(FEEDBACK_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(training_example) + '\n')
    except Exception as e:
        print(f"Error saving training data: {e}")

def get_openai_response(system_message, user_message, max_tokens=150):
    """Helper function to get OpenAI response with error handling"""
    if not client:
        return "Error: OpenAI client not configured"
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}
            ],
            max_tokens=max_tokens,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html', api_configured=client is not None)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    prompt = data.get('prompt', '').strip()
    responses = [resp.strip() for resp in data.get('responses', []) if resp.strip()]
    
    if not prompt or not responses:
        return jsonify({'error': 'Please provide both a prompt and at least one response'}), 400
    
    # Map index to letter for response labels
    idx_to_letter = {0: 'A', 1: 'B', 2: 'C'}
    
    # Initialize result containers
    evaluations = []
    spell_checks = []
    localization_checks = []
    grammar_checks = []
    american_units_checks = []
    conciseness_checks = []
    truthfulness_checks = []
    satisfaction_comparisons = []
    
    # Initialize language tools
    tool = language_tool_python.LanguageTool('en-AU')
    
    try:
        # Process each response
        for idx, resp in enumerate(responses):
            letter = idx_to_letter.get(idx, str(idx+1))
            
            # Instruction following evaluation
            follow_prompt = (
                f"Evaluate how well the following response follows the given prompt. "
                f"Categorize it as one of: Fully following, Partially following, or Not following. "
                f"Provide ONLY the category.\n\nPrompt: {prompt}\n\nResponse: {resp}"
            )
            follow_eval = get_openai_response(
                "You are an expert at evaluating instruction following.",
                follow_prompt,
                30
            )
            evaluations.append({
                'response': letter,
                'evaluation': follow_eval.strip()
            })

            # Spell check
            # words = resp.split()
            # misspelled = [word for word in words if not spell.check(word) and not any(c in word for c in "!\"#$%&'()*+,./:;<=>?@[\\]^_`{|}~")]
            # spell_checks.append({
            #    'response': letter,
            #    'errors': misspelled,
            #    'has_errors': len(misspelled) > 0
            #})

            # Localization analysis
            localization_prompt = f"Analyze the following text for Australian English (en_AU) localization. Determine if it's over-localized (uses too much Aussie slang or spelling), under-localized (references American culture, businesses or government), or appropriately localized. Provide ONLY a numerical score (0-100) for over-localized and under-localized.\n\nText: {resp}"
            localization_analysis = get_openai_response(
                "You are an expert in Australian English localization.",
                localization_prompt,
                150
            )
            localization_checks.append({
                'response': letter,
                'analysis': localization_analysis
            })

            # Grammar check
            grammar_matches = tool.check(resp)
            grammar_errors = []
            if grammar_matches:
                errors = [f"{match.message} (at position {match.offset})" for match in grammar_matches if "American English" in match.message]
                grammar_errors = errors
            
            grammar_checks.append({
                'response': letter,
                'errors': grammar_errors,
                'has_errors': len(grammar_errors) > 0
            })

            # American units check
            american_units = ['lbs', 'pounds', 'feet', 'inches', 'miles', 'yards', 'fahrenheit', 'gallons', 'ounces', 'tons', 'pints', 'quarts']
            found_units = [unit for unit in american_units if unit in resp.lower()]
            american_units_checks.append({
                'response': letter,
                'units': found_units,
                'has_units': len(found_units) > 0
            })

            # Conciseness check
            conciseness_prompt = (
                "Evaluate the conciseness of the following text. "
                "Rate it as one of: Bad, Acceptable, or Good. "
                "If the rating is Bad or Acceptable, also state if it should be longer or shorter. "
                "Respond ONLY with the rating and, if needed, the suggestion (e.g., 'Bad, should be shorter').\n\nText: " + resp
            )
            conciseness_analysis = get_openai_response(
                "You are an expert in text analysis and conciseness evaluation.",
                conciseness_prompt,
                30
            )
            conciseness_checks.append({
                'response': letter,
                'evaluation': conciseness_analysis.strip()
            })

            # Truthfulness check
            truthfulness_prompt = f"Compare the following response to the original prompt and determine if it is Not Truthful, Partially Truthful, or Truthful. Provide ONLY one of the previous three options.\n\nPrompt: {prompt}\n\nResponse: {resp}"
            truthfulness_analysis = get_openai_response(
                "You are an expert in evaluating the truthfulness of text responses.",
                truthfulness_prompt,
                50
            )
            truthfulness_checks.append({
                'response': letter,
                'evaluation': truthfulness_analysis.strip()
            })
        
        # Satisfaction comparison between responses
        if len(responses) >= 2:
            for q in range(len(responses)):
                for j in range(q+1, len(responses)):
                    left_letter = idx_to_letter.get(q, str(q+1))
                    right_letter = idx_to_letter.get(j, str(j+1))
                    comparison_prompt = (
                        f"Compare the following two responses to the prompt. "
                        f"State which is better for satisfaction by responding ONLY with one of these options: {left_letter} Much Better, {left_letter} Better, {left_letter} Slightly Better, Same, {right_letter} Slightly Better, {right_letter} Better, {right_letter} Much Better.\n\n"
                        f"Prompt: {prompt}\n\nResponse {left_letter}: {responses[q]}\n\nResponse {right_letter}: {responses[j]}"
                    )
                    comparison_result = get_openai_response(
                        "You are an expert in comparing text responses for satisfaction and quality.",
                        comparison_prompt,
                        50
                    )

                    # Get evaluation details for reasoning
                    left_info = {
                        'spelling': next((item for item in spell_checks if item['response'] == left_letter), {}),
                        'following': next((item for item in evaluations if item['response'] == left_letter), {}),
                        'truth': next((item for item in truthfulness_checks if item['response'] == left_letter), {}),
                        'concise': next((item for item in conciseness_checks if item['response'] == left_letter), {})
                    }
                    right_info = {
                        'spelling': next((item for item in spell_checks if item['response'] == right_letter), {}),
                        'following': next((item for item in evaluations if item['response'] == right_letter), {}),
                        'truth': next((item for item in truthfulness_checks if item['response'] == right_letter), {}),
                        'concise': next((item for item in conciseness_checks if item['response'] == right_letter), {})
                    }
                    
                    reason_prompt = (
                        f"Given the following comparison result for two responses to a prompt, explain in 1-2 sentences why the result was given. You MUST include the word 'overall' in the last sentence."
                        f"Include if either response had spelling errors, did not follow the prompt, was not truthful, or was not concise enough.\n"
                        f"Prompt: {prompt}\n"
                        f"Comparison: Response {left_letter} vs Response {right_letter}: {comparison_result}\n"
                        f"Response {left_letter} details: {left_info}\n"
                        f"Response {right_letter} details: {right_info}\n"
                        f"Be concise and specific."
                    )
                    reason = get_openai_response(
                        "You are an expert at explaining grading decisions for AI responses.",
                        reason_prompt,
                        80
                    )
                    
                    satisfaction_comparisons.append({
                        'left_response': left_letter,
                        'right_response': right_letter,
                        'comparison': comparison_result.strip(),
                        'reason': reason.strip()
                    })

        return jsonify({
            'success': True,
            'results': {
                'evaluations': evaluations,
                'spell_checks': spell_checks,
                'localization_checks': localization_checks,
                'grammar_checks': grammar_checks,
                'american_units_checks': american_units_checks,
                'conciseness_checks': conciseness_checks,
                'truthfulness_checks': truthfulness_checks,
                'satisfaction_comparisons': satisfaction_comparisons
            }
        })
    
    except Exception as e:
        return jsonify({'error': f'An error occurred during analysis: {str(e)}'}), 500

@app.route('/provide_feedback', methods=['POST'])
def provide_feedback():
    """Provide feedback to improve OpenAI model responses"""
    try:
        data = request.get_json()
        category = data.get('category')  # e.g., 'instruction_following', 'truthfulness'
        original_prompt = data.get('original_prompt')
        original_response = data.get('original_response')
        corrected_response = data.get('corrected_response')
        feedback_score = data.get('score', 0)  # 1-5 rating
        
        # Save as few-shot example for immediate improvement
        examples = load_few_shot_examples()
        if category not in examples:
            examples[category] = []
        
        examples[category].append({
            "input": original_prompt,
            "poor_output": original_response,
            "preferred_output": corrected_response,
            "score": feedback_score,
            "timestamp": datetime.datetime.now().isoformat()
        })
        
        # Keep only the best examples (top 10 by score)
        examples[category] = sorted(examples[category], key=lambda x: x.get('score', 0), reverse=True)[:10]
        save_few_shot_examples(examples)
        
        # Save for potential fine-tuning
        save_training_data_for_finetuning(
            original_prompt, 
            original_response, 
            {
                'corrected_response': corrected_response,
                'score': feedback_score
            }, 
            category
        )
        
        return jsonify({
            'success': True, 
            'message': f'Feedback saved. Model will now use better examples for {category}.'
        })
    
    except Exception as e:
        return jsonify({'error': f'Failed to process feedback: {str(e)}'}), 500

@app.route('/analyze_improved', methods=['POST'])
def analyze_improved():
    """Enhanced analysis using few-shot learning from feedback"""
    data = request.get_json()
    prompt = data.get('prompt', '').strip()
    responses = [resp.strip() for resp in data.get('responses', []) if resp.strip()]
    
    if not prompt or not responses:
        return jsonify({'error': 'Please provide both a prompt and at least one response'}), 400
    
    idx_to_letter = {0: 'A', 1: 'B', 2: 'C'}
    evaluations = []
    
    try:
        for idx, resp in enumerate(responses):
            letter = idx_to_letter.get(idx, str(idx+1))
            
            # Use improved function with examples
            follow_prompt = (
                f"Evaluate how well the following response follows the given prompt. "
                f"Categorize it as one of: Fully following, Partially following, or Not following. "
                f"Provide ONLY the category.\n\nPrompt: {prompt}\n\nResponse: {resp}"
            )
            
            # Use the enhanced function with few-shot examples
            follow_eval = get_openai_response_with_examples(
                "You are an expert at evaluating instruction following. Learn from the examples below.",
                follow_prompt,
                "instruction_following",
                30
            )
            
            evaluations.append({
                'response': letter,
                'evaluation': follow_eval.strip(),
                'improved': True  # Flag to show this used improved analysis
            })
        
        return jsonify({
            'success': True,
            'results': {
                'evaluations': evaluations,
                'improvement_note': 'This analysis used machine learning from your previous feedback!'
            }
        })
    
    except Exception as e:
        return jsonify({'error': f'An error occurred during improved analysis: {str(e)}'}), 500

@app.route('/export_training_data', methods=['GET'])
def export_training_data():
    """Export training data for fine-tuning"""
    try:
        if not os.path.exists(FEEDBACK_FILE):
            return jsonify({'error': 'No training data available yet'})
        
        # Count training examples
        count = 0
        with open(FEEDBACK_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    count += 1
        
        return jsonify({
            'success': True,
            'message': f'Training data ready: {count} examples in {FEEDBACK_FILE}',
            'file_path': FEEDBACK_FILE,
            'instructions': 'You can use this file with OpenAI fine-tuning API: openai api fine_tuning.jobs.create -t ' + FEEDBACK_FILE
        })
    
    except Exception as e:
        return jsonify({'error': f'Failed to export training data: {str(e)}'}), 500

if __name__ == '__main__':
    # Debug mode exposes the Werkzeug debugger, which allows arbitrary code
    # execution. It stays off unless explicitly opted into via FLASK_DEBUG.
    debug = os.getenv('FLASK_DEBUG', '').lower() in ('1', 'true', 'yes', 'on')
    host = os.getenv('FLASK_HOST', '127.0.0.1')
    port = int(os.getenv('FLASK_PORT', '5000'))
    app.run(debug=debug, host=host, port=port)
