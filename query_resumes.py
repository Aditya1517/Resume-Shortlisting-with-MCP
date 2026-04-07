"""
Interactive tool to query the production resume database
"""

import pickle
import sys
from collections import Counter

# Load metadata
print("📂 Loading resume database...")
with open('resumes/resume_metadata.pkl', 'rb') as f:
    metadata = pickle.load(f)
print(f"✅ Loaded {len(metadata)} resumes\n")

def search_by_role(role_keyword):
    """Find candidates by role."""
    matches = [
        m for m in metadata 
        if role_keyword.lower() in m.get('primary_role', '').lower()
    ]
    return matches

def search_by_skills(skill_keywords):
    """Find candidates by skills."""
    keywords = [s.strip().lower() for s in skill_keywords.split(',')]
    matches = []
    
    for m in metadata:
        all_skills = ' '.join(
            m.get('primary_skills', []) + m.get('secondary_skills', [])
        ).lower()
        
        if any(keyword in all_skills for keyword in keywords):
            matches.append(m)
    
    return matches

def search_by_location(location):
    """Find candidates by location."""
    matches = [
        m for m in metadata 
        if location.lower() in m.get('location', '').lower()
    ]
    return matches

def search_by_experience(min_years, max_years=100):
    """Find candidates by years of experience."""
    matches = [
        m for m in metadata 
        if min_years <= m.get('years_of_experience', 0) <= max_years
    ]
    return matches

def display_results(results, limit=10):
    """Display search results."""
    if not results:
        print("❌ No matches found\n")
        return
    
    print(f"✅ Found {len(results)} matches (showing first {min(limit, len(results))})\n")
    
    for i, m in enumerate(results[:limit]):
        print(f"{'='*70}")
        print(f"#{i+1}. {m.get('candidate_name', 'N/A')}")
        print(f"{'='*70}")
        print(f"📧 Email: {m.get('email', 'N/A')}")
        print(f"📞 Phone: {m.get('phone', 'N/A')}")
        print(f"💼 Role: {m.get('primary_role', 'N/A')}")
        print(f"📊 Experience: {m.get('years_of_experience', 'N/A')} years ({m.get('experience_level', 'N/A')})")
        print(f"📍 Location: {m.get('location', 'N/A')}")
        print(f"🔧 Skills: {', '.join(m.get('primary_skills', [])[:5])}")
        print(f"📁 File: {m.get('file_name', 'N/A')}")
        print()

def show_statistics():
    """Show database statistics."""
    print("="*70)
    print("📊 DATABASE STATISTICS")
    print("="*70)
    
    # Total
    print(f"\n📈 Total Resumes: {len(metadata)}")
    
    # Top roles
    roles = [m.get('primary_role', 'Unknown') for m in metadata]
    role_counts = Counter(roles).most_common(10)
    print("\n🏆 Top 10 Roles:")
    for role, count in role_counts:
        print(f"   {role}: {count}")
    
    # Top locations
    locations = [m.get('location', 'Unknown') for m in metadata]
    location_counts = Counter(locations).most_common(10)
    print("\n📍 Top 10 Locations:")
    for loc, count in location_counts:
        print(f"   {loc}: {count}")
    
    # Experience levels
    exp_levels = [m.get('experience_level', 'Unknown') for m in metadata]
    exp_counts = Counter(exp_levels)
    print("\n💼 Experience Levels:")
    for level, count in exp_counts.items():
        print(f"   {level}: {count}")
    
    # Top skills
    all_skills = []
    for m in metadata:
        all_skills.extend(m.get('primary_skills', []))
    skill_counts = Counter(all_skills).most_common(15)
    print("\n🔧 Top 15 Skills:")
    for skill, count in skill_counts:
        print(f"   {skill}: {count}")
    
    print()

def interactive_menu():
    """Interactive menu for querying."""
    while True:
        print("\n" + "="*70)
        print("🔍 RESUME DATABASE QUERY TOOL")
        print("="*70)
        print("1. Search by Role")
        print("2. Search by Skills")
        print("3. Search by Location")
        print("4. Search by Experience (years)")
        print("5. Show Statistics")
        print("6. Exit")
        print("="*70)
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            role = input("Enter role keyword (e.g., 'Engineer', 'Developer'): ").strip()
            results = search_by_role(role)
            display_results(results)
        
        elif choice == '2':
            skills = input("Enter skills (comma-separated, e.g., 'Python, AWS'): ").strip()
            results = search_by_skills(skills)
            display_results(results)
        
        elif choice == '3':
            location = input("Enter location (e.g., 'Bangalore', 'Mumbai'): ").strip()
            results = search_by_location(location)
            display_results(results)
        
        elif choice == '4':
            try:
                min_years = int(input("Minimum years of experience: ").strip())
                max_years = input("Maximum years (press Enter for no limit): ").strip()
                max_years = int(max_years) if max_years else 100
                results = search_by_experience(min_years, max_years)
                display_results(results)
            except ValueError:
                print("❌ Invalid input. Please enter numbers.")
        
        elif choice == '5':
            show_statistics()
        
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Command-line mode
        command = sys.argv[1].lower()
        
        if command == 'stats':
            show_statistics()
        elif command == 'role' and len(sys.argv) > 2:
            results = search_by_role(sys.argv[2])
            display_results(results)
        elif command == 'skills' and len(sys.argv) > 2:
            results = search_by_skills(sys.argv[2])
            display_results(results)
        elif command == 'location' and len(sys.argv) > 2:
            results = search_by_location(sys.argv[2])
            display_results(results)
        else:
            print("Usage:")
            print("  python query_resumes.py stats")
            print("  python query_resumes.py role 'Engineer'")
            print("  python query_resumes.py skills 'Python, AWS'")
            print("  python query_resumes.py location 'Bangalore'")
    else:
        # Interactive mode
        interactive_menu()
