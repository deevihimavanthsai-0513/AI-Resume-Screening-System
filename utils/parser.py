import docx
from pdfminer.high_level import extract_text

def extract_resume_text(file_path):
    text = ""

    # If PDF
    if file_path.endswith(".pdf"):
        text = extract_text(file_path)

    # If DOCX
    elif file_path.endswith(".docx"):
        doc = docx.Document(file_path)
        text = " ".join([para.text for para in doc.paragraphs])

    return text
