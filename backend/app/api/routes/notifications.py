from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user, get_notification_service
from app.models import User
from app.schemas.notification import NotificationOut, UnreadCount
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationOut])
def list_notifications(
    unread: bool = False,
    user: User = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> list[NotificationOut]:
    return [NotificationOut.model_validate(n) for n in service.list(user.id, unread_only=unread)]


@router.get("/unread-count", response_model=UnreadCount)
def unread_count(
    user: User = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> UnreadCount:
    return UnreadCount(unread=service.unread_count(user.id))


@router.post("/read-all", response_model=UnreadCount)
def mark_all_read(
    user: User = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> UnreadCount:
    service.mark_all_read(user.id)
    return UnreadCount(unread=0)


@router.post("/{notification_id}/read", status_code=status.HTTP_204_NO_CONTENT)
def mark_read(
    notification_id: int,
    user: User = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service),
) -> None:
    if not service.mark_read(notification_id, user.id):
        raise HTTPException(status_code=404, detail="Notification not found")
