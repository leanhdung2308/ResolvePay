# 2.7. Thiết kế cơ sở dữ liệu

## 2.7.1. Mô tả các bảng

Cơ sở dữ liệu của hệ thống được tổ chức thành các bảng phục vụ khách hàng, tài khoản ví, giao dịch, hồ sơ khiếu nại, phê duyệt, hội thoại, workflow, kiểm toán và sổ cái. Bảng dưới đây liệt kê các cột theo model/migration hiện có; PK là khóa chính, FK là khóa ngoại, UNIQUE là giá trị duy nhất, NULL là trường có thể để trống.

Các kiểu DATETIME WITH TIME ZONE và ENUM được SQLAlchemy ánh xạ theo hệ quản trị dữ liệu đang cấu hình (SQLite hoặc PostgreSQL). Với một số bảng khai báo bằng SQLAlchemy Core, các cột không phải khóa chính được để NULL theo mặc định nếu mã nguồn không đặt ràng buộc khác.

1. Bảng customer (Khách hàng)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | customer_id | VARCHAR(50) | Khóa chính, định danh duy nhất của khách hàng. |
| 2 | phone_number | VARCHAR(20) | Số điện thoại đăng nhập; bắt buộc và duy nhất. |
| 3 | full_name | VARCHAR(100) | Họ và tên hiển thị của khách hàng; bắt buộc. |
| 4 | kyc_status | ENUM(verified, unverified) | Trạng thái xác minh danh tính KYC. |
| 5 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo hồ sơ khách hàng. |

2. Bảng account (Tài khoản ví)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | account_id | VARCHAR | Khóa chính, mã tài khoản ví. |
| 2 | customer_id | VARCHAR, NULL | Khóa ngoại đến customer.customer_id; có thể rỗng với tài khoản hệ thống. |
| 3 | type | ENUM(personal, merchant, system) | Loại tài khoản: cá nhân, đơn vị chấp nhận thanh toán hoặc tài khoản nghiệp vụ. |
| 4 | balance | NUMERIC | Số dư tài khoản. |
| 5 | status | ENUM(active, locked) | Trạng thái tài khoản. |

3. Bảng transaction (Giao dịch)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | tx_id | VARCHAR | Khóa chính, mã giao dịch. |
| 2 | owner_id | VARCHAR | Khóa ngoại đến customer.customer_id; chủ giao dịch. |
| 3 | counterparty_id | VARCHAR, NULL | Khóa ngoại đến customer.customer_id; đối tác giao dịch nếu có. |
| 4 | status | ENUM | Trạng thái SUCCESS, FAILED, PENDING hoặc PROCESSING. |
| 5 | amount | NUMERIC | Số tiền giao dịch. |
| 6 | merchant_id | VARCHAR, NULL | Khóa ngoại đến account.account_id; tài khoản người bán nếu có. |
| 7 | reference_code | VARCHAR, NULL | Mã tham chiếu nghiệp vụ/đối tác. |
| 8 | money_deducted | BOOLEAN | Cho biết tiền đã bị trừ khỏi tài khoản hay chưa. |
| 9 | partner_status | VARCHAR, NULL | Trạng thái phản hồi từ đối tác. |
| 10 | partner_reference | VARCHAR, NULL | Mã tham chiếu do đối tác cung cấp. |
| 11 | created_at | DATETIME WITH TIME ZONE | Thời điểm phát sinh giao dịch; dùng kiểm tra cửa sổ khiếu nại 60 ngày. |
| 12 | is_simulated | BOOLEAN | Đánh dấu giao dịch mô phỏng; mặc định false. |

4. Bảng ticket (Hồ sơ khiếu nại)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | ticket_id | VARCHAR(50) | Khóa chính, mã hồ sơ khiếu nại. |
| 2 | customer_id | VARCHAR(50) | Khóa ngoại đến customer.customer_id; khách hàng tạo hồ sơ. |
| 3 | tx_id | VARCHAR, NULL | Khóa ngoại đến transaction.tx_id; giao dịch bị khiếu nại. |
| 4 | category | VARCHAR(50) | Nhóm khiếu nại. |
| 5 | reason_code | VARCHAR(100) | Mã lý do khiếu nại. |
| 6 | form_data | JSON, NULL | Dữ liệu khách hàng gửi trong biểu mẫu. |
| 7 | classification | VARCHAR(100), NULL | Kết quả phân loại ban đầu hoặc sau xem xét. |
| 8 | state | VARCHAR(50) | Trạng thái xử lý hiện tại của ticket. |
| 9 | clause_code | VARCHAR(100), NULL | Mã điều khoản chính sách được áp dụng. |
| 10 | evidence | JSON, NULL | Danh sách/chụp bằng chứng phục vụ điều tra. |
| 11 | sla_deadline | DATETIME WITH TIME ZONE, NULL | Hạn xử lý theo SLA nếu được xác định. |
| 12 | appeal_count | INTEGER | Số lần khiếu nại lại; mặc định 0. |
| 13 | workflow_version_id | VARCHAR(50), NULL | Mã phiên bản workflow được đóng băng lúc tiếp nhận; hiện không khai báo FK. |
| 14 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo hồ sơ. |
| 15 | updated_at | DATETIME WITH TIME ZONE | Thời điểm cập nhật gần nhất. |

5. Bảng activity_log (Nhật ký hoạt động)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | log_id | VARCHAR(64) | Khóa chính, mã bản ghi nhật ký. |
| 2 | ticket_id | VARCHAR(64), NULL | Mã ticket liên quan; được đánh chỉ mục nhưng không khai báo FK. |
| 3 | actor | VARCHAR(128) | Tác nhân thực hiện thao tác, ví dụ khách hàng, AI hoặc mã nhân viên. |
| 4 | action | VARCHAR(128) | Tên hành động được ghi nhận. |
| 5 | input_hash | VARCHAR(64) | SHA-256 của dữ liệu đầu vào; không lưu payload nhạy cảm dạng thô. |
| 6 | output_summary | TEXT | Tóm tắt kết quả thao tác. |
| 7 | approval_id | VARCHAR(64), NULL | Mã lượt phê duyệt nếu có; không khai báo FK. |
| 8 | workflow_version_id | VARCHAR(64), NULL | Phiên bản workflow liên quan; không khai báo FK. |
| 9 | context | JSON, NULL | Metadata bổ sung cho sự kiện. |
| 10 | timestamp | DATETIME WITH TIME ZONE | Thời điểm ghi nhật ký; bảng được sử dụng theo cơ chế chỉ thêm. |

6. Bảng refund_proposals (Đề xuất hoàn tiền)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | proposal_id | VARCHAR | Khóa chính, mã đề xuất. |
| 2 | ticket_id | VARCHAR | Mã hồ sơ khiếu nại liên quan; liên kết logic, không có FK. |
| 3 | amount | FLOAT | Số tiền hoàn đề xuất. |
| 4 | option | VARCHAR | Phương án xử lý được đề xuất. |
| 5 | risk_score | VARCHAR | Mức điểm/rủi ro đánh giá. |
| 6 | fraud_flag | VARCHAR | Cờ hoặc mức cảnh báo gian lận. |
| 7 | clause_code | VARCHAR | Mã điều khoản chính sách làm căn cứ. |
| 8 | txn_snapshot | TEXT | Ảnh chụp dữ liệu giao dịch tại thời điểm lập đề xuất. |
| 9 | recommended_tier | VARCHAR | Cấp phê duyệt đề xuất, từ L1 đến L4. |
| 10 | sla_deadline | VARCHAR | Mốc thời gian SLA lưu dưới dạng chuỗi. |
| 11 | status | VARCHAR | Trạng thái đề xuất hoàn tiền. |
| 12 | evidence | TEXT | Dữ liệu bằng chứng được tuần tự hóa. |
| 13 | created_by | VARCHAR | Tác nhân tạo đề xuất. |
| 14 | created_at | VARCHAR | Thời điểm tạo đề xuất được lưu dưới dạng chuỗi. |

Ghi chú: Bảng được khai báo bằng SQLAlchemy Core; các cột ngoài khóa chính không đặt nullable=False nên cho phép NULL theo mặc định của SQLAlchemy.

7. Bảng approval_chains (Lịch sử phê duyệt đề xuất)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | approval_id | VARCHAR | Khóa chính, mã lượt phê duyệt. |
| 2 | proposal_id | VARCHAR | Mã đề xuất; liên kết logic, không khai báo FK. |
| 3 | tier | VARCHAR | Cấp nhân viên xử lý quyết định. |
| 4 | approver_id | VARCHAR | Mã người phê duyệt; không liên kết tới bảng nhân viên riêng. |
| 5 | decision | VARCHAR | Quyết định: phê duyệt, từ chối, sửa số tiền hoặc yêu cầu bổ sung. |
| 6 | note | TEXT | Ghi chú/lý do cho quyết định. |
| 7 | amount_before | FLOAT | Số tiền trước khi điều chỉnh nếu có. |
| 8 | amount_after | FLOAT | Số tiền sau khi điều chỉnh nếu có. |
| 9 | decided_at | VARCHAR | Thời điểm ra quyết định được lưu dưới dạng chuỗi. |

Ghi chú: Bảng SQLAlchemy Core phục vụ lưu vết chuỗi phê duyệt; không có khóa ngoại tới refund_proposals.

8. Bảng idempotency_records (Kết quả xử lý idempotency)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | idempotency_key | VARCHAR | Khóa chính, khóa chống thực hiện lặp. |
| 2 | response_json | TEXT | Nội dung phản hồi đã lưu để trả lại khi yêu cầu được gửi lặp. |

Ghi chú: Bảng hỗ trợ thao tác tiền tệ và xử lý an toàn khi client retry.

9. Bảng ledger_entry (Bút toán sổ cái)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | entry_id | VARCHAR(36) | Khóa chính, mã bút toán. |
| 2 | journal_id | VARCHAR(36) | Mã nhóm bút toán đối ứng. |
| 3 | tx_id | VARCHAR, NULL | Khóa ngoại đến transaction.tx_id nếu bút toán gắn giao dịch. |
| 4 | proposal_id | VARCHAR(50), NULL | Mã đề xuất hoàn tiền; liên kết logic, không khai báo FK. |
| 5 | account_id | VARCHAR | Khóa ngoại đến account.account_id. |
| 6 | direction | ENUM(DEBIT, CREDIT) | Chiều bút toán ghi nợ hoặc ghi có. |
| 7 | amount | NUMERIC | Giá trị bút toán, lưu số dương. |
| 8 | balance_after | NUMERIC | Số dư tài khoản sau bút toán. |
| 9 | created_at | DATETIME WITH TIME ZONE | Thời điểm ghi bút toán; sổ cái chỉ ghi thêm, không sửa/xóa. |

### 10. Bảng conversation (Đoạn hội thoại)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | conversation_id | VARCHAR(64) | Khóa chính, mã đoạn hội thoại. |
| 2 | customer_id | VARCHAR(50) | Khóa ngoại đến customer.customer_id. |
| 3 | conversation_type | ENUM | Loại hội thoại: complaint_intake hoặc policy_qa. |
| 4 | ticket_id | VARCHAR(64), NULL, UNIQUE | Mã ticket gắn với thread; duy nhất khi khác NULL, không khai báo FK. |
| 5 | parent_ticket_id | VARCHAR(64), NULL | Mã ticket cha, dùng cho hội thoại khiếu nại lại; không khai báo FK. |
| 6 | phase | ENUM(OPEN, LOCKED, ENDED) | Pha hoạt động của hội thoại. |
| 7 | locked_reason | VARCHAR(50), NULL | Trạng thái ticket khiến hội thoại bị khóa/chờ xử lý. |
| 8 | created_at | DATETIME WITH TIME ZONE | Thời điểm mở hội thoại. |
| 9 | ended_at | DATETIME WITH TIME ZONE, NULL | Thời điểm kết thúc hội thoại. |

### 11. Bảng message (Tin nhắn hội thoại)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | message_id | VARCHAR(64) | Khóa chính, mã tin nhắn. |
| 2 | conversation_id | VARCHAR(64) | Khóa ngoại đến conversation.conversation_id. |
| 3 | seq | INTEGER | Số thứ tự tin nhắn trong transcript. |
| 4 | role | ENUM(customer, agent, system) | Tác nhân gửi tin nhắn. |
| 5 | body | TEXT | Nội dung tin nhắn. |
| 6 | created_at | DATETIME WITH TIME ZONE | Thời điểm ghi nhận tin nhắn. |
| 7 | ticket_state | VARCHAR(50), NULL | Trạng thái ticket được thông báo nếu đây là tin hệ thống. |

Ghi chú: Có ràng buộc duy nhất theo (conversation_id, seq) và (conversation_id, ticket_state); transcript được bảo vệ theo hướng append-only.

### 12. Bảng conversation_summary (Tóm tắt hội thoại)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | summary_id | VARCHAR(64) | Khóa chính, mã bản tóm tắt. |
| 2 | conversation_id | VARCHAR(64), UNIQUE | Khóa ngoại đến conversation.conversation_id; mỗi hội thoại tối đa một bản tóm tắt. |
| 3 | body | TEXT | Nội dung tóm tắt. |
| 4 | message_count | INTEGER | Số tin nhắn được đưa vào tóm tắt. |
| 5 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo bản tóm tắt. |

### 13. Bảng intake_session (Phiên tiếp nhận qua hội thoại)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | conversation_id | VARCHAR(64) | Khóa chính đồng thời là khóa ngoại đến conversation.conversation_id. |
| 2 | customer_id | VARCHAR(64) | Mã khách hàng sở hữu phiên; lặp lại để kiểm tra quyền sở hữu. |
| 3 | state | VARCHAR(32) | Trạng thái tiến trình thu thập thông tin. |
| 4 | category | VARCHAR(50), NULL | Nhóm khiếu nại được chọn. |
| 5 | reason_code | VARCHAR(100), NULL | Mã lý do được chọn. |
| 6 | slots | JSON | Các trường dữ liệu đã thu thập; mặc định object rỗng. |
| 7 | candidates | JSON | Danh sách giao dịch ứng viên đã hiển thị; mặc định danh sách rỗng. |
| 8 | selected_tx_id | VARCHAR(64), NULL | Mã giao dịch khách chọn. |
| 9 | note | TEXT, NULL | Nội dung ghi chú do khách cung cấp. |
| 10 | confirmation_token | VARCHAR(64), NULL | Token xác nhận, chống tạo ticket trùng khi retry. |
| 11 | ticket_id | VARCHAR(64), NULL | Mã ticket được tạo sau khi xác nhận; không khai báo FK. |
| 12 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo phiên. |
| 13 | updated_at | DATETIME WITH TIME ZONE | Thời điểm cập nhật phiên gần nhất. |

### 14. Bảng workflow_param (Tham số workflow)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | param_version_id | VARCHAR(64) | Khóa chính, mã phiên bản tham số. |
| 2 | version | INTEGER, UNIQUE | Số phiên bản tham số; duy nhất. |
| 3 | payload | JSON | Cấu hình tham số nghiệp vụ. |
| 4 | status | ENUM(DRAFT, ACTIVE, SUPERSEDED, ARCHIVED) | Trạng thái phiên bản. |
| 5 | created_by | VARCHAR(128) | Mã người tạo. |
| 6 | activated_at | DATETIME WITH TIME ZONE, NULL | Thời điểm kích hoạt. |
| 7 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo. |

### 15. Bảng workflow_definition (Định nghĩa workflow)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | workflow_id | VARCHAR(64) | Khóa chính, mã định nghĩa workflow. |
| 2 | category | VARCHAR(100), UNIQUE | Loại nghiệp vụ gắn với workflow; duy nhất. |
| 3 | description | TEXT, NULL | Mô tả workflow. |
| 4 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo định nghĩa. |

### 16. Bảng workflow_version (Phiên bản workflow)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | version_id | VARCHAR(64) | Khóa chính, mã phiên bản. |
| 2 | workflow_id | VARCHAR(64) | Khóa ngoại đến workflow_definition.workflow_id. |
| 3 | version | INTEGER | Số thứ tự phiên bản trong workflow. |
| 4 | status | ENUM | Trạng thái: DRAFT, INVALID, VALIDATED, DRY_RUN_DONE, AWAITING_SIGNATURES, ACTIVE, SUPERSEDED hoặc ARCHIVED. |
| 5 | compiled_artifact | JSON, NULL | Workflow đã biên dịch. |
| 6 | content_hash | VARCHAR(128), NULL | Mã băm nội dung phiên bản. |
| 7 | source_yaml | TEXT, NULL | Mã nguồn YAML của workflow. |
| 8 | authored_by | VARCHAR(128) | Mã người soạn. |
| 9 | based_on_version | VARCHAR(64), NULL | Mã phiên bản cơ sở; không khai báo self-FK. |
| 10 | param_version_id | VARCHAR(64), NULL | Khóa ngoại đến workflow_param.param_version_id. |
| 11 | dry_run_report | JSON, NULL | Kết quả chạy mô phỏng. |
| 12 | dry_run_blocking_flags | JSON, NULL | Các cảnh báo chặn kích hoạt. |
| 13 | dry_run_orange_flags | JSON, NULL | Các cảnh báo cần xem xét. |
| 14 | effective_from | DATETIME WITH TIME ZONE, NULL | Thời điểm bắt đầu hiệu lực. |
| 15 | activated_at | DATETIME WITH TIME ZONE, NULL | Thời điểm kích hoạt. |
| 16 | superseded_at | DATETIME WITH TIME ZONE, NULL | Thời điểm bị phiên bản mới thay thế. |
| 17 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo phiên bản. |

Ghi chú: Có ràng buộc duy nhất theo (workflow_id, version) và chỉ một phiên bản ACTIVE cho mỗi workflow.

### 17. Bảng workflow_change_request (Yêu cầu thay đổi workflow)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | request_id | VARCHAR(64) | Khóa chính, mã yêu cầu; mặc định sinh theo tiền tố CR-. |
| 2 | version_id | VARCHAR(64) | Khóa ngoại đến workflow_version.version_id. |
| 3 | submitted_by | VARCHAR(128) | Mã người trình duyệt. |
| 4 | submitted_at | DATETIME WITH TIME ZONE | Thời điểm trình yêu cầu. |
| 5 | summary | TEXT | Tóm tắt nội dung thay đổi. |
| 6 | natural_language_input | TEXT, NULL | Mô tả thay đổi bằng ngôn ngữ tự nhiên nếu có. |
| 7 | status | ENUM | Trạng thái: AWAITING_SIGNATURES, APPROVED, REJECTED, ACTIVATED hoặc ROLLED_BACK. |
| 8 | decided_at | DATETIME WITH TIME ZONE, NULL | Thời điểm có quyết định. |

### 18. Bảng workflow_signature (Chữ ký phê duyệt workflow)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | signature_id | VARCHAR(64) | Khóa chính, mã chữ ký; mặc định sinh theo tiền tố SIG-. |
| 2 | request_id | VARCHAR(64) | Khóa ngoại đến workflow_change_request.request_id. |
| 3 | approver_id | VARCHAR(128) | Mã người ký; không tham chiếu bảng nhân viên. |
| 4 | role | VARCHAR(64) | Vai trò của người ký. |
| 5 | note | TEXT, NULL | Ghi chú khi ký. |
| 6 | signed_at | DATETIME WITH TIME ZONE | Thời điểm ký; mỗi người ký một lần trên một yêu cầu. |

### 19. Bảng transfer_intent (Ý định chuyển tiền)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | intent_id | VARCHAR | Khóa chính, mã ý định chuyển tiền. |
| 2 | owner_id | VARCHAR | Khóa ngoại đến customer.customer_id; chủ thể chuyển tiền. |
| 3 | idempotency_key | VARCHAR(128), UNIQUE | Khóa duy nhất chống tạo lệnh chuyển tiền lặp. |
| 4 | status | ENUM(CREATED, POSTED, REJECTED) | Trạng thái xử lý ý định chuyển tiền. |
| 5 | tx_id | VARCHAR, NULL | Khóa ngoại đến transaction.tx_id sau khi giao dịch được tạo. |
| 6 | created_at | DATETIME WITH TIME ZONE | Thời điểm tạo ý định chuyển tiền. |

### 20. Bảng policy_document (Tài liệu chính sách)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | doc_id | VARCHAR | Khóa chính, mã tài liệu. |
| 2 | source_type | VARCHAR | Loại nguồn tài liệu. |
| 3 | path | VARCHAR | Đường dẫn đến tài liệu gốc. |
| 4 | title | VARCHAR | Tiêu đề tài liệu. |
| 5 | indexed_at | DATETIME, NULL | Thời điểm lập chỉ mục; model có giá trị mặc định thời điểm UTC. |
| 6 | content_hash | VARCHAR, NULL | Mã băm nội dung tài liệu. |

### 21. Bảng policy_chunk (Đoạn trích chính sách)

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | chunk_id | VARCHAR | Khóa chính, mã đoạn nội dung. |
| 2 | doc_id | VARCHAR | Mã tài liệu gốc; hiện không khai báo khóa ngoại. |
| 3 | clause_code | VARCHAR, NULL | Mã điều khoản; có chỉ mục tra cứu. |
| 4 | heading | VARCHAR | Tiêu đề/đề mục của đoạn. |
| 5 | body | TEXT | Nội dung đoạn chính sách. |
| 6 | indexed_at | DATETIME, NULL | Thời điểm đưa đoạn vào chỉ mục; mặc định UTC. |

### 22. Bảng auth_session (Phiên xác thực (bảng tương thích))

| STT | Tên cột | Kiểu dữ liệu | Mô tả |
|---|---|---|---|
| 1 | session_token | VARCHAR(1024) | Khóa chính, token phiên. |
| 2 | customer_id | VARCHAR(50) | Khóa ngoại đến customer.customer_id. |
| 3 | issued_at | DATETIME WITH TIME ZONE | Thời điểm cấp token. |
| 4 | expires_at | DATETIME WITH TIME ZONE | Thời điểm hết hạn. |
| 5 | otp_attempt_count | INTEGER | Số lần thử OTP; mặc định 0. |

Ghi chú: Model này còn được đăng ký trong metadata, nhưng luồng đăng nhập hiện tại phát hành JWT ký số và không ghi phiên vào bảng này.

## Ghi chú về phạm vi dữ liệu

Trong schema hiện tại không có bảng users lưu nhân viên. Mã người xử lý/phê duyệt và vai trò được lưu tại các cột như approver_id, actor, created_by, authored_by, submitted_by và role; định danh này chưa được khai báo khóa ngoại đến một bảng nhân viên. Bảng auth_session được giữ trong danh mục model nhưng luồng đăng nhập hiện tại dùng JWT ký số không trạng thái nên không ghi phiên đăng nhập vào bảng đó.

Các bảng refund_proposals, approval_chains và idempotency_records được khai báo bằng SQLAlchemy Core trong dịch vụ phê duyệt; các bảng còn lại trong danh mục được ánh xạ từ ORM model. Bảng policy_chunk.doc_id, ticket.workflow_version_id, conversation.ticket_id/parent_ticket_id, activity_log.ticket_id/approval_id/workflow_version_id và các proposal_id liên quan là liên kết logic, không phải khóa ngoại trong schema hiện tại.
