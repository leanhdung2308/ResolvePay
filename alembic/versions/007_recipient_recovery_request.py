"""Persist recipient-initiated return requests.

Revision ID: 007_recipient_recovery_request
Revises: 006_merge_conv_intake
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "007_recipient_recovery_request"
down_revision: str | None = "006_merge_conv_intake"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "recipient_recovery_request",
        sa.Column("request_id", sa.String(length=64), nullable=False),
        sa.Column("ticket_id", sa.String(length=50), nullable=False),
        sa.Column("tx_id", sa.String(), nullable=False),
        sa.Column("sender_customer_id", sa.String(length=50), nullable=False),
        sa.Column("recipient_customer_id", sa.String(length=50), nullable=False),
        sa.Column("amount", sa.Numeric(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("return_tx_id", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("responded_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["ticket_id"], ["ticket.ticket_id"]),
        sa.ForeignKeyConstraint(["tx_id"], ["transaction.tx_id"]),
        sa.ForeignKeyConstraint(["sender_customer_id"], ["customer.customer_id"]),
        sa.ForeignKeyConstraint(["recipient_customer_id"], ["customer.customer_id"]),
        sa.ForeignKeyConstraint(["return_tx_id"], ["transaction.tx_id"]),
        sa.PrimaryKeyConstraint("request_id"),
        sa.UniqueConstraint("ticket_id", name="uq_recipient_recovery_ticket"),
    )
    op.create_index(
        "ix_recipient_recovery_recipient_status",
        "recipient_recovery_request",
        ["recipient_customer_id", "status"],
    )


def downgrade() -> None:
    op.drop_index("ix_recipient_recovery_recipient_status", table_name="recipient_recovery_request")
    op.drop_table("recipient_recovery_request")
