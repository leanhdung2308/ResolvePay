"""Persisted requests for voluntary return of an internal P2P transfer."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.services.db import Base


class RecipientRecoveryRequest(Base):
    __tablename__ = "recipient_recovery_request"
    __table_args__ = (
        UniqueConstraint("ticket_id", name="uq_recipient_recovery_ticket"),
        Index("ix_recipient_recovery_recipient_status", "recipient_customer_id", "status"),
    )

    request_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    ticket_id: Mapped[str] = mapped_column(ForeignKey("ticket.ticket_id"), nullable=False)
    tx_id: Mapped[str] = mapped_column(ForeignKey("transaction.tx_id"), nullable=False)
    sender_customer_id: Mapped[str] = mapped_column(ForeignKey("customer.customer_id"), nullable=False)
    recipient_customer_id: Mapped[str] = mapped_column(ForeignKey("customer.customer_id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="PENDING")
    return_tx_id: Mapped[str | None] = mapped_column(ForeignKey("transaction.tx_id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
