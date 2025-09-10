import PyPDF2
import pdfplumber
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class PDFExtractor:
    def __init__(self):
        pass
    
    def extract_text_pypdf2(self, pdf_path: str) -> Optional[str]:
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_content = []
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text_content.append(page.extract_text())
                
                return "\n".join(text_content)
        except Exception as e:
            logger.error(f"PyPDF2 extraction failed for {pdf_path}: {str(e)}")
            return None
    
    def extract_text_pdfplumber(self, pdf_path: str) -> Optional[str]:
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text_content = []
                
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
                
                return "\n".join(text_content)
        except Exception as e:
            logger.error(f"pdfplumber extraction failed for {pdf_path}: {str(e)}")
            return None
    
    def extract_text(self, pdf_path: str) -> str:
        text = self.extract_text_pdfplumber(pdf_path)
        
        if not text or len(text.strip()) < 10:
            logger.info(f"Fallback to PyPDF2 for {pdf_path}")
            text = self.extract_text_pypdf2(pdf_path)
        
        if not text:
            raise ValueError(f"Could not extract text from PDF: {pdf_path}")
        
        return self.clean_text(text)
    
    def clean_text(self, text: str) -> str:
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 2:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)