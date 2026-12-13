"""Recipient-owned inbox and consent endpoint for voluntary return requests."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.api.transactions import get_authenticated_user_id
from src.models.recipient_recovery import RecipientRecoveryRequest
from src.models.transaction import Transaction
from src.services.db import get_db
from src.services.recipient_recovery_service import (
    RecipientRecoveryError,
    recipient_requests,
    respond_to_request,
)

router = APIRouter(prefix="/recipient-recovery", tags=["Recipient recovery"])


def _iso(value: datetime) -> str:
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _number(value: Decimal) -> int | float:
    return int(value) if value == value.to_integral_value() else float(value)


class RecipientRequestItem(BaseModel):
    request_id: str
    transaction_id: str
    transaction_date: str
    amount: int | float
    status: str
    created_at: str
    expires_at: str
    return_transaction_id: str | None = None


class RecipientRequestList(BaseModel):
    requests: list[RecipientRequestItem]


class RecipientResponseInput(BaseModel):
    action: Literal["accept", "decline"]


class RecipientResponseOutput(BaseModel):
    request_id: str
    status: str
    return_transaction_id: str | None = None
    message: str


def _error(code: str, status_code: int) -> HTTPException:
    messages = {
        "RECIPIENT_INSUFFICIENT_BALANCE": "Số dư hiện tại chưa đủ để hoàn trả toàn bộ khoản tiền.",
        "REQUEST_ALREADY_CLOSED": "Yêu cầu này đã được trả lời hoặc kết thúc.",
        "REQUEST_EXPIRED": "Yêu cầu đã hết hạn; hồ sơ đã được chuyển tới chuyên viên xem xét.",
        "NOT_RECIPIENT": "Yêu cầu này không thuộc tài khoản của bạn.",
        "ORIGINAL_TRANSFER_CHANGED": "Giao dịch gốc đã thay đổi; chưa có khoản tiền nào được chuyển.",
        "ACCOUNT_LOCKED": "Một trong các ví liên quan đang bị khóa; chưa có khoản tiền nào được chuyển.",
        "WALLET_NOT_FOUND": "Không tìm thấy ví cần thiết để thực hiện hoàn trả.",
        "REQUEST_NOT_FOUND": "Không tìm thấy yêu cầu hoàn trả.",
        "TICKET_NOT_AWAITING_RECIPIENT": "Hồ sơ không còn ở trạng thái chờ người nhận phản hồi.",
        "INVALID_ACTION": "Lựa chọn phản hồi không hợp lệ.",
        "TRANSACTION_ID_EXHAUSTED": "Hệ thống tạm thời không cấp được mã giao dịch hoàn trả; chưa có khoản tiền nào được chuyển.",
        "INVALID_AMOUNT": "Số tiền hoàn trả không hợp lệ; chưa có khoản tiền nào được chuyển.",
    }
    return HTTPException(
        status_code=status_code,
        detail={"error_code": code, "message": messages.get(code, code)},
    )


@router.get("/requests", response_model=RecipientRequestList)
def list_incoming_requests(
    recipient_id: Annotated[str, Depends(get_authenticated_user_id)],
    db: Annotated[Session, Depends(get_db)],
) -> RecipientRequestList:
    rows = recipient_requests(db, recipient_id)
    items: list[RecipientRequestItem] = []
    for row in rows:
        transaction = db.get(Transaction, row.tx_id)
        items.append(
            RecipientRequestItem(
                request_id=row.request_id,
                transaction_id=row.tx_id,
                transaction_date=_iso(transaction.created_at) if transaction else _iso(row.created_at),
                amount=_number(row.amount),
                status=row.status,
                created_at=_iso(row.created_at),
                expires_at=_iso(row.expires_at),
                return_transaction_id=row.return_tx_id,
            )
        )
    return RecipientRequestList(requests=items)


@router.post("/requests/{request_id}/respond", response_model=RecipientResponseOutput)
def respond(
    request_id: str,
    payload: RecipientResponseInput,
    recipient_id: Annotated[str, Depends(get_authenticated_user_id)],
    db: Annotated[Session, Depends(get_db)],
) -> RecipientResponseOutput:
    try:
        row = respond_to_request(db, request_id, recipient_id, payload.action)
    except RecipientRecoveryError as exc:
        code = exc.code
        code_status = {
            "REQUEST_NOT_FOUND": status.HTTP_404_NOT_FOUND,
            "NOT_RECIPIENT": status.HTTP_403_FORBIDDEN,
            "INVALID_ACTION": status.HTTP_400_BAD_REQUEST,
            "RECIPIENT_INSUFFICIENT_BALANCE": status.HTTP_422_UNPROCESSABLE_ENTITY,
            "ACCOUNT_LOCKED": status.HTTP_423_LOCKED,
            "WALLET_NOT_FOUND": status.HTTP_404_NOT_FOUND,
            "ORIGINAL_TRANSFER_CHANGED": status.HTTP_409_CONFLICT,
            "REQUEST_ALREADY_CLOSED": status.HTTP_409_CONFLICT,
            "REQUEST_EXPIRED": status.HTTP_410_GONE,
            "TICKET_NOT_AWAITING_RECIPIENT": status.HTTP_409_CONFLICT,
            "TRANSACTION_ID_EXHAUSTED": status.HTTP_503_SERVICE_UNAVAILABLE,
            "INVALID_AMOUNT": status.HTTP_409_CONFLICT,
        }.get(code, status.HTTP_400_BAD_REQUEST)
        raise _error(code, code_status) from exc

    messages = {
        "COMPLETED": "Bạn đã chủ động hoàn trả khoản tiền. Giao dịch đối ứng đã được ghi nhận.",
        "DECLINED": "Đã ghi nhận lựa chọn từ chối. Hồ sơ sẽ được chuyển tới chuyên viên xem xét.",
        "ACCEPTED": "Đã ghi nhận sự đồng ý hoàn trả.",
        "PENDING": "Yêu cầu đang chờ phản hồi.",
    }
    return RecipientResponseOutput(
        request_id=row.request_id,
        status=row.status,
        return_transaction_id=row.return_tx_id,
        message=messages.get(row.status, "Đã cập nhật phản hồi."),
    )
