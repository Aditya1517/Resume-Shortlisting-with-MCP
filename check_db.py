import faiss
import json
import os
import numpy as np

# Paths
INDEX_FILE = "index_store/resumes.index"
MAP_FILE = "index_store/map.json"

def inspect_database():
    if not os.path.exists(INDEX_FILE):
        print(f"❌ Error: Index file missing at {INDEX_FILE}")
        return

    # 1. Read the FAISS Index
    print(f"📂 Loading index from: {INDEX_FILE}...")
    index = faiss.read_index(INDEX_FILE)
    
    # 2. Get Stats
    total_vectors = index.ntotal
    vector_dim = index.d
    print(f"✅ Database Status: HEALTHY")
    print(f"📊 Total Documents Indexed: {total_vectors}")
    print(f"📐 Vector Dimensions: {vector_dim}")

    # 3. Show a Sample Embedding
    if total_vectors > 0:
        # Reconstruct the first vector (if the index type supports it)
        try:
            raw_vector = index.reconstruct(0)
            print("\n👀 Sample Embedding (First 5 numbers of Doc #0):")
            print(raw_vector[:5]) 
            print("... (plus ~700 more numbers)")
        except Exception as e:
            print("\n⚠️ Could not reconstruct vector (Index might be compressed).")

    # 4. Check the Text Mapping
    if os.path.exists(MAP_FILE):
        with open(MAP_FILE, 'r') as f:
            data = json.load(f)
            print(f"\n📄 Text Mapping Found: {len(data)} entries.")
            first_doc = list(data.values())[0]
            print(f"   -> Example: ID 0 maps to file '{first_doc.get('file')}'")
    else:
        print("❌ Map file is missing!")

if __name__ == "__main__":
    inspect_database()