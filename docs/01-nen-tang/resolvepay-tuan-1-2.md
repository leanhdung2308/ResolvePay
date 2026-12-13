# ResolvePay — nền tảng tuần 1 và tuần 2

Tài liệu này chốt lát cắt nền tảng và tiếp nhận khiếu nại theo lộ trình hai tuần đầu. Repository hiện đã có nhiều chức năng của các tuần sau; bảng dưới chỉ xác định phần cần dùng để nghiệm thu lát cắt này, không yêu cầu xóa các luồng nâng cao.

## Phạm vi tuần 1

### Backend

- SQLAlchemy khởi tạo các bảng `customer`, `account`, `transaction` và `ticket`.
- Seed chuẩn có 3 khách hàng, 6 tài khoản và 21 giao dịch. `python -m src.services.db --seed` nạp theo khóa định danh, nên chạy lại sẽ cập nhật/thêm bản ghi thay vì nhân bản chúng.
- `GET /health` kiểm tra kết nối database và báo trạng thái sẵn sàng.
- `src/models/complaints.py` định nghĩa schema tiếp nhận; `src/api/transactions.py` giới hạn trường trả về cho lựa chọn giao dịch.

### Frontend

- `frontend/app/components/` cung cấp shell khách hàng/nhân viên, điều khiển dùng chung và báo trạng thái backend.
- `frontend/lib/api.ts` là seam gọi API; component không gọi `fetch` trực tiếp.
- `BackendStatus` kiểm tra `/health` và cập nhật nhãn kết nối.
- Script npm gọi `vinext` trực tiếp; đường dẫn log được thiết lập trong `vite.config.ts`, tương thích PowerShell/Windows.

### Dữ liệu bàn giao

| Nhóm dữ liệu | Hiện có | Vị trí |
|---|---:|---|
| Khách hàng, tài khoản, giao dịch | 3 khách; 6 tài khoản; 21 giao dịch | `data/seed_transactions.json`, seed customer trong `src/services/db.py` |
| Tình huống workflow | 20 ca quyết định; 126 câu phân loại NLU | `data/corpus/r2_decision_corpus.json`, `data/corpus/r1_nlu_corpus.json` |
| Registry chính sách | 20 mã điều khoản có cấu trúc | `data/policies.yaml` |
| Tài liệu chính sách/SOP | Văn bản nguồn trong thư mục policy docs | `data/policy_docs/` |
| Câu hỏi đánh giá policy QA | 30 câu có căn cứ và đáp án mong đợi | `data/corpus/resolvepay_policy_qa_week2.json` |

Các câu hỏi policy QA là bộ khởi đầu lấy từ registry hiện tại của repository. Cần người phụ trách nghiệp vụ rà soát câu trả lời và hiệu lực nguồn trước khi dùng để đánh giá hoặc vận hành; các SOP nội bộ trong project là tài liệu demo.

## Phạm vi tuần 2

### API contract

Mọi endpoint nghiệp vụ dưới đây dùng tiền tố `/api/v1`, trừ `/health`.

| Method và đường dẫn | Xác thực | Dữ liệu/đầu ra chính | Kiểm tra chính |
|---|---|---|---|
| `GET /health` | Không | Tình trạng API và database | Trả trạng thái lỗi nếu database không sẵn sàng |
| `POST /auth/verify` | OTP demo | Nhận `phone_number`, `otp`; trả `session_token`, `expires_at`, `authenticated_user_id` | OTP đúng; phiên khách có hạn 15 phút |
| `POST /auth/staff/login` | Mã nhân viên và passcode | Trả profile nhân viên, token, hạn phiên | Nhân viên phải có trong danh sách approver |
| `GET /accounts/{account_id}/recent-transactions?limit=100` | Bearer khách | Danh sách rút gọn `{tx_id, amount, created_at, status}` | Tài khoản phải thuộc khách trong token; giới hạn 1–100 bản ghi |
| `POST /complaints` | Bearer khách | Nhận `{category, reason_code, tx_id, note, attachment, merchant_type, service_delivered}`; trả `{ticket_id, state}` | Mã lý do hợp lệ; giao dịch thuộc chủ sở hữu; thời hạn 60 ngày; chặn ticket trùng đang mở; ghi audit |
| `POST /tickets` với `{"ticket_id":"TCK-..."}` | Bearer chủ ticket | Kích hoạt điều tra sau tiếp nhận; trả mã ticket và trạng thái | Chỉ chủ ticket được kích hoạt; chỉ ticket mới được chạy |
| `GET /tickets/{ticket_id}` | Bearer khách | Trả trạng thái, nhãn cho khách, điều khoản, timeline cho phép hiển thị | Chỉ chủ ticket được đọc; không tiết lộ audit nội bộ |

Backend trả lỗi có mã để giao diện ánh xạ: `SESSION_EXPIRED`, `NOT_OWNER`, `OUT_OF_CLAIM_WINDOW`, `DUPLICATE_TICKET`, `INVALID_REASON_CODE`, `MISSING_REFUND_CONTEXT`, `TICKET_NOT_FOUND` và `ALREADY_PROCESSING`.

### Luồng frontend

1. Khách nhập số điện thoại và OTP tại `/xac-thuc`; frontend gọi `POST /auth/verify`.
2. Phiên khách lưu trong `sessionStorage` dưới namespace khách; phiên nhân viên lưu riêng, không dùng chung token.
3. Trang `/khieu-nai` tải giao dịch qua endpoint theo chủ sở hữu, cho chọn loại/lý do, giao dịch và thông tin bổ sung.
4. Khi gửi, giao diện gọi `POST /complaints`; nếu ticket ở trạng thái `NEW`, gửi tiếp `POST /tickets` với cùng Bearer token.
5. Giao diện hiển thị mã ticket và chuyển tới trang theo dõi. Trang chi tiết gọi `GET /tickets/{ticket_id}` bằng token của khách.
6. Mất backend, hết phiên, dữ liệu sai và thiếu quyền phải hiện thông báo tiếng Việt; API vẫn là nơi quyết định quyền, không dựa vào việc ẩn/hiện nút ở giao diện.

## Tiêu chí nghiệm thu cho lát cắt hai tuần

- Frontend và backend có thể chạy độc lập; frontend báo đúng trạng thái `/health`.
- Gửi OTP hợp lệ nhận phiên có hạn; đăng nhập nhân viên tạo phiên riêng.
- Khách chỉ tải được giao dịch của tài khoản mình; tài khoản khác bị từ chối.
- Khách gửi form hợp lệ nhận một mã ticket; dữ liệu sai, giao dịch quá hạn hoặc ticket trùng bị chặn ở backend.
- Chủ ticket đọc được trạng thái của mình; khách khác không đọc hoặc kích hoạt được ticket đó.
- Seed chạy lại không nhân bản khách/tài khoản/giao dịch.
- Bộ policy QA có 30 câu; câu không có nguồn phải yêu cầu từ chối trả lời/chuyển nhân viên thay vì bịa căn cứ.

## Chạy local trên Windows

Backend:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m src.services.db --seed
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend trong PowerShell khác:

```powershell
cd frontend
npm ci
if (!(Test-Path .env.local)) { Copy-Item .env.example .env.local }
npm run dev
```

Mở `http://localhost:3000`; API docs tại `http://localhost:8000/docs`. Nếu `.env` hoặc `.env.local` đã tồn tại thì giữ file hiện có và không ghi đè cấu hình.
