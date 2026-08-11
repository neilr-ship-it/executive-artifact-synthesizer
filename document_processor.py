import PyPDF2
from docx import Document
from pptx import Presentation
import pandas as pd
import io

from guardrails import MAX_EXTRACTED_CHARACTERS, UserFacingError

def extract_text_from_file(uploaded_file):
    """
    Extract text from various file types.
    Returns: (text, file_type)
    """
    text = ""
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    try:
        if file_type == 'pdf':
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            for page in pdf_reader.pages:
                text += page.extract_text()
        
        elif file_type == 'docx':
            doc = Document(uploaded_file)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        
        elif file_type == 'pptx':
            prs = Presentation(uploaded_file)
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
        
        elif file_type == 'xlsx':
            df = pd.read_excel(uploaded_file)
            text = df.to_string()
        
        elif file_type == 'csv':
            df = pd.read_csv(uploaded_file)
            text = df.to_string()
        
        text = text.strip()
        if not text:
            raise UserFacingError(
                "No readable text was found. Scanned PDFs need OCR and are not supported in this demo."
            )
        if len(text) > MAX_EXTRACTED_CHARACTERS:
            text = text[:MAX_EXTRACTED_CHARACTERS]
        return text, file_type
    
    except UserFacingError:
        raise
    except Exception as exc:
        raise UserFacingError(
            "The file could not be read. Confirm it is not encrypted or damaged."
        ) from exc
