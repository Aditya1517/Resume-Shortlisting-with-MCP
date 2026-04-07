import faiss
import os

# Point this to where your .bin file is
index_file = "resumes/faiss_index.bin"

if os.path.exists(index_file):
    index = faiss.read_index(index_file)
    print(f"📏 DATABASE DIMENSIONS: {index.d}")
else:
    print("❌ Error: faiss_index.bin not found.")