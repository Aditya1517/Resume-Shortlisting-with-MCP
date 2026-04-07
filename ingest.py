import os
import json
import faiss
import numpy as np
import google.generativeai as genai
from utils import extract_text
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ Error: GOOGLE_API_KEY not found in .env file")
    exit(1)

genai.configure(api_key=api_key)

DATA_DIR = "data"
INDEX_DIR = "index_store"
os.makedirs(INDEX_DIR, exist_ok=True)

def find_embedding_model():
    """Automatically finds a supported embedding model."""
    try:
        print("🔍 Searching for available embedding models...")
        for m in genai.list_models():
            if 'embedContent' in m.supported_generation_methods:
                print(f"   Found: {m.name}")
                return m.name
    except Exception as e:
        print(f"⚠️ Could not list models: {e}")
    
    # Fallback if list fails
    return "models/embedding-001"

def run_ingestion():
    # 1. Select Model dynamically
    model_name = find_embedding_model()
    print(f"🎯 Using Model: {model_name}")

    texts = []
    filenames = []
    
    # 2. Process Files
    print("📂 Processing resumes...")
    if not os.path.exists(DATA_DIR):
        print(f"❌ Error: Directory '{DATA_DIR}' not found.")
        return

    for file in os.listdir(DATA_DIR):
        file_path = os.path.join(DATA_DIR, file)
        try:
            content = extract_text(file_path)
            if content and content.strip():
                texts.append(content)
                filenames.append(file)
                print(f"✅ Loaded: {file}")
            else:
                print(f"⚠️ Skipped (empty or unsupported): {file}")
        except Exception as e:
            print(f"❌ Error reading {file}: {e}")

    if not texts:
        print("❌ No valid resumes found!")
        return

    # 3. Generate Embeddings
    print(f"🧠 Embedding {len(texts)} resumes...")
    embeddings = []
    
    for i, t in enumerate(texts):
        try:
            result = genai.embed_content(
                model=model_name, 
                content=t
            )
            embeddings.append(result['embedding'])
        except Exception as e:
            print(f"❌ Failed to embed {filenames[i]}: {e}")

    if not embeddings:
        print("❌ No embeddings generated. Exiting.")
        return

    # 4. Save FAISS Index
    dimension = len(embeddings[0])
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype('float32'))
    faiss.write_index(index, os.path.join(INDEX_DIR, "resumes.index"))

    # 5. Save Mappings
    mapping = {i: {"file": filenames[i], "content": texts[i]} for i in range(len(texts))}
    with open(os.path.join(INDEX_DIR, "map.json"), "w") as f:
        json.dump(mapping, f)
    
    # 6. Save Model Config (So server.py knows which one to use!)
    with open(os.path.join(INDEX_DIR, "config.json"), "w") as f:
        json.dump({"model_name": model_name}, f)

    print("🚀 All resumes indexed! You can now use Claude.")

if __name__ == "__main__":
    run_ingestion()