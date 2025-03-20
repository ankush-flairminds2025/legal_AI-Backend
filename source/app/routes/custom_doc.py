from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Response
from typing import Optional
import json
from ..services.format_res import format_response
from ..services.call_ollama import call_ollama_api
from ..services.custom_prompt import customised_prompt
from ..config import DEFAULT_MODEL

router = APIRouter()

@router.post("/generate_document_format")
async def generate_document_format(
    sample_file: Optional[UploadFile] = File(None),
    document_type: str = Form(...),
    options: Optional[str] = Form(None),
    model: Optional[str] = Form(DEFAULT_MODEL)
):
    """
    Generates a document format based on a sample document (optional) and user input.
    """
    try:
        sample_text = ""
        if sample_file:  # Check if sample_file was provided
            sample_text = customised_prompt(sample_file)
        options_dict = json.loads(options) if options else {}

        prompt = f"""
        Generate a template or format for a {document_type} document.
        """
        if sample_text:
            prompt += f"""Generate a {document_type} document which has this following template: {sample_text}"""

        if options_dict:
            prompt += f"\nAdditional Options: {options_dict}"

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }

        response = await call_ollama_api("api/generate", method="POST", json_data=payload)
        raw_response = response.get("response", "")
        formatted_response = format_response(raw_response)

        return Response(content=formatted_response, media_type="text/html")

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid options format. Please provide a valid JSON.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")