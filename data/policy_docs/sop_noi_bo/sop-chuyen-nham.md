# QUY TRÌNH NỘI BỘ — KHIẾU NẠI CHUYỂN NHẦM NGƯỜI NHẬN

| | |
|---|---|
| **Số hiệu** | SOP-CN/2026 |
| **Phiên bản** | 1.1 |
| **Ngày ban hành** | 12/12/2026 |
| **Bộ phận ban hành** | Khối Vận hành — Dịch vụ Ví điện tử (đề tài FIN-05, nhóm T240) |
| **Phạm vi áp dụng** | Khiếu nại chuyển nhầm, giao dịch thành công và chưa phát hiện dấu hiệu gian lận |
| **Điều khoản** | `SOP-CN-RETURN-REQUEST` |

> Tài liệu nội bộ của một đề tài học tập, không phải quy trình của tổ chức có thật và không có hiệu lực pháp lý.

## Điều 1. Nguyên tắc xử lý

Ví không tự ý ghi nợ hoặc thu hồi tiền từ tài khoản người nhận chỉ dựa trên lời khai của người gửi. Hệ thống có thể chuyển một đề nghị hoàn trả tự nguyện tới đúng người nhận qua hộp thư đã xác thực trong ứng dụng. Người nhận được xem số tiền, thời hạn và tự quyết định chấp thuận hoặc từ chối.

Không tiết lộ cho người gửi thông tin định danh của người nhận. Nội dung đề nghị chỉ hiển thị mã giao dịch, thời điểm và số tiền cần xem xét. Việc gửi đề nghị không đồng nghĩa với việc tiền đã được hoàn trả.

## Điều 2. Điều kiện gửi đề nghị

Chỉ tạo đề nghị khi giao dịch được xác nhận thành công, tiền đã được ghi nợ, có ví người nhận nội bộ xác định được, người khiếu nại là chủ giao dịch và không có dấu hiệu gian lận. Ca nghi gian lận chuyển theo quy trình an ninh; giao dịch không xác định được người nhận được chuyển cho chuyên viên.

## Điều 3. Trình tự xử lý

1. Hệ thống xác minh giao dịch, chủ sở hữu và dấu hiệu rủi ro.
2. Nếu đủ điều kiện, hệ thống tạo yêu cầu hoàn trả tự nguyện, thông báo trong ứng dụng của người nhận và đặt thời hạn phản hồi 7 ngày.
3. Nếu người nhận chấp thuận, hệ thống hiển thị rõ số tiền và yêu cầu xác nhận chủ động. Sau xác nhận, hệ thống tạo giao dịch đối ứng riêng, ghi nợ ví người nhận và ghi có ví người gửi trong cùng giao dịch cơ sở dữ liệu; mã giao dịch đối ứng được lưu để tra cứu.
4. Nếu người nhận từ chối hoặc không phản hồi hết hạn, không phát sinh bút toán. Hồ sơ được chuyển sang hàng chờ chuyên viên xem xét, liên hệ theo quy trình nghiệp vụ và quy định áp dụng.
5. Nếu người nhận không đủ số dư, tài khoản bị khóa, giao dịch gốc thay đổi hoặc không thể xác minh thông tin, hệ thống không thực hiện ghi nợ và chuyển hồ sơ cho chuyên viên.

## Điều 3 (quy trình cũ, hết hiệu lực từ 12/12/2026). Giao dịch hợp lệ

**Mã tra cứu:** `SOP-TRUNGGIAN-KHONGTHUHOI` · **Thời gian áp dụng:** 01/01/2026–11/12/2026.

Theo phiên bản quy trình trước, ví không gửi đề nghị tới người nhận; khách hàng được hướng dẫn tự liên hệ. Mã này chỉ được giữ để tra cứu các hồ sơ đã xử lý trong thời gian hiệu lực, không áp dụng cho hồ sơ mới.

## Điều 4. Thông báo cho khách hàng

Khi chờ phản hồi:

> Chúng tôi đã gửi đề nghị hoàn trả tự nguyện tới ví người nhận. Ví không tự động trừ tiền. Nếu người nhận từ chối hoặc không phản hồi trong thời hạn, hồ sơ sẽ được chuyển cho chuyên viên xem xét.

Khi người nhận chấp thuận:

> Người nhận đã chủ động hoàn trả qua một giao dịch đối ứng. Quý khách có thể tra cứu giao dịch này trong chi tiết hồ sơ và lịch sử ví.

Khi người nhận từ chối hoặc hết hạn phản hồi:

> Đề nghị hoàn trả tự nguyện chưa được chấp thuận. Hồ sơ đã được chuyển cho chuyên viên xem xét bước tiếp theo; ví không tự động trừ tiền từ tài khoản người nhận.

## Điều 5. Ghi nhận và kiểm soát

Hệ thống lưu mã yêu cầu, giao dịch gốc, người gửi và người nhận nội bộ, thời điểm gửi, hạn phản hồi, lựa chọn của người nhận, mã giao dịch đối ứng (nếu có) và lịch sử chuyển trạng thái. Chỉ người nhận đã xác thực mới xem và phản hồi yêu cầu của mình. Mọi thao tác tài chính phải do người nhận xác nhận rõ ràng và được ghi sổ nguyên tử; không tạo hoàn tiền tự động từ phía ví.
