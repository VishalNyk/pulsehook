import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Channel, Notification, NotificationStatus
from app.schemas.notification import NotificationCreate


async def create_notification(
    db: AsyncSession,
    payload: NotificationCreate,
) -> Notification:
    """Persist a new notification with initial PENDING status."""
    notification = Notification(
        channel=payload.channel,
        recipient_email=payload.recipient_email,
        recipient_phone=payload.recipient_phone,
        subject=payload.subject,
        body=payload.body,
        status=NotificationStatus.PENDING,
    )
    db.add(notification)
    await db.commit()
    await db.refresh(notification)
    return notification


async def get_notification(
    db: AsyncSession,
    notification_id: uuid.UUID,
) -> Notification | None:
    """Fetch a single notification by its UUID."""
    stmt = select(Notification).where(Notification.id == notification_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_notifications(
    db: AsyncSession,
    *,
    status: NotificationStatus | None = None,
    channel: Channel | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[Notification], int]:
    """Return a paginated list of notifications and the total matching count."""
    filters = []
    if status is not None:
        filters.append(Notification.status == status)
    if channel is not None:
        filters.append(Notification.channel == channel)

    count_stmt = select(func.count()).select_from(Notification)
    items_stmt = (
        select(Notification)
        .order_by(Notification.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    if filters:
        count_stmt = count_stmt.where(*filters)
        items_stmt = items_stmt.where(*filters)

    total = (await db.execute(count_stmt)).scalar_one()
    items = list((await db.execute(items_stmt)).scalars().all())
    return items, total
