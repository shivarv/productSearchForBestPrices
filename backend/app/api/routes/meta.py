from fastapi import APIRouter
from pydantic import BaseModel

from app.core.container import get_providers

router = APIRouter(tags=["meta"])


class AppMeta(BaseModel):
    providers: list[str]
    demo_mode: bool  # True when fake mock prices are being served


@router.get("/meta", response_model=AppMeta)
def meta() -> AppMeta:
    names = list(get_providers())
    return AppMeta(providers=names, demo_mode="mock" in names)
