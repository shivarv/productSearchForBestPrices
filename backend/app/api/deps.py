"""FastAPI dependencies: build DAOs and services per request."""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.container import (
    build_notification_service,
    build_price_check_service,
    get_providers,
)
from app.core.database import get_db
from app.dao import PriceSnapshotDAO, TrackedItemDAO, UserDAO
from app.models import User
from app.services.notification_service import NotificationService
from app.services.price_check_service import PriceCheckService
from app.services.search_service import SearchService
from app.services.tracking_service import TrackingService


def get_current_user(db: Session = Depends(get_db)) -> User:
    # Phase 1: single demo user. Replace with real auth in Phase 3.
    return UserDAO(db).get_or_create(get_settings().demo_user_email)


def get_search_service() -> SearchService:
    return SearchService(get_providers())


def get_tracking_service(db: Session = Depends(get_db)) -> TrackingService:
    return TrackingService(TrackedItemDAO(db), PriceSnapshotDAO(db))


def get_notification_service(
    db: Session = Depends(get_db), settings: Settings = Depends(get_settings)
) -> NotificationService:
    return build_notification_service(db, settings)


def get_price_check_service(
    db: Session = Depends(get_db), settings: Settings = Depends(get_settings)
) -> PriceCheckService:
    return build_price_check_service(db, settings)
