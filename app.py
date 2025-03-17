from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
import requests
import os
import re
import json
import html
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

load_dotenv()


# Create FastAPI app
app = FastAPI(
    title="Ollama API Integration",
    description="A FastAPI service to interact with Ollama models",
    version="1.0.1"
)

# Constants
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL")

if not OLLAMA_BASE_URL:
    raise ValueError("OLLAMA_BASE_URL is not set. Please set it in the environment variables or .env file.")


# Request Models
class QueryRequest(BaseModel):
    domain: str
    sub_domain: str
    model: Optional[str] = DEFAULT_MODEL
    prompt: str
    options: Optional[Dict[str, Any]] = None
    format_output: Optional[bool] = True #added format output

class FormattedContent(BaseModel):
    text: str
    html: Optional[str] = None

# Response Models
class QueryResponse(BaseModel):
    model: str
    response: Any

class ModelInfo(BaseModel):
    name: str
    modified_at: str
    size: int
    digest: str
    details: Dict[str, Any]

class ModelsResponse(BaseModel):
    models: List[ModelInfo]

# Helper functions
def call_ollama_api(endpoint: str, method: str = "GET", json_data: Dict = None) -> Dict:
    """Make request to Ollama API using requests library"""
    url = f"{OLLAMA_BASE_URL}/{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=60.0)
        elif method == "POST":
            response = requests.post(url, json=json_data, timeout=600.0)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as exc:
        raise HTTPException(status_code=503, detail=f"Error communicating with Ollama: {str(exc)}")
    except requests.exceptions.HTTPError as exc:
        raise HTTPException(status_code=exc.response.status_code, detail=f"Ollama API error: {exc.response.text}")

def format_response(text):
    try:
        # Check if the entire response is a JSON object
        json_data = json.loads(text)
        return json.dumps(json_data)
    except json.JSONDecodeError:
        # Not a complete JSON object, continue with formatting
        pass
    
    # Create HTML version for rich formatting
    html_version = text
    
    # Process code blocks first (store and replace to protect them from other formatting)
    code_blocks = []
    
    def replace_code_block(match):
        language = match.group(1) or ""
        code = match.group(2)
        # Keep indentation intact by using <pre> tag
        formatted_code = f'<pre class="code-block {language}">{html.escape(code)}</pre>'
        code_blocks.append(formatted_code)
        return f"__CODE_BLOCK_{len(code_blocks)-1}__"
    
    html_version = re.sub(r'```([a-zA-Z0-9]*)\n(.*?)\n```', replace_code_block, html_version, flags=re.DOTALL)
    
    # Format inline code
    inline_code_blocks = []
    
    def replace_inline_code(match):
        code = match.group(1)
        formatted_code = f'<code>{html.escape(code)}</code>'
        inline_code_blocks.append(formatted_code)
        return f"__INLINE_CODE_{len(inline_code_blocks)-1}__"
    
    html_version = re.sub(r'`([^`]+)`', replace_inline_code, html_version)
    
    # Format bold text
    html_version = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', html_version)
    
    # Format italic text
    html_version = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', html_version)
    
    # Format headers
    for i in range(6, 0, -1):
        pattern = r'^' + r'#' * i + r' (.+)$'
        html_version = re.sub(pattern, f'<h{i}>\\1</h{i}>', html_version, flags=re.MULTILINE)
    
    # Format bullet points
    html_version = re.sub(r'^(\s*)-\s+(.+)$', r'\1<li>\2</li>', html_version, flags=re.MULTILINE)
    
    # Format numbered lists
    html_version = re.sub(r'^(\s*)(\d+)\.\s+(.+)$', r'\1<li value="\2">\3</li>', html_version, flags=re.MULTILINE)
    
    # Replace code block placeholders with the actual HTML
    for i, block in enumerate(code_blocks):
        html_version = html_version.replace(f"__CODE_BLOCK_{i}__", block)
    
    # Replace inline code placeholders
    for i, code in enumerate(inline_code_blocks):
        html_version = html_version.replace(f"__INLINE_CODE_{i}__", code)
    
    # Ensure line breaks and paragraphs are properly separated
    html_version = re.sub(r'\n\n+', '</p><p>', html_version)
    html_version = re.sub(r'\n', '<br>', html_version)
    html_version = f"<p>{html_version}</p>"
    
    return html_version #return only the html string.

def generate_prompt(domain: str, sub_domain: str, options: Optional[Dict[str, Any]] = None) -> str:
    """Generates a prompt based on domain, sub-domain, and options."""
    prompt = f"Act as a seasoned property lawyer in India specializing in real estate {domain}. Your task is to draft {sub_domain} document that adheres to Indian property laws and best legal practices.\n\nContext (Setting the Scene):\nLegal Domain: Property Law (Real Estate Transactions)\nJurisdiction: India (Adaptable to specific state laws like Karnataka, Maharashtra, etc.)\nParties Involved:\nSELLER: The absolute owner of the property\nPURCHASER: The buyer acquiring the property under specified terms\nBackground Information:\nThe SELLER is in possession of a residential/commercial property with clear and marketable title.\nThe PURCHASER has agreed to buy the property at a mutually agreed sale consideration.\nThe agreement will establish the terms of sale, payment structure, possession transfer, and legal obligations of both parties.\n\nObjective (Defining the Task):\nDraft a legally sound and comprehensive Agreement for Sale between a seller and a purchaser.\nEnsure that the document:\nClearly defines the sale consideration, advance payment, and balance payment terms.\nOutlines the obligations of the seller, including delivering a clear title, obtaining necessary permissions, and ensuring no encumbrances.\nSpecifies the rights of the purchaser, including the ability to assign or nominate another party.\nIncludes indemnity clauses, dispute resolution terms, and provisions for specific performance in case of breach.\n\nFormat (Specifying the Output Structure):\nUse formal legal language with precise legal terminology.\nThe document should include:\nTitle: \"Agreement for Sale\"\nIntroductory Clauses: Identifying the seller, purchaser, and property details.\nRecitals: Providing background on ownership, encumbrances, and agreement to sell.\nMain Clauses:\nSale consideration and payment structure\nPossession and execution of the Sale Deed\nSeller’s warranties and title assurance\nBuyer’s rights and obligations\nDispute resolution mechanism\nIndemnity and liabilities\nStamp duty and registration charges\nSchedule of Property: Describing property dimensions, boundaries, and building details.\nSignatures & Witnesses Section: Ensuring legal enforceability.\n\nAdditional Considerations:\nEnsure that possession transfer conditions comply with The Transfer of Property Act, 1882.\nInclude necessary state-specific stamp duty and registration requirements (e.g., Karnataka Stamp Act, 1957).\nThe agreement must be structured in a clear, clause-based format to avoid ambiguity and legal disputes.\nDeliver a legally binding draft that meets these specifications."
    if options:
        prompt += f"Options: {options}. "
    return prompt

# API Routes
@app.get("/")
def root():
    """Root endpoint that provides basic API information"""
    return {"message": "Ollama API Integration", "docs": "/docs"}

@app.post("/query")
def query(request: QueryRequest):
    try:
        
        prompt = generate_prompt(request.domain, request.sub_domain, request.options)

        payload = {
            "model": DEFAULT_MODEL,
            "prompt": prompt,
            "stream": False
        }
        
        if request.options:
            payload["options"] = request.options
            
        response = call_ollama_api("api/generate", method="POST", json_data=payload)
        raw_response = response.get("response", "")
        
        # Format the response if requested
        if request.format_output:
            formatted_response = format_response(raw_response)
        else:
            formatted_response = raw_response
        
        return Response(content=formatted_response, media_type="text/html")
        
    except Exception as e:
        return Response(content=f"<h1>Error</h1><p>{str(e)}</p>", media_type="text/html", status_code=500)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)