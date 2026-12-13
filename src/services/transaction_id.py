"""Generate short, unique customer transaction codes in the GD-xxxx format."""

from __future__ import annotations

import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.transaction import Transaction, TransactionDisplayCode


class TransactionIdExhausted(RuntimeError):
    """No unused four-digit transaction code could be allocated."""


def new_transaction_id(session: Session, *, reserved: set[str] | None = None) -> str:
    """Return an unused GD-0000..GD-9999 code, including pending batch inserts."""
    reserved_ids = reserved if reserved is not None else set()
    for _ in range(100):
        candidate = f"GD-{secrets.randbelow(10_000):04d}"
        if candidate in reserved_ids:
            continue
        exists = session.scalar(select(Transaction.tx_id).where(Transaction.tx_id == candidate))
        display_code_exists = session.scalar(
            select(TransactionDisplayCode.tx_id).where(TransactionDisplayCode.display_code == candidate)
        )
        if exists is None and display_code_exists is None:
            reserved_ids.add(candidate)
            return candidate
    raise TransactionIdExhausted("Không còn mã GD-xxxx khả dụng")


def customer_transaction_code(session: Session, tx_id: str) -> str:
    """Return the transaction's GD code, assigning a stable alias to legacy IDs."""
    if len(tx_id) == 7 and tx_id.startswith("GD-") and tx_id[3:].isdigit():
        return tx_id

    existing = session.get(TransactionDisplayCode, tx_id)
    if existing is not None:
        return existing.display_code

    code = new_transaction_id(session)
    session.add(TransactionDisplayCode(tx_id=tx_id, display_code=code))
    session.flush()
    return code
