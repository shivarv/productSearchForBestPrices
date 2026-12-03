from collections.abc import Sequence

from sqlalchemy import func, select, update

from app.dao.base_dao import BaseDAO
from app.models import Notification


class NotificationDAO(BaseDAO[Notification]):
    model = Notification

    def list_for_user(
        self, user_id: int, unread_only: bool = False, limit: int = 50
    ) -> Sequence[Notification]:
        stmt = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            stmt = stmt.where(Notification.is_read.is_(False))
        stmt = stmt.order_by(Notification.created_at.desc()).limit(limit)
        return self.db.scalars(stmt).all()

    def unread_count(self, user_id: int) -> int:
        stmt = select(func.count()).where(
            Notification.user_id == user_id, Notification.is_read.is_(False)
        )
        return self.db.scalar(stmt) or 0

    def mark_read(self, notification_id: int, user_id: int) -> bool:
        result = self.db.execute(
            update(Notification)
            .where(Notification.id == notification_id, Notification.user_id == user_id)
            .values(is_read=True)
        )
        return result.rowcount > 0

    def mark_all_read(self, user_id: int) -> int:
        result = self.db.execute(
            update(Notification)
            .where(Notification.user_id == user_id, Notification.is_read.is_(False))
            .values(is_read=True)
        )
        return result.rowcount
