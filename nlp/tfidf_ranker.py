from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class TFIDFRanker:
    """Rank resumes using TF-IDF and cosine similarity"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,  # Top 1000 words
            stop_words='english',  # Remove common words (the, and, etc)
            ngram_range=(1, 2)  # Single words and 2-word phrases
        )
    
    def calculate_similarity(self, job_description, resumes_text):
        """
        Calculate similarity between JD and each resume
        Returns: list of similarity scores
        """
        # Combine JD with all resumes
        documents = [job_description] + resumes_text
        
        # Create TF-IDF matrix
        tfidf_matrix = self.vectorizer.fit_transform(documents)
        
        # First row is JD, rest are resumes
        jd_vector = tfidf_matrix[0:1]
        resume_vectors = tfidf_matrix[1:]
        
        # Calculate cosine similarity
        similarities = cosine_similarity(jd_vector, resume_vectors).flatten()
        
        return similarities
    
    def get_keywords(self, text, top_n=10):
        """Extract most important keywords from text"""
        tfidf = self.vectorizer.fit_transform([text])
        feature_names = self.vectorizer.get_feature_names_out()
        
        # Get scores for each word
        scores = tfidf.toarray()[0]
        
        # Get top N words
        top_indices = scores.argsort()[-top_n:][::-1]
        keywords = [(feature_names[i], scores[i]) for i in top_indices if scores[i] > 0]
        
        return keywords