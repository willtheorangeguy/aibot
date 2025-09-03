import os
from dotenv import load_dotenv
import openai

# Load environment variables
load_dotenv()

# Test OpenAI connection
def test_openai_connection():
    try:
        client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Simple test prompt
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say hello"}
            ],
            max_tokens=10
        )
        
        print("OpenAI connection successful!")
        print("Response:", response.choices[0].message.content)
        return True
        
    except Exception as e:
        print(f"OpenAI connection failed: {e}")
        return False

if __name__ == "__main__":
    # Check if API key is set
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == 'your-openai-api-key-here':
        print("Please set your OpenAI API key in the .env file")
    else:
        test_openai_connection()
