import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.notification import Channel, NotificationStatus


class NotificationCreate(BaseModel):
    """Request payload for creating a notification."""

    channel: Channel
    recipient_email: str | None = Field(default=None, max_length=255)
    recipient_phone: str | None = Field(default=None, max_length=32)
    subject: str | None = Field(default=None, max_length=255)
    body: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_recipient_for_channel(self) -> "NotificationCreate":
        """Ensure the required recipient identifier is provided for the chosen channel."""
        if self.channel == Channel.EMAIL and not self.recipient_email:
            raise ValueError("recipient_email is required when channel is 'email'")
        if self.channel == Channel.SMS and not self.recipient_phone:
            raise ValueError("recipient_phone is required when channel is 'sms'")
        if self.channel == Channel.PUSH and not (
            self.recipient_email or self.recipient_phone
        ):
            raise ValueError(
                "recipient_email or recipient_phone is required when channel is 'push'"
            )
        return self


class NotificationRead(BaseModel):
    """Response representation of a notification."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    channel: Channel
    recipient_email: str | None
    recipient_phone: str | None
    subject: str | None
    body: str
    status: NotificationStatus
    created_at: datetime
    updated_at: datetime


class NotificationList(BaseModel):
    """Paginated list of notifications."""

    items: list[NotificationRead]
    total: int
    limit: int
    offset: int
