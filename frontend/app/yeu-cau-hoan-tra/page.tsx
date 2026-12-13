"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { CustomerShell } from "../components/CustomerShell";
import { AppLink } from "../components/AppLink";
import { Alert, Button, EmptyState, Skeleton } from "../components/ui";
import {
  getCustomerNotifications,
  getRecipientReturnRequests,
  markCustomerNotificationsRead,
  respondToRecipientReturnRequest,
  type CustomerNotificationItem,
  type RecipientReturnRequest,
} from "../../lib/api";
import { useAsyncData, useInterval } from "../../lib/hooks";
import { customerSession } from "../../lib/session";
import { formatMoney } from "../../lib/format";

function date(value: string): string {
  return new Date(value).toLocaleString("vi-VN", {
    day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit",
  });
}

export default function RecipientReturnInboxPage() {
  const router = useRouter();
  const [confirmed, setConfirmed] = useState<Record<string, boolean>>({});
  const [busyId, setBusyId] = useState<string | null>(null);
  const [actionError, setActionError] = useState("");
  const [notice, setNotice] = useState("");
  const [notificationsMarked, setNotificationsMarked] = useState(false);

  const load = useCallback(async (): Promise<RecipientReturnRequest[]> => {
    const current = customerSession.read();
    if (!current) {
      router.replace("/xac-thuc");
      return [];
    }
    return getRecipientReturnRequests(current.sessionToken);
  }, [router]);
  const { data, error, loading, reload } = useAsyncData(load);
  const loadNotifications = useCallback(async (): Promise<CustomerNotificationItem[]> => {
    const current = customerSession.read();
    if (!current) return [];
    return getCustomerNotifications(current.sessionToken);
  }, []);
  const {
    data: notifications,
    error: notificationError,
    loading: notificationsLoading,
    reload: reloadNotifications,
  } = useAsyncData(loadNotifications);
  useEffect(() => {
    if (!notifications?.length || notificationsMarked) return;
    const current = customerSession.read();
    if (!current) return;
    void markCustomerNotificationsRead(current.sessionToken)
      .catch(() => undefined)
      .finally(() => setNotificationsMarked(true));
  }, [notifications, notificationsMarked]);
  const refresh = useCallback(() => {
    void reload();
    void reloadNotifications();
  }, [reload, reloadNotifications]);
  useInterval(refresh, 30000);

  async function respond(item: RecipientReturnRequest, action: "accept" | "decline") {
    const current = customerSession.read();
    if (!current) {
      router.replace("/xac-thuc");
      return;
    }
    setBusyId(item.requestId);
    setActionError("");
    setNotice("");
    try {
      const result = await respondToRecipientReturnRequest(item.requestId, action, current.sessionToken);
      setNotice(result.message);
      setConfirmed((previous) => ({ ...previous, [item.requestId]: false }));
      await reload();
    } catch (err) {
      // If the server saved the choice but the connection dropped before its
      // response reached the browser, confirm the persisted status before
      // showing a failure. This avoids asking recipients to retry a decision
      // that has already been recorded.
      let latest: RecipientReturnRequest[] | null = null;
      for (const delay of [0, 500, 1000]) {
        if (delay) await new Promise((resolve) => window.setTimeout(resolve, delay));
        try {
          latest = await getRecipientReturnRequests(current.sessionToken);
          break;
        } catch {
          // Retry briefly in case the response connection dropped temporarily.
        }
      }
      const updated = latest?.find((request) => request.requestId === item.requestId);
      const expectedStatus = action === "decline" ? "DECLINED" : "COMPLETED";
      if (updated?.status === expectedStatus) {
        setNotice(action === "decline"
          ? "Đã ghi nhận lựa chọn từ chối. Hồ sơ sẽ được chuyển tới chuyên viên xem xét."
          : "Bạn đã chủ động hoàn trả khoản tiền. Giao dịch đối ứng đã được ghi nhận.");
        setConfirmed((previous) => ({ ...previous, [item.requestId]: false }));
        await reload();
      } else {
        setActionError(err instanceof Error ? err.message : "Không cập nhật được phản hồi.");
      }
    } finally {
      setBusyId(null);
    }
  }

  return (
    <CustomerShell>
      <div className="page page-narrow">
        <div className="page-heading">
          <div>
            <span className="eyebrow">Trung tâm thông báo</span>
            <h1>Thông báo</h1>
            <p>Các cập nhật dành cho tài khoản của bạn sẽ hiển thị tại đây. Yêu cầu hoàn trả chỉ xuất hiện khi có giao dịch liên quan; bạn luôn có toàn quyền quyết định.</p>
          </div>
        </div>

        {data?.some((item) => item.status === "PENDING") ? <section className="decision-card">
          <div>
            <h2>Yêu cầu hoàn trả tự nguyện</h2>
            <p>Nếu bạn đồng ý, hệ thống sẽ tạo một giao dịch đối ứng từ ví của bạn về ví người gửi. Toàn bộ số tiền được hiển thị trước khi xác nhận và giao dịch được ghi vào lịch sử ví.</p>
          </div>
        </section> : null}

        {notice ? <Alert tone="success">{notice}</Alert> : null}
        {actionError ? <Alert tone="warning">{actionError}</Alert> : null}
        {error ? <Alert tone="warning">{error}</Alert> : null}
        {notificationError ? <Alert tone="warning">{notificationError}</Alert> : null}

        {(loading && !data) || (notificationsLoading && !notifications) ? <Skeleton lines={6} /> : null}
        {!loading && !notificationsLoading && data?.length === 0 && notifications?.length === 0 ? (
          <EmptyState title="Bạn chưa có thông báo nào" description="Khi có cập nhật liên quan đến tài khoản hoặc yêu cầu hoàn trả, thông báo sẽ xuất hiện tại đây." />
        ) : null}

        <div className="section-stack">
          {(notifications ?? []).map((item) => (
            <article className="form-card" key={item.notificationId}>
              <div className="page-heading">
                <div>
                  <span className="eyebrow">Mã khiếu nại {item.ticketId} · {date(item.createdAt)}</span>
                  <h2>{item.title}</h2>
                  <p>{item.body}</p>
                  <AppLink className="button button-secondary" href={`/theo-doi/${encodeURIComponent(item.ticketId)}`}>Xem trạng thái hồ sơ</AppLink>
                </div>
              </div>
            </article>
          ))}
          {(data ?? []).map((item) => {
            const pending = item.status === "PENDING";
            return (
              <article className="form-card" key={item.requestId}>
                <div className="page-heading">
                  <div>
                    <span className="eyebrow">Yêu cầu hoàn trả · {item.requestId}</span>
                    <h2>{formatMoney(item.amount)}</h2>
                    <p>Giao dịch {item.transactionId} · {date(item.transactionDate)}</p>
                  </div>
                  <strong>{pending ? "Đang chờ phản hồi" : item.status === "COMPLETED" ? "Đã hoàn trả" : item.status === "DECLINED" ? "Đã từ chối" : "Đã hết hạn"}</strong>
                </div>
                {pending ? (
                  <>
                    <p>Yêu cầu hết hạn lúc {date(item.expiresAt)}. Không phản hồi sẽ chuyển hồ sơ sang chuyên viên xem xét.</p>
                    <label className="field-label recovery-consent">
                      <input
                        type="checkbox"
                        checked={Boolean(confirmed[item.requestId])}
                        onChange={(event) => setConfirmed((previous) => ({ ...previous, [item.requestId]: event.target.checked }))}
                      />
                      Tôi tự nguyện đồng ý hoàn trả toàn bộ {formatMoney(item.amount)} từ ví của mình.
                    </label>
                    <div className="hero-actions">
                      <Button
                        disabled={!confirmed[item.requestId] || busyId === item.requestId}
                        loading={busyId === item.requestId}
                        onClick={() => void respond(item, "accept")}
                      >
                        Đồng ý và hoàn trả
                      </Button>
                      <Button variant="secondary" disabled={busyId === item.requestId} onClick={() => void respond(item, "decline")}>
                        Từ chối
                      </Button>
                    </div>
                  </>
                ) : item.returnTransactionId ? (
                  <p>Mã giao dịch hoàn trả: {item.returnTransactionId}</p>
                ) : null}
              </article>
            );
          })}
        </div>
      </div>
    </CustomerShell>
  );
}
