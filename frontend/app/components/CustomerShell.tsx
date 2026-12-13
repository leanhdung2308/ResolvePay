"use client";

import { AppLink } from "./AppLink";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { useCustomerSession } from "../../lib/hooks";
import { customerSession } from "../../lib/session";
import { BackendIndicator, useBackendState } from "./BackendStatus";
import { getCustomerNotifications, getRecipientReturnRequests } from "../../lib/api";

const NAV = [
  { href: "/", label: "Trang chủ" },
  { href: "/vi", label: "Ví của tôi" },
  { href: "/khieu-nai", label: "Gửi khiếu nại" },
  { href: "/theo-doi", label: "Tra cứu khiếu nại" },
  { href: "/thong-bao", label: "Thông báo" },
  { href: "/tro-ly", label: "Trợ lý AI & Hỏi đáp" },
];

function maskPhone(phone: string): string {
  return phone.length > 6 ? `${phone.slice(0, 4)}•••${phone.slice(-3)}` : phone;
}

export function CustomerShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const backendState = useBackendState();
  const session = useCustomerSession();
  const [menuOpen, setMenuOpen] = useState(false);
  const [pendingReturnCount, setPendingReturnCount] = useState(0);
  const [unreadNotificationCount, setUnreadNotificationCount] = useState(0);
  const isChatPage = pathname === "/tro-ly" || pathname === "/chat" || pathname === "/khieu-nai/chat";

  useEffect(() => {
    let active = true;
    const refresh = async () => {
      const current = customerSession.read();
      if (!current) {
        if (active) {
          setPendingReturnCount(0);
          setUnreadNotificationCount(0);
        }
        return;
      }
      try {
        const requests = await getRecipientReturnRequests(current.sessionToken);
        const notifications = await getCustomerNotifications(current.sessionToken);
        if (active) {
          setPendingReturnCount(requests.filter((item) => item.status === "PENDING").length);
          setUnreadNotificationCount(notifications.filter((item) => !item.readAt).length);
        }
      } catch {
        // Giữ nguyên giao diện cổng nếu hộp thư chưa tải được; trang yêu cầu có thể thử lại.
      }
    };
    void refresh();
    const timer = window.setInterval(() => void refresh(), 30000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [pathname]);

  function signOut() {
    customerSession.clear();
    router.push("/");
  }

  return (
    <div className="portal portal-customer">
      <a className="skip-link" href="#main">
        Bỏ qua điều hướng
      </a>

      <header className="portal-header">
        <nav className="portal-switch" aria-label="Chuyển cổng">
          <AppLink className="active" href="/" aria-current="page">
            Cổng khách hàng
          </AppLink>
          <AppLink href="/nhan-vien/dang-nhap">Cổng nhân viên</AppLink>
        </nav>

        <button
          type="button"
          className="menu-button"
          aria-label="Mở điều hướng"
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((open) => !open)}
        >
          ☰
        </button>

        <nav className={menuOpen ? "portal-nav open" : "portal-nav"} aria-label="Điều hướng khách hàng">
          {NAV.map((item) => {
            const active = item.href === "/tro-ly" ? isChatPage : pathname === item.href;
            return (
              <AppLink
                key={item.href}
                href={item.href}
                className={active ? "active" : ""}
                aria-current={active ? "page" : undefined}
                onClick={() => setMenuOpen(false)}
              >
                {item.label}
                {item.href === "/thong-bao" && pendingReturnCount + unreadNotificationCount > 0 ? (
                  <span className="nav-count" aria-label={`${pendingReturnCount + unreadNotificationCount} thông báo hoặc yêu cầu đang chờ`}>
                    {pendingReturnCount + unreadNotificationCount}
                  </span>
                ) : null}
              </AppLink>
            );
          })}
        </nav>

        <div className="portal-header-actions">
          {session ? (
            <div className="account-chip">
              <span className="account-avatar" aria-hidden="true">
                {session.phoneNumber.slice(-2)}
              </span>
              <span>
                <strong>{session.fullName || maskPhone(session.phoneNumber)}</strong>
                <button type="button" className="text-button" onClick={signOut}>
                  Đăng xuất
                </button>
              </span>
            </div>
          ) : (
            <AppLink className="button button-secondary" href="/xac-thuc">
              Đăng nhập
            </AppLink>
          )}
        </div>
      </header>

      <main id="main" className={isChatPage ? "portal-main portal-main-chat" : "portal-main"}>
        {children}
      </main>

      <footer className="portal-footer">
        <div>
          <strong>ResolvePay · Trung tâm xử lý khiếu nại giao dịch</strong>
          <p>
            Hệ thống đối chiếu giao dịch trước khi chuyển xử lý. Với trường hợp chuyển nhầm, người nhận
            chỉ hoàn trả khi chủ động chấp thuận; ví không tự trừ tiền.
          </p>
        </div>
        <BackendIndicator state={backendState} />
      </footer>
    </div>
  );
}
