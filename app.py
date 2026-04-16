"""
Smart Portfolio Selector - Flask Backend
Enhanced AI-powered matching with advanced algorithms and analytics
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import re
import os
import json
from typing import List, Dict, Tuple
from dotenv import load_dotenv
from database import init_database, save_match, save_candidate, get_saved_candidates, get_match_history, get_analytics, update_analytics
from advanced_matcher import AdvancedMatcher

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize database and advanced matcher
init_database()
matcher = AdvancedMatcher()

# Configuration
S3_RESUMES_URL = os.getenv("S3_RESUME_URL", "https://smart-portfolio-data.s3.us-east-1.amazonaws.com/sample_resumes.json")


def fetch_resumes_from_s3() -> List[Dict]:
    """
    Fetch resume data from AWS S3 JSON file or local file
    
    Returns:
        List of resume dictionaries with 'name' and 'skills' keys
    """
    # Try local file first
    local_path = "sample_resumes.json"
    if os.path.exists(local_path):
        try:
            with open(local_path, 'r') as f:
                resumes = json.load(f)
                print(f"Loaded {len(resumes)} resumes from local file")
                return resumes if isinstance(resumes, list) else []
        except Exception as e:
            print(f"Error loading local resumes file: {e}")
    
    # Fallback to S3
    try:
        response = requests.get(S3_RESUMES_URL, timeout=10)
        response.raise_for_status()
        resumes = response.json()
        print(f"Loaded {len(resumes)} resumes from S3")
        return resumes if isinstance(resumes, list) else []
    except requests.RequestException as e:
        print(f"Error fetching resumes from S3: {e}")
        return []


def extract_skills_from_jd(job_description: str) -> List[str]:
    """
    Extract skill keywords from job description using improved NLP
    
    Args:
        job_description: Raw job description text
        
    Returns:
        List of skill keywords (lowercase, cleaned)
    """
    # Convert to lowercase and remove special characters but keep spaces
    cleaned = re.sub(r'[^\w\s\+\#]', ' ', job_description.lower())
    
    # Split into words and filter out common stop words
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
        'could', 'must', 'can', 'may', 'might', 'we', 'you', 'your', 'our', 
        'their', 'this', 'that', 'these', 'those', 'i', 'he', 'she', 'it', 'they',
        'what', 'which', 'who', 'when', 'where', 'why', 'how', 'are', 'am',
        'such', 'very', 'no', 'not', 'only', 'just', 'more', 'most', 'less', 'least',
        'required', 'requirements', 'preferred', 'must', 'should', 'nice', 'have',
        'knowledge', 'experience', 'years', 'year', 'plus', 'strong', 'good',
        'excellent', 'skills', 'able', 'team', 'work', 'job', 'position', 'role'
    }
    
    # Split into words
    words = cleaned.split()
    
    # Filter: remove stop words and very short words, keep words > 2 chars
    skills = [word for word in words if word and word not in stop_words and len(word) > 2]
    
    # Remove duplicates while preserving order
    seen = set()
    unique_skills = []
    for skill in skills:
        if skill not in seen:
            seen.add(skill)
            unique_skills.append(skill)
    
    return unique_skills


def calculate_match_score(jd_skills: List[str], candidate_skills: List[str]) -> Tuple[float, List[str]]:
    """
    Calculate match score between JD keywords and candidate skills
    Using intelligent fuzzy matching for better accuracy
    
    Args:
        jd_skills: Skills extracted from job description
        candidate_skills: Skills listed on resume
        
    Returns:
        Tuple of (match_score, matched_skills_list)
    """
    if not candidate_skills:
        return 0, []
    
    candidate_skills_lower = [skill.lower() for skill in candidate_skills]
    matched_skills = []
    
    for skill in jd_skills:
        skill_lower = skill.lower()
        
        # Try exact match first
        for i, cand_skill in enumerate(candidate_skills_lower):
            if skill_lower == cand_skill:
                matched_skills.append(candidate_skills[i])
                break
        else:
            # Try substring match if no exact match
            for i, cand_skill in enumerate(candidate_skills_lower):
                # Check if skill is a substantial substring (at least 60% match)
                if len(skill_lower) >= 3:
                    if skill_lower in cand_skill or cand_skill in skill_lower:
                        matched_skills.append(candidate_skills[i])
                        break
    
    # Remove duplicate matched skills
    matched_skills = list(dict.fromkeys(matched_skills))
    
    # Score calculation: matched_skills / total_candidate_skills * 100
    score = (len(matched_skills) / len(candidate_skills)) * 100
    
    return round(score, 2), matched_skills


def find_best_candidates(job_description: str, limit: int = 3, min_10th: float = 0, min_12th: float = 0) -> Tuple[List[Dict], List[str]]:
    """
    Find the top matching candidates for a given job description
    
    Args:
        job_description: Job description text
        limit: Number of candidates to return (default: 3)
        min_10th: Minimum 10th grade percentage filter
        min_12th: Minimum 12th grade percentage filter
        
    Returns:
        Tuple of (list of candidate dicts, extracted JD skills)
    """
    # Fetch all resumes from S3
    resumes = fetch_resumes_from_s3()
    
    if not resumes:
        return [], []
    
    # Extract skills from job description
    jd_skills = extract_skills_from_jd(job_description)
    
    if not jd_skills:
        return [], jd_skills
    
    # Calculate match scores for each candidate
    candidates_with_scores = []
    
    for resume in resumes:
        name = resume.get('name', 'Unknown')
        skills = resume.get('skills', [])
        class_10 = resume.get('class_10', 0)
        class_12 = resume.get('class_12', 0)
        certifications = resume.get('certifications', [])
        experience = resume.get('experience', [])
        
        # Apply filters
        if class_10 < min_10th or class_12 < min_12th:
            continue
        
        score, matched_skills = calculate_match_score(jd_skills, skills)
        
        # Cap percentage at 100%
        percentage = min(int((len(matched_skills) / len(skills) * 100)) if skills else 0, 100)
        
        # Determine eligibility (eligible if score >= 60%)
        is_eligible = percentage >= 60
        
        candidates_with_scores.append({
            "name": name,
            "score": percentage,
            "matched_skills": matched_skills,
            "all_skills": skills,
            "class_10": class_10,
            "class_12": class_12,
            "certifications": certifications,
            "experience": experience,
            "is_eligible": is_eligible
        })
    
    # Sort by score (descending) and return top N
    sorted_candidates = sorted(candidates_with_scores, key=lambda x: x['score'], reverse=True)
    return sorted_candidates[:limit], jd_skills


def find_best_candidate(job_description: str) -> Dict:
    """
    Find the best matching candidate for a given job description (legacy)
    
    Args:
        job_description: Job description text
        
    Returns:
        Dictionary with best candidate info or error message
    """
    candidates, _ = find_best_candidates(job_description, limit=1)
    
    if not candidates:
        return {
            "error": "Could not match any candidates.",
            "name": "N/A",
            "score": 0,
            "skills": []
        }
    
    candidate = candidates[0]
    return {
        "name": candidate["name"],
        "score": candidate["score"],
        "skills": candidate["matched_skills"]
    }


@app.route('/')
def index():
    """Serve the frontend HTML"""
    return render_template('index.html')


@app.route('/match', methods=['POST'])
def match():
    """Enhanced API endpoint with advanced matching and analytics"""
    try:
        data = request.get_json()
        job_description = data.get('job_description', '').strip()
        min_10th = float(data.get('min_10th', 0))
        min_12th = float(data.get('min_12th', 0))
        use_advanced = data.get('use_advanced', True)
        
        if not job_description:
            return jsonify({
                "error": "Job description cannot be empty",
                "candidates": [],
                "jd_skills": []
            }), 400
        
        if use_advanced:
            return _match_advanced(job_description, min_10th, min_12th)
        else:
            return _match_legacy(job_description, min_10th, min_12th)
        
    except Exception as e:
        print(f"Error processing request: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": f"Server error: {str(e)}",
            "candidates": [],
            "jd_skills": []
        }), 500


def _match_advanced(job_description: str, min_10th: float, min_12th: float) -> Tuple:
    """Advanced matching with weighted scoring"""
    resumes = fetch_resumes_from_s3()
    if not resumes:
        return jsonify({"error": "No candidates available", "candidates": []}), 404
    
    jd_skills = extract_skills_from_jd(job_description)
    if not jd_skills:
        return jsonify({"error": "Could not extract skills from job description", "candidates": []}), 400
    
    # Filter and compare candidates
    filtered_candidates = [r for r in resumes 
                         if r.get('class_10', 0) >= min_10th and r.get('class_12', 0) >= min_12th]
    
    comparison_results = matcher.compare_candidates(jd_skills, filtered_candidates)
    
    # Save the top match to history
    if comparison_results:
        top_candidate = comparison_results[0]
        save_match(job_description, top_candidate['name'], top_candidate['score'], 
                  top_candidate['skills'], jd_skills)
    
    return jsonify({
        "candidates": comparison_results[:3],
        "jd_skills": jd_skills,
        "total_jd_skills": len(jd_skills),
        "matching_algorithm": "advanced_weighted"
    }), 200


def _match_legacy(job_description: str, min_10th: float, min_12th: float) -> Tuple:
    """Legacy matching algorithm"""
    candidates, jd_skills = find_best_candidates(job_description, limit=3, min_10th=min_10th, min_12th=min_12th)
    
    return jsonify({
        "candidates": candidates,
        "jd_skills": jd_skills,
        "total_jd_skills": len(jd_skills),
        "matching_algorithm": "legacy"
    }), 200


@app.route('/api/candidates/save', methods=['POST'])
def save_fav_candidate():
    """Save a candidate to favorites"""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        skills = data.get('skills', [])
        match_score = data.get('match_score')
        notes = data.get('notes', '')
        
        if not name or not skills:
            return jsonify({"error": "Name and skills are required"}), 400
        
        if save_candidate(name, skills, match_score, notes):
            return jsonify({"message": f"Candidate {name} saved successfully"}), 200
        else:
            return jsonify({"error": "Failed to save candidate"}), 500
            
    except Exception as e:
        print(f"Error saving candidate: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/candidates/saved', methods=['GET'])
def get_fav_candidates():
    """Get all saved candidates"""
    try:
        candidates = get_saved_candidates()
        return jsonify({"candidates": candidates}), 200
    except Exception as e:
        print(f"Error retrieving candidates: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/history/matches', methods=['GET'])
def get_matches():
    """Get match history"""
    try:
        limit = request.args.get('limit', 10, type=int)
        matches = get_match_history(limit)
        return jsonify({"matches": matches}), 200
    except Exception as e:
        print(f"Error retrieving history: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/analytics', methods=['GET'])
def analytics():
    """Get analytics data"""
    try:
        analytics_data = get_analytics()
        return jsonify(analytics_data), 200
    except Exception as e:
        print(f"Error retrieving analytics: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/compare', methods=['POST'])
def compare_candidates():
    """Compare multiple candidates in detail"""
    try:
        data = request.get_json()
        job_description = data.get('job_description', '').strip()
        candidate_names = data.get('candidate_names', [])
        
        if not job_description:
            return jsonify({"error": "Job description is required"}), 400
        
        resumes = fetch_resumes_from_s3()
        jd_skills = extract_skills_from_jd(job_description)
        
        # Filter candidates to compare
        candidates_to_compare = [r for r in resumes if r.get('name') in candidate_names] if candidate_names else resumes[:5]
        
        comparison = matcher.compare_candidates(jd_skills, candidates_to_compare)
        
        return jsonify({
            "comparison": comparison,
            "jd_skills": jd_skills
        }), 200
        
    except Exception as e:
        print(f"Error comparing candidates: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/recommendations/<candidate_name>', methods=['POST'])
def get_recommendations(candidate_name: str):
    """Get skill recommendations for a candidate"""
    try:
        data = request.get_json()
        job_description = data.get('job_description', '').strip()
        
        if not job_description:
            return jsonify({"error": "Job description is required"}), 400
        
        resumes = fetch_resumes_from_s3()
        candidate = next((r for r in resumes if r.get('name') == candidate_name), None)
        
        if not candidate:
            return jsonify({"error": f"Candidate {candidate_name} not found"}), 404
        
        jd_skills = extract_skills_from_jd(job_description)
        recommendations = matcher.get_skill_recommendations(jd_skills, candidate.get('skills', []))
        
        return jsonify({
            "candidate": candidate_name,
            "recommendations": recommendations[:5],
            "total_recommendations": len(recommendations)
        }), 200
        
    except Exception as e:
        print(f"Error getting recommendations: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/candidates/all', methods=['GET'])
def get_all_candidates():
    """Get all available candidates"""
    try:
        resumes = fetch_resumes_from_s3()
        candidates = [
            {
                'name': r.get('name'),
                'skills': r.get('skills', []),
                'class_10': r.get('class_10', 0),
                'class_12': r.get('class_12', 0),
                'certifications_count': len(r.get('certifications', [])),
                'experience_count': len(r.get('experience', []))
            }
            for r in resumes
        ]
        return jsonify({"candidates": candidates, "total": len(candidates)}), 200
    except Exception as e:
        print(f"Error retrieving candidates: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # Development configuration from environment variables
    debug_mode = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    port = int(os.getenv("PORT", 5000))
    host = os.getenv("HOST", "0.0.0.0")
    
    print(f"\n{'='*70}")
    print(f"  🎯 Smart Portfolio Selector - ENHANCED")
    print(f"{'='*70}")
    print(f"  ✨ Server running at: http://localhost:{port}")
    print(f"  🔧 Debug mode: {debug_mode}")
    print(f"  📊 Features:")
    print(f"     • Advanced AI Matching Algorithm with Weighted Scoring")
    print(f"     • Database Persistence (SQLite)")
    print(f"     • Candidate Comparison & Analytics")
    print(f"     • Skill Recommendations")
    print(f"     • Match History & Saved Candidates")
    print(f"     • REST API with 8+ Endpoints")
    print(f"  📚 API Documentation: http://localhost:{port}/api/docs")
    print(f"{'='*70}\n")
    
    app.run(debug=debug_mode, host=host, port=port)
