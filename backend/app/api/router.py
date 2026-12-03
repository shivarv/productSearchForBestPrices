from fastapi import APIRouter

from app.api.routes import health, meta, notifications, search, tracked_items

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(meta.router)
api_router.include_router(search.router)
api_router.include_router(tracked_items.router)
api_router.include_router(notifications.router)
