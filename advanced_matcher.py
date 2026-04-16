"""
Advanced matching algorithm with weighted scoring
Provides intelligent candidate matching with multiple factors
"""

from typing import List, Dict, Tuple
import re
from difflib import SequenceMatcher


class AdvancedMatcher:
    """Advanced matching engine with weighted scoring"""
    
    # Skill categories for better matching
    SKILL_CATEGORIES = {
        'backend': ['python', 'java', 'c#', 'ruby', 'php', 'nodejs', 'go', 'rust', 'spring', 'django', 'rails'],
        'frontend': ['react', 'angular', 'vue', 'html', 'css', 'javascript', 'typescript', 'figma', 'ui', 'ux'],
        'database': ['sql', 'mongodb', 'postgres', 'mysql', 'redis', 'elasticsearch', 'cassandra', 'oracle'],
        'devops': ['docker', 'kubernetes', 'jenkins', 'gitlab', 'aws', 'azure', 'gcp', 'terraform', 'ansible'],
        'data': ['python', 'r', 'sql', 'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'pandas', 'numpy'],
        'mobile': ['ios', 'android', 'react native', 'flutter', 'swift', 'kotlin', 'xamarin'],
        'cloud': ['aws', 'azure', 'gcp', 'cloud', 'lambda', 'serverless', 'ec2', 's3']
    }
    
    def __init__(self):
        self.skill_weights = {
            'exact_match': 3.0,      # Exact skill match
            'partial_match': 1.5,    # Partial skill match
            'category_match': 1.0,   # Same category
            'experience_years': 0.5, # Years of experience
            'education': 1.0,        # Educational achievements
            'certifications': 1.5    # Certifications
        }
    
    def calculate_advanced_score(self, jd_skills: List[str], candidate: Dict) -> Tuple[float, Dict]:
        """
        Calculate match score with multiple weighted factors
        
        Returns:
            Tuple of (score, breakdown)
        """
        breakdown = {
            'exact_matches': 0,
            'partial_matches': 0,
            'category_matches': 0,
            'education_score': 0,
            'certification_score': 0,
            'total_weighted_score': 0
        }
        
        candidate_skills = [s.lower() for s in candidate.get('skills', [])]
        candidate_skills_clean = [self._clean_skill(s) for s in candidate_skills]
        
        total_score = 0
        
        # 1. Exact and Partial Skill Matching
        for jd_skill in jd_skills:
            jd_skill_clean = self._clean_skill(jd_skill)
            
            # Exact match
            if jd_skill_clean in candidate_skills_clean:
                score = self.skill_weights['exact_match']
                total_score += score
                breakdown['exact_matches'] += 1
            else:
                # Partial match using sequence matching
                for cand_skill in candidate_skills_clean:
                    similarity = SequenceMatcher(None, jd_skill_clean, cand_skill).ratio()
                    if similarity > 0.6:  # More than 60% similar
                        score = self.skill_weights['partial_match'] * similarity
                        total_score += score
                        breakdown['partial_matches'] += 1
                        break
        
        # 2. Category-based matching
        category_bonus = self._calculate_category_bonus(jd_skills, candidate_skills)
        total_score += category_bonus * self.skill_weights['category_match']
        breakdown['category_matches'] = int(category_bonus)
        
        # 3. Education score
        education_score = self._calculate_education_score(candidate)
        total_score += education_score
        breakdown['education_score'] = education_score
        
        # 4. Certification bonus
        certification_count = len(candidate.get('certifications', []))
        cert_score = min(certification_count * self.skill_weights['certifications'], 5)
        total_score += cert_score
        breakdown['certification_score'] = cert_score
        
        # Normalize to 0-100 scale
        max_possible_score = (len(jd_skills) * self.skill_weights['exact_match']) + \
                            (len(jd_skills) * self.skill_weights['category_match']) + 10
        
        final_score = min((total_score / max_possible_score * 100), 100)
        breakdown['total_weighted_score'] = round(final_score, 2)
        
        return final_score, breakdown
    
    def _clean_skill(self, skill: str) -> str:
        """Clean skill string for better matching"""
        skill = skill.lower().strip()
        # Remove common patterns
        skill = re.sub(r'\s*\(.*?\)', '', skill)  # Remove parentheses
        skill = re.sub(r'\s+', ' ', skill)  # Remove extra spaces
        skill = re.sub(r'[^\w\s\+\#]', '', skill)  # Remove special chars
        return skill
    
    def _calculate_category_bonus(self, jd_skills: List[str], candidate_skills: List[str]) -> int:
        """Calculate bonus for matching skill categories"""
        bonus = 0
        jd_categories = self._get_skill_categories(jd_skills)
        cand_categories = self._get_skill_categories(candidate_skills)
        
        # Award bonus for each matching category
        for category in jd_categories:
            if category in cand_categories:
                bonus += 1
        
        return bonus
    
    def _get_skill_categories(self, skills: List[str]) -> set:
        """Identify skill categories from skill list"""
        categories = set()
        skills_lower = [s.lower() for s in skills]
        
        for category, category_skills in self.SKILL_CATEGORIES.items():
            for skill in skills_lower:
                if any(cat_skill in skill or skill in cat_skill for cat_skill in category_skills):
                    categories.add(category)
                    break
        
        return categories
    
    def _calculate_education_score(self, candidate: Dict) -> float:
        """Calculate education score from class percentages"""
        class_10 = candidate.get('class_10', 0)
        class_12 = candidate.get('class_12', 0)
        
        # Normalize scores
        if class_10 >= 85 and class_12 >= 85:
            return 3.0
        elif class_10 >= 75 and class_12 >= 75:
            return 2.0
        elif class_10 >= 65 and class_12 >= 65:
            return 1.0
        else:
            return 0.5
    
    def get_skill_recommendations(self, jd_skills: List[str], candidate_skills: List[str], 
                                  skill_importance: Dict = None) -> List[Dict]:
        """
        Generate recommendations for skills the candidate should learn
        
        Args:
            jd_skills: Skills required for the job
            candidate_skills: Skills the candidate has
            skill_importance: Optional dict mapping skills to importance scores
            
        Returns:
            List of skill recommendations
        """
        candidate_skills_lower = [s.lower() for s in candidate_skills]
        missing_skills = []
        
        for skill in jd_skills:
            skill_clean = self._clean_skill(skill)
            
            # Check if skill is missing
            if not any(self._clean_skill(s) in skill_clean or skill_clean in self._clean_skill(s) 
                      for s in candidate_skills_lower):
                importance = skill_importance.get(skill, 1.0) if skill_importance else 1.0
                missing_skills.append({
                    'skill': skill,
                    'importance': importance,
                    'category': self._get_skill_category(skill)
                })
        
        # Sort by importance
        missing_skills.sort(key=lambda x: x['importance'], reverse=True)
        return missing_skills
    
    def _get_skill_category(self, skill: str) -> str:
        """Get category for a skill"""
        skill_lower = skill.lower()
        for category, skills in self.SKILL_CATEGORIES.items():
            if any(s in skill_lower for s in skills):
                return category
        return 'other'
    
    def compare_candidates(self, jd_skills: List[str], candidates: List[Dict]) -> List[Dict]:
        """
        Compare multiple candidates and return detailed comparison
        
        Returns:
            List of candidates with detailed scores and analysis
        """
        results = []
        
        for candidate in candidates:
            score, breakdown = self.calculate_advanced_score(jd_skills, candidate)
            recommendations = self.get_skill_recommendations(jd_skills, candidate.get('skills', []))
            
            results.append({
                'name': candidate.get('name'),
                'score': score,
                'breakdown': breakdown,
                'skills': candidate.get('skills', []),
                'education': {
                    'class_10': candidate.get('class_10', 0),
                    'class_12': candidate.get('class_12', 0)
                },
                'certifications': candidate.get('certifications', []),
                'experience': candidate.get('experience', []),
                'recommendations': recommendations[:3]  # Top 3 recommendations
            })
        
        # Sort by score
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
