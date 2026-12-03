from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import Date, cast, func, select

from app.dao.base_dao import BaseDAO
from app.models import PriceSnapshot


def _comparable():
    return func.coalesce(PriceSnapshot.unit_price, PriceSnapshot.price)


class PriceSnapshotDAO(BaseDAO[PriceSnapshot]):
    model = PriceSnapshot

    def add_many(self, snapshots: list[PriceSnapshot]) -> list[PriceSnapshot]:
        self.db.add_all(snapshots)
        self.db.flush()
        return snapshots

    def latest_best(self, tracked_item_id: int) -> PriceSnapshot | None:
        """Cheapest offer from the most recent check."""
        last_time = self.db.scalar(
            select(func.max(PriceSnapshot.captured_at)).where(
                PriceSnapshot.tracked_item_id == tracked_item_id
            )
        )
        if last_time is None:
            return None
        stmt = (
            select(PriceSnapshot)
            .where(
                PriceSnapshot.tracked_item_id == tracked_item_id,
                PriceSnapshot.captured_at == last_time,
            )
            .order_by(_comparable().asc())
            .limit(1)
        )
        return self.db.scalar(stmt)

    def history(self, tracked_item_id: int, days: int = 90) -> Sequence[PriceSnapshot]:
        since = datetime.now(timezone.utc) - timedelta(days=days)
        stmt = (
            select(PriceSnapshot)
            .where(
                PriceSnapshot.tracked_item_id == tracked_item_id,
                PriceSnapshot.captured_at >= since,
            )
            .order_by(PriceSnapshot.captured_at.asc())
        )
        return self.db.scalars(stmt).all()

    def daily_bests(
        self, tracked_item_id: int, days: int | None = None, before: datetime | None = None
    ) -> list[Decimal]:
        """Lowest comparable price per calendar day, oldest first."""
        day = cast(PriceSnapshot.captured_at, Date)
        stmt = select(func.min(_comparable())).where(
            PriceSnapshot.tracked_item_id == tracked_item_id
        )
        if days is not None:
            stmt = stmt.where(
                PriceSnapshot.captured_at >= datetime.now(timezone.utc) - timedelta(days=days)
            )
        if before is not None:
            stmt = stmt.where(PriceSnapshot.captured_at < before)
        stmt = stmt.group_by(day).order_by(day)
        return [Decimal(v) for v in self.db.scalars(stmt).all()]
