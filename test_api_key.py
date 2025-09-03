import os
from dotenv import load_dotenv
import openai

# Load environment variables
load_dotenv()

def test_api_key():
    api_key = os.getenv('OPENAI_API_KEY')
    print(f"API Key loaded: {api_key[:20]}..." if api_key else "No API key found")
    
    if not api_key:
        print("❌ No API key found in .env file")
        return False
    
    if api_key == 'your-openai-api-key-here':
        print("❌ API key is still the default placeholder")
        return False
    
    try:
        client = openai.OpenAI(api_key=api_key)
        
        # Test with a minimal request
        response = client.chat.completions.create(
                model="gpt-5-mini",
            messages=[{"role": "user", "content": "Say 'test'"}],
            max_tokens=5
        )
        
        print("✅ API key is valid!")
        print(f"Response: {response.choices[0].message.content}")
        return True
        
    except openai.AuthenticationError as e:
        print(f"❌ Authentication failed: {e}")
        print("This usually means:")
        print("1. The API key is incorrect")
        print("2. The API key has been revoked")
        print("3. You need to add billing information to your OpenAI account")
        return False
    except Exception as e:
        print(f"❌ Other error: {e}")
        return False

if __name__ == "__main__":
    test_api_key()
