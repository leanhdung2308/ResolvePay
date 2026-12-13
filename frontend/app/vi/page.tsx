"use client";

import { useCallback } from "react";
import { useRouter } from "next/navigation";
import { AppLink } from "../components/AppLink";
import { CustomerShell } from "../components/CustomerShell";
import { Alert, Badge, Button, EmptyState, Skeleton } from "../components/ui";
import { getWallet, getWalletTransactions, type WalletTransaction } from "../../lib/api";
import { useAsyncData } from "../../lib/hooks";
import { customerSession } from "../../lib/session";
import { formatMoney } from "../../lib/format";

/** Nhãn trạng thái giao dịch cho khách. Enum giữ nguyên của v1. */
const STATUS_LABEL: Record<string, { label: string; tone: "success" | "warning" | "danger" | "neutral" }> = {
  SUCCESS: { label: "Thành công", tone: "success" },
  PROCESSING: { label: "Đang xử lý", tone: "warning" },
  PENDING: { label: "Chờ xử lý", tone: "warning" },
  FAILED: { label: "Thất bại", tone: "danger" },
};

function describe(tx: WalletTransaction): string {
  if (tx.referenceCode?.startsWith("REFUND-")) return `Hoàn tiền ${tx.referenceCode}`;
  if (tx.direction === "incoming") return "Nhận tiền";
  if (tx.merchantId) return `Thanh toán ${tx.referenceCode ?? "đơn hàng"}`;
  if (tx.counterpartyId) return "Chuyển tiền";
  return "Chuyển tới ví liên kết";
}

export default function WalletPage() {
  const router = useRouter();

  const load = useCallback(async (): Promise<{ balance: number; transactions: WalletTransaction[]; phoneNumber: string }> => {
    const session = customerSession.read();
    if (!session) {
      router.replace("/xac-thuc");
      return { balance: 0, transactions: [], phoneNumber: "" };
    }
    const [wallet, transactions] = await Promise.all([
      getWallet(session.sessionToken),
      getWalletTransactions(session.sessionToken),
    ]);
    return { balance: wallet.balance, transactions, phoneNumber: session.phoneNumber };
  }, [router]);

  const { data, error, loading, reload } = useAsyncData(load);
  const balance = data?.balance ?? null;
  const transactions = data?.transactions ?? [];
  const phoneNumber = data?.phoneNumber ?? "";

  return (
    <CustomerShell>
      <div className="page page-narrow">
        <div className="page-heading">
          <div>
            <AppLink className="back-link" href="/">
              ← Về trang chủ
            </AppLink>
            <span className="eyebrow">Ví của tôi</span>
            <h1>Số dư và lịch sử giao dịch</h1>
            <p>Mỗi giao dịch có thể khiếu nại trực tiếp từ đây, không cần gõ lại mã giao dịch.</p>
          </div>
          <div className="hero-panel wallet-balance">
            <small>Số dư khả dụng</small>
            <h2>{balance === null ? "…" : formatMoney(balance)}</h2>
            {phoneNumber ? <small>Số điện thoại chủ ví: {phoneNumber}</small> : null}
          </div>
        </div>

        {error ? <Alert>Không tải được ví. Thử bấm “Tải lại”.</Alert> : null}

        <div className="hero-actions">
          <Button onClick={() => router.push("/vi/chuyen-tien")}>Chuyển tiền</Button>
          <Button variant="secondary" onClick={() => router.push("/vi/thanh-toan")}>
            Thanh toán
          </Button>
          <Button variant="ghost" onClick={() => void reload()} loading={loading}>
            Tải lại
          </Button>
        </div>

        <section className="section-block">
          <h2>Lịch sử giao dịch</h2>
          {loading && transactions.length === 0 ? (
            <Skeleton lines={4} />
          ) : transactions.length ? (
            <div className="transaction-list">
              {transactions.map((tx) => {
                const status = STATUS_LABEL[tx.status] ?? { label: tx.status, tone: "neutral" as const };
                const isIncoming = tx.direction === "incoming";
                return (
                  <article className="transaction-row" key={tx.txId}>
                    <span className="transaction-main">
                      <strong>{describe(tx)}</strong>
                      <small>{new Date(tx.createdAt).toLocaleString("vi-VN")}</small>
                      <small>
                        {tx.displayTxId} · <Badge tone={status.tone}>{status.label}</Badge>
                        {tx.direction === "outgoing" && !tx.moneyDeducted ? " · chưa trừ tiền" : null}
                        {tx.counterpartyPhone ? ` · SĐT đối ứng: ${tx.counterpartyPhone}` : null}
                      </small>
                    </span>
                    <strong className={`transaction-amount${isIncoming ? " transaction-amount-incoming" : ""}`}>
                      {tx.moneyDeducted ? "−" : isIncoming ? "+" : ""}
                      {formatMoney(tx.amount)}
                    </strong>
                    {tx.canComplain ? (
                      <Button
                        variant="ghost"
                        onClick={() => router.push(`/khieu-nai?tx_id=${encodeURIComponent(tx.txId)}`)}
                      >
                        Khiếu nại giao dịch này
                      </Button>
                    ) : <span />}
                  </article>
                );
              })}
            </div>
          ) : (
            <EmptyState
              title="Chưa có giao dịch"
              description="Thử chuyển tiền hoặc thanh toán để tạo giao dịch đầu tiên."
            />
          )}
        </section>
      </div>
    </CustomerShell>
  );
}
