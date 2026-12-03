import logging
from datetime import datetime, timedelta, timezone

from app.dao import PriceSnapshotDAO, TrackedItemDAO
from app.models import PriceSnapshot, TrackedItem
from app.services.deal_detector import DealInput, DealResult, detect_deal
from app.services.notification_service import NotificationService
from app.services.search_service import SearchService

log = logging.getLogger(__name__)


class PriceCheckService:
    """Fetch prices for tracked items, store snapshots, and alert on deals."""

    def __init__(
        self,
        items: TrackedItemDAO,
        snapshots: PriceSnapshotDAO,
        search: SearchService,
        notifications: NotificationService,
        alert_cooldown: timedelta,
    ) -> None:
        self._items = items
        self._snapshots = snapshots
        self._search = search
        self._notifications = notifications
        self._cooldown = alert_cooldown

    def check_all_active(self) -> int:
        count = 0
        for item in self._items.list_active():
            try:
                with self._items.db.begin_nested():  # savepoint per item
                    self.check_item(item)
                count += 1
            except Exception:  # one bad item must not stop the batch
                log.exception("Price check failed for tracked item %s", item.id)
        return count

    def check_item(self, item: TrackedItem) -> DealResult | None:
        now = datetime.now(timezone.utc)
        result = self._search.search(item.query, zip_code=item.zip_code, sources=item.sources)
        item.last_checked_at = now
        if not result.offers:
            log.info("No offers for %r (errors: %s)", item.query, result.errors)
            return None

        snapshots = self._snapshots.add_many(
            [
                PriceSnapshot(
                    tracked_item_id=item.id,
                    captured_at=now,
                    **o.model_dump(include={"source", "retailer", "title", "url",
                                            "image_url", "price", "unit", "unit_price"}),
                )
                for o in result.offers
            ]
        )
        best = min(snapshots, key=lambda s: s.comparable_price)

        deal = detect_deal(
            DealInput(
                best_price=best.comparable_price,
                target_price=item.target_price,
                drop_percent=item.drop_percent,
                recent_daily_bests=self._snapshots.daily_bests(item.id, days=30, before=now),
                all_daily_bests=self._snapshots.daily_bests(item.id, before=now),
                last_alerted_price=item.last_alerted_price,
                last_alerted_at=item.last_alerted_at,
                now=now,
                cooldown=self._cooldown,
            )
        )
        if deal is not None:
            self._notifications.notify_deal(item, best, deal)
            item.last_alerted_price = best.comparable_price
            item.last_alerted_at = now
            log.info("Deal for %r: %s at %s", item.query, deal.reasons, best.comparable_price)
        return deal
