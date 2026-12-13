"""Danh sách khiếu nại cho cổng khách hàng và cổng nhân viên.

Tách khỏi `tickets.py` vì đây là các truy vấn đọc theo danh sách, không tham gia
vòng đời state machine của một ticket đơn lẻ.
"""

from datetime import UTC, datetime
import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from src.agents.state import TicketState
from src.api.transactions import get_authenticated_user_id
from src.middleware.rbac import ROLE_LEVELS, resolve_approver_credential
from src.models.approval import Approver
from src.models.customer_notification import CustomerNotification
from src.models.complaints import (
    REASON_CODES_BY_CATEGORY,
    ManualReviewAction,
    ManualReviewRequest,
    ManualReviewResponse,
)
from src.services.approval_service import get_approver
from src.services.customer_notification_service import create_customer_notification
from src.services.db import SessionLocal, get_db
from src.services.logging_service import log_activity
from src.services.recipient_recovery_service import (
    RECIPIENT_DECLINED_CLASSIFICATION,
    reconcile_closed_recipient_requests,
    scan_customer_contact_deadlines,
)
from src.services.state_machine import ticket_repo, transition_state
from src.services.ticket_query import (
    NEEDS_HUMAN_STATES,
    count_by_group,
    list_all_tickets,
    list_customer_tickets,
    list_manual_review_tickets,
)

router = APIRouter(tags=["Complaint lists"])
logger = logging.getLogger(__name__)


class CustomerContactRecord(BaseModel):
    note: str = Field(..., min_length=3, max_length=1000)


def _require_staff(authorization: str | None) -> Approver:
    credential = resolve_approver_credential(authorization)
    approver = get_approver(credential) if credential else None
    if approver is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "UNAUTHORIZED_APPROVER", "message": "Cần đăng nhập cổng nhân viên"},
        )
    return approver


def _may_see_fraud(approver: Approver) -> bool:
    """Hồ sơ nghi vấn gian lận chỉ hiển thị cho an ninh và cấp cao nhất."""
    return ROLE_LEVELS.get(approver.role.value, 0) >= ROLE_LEVELS["staff_l4"]


@router.get("/me/complaints")
async def list_my_complaints(
    db: Annotated[Session, Depends(get_db)],
    authorization: Annotated[str | None, Header()] = None,
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> dict[str, Any]:
    """Lịch sử khiếu nại của khách hàng đang đăng nhập (GET /me/complaints)."""
    import os

    if os.getenv("TESTING", "false").lower() == "true" and x_user_id:
        customer_id = x_user_id
    else:
        customer_id = get_authenticated_user_id(authorization)

    scan_customer_contact_deadlines()
    complaints = list_customer_tickets(db, customer_id)
    return {"customer_id": customer_id, "total": len(complaints), "complaints": complaints}


@router.get("/me/notifications")
async def list_my_notifications(
    authorization: Annotated[str | None, Header()] = None,
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> dict[str, Any]:
    """In-app notifications for the authenticated complaint owner."""
    import os

    if os.getenv("TESTING", "false").lower() == "true" and x_user_id:
        customer_id = x_user_id
    else:
        customer_id = get_authenticated_user_id(authorization)
    scan_customer_contact_deadlines()
    with SessionLocal() as db:
        rows = list(
            db.scalars(
                select(CustomerNotification)
                .where(CustomerNotification.customer_id == customer_id)
                .order_by(CustomerNotification.created_at.desc())
            ).all()
        )
    return {
        "total": len(rows),
        "notifications": [
            {
                "notification_id": row.notification_id,
                "ticket_id": row.ticket_id,
                "event_code": row.event_code,
                "title": row.title,
                "body": row.body,
                "created_at": row.created_at.isoformat(),
                "read_at": row.read_at.isoformat() if row.read_at else None,
            }
            for row in rows
        ],
    }


@router.post("/me/notifications/read")
async def mark_my_notifications_read(
    authorization: Annotated[str | None, Header()] = None,
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> dict[str, int]:
    """Mark the authenticated customer's current notices as read."""
    import os

    if os.getenv("TESTING", "false").lower() == "true" and x_user_id:
        customer_id = x_user_id
    else:
        customer_id = get_authenticated_user_id(authorization)
    now = datetime.now(UTC)
    with SessionLocal.begin() as db:
        result = db.execute(
            update(CustomerNotification)
            .where(CustomerNotification.customer_id == customer_id, CustomerNotification.read_at.is_(None))
            .values(read_at=now)
        )
    return {"updated": result.rowcount or 0}


@router.get("/staff/complaints")
async def list_staff_complaints(
    db: Annotated[Session, Depends(get_db)],
    group: Annotated[
        str | None,
        Query(description="Lọc theo nhóm: dang_xu_ly, can_xu_ly_tay, da_giai_quyet"),
    ] = None,
    search: Annotated[str | None, Query(description="Tìm theo mã ticket, giao dịch, khách hàng")] = None,
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    """Toàn bộ khiếu nại trong hệ thống, dành cho nhân viên (GET /staff/complaints)."""
    approver = _require_staff(authorization)
    include_fraud = _may_see_fraud(approver)

    reconcile_closed_recipient_requests()
    scan_customer_contact_deadlines()
    complaints = list_all_tickets(db, group=group, search=search, include_fraud=include_fraud)
    return {
        "total": len(complaints),
        "counts": count_by_group(db, include_fraud=include_fraud),
        "can_see_fraud_cases": include_fraud,
        "complaints": complaints,
    }


@router.get("/staff/complaints/manual-review")
async def list_staff_manual_review(
    db: Annotated[Session, Depends(get_db)],
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    """Hàng chờ xem xét thủ công S8 (GET /staff/complaints/manual-review).

    Bao gồm cả bốn nhóm theo bảng ánh xạ trạng thái ↔ màn hình: chờ chuyên viên
    phân loại, quá hạn SLA, nghi vấn gian lận và thực thi thất bại.
    """
    approver = _require_staff(authorization)
    include_fraud = _may_see_fraud(approver)

    scan_customer_contact_deadlines()
    complaints = list_manual_review_tickets(db, include_fraud=include_fraud)
    return {
        "total": len(complaints),
        "can_see_fraud_cases": include_fraud,
        "complaints": complaints,
    }


@router.post("/staff/complaints/{ticket_id}/customer-contact")
async def record_customer_contact(
    ticket_id: str,
    payload: CustomerContactRecord,
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, str]:
    """Record the complainant's hotline call and release the 10-day auto-close deadline."""
    from src.models.ticket import Ticket

    approver = _require_staff(authorization)
    scan_customer_contact_deadlines()
    with SessionLocal.begin() as db:
        record = db.get(Ticket, ticket_id)
        if record is None:
            raise _error("TICKET_NOT_FOUND", f"Không tìm thấy ticket {ticket_id}", status.HTTP_404_NOT_FOUND)
        if (
            record.state != TicketState.PENDING_HUMAN_REVIEW.value
            or record.classification != RECIPIENT_DECLINED_CLASSIFICATION
            or record.sla_deadline is None
        ):
            raise _error(
                "CONTACT_WINDOW_NOT_ACTIVE",
                "Hồ sơ không ở trạng thái chờ khách hàng liên hệ tổng đài.",
                status.HTTP_409_CONFLICT,
            )
        ticket = ticket_repo.get_ticket(ticket_id)
        if ticket is None:
            raise _error("TICKET_NOT_FOUND", f"Không tìm thấy ticket {ticket_id}", status.HTTP_404_NOT_FOUND)
        now = datetime.now(UTC)
        deadline = record.sla_deadline
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=UTC)
        if now >= deadline:
            raise _error(
                "CONTACT_WINDOW_EXPIRED",
                "Đã hết thời hạn 10 ngày ghi nhận liên hệ tổng đài; hồ sơ đã được đóng.",
                status.HTTP_409_CONFLICT,
            )
        form_data = dict(record.form_data or {})
        form_data.update(
            customer_contact_received_at=now.isoformat(),
            customer_contact_received_by=approver.approver_id,
            customer_contact_note=payload.note,
        )
        record.form_data = form_data
        record.sla_deadline = None
        record.classification = "nguoi_nhan_tu_choi_da_lien_he"
        record.updated_at = now
        ticket_state = record.state

    ticket["form_data"] = form_data
    ticket["sla_deadline"] = None
    ticket["classification"] = "nguoi_nhan_tu_choi_da_lien_he"
    ticket["state"] = ticket_state
    ticket_repo.save_ticket(ticket_id, ticket)
    try:
        log_activity(
            ticket_id=ticket_id,
            actor=approver.approver_id,
            action="CUSTOMER_CONTACT_RECEIVED",
            input_data={"note": payload.note},
            output_summary="Đã ghi nhận khách hàng liên hệ tổng đài; tiếp tục xử lý hồ sơ.",
        )
    except Exception:
        logger.exception("Could not log hotline contact for ticket %s", ticket_id)
    create_customer_notification(
        customer_id=ticket.get("customer_id") or ticket.get("authenticated_user_id"),
        ticket_id=ticket_id,
        event_code="CUSTOMER_CONTACT_RECEIVED",
        title="Đã ghi nhận cuộc gọi tổng đài",
        body=f"Nhân viên đã ghi nhận bạn liên hệ tổng đài về hồ sơ {ticket_id}. Hồ sơ đang tiếp tục được xem xét.",
    )
    return {"ticket_id": ticket_id, "state": ticket_state, "message": "Đã ghi nhận cuộc gọi. Hồ sơ tiếp tục được xử lý."}


def _error(code: str, message: str, http_status: int) -> HTTPException:
    return HTTPException(http_status, detail={"error_code": code, "message": message})


# Mỗi hành động chỉ hợp lệ cho đúng nhóm trạng thái mà nó được thiết kế để thoát ra.
_ACTION_TARGET: dict[ManualReviewAction, tuple[frozenset[str], TicketState]] = {
    ManualReviewAction.RECLASSIFY: (
        frozenset({TicketState.PENDING_HUMAN_REVIEW.value, TicketState.ESCALATED_SLA.value}),
        TicketState.INVESTIGATING,
    ),
    ManualReviewAction.NO_ACTION: (
        frozenset({TicketState.PENDING_HUMAN_REVIEW.value}),
        TicketState.NO_ACTION_NEEDED,
    ),
    ManualReviewAction.ESCALATE_FRAUD: (
        frozenset({TicketState.PENDING_HUMAN_REVIEW.value}),
        TicketState.ESCALATED_FRAUD,
    ),
    ManualReviewAction.RETRY_EXECUTION: (
        frozenset({TicketState.EXECUTION_FAILED.value}),
        TicketState.EXECUTING,
    ),
    ManualReviewAction.CLOSE: (
        frozenset({TicketState.ESCALATED_FRAUD.value, TicketState.EXECUTION_FAILED.value}),
        TicketState.CLOSED,
    ),
}

_ACTION_MESSAGE: dict[ManualReviewAction, str] = {
    ManualReviewAction.RECLASSIFY: "Đã phân loại lại và đưa ca trở lại điều tra tự động.",
    ManualReviewAction.NO_ACTION: "Đã kết luận không phát sinh hành động tài chính.",
    ManualReviewAction.ESCALATE_FRAUD: "Đã chuyển hồ sơ tới Bộ phận An ninh & Pháp chế.",
    ManualReviewAction.RETRY_EXECUTION: "Đã đưa lệnh chuyển tiền vào thực thi lại.",
    ManualReviewAction.CLOSE: "Đã đóng hồ sơ.",
}


@router.post("/staff/complaints/{ticket_id}/review", response_model=ManualReviewResponse)
async def review_manual_complaint(
    ticket_id: str,
    payload: ManualReviewRequest,
    db: Annotated[Session, Depends(get_db)],
    authorization: Annotated[str | None, Header()] = None,
) -> ManualReviewResponse:
    """Nhân viên xử lý một ca đang chờ xem xét thủ công (S8).

    Đây là lối ra duy nhất cho các ticket không sinh đề xuất hoàn tiền. Trước khi
    có endpoint này, ca ở `PENDING_HUMAN_REVIEW` không có đường nào rời khỏi
    trạng thái đó qua giao diện.
    """
    approver = _require_staff(authorization)

    ticket = ticket_repo.get_ticket(ticket_id)
    if ticket is None:
        raise _error("TICKET_NOT_FOUND", f"Không tìm thấy ticket {ticket_id}", status.HTTP_404_NOT_FOUND)

    current_state = str(ticket.get("state", ""))
    if current_state not in NEEDS_HUMAN_STATES:
        raise _error(
            "NOT_IN_MANUAL_REVIEW",
            f"Ticket đang ở trạng thái {current_state}, không thuộc hàng chờ xem xét thủ công",
            status.HTTP_409_CONFLICT,
        )

    if current_state == TicketState.ESCALATED_FRAUD.value and not _may_see_fraud(approver):
        raise _error(
            "INSUFFICIENT_ROLE",
            "Chỉ bộ phận an ninh hoặc cấp L4 được xử lý hồ sơ nghi vấn gian lận",
            status.HTTP_403_FORBIDDEN,
        )

    allowed_states, target = _ACTION_TARGET[payload.action]
    if current_state not in allowed_states:
        raise _error(
            "ACTION_NOT_ALLOWED",
            f"Không áp dụng được '{payload.action.value}' cho trạng thái {current_state}",
            status.HTTP_409_CONFLICT,
        )

    if payload.action is ManualReviewAction.RECLASSIFY:
        if payload.category is None or not payload.reason_code:
            raise _error(
                "MISSING_RECLASSIFICATION",
                "Phân loại lại cần cả loại khiếu nại và lý do cụ thể",
                status.HTTP_400_BAD_REQUEST,
            )
        if payload.reason_code not in REASON_CODES_BY_CATEGORY[payload.category]:
            raise _error(
                "INVALID_REASON_CODE",
                "Lý do không hợp lệ với loại khiếu nại đã chọn",
                status.HTTP_400_BAD_REQUEST,
            )
        if payload.category.value == "other_problem":
            raise _error(
                "INVALID_RECLASSIFICATION",
                "Vấn đề khác phải được phân loại sang một trong bốn luồng xử lý chuẩn",
                status.HTTP_400_BAD_REQUEST,
            )
        ticket["category"] = payload.category.value
        ticket["reason_code"] = payload.reason_code

    if payload.action is ManualReviewAction.NO_ACTION and payload.clause_code:
        ticket["clause_code"] = payload.clause_code

    ticket.update(transition_state(ticket, target, actor=approver.approver_id, reason=payload.note))
    ticket_repo.save_ticket(ticket_id, ticket)

    log_activity(
        ticket_id=ticket_id,
        actor=approver.approver_id,
        action=f"MANUAL_REVIEW_{payload.action.value.upper()}",
        input_data={
            "action": payload.action.value,
            "from_state": current_state,
            "to_state": target.value,
            "category": ticket.get("category"),
            "reason_code": ticket.get("reason_code"),
            "clause_code": ticket.get("clause_code"),
        },
        output_summary=f"{_ACTION_MESSAGE[payload.action]} Ghi chú: {payload.note}",
    )

    # Phân loại lại đưa ca trở lại engine điều tra thay vì để nhân viên tự kết luận.
    if payload.action is ManualReviewAction.RECLASSIFY:
        from src.api.tickets import _run_and_persist_ticket

        result = await _run_and_persist_ticket(ticket)
        return ManualReviewResponse(
            ticket_id=ticket_id,
            state=TicketState(result["state"]),
            message=_ACTION_MESSAGE[payload.action],
        )

    return ManualReviewResponse(
        ticket_id=ticket_id,
        state=target,
        message=_ACTION_MESSAGE[payload.action],
    )
