import re
from collections import defaultdict

class BiasDetector:
    """
    DETECTION ONLY - NOT FOR REAL HIRING DECISIONS
    This is a demonstration of bias detection concepts
    """
    
    def __init__(self):
        # Common gender-associated names (simplified for demo)
        self.male_names = set(['john', 'robert', 'michael', 'william', 'david', 'james', 'joseph', 'thomas', 'charles', 'daniel'])
        self.female_names = set(['mary', 'patricia', 'jennifer', 'linda', 'elizabeth', 'barbara', 'susan', 'jessica', 'sarah', 'lisa'])
        
        # Location-based indicators (simplified)
        self.urban_indicators = ['new york', 'san francisco', 'chicago', 'boston', 'seattle', 'los angeles']
        self.rural_indicators = ['rural', 'countryside', 'small town', 'farm']
        
        # Demographic indicator words (for analysis only)
        self.demographic_indicators = {
            'gender': ['he', 'she', 'his', 'her', 'him', 'herself', 'himself'],
            'location': ['lived in', 'grew up in', 'from', 'based in'],
            'institution': ['university', 'college', 'school']
        }
    
    def extract_names(self, text):
        """Extract potential first names from text"""
        # Simplified name extraction (first word after common prefixes)
        patterns = [
            r'Name:?\s+([A-Z][a-z]+)',
            r'([A-Z][a-z]+)\s+\n',
            r'^([A-Z][a-z]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1).lower()
                return name
        return None
    
    def detect_name_bias(self, resume_text, similarity_score):
        """Analyze if name correlates with score (demo only)"""
        name = self.extract_names(resume_text)
        
        if not name:
            return None
        
        # Check gender association (simplified - for demo only)
        is_male = name in self.male_names
        is_female = name in self.female_names
        
        return {
            'detected_name': name,
            'potential_gender': 'male' if is_male else ('female' if is_female else 'unknown'),
            'similarity_score': similarity_score,
            'warning': "⚠️ DEMO ONLY: Real bias detection requires proper ethical framework",
            'note': "Do not use for actual hiring decisions"
        }
    
    def detect_location_bias(self, resume_text, similarity_score):
        """Check for location-based patterns (demo only)"""
        text_lower = resume_text.lower()
        
        urban_mentioned = any(indicator in text_lower for indicator in self.urban_indicators)
        rural_mentioned = any(indicator in text_lower for indicator in self.rural_indicators)
        
        return {
            'mentions_urban': urban_mentioned,
            'mentions_rural': rural_mentioned,
            'similarity_score': similarity_score,
            'analysis': "Location-based analysis is highly contextual and should not be used for screening"
        }
    
    def generate_bias_report(self, resume_text, similarity_score):
        """Generate comprehensive bias analysis report"""
        name_analysis = self.detect_name_bias(resume_text, similarity_score)
        location_analysis = self.detect_location_bias(resume_text, similarity_score)
        
        report = {
            'disclaimer': "THIS IS A DEMO - Not for production use",
            'name_analysis': name_analysis,
            'location_analysis': location_analysis,
            'recommendations': [
                "Remove names and demographic info from resumes during screening",
                "Use structured skills-based assessment only",
                "Implement blind resume review process",
                "Regularly audit hiring algorithms for disparate impact"
            ]
        }
        
        return report