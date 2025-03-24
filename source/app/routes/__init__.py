from .draft import router as draft_router
from .query import router as query_router
from .summary import router as summary_router
from .custom_doc import router as custom_doc_router
from .compare_doc import router as compare_doc_router

__all__ = ['draft_router', 'query_router', 'summary_router', 'custom_doc_router', 'compare_doc_router']