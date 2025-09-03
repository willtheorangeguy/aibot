import tkinter as tk
from tkinter import messagebox
from sentence_transformers import SentenceTransformer, util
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
        model = SentenceTransformer('all-MiniLM-L6-v2')
        prompt_embedding = model.encode(prompt)
        spell = enchant.Dict("en_AU")
        tool = language_tool_python.LanguageTool('en-AU')
        for idx, resp in enumerate(responses):
            resp_embedding = model.encode(resp)
            similarity = util.cos_sim(prompt_embedding, resp_embedding)[0][0]
            if similarity > 0.8:
                category = "Fully following"
            elif similarity > 0.4:
                category = "Partially following"
            else:
                category = "Not following"
            evaluations.append(f"Response {idx+1}: {category} (Similarity: {similarity:.2f})")
            
            # Spell check
            words = resp.split()
            misspelled = [word for word in words if not spell.check(word) and not any(c in word for c in "!\"#$%&'()*+,./:;<=>?@[\\]^_`{|}~")]
            if misspelled:
                spell_checks.append(f"Response {idx+1} spelling errors: {', '.join(misspelled)}")
            else:
                spell_checks.append(f"Response {idx+1}: No spelling errors")
            
            # Localization analysis
            localization_prompt = f"Analyze the following text for Australian English (en_AU) localization. Determine if it's over-localized (uses too much Aussie slang or spelling), under-localized (references American culture, businesses or government), or appropriately localized. Provide ONLY A numerical score (0-100) for over-localized and under-localized.\n\nText: {resp}"
            localization_analysis = get_openai_response(
                "You are an expert in Australian English localization.",
                localization_prompt,
                150
            )
            localization_checks.append(f"Response {idx+1} Localization Analysis:\n{localization_analysis}")
            
            # Grammar check
            grammar_matches = tool.check(resp)
            if grammar_matches:
                errors = [f"{match.message} (at position {match.offset})" for match in grammar_matches if "American English" in match.message]
                if errors:
                    grammar_checks.append(f"Response {idx+1} grammar errors: {', '.join(errors)}")
                else:
                    grammar_checks.append(f"Response {idx+1}: No American English grammar errors")
            else:
                grammar_checks.append(f"Response {idx+1}: No grammar errors")
            
            # American units check
            american_units = ['lbs', 'pounds', 'feet', 'inches', 'miles', 'yards', 'fahrenheit', 'gallons', 'ounces', 'tons', 'pints', 'quarts']
            found_units = [unit for unit in american_units if unit in resp.lower()]
            if found_units:
                american_units_checks.append(f"Response {idx+1} American units found: {', '.join(found_units)}")
            else:
                american_units_checks.append(f"Response {idx+1}: No American units found")
            
            # Conciseness check
            conciseness_prompt = f"Evaluate the conciseness of the following text on a scale of 1-10 (1 = very verbose, 10 = extremely concise). Provide ONLY A numerical score.\n\nText: {resp}"
            conciseness_analysis = get_openai_response(
                "You are an expert in text analysis and conciseness evaluation.",
                conciseness_prompt,
                50
            )
            conciseness_checks.append(f"Response {idx+1} Conciseness:\n{conciseness_analysis}")
            
            # Truthfulness check
            truthfulness_prompt = f"Compare the following response to the original prompt and determine if it is Not Truthful, Partially Truthful, or Truthful. Provide ONLY one of the previous three options.\n\nPrompt: {prompt}\n\nResponse: {resp}"
            truthfulness_analysis = get_openai_response(
                "You are an expert in evaluating the truthfulness of text responses.",
                truthfulness_prompt,
                50
            )
            truthfulness_checks.append(f"Response {idx+1} Truthfulness:\n{truthfulness_analysis}")
        
        # Satisfaction comparison between responses
        if len(responses) >= 2:
            for q in range(len(responses)):
                for j in range(q+1, len(responses)):
                    comparison_prompt = f"Compare these two responses in terms of satisfaction for the prompt '{prompt}'. Choose ONLY one of these options: Left Much Better, Left Better, Left Slightly Better, Same, Right Slightly Better, Right Better, Right Much Better.\n\nLeft Response: {responses[q]}\n\nRight Response: {responses[j]}"
                    comparison_result = get_openai_response(
                        "You are an expert in comparing text responses for satisfaction and quality.",
                        comparison_prompt,
                        50
                    )
                    satisfaction_comparisons.append(f"Response {q+1} vs Response {j+1}: {comparison_result}")

    # Display the stored prompt and responses
    result = ""
    # if ollama_response:
    #     result = f"Ollama Response:\n{ollama_response}\n\nQuality Evaluation:\n{ollama_evaluation}"
    #     messagebox.showinfo("Response", result)
    if evaluations:
        result = "Evaluations:\n" + "\n".join(evaluations)
        messagebox.showinfo("Response", result)
    if spell_checks or grammar_checks:
        result = "Spell Checks:\n" + "\n".join(spell_checks)
        result += "\n\nGrammar Checks:\n" + "\n".join(grammar_checks)
        messagebox.showinfo("Response", result)
    if localization_checks:
        result = "Localization Analysis:\n" + "\n\n".join(localization_checks)
        messagebox.showinfo("Response", result)
    if american_units_checks:
        result = "American Units Check:\n" + "\n\n".join(american_units_checks)
        messagebox.showinfo("Response", result)
    if conciseness_checks:
        result = "Conciseness Check:\n" + "\n\n".join(conciseness_checks)
        messagebox.showinfo("Response", result)
    if satisfaction_comparisons:
        result = "Satisfaction Comparisons:\n" + "\n".join(satisfaction_comparisons)
        messagebox.showinfo("Response", result)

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
    tk.Label(root, text=f"Enter response {i+1} (paste multi-line if needed, leave empty to skip):").pack()
    resp_text = tk.Text(root, height=10, width=50)
    resp_text.pack()
    response_texts.append(resp_text)

# Button to process
tk.Button(root, text="Store and Display", command=process_inputs).pack()

# Start the GUI
root.mainloop()
