from fastapi import FastAPI

from app.api.v1.health import router as health_router
from app.api.v1.notifications import router as notifications_router
from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(
    title="PulseHook",
    description="Event-driven notification delivery system",
    version="0.1.0",
)

app.include_router(health_router)
app.include_router(notifications_router)
