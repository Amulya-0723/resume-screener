import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_resume_screener():
    print("🚀 Testing Resume Screening System\n")
    
    # 1. Create a test resume file
    resume_content = """Name: Sarah Johnson
Email: sarah@example.com

Summary:
Senior Python Developer with 5 years experience in machine learning and cloud computing.

Skills:
- Python, Java, SQL
- Django, Flask, FastAPI
- TensorFlow, scikit-learn
- AWS, Docker, Kubernetes

Experience:
ML Engineer | DataTech (2020-2024)
- Built recommendation systems serving 1M+ users
- Developed REST APIs with FastAPI
- Deployed models on AWS SageMaker

Education:
MS in Computer Science, MIT"""
    
    with open("test_resume.txt", "w") as f:
        f.write(resume_content)
    
    print("1️⃣ Uploading resume...")
    with open("test_resume.txt", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/upload_resume",
            files={"file": f},
            data={"candidate_name": "Sarah Johnson"}
        )
    
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ {result['message']}")
        candidate_id = result['candidate_id']
        print(f"   📝 Candidate ID: {candidate_id}")
    else:
        print(f"   ❌ Upload failed: {response.text}")
        return
    
    print("\n2️⃣ Ranking candidates...")
    job_description = """
    We are looking for a Python Developer with:
    - Strong Python programming skills
    - Experience with Machine Learning
    - Knowledge of AWS or cloud platforms
    - REST API development experience
    """
    
    response = requests.post(
        f"{BASE_URL}/rank",
        data={
            "job_description": job_description,
            "use_bert": "true"
        }
    )
    
    if response.status_code == 200:
        rankings = response.json()
        print(f"\n   📊 Rankings:")
        for candidate in rankings['rankings']:
            print(f"   {candidate['rank']}. {candidate['name']} - Score: {candidate['score']:.3f}")
            print(f"      (TF-IDF: {candidate['tfidf_score']:.3f}, Semantic: {candidate['bert_score']:.3f})")
    else:
        print(f"   ❌ Ranking failed: {response.text}")
    
    print("\n3️⃣ Analyzing skills...")
    response = requests.post(
        f"{BASE_URL}/analyze_skills",
        data={
            "candidate_id": candidate_id,
            "job_description": job_description
        }
    )
    
    if response.status_code == 200:
        skills = response.json()
        print(f"\n   📚 Skill Analysis for {skills['candidate_name']}:")
        print(f"   Match Score: {skills['match_analysis']['match_score']*100:.1f}%")
        print(f"   Matched Skills: {', '.join(skills['match_analysis']['matched_skills'][:5])}")
        if skills['match_analysis']['missing_skills']:
            print(f"   Missing Skills: {', '.join(skills['match_analysis']['missing_skills'][:3])}")
    else:
        print(f"   ❌ Analysis failed: {response.text}")
    
    print("\n4️⃣ Listing all candidates...")
    response = requests.get(f"{BASE_URL}/candidates")
    if response.status_code == 200:
        candidates = response.json()
        print(f"   Total candidates: {candidates['total']}")
        for candidate in candidates['candidates']:
            print(f"   - {candidate['name']} (ID: {candidate['id']})")
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    test_resume_screener()