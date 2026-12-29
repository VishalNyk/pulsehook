import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.notification import Channel, NotificationStatus
from app.schemas.notification import (
    NotificationCreate,
    NotificationList,
    NotificationRead,
)
from app.services import notification_service

router = APIRouter(prefix="/api/v1/notifications", tags=["notifications"])


@router.post(
    "",
    response_model=NotificationRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_notification(
    payload: NotificationCreate,
    db: AsyncSession = Depends(get_db),
) -> NotificationRead:
    """Create a new notification."""
    notification = await notification_service.create_notification(db, payload)
    return NotificationRead.model_validate(notification)


@router.get("", response_model=NotificationList)
async def list_notifications(
    status_filter: NotificationStatus | None = Query(default=None, alias="status"),
    channel: Channel | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> NotificationList:
    """List notifications with optional filtering and pagination."""
    items, total = await notification_service.list_notifications(
        db,
        status=status_filter,
        channel=channel,
        limit=limit,
        offset=offset,
    )
    return NotificationList(
        items=[NotificationRead.model_validate(item) for item in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{notification_id}", response_model=NotificationRead)
async def get_notification(
    notification_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> NotificationRead:
    """Retrieve a single notification by ID."""
    notification = await notification_service.get_notification(db, notification_id)
    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )
    return NotificationRead.model_validate(notification)
