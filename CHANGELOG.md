# Nhật ký thay đổi

Định dạng theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/); đánh số theo [Semantic Versioning](https://semver.org).

## [Chưa phát hành]

Phạm vi v2 được duy trì trong [`docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md`](docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md).

### Thêm — v3 · R2: xương sống kênh hội thoại

- **Hai bảng `conversation` và `message`** ([`src/models/conversation.py`](src/models/conversation.py)), migration [`002_conversation_message`](alembic/versions/002_conversation_message.py). `conversation.ticket_id` **nullable và không có khóa ngoại** — thread sinh trước ticket, và có thread không bao giờ sinh ticket. `UNIQUE(ticket_id)` giữ ràng buộc mỗi ticket đúng một thread.
- **`message` append-only bằng cấu trúc, không bằng quy ước**: hai bộ lắng nghe `before_update` / `before_delete` của SQLAlchemy ném `MessageImmutableError`. Đây là chỗ chặt hơn `activity_log` của v1, nơi ràng buộc append-only chỉ nằm trong tài liệu. Transcript là bằng chứng cho R3 (ADR-009).
- **Vòng đời 3 pha `OPEN → LOCKED → ENDED`** ([`src/services/conversation_service.py`](src/services/conversation_service.py)) — nơi guardrail **G13** sống. Chặn ở tầng service: thread `LOCKED` hoặc `ENDED` nhận message của khách → `409 CONVERSATION_LOCKED` / `409 CONVERSATION_ENDED`. Bất biến I13 kiểm được bằng một assertion tầng API, không phải bằng cách chấm điểm văn bản LLM sinh.
- Chuyển pha bám `target_state`, **không bám `rule_id`** — sửa bộ quy tắc qua giao diện từ v2 không kéo theo sửa kênh hội thoại. `EXECUTION_FAILED` là **ngoại lệ duy nhất**: thuộc `SETTLED_STATES` nhưng giữ thread `LOCKED` và không đẩy message, vì nó là lỗi hệ thống lúc ghi sổ chứ không phải kết quả nghiệp vụ.
- **Hook đẩy thông báo (seam S-12)** cắm ở `TicketRepository.save_ticket` — chỗ duy nhất mọi đường đổi trạng thái ticket đều đi qua (engine, luồng phê duyệt, màn xem xét thủ công). Nội dung lấy nguyên văn từ `generate_cskh_response_node`; idempotency bảo đảm bằng `UNIQUE(conversation_id, ticket_state)` nên engine chạy lại không đẻ message trùng; owner guard kiểm `conversation.customer_id == ticket.customer_id` trước khi đẩy.
- **Hai nhánh câu chữ mới cho `EXECUTED` và `REJECTED`** trong [`response_node.py`](src/agents/nodes/response_node.py). Trước đó cả hai rơi vào nhánh mặc định, nên **khách được hoàn tiền và khách bị từ chối nhận cùng một câu** — thiếu sót của v1 do fixture đoạn hội thoại phơi ra. Hai nhánh kết quả cuối đặt trước các nhánh đọc `classification` vì trạng thái là tín hiệu mạnh hơn. `build_cskh_response` tách ra làm bản đồng bộ để hook gọi được ngoài event loop.
- **`GET /conversations/{id}` và `GET /tickets/{id}/conversation`** ([`src/api/conversations.py`](src/api/conversations.py)). Owner guard áp cho mọi đường đọc; thread của ticket `ESCALATED_FRAUD` chỉ bộ phận an ninh đọc được — **cùng quyền với ticket**, vì owner guard không đủ ở ca đó (chủ thread vẫn là khách).
- `make seed` nạp luôn 11 thread mẫu khi bật `ENABLE_DEMO_FIXTURES`, để R1 và R3 dựng giao diện trên dữ liệu thật qua API thay vì đọc tệp JSON.
- **41 test mới** phủ đủ bảng nghiệm thu của R2: `tests/test_services/test_conversation_service.py`, `tests/test_api/test_conversations_api.py`, `tests/test_integration/test_conversation_notify_seam.py`. Bộ test seam chạy qua `approve_proposal` / `execute_proposal` / `reject_proposal` thật, vì thứ dễ hỏng không phải bản thân hook mà là một nhánh đổi trạng thái nào đó không đi qua nó.

### Sửa

- **Nhật ký `conversation_notify` bị mất và mỗi lần đẩy thông báo treo 5 giây.** `log_activity` mở session riêng; gọi nó khi transaction hội thoại còn mở thì trên SQLite câu `INSERT` phải chờ hết thời gian khóa ghi rồi thất bại — mà `logging_service` nuốt lỗi có chủ đích, nên một deadlock hiện ra thành một dòng cảnh báo. Nay ghi nhật ký sau khi transaction đóng.
- Cùng lỗi này **còn tồn tại ở đường ghi sổ**: `ledger_service` gọi `log_activity` trong lúc `execute_proposal` giữ transaction ghi, nên dòng `ledger_merchant_shortfall` không bao giờ xuống được bảng và mỗi lần hoàn tiền qua nguồn ứng trước mất thêm 5 giây. **Chưa sửa** — nằm ngoài phạm vi phần việc này và đụng đường tiền.

### Tài liệu

- **Chốt phạm vi v3** — kênh hội thoại tiếp nhận khiếu nại: NLU đề xuất phân loại, RAG trích dẫn chính sách trên văn bản thật, thông báo kết quả về đúng đoạn chat. Xem [`docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md`](docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md).
- Thêm [`docs/02-nghiep-vu/03-chinh-sach-va-hoi-thoai.md`](docs/02-nghiep-vu/03-chinh-sach-va-hoi-thoai.md) — vòng đời đoạn chat ba pha và ranh giới phát ngôn của agent.
- Thêm [`docs/03-ky-thuat/03-ai-rag-va-quan-sat.md`](docs/03-ky-thuat/03-ai-rag-va-quan-sat.md) — hợp đồng NLU, nguồn văn bản chính sách, trích dẫn hai pha.
- Thêm ADR-007 (NLU chỉ đề xuất), ADR-008 (khóa hội thoại trong lúc chờ), ADR-009 (tóm tắt AI không phải bằng chứng).
- Spec build theo role đã được hợp nhất vào tài liệu sống theo chủ đề.
- **Dựng khung 16 điều khoản nội bộ** tại `data/policy_docs/` — 8 văn bản, ba thư mục con ứng ba `source_type`. Mỗi điều khoản có mã tra cứu, điều kiện áp dụng khớp `when` của bộ quy tắc đang `ACTIVE`, và câu chữ cho khách khớp `citation_customer`. 17 mục `[CẦN BỔ SUNG]` đánh dấu phần nghiệp vụ còn phải viết.
- **Sửa căn cứ pháp lý đã hết hiệu lực.** Bốn điều khoản `phap_ly` trỏ vào TT 23/2014/TT-NHNN Điều 15a (hết hiệu lực 01/07/2024) và NĐ 13/2023/NĐ-CP (hết hiệu lực 01/01/2026 — đúng ngày registry ghi là bắt đầu có hiệu lực). Căn cứ hiện hành: **TT 15/2024/TT-NHNN Điều 6** (bản hợp nhất 26/VBHN-NHNN) và **Luật 91/2025/QH15 Điều 7**. Ba mốc 60 ngày / 30 ngày làm việc / 05 ngày làm việc không đổi nên câu chữ cho khách giữ nguyên; `clause_code` cũng giữ nguyên vì `TT23-15A-SLA30` nằm trong bộ golden và corpus replay.
- Căn cứ mới còn **đúng loại hình hơn**: Điều 6 áp cho tổ chức cung ứng dịch vụ trung gian thanh toán, tức ví điện tử; TT 23/2014 vốn chỉ dành cho tài khoản thanh toán tại ngân hàng.
- Tải **7 văn bản QPPL** vào `data/policy_docs/phap_ly/` bằng `scripts/fetch_policy_docs.py`. Lấy bản `.doc` của Công báo chứ không lấy PDF: PDF trên `datafiles.chinhphu.vn` là bản scan (NĐ 52 rút được 0 ký tự) hoặc sai bảng mã TCVN3 (TT 17). **Sửa lại nhận định "văn bản QPPL đều có text layer" trong tài liệu v3 — nhận định đó sai.** OCR vẫn ngoài phạm vi, nhưng vì lý do khác: mọi văn bản dự án cần đều có bản `.doc`.
- Gắn `source_doc` + `anchor_text` cho **20/20** điều khoản; `Policy` model thêm ba trường `source_doc` / `page` / `anchor_text`. `excerpt` không lưu trong registry — đọc từ tệp nguồn lúc truy vấn.
- **Corpus đánh giá NLU**: `data/corpus/r1_nlu_corpus.json`, **126 ca** tiếng Việt gán nhãn tay, phủ 4 category, 26 ca khó đều có ghi chú vì sao khó. Dựng bằng `make corpus-nlu`, cổng CI 7 test ở `tests/test_services/test_nlu_corpus.py`.
- Thêm `make docs-policy` — sinh bảng ánh xạ `clause_code` → `source_doc` + `anchor_text`, và fail khi điều khoản chưa có văn bản, mã tra cứu trùng chỗ, hoặc câu chữ cho khách lệch registry.
- **Điền đủ 17/17 mục `[CẦN BỔ SUNG]`** trong 8 văn bản nội bộ: thời hạn và mốc leo thang cho từng bên chờ, câu chữ theo đúng điều kiện không thỏa, ranh giới cung cấp dữ liệu bên thứ ba, thẩm quyền ứng trước cho khách.
- Governance thay đổi workflow được duy trì trong [`docs/02-nghiep-vu/02-giao-dich-va-workflow.md`](docs/02-nghiep-vu/02-giao-dich-va-workflow.md): validator, mô phỏng diff và phân tách quyền duyệt/kích hoạt vẫn bắt buộc.
- **Fixture đoạn hội thoại** `data/seed_conversations.json` — 11 thread, 57 message, phủ đủ ba pha và mọi đường chuyển. Dựng bằng `make fixture-conversations`, cổng CI 9 test. Chứa ba ca dễ bỏ sót: thread chưa gắn ticket, `EXECUTION_FAILED` vẫn LOCKED, và thread khiếu nại lại mang `parent_ticket_id`.
- Fixture phơi ra một thiếu sót của v1: **`generate_cskh_response_node` chưa có câu riêng cho `EXECUTED` và `REJECTED`** — khách được hoàn tiền và khách bị từ chối hiện nhận cùng một câu.
- Ghi nhận một khoảng trống của bộ quy tắc phát hiện khi soạn SOP: chỉ nhóm *chuyển nhầm* có nhánh định tuyến sang rà soát gian lận; ba nhóm còn lại không có.
- Sửa ba chỗ tài liệu đã lệch sau lần đổi phạm vi 19/08: bảng lộ trình nạp của policy registry vẫn xếp OCR ở v2; PRD v2 còn liệt kê NLU và soạn luật bằng ngôn ngữ tự nhiên trong phạm vi v2; ADR-002 còn xếp soạn thảo có hỗ trợ ở v3.

---

## [1.0.0] — 2026-08-19

Bản v1 hoàn chỉnh: tiếp nhận khiếu nại qua form cố định, điều tra tự động 5 tool theo ma trận 18 nhánh, phê duyệt HITL 4 cấp, policy registry có hiệu lực, audit trail.

**Giới hạn đã biết của 1.0.0** — v2 xử lý:

- `activity_log` chưa có bảng SQL; nhật ký nằm trong biến bộ nhớ ở `src/services/logging_service.py` và mất khi tiến trình khởi động lại.
- `execute_proposal` chưa chuyển tiền thật: đánh dấu `EXECUTED` và sinh mã hoàn không lưu ở đâu.
- Ma trận 18 nhánh và bảng hạn mức viết cứng trong code; đổi luồng xử lý phải deploy.
- Không có đường tạo giao dịch; toàn bộ giao dịch đến từ seed.

### Thêm

- **Lịch sử khiếu nại cho khách hàng** tại `/theo-doi`: danh sách toàn bộ yêu cầu đã gửi kèm trạng thái, thay cho màn chỉ tra được bằng mã.
- **Danh sách khiếu nại toàn hệ thống cho nhân viên** tại `/nhan-vien/khieu-nai`: đã và chưa giải quyết, tìm theo mã yêu cầu, mã giao dịch, tên hoặc số điện thoại khách.
- Trang chi tiết khiếu nại phía nhân viên cho những ca **không sinh đề xuất hoàn tiền**, kèm các lối xử lý: phân loại lại, kết luận không hoàn tiền, chuyển an ninh, thực thi lại, đóng hồ sơ.
- `scripts/seed_demo.py` dựng dữ liệu demo qua chính REST API, phủ sáu nhánh nghiệp vụ của v1.

- Cổng nhân viên có đăng nhập thật: `POST /auth/staff/login` phát hành session token đã ký, `GET /auth/staff/me` trả hồ sơ và cấp thẩm quyền.
- `GET /proposals/{id}/case` trả hồ sơ quyết định đầy đủ cho màn phê duyệt: kết luận điều tra, bằng chứng, trích dẫn chính sách, phản chứng tính từ dữ liệu, chuỗi phê duyệt và vết xử lý.
- Màn **Xem xét thủ công** (S8) cho hồ sơ đã duyệt nhưng chuyển tiền thất bại — API đã có từ trước nhưng chưa có giao diện.
- Kiểm thử toàn tuyến `scripts/e2e_smoke.py`: 16 bước chạy qua HTTP trên API thật, gồm cả các ranh giới an toàn và guardrail G1.
- Kiểm tra môi trường `scripts/preflight.sh`, chạy tự động trong `make demo`.
- Frontend vào chung `docker compose`; toàn bộ sản phẩm chạy bằng `docker compose up --build -d`.
- CD: deploy giao diện lên Cloudflare Workers, deploy API lên Render kèm cổng chờ `/health`, workflow phát hành gắn tag và đẩy image lên GHCR.
- CI bổ sung: kiểm kiểu backend và frontend, cổng độ phủ 80%, job tương thích PostgreSQL, job dựng Docker, job chạy end-to-end, quét lỗ hổng dependency.
- Chế độ tối và trạng thái tải, thông báo, ranh giới lỗi, trang 404.
- Màn **Chạy thử điều tra** (S10) trong cổng nhân viên, ẩn sau cờ ở cả hai phía và luôn tắt ở môi trường thật.
- Bộ test frontend (Vitest + Testing Library): 65 test phủ câu chữ cho khách hàng, thẩm quyền phê duyệt, ghi chú bắt buộc, ánh xạ lỗi API và vòng đời phiên đăng nhập. Chạy trong CI và trong workflow phát hành.

### Sửa

- **Mọi liên kết mất tác dụng ở bản build production.** Shim `next/link` của vinext để `navigateClientSide` là `undefined` trong bundle client, bấm vào là ném `TypeError: e is not a function`. Dev chạy bình thường nên lỗi chỉ lộ sau khi build — cả Docker lẫn deploy Cloudflare đều dính. Thay bằng `AppLink` dựng thẻ `<a>` thật và điều hướng qua `useRouter().push()` (đường này hoạt động đúng ở cả hai môi trường), giữ nguyên Cmd/Ctrl-click và mở tab mới.
- **Câu chữ gửi khách lộ giá trị kỹ thuật**: nhánh mặc định của bộ sinh phản hồi in thẳng mã phân loại và tên trạng thái, ví dụ "đã được phân loại: khong_du_can_cu. Trạng thái hiện tại: NO_ACTION_NEEDED".
- **S8 chỉ hiện một trong bốn nhóm trạng thái mà bảng ánh xạ yêu cầu.** Ca ở `PENDING_HUMAN_REVIEW`, `ESCALATED_SLA`, `ESCALATED_FRAUD` không xuất hiện ở bất kỳ màn hình nhân viên nào và không có cách nào rời khỏi trạng thái đó — khách chờ vô hạn. Hàng chờ nay dựng trên ticket thay vì proposal.
- **Guardrail G1 chặn nhầm trích dẫn chính sách hợp lệ và trả 500.** Quy tắc cấm mọi chuỗi chứa "thành công", trong khi điều khoản hợp lệ nói "giao dịch đã chuyển thành công" về chính giao dịch gốc; khách không xem được yêu cầu của mình. Kiểm tra nay nhắm đúng lời khẳng định đã hoàn tiền, và thay bằng câu trung tính thay vì ném lỗi — `assert` cũ còn bị loại bỏ hoàn toàn khi chạy Python với cờ tối ưu hóa.
- **Bộ test ghi đè lên database phát triển.** `pytest` kế thừa `DATABASE_URL` từ `.env` nên mỗi lần chạy test lại xóa dữ liệu demo đang có. Test nay luôn dùng database riêng.
- **Engine không chạy lại được trên ca đã phân loại lại**: node xác thực luôn cố chuyển sang `INVESTIGATING` lần nữa và ném lỗi chuyển trạng thái không hợp lệ, khiến ca hợp lệ bị đóng.
- **Phân loại lại không được lưu xuống SQL**, nên danh sách phía nhân viên vẫn hiển thị loại và lý do cũ.
- **Ticket dựng lại sau restart thiếu ngữ cảnh xác thực**, khiến engine hiểu nhầm là xác thực thất bại khi điều tra lại.
- Lỗi của engine điều tra không để lại dấu vết nào trong log; nay được ghi kèm ngữ cảnh ticket.

- **Trạng thái nghiệp vụ không còn mất khi tiến trình khởi động lại.** Ticket được dựng lại từ bảng SQL, proposal nạp lại từ bảng persistence. Trước đây restart làm mất hồ sơ đang xử lý trong khi khách vẫn bị chặn tạo lại vì trùng ticket.
- **Persistence chặng phê duyệt chạy trên `DATABASE_URL` đang cấu hình** thay vì một file SQLite cố định cạnh source. Trên hạ tầng có filesystem tạm thời, mỗi lần restart trước đây là mất toàn bộ proposal và chuỗi phê duyệt.
- **Audit trail yêu cầu phiên giám sát.** Endpoint từng mặc định coi người gọi là admin khi không gửi header, tức ai cũng đọc được. Nay chỉ cấp L4 và bộ phận an ninh truy cập được.
- **Khách không còn đọc câu chữ mâu thuẫn sau khi hoàn tiền.** Thông điệp do chặng điều tra sinh ra bị giữ lại và hiển thị kèm trạng thái mới, khiến màn hình vừa báo "đã hoàn tiền thành công" vừa báo "đang chờ duyệt".
- Layout danh sách giao dịch không còn chồng chữ ở khổ máy tính bảng.
- Chạy `APP_ENV=production` với secret mặc định nay bị từ chối ngay lúc khởi động thay vì âm thầm dùng khóa ký công khai trong source.

### Thay đổi

- Giao diện chuyển từ một trang điều khiển bằng state sang định tuyến thật; tải lại trang và nút quay lại hoạt động đúng, đường dẫn ticket chia sẻ được.
- Bỏ khung chuyển phiên bản V1/V2/V3 và câu chữ hướng nội bộ; sản phẩm nói với người dùng thay vì với nhóm phát triển.
- Hàng chờ phê duyệt và hồ sơ quyết định dùng dữ liệu thật cho mọi trường. Trước đây hạn SLA, lịch sử luân chuyển, mức rủi ro, phản chứng và tên khách hàng đều được viết cứng trong giao diện.
- `Field(example=...)` đổi sang `examples=[...]` theo Pydantic v2: tài liệu OpenAPI đúng chuẩn và không còn cảnh báo deprecation.

### Gỡ bỏ

- Khung D1/Drizzle không dùng tới trong giao diện, cùng các dependency đi kèm.
- Các trang và module chỉ chứa dữ liệu giả không tham gia luồng thật.
- HTML tham chiếu thiết kế trong `frontend/tools/` và thư mục rỗng `frontend/app/_sites-preview/`.
