from fastapi import APIRouter, Response
from ..services.format_res import format_response
from ..services.call_ollama import call_ollama_api
from ..services.prompt_gen import generate_prompt
from ..models.request_models import QueryRequest
from ..config import DEFAULT_MODEL

router = APIRouter()

@router.post("/query")
async def query(request: QueryRequest):
    try:
        
        prompt = generate_prompt(request.domain, request.sub_domain, request.options)

        payload = {
            "model": DEFAULT_MODEL,
            "prompt": prompt,
            "stream": False
        }
        
        if request.options:
            payload["options"] = request.options
            
        response = await call_ollama_api("api/generate", method="POST", json_data=payload)
        raw_response = response.get("response", "")
        
        # Format the response if requested
        if request.format_output:
            formatted_response = format_response(raw_response)
        else:
            formatted_response = raw_response
        
        return Response(content=formatted_response, media_type="text/html")
        
    except Exception as e:
        return Response(content=f"<h1>Error</h1><p>{str(e)}</p>", media_type="text/html", status_code=500)