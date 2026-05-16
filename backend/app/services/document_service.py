import PyPDF2
from PIL import Image
import pytesseract
from docx import Document as DocxDocument
import io
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process medical documents - PDF, images, DOCX"""
    
    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text.strip()
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            return ""
    
    @staticmethod
    def extract_text_from_image(file_content: bytes) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(io.BytesIO(file_content))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Perform OCR
            text = pytesseract.image_to_string(image, lang='eng')
            
            return text.strip()
        except Exception as e:
            logger.error(f"OCR extraction error: {e}")
            return ""
    
    @staticmethod
    def extract_text_from_docx(file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc = DocxDocument(io.BytesIO(file_content))
            
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
            
            return text.strip()
        except Exception as e:
            logger.error(f"DOCX extraction error: {e}")
            return ""
    
    @classmethod
    def process_document(cls, filename: str, file_content: bytes) -> Dict[str, Any]:
        """Process document based on file type"""
        extension = filename.lower().split('.')[-1]
        
        extracted_text = ""
        
        if extension == 'pdf':
            extracted_text = cls.extract_text_from_pdf(file_content)
        elif extension in ['png', 'jpg', 'jpeg']:
            extracted_text = cls.extract_text_from_image(file_content)
        elif extension == 'docx':
            extracted_text = cls.extract_text_from_docx(file_content)
        else:
            logger.warning(f"Unsupported file type: {extension}")
        
        return {
            "extracted_text": extracted_text,
            "file_type": extension,
            "text_length": len(extracted_text)
        }
