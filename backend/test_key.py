import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

with open("test_result.txt", "w") as f:
    if not api_key:
        f.write("ERROR: GEMINI_API_KEY not found in .env\n")
        exit(1)

    f.write(f"API Key loaded: {api_key[:10]}...{api_key[-5:]}\n\n")

    genai.configure(api_key=api_key)

    f.write("Testing API key by generating a simple response...\n")
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content("Say 'Hello'")
        f.write(f"SUCCESS: {response.text}\n")
    except Exception as e:
        f.write(f"ERROR: {str(e)}\n")
