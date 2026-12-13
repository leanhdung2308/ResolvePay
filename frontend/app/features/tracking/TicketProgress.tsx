"use client";

import { useState, type ReactNode } from "react";
import { formatDateTime, formatTime } from "../../../lib/format";
import type { TicketSnapshot } from "../../../types";
import { Alert, Badge, Button } from "../../components/ui";

/** Các trạng thái không còn tự đổi nữa — dừng polling khi chạm tới. */
export const SETTLED_STATES = new Set([
  "NO_ACTION_NEEDED",
  "EXECUTED",
  "REJECTED",
  "CLOSED",
  "EXECUTION_FAILED",
]);

const IN_PROGRESS_STATES = new Set([
  "NEW",
  "VERIFYING_IDENTITY",
  "INVESTIGATING",
  "AWAITING_RECIPIENT_RESPONSE",
]);

type Tone = "success" | "danger" | "warning" | "info";

function tone(state: string): Tone {
  if (state === "EXECUTED") return "success";
  if (state === "REJECTED" || state === "EXECUTION_FAILED") return "danger";
  if (state.startsWith("ESCALATED") || state.startsWith("AWAITING")) return "warning";
  return "info";
}

/**
 * Câu chữ hiển thị cho khách hàng đến từ `state_label` của backend. UI chỉ có
 * bản dự phòng trung tính, không tự khẳng định kết quả tài chính.
 */
function headline(ticket: TicketSnapshot): string {
  if (ticket.stateLabel) return ticket.stateLabel;
  return IN_PROGRESS_STATES.has(ticket.state)
    ? "Yêu cầu của quý khách đang được xử lý."
    : "Yêu cầu của quý khách đã được ghi nhận.";
}

/**
 * Những bước khách hàng được thấy, kèm câu chữ viết riêng cho họ.
 *
 * Đây là danh sách cho phép, không phải bảng dịch: backend đổ nguyên nhật ký
 * nội bộ vào `timeline`, gồm cả bước chỉ dùng để dựng lại quyết định
 * (`decision_trace`, `classification`) và `output_summary` dạng kỹ thuật
 * (`proposal_id=RP-3DC074;status=DRAFT`). Bước nào không có tên ở đây thì
 * không thuộc về cổng khách hàng — bỏ qua, thay vì in chuỗi thô ra màn hình.
 *
 * `CREATE_TICKET` cũng không nằm ở đây vì bước tiếp nhận đã được dựng sẵn ở
 * đầu danh sách; để lọt vào sẽ thành hai dòng trùng nhau.
 */
const CUSTOMER_STEPS: Record<string, { title: string; summary: string }> = {
  get_transaction_status: {
    title: "Kiểm tra trạng thái giao dịch",
    summary: "Trạng thái giao dịch đã được đối chiếu với hệ thống.",
  },
  get_transaction_history: {
    title: "Đối chiếu lịch sử giao dịch",
    summary: "Các giao dịch quanh thời điểm phát sinh đã được kiểm tra.",
  },
  check_duplicate_transaction: {
    title: "So khớp giao dịch trùng",
    summary: "Hệ thống đã hoàn tất so khớp các giao dịch liên quan.",
  },
  check_partner_bank_status: {
    title: "Kiểm tra ngân hàng đối tác",
    summary: "Đã nhận trạng thái đối soát từ ngân hàng đối tác.",
  },
  check_fraud_signal: {
    title: "Kiểm tra tín hiệu an toàn",
    summary: "Bước kiểm tra an toàn đã hoàn tất.",
  },
  propose_resolution: {
    title: "Lập phương án xử lý",
    summary: "Hệ thống đã dựng phương án xử lý để chuyển chuyên viên xem xét.",
  },
  request_human_approval: {
    title: "Chuyển chuyên viên phê duyệt",
    summary: "Phương án đang chờ chuyên viên kiểm soát quyết định.",
  },
  escalate_to_human: {
    title: "Chuyển chuyên viên phụ trách",
    summary: "Hồ sơ đã được chuyển tới chuyên viên phụ trách.",
  },
  recipient_return_requested: {
    title: "Đã gửi đề nghị tới người nhận",
    summary: "Đề nghị hoàn trả tự nguyện đã được gửi trong ứng dụng; ví không tự động trừ tiền.",
  },
  recipient_return_declined: {
    title: "Người nhận chưa chấp thuận",
    summary: "Hồ sơ tiếp tục được theo dõi; quý khách cần liên hệ tổng đài trong thời hạn thông báo.",
  },
  CUSTOMER_CONTACT_RECEIVED: {
    title: "Đã ghi nhận cuộc gọi tổng đài",
    summary: "Nhân viên đã ghi nhận liên hệ và tiếp tục xem xét hồ sơ.",
  },
  CUSTOMER_CONTACT_REMINDER_SENT: {
    title: "Đã gửi nhắc liên hệ tổng đài",
    summary: "Hồ sơ đang chờ liên hệ; thời hạn còn khoảng 3 ngày.",
  },
  CUSTOMER_CONTACT_DEADLINE_CLOSED: {
    title: "Đóng hồ sơ do quá hạn chờ liên hệ",
    summary: "Hệ thống không ghi nhận cuộc gọi trong 10 ngày. Đây không phải kết luận khiếu nại không có căn cứ.",
  },
  recipient_return_expired: {
    title: "Đã hết thời hạn phản hồi",
    summary: "Hồ sơ được chuyển cho chuyên viên xem xét; chưa có khoản tiền nào bị tự động trừ.",
  },
  recipient_return_completed: {
    title: "Người nhận đã hoàn trả tự nguyện",
    summary: "Giao dịch đối ứng đã được ghi nhận và khoản tiền được chuyển về ví người gửi.",
  },
};

interface CustomerStep {
  title: string;
  summary: string;
  timestamp: string;
}

/** Rút dòng thời gian thô của backend xuống đúng những bước khách cần biết. */
function customerSteps(timeline: TicketSnapshot["timeline"]): CustomerStep[] {
  return timeline.flatMap((event) => {
    const key =
      event.toolName ?? (event.action.startsWith("tool.") ? event.action.slice(5) : event.action);
    const step = CUSTOMER_STEPS[key];
    return step ? [{ ...step, timestamp: event.timestamp }] : [];
  });
}

export function TicketProgress({
  ticket,
  live,
  onAppeal,
  onRefresh,
  footer,
}: {
  ticket: TicketSnapshot;
  live: boolean;
  onAppeal?: () => Promise<void>;
  onRefresh?: () => void;
  /** Chỗ cho hành động điều hướng, xếp ngay dưới khung tiến trình.
   *  Component này chỉ dựng lưới; đích đến do trang gọi nó quyết định. */
  footer?: ReactNode;
}) {
  const [appealing, setAppealing] = useState(false);
  const settled = SETTLED_STATES.has(ticket.state);
  const steps = customerSteps(ticket.timeline);
  const canAppeal = ticket.state === "REJECTED" && ticket.appealCount < 1 && Boolean(onAppeal);

  async function appeal() {
    if (!onAppeal) return;
    setAppealing(true);
    try {
      await onAppeal();
    } finally {
      setAppealing(false);
    }
  }

  return (
    <div className="tracking-layout">
      <section className="tracking-card">
        <div className="tracking-card-header">
          <div>
            <span>Mã yêu cầu</span>
            <strong>{ticket.ticketId}</strong>
            <small>Gửi lúc {formatDateTime(ticket.createdAt)}</small>
          </div>
          <Badge tone={tone(ticket.state)}>{settled ? "Đã có kết quả" : "Đang xử lý"}</Badge>
        </div>

        <div className={`customer-status customer-status-${tone(ticket.state)}`}>
          <span className="customer-status-mark" aria-hidden="true">
            {ticket.state === "EXECUTED" ? "✓" : ticket.state === "REJECTED" ? "!" : "i"}
          </span>
          <div>
            <h2>{headline(ticket)}</h2>
            {ticket.responseMessage ? <p>{ticket.responseMessage}</p> : null}
            {ticket.state === "AWAITING_RECIPIENT_RESPONSE" ? (
              <p>Đề nghị hoàn trả đã được gửi tới người nhận. Tiền chưa bị tự động trừ; nếu người nhận không phản hồi trong thời hạn, hồ sơ sẽ được chuyển cho chuyên viên xem xét.</p>
            ) : ticket.state === "PENDING_HUMAN_REVIEW" && ticket.classification === "nguoi_nhan_tu_choi_hoan_tra" && ticket.slaDeadline ? (
              <p>Người nhận đã từ chối hoàn trả tự nguyện. Vui lòng liên hệ tổng đài hỗ trợ, cung cấp mã khiếu nại trước {formatDateTime(ticket.slaDeadline)}. Bạn không thể tiếp tục xử lý hồ sơ này trong ứng dụng.</p>
            ) : ticket.state === "CLOSED" && ticket.classification === "khach_hang_khong_lien_he_tong_dai" ? (
              <p>Hồ sơ đã đóng vì hệ thống không ghi nhận bạn liên hệ tổng đài trong 10 ngày. Đây không phải kết luận rằng khiếu nại không có căn cứ; bạn có thể gọi tổng đài và cung cấp mã hồ sơ để được hướng dẫn.</p>
            ) : ticket.state === "AWAITING_PARTNER" ? (
              <p>Đang chờ ngân hàng đối tác đối soát. Cập nhật gần nhất: {formatDateTime(ticket.updatedAt)}.</p>
            ) : ticket.state === "AWAITING_MERCHANT" ? (
              <p>Đang chờ đơn vị bán hàng xác minh. Cập nhật gần nhất: {formatDateTime(ticket.updatedAt)}.</p>
            ) : null}
            {!settled && onRefresh ? <Button type="button" variant="secondary" size="sm" onClick={onRefresh}>Làm mới trạng thái</Button> : null}
          </div>
        </div>

        {canAppeal ? (
          <div className="appeal-box">
            <div>
              <strong>Đề nghị xem xét lại quyết định</strong>
              <p>
                Nếu chưa đồng ý với kết quả, bạn có thể đề nghị xem xét lại một lần. Hồ sơ sẽ được
                chuyển lên cấp phê duyệt cao hơn.
              </p>
            </div>
            <Button onClick={appeal} loading={appealing}>
              Gửi đề nghị xem xét lại
            </Button>
          </div>
        ) : null}

        {ticket.state === "REJECTED" && ticket.appealCount >= 1 ? (
          <Alert tone="warning">
            Bạn đã sử dụng lượt đề nghị xem xét lại cho yêu cầu này. Vui lòng liên hệ tổng đài nếu cần
            hỗ trợ thêm.
          </Alert>
        ) : null}

        <div className="progress-heading">
          <h3>Các bước hệ thống đã hoàn tất</h3>
          {live && !settled ? (
            <span className="live-indicator" aria-live="polite">
              <span className="live-dot" aria-hidden="true" />
              Đang cập nhật
            </span>
          ) : null}
        </div>

        <ol className="customer-progress">
          <li className="complete">
            <span aria-hidden="true">✓</span>
            <div>
              <strong>Đã tiếp nhận khiếu nại</strong>
              <time>{formatTime(ticket.createdAt)}</time>
              <p>Thông tin yêu cầu đã được lưu và xác thực chủ tài khoản.</p>
            </div>
          </li>

          {steps.map((step, index) => (
            <li className="complete" key={`${step.timestamp}-${step.title}-${index}`}>
              <span aria-hidden="true">✓</span>
              <div>
                <strong>{step.title}</strong>
                <time>{formatTime(step.timestamp)}</time>
                <p>{step.summary}</p>
              </div>
            </li>
          ))}

          {!settled ? (
            <li className="active">
              <span aria-hidden="true">•</span>
              <div>
                <strong>Đang tiếp tục xử lý</strong>
                <p>Bước tiếp theo sẽ xuất hiện ngay khi hoàn tất.</p>
              </div>
            </li>
          ) : null}
        </ol>
      </section>

      <aside className="tracking-aside">
        <div className="info-card">
          <h3>Thông tin yêu cầu</h3>
          <dl>
            <div>
              <dt>Trạng thái cập nhật</dt>
              <dd>{formatDateTime(ticket.updatedAt)}</dd>
            </div>
            <div>
              <dt>Số bước đã hoàn tất</dt>
              <dd>{steps.length + 1}</dd>
            </div>
            {ticket.evidence.length ? (
              <div>
                <dt>Dữ liệu đối chiếu</dt>
                <dd>{ticket.evidence.length} bằng chứng hệ thống</dd>
              </div>
            ) : null}
          </dl>
        </div>

        {ticket.citation ? (
          <div className="policy-explainer" id="policy">
            <span className="policy-code">{ticket.clauseCode ?? "Căn cứ chính sách"}</span>
            <h3>Căn cứ áp dụng cho yêu cầu này</h3>
            <p>&ldquo;{ticket.citation}&rdquo;</p>
          </div>
        ) : null}
      </aside>

      {footer ? <div className="tracking-footer">{footer}</div> : null}
    </div>
  );
}
