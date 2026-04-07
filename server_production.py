"""
MCP Server for Production Resume Database
"""

import os
import sys
import pickle
import faiss
import numpy as np
import google.generativeai as genai
from fastmcp import FastMCP
from dotenv import load_dotenv

# ==========================================
# 1. SETUP
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESUME_DIR = os.path.join(BASE_DIR, "resumes")

FAISS_FILE = os.path.join(RESUME_DIR, "faiss_index.bin")
LOOKUP_FILE = os.path.join(RESUME_DIR, "resume_lookup.pkl")
METADATA_FILE = os.path.join(RESUME_DIR, "resume_metadata.pkl")
ENV_FILE = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_FILE)
mcp = FastMCP("Production_Resume_Search")

GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("❌ GOOGLE_API_KEY not found!")

genai.configure(api_key=GEMINI_API_KEY)

# ==========================================
# 2. LOAD DATABASE
# ==========================================
try:
    print("📂 Loading database...", file=sys.stderr)
    
    if not os.path.exists(FAISS_FILE):
        raise FileNotFoundError("❌ FAISS Index missing! Run ingest.py first.")

    faiss_index = faiss.read_index(FAISS_FILE)
    
    with open(LOOKUP_FILE, 'rb') as f:
        resume_lookup = pickle.load(f)

    with open(METADATA_FILE, 'rb') as f:
        resume_metadata = pickle.load(f)

    # Build Map
    index_to_metadata = {}
    for metadata in resume_metadata:
        rid = metadata.get('resume_id')
        if rid in resume_lookup:
            idx = resume_lookup[rid]['index']
            index_to_metadata[idx] = metadata
            
    print(f"✅ Ready! Loaded {len(resume_metadata)} resumes.", file=sys.stderr)

except Exception as e:
    print(f"❌ Database Load Error: {e}", file=sys.stderr)
    raise

# ==========================================
# 3. EMBEDDING FUNCTION (Updated for your Key)
# ==========================================
# ==========================================
# 3. ROBUST EMBEDDING FUNCTION (Universal Adapter)
# ==========================================
def get_query_embedding(text: str) -> np.ndarray:
    """
    Generates an embedding and forces it to match the FAISS index dimension.
    This allows searching a 1024-dim DB with a 768-dim or 3072-dim model.
    """
    try:
        # 1. Get the raw embedding from Google
        # We use the standard model. It usually returns 768 or 3072.
        model_name = "models/gemini-embedding-001"
        result = genai.embed_content(
            model=model_name,
            content=text
        )
        embedding = result['embedding']
        
        # 2. Get the target dimension from your actual Database
        target_dim = faiss_index.d  # This will be 1024 in your case
        current_dim = len(embedding)
        
        # 3. ADAPT: Force the vector to fit the database
        if current_dim > target_dim:
            # Case A: Model is too big (3072) -> CHOP IT
            # We take the first 1024 numbers. This preserves the most important "meaning".
            embedding = embedding[:target_dim]
            
        elif current_dim < target_dim:
            # Case B: Model is too small (768) -> PAD IT
            # We add zeros to the end to fill the empty space.
            padding = [0.0] * (target_dim - current_dim)
            embedding = embedding + padding
            
        # 4. Return the fixed vector
        return np.array([embedding], dtype='float32')

    except Exception as e:
        print(f"❌ Embedding Error: {e}", file=sys.stderr)
        raise

# ==========================================
# 4. TOOLS
# ==========================================
@mcp.tool()
def search_resumes(query: str, limit: int = 5) -> str:
    """Find candidates. Example: 'DevOps engineer in Chennai'"""
    try:
        limit = min(limit, 20)
        vec = get_query_embedding(query)
        dists, idxs = faiss_index.search(vec, k=limit)
        
        results = []
        for i, idx in enumerate(idxs[0]):
            if idx in index_to_metadata:
                m = index_to_metadata[idx]
                # Lower distance = better match
                score = 1 / (1 + dists[0][i])
                
                # Format complete candidate data
                result = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CANDIDATE #{i+1} (Match: {score:.1%}) 
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 PERSONAL INFO
   Name: {m.get('candidate_name', 'N/A')}
   Email: {m.get('email', 'N/A')}
   Phone: {m.get('phone', 'N/A')}
   Location: {m.get('location', 'N/A')}

💼 PROFESSIONAL
   Primary Role: {m.get('primary_role', 'N/A')}
   Secondary Roles: {', '.join(m.get('secondary_roles', [])) or 'N/A'}
   Experience Level: {m.get('experience_level', 'N/A')}
   Years of Experience: {m.get('years_of_experience', 'N/A')}

🔧 SKILLS
   Primary: {', '.join(m.get('primary_skills', [])) or 'N/A'}
   Secondary: {', '.join(m.get('secondary_skills', [])) or 'N/A'}

🏢 DOMAIN EXPERIENCE
   {', '.join(m.get('domain_experience', [])) or 'N/A'}

🎓 EDUCATION
   Level: {m.get('education_level', 'N/A')}

📁 FILE INFO
   File: {m.get('file_name', 'N/A')}
   Type: {m.get('resume_type', 'N/A')}
   Processed: {m.get('processed_date', 'N/A')}
   Confidence: {m.get('confidence_score', 'N/A')}

🔗 LINKS
   SharePoint: {m.get('sharepoint_url', 'N/A')}
   Download: {m.get('download_url', 'N/A')[:100]}...
"""
                results.append(result)
        
        return "\n".join(results) if results else "No matches found."
    except Exception as e:
        return f"Search Error: {str(e)}"

@mcp.tool()
def get_statistics() -> str:
    return f"Total Resumes: {len(resume_metadata)}\nTotal Vectors: {faiss_index.ntotal}"

@mcp.tool()
def search_by_skill(skill: str, limit: int = 10) -> str:
    """
    Search for candidates by EXACT skill name. Much more accurate than semantic search.
    Use this when you need exact skill matches like 'SonarQube', 'Docker', 'Python', etc.
    
    Args:
        skill: Exact skill name (e.g., 'SonarQube', 'Docker', 'Python')
        limit: Number of results (default: 10, max: 50)
    
    Returns:
        Candidates who have that exact skill
    """
    try:
        limit = min(limit, 50)
        skill_lower = skill.lower()
        matches = []
        
        for m in resume_metadata:
            all_skills = (
                m.get('primary_skills', []) + 
                m.get('secondary_skills', [])
            )
            
            if any(skill_lower == s.lower() for s in all_skills):
                matches.append(m)
            
            if len(matches) >= limit:
                break
        
        if not matches:
            return f"No candidates found with skill: {skill}"
        
        results = []
        for i, m in enumerate(matches):
            result = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CANDIDATE #{i+1}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 {m.get('candidate_name', 'N/A')}
📧 {m.get('email', 'N/A')}
📞 {m.get('phone', 'N/A')}
📍 {m.get('location', 'N/A')}

💼 {m.get('primary_role', 'N/A')} | {m.get('years_of_experience', 'N/A')} years | {m.get('experience_level', 'N/A')}

🔧 SKILLS: {', '.join(m.get('primary_skills', [])[:10])}
🛠️  MORE: {', '.join(m.get('secondary_skills', [])[:10])}

📁 {m.get('file_name', 'N/A')}
🔗 {m.get('download_url', 'N/A')[:80]}...
"""
            results.append(result)
        
        return f"✅ Found {len(matches)} candidates with '{skill}':\n\n" + "\n".join(results)
    
    except Exception as e:
        return f"Search Error: {str(e)}"

@mcp.tool()
def search_by_personal_info(
    name: str = None,
    email: str = None,
    phone: str = None,
    location: str = None,
    limit: int = 10
) -> str:
    """
    Search candidates by personal information (name, email, phone, location).
    All parameters are optional - provide at least one to search.
    
    Args:
        name: Full or partial name (e.g., 'John', 'Smith', 'John Smith')
        email: Full or partial email (e.g., 'john@example.com', 'gmail.com')
        phone: Full or partial phone number (e.g., '9876543210', '987654')
        location: Location (e.g., 'Bangalore', 'Chennai', 'Mumbai')
        limit: Number of results (default: 10, max: 50)
    
    Returns:
        Matching candidates with complete details
    
    Examples:
        - name='Shruthi'
        - email='gmail.com'
        - phone='9876543210'
        - location='Bangalore'
        - name='John', location='Chennai'
    """
    try:
        if not any([name, email, phone, location]):
            return "❌ Please provide at least one search parameter (name, email, phone, or location)"
        
        limit = min(limit, 50)
        matches = []
        
        for m in resume_metadata:
            match = True
            
            # Check name (case-insensitive partial match)
            if name:
                candidate_name = m.get('candidate_name', '').lower()
                if name.lower() not in candidate_name:
                    match = False
            
            # Check email (case-insensitive partial match)
            if email:
                candidate_email = m.get('email', '').lower()
                if email.lower() not in candidate_email:
                    match = False
            
            # Check phone (exact or partial match)
            if phone:
                candidate_phone = str(m.get('phone', ''))
                # Remove common separators for matching
                phone_clean = phone.replace('-', '').replace(' ', '').replace('+', '')
                candidate_phone_clean = candidate_phone.replace('-', '').replace(' ', '').replace('+', '')
                if phone_clean not in candidate_phone_clean:
                    match = False
            
            # Check location (case-insensitive partial match)
            if location:
                candidate_location = m.get('location', '').lower()
                if location.lower() not in candidate_location:
                    match = False
            
            if match:
                matches.append(m)
            
            if len(matches) >= limit:
                break
        
        if not matches:
            search_params = []
            if name: search_params.append(f"name='{name}'")
            if email: search_params.append(f"email='{email}'")
            if phone: search_params.append(f"phone='{phone}'")
            if location: search_params.append(f"location='{location}'")
            return f"❌ No candidates found with {', '.join(search_params)}"
        
        results = []
        for i, m in enumerate(matches):
            result = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CANDIDATE #{i+1}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 PERSONAL INFO
   Name: {m.get('candidate_name', 'N/A')}
   Email: {m.get('email', 'N/A')}
   Phone: {m.get('phone', 'N/A')}
   Location: {m.get('location', 'N/A')}

💼 PROFESSIONAL
   Primary Role: {m.get('primary_role', 'N/A')}
   Secondary Roles: {', '.join(m.get('secondary_roles', [])) or 'N/A'}
   Experience Level: {m.get('experience_level', 'N/A')}
   Years of Experience: {m.get('years_of_experience', 'N/A')}

🔧 SKILLS
   Primary: {', '.join(m.get('primary_skills', [])[:8])}
   Secondary: {', '.join(m.get('secondary_skills', [])[:8])}

🏢 DOMAIN EXPERIENCE
   {', '.join(m.get('domain_experience', [])) or 'N/A'}

🎓 EDUCATION
   Level: {m.get('education_level', 'N/A')}

📁 FILE INFO
   File: {m.get('file_name', 'N/A')}
   Type: {m.get('resume_type', 'N/A')}
   Processed: {m.get('processed_date', 'N/A')}

🔗 LINKS
   SharePoint: {m.get('sharepoint_url', 'N/A')}
   Download: {m.get('download_url', 'N/A')[:100]}...
"""
            results.append(result)
        
        search_info = []
        if name: search_info.append(f"name='{name}'")
        if email: search_info.append(f"email='{email}'")
        if phone: search_info.append(f"phone='{phone}'")
        if location: search_info.append(f"location='{location}'")
        
        return f"✅ Found {len(matches)} candidates matching {', '.join(search_info)}:\n\n" + "\n".join(results)
    
    except Exception as e:
        return f"Search Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()