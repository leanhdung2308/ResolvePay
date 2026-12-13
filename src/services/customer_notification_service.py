"""Append-only, idempotent in-app notifications for complaint owners."""

from __future__ import annotations

import logging
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from src.models.customer_notification import CustomerNotification
from src.services.db import SessionLocal

logger = logging.getLogger(__name__)


def create_customer_notification(
    *, customer_id: str, ticket_id: str, event_code: str, title: str, body: str
) -> bool:
    """Create one durable notice per ticket event; safe for periodic scanner retries."""
    try:
        with SessionLocal.begin() as db:
            existing = db.scalar(
                select(CustomerNotification.notification_id).where(
                    CustomerNotification.ticket_id == ticket_id,
                    CustomerNotification.event_code == event_code,
                )
            )
            if existing:
                return True
            db.add(
                CustomerNotification(
                    notification_id=f"NTF-{uuid4().hex[:16].upper()}",
                    customer_id=customer_id,
                    ticket_id=ticket_id,
                    event_code=event_code,
                    title=title,
                    body=body,
                )
            )
        return True
    except IntegrityError:
        # Another worker may have inserted the same event between select and insert.
        logger.info("Customer notification already exists for %s/%s", ticket_id, event_code)
        return True
    except Exception:
        # Notification delivery must not roll back the complaint state transition.
        logger.exception("Could not create customer notification for ticket %s", ticket_id)
        return False
