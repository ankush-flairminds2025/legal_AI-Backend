from fastapi import UploadFile, HTTPException
import io
import PyPDF2

def extract_text_from_file(file: UploadFile) -> str:
    """Extracts text from uploaded PDF or text-based files."""
    file_content = file.file.read()
    content = ""

    if file.filename.endswith('.pdf'):
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            content += page.extract_text() + "\n"
    elif file.filename.endswith(('.txt', '.md', '.html')):
        try:
            content = file_content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(status_code=400, detail="Could not decode the text file. Please check encoding.")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload a PDF, TXT, MD, or HTML file.")

    return content