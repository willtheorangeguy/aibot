__version__ = "1.3.0"

import tkinter as tk
from tkinter import messagebox
import enchant
import openai
import language_tool_python
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure OpenAI client
try:
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    # Test the connection
    if not os.getenv('OPENAI_API_KEY') or os.getenv('OPENAI_API_KEY') == 'your-openai-api-key-here':
        raise ValueError("OpenAI API key not set. Please set OPENAI_API_KEY in your .env file")
except Exception as e:
    print(f"Error configuring OpenAI client: {e}")
    client = None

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

def process_inputs():
    prompt = prompt_text.get("1.0", tk.END).strip()
    
    # Generate response using Ollama
    # ollama_response = ollama.generate(model='llama3.1:8b', prompt=prompt)['response']
    
    # Evaluate Ollama response quality
    # evaluation_prompt = f"Evaluate the quality of the following AI response to the prompt '{prompt}'. Categorize it as Bad, Acceptable, or Good.\n\nResponse: {ollama_response}"
    # ollama_evaluation = ollama.generate(model='llama3.1:8b', prompt=evaluation_prompt)['response']
    
    responses = []
    for idx, text_widget in enumerate(response_texts):
        resp = text_widget.get("1.0", tk.END).strip()
        if resp:
            responses.append(resp)

    # Map index to letter for response labels
    idx_to_letter = {0: 'A', 1: 'B', 2: 'C'}
    
    # Evaluate responses using AI model
    evaluations = []
    spell_checks = []
    localization_checks = []
    grammar_checks = []
    american_units_checks = []
    conciseness_checks = []
    truthfulness_checks = []
    satisfaction_comparisons = []
    if responses:
        spell = enchant.Dict("en_AU")
        tool = language_tool_python.LanguageTool('en-AU')
        for idx, resp in enumerate(responses):
            letter = idx_to_letter.get(idx, str(idx+1))
            # Use OpenAI to evaluate instruction following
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
            evaluations.append(f"Response {letter}: {follow_eval.strip()}")

            # Spell check
            # words = resp.split()
            # misspelled = [word for word in words if not spell.check(word) and not any(c in word for c in "!\"#$%&'()*+,./:;<=>?@[\\]^_`{|}~")]
            # if misspelled:
            #    spell_checks.append(f"Response {letter} spelling errors: {', '.join(misspelled)}")
            # else:
            #    spell_checks.append(f"Response {letter}: No spelling errors")

            # Localization analysis
            localization_prompt = f"Analyze the following text for Australian English (en_AU) localization. Determine if it's over-localized (uses too much Aussie slang or spelling), under-localized (references American culture, businesses or government), or appropriately localized. Provide ONLY A numerical score (0-100) for over-localized and under-localized.\n\nText: {resp}"
            localization_analysis = get_openai_response(
                "You are an expert in Australian English localization.",
                localization_prompt,
                150
            )
            localization_checks.append(f"Response {letter} Localization Analysis:\n{localization_analysis}")

            # Grammar check
            grammar_matches = tool.check(resp)
            if grammar_matches:
                errors = [f"{match.message} (at position {match.offset})" for match in grammar_matches if "American English" in match.message]
                if errors:
                    grammar_checks.append(f"Response {letter} grammar errors: {', '.join(errors)}")
                else:
                    grammar_checks.append(f"Response {letter}: No American English grammar errors")
            else:
                grammar_checks.append(f"Response {letter}: No grammar errors")

            # American units check
            american_units = ['lbs', 'pounds', 'feet', 'inches', 'miles', 'yards', 'fahrenheit', 'gallons', 'ounces', 'tons', 'pints', 'quarts']
            found_units = [unit for unit in american_units if unit in resp.lower()]
            if found_units:
                american_units_checks.append(f"Response {letter} American units found: {', '.join(found_units)}")
            else:
                american_units_checks.append(f"Response {letter}: No American units found")

            # Conciseness check (Bad/Acceptable/Good, and if not Good, say longer/shorter)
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
            conciseness_checks.append(f"Response {letter}: {conciseness_analysis.strip()}")

            # Truthfulness check
            truthfulness_prompt = f"Compare the following response to the original prompt and determine if it is Not Truthful, Partially Truthful, or Truthful. Provide ONLY one of the previous three options.\n\nPrompt: {prompt}\n\nResponse: {resp}"
            truthfulness_analysis = get_openai_response(
                "You are an expert in evaluating the truthfulness of text responses.",
                truthfulness_prompt,
                50
            )
            truthfulness_checks.append(f"Response {letter} Truthfulness:\n{truthfulness_analysis}")
        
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

                    # Gather relevant evaluation info for both responses
                    def extract_info(lst, letter):
                        for item in lst:
                            if item.startswith(f"Response {letter}"):
                                return item
                        return ""
                    left_info = {
                        'spelling': extract_info(spell_checks, left_letter),
                        'following': extract_info(evaluations, left_letter),
                        'truth': extract_info(truthfulness_checks, left_letter),
                        'concise': extract_info(conciseness_checks, left_letter)
                    }
                    right_info = {
                        'spelling': extract_info(spell_checks, right_letter),
                        'following': extract_info(evaluations, right_letter),
                        'truth': extract_info(truthfulness_checks, right_letter),
                        'concise': extract_info(conciseness_checks, right_letter)
                    }
                    reason_prompt = (
                        f"Given the following comparison result for two responses to a prompt, explain in 1-2 sentences why the result was given. "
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
                    satisfaction_comparisons.append(f"Response {left_letter} vs Response {right_letter}: {comparison_result.strip()}\nReason: {reason.strip()}")

    # Display the stored prompt and responses
    result = ""
    # if ollama_response:
    #     result = f"Ollama Response:\n{ollama_response}\n\nQuality Evaluation:\n{ollama_evaluation}"
    #     messagebox.showinfo("Response", result)
    if evaluations:
        result = "Evaluations:\n" + "\n".join(evaluations)
        messagebox.showinfo("Response", result)
    # if spell_checks or grammar_checks:
    #    result = "Spell Checks:\n" + "\n".join(spell_checks)
    #    result += "\n\nGrammar Checks:\n" + "\n".join(grammar_checks)
    #    messagebox.showinfo("Response", result)
    if localization_checks:
        result = "Localization Analysis:\n" + "\n\n".join(localization_checks)
        messagebox.showinfo("Response", result)
    if american_units_checks:
        result = "American Units Check:\n" + "\n\n".join(american_units_checks)
        messagebox.showinfo("Response", result)
    if conciseness_checks:
        result = "\n".join(conciseness_checks)
        messagebox.showinfo("Response", result)
    if satisfaction_comparisons:
        # Plain text, easy to copy: each comparison separated by a blank line
        result = "\n\n".join(satisfaction_comparisons)
        # Create a new window with a Text widget for easy copying
        copy_win = tk.Toplevel(root)
        copy_win.title("Satisfaction Comparison Results")
        text_widget = tk.Text(copy_win, wrap="word", height=25, width=80)
        text_widget.pack(expand=True, fill="both")
        text_widget.insert("1.0", result)
        text_widget.config(state="normal")  # Allow copying
        # Optionally, add a button to close the window
        close_btn = tk.Button(copy_win, text="Close", command=copy_win.destroy)
        close_btn.pack(pady=5)

# Create the main window
root = tk.Tk()
root.title("AI Fine-Tune Checker")

# Prompt input
tk.Label(root, text="Enter the prompt (you can paste multi-line text):").pack()
prompt_text = tk.Text(root, height=10, width=50)
prompt_text.pack()

# Response inputs
response_texts = []
for i in range(3):
    letter = chr(ord('A') + i)
    tk.Label(root, text=f"Enter response {letter} (paste multi-line if needed, leave empty to skip):").pack()
    resp_text = tk.Text(root, height=10, width=50)
    resp_text.pack()
    response_texts.append(resp_text)

# Button to process
tk.Button(root, text="Store and Display", command=process_inputs).pack()

# Start the GUI
root.mainloop()
