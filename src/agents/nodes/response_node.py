"""Node tổng hợp phản hồi CSKH (Customer Service Response Generator) chuẩn hóa cho khách hàng.

Đây là **nguồn duy nhất** của câu chữ gửi khách khi ticket đổi trạng thái. Hook
đẩy thông báo vào đoạn chat (seam S-12, `27-kenh-hoi-thoai.md` §4) lấy nguyên văn
từ đây chứ không soạn lại: agent không được phát ngôn về kết quả, và cách chắc
chắn nhất để nó không phát ngôn là không có chỗ nào cho nó soạn câu.

`build_cskh_response` là bản đồng bộ dùng chung; node bất đồng bộ chỉ bọc nó lại
để đứng trong graph. Hook chạy ngoài event loop nên cần đường gọi đồng bộ.
"""

from typing import Any

from src.agents.state import AgentState, TicketState


def _format_amount(amount: Any) -> str:
    """Số tiền luôn đến từ `proposal`, không bao giờ do LLM sinh (guardrail G3)."""
    if isinstance(amount, (int, float)):
        return f"{amount:,.0f}"
    return str(amount)


def build_cskh_response(state: AgentState | dict[str, Any]) -> str:
    """Chọn câu chữ chính thức cho khách theo trạng thái và kết luận điều tra."""
    curr_state = state.get("state")
    classification = state.get("classification", "")
    clause_code = state.get("clause_code", "")
    proposal = state.get("proposal")
    tx_id = state.get("tx_id", "")
    sla_deadline = state.get("sla_deadline", "")
    category = state.get("category", "")

    if state.get("error"):
        return f"Xử lý khiếu nại không thành công: {state['error']}"

    # 1. Hoàn tiền đã ghi sổ xong — kết quả nghiệp vụ cuối cùng.
    #
    # Hai nhánh kết quả cuối (`EXECUTED`, `REJECTED`) đứng **trước** các nhánh đọc
    # `classification` vì trạng thái là tín hiệu mạnh hơn: một ticket phân loại
    # `cho_doi_soat_doi_tac` sau khi đã hoàn tiền mà rơi vào nhánh số 5 sẽ báo
    # với khách là "đang đối soát" trong khi tiền đã về ví.
    #
    # Chỉ nhánh này được nói tiền đã về — đúng điều kiện của guardrail G1 ở
    # `_enforce_refund_guardrail` (`src/api/tickets.py`).
    if curr_state == TicketState.EXECUTED.value:
        if classification == "chuyen_nham_hoan_tu_nguyen":
            return (
                f"Người nhận đã chấp thuận và tự nguyện hoàn trả giao dịch {tx_id}. "
                "Khoản tiền đã được chuyển về ví của quý khách qua một giao dịch đối ứng. "
                "Quý khách có thể kiểm tra mã giao dịch hoàn trả trong chi tiết hồ sơ."
            )
        amount = proposal.get("amount") if isinstance(proposal, dict) else None
        if amount is not None:
            return (
                f"Yêu cầu {state.get('ticket_id')} đã được xử lý xong. "
                f"Số tiền {_format_amount(amount)} VNĐ đã được hoàn về ví của quý khách. "
                "Quý khách vui lòng kiểm tra lại số dư trong mục Lịch sử giao dịch."
            )
        return (
            f"Yêu cầu {state.get('ticket_id')} đã được xử lý xong và khoản hoàn đã về ví của quý khách. "
            "Quý khách vui lòng kiểm tra lại số dư trong mục Lịch sử giao dịch."
        )

    # 2. Bị từ chối sau khi người có thẩm quyền xem xét.
    #
    # Phải nói rõ **không hoàn tiền** và nói rõ quyền khiếu nại lại. Trước v3 cả
    # `EXECUTED` lẫn `REJECTED` cùng rơi vào nhánh mặc định, nên khách được hoàn
    # tiền và khách bị từ chối đọc **cùng một câu**.
    if curr_state == TicketState.REJECTED.value:
        basis = f" Căn cứ áp dụng: {clause_code}." if clause_code else ""
        return (
            f"Sau khi xem xét, yêu cầu {state.get('ticket_id')} chưa đủ điều kiện để hoàn tiền.{basis} "
            "Quý khách có thể gửi đề nghị xem xét lại quyết định này một lần."
        )

    # 3. Ticket chuyển sang hàng chờ duyệt HITL
    if curr_state == TicketState.PENDING_APPROVAL.value and proposal:
        amount_fmt = _format_amount(proposal.get("amount", 0))
        message = (
            f"Hệ thống đã tiếp nhận khiếu nại {category} và tạo đề xuất xử lý hoàn tiền {amount_fmt} VNĐ "
            f"(Mã đề xuất: {proposal.get('proposal_id')}). "
            f"Đề xuất đang được chuyển đến nhân viên kiểm duyệt theo quy định an toàn. Trạng thái hiện tại: Đang chờ duyệt."
        )

    # 4. Chờ người nhận quyết định có hoàn trả tự nguyện hay không.
    elif curr_state == TicketState.AWAITING_RECIPIENT_RESPONSE.value:
        message = (
            f"Yêu cầu {state.get('ticket_id')} đã được gửi an toàn tới ví người nhận để xin ý kiến hoàn trả tự nguyện. "
            "Ví không tự động trừ tiền. Nếu người nhận từ chối hoặc không phản hồi đúng hạn, hồ sơ sẽ được chuyển cho chuyên viên xem xét."
        )

    # 5. Giao dịch tranh chấp dân sự khi chưa thể gửi yêu cầu tới người nhận.
    elif classification == "tranh_chap_dan_su":
        message = (
            f"Giao dịch {tx_id} của bạn đã hoàn tất thành công. "
            f"Theo căn cứ {clause_code}, ví điện tử không có quyền tự động thu hồi tiền từ tài khoản người nhận. "
            f"Quý khách vui lòng liên hệ trực tiếp với người nhận để giải quyết tranh chấp dân sự."
        )

    # 6. Chờ đối soát ngân hàng/đối tác (Tiền chưa về)
    elif curr_state == TicketState.AWAITING_PARTNER.value or classification == "cho_doi_soat_doi_tac":
        message = (
            f"Giao dịch {tx_id} đang được đối soát trực tiếp với đối tác ngân hàng. "
            f"Thời gian xử lý dự kiến theo quy định là {sla_deadline}. "
            f"Hệ thống sẽ tự động cập nhật ngay khi nhận được kết quả từ ngân hàng đối tác."
        )

    # 7. Chờ merchant bên thứ ba xác minh
    elif curr_state == TicketState.AWAITING_MERCHANT.value:
        message = (
            f"Yêu cầu liên quan đến giao dịch {tx_id} đã được chuyển tới đơn vị bán hàng để xác minh. "
            f"Hệ thống chưa tạo đề xuất hoàn tiền và sẽ cập nhật khi nhận được phản hồi. "
            f"Mã căn cứ: {clause_code}."
        )

    # 8. Chờ nhân viên phân loại thủ công
    elif curr_state == TicketState.PENDING_HUMAN_REVIEW.value:
        if classification == "nguoi_nhan_tu_choi_hoan_tra":
            message = (
                f"Người nhận đã từ chối hoàn trả tự nguyện. Hồ sơ {state.get('ticket_id')} vẫn đang được xử lý. "
                "Quý khách vui lòng liên hệ tổng đài hỗ trợ và cung cấp mã hồ sơ trong vòng 10 ngày dương lịch. "
                "Quý khách không thể tiếp tục xử lý hồ sơ này trong ứng dụng; nếu quá hạn mà chưa ghi nhận cuộc gọi, hồ sơ sẽ được đóng."
            )
        elif classification == "nguoi_nhan_tu_choi_da_lien_he":
            message = "Đã ghi nhận quý khách liên hệ tổng đài. Chuyên viên đang tiếp tục xem xét hồ sơ."
        elif classification == "nguoi_nhan_chua_phan_hoi":
            message = (
                f"Người nhận chưa phản hồi trong thời hạn. Hồ sơ {state.get('ticket_id')} đã được chuyển cho chuyên viên xem xét. "
                "Ví không tự động trừ tiền từ tài khoản người nhận."
            )
        else:
            message = (
                f"Yêu cầu {state.get('ticket_id')} đã được chuyển tới nhân viên để xem xét và phân loại thủ công. "
                "Hệ thống chưa thực hiện bất kỳ tác động tài chính nào."
            )

    # Đóng do quá hạn chờ khách liên hệ — không đồng nghĩa với kết luận khiếu nại sai.
    elif curr_state == TicketState.CLOSED.value and classification == "khach_hang_khong_lien_he_tong_dai":
        message = (
            f"Hồ sơ {state.get('ticket_id')} đã đóng vì hệ thống không ghi nhận quý khách liên hệ tổng đài trong 10 ngày. "
            "Đây không phải kết luận rằng khiếu nại không có căn cứ. Quý khách có thể gọi tổng đài và cung cấp mã hồ sơ để được hướng dẫn."
        )

    # 9. Chuyển bộ phận an ninh/gian lận
    elif curr_state == TicketState.ESCALATED_FRAUD.value:
        message = (
            f"Hồ sơ khiếu nại liên quan đến giao dịch {tx_id} có phát sinh yếu tố rủi ro. "
            f"Yêu cầu đã được chuyển tới Bộ phận An ninh & Pháp chế để thẩm định chuyên sâu."
        )

    # 10. Không đủ điều kiện hoàn (ví dụ: Nạp điện thoại)
    elif classification == "khong_du_dieu_kien":
        message = f"Yêu cầu hoàn tiền cho giao dịch {tx_id} không đáp ứng điều kiện. Mã căn cứ: {clause_code}."

    # 11. Mặc định — không đưa mã phân loại hay tên trạng thái kỹ thuật ra ngoài.
    # Khách đã đọc câu chữ chính thức ở `state_label`; nhánh này chỉ bổ sung mã
    # yêu cầu để tiện tra cứu.
    else:
        message = (
            f"Yêu cầu {state.get('ticket_id')} đã được xử lý theo quy định hiện hành. "
            "Quý khách có thể theo dõi chi tiết từng bước ngay trên màn hình này."
        )

    return message


async def generate_cskh_response_node(state: AgentState) -> dict[str, Any]:
    """Tổng hợp lời phản hồi tự nhiên, chuẩn mực cho khách hàng dựa trên kết quả điều tra và state hiện tại."""
    return {"response_message": build_cskh_response(state)}
