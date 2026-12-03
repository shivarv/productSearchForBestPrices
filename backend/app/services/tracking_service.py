from collections.abc import Sequence

from app.dao import PriceSnapshotDAO, TrackedItemDAO
from app.models import PriceSnapshot, TrackedItem
from app.schemas.tracked_item import (
    SnapshotOut,
    TrackedItemCreate,
    TrackedItemOut,
    TrackedItemUpdate,
)


class NotFoundError(Exception):
    pass


class TrackingService:
    """CRUD for a user's watchlist."""

    def __init__(self, items: TrackedItemDAO, snapshots: PriceSnapshotDAO) -> None:
        self._items = items
        self._snapshots = snapshots

    def list(self, user_id: int) -> list[TrackedItemOut]:
        return [self._to_out(i) for i in self._items.list_for_user(user_id)]

    def get(self, item_id: int, user_id: int) -> TrackedItem:
        item = self._items.get_for_user(item_id, user_id)
        if item is None:
            raise NotFoundError(f"Tracked item {item_id} not found")
        return item

    def create(self, user_id: int, data: TrackedItemCreate) -> TrackedItem:
        item = TrackedItem(user_id=user_id, **data.model_dump())
        item.query = item.query.strip()
        return self._items.add(item)

    def update(self, item_id: int, user_id: int, data: TrackedItemUpdate) -> TrackedItem:
        item = self.get(item_id, user_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(item, field, value)
        return item

    def delete(self, item_id: int, user_id: int) -> None:
        self._items.delete(self.get(item_id, user_id))

    def history(self, item_id: int, user_id: int, days: int = 90) -> Sequence[PriceSnapshot]:
        self.get(item_id, user_id)
        return self._snapshots.history(item_id, days=days)

    def to_out(self, item: TrackedItem) -> TrackedItemOut:
        return self._to_out(item)

    def _to_out(self, item: TrackedItem) -> TrackedItemOut:
        out = TrackedItemOut.model_validate(item)
        best = self._snapshots.latest_best(item.id)
        out.best_offer = SnapshotOut.model_validate(best) if best else None
        return out
