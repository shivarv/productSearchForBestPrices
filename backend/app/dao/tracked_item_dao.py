from collections.abc import Sequence

from sqlalchemy import select

from app.dao.base_dao import BaseDAO
from app.models import TrackedItem


class TrackedItemDAO(BaseDAO[TrackedItem]):
    model = TrackedItem

    def list_for_user(self, user_id: int) -> Sequence[TrackedItem]:
        stmt = (
            select(TrackedItem)
            .where(TrackedItem.user_id == user_id)
            .order_by(TrackedItem.created_at.desc())
        )
        return self.db.scalars(stmt).all()

    def get_for_user(self, item_id: int, user_id: int) -> TrackedItem | None:
        stmt = select(TrackedItem).where(
            TrackedItem.id == item_id, TrackedItem.user_id == user_id
        )
        return self.db.scalar(stmt)

    def list_active(self) -> Sequence[TrackedItem]:
        return self.db.scalars(select(TrackedItem).where(TrackedItem.is_active.is_(True))).all()
