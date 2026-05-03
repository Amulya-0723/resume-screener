import PyPDF2
from docx import Document
import io
import traceback

class ResumeReader:
    """Extract text from different file formats"""
    
    @staticmethod
    def read_pdf(file_bytes):
        """Extract text from PDF with better error handling"""
        try:
            # Create PDF reader object
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            
            # Check if PDF has pages
            if len(pdf_reader.pages) == 0:
                return "Error: PDF file has no pages"
            
            text = ""
            for page_num, page in enumerate(pdf_reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                    else:
                        print(f"Warning: Page {page_num} had no extractable text")
                except Exception as e:
                    print(f"Warning: Could not extract page {page_num}: {str(e)}")
            
            # Check if we extracted any text
            if not text.strip():
                return "Error: Could not extract any text from PDF. The file might be scanned or image-based."
            
            return text.strip()
            
        except PyPDF2.errors.PdfReadError as e:
            return f"Error: Invalid or corrupted PDF file - {str(e)}"
        except Exception as e:
            return f"Error reading PDF: {str(e)}\n{traceback.format_exc()}"
    
    @staticmethod
    def read_docx(file_bytes):
        """Extract text from DOCX with better error handling"""
        try:
            doc = Document(io.BytesIO(file_bytes))
            text = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text += cell.text + "\n"
            
            if not text.strip():
                return "Error: Could not extract any text from DOCX file"
            
            return text.strip()
            
        except Exception as e:
            return f"Error reading DOCX: {str(e)}\n{traceback.format_exc()}"
    
    @staticmethod
    def read_txt(file_bytes):
        """Extract text from TXT with encoding handling"""
        try:
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    text = file_bytes.decode(encoding)
                    if text.strip():
                        return text.strip()
                except UnicodeDecodeError:
                    continue
            
            return "Error: Could not decode TXT file with any encoding"
            
        except Exception as e:
            return f"Error reading TXT: {str(e)}"
    
    def extract_text(self, file_bytes, filename):
        """Route to appropriate reader based on file extension"""
        filename_lower = filename.lower()
        
        if filename_lower.endswith('.pdf'):
            return self.read_pdf(file_bytes)
        elif filename_lower.endswith('.docx'):
            return self.read_docx(file_bytes)
        elif filename_lower.endswith('.txt'):
            return self.read_txt(file_bytes)
        else:
            return f"Unsupported file format: {filename}. Use PDF, DOCX, or TXT."