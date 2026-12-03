from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.deps import get_current_user, get_price_check_service, get_tracking_service
from app.models import User
from app.schemas.tracked_item import (
    SnapshotOut,
    TrackedItemCreate,
    TrackedItemOut,
    TrackedItemUpdate,
)
from app.services.price_check_service import PriceCheckService
from app.services.tracking_service import NotFoundError, TrackingService

router = APIRouter(prefix="/tracked-items", tags=["tracked-items"])


def _not_found(exc: NotFoundError) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("", response_model=list[TrackedItemOut])
def list_items(
    user: User = Depends(get_current_user),
    service: TrackingService = Depends(get_tracking_service),
) -> list[TrackedItemOut]:
    return service.list(user.id)


@router.post("", response_model=TrackedItemOut, status_code=status.HTTP_201_CREATED)
def create_item(
    data: TrackedItemCreate,
    user: User = Depends(get_current_user),
    service: TrackingService = Depends(get_tracking_service),
    checker: PriceCheckService = Depends(get_price_check_service),
) -> TrackedItemOut:
    item = service.create(user.id, data)
    checker.check_item(item)  # seed history immediately so the card shows a price
    return service.to_out(item)


@router.patch("/{item_id}", response_model=TrackedItemOut)
def update_item(
    item_id: int,
    data: TrackedItemUpdate,
    user: User = Depends(get_current_user),
    service: TrackingService = Depends(get_tracking_service),
) -> TrackedItemOut:
    try:
        return service.to_out(service.update(item_id, user.id, data))
    except NotFoundError as exc:
        raise _not_found(exc) from exc


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    user: User = Depends(get_current_user),
    service: TrackingService = Depends(get_tracking_service),
) -> Response:
    try:
        service.delete(item_id, user.id)
    except NotFoundError as exc:
        raise _not_found(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{item_id}/check", response_model=TrackedItemOut)
def check_now(
    item_id: int,
    user: User = Depends(get_current_user),
    service: TrackingService = Depends(get_tracking_service),
    checker: PriceCheckService = Depends(get_price_check_service),
) -> TrackedItemOut:
    try:
        item = service.get(item_id, user.id)
    except NotFoundError as exc:
        raise _not_found(exc) from exc
    checker.check_item(item)
    return service.to_out(item)


@router.get("/{item_id}/history", response_model=list[SnapshotOut])
def history(
    item_id: int,
    days: int = 90,
    user: User = Depends(get_current_user),
    service: TrackingService = Depends(get_tracking_service),
) -> list[SnapshotOut]:
    try:
        return [SnapshotOut.model_validate(s) for s in service.history(item_id, user.id, days)]
    except NotFoundError as exc:
        raise _not_found(exc) from exc
