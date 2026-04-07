"""
Inspect the resume database files:
- faiss_index.bin: FAISS vector index
- resume_lookup.pkl: ID to resume mapping
- resume_metadata.pkl: Additional metadata
"""

import pickle
import faiss
import os
import json

RESUME_DIR = "resumes"
FAISS_FILE = os.path.join(RESUME_DIR, "faiss_index.bin")
LOOKUP_FILE = os.path.join(RESUME_DIR, "resume_lookup.pkl")
METADATA_FILE = os.path.join(RESUME_DIR, "resume_metadata.pkl")

def inspect_faiss_index():
    """Inspect the FAISS index file."""
    print("=" * 70)
    print("📊 FAISS INDEX (faiss_index.bin)")
    print("=" * 70)
    
    if not os.path.exists(FAISS_FILE):
        print("❌ File not found!")
        return
    
    try:
        index = faiss.read_index(FAISS_FILE)
        print(f"✅ Successfully loaded FAISS index")
        print(f"📈 Total vectors: {index.ntotal}")
        print(f"📐 Vector dimensions: {index.d}")
        print(f"🔧 Index type: {type(index).__name__}")
        
        # Try to reconstruct a sample vector
        if index.ntotal > 0:
            try:
                sample_vector = index.reconstruct(0)
                print(f"\n👀 Sample vector (first 10 values):")
                print(f"   {sample_vector[:10]}")
                print(f"   ... ({len(sample_vector)} total dimensions)")
            except:
                print("\n⚠️  Cannot reconstruct vectors (compressed index)")
        
        print(f"\n💾 File size: {os.path.getsize(FAISS_FILE) / 1024:.2f} KB")
        
    except Exception as e:
        print(f"❌ Error reading FAISS index: {e}")

def inspect_lookup():
    """Inspect the resume lookup pickle file."""
    print("\n" + "=" * 70)
    print("🔍 RESUME LOOKUP (resume_lookup.pkl)")
    print("=" * 70)
    
    if not os.path.exists(LOOKUP_FILE):
        print("❌ File not found!")
        return
    
    try:
        with open(LOOKUP_FILE, 'rb') as f:
            lookup = pickle.load(f)
        
        print(f"✅ Successfully loaded lookup data")
        print(f"📊 Data type: {type(lookup).__name__}")
        print(f"📝 Total entries: {len(lookup) if hasattr(lookup, '__len__') else 'N/A'}")
        
        # Show structure
        if isinstance(lookup, dict):
            print(f"\n🗂️  Dictionary structure:")
            print(f"   Keys: {list(lookup.keys())[:5]}{'...' if len(lookup) > 5 else ''}")
            
            # Show first entry
            if lookup:
                first_key = list(lookup.keys())[0]
                first_value = lookup[first_key]
                print(f"\n📄 Sample entry (ID: {first_key}):")
                
                if isinstance(first_value, dict):
                    for k, v in first_value.items():
                        if isinstance(v, str) and len(v) > 100:
                            print(f"   {k}: {v[:100]}... ({len(v)} chars)")
                        else:
                            print(f"   {k}: {v}")
                else:
                    print(f"   {first_value}")
        
        elif isinstance(lookup, list):
            print(f"\n📋 List structure:")
            print(f"   Total items: {len(lookup)}")
            if lookup:
                print(f"\n📄 First item:")
                print(f"   {lookup[0]}")
        
        print(f"\n💾 File size: {os.path.getsize(LOOKUP_FILE) / 1024:.2f} KB")
        
    except Exception as e:
        print(f"❌ Error reading lookup file: {e}")

def inspect_metadata():
    """Inspect the resume metadata pickle file."""
    print("\n" + "=" * 70)
    print("📋 RESUME METADATA (resume_metadata.pkl)")
    print("=" * 70)
    
    if not os.path.exists(METADATA_FILE):
        print("❌ File not found!")
        return
    
    try:
        with open(METADATA_FILE, 'rb') as f:
            metadata = pickle.load(f)
        
        print(f"✅ Successfully loaded metadata")
        print(f"📊 Data type: {type(metadata).__name__}")
        print(f"📝 Total entries: {len(metadata) if hasattr(metadata, '__len__') else 'N/A'}")
        
        # Show structure
        if isinstance(metadata, dict):
            print(f"\n🗂️  Dictionary structure:")
            print(f"   Keys: {list(metadata.keys())[:10]}")
            
            # Show first entry
            if metadata:
                first_key = list(metadata.keys())[0]
                first_value = metadata[first_key]
                print(f"\n📄 Sample entry (ID: {first_key}):")
                print(f"   Type: {type(first_value).__name__}")
                
                if isinstance(first_value, dict):
                    for k, v in first_value.items():
                        if isinstance(v, str) and len(v) > 100:
                            print(f"   {k}: {v[:100]}...")
                        else:
                            print(f"   {k}: {v}")
                elif isinstance(first_value, (list, tuple)):
                    print(f"   Items: {len(first_value)}")
                    print(f"   Sample: {first_value[:3]}")
                else:
                    print(f"   {first_value}")
        
        elif isinstance(metadata, list):
            print(f"\n📋 List structure:")
            print(f"   Total items: {len(metadata)}")
            if metadata:
                print(f"\n📄 First item:")
                item = metadata[0]
                if isinstance(item, dict):
                    for k, v in item.items():
                        print(f"   {k}: {v}")
                else:
                    print(f"   {item}")
        
        print(f"\n💾 File size: {os.path.getsize(METADATA_FILE) / 1024:.2f} KB")
        
    except Exception as e:
        print(f"❌ Error reading metadata file: {e}")

def export_to_json():
    """Export the data to JSON for easier inspection."""
    print("\n" + "=" * 70)
    print("💾 EXPORTING TO JSON")
    print("=" * 70)
    
    try:
        # Export lookup
        if os.path.exists(LOOKUP_FILE):
            with open(LOOKUP_FILE, 'rb') as f:
                lookup = pickle.load(f)
            
            with open("resume_lookup_export.json", 'w', encoding='utf-8') as f:
                json.dump(lookup, f, indent=2, ensure_ascii=False)
            print("✅ Exported: resume_lookup_export.json")
        
        # Export metadata
        if os.path.exists(METADATA_FILE):
            with open(METADATA_FILE, 'rb') as f:
                metadata = pickle.load(f)
            
            with open("resume_metadata_export.json", 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            print("✅ Exported: resume_metadata_export.json")
        
        print("\n💡 You can now open these JSON files in any text editor!")
        
    except Exception as e:
        print(f"❌ Error exporting: {e}")

def main():
    print("\n🔍 RESUME DATABASE INSPECTOR")
    print("=" * 70)
    print(f"📁 Inspecting files in: {RESUME_DIR}/")
    print()
    
    inspect_faiss_index()
    inspect_lookup()
    inspect_metadata()
    export_to_json()
    
    print("\n" + "=" * 70)
    print("✅ INSPECTION COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    main()
