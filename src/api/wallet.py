"""Authenticated v2 wallet read endpoints."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.api.transactions import get_authenticated_user_id
from src.models.customer import Customer
from src.models.ledger import LedgerDirection, LedgerEntry
from src.models.transaction import Account, AccountType, Transaction, TransactionStatus
from src.services.db import get_db
from src.services.transaction_id import customer_transaction_code

router = APIRouter(tags=["Wallet"])


def _number(value: Decimal) -> int | float:
    return int(value) if value == value.to_integral_value() else float(value)


def _iso(value: datetime) -> str:
    return (
        value.replace(tzinfo=UTC).astimezone(UTC).isoformat().replace("+00:00", "Z")
        if value.tzinfo is None
        else value.astimezone(UTC).isoformat().replace("+00:00", "Z")
    )


class WalletResponse(BaseModel):
    account_id: str
    balance: int | float
    status: str


class WalletTransaction(BaseModel):
    tx_id: str
    display_tx_id: str = ""
    amount: int | float
    status: str
    created_at: str
    counterparty_id: str | None = None
    merchant_id: str | None = None
    reference_code: str | None = None
    money_deducted: bool
    direction: str
    counterparty_phone: str | None = None
    can_complain: bool = True


class WalletTransactionsResponse(BaseModel):
    transactions: list[WalletTransaction]


def _owner_account(db: Session, owner_id: str) -> Account:
    account = db.scalar(select(Account).where(Account.customer_id == owner_id, Account.type == "personal"))
    if account is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail={"error_code": "NOT_OWNER", "message": "NOT_OWNER"})
    return account


@router.get("/wallet", response_model=WalletResponse)
def get_wallet(
    user_id: Annotated[str, Depends(get_authenticated_user_id)], db: Annotated[Session, Depends(get_db)]
) -> WalletResponse:
    account = _owner_account(db, user_id)
    return WalletResponse(account_id=account.account_id, balance=_number(account.balance), status=account.status.value)


@router.get("/wallet/transactions", response_model=WalletTransactionsResponse)
def get_wallet_transactions(
    user_id: Annotated[str, Depends(get_authenticated_user_id)],
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> WalletTransactionsResponse:
    _owner_account(db, user_id)
    # Các giao dịch do khách hiện tại khởi tạo (chuyển tiền, thanh toán, hoàn tiền).
    owned_rows = db.execute(
        select(Transaction, Customer.phone_number)
        .outerjoin(Customer, Customer.customer_id == Transaction.counterparty_id)
        .where(Transaction.owner_id == user_id)
        .order_by(Transaction.created_at.desc(), Transaction.tx_id.desc())
        .limit(limit)
    ).all()
    # Chuyển tiền thành công chỉ có một Transaction thuộc người gửi. Lịch sử
    # ví người nhận phải được dựng từ bút toán CREDIT đã ghi vào tài khoản đó.
    incoming_rows = db.execute(
        select(Transaction, Customer.phone_number)
        .join(LedgerEntry, LedgerEntry.tx_id == Transaction.tx_id)
        .join(Account, Account.account_id == LedgerEntry.account_id)
        .join(Customer, Customer.customer_id == Transaction.owner_id)
        .where(
            Account.customer_id == user_id,
            Account.type == AccountType.PERSONAL,
            LedgerEntry.direction == LedgerDirection.CREDIT,
            LedgerEntry.proposal_id.is_(None),
            Transaction.counterparty_id == user_id,
            Transaction.owner_id != user_id,
            Transaction.status == TransactionStatus.SUCCESS,
        )
        .order_by(Transaction.created_at.desc(), Transaction.tx_id.desc())
        .limit(limit)
    ).all()

    transactions: dict[str, WalletTransaction] = {}
    for row, phone in owned_rows:
        is_refund = bool(row.reference_code and row.reference_code.startswith("REFUND-"))
        direction = "incoming" if is_refund and row.status == TransactionStatus.SUCCESS else "outgoing"
        transactions[row.tx_id] = WalletTransaction(
            tx_id=row.tx_id,
            amount=_number(row.amount),
            status=row.status.value,
            created_at=_iso(row.created_at),
            counterparty_id=row.counterparty_id,
            merchant_id=row.merchant_id,
            reference_code=row.reference_code,
            money_deducted=row.money_deducted,
            direction=direction,
            counterparty_phone=phone,
            can_complain=not is_refund,
        )

    for row, sender_phone in incoming_rows:
        transactions[row.tx_id] = WalletTransaction(
            tx_id=row.tx_id,
            amount=_number(row.amount),
            status=row.status.value,
            created_at=_iso(row.created_at),
            counterparty_id=row.owner_id,
            merchant_id=row.merchant_id,
            reference_code=row.reference_code,
            money_deducted=False,
            direction="incoming",
            counterparty_phone=sender_phone,
            can_complain=False,
        )

    display_codes = {tx_id: customer_transaction_code(db, tx_id) for tx_id in transactions}
    for tx_id, wallet_transaction in transactions.items():
        wallet_transaction.display_tx_id = display_codes[tx_id]
    db.commit()

    ordered_transactions = sorted(
        transactions.values(), key=lambda tx: (tx.created_at, tx.tx_id), reverse=True
    )[:limit]
    return WalletTransactionsResponse(
        transactions=ordered_transactions
    )
