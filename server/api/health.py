"""Health checks (DEP-04)."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from server.db import get_session

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/health", tags=["health"])


class Health(BaseModel):
    status: str = "ok"


@router.get("/live")
def live() -> Health:
    """The process is running. Does not touch the database."""
    return Health()


@router.get("/ready")
def ready(session: Annotated[Session, Depends(get_session)]) -> Health:
    """The app can serve requests, including the database."""
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.warning("database is not ready", extra={"fields": {"error": type(exc).__name__}})
        raise HTTPException(503) from exc
    return Health()
