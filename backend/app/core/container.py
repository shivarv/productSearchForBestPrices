"""Object wiring shared by the API and the worker (no FastAPI imports here)."""

from datetime import timedelta
from functools import lru_cache

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.dao import NotificationDAO, PriceSnapshotDAO, TrackedItemDAO, UserDAO
from app.providers.base import PriceProvider
from app.providers.registry import build_providers
from app.services.email_service import EmailService
from app.services.notification_service import NotificationService
from app.services.price_check_service import PriceCheckService
from app.services.search_service import SearchService


@lru_cache
def get_providers() -> dict[str, PriceProvider]:
    return build_providers(get_settings())


def build_notification_service(db: Session, settings: Settings) -> NotificationService:
    return NotificationService(NotificationDAO(db), UserDAO(db), EmailService(settings))


def build_price_check_service(db: Session, settings: Settings) -> PriceCheckService:
    return PriceCheckService(
        items=TrackedItemDAO(db),
        snapshots=PriceSnapshotDAO(db),
        search=SearchService(get_providers()),
        notifications=build_notification_service(db, settings),
        alert_cooldown=timedelta(hours=settings.alert_cooldown_hours),
    )
