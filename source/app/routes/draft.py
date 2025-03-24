from fastapi import Response, APIRouter

router = APIRouter()

@router.get("/draft_document")
async def draft_document():
    try:
        return {'response':
                {
                    'Property Sale & Purchase' : ['Sale Deed', 'Agreement for Sale', 'Gift Deed', 'Partition Deed'],
                    'Lease & Rental Agreements' : ['Commercial Lease Agreement', 'Residential Rental Agreement']
                }}
    except Exception as e:
        return Response(content=f"<h1>Error</h1><p>{str(e)}</p>", media_type="text/html", status_code=500)