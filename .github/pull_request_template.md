## Seam bị ảnh hưởng

- [ ] S1 R1 → R2: ticket đã xác thực
- [ ] S2 R2 → R3: tool dữ liệu giao dịch
- [ ] S3 R2/R3 → R4: proposal + HITL
- [ ] S4 R4 → hệ thống thực thi
- [ ] S5 chính sách → engine/audit
- [ ] S6 trạng thái → giao diện khách hàng
- [ ] Không thay đổi seam

## Bằng chứng kiểm thử

- [ ] Backend: `make check`
- [ ] Frontend: `cd frontend && npm run lint && npm run build`
- [ ] Luồng upstream thật đã được chạy; không dựa vào `TCK-DEMO-*`
- [ ] Không có hành động tài chính nào bỏ qua HITL

## Review chéo bắt buộc

- Role thực hiện: `role__`
- Role ở đầu kia của seam: `role__`
- Reviewer đầu kia đã duyệt: @________
- Link/log E2E hoặc ảnh bằng chứng: ________

Không merge khi thiếu reviewer ở đầu kia của seam hoặc CI chưa xanh.
