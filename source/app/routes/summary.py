from fastapi import APIRouter, Response, UploadFile, File, Form
from fastapi.responses import JSONResponse
import PyPDF2
import io
import json
from typing import Optional, Any
from ..services.call_ollama import call_ollama_api
from ..services.format_res import format_response
from ..config import DEFAULT_MODEL

router = APIRouter()

@router.post("/summarize_file")
async def summarize_file(
    file: UploadFile = File(...),
    model: Optional[str] = Form(DEFAULT_MODEL),
    options: Optional[str] = Form(None)
):
    try:
        # Read file content
        file_content = await file.read()
        content = ""
        
        # Convert options string to dict if provided
        options_dict = json.loads(options) if options else {}
        
        # Process based on file type
        if file.filename.endswith('.pdf'):
            # Process PDF file
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from each page
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                content += page.extract_text() + "\n"
                
        elif file.filename.endswith(('.txt', '.md', '.html')):
            # Process text files
            try:
                content = file_content.decode("utf-8")
            except UnicodeDecodeError:
                return JSONResponse(
                    content={"error": "Could not decode the text file. Please check encoding."},
                    status_code=400
                )
        else:
            return JSONResponse(
                content={"error": "Unsupported file format. Please upload a PDF, TXT, MD, or HTML file."},
                status_code=400
            )
        
        # Create prompt for summarization
        summary_prompt = f"""You are a legal document specialist. I'm sending you a document for analysis. 
        Please provide a comprehensive summary of the document, including:
        1. Document type and purpose
        2. Key parties involved
        3. Main terms and conditions
        4. Important dates or deadlines
        5. Any notable clauses or provisions
        6. Any potential legal issues or concerns
        
        Here's the document content:
        {content}
        """
        
        # Send to model and process response
        payload = {
            "model": model,
            "prompt": summary_prompt,
            "stream": False
        }
        
        if options_dict:
            payload["options"] = options_dict
            
        response = call_ollama_api("api/generate", method="POST", json_data=payload)
        raw_response = response.get("response", "")
        formatted_response = format_response(raw_response)
        
        return Response(content=formatted_response, media_type="text/html")
        
    except json.JSONDecodeError:
        return JSONResponse(
            content={"error": "Invalid options format. Please provide a valid JSON."},
            status_code=400
        )
    except Exception as e:
        return JSONResponse(
            content={"error": f"Error processing file: {str(e)}"},
            status_code=500
        )