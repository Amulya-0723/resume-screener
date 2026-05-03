from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
import os

def create_test_pdf():
    """Create a simple test PDF file for uploading"""
    
    filename = "test_resume.pdf"
    
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 50, "RESUME - Test Candidate")
    
    # Contact Info
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 80, "Name: John Test Candidate")
    c.drawString(100, height - 100, "Email: john.test@example.com")
    c.drawString(100, height - 120, "Phone: (555) 123-4567")
    
    # Skills Section
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, height - 160, "TECHNICAL SKILLS")
    
    c.setFont("Helvetica", 12)
    skills = [
        "• Programming: Python, Java, SQL, JavaScript",
        "• Frameworks: Django, Flask, React, Spring Boot",
        "• ML/AI: TensorFlow, PyTorch, scikit-learn",
        "• Cloud: AWS (EC2, S3, Lambda), Docker, Kubernetes",
        "• Databases: PostgreSQL, MongoDB, MySQL"
    ]
    
    y = height - 180
    for skill in skills:
        c.drawString(100, y, skill)
        y -= 20
    
    # Experience Section
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y - 10, "WORK EXPERIENCE")
    
    c.setFont("Helvetica", 12)
    experiences = [
        "Senior Python Developer | Tech Corp (2020-Present)",
        "• Built REST APIs serving 100K+ requests/day",
        "• Implemented ML models with 92% accuracy",
        "• Led team of 5 developers",
        "",
        "Python Developer | Data Solutions (2018-2020)",
        "• Developed ETL pipelines processing 5TB daily",
        "• Created automated testing framework",
        "• Collaborated with data science team"
    ]
    
    y = y - 30
    for exp in experiences:
        if exp:
            c.drawString(100, y, exp)
        y -= 20
    
    # Education
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, y - 10, "EDUCATION")
    
    c.setFont("Helvetica", 12)
    c.drawString(100, y - 30, "Master of Science in Computer Science")
    c.drawString(120, y - 50, "Stanford University | 2020 | GPA: 3.9/4.0")
    
    c.drawString(100, y - 80, "Bachelor of Technology in Computer Science")
    c.drawString(120, y - 100, "IIT Delhi | 2018 | GPA: 8.5/10")
    
    # Save the PDF
    c.save()
    
    print(f"✅ PDF created successfully: {filename}")
    print(f"📄 Location: {os.path.abspath(filename)}")
    print(f"📊 File size: {os.path.getsize(filename)} bytes")
    
    return filename

def test_pdf_extraction():
    """Test if PDF can be read by our system"""
    import PyPDF2
    
    filename = "test_resume.pdf"
    
    if not os.path.exists(filename):
        print("❌ PDF file not found. Run create_test_pdf() first.")
        return
    
    print("\n🔍 Testing PDF extraction...")
    
    with open(filename, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        
        print(f"✅ Extracted {len(text)} characters")
        print(f"📝 Preview: {text[:200]}...")
        
        if len(text) > 100:
            print("✅ PDF extraction successful!")
        else:
            print("⚠️ Very little text extracted. PDF might be image-based.")

if __name__ == "__main__":
    # Create the PDF
    create_test_pdf()
    
    # Test extraction
    test_pdf_extraction()
    
    print("\n" + "="*50)
    print("📋 Next Steps:")
    print("1. Start your server: python api/main.py")
    print("2. Open frontend/index.html")
    print("3. Upload 'test_resume.pdf'")
    print("4. Check if text appears correctly")
    print("="*50)