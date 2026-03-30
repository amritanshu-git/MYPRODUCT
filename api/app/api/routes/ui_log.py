"""Ingest UI log lines into a text file on the server (logs directory, gitignored)."""

import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.config.settings import Settings, get_settings
from app.enums.api_route import ApiRouteSegment
from app.enums.log_event import LogEventType
from app.enums.message_key import MessageKey

logger = logging.getLogger(__name__)


class UiLogIngestRequest(BaseModel):
    """Structured log line from the React client."""

    level: str = Field(default="info", max_length=32)
    message: str = Field(..., min_length=1, max_length=4000)
    context: Optional[str] = Field(default=None, max_length=512)


class UiLogIngestResponse(BaseModel):
    """Acknowledgement after persisting a UI log line."""

    message_key: str
    written: bool


def create_ui_log_router() -> APIRouter:
    """
    Factory for POST /logs/ui that appends to logs/ui.txt under the project root.
    """
    router = APIRouter(tags=["logs"])

    @router.post(
        f"/{ApiRouteSegment.LOGS_UI.value}",
        response_model=UiLogIngestResponse,
        summary="Append a UI log line to logs/ui.txt",
    )
    async def post_ui_log(
        body: UiLogIngestRequest,
        settings: Settings = Depends(get_settings),
    ) -> UiLogIngestResponse:
        """
        Persist a single UI log entry for server-side auditing during development.
        """
        log_path: Path = settings.ui_log_path
        settings.logs_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).isoformat()
        line = f"{ts} | {body.level.upper()} | {body.message}"
        if body.context:
            line += f" | ctx={body.context}"
        line += "\n"
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(line)
        logger.info(
            "[%s] UI log ingested level=%s",
            LogEventType.UI_CLIENT.value,
            body.level,
        )
        return UiLogIngestResponse(
            message_key=MessageKey.LOG_INGEST_OK.value,
            written=True,
        )

    return router
