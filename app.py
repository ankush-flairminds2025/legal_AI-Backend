from fastapi import FastAPI
from source.app.routes.draft import router as draft_router
from source.app.routes.query import router as query_router
from source.app.routes.summary import router as summary_router
from source.app.routes.custom_doc import router as custom_doc_router
from source.app.routes.compare_doc import router as compare_doc_router
from fastapi.middleware.cors import CORSMiddleware

# Create FastAPI app
app = FastAPI(
    title="Ollama API Integration",
    description="A FastAPI service to interact with Ollama models",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)


# API Routes
@app.get("/")
async def root():
    """Root endpoint that provides basic API information"""
    return {"message": "Ollama API Integration", "docs": "/docs"}

app.include_router(draft_router, prefix="/api/legal-draft")
app.include_router(query_router, prefix="/api/query-process")
app.include_router(summary_router, prefix="/api/summary")
app.include_router(custom_doc_router, prefix="/api/custom-doc")
app.include_router(compare_doc_router, prefix="/api/compare-doc")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)