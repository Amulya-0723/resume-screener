import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

class BERTEmbedder:
    """
    Lightweight semantic embedding using LSA (Latent Semantic Analysis)
    No PyTorch required - works perfectly on Windows
    """
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=500, 
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.svd = TruncatedSVD(n_components=100, random_state=42)
        self.is_fitted = False
        print("✅ LSA Embedder initialized (lightweight semantic matching)")
    
    def calculate_similarity(self, job_description, resumes_text):
        """
        Calculate semantic similarity using LSA embeddings
        Returns: list of similarity scores (0 to 1)
        """
        # Combine all texts
        all_texts = [job_description] + resumes_text
        
        # Create TF-IDF matrix
        tfidf_matrix = self.vectorizer.fit_transform(all_texts)
        
        # Apply SVD to get semantic embeddings
        semantic_embeddings = self.svd.fit_transform(tfidf_matrix)
        
        # Normalize embeddings for cosine similarity
        semantic_embeddings = normalize(semantic_embeddings)
        
        # First row is JD, rest are resumes
        jd_embedding = semantic_embeddings[0:1]
        resume_embeddings = semantic_embeddings[1:]
        
        # Calculate cosine similarities
        similarities = cosine_similarity(jd_embedding, resume_embeddings).flatten()
        
        return similarities
    
    def get_semantic_match(self, job_description, resumes_text, threshold=0.3):
        """Find resumes that semantically match above threshold"""
        similarities = self.calculate_similarity(job_description, resumes_text)
        matches = [i for i, score in enumerate(similarities) if score > threshold]
        return matches
    
    def combine_scores(self, tfidf_scores, lsa_scores, tfidf_weight=0.4, lsa_weight=0.6):
        """Combine TF-IDF and LSA scores with weights"""
        # Normalize scores to 0-1 range
        tfidf_norm = (tfidf_scores - tfidf_scores.min()) / (tfidf_scores.max() - tfidf_scores.min() + 1e-8)
        lsa_norm = (lsa_scores - lsa_scores.min()) / (lsa_scores.max() - lsa_scores.min() + 1e-8)
        
        # Weighted combination
        combined = (tfidf_weight * tfidf_norm) + (lsa_weight * lsa_norm)
        
        return combined