import google.generativeai as genai
import os
from dotenv import load_dotenv

# Setup
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# The model you are currently using
MODEL_NAME = "models/gemini-embedding-001" 

try:
    print(f"📡 Pinging model: {MODEL_NAME}...")
    result = genai.embed_content(
        model=MODEL_NAME,
        content="Hello world"
    )
    
    # Get the vector
    embedding = result['embedding']
    
    print(f"✅ Success!")
    print(f"📏 Your Query Dimension is: {len(embedding)}")
    
except Exception as e:
    print(f"❌ Error: {e}")