import re
from collections import Counter

class SkillExtractor:
    """Extract technical skills from resume text"""
    
    def __init__(self):
        # Common tech skills database
        self.skills_db = {
            'Programming Languages': ['python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'typescript', 'php'],
            'Frameworks & Libraries': ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'tensorflow', 'pytorch', 'pandas', 'numpy', 'scikit-learn'],
            'Databases': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite', 'cassandra'],
            'Cloud & DevOps': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github', 'ci/cd', 'terraform'],
            'Data Science & AI': ['machine learning', 'deep learning', 'nlp', 'computer vision', 'data analysis', 'statistics', 'llm', 'bert'],
            'Tools': ['jira', 'confluence', 'slack', 'vscode', 'pycharm', 'eclipse', 'postman', 'swagger']
        }
        
        # Flatten skills for easier searching
        self.all_skills = []
        for category, skills in self.skills_db.items():
            for skill in skills:
                self.all_skills.append(skill.lower())
    
    def extract_skills(self, text):
        """Extract all skills mentioned in text"""
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.all_skills:
            # Use word boundary to avoid partial matches
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.append(skill)
        
        # Remove duplicates while preserving order
        unique_skills = list(dict.fromkeys(found_skills))
        
        return unique_skills
    
    def calculate_skill_match(self, job_description, resume_text):
        """Calculate percentage of JD skills found in resume"""
        jd_skills = self.extract_skills(job_description)
        resume_skills = self.extract_skills(resume_text)
        
        if not jd_skills:
            return 0.0
        
        # Calculate match
        matched_skills = set(jd_skills) & set(resume_skills)
        match_percentage = len(matched_skills) / len(jd_skills)
        
        # Categorize skills
        missing_skills = list(set(jd_skills) - set(resume_skills))
        matched_skills_list = list(matched_skills)
        
        return {
            'match_score': match_percentage,
            'matched_skills': matched_skills_list,
            'missing_skills': missing_skills,
            'total_required': len(jd_skills),
            'total_matched': len(matched_skills_list)
        }
    
    def get_skill_gaps(self, job_description, resume_text):
        """Get detailed skill gap analysis"""
        result = self.calculate_skill_match(job_description, resume_text)
        
        # Categorize missing skills by category
        missing_by_category = {}
        for category, skills in self.skills_db.items():
            missing = [s for s in result['missing_skills'] if s in skills]
            if missing:
                missing_by_category[category] = missing
        
        return {
            'missing_by_category': missing_by_category,
            'skill_match_rate': f"{result['match_score']*100:.1f}%",
            'suggestion': self._generate_suggestion(missing_by_category)
        }
    
    def _generate_suggestion(self, missing_by_category):
        """Generate improvement suggestions based on missing skills"""
        if not missing_by_category:
            return "Perfect match! Your skills align well with the job requirements."
        
        suggestions = []
        top_category = list(missing_by_category.keys())[0]
        top_skills = missing_by_category[top_category][:3]
        
        suggestions.append(f"Focus on learning {top_category} skills: {', '.join(top_skills)}")
        
        if len(missing_by_category) > 2:
            suggestions.append("Consider getting certifications in these technologies")
        
        return " ".join(suggestions)