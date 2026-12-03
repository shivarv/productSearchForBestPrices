from collections.abc import Sequence
from datetime import datetime, timezone
from html import escape

from app.dao import NotificationDAO, UserDAO
from app.models import Notification, PriceSnapshot, TrackedItem
from app.services.deal_detector import DealReason, DealResult
from app.services.email_service import EmailService

_REASON_TEXT = {
    DealReason.TARGET_HIT: "hit your target price",
    DealReason.ALL_TIME_LOW: "is at its lowest price yet",
    DealReason.BELOW_BASELINE: "dropped well below its usual price",
}


class NotificationService:
    def __init__(
        self, notification_dao: NotificationDAO, user_dao: UserDAO, email: EmailService
    ) -> None:
        self._dao = notification_dao
        self._users = user_dao
        self._email = email

    # --- reads used by the API ---
    def list(self, user_id: int, unread_only: bool = False) -> Sequence[Notification]:
        return self._dao.list_for_user(user_id, unread_only=unread_only)

    def unread_count(self, user_id: int) -> int:
        return self._dao.unread_count(user_id)

    def mark_read(self, notification_id: int, user_id: int) -> bool:
        return self._dao.mark_read(notification_id, user_id)

    def mark_all_read(self, user_id: int) -> int:
        return self._dao.mark_all_read(user_id)

    # --- alerting used by the price checker ---
    def notify_deal(
        self, item: TrackedItem, best: PriceSnapshot, deal: DealResult
    ) -> Notification:
        price_label = _price_label(best)
        title = f"{item.query.title()} {_REASON_TEXT[deal.primary]}: {price_label}"
        lines = [
            f"{best.title} at {best.retailer or best.source} — {price_label}",
        ]
        if item.target_price is not None:
            lines.append(f"Your target: ${item.target_price:.2f}/{best.unit or 'unit'}")
        if deal.baseline is not None:
            lines.append(f"Typical (30-day median): ${deal.baseline:.2f}")
        if best.url:
            lines.append(best.url)
        message = "\n".join(lines)

        notification = self._dao.add(
            Notification(
                user_id=item.user_id,
                tracked_item_id=item.id,
                snapshot_id=best.id,
                reason=deal.primary.value,
                title=title,
                message=message,
                channels=["app"],
            )
        )

        user = self._users.get(item.user_id)
        if user and self._email.send(
            to=user.email, subject=title, text=message, html=_html(title, lines)
        ):
            notification.channels = ["app", "email"]
            notification.emailed_at = datetime.now(timezone.utc)
        return notification


def _price_label(s: PriceSnapshot) -> str:
    if s.unit_price is not None and s.unit:
        return f"${s.unit_price:.2f}/{s.unit} (${s.price:.2f})"
    return f"${s.price:.2f}"


def _html(title: str, lines: list[str]) -> str:
    body = "".join(f"<p>{escape(line)}</p>" for line in lines)
    return f"<h2>{escape(title)}</h2>{body}"
