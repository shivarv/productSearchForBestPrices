from fastapi import APIRouter, Depends, Query

from app.api.deps import get_search_service
from app.schemas.offer import SearchResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
def search(
    q: str = Query(min_length=2, max_length=200),
    zip: str | None = Query(default=None, pattern=r"^\d{5}$"),
    service: SearchService = Depends(get_search_service),
) -> SearchResponse:
    return service.search(q, zip_code=zip)
