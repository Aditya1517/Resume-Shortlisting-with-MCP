import os
import json
import faiss
import numpy as np
import google.generativeai as genai
from fastmcp import FastMCP
from dotenv import load_dotenv

# 1. Force the script to know where it lives
# This fixes the "File not found" errors when running from Claude
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_DIR = os.path.join(BASE_DIR, "index_store")
INDEX_FILE = os.path.join(INDEX_DIR, "resumes.index")
MAP_FILE = os.path.join(INDEX_DIR, "map.json")
CONFIG_FILE = os.path.join(INDEX_DIR, "config.json")
ENV_FILE = os.path.join(BASE_DIR, ".env")

# Load environment variables from the specific .env file
load_dotenv(ENV_FILE)

# Initialize MCP
mcp = FastMCP("Resume_Explorer")

# Configure Gemini
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GEMINI_API_KEY:
    # Fallback: Try to get it from the environment variable passed by Claude
    GEMINI_API_KEY = os.environ.get("GOOGLE_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("❌ GOOGLE_API_KEY not found in .env or environment!")

genai.configure(api_key=GEMINI_API_KEY)

# Load Model Config
if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "r") as f:
        config = json.load(f)
        MODEL_NAME = config.get("model_name", "models/gemini-embedding-001")
else:
    MODEL_NAME = "models/gemini-embedding-001"

def get_query_embedding(text: str):
    try:
        result = genai.embed_content(
            model=MODEL_NAME,
            content=text,
            task_type="retrieval_query"
        )
        return np.array([result['embedding']], dtype='float32')
    except:
        result = genai.embed_content(model=MODEL_NAME, content=text)
        return np.array([result['embedding']], dtype='float32')

@mcp.tool()
def search_resumes(query: str) -> str:
    """Searches the local resume database."""
    if not os.path.exists(INDEX_FILE):
        return f"Error: Index not found at {INDEX_FILE}. Run ingest.py first."

    try:
        index = faiss.read_index(INDEX_FILE)
        with open(MAP_FILE, "r", encoding="utf-8") as f:
            mapping = json.load(f)

        query_vector = get_query_embedding(query)
        distances, indices = index.search(query_vector, k=3)

        results = []
        for idx in indices[0]:
            if str(idx) in mapping:
                data = mapping[str(idx)]
                preview = data.get("content", "")[:1500]
                results.append(f"📄 **{data.get('file')}**\n{preview}...")

        return "\n\n---\n\n".join(results) if results else "No matches found."

    except Exception as e:
        return f"Error during search: {str(e)}"

if __name__ == "__main__":
    mcp.run()