from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from typing import List, Optional
import uvicorn
import os
import tempfile
from pathlib import Path
import csv
import io
from datetime import datetime

# Import our modules
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.file_reader import ResumeReader
from nlp.tfidf_ranker import TFIDFRanker
from nlp.embedder import BERTEmbedder
from nlp.skill_extractor import SkillExtractor
from nlp.bias_detector import BiasDetector

# Initialize FastAPI
app = FastAPI(
    title="Smart Resume Screening System",
    description="AI-powered resume screening and ranking tool",
    version="1.0.0"
)

# ✅ ADD CORS MIDDLEWARE (This allows frontend to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)

# Initialize our components
reader = ResumeReader()
tfidf_ranker = TFIDFRanker()
bert_embedder = BERTEmbedder()
skill_extractor = SkillExtractor()
bias_detector = BiasDetector()

# Store resumes temporarily (in production, use a database)
resume_database = {}
# Store ranking history for comparison
ranking_history = []

@app.get("/")
async def root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to Smart Resume Screening System",
        "status": "online",
        "version": "2.0.0",
        "features": [
            "Resume Upload & Parsing",
            "Hybrid Ranking (TF-IDF + Semantic)",
            "Skill Extraction & Gap Analysis",
            "Bias Detection",
            "CSV Export",
            "Explainable AI",
            "Candidate Comparison",
            "Job Description Optimizer"
        ],
        "endpoints": {
            "upload_resume": "POST /upload_resume",
            "rank_candidates": "POST /rank",
            "analyze_skills": "POST /analyze_skills",
            "check_bias": "POST /check_bias",
            "compare_models": "POST /compare_models",
            "list_candidates": "GET /candidates",
            "export_csv": "GET /export_csv",
            "explain_ranking": "POST /explain_ranking",
            "compare_candidates": "POST /compare_candidates",
            "optimize_jd": "POST /optimize_jd",
            "candidate_details": "GET /candidate_details/{candidate_id}"
        }
    }

@app.post("/upload_resume")
async def upload_resume(
    file: UploadFile = File(...),
    candidate_name: Optional[str] = Form(None),
    candidate_id: Optional[str] = Form(None)
):
    """Upload a single resume"""
    try:
        # Read file content
        content = await file.read()
        
        # Extract text
        resume_text = reader.extract_text(content, file.filename)
        
        if "Error" in resume_text:
            raise HTTPException(status_code=400, detail=resume_text)
        
        # Generate ID
        if not candidate_id:
            candidate_id = f"candidate_{len(resume_database) + 1}"
        
        # Store
        resume_database[candidate_id] = {
            "name": candidate_name or f"Candidate {candidate_id}",
            "filename": file.filename,
            "text": resume_text,
            "upload_date": datetime.now().isoformat(),
            "skills": skill_extractor.extract_skills(resume_text)
        }
        
        return {
            "message": "Resume uploaded successfully",
            "candidate_id": candidate_id,
            "filename": file.filename,
            "text_preview": resume_text[:200] + "..."
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/rank")
async def rank_candidates(
    job_description: str = Form(...),
    candidate_ids: Optional[List[str]] = Form(None),
    use_bert: bool = True
):
    """Rank candidates against job description"""
    
    # Get candidates to rank
    if candidate_ids:
        candidates = {cid: resume_database[cid] for cid in candidate_ids if cid in resume_database}
    else:
        candidates = resume_database
    
    if not candidates:
        raise HTTPException(status_code=404, detail="No resumes found. Upload some first!")
    
    # Prepare texts
    resumes_text = [candidate["text"] for candidate in candidates.values()]
    resume_ids = list(candidates.keys())
    resume_names = [candidates[cid]["name"] for cid in resume_ids]
    
    # Calculate scores
    tfidf_scores = tfidf_ranker.calculate_similarity(job_description, resumes_text)
    
    if use_bert:
        bert_scores = bert_embedder.calculate_similarity(job_description, resumes_text)
        combined_scores = bert_embedder.combine_scores(tfidf_scores, bert_scores)
    else:
        combined_scores = tfidf_scores
    
    # Create ranking
    ranked_results = []
    for i, (cid, name, score) in enumerate(zip(resume_ids, resume_names, combined_scores)):
        ranked_results.append({
            "rank": 0,  # Will update after sorting
            "candidate_id": cid,
            "name": name,
            "score": float(score),
            "tfidf_score": float(tfidf_scores[i]),
            "bert_score": float(bert_scores[i]) if use_bert else None
        })
    
    # Sort by score descending
    ranked_results.sort(key=lambda x: x["score"], reverse=True)
    
    # Add rank numbers
    for rank, result in enumerate(ranked_results, 1):
        result["rank"] = rank
    
    # Store in history
    ranking_history.append({
        "timestamp": datetime.now().isoformat(),
        "job_description": job_description[:100],
        "rankings": ranked_results,
        "model_used": "Hybrid (Semantic + TF-IDF)" if use_bert else "TF-IDF Only"
    })
    
    return {
        "job_description_preview": job_description[:200] + "...",
        "total_candidates": len(ranked_results),
        "rankings": ranked_results,
        "model_used": "Hybrid (Semantic + TF-IDF)" if use_bert else "TF-IDF Only"
    }

@app.post("/analyze_skills")
async def analyze_skills(
    candidate_id: str = Form(...),
    job_description: str = Form(...)
):
    """Detailed skill analysis for a candidate"""
    
    if candidate_id not in resume_database:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    resume_text = resume_database[candidate_id]["text"]
    
    # Extract skills
    jd_skills = skill_extractor.extract_skills(job_description)
    resume_skills = skill_extractor.extract_skills(resume_text)
    
    # Calculate match
    match_analysis = skill_extractor.calculate_skill_match(job_description, resume_text)
    gap_analysis = skill_extractor.get_skill_gaps(job_description, resume_text)
    
    return {
        "candidate_name": resume_database[candidate_id]["name"],
        "job_skills_found": jd_skills,
        "candidate_skills_found": resume_skills,
        "match_analysis": match_analysis,
        "gap_analysis": gap_analysis,
        "recommendations": [
            f"Learn {skill}" for skill in match_analysis['missing_skills'][:5]
        ] if match_analysis['missing_skills'] else ["Perfect match! Keep up the good work!"]
    }

@app.post("/compare_models")
async def compare_models(job_description: str = Form(...)):
    """Compare TF-IDF vs BERT performance"""
    
    if not resume_database:
        raise HTTPException(status_code=404, detail="No resumes found")
    
    resumes_text = [c["text"] for c in resume_database.values()]
    resume_names = [c["name"] for c in resume_database.values()]
    
    # Get scores from both models
    tfidf_scores = tfidf_ranker.calculate_similarity(job_description, resumes_text)
    bert_scores = bert_embedder.calculate_similarity(job_description, resumes_text)
    
    # Create comparison
    comparison = []
    for name, tfidf, bert in zip(resume_names, tfidf_scores, bert_scores):
        comparison.append({
            "name": name,
            "tfidf_score": float(tfidf),
            "bert_score": float(bert),
            "difference": float(abs(tfidf - bert))
        })
    
    return {
        "model_comparison": comparison,
        "insights": {
            "tfidf_best": max(comparison, key=lambda x: x["tfidf_score"])["name"],
            "bert_best": max(comparison, key=lambda x: x["bert_score"])["name"],
            "highly_divergent": [c for c in comparison if c["difference"] > 0.3]
        }
    }

@app.post("/check_bias")
async def check_bias(candidate_id: str = Form(...)):
    """Demo bias detection - NOT for real use"""
    
    if candidate_id not in resume_database:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    resume_text = resume_database[candidate_id]["text"]
    
    # Get similarity score from last ranking (simplified - would need to store)
    bias_report = bias_detector.generate_bias_report(resume_text, 0.75)
    
    return bias_report

@app.get("/candidates")
async def list_candidates():
    """List all uploaded candidates"""
    return {
        "total": len(resume_database),
        "candidates": [
            {
                "id": cid, 
                "name": data["name"], 
                "filename": data["filename"],
                "skills_count": len(data.get("skills", [])),
                "upload_date": data.get("upload_date", "Unknown")
            }
            for cid, data in resume_database.items()
        ]
    }

@app.delete("/candidates/{candidate_id}")
async def delete_candidate(candidate_id: str):
    """Delete a candidate from the database"""
    if candidate_id not in resume_database:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    deleted_candidate = resume_database.pop(candidate_id)
    return {
        "message": f"Successfully deleted {deleted_candidate['name']}",
        "candidate_id": candidate_id
    }

@app.delete("/candidates/clear/all")
async def clear_all_candidates():
    """Clear all candidates (for testing)"""
    count = len(resume_database)
    resume_database.clear()
    return {
        "message": f"Successfully cleared {count} candidates",
        "deleted_count": count
    }

# ============ NEW UNIQUE FEATURES ============

@app.get("/export_csv")
async def export_to_csv(job_description: str = ""):
    """Export rankings as CSV file"""
    if not resume_database:
        raise HTTPException(status_code=404, detail="No resumes found")
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(["Rank", "Candidate Name", "Match Score (%)", "Top Skills", "Filename", "Upload Date"])
    
    # Get rankings if job description provided
    if job_description:
        resumes_text = [c["text"] for c in resume_database.values()]
        tfidf_scores = tfidf_ranker.calculate_similarity(job_description, resumes_text)
        
        # Create ranked list
        ranked = []
        for (cid, data), score in zip(resume_database.items(), tfidf_scores):
            ranked.append({
                "name": data["name"],
                "score": score * 100,
                "skills": ", ".join(data.get("skills", [])[:5]),
                "filename": data["filename"],
                "upload_date": data.get("upload_date", "Unknown")
            })
        
        # Sort by score
        ranked.sort(key=lambda x: x["score"], reverse=True)
        
        # Write rows
        for rank, candidate in enumerate(ranked, 1):
            writer.writerow([
                rank, candidate["name"], f"{candidate['score']:.2f}%",
                candidate["skills"], candidate["filename"], candidate["upload_date"]
            ])
    else:
        # Just list all candidates
        for cid, data in resume_database.items():
            writer.writerow([
                "N/A", data["name"], "N/A",
                ", ".join(data.get("skills", [])[:5]), data["filename"], data.get("upload_date", "Unknown")
            ])
    
    output.seek(0)
    
    # Return as downloadable file
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=resume_rankings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
    )

@app.post("/explain_ranking")
async def explain_ranking(candidate_id: str = Form(...), job_description: str = Form(...)):
    """Explain WHY a candidate got their score (Explainable AI)"""
    
    if candidate_id not in resume_database:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    resume_text = resume_database[candidate_id]["text"]
    resume_name = resume_database[candidate_id]["name"]
    
    # Get TF-IDF vectors for explanation
    from sklearn.feature_extraction.text import TfidfVectorizer
    
    vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
    vectors = vectorizer.fit_transform([job_description, resume_text])
    
    feature_names = vectorizer.get_feature_names_out()
    jd_features = vectors[0].toarray()[0]
    resume_features = vectors[1].toarray()[0]
    
    # Find matching and missing keywords
    matching_indices = (jd_features > 0) & (resume_features > 0)
    missing_indices = (jd_features > 0) & (resume_features == 0)
    
    matching_keywords = [feature_names[i] for i in range(len(feature_names)) if matching_indices[i]]
    missing_keywords = [feature_names[i] for i in range(len(feature_names)) if missing_indices[i]]
    
    # Calculate keyword match score
    keyword_score = len(matching_keywords) / max(len(matching_keywords) + len(missing_keywords), 1)
    
    # Get semantic score
    semantic_score = float(bert_embedder.calculate_similarity(job_description, [resume_text])[0])
    
    # Get skills
    candidate_skills = skill_extractor.extract_skills(resume_text)
    jd_skills = skill_extractor.extract_skills(job_description)
    
    return {
        "candidate_name": resume_name,
        "overall_score": (keyword_score * 0.3 + semantic_score * 0.7),
        "explanation": {
            "keyword_match_score": round(keyword_score * 100, 2),
            "semantic_match_score": round(semantic_score * 100, 2),
            "matching_keywords": matching_keywords[:15],
            "missing_keywords": missing_keywords[:10],
            "matched_skills": [s for s in candidate_skills if s in jd_skills],
            "missing_skills": [s for s in jd_skills if s not in candidate_skills]
        },
        "strengths": [
            f"Strong match on keywords: {', '.join(matching_keywords[:5])}",
            f"Semantic understanding shows {round(semantic_score * 100)}% relevance"
        ] if matching_keywords else ["Limited keyword matches"],
        "improvement_suggestions": [
            f"Add skills: {', '.join(missing_keywords[:5])}",
            "Consider adding more relevant experience keywords"
        ] if missing_keywords else ["Great job! All key skills are covered"]
    }

@app.post("/compare_candidates")
async def compare_candidates(
    candidate_id_1: str = Form(...),
    candidate_id_2: str = Form(...),
    job_description: str = Form(...)
):
    """Side-by-side comparison of two candidates"""
    
    if candidate_id_1 not in resume_database:
        raise HTTPException(status_code=404, detail=f"Candidate {candidate_id_1} not found")
    if candidate_id_2 not in resume_database:
        raise HTTPException(status_code=404, detail=f"Candidate {candidate_id_2} not found")
    
    cand1 = resume_database[candidate_id_1]
    cand2 = resume_database[candidate_id_2]
    
    # Get scores
    scores = bert_embedder.calculate_similarity(job_description, [cand1["text"], cand2["text"]])
    
    # Get skills
    skills1 = set(skill_extractor.extract_skills(cand1["text"]))
    skills2 = set(skill_extractor.extract_skills(cand2["text"]))
    jd_skills = set(skill_extractor.extract_skills(job_description))
    
    return {
        "candidate_1": {
            "name": cand1["name"],
            "score": round(scores[0] * 100, 2),
            "skills": list(skills1),
            "matched_skills": list(skills1 & jd_skills),
            "missing_skills": list(jd_skills - skills1),
            "strength": "Strong technical background" if len(skills1 & jd_skills) > 3 else "Room for improvement"
        },
        "candidate_2": {
            "name": cand2["name"],
            "score": round(scores[1] * 100, 2),
            "skills": list(skills2),
            "matched_skills": list(skills2 & jd_skills),
            "missing_skills": list(jd_skills - skills2),
            "strength": "Strong technical background" if len(skills2 & jd_skills) > 3 else "Room for improvement"
        },
        "comparison": {
            "better_candidate": cand1["name"] if scores[0] > scores[1] else cand2["name"],
            "score_difference": round(abs(scores[0] - scores[1]) * 100, 2),
            "common_skills": list(skills1 & skills2),
            "unique_to_candidate1": list(skills1 - skills2),
            "unique_to_candidate2": list(skills2 - skills1),
            "recommendation": f"Both candidates match on {len(skills1 & jd_skills)} and {len(skills2 & jd_skills)} skills respectively"
        }
    }

@app.post("/optimize_jd")
async def optimize_job_description(job_description: str = Form(...)):
    """Analyze and suggest improvements for job description"""
    
    from collections import Counter
    import re
    
    # Basic analysis
    words = re.findall(r'\b[a-z]+\b', job_description.lower())
    word_freq = Counter(words)
    
    # Check for problematic terms
    biased_terms = ['ninja', 'rockstar', 'guru', 'wizard', 'dominant', 'aggressive']
    found_biased = [term for term in biased_terms if term in job_description.lower()]
    
    # Check for clear requirements
    has_years = bool(re.search(r'\d+\+?\s*years?', job_description.lower()))
    has_skills = bool(re.search(r'(python|java|sql|aws|react|javascript)', job_description.lower()))
    
    # Readability (simple measure)
    sentence_count = job_description.count('.') + job_description.count('!') + job_description.count('?')
    word_count = len(words)
    avg_sentence_length = word_count / max(sentence_count, 1)
    
    readability_score = "Good" if 15 < avg_sentence_length < 25 else "Too short" if avg_sentence_length < 15 else "Too long"
    
    # Extract important skills mentioned
    skill_keywords = ['python', 'java', 'javascript', 'sql', 'aws', 'react', 'angular', 'django', 'flask', 'tensorflow', 'pytorch', 'machine learning', 'data science']
    mentioned_skills = [skill for skill in skill_keywords if skill in job_description.lower()]
    
    return {
        "original_length": len(job_description),
        "word_count": word_count,
        "readability": readability_score,
        "suggestions": [
            "Add specific years of experience required" if not has_years else "✓ Years requirement included",
            "List technical skills explicitly" if not has_skills else "✓ Technical skills mentioned",
            f"Avoid biased terms: {', '.join(found_biased)}" if found_biased else "✓ No biased language detected",
            "Break into bullet points for better readability" if avg_sentence_length > 25 else "✓ Good sentence length",
            f"Consider adding these skills: {', '.join(skill_keywords[:5])}" if len(mentioned_skills) < 3 else "✓ Good skill coverage"
        ],
        "mentioned_skills": mentioned_skills,
        "estimated_applicants_increase": "+35%" if not has_skills else "+15%" if has_years else "+25%",
        "optimized_version": f"{job_description}\n\nKey Requirements:\n" + "\n".join([f"• {skill.title()}" for skill in mentioned_skills[:5]])
    }

@app.get("/candidate_details/{candidate_id}")
async def get_candidate_details(candidate_id: str):
    """Get detailed information about a specific candidate"""
    
    if candidate_id not in resume_database:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    candidate = resume_database[candidate_id]
    skills = skill_extractor.extract_skills(candidate["text"])
    
    # Calculate some statistics
    word_count = len(candidate["text"].split())
    sentence_count = candidate["text"].count('.') + candidate["text"].count('!') + candidate["text"].count('?')
    
    return {
        "id": candidate_id,
        "name": candidate["name"],
        "filename": candidate["filename"],
        "upload_date": candidate.get("upload_date", "Unknown"),
        "statistics": {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "skill_count": len(skills),
            "reading_time_minutes": round(word_count / 200, 1)  # 200 words per minute
        },
        "skills": skills[:20],  # Top 20 skills
        "text_preview": candidate["text"][:500],
        "text_length": len(candidate["text"])
    }

@app.get("/dashboard_stats")
async def get_dashboard_stats():
    """Get statistics for dashboard visualization"""
    
    all_skills = []
    for candidate in resume_database.values():
        all_skills.extend(candidate.get("skills", []))
    
    from collections import Counter
    skill_counts = Counter(all_skills)
    
    return {
        "total_candidates": len(resume_database),
        "total_unique_skills": len(set(all_skills)),
        "most_common_skills": dict(skill_counts.most_common(10)),
        "rankings_performed": len(ranking_history),
        "average_candidates_per_ranking": sum(len(r["rankings"]) for r in ranking_history) / max(len(ranking_history), 1)
    }

@app.get("/ranking_history")
async def get_ranking_history():
    """Get history of all ranking sessions"""
    return {
        "total_sessions": len(ranking_history),
        "history": ranking_history[-10:]  # Last 10 rankings
    }

if __name__ == "__main__":
    uvicorn.run("api.main:app", host="127.0.0.1", port=8000, reload=True)

@app.post("/upload_resume")
async def upload_resume(
    file: UploadFile = File(...),
    candidate_name: Optional[str] = Form(None),
    candidate_id: Optional[str] = Form(None)
):
    """Upload a single resume"""
    try:
        # Log upload attempt
        print(f"📥 Uploading file: {file.filename}")
        print(f"   File size: {file.size if hasattr(file, 'size') else 'Unknown'}")
        print(f"   Content type: {file.content_type}")
        
        # Read file content
        content = await file.read()
        print(f"   Bytes read: {len(content)} bytes")
        
        # Extract text
        resume_text = reader.extract_text(content, file.filename)
        print(f"   Extracted text length: {len(resume_text)} characters")
        
        # Check if extraction was successful
        if "Error" in resume_text:
            print(f"   ❌ Extraction error: {resume_text}")
            raise HTTPException(status_code=400, detail=resume_text)
        
        if len(resume_text.strip()) < 50:
            print(f"   ⚠️ Warning: Very little text extracted ({len(resume_text)} chars)")
            # Still accept but warn
            resume_text += "\n[NOTE: Limited text extracted from file]"
        
        # Generate ID
        if not candidate_id:
            candidate_id = f"candidate_{len(resume_database) + 1}"
        
        # Store
        resume_database[candidate_id] = {
            "name": candidate_name or f"Candidate {candidate_id}",
            "filename": file.filename,
            "text": resume_text,
            "upload_date": datetime.now().isoformat(),
            "skills": skill_extractor.extract_skills(resume_text),
            "file_size": len(content),
            "text_length": len(resume_text)
        }
        
        print(f"✅ Successfully uploaded: {candidate_name} (ID: {candidate_id})")
        
        return {
            "message": "Resume uploaded successfully",
            "candidate_id": candidate_id,
            "filename": file.filename,
            "file_size_mb": round(len(content) / 1024 / 1024, 2),
            "text_extracted_chars": len(resume_text),
            "text_preview": resume_text[:200] + "..."
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Upload error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")