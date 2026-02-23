import pdfplumber
from docx import Document

def extract_text(filepath):
    if filepath.endswith('.pdf'):
        return extract_pdf_text(filepath)

    if filepath.endswith('.docx'):
        return extract_docx_text(filepath)

    return "Unsupported file format"

def extract_pdf_text(filepath):
    text = ""
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def extract_docx_text(filepath):
    doc = Document(filepath)
    return "\n".join([para.text for para in doc.paragraphs])
