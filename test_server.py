"""Quick test to verify server_production.py loads correctly"""

try:
    print("Testing server_production.py...")
    import server_production
    print("✅ Server loaded successfully!")
    print(f"✅ FAISS index: {server_production.faiss_index.ntotal} vectors")
    print(f"✅ Metadata: {len(server_production.resume_metadata)} resumes")
    print("\n🎉 Server is ready to use!")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
