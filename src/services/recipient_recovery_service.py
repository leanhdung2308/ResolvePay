"""Create, expire, and execute explicitly accepted recipient return requests."""

from __future__ import annotations

import logging
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.agents.state import TicketState
from src.models.customer import Customer
from src.models.recipient_recovery import RecipientRecoveryRequest
from src.models.ticket import Ticket
from src.models.transaction import Account, AccountStatus, AccountType, Transaction, TransactionStatus
from src.services.db import SessionLocal
from src.services.customer_notification_service import create_customer_notification
from src.services.ledger_service import post_transfer
from src.services.logging_service import log_activity

REQUEST_TTL = timedelta(days=7)
CUSTOMER_CONTACT_WINDOW = timedelta(days=10)
CUSTOMER_CONTACT_REMINDER_BEFORE = timedelta(days=3)
RECIPIENT_DECLINED_CLASSIFICATION = "nguoi_nhan_tu_choi_hoan_tra"
NO_CUSTOMER_CONTACT_CLASSIFICATION = "khach_hang_khong_lien_he_tong_dai"
logger = logging.getLogger(__name__)


class RecipientRecoveryError(ValueError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def _advance_ticket_safely(*args, **kwargs) -> None:
    """Do not turn a committed recipient decision into an API failure.

    Ticket synchronization can be retried by the reconciliation job and by
    inbox reads. The recipient's saved response is the source of truth.
    """
    try:
        _advance_ticket(*args, **kwargs)
    except Exception:
        logger.exception("Could not synchronize ticket after recipient response")


def _log_activity_safely(**kwargs) -> None:
    try:
        log_activity(**kwargs)
    except Exception:
        logger.exception("Could not write recipient recovery activity log")


def _notify_recipient_declined(customer_id: str, ticket_id: str) -> bool:
    return create_customer_notification(
        customer_id=customer_id,
        ticket_id=ticket_id,
        event_code="RECIPIENT_DECLINED",
        title="Người nhận từ chối hoàn trả",
        body=(
            f"Người nhận đã từ chối hoàn trả tự nguyện. Khiếu nại {ticket_id} vẫn đang được xử lý. "
            "Vui lòng liên hệ tổng đài hỗ trợ và cung cấp mã hồ sơ trong vòng 10 ngày dương lịch "
            "kể từ thông báo này. Hết thời hạn mà hệ thống chưa ghi nhận cuộc gọi, hồ sơ sẽ được đóng. "
            "Bạn không thể tiếp tục xử lý hồ sơ này trong ứng dụng."
        ),
    )


def _advance_ticket(
    ticket_id: str,
    target: TicketState,
    reason: str,
    classification: str | None = None,
    clause_code: str | None = None,
    sla_deadline: datetime | None = None,
) -> None:
    """Advance from the authoritative SQL state, then refresh the process cache.

    ``ticket_repo`` is process-local. A worker may still cache INVESTIGATING
    after another worker has already persisted AWAITING_RECIPIENT_RESPONSE;
    trusting that cache would silently leave a declined request in the old
    state. Read the SQL row first, copy its current decision fields into the
    cached workflow, then use the normal transition/save path.
    """
    from src.services.state_machine import ticket_repo, transition_state

    with SessionLocal() as db:
        record = db.get(Ticket, ticket_id)
        if record is None:
            return
        current_state = record.state
        current_classification = record.classification
        current_clause_code = record.clause_code

    ticket_data = ticket_repo.get_ticket(ticket_id)
    if ticket_data is None:
        return
    ticket_data["state"] = current_state
    ticket_data["classification"] = current_classification
    ticket_data["clause_code"] = current_clause_code
    if current_state != TicketState.AWAITING_RECIPIENT_RESPONSE.value:
        return
    if classification:
        ticket_data["classification"] = classification
    if clause_code:
        ticket_data["clause_code"] = clause_code
    if sla_deadline is not None:
        ticket_data["sla_deadline"] = sla_deadline.isoformat()
    transition = transition_state(ticket_data, target, actor="SYSTEM", reason=reason)
    ticket_data.update(transition)
    ticket_repo.save_ticket(ticket_id, ticket_data)


def create_recipient_request(ticket_id: str, tx_id: str, sender_id: str) -> RecipientRecoveryRequest | None:
    """Queue an in-app request only when the original transfer has an internal recipient."""
    now = datetime.now(UTC)
    with SessionLocal() as db:
        existing = db.scalar(
            select(RecipientRecoveryRequest).where(RecipientRecoveryRequest.ticket_id == ticket_id)
        )
        if existing is not None:
            return existing if existing.status == "PENDING" else None
        ticket = db.get(Ticket, ticket_id)
        transaction = db.get(Transaction, tx_id)
        if (
            ticket is None
            or transaction is None
            or ticket.customer_id != sender_id
            or transaction.owner_id != sender_id
            or transaction.status is not TransactionStatus.SUCCESS
            or not transaction.money_deducted
            or not transaction.counterparty_id
            or transaction.counterparty_id == sender_id
            or db.get(Customer, transaction.counterparty_id) is None
            or db.scalar(
                select(Account.account_id).where(
                    Account.customer_id == transaction.counterparty_id,
                    Account.type == AccountType.PERSONAL,
                    Account.status == AccountStatus.ACTIVE,
                )
            ) is None
        ):
            return None
        request = RecipientRecoveryRequest(
            request_id=f"RR-{uuid.uuid4().hex[:12].upper()}",
            ticket_id=ticket_id,
            tx_id=tx_id,
            sender_customer_id=sender_id,
            recipient_customer_id=transaction.counterparty_id,
            amount=transaction.amount,
            status="PENDING",
            created_at=now,
            expires_at=now + REQUEST_TTL,
        )
        db.add(request)
        db.commit()
        db.refresh(request)
        request_id = request.request_id

    log_activity(
        ticket_id=ticket_id,
        actor="SYSTEM",
        action="recipient_return_requested",
        output_summary=f"request_id={request_id};channel=in_app;expires_at={(now + REQUEST_TTL).isoformat()}",
    )
    return request


def expire_pending_requests(db: Session | None = None) -> int:
    """Expire unanswered requests and route those tickets to staff review."""
    owns_session = db is None
    session = db or SessionLocal()
    now = datetime.now(UTC)
    try:
        rows = list(
            session.scalars(
                select(RecipientRecoveryRequest).where(
                    RecipientRecoveryRequest.status == "PENDING",
                    RecipientRecoveryRequest.expires_at <= now,
                )
            ).all()
        )
        for row in rows:
            row.status = "EXPIRED"
            row.responded_at = now
        session.commit()
        ticket_ids = [row.ticket_id for row in rows]
    finally:
        if owns_session:
            session.close()
    for ticket_id in ticket_ids:
        log_activity(
            ticket_id=ticket_id,
            actor="SYSTEM",
            action="recipient_return_expired",
            output_summary="Yêu cầu hoàn trả tự nguyện hết hạn; chuyển chuyên viên xem xét",
        )
        _advance_ticket(
            ticket_id,
            TicketState.PENDING_HUMAN_REVIEW,
            "Người nhận không phản hồi trong thời hạn; chuyển chuyên viên xem xét tiếp",
            "nguoi_nhan_chua_phan_hoi",
            "SOP-CN-MANUAL-REVIEW",
        )
    return len(ticket_ids)


def recipient_requests(db: Session, recipient_id: str) -> list[RecipientRecoveryRequest]:
    expire_pending_requests(db)
    reconcile_closed_recipient_requests()
    return list(
        db.scalars(
            select(RecipientRecoveryRequest)
            .where(RecipientRecoveryRequest.recipient_customer_id == recipient_id)
            .order_by(RecipientRecoveryRequest.created_at.desc())
        ).all()
    )


def respond_to_request(db: Session, request_id: str, recipient_id: str, action: str) -> RecipientRecoveryRequest:
    if action not in {"accept", "decline"}:
        raise RecipientRecoveryError("INVALID_ACTION")
    request = db.scalar(
        select(RecipientRecoveryRequest)
        .where(RecipientRecoveryRequest.request_id == request_id)
        .with_for_update()
    )
    if request is None:
        raise RecipientRecoveryError("REQUEST_NOT_FOUND")
    if request.recipient_customer_id != recipient_id:
        raise RecipientRecoveryError("NOT_RECIPIENT")

    now = datetime.now(UTC)
    if request.status == "COMPLETED":
        if action == "accept":
            return request
        raise RecipientRecoveryError("REQUEST_ALREADY_CLOSED")
    if request.status == "DECLINED" and action == "decline":
        _advance_ticket_safely(
            request.ticket_id,
            TicketState.PENDING_HUMAN_REVIEW,
            "Đồng bộ lại ticket theo phản hồi từ chối của người nhận",
            "nguoi_nhan_tu_choi_hoan_tra",
            "SOP-CN-MANUAL-REVIEW",
        )
        return request
    if request.status in {"DECLINED", "EXPIRED"}:
        raise RecipientRecoveryError("REQUEST_ALREADY_CLOSED")
    expires_at = request.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if now >= expires_at and request.status == "PENDING":
        request.status = "EXPIRED"
        request.responded_at = now
        db.commit()
        _advance_ticket_safely(
            request.ticket_id,
            TicketState.PENDING_HUMAN_REVIEW,
            "Yêu cầu đã hết hạn trước khi người nhận phản hồi",
            "nguoi_nhan_chua_phan_hoi",
            "SOP-CN-MANUAL-REVIEW",
        )
        raise RecipientRecoveryError("REQUEST_EXPIRED")

    ticket_record = db.get(Ticket, request.ticket_id)
    if ticket_record is None or ticket_record.state != TicketState.AWAITING_RECIPIENT_RESPONSE.value:
        raise RecipientRecoveryError("TICKET_NOT_AWAITING_RECIPIENT")

    if action == "decline":
        if request.status != "PENDING":
            raise RecipientRecoveryError("REQUEST_ALREADY_CLOSED")
        request.status = "DECLINED"
        request.responded_at = now
        ticket_id = request.ticket_id
        customer_id = request.sender_customer_id
        contact_deadline = now + CUSTOMER_CONTACT_WINDOW
        db.commit()
        _log_activity_safely(
            ticket_id=ticket_id,
            actor=recipient_id,
            action="recipient_return_declined",
            output_summary=f"request_id={request_id};status=DECLINED",
        )
        _advance_ticket_safely(
            ticket_id,
            TicketState.PENDING_HUMAN_REVIEW,
            "Người nhận từ chối hoàn trả tự nguyện; chuyển chuyên viên xem xét tiếp",
            "nguoi_nhan_tu_choi_hoan_tra",
            "SOP-CN-MANUAL-REVIEW",
            contact_deadline,
        )
        _notify_recipient_declined(customer_id, ticket_id)
        return request

    transaction = db.get(Transaction, request.tx_id)
    if (
        transaction is None
        or transaction.status is not TransactionStatus.SUCCESS
        or not transaction.money_deducted
        or transaction.owner_id != request.sender_customer_id
        or transaction.counterparty_id != recipient_id
    ):
        request.status = "EXPIRED"
        request.responded_at = now
        ticket_id = request.ticket_id
        db.commit()
        _log_activity_safely(
            ticket_id=ticket_id,
            actor="SYSTEM",
            action="recipient_return_expired",
            output_summary=f"request_id={request_id};reason=original_transfer_changed",
        )
        _advance_ticket_safely(
            ticket_id,
            TicketState.PENDING_HUMAN_REVIEW,
            "Giao dịch gốc thay đổi; dừng đề nghị hoàn trả và chuyển chuyên viên xem xét",
            "giao_dich_goc_thay_doi",
            "SOP-CN-MANUAL-REVIEW",
        )
        raise RecipientRecoveryError("ORIGINAL_TRANSFER_CHANGED")

    accounts = list(
        db.scalars(
            select(Account)
            .where(
                Account.customer_id.in_([recipient_id, request.sender_customer_id]),
                Account.type == AccountType.PERSONAL,
            )
            .order_by(Account.account_id)
            .with_for_update()
        ).all()
    )
    account_by_customer = {account.customer_id: account for account in accounts}
    recipient_account = account_by_customer.get(recipient_id)
    sender_account = account_by_customer.get(request.sender_customer_id)
    if recipient_account is None or sender_account is None:
        raise RecipientRecoveryError("WALLET_NOT_FOUND")
    if request.amount <= 0:
        raise RecipientRecoveryError("INVALID_AMOUNT")
    if recipient_account.status is AccountStatus.LOCKED or sender_account.status is AccountStatus.LOCKED:
        raise RecipientRecoveryError("ACCOUNT_LOCKED")
    if Decimal(str(recipient_account.balance)) < Decimal(str(request.amount)):
        raise RecipientRecoveryError("RECIPIENT_INSUFFICIENT_BALANCE")

    # Dùng cùng quy ước mã GD-xxxx với giao dịch trong hệ thống.
    return_tx_id = ""
    for _ in range(100):
        candidate = f"GD-{secrets.randbelow(10000):04d}"
        if db.get(Transaction, candidate) is None:
            return_tx_id = candidate
            break
    if not return_tx_id:
        raise RecipientRecoveryError("TRANSACTION_ID_EXHAUSTED")
    returned = Transaction(
        tx_id=return_tx_id,
        owner_id=recipient_id,
        counterparty_id=request.sender_customer_id,
        status=TransactionStatus.SUCCESS,
        amount=request.amount,
        merchant_id=None,
        reference_code=f"RETURN-{request.tx_id}",
        money_deducted=True,
        created_at=now,
    )
    db.add(returned)
    db.flush()
    post_transfer(
        db,
        from_account_id=recipient_account.account_id,
        to_account_id=sender_account.account_id,
        amount=Decimal(str(request.amount)),
        tx_id=return_tx_id,
        created_at=now,
    )
    request.status = "COMPLETED"
    request.responded_at = now
    request.return_tx_id = return_tx_id
    ticket_id = request.ticket_id
    db.commit()

    _advance_ticket_safely(
        ticket_id,
        TicketState.EXECUTED,
        "Người nhận chủ động chấp thuận và thực hiện giao dịch hoàn trả",
        "chuyen_nham_hoan_tu_nguyen",
        "SOP-CN-RETURN-REQUEST",
    )
    from src.services.logging_service import log_activity

    _log_activity_safely(
        ticket_id=ticket_id,
        actor=recipient_id,
        action="recipient_return_completed",
        output_summary=f"request_id={request_id};return_tx_id={return_tx_id}",
    )
    return request


def reconcile_closed_recipient_requests() -> int:
    """Repair ticket states if a worker missed a recipient response update."""
    with SessionLocal() as db:
        rows = list(
            db.execute(
                select(
                    RecipientRecoveryRequest.ticket_id,
                    RecipientRecoveryRequest.status,
                    RecipientRecoveryRequest.responded_at,
                    RecipientRecoveryRequest.sender_customer_id,
                )
                .join(Ticket, Ticket.ticket_id == RecipientRecoveryRequest.ticket_id)
                .where(
                    RecipientRecoveryRequest.status.in_(["DECLINED", "EXPIRED", "COMPLETED"]),
                    Ticket.state == TicketState.AWAITING_RECIPIENT_RESPONSE.value,
                )
            ).all()
        )

    repaired = 0
    for ticket_id, request_status, responded_at, customer_id in rows:
        if request_status == "COMPLETED":
            target = TicketState.EXECUTED
            classification = "chuyen_nham_hoan_tu_nguyen"
            reason = "Đồng bộ lại ticket theo giao dịch hoàn trả tự nguyện đã hoàn tất"
            clause = "SOP-CN-RETURN-REQUEST"
        else:
            target = TicketState.PENDING_HUMAN_REVIEW
            classification = (
                RECIPIENT_DECLINED_CLASSIFICATION if request_status == "DECLINED" else "nguoi_nhan_chua_phan_hoi"
            )
            reason = (
                "Đồng bộ lại ticket theo phản hồi từ chối của người nhận"
                if request_status == "DECLINED"
                else "Đồng bộ lại ticket theo yêu cầu hoàn trả đã hết hạn"
            )
            clause = "SOP-CN-MANUAL-REVIEW"
        deadline = (responded_at + CUSTOMER_CONTACT_WINDOW) if request_status == "DECLINED" and responded_at else None
        _advance_ticket_safely(ticket_id, target, reason, classification, clause, deadline)
        if request_status == "DECLINED" and customer_id and deadline:
            _notify_recipient_declined(customer_id, ticket_id)
        repaired += 1
    return repaired


def scan_customer_contact_deadlines(now: datetime | None = None) -> dict[str, int]:
    """Remind on day 7 and close refusal cases after 10 calendar days without a call."""
    from src.services.state_machine import ticket_repo, transition_state

    now = now or datetime.now(UTC)
    # Migrate older declined cases that reached manual review before the 10-day
    # contact window existed. Start a fresh window when this change first runs;
    # never close a legacy case without first notifying the customer.
    with SessionLocal.begin() as db:
        legacy_rows = list(
            db.execute(
                select(Ticket.ticket_id, Ticket.customer_id, Ticket.form_data)
                .join(RecipientRecoveryRequest, RecipientRecoveryRequest.ticket_id == Ticket.ticket_id)
                .where(
                    RecipientRecoveryRequest.status == "DECLINED",
                    Ticket.state == TicketState.PENDING_HUMAN_REVIEW.value,
                    Ticket.classification == RECIPIENT_DECLINED_CLASSIFICATION,
                    Ticket.sla_deadline.is_(None),
                )
            ).all()
        )
        for ticket_id, customer_id, stored_form_data in legacy_rows:
            if (stored_form_data or {}).get("customer_contact_received_at"):
                continue
            latest = db.get(Ticket, ticket_id)
            if latest is not None and latest.sla_deadline is None:
                latest.sla_deadline = now + CUSTOMER_CONTACT_WINDOW
                latest.updated_at = now
    for ticket_id, customer_id, stored_form_data in legacy_rows:
        if not (stored_form_data or {}).get("customer_contact_received_at"):
            cached = ticket_repo.get_ticket(ticket_id)
            if cached is not None:
                cached["sla_deadline"] = (now + CUSTOMER_CONTACT_WINDOW).isoformat()
            _notify_recipient_declined(customer_id, ticket_id)

    with SessionLocal() as db:
        rows = list(
            db.scalars(
                select(Ticket).where(
                    Ticket.state == TicketState.PENDING_HUMAN_REVIEW.value,
                    Ticket.classification == RECIPIENT_DECLINED_CLASSIFICATION,
                    Ticket.sla_deadline.is_not(None),
                )
            ).all()
        )

    reminders = 0
    closed = 0
    for record in rows:
        deadline = record.sla_deadline
        if deadline is None:
            continue
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=UTC)
        form_data = dict(record.form_data or {})
        if form_data.get("customer_contact_received_at"):
            continue

        if now >= deadline:
            ticket = None
            with SessionLocal.begin() as db:
                latest = db.scalar(
                    select(Ticket)
                    .where(Ticket.ticket_id == record.ticket_id)
                    .with_for_update()
                )
                if (
                    latest is None
                    or latest.state != TicketState.PENDING_HUMAN_REVIEW.value
                    or latest.classification != RECIPIENT_DECLINED_CLASSIFICATION
                    or latest.sla_deadline is None
                    or (latest.form_data or {}).get("customer_contact_received_at")
                ):
                    continue
                ticket = ticket_repo.get_ticket(record.ticket_id)
                if ticket is None:
                    continue
                ticket.update(
                    state=latest.state,
                    classification=latest.classification,
                    clause_code=latest.clause_code,
                    form_data=dict(latest.form_data or {}),
                    sla_deadline=latest.sla_deadline.isoformat(),
                )
                ticket.update(
                    transition_state(
                        ticket,
                        TicketState.CLOSED,
                        actor="SYSTEM",
                        reason="Đóng hồ sơ do khách hàng không liên hệ tổng đài trong 10 ngày",
                    )
                )
                ticket["classification"] = NO_CUSTOMER_CONTACT_CLASSIFICATION
                ticket["sla_deadline"] = None
                latest.state = TicketState.CLOSED.value
                latest.classification = NO_CUSTOMER_CONTACT_CLASSIFICATION
                latest.sla_deadline = None
                latest.updated_at = now
            if ticket is None:
                continue
            ticket_repo.save_ticket(record.ticket_id, ticket)
            _log_activity_safely(
                ticket_id=record.ticket_id,
                actor="SYSTEM",
                action="CUSTOMER_CONTACT_DEADLINE_CLOSED",
                output_summary="Hồ sơ đóng do không ghi nhận khách hàng liên hệ tổng đài trong 10 ngày",
            )
            create_customer_notification(
                customer_id=record.customer_id,
                ticket_id=record.ticket_id,
                event_code="CUSTOMER_CONTACT_DEADLINE_CLOSED",
                title="Hồ sơ khiếu nại đã đóng",
                body=(
                    f"Hồ sơ {record.ticket_id} đã được đóng vì hệ thống không ghi nhận bạn liên hệ tổng đài "
                    "trong thời hạn 10 ngày. Đây không phải kết luận về căn cứ khiếu nại. Nếu cần hỗ trợ, "
                    "hãy gọi tổng đài và cung cấp mã hồ sơ để nhân viên hướng dẫn tiếp."
                ),
            )
            closed += 1
            continue

        if deadline - now > CUSTOMER_CONTACT_REMINDER_BEFORE:
            continue
        if form_data.get("customer_contact_reminder_sent_at"):
            continue
        sent = create_customer_notification(
            customer_id=record.customer_id,
            ticket_id=record.ticket_id,
            event_code="CUSTOMER_CONTACT_REMINDER",
            title="Nhắc liên hệ tổng đài về khiếu nại",
            body=(
                f"Hồ sơ {record.ticket_id} vẫn đang chờ bạn liên hệ tổng đài hỗ trợ. "
                "Còn khoảng 3 ngày trước khi hồ sơ được đóng do quá hạn chờ liên hệ. "
                "Vui lòng cung cấp mã hồ sơ khi gọi."
            ),
        )
        if sent:
            updated_form_data = None
            with SessionLocal.begin() as db:
                latest = db.scalar(
                    select(Ticket)
                    .where(Ticket.ticket_id == record.ticket_id)
                    .with_for_update()
                )
                if (
                    latest
                    and latest.state == TicketState.PENDING_HUMAN_REVIEW.value
                    and latest.classification == RECIPIENT_DECLINED_CLASSIFICATION
                    and latest.sla_deadline is not None
                    and not (latest.form_data or {}).get("customer_contact_received_at")
                    and not (latest.form_data or {}).get("customer_contact_reminder_sent_at")
                ):
                    updated_form_data = {
                        **dict(latest.form_data or {}),
                        "customer_contact_reminder_sent_at": now.isoformat(),
                    }
                    latest.form_data = updated_form_data
                    latest.updated_at = now
            ticket = ticket_repo.get_ticket(record.ticket_id)
            if ticket is not None and updated_form_data is not None:
                ticket["form_data"] = updated_form_data
                ticket_repo.save_ticket(record.ticket_id, ticket)
                _log_activity_safely(
                    ticket_id=record.ticket_id,
                    actor="SYSTEM",
                    action="CUSTOMER_CONTACT_REMINDER_SENT",
                    output_summary="Đã gửi nhắc khách hàng liên hệ tổng đài trước khi hết hạn 10 ngày",
                )
            if updated_form_data is not None:
                reminders += 1
    return {"reminders": reminders, "closed": closed}
