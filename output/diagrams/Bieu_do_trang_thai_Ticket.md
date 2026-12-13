# 2.8. Thiết kế trạng thái và kiến trúc triển khai

## 2.8.1. Biểu đồ trạng thái cho thực thể Ticket

Thực thể Ticket lưu vòng đời xử lý khiếu nại trong hệ thống. Ticket được khởi tạo ở trạng thái `NEW`, sau đó xác minh danh tính và chuyển sang điều tra. Tùy kết quả, hồ sơ có thể chờ nhân viên, đối tác hoặc đơn vị bán; được chuyển bộ phận An ninh khi phát hiện dấu hiệu gian lận; hoặc lập đề xuất để phê duyệt. Khi đề xuất được duyệt, hệ thống thực thi hoàn tiền và ghi nhận kết quả. `CLOSED` là trạng thái kết thúc; ticket bị từ chối có thể quay lại `PENDING_APPROVAL` khi khách hàng gửi khiếu nại lại theo giới hạn của hệ thống.

![Biểu đồ trạng thái vòng đời Ticket khiếu nại](../figures/bieu_do_trang_thai_ticket_khieu_nai.png)

*Hình 2.17: Biểu đồ trạng thái cho thực thể Ticket khiếu nại*

Các mũi tên thể hiện những chuyển trạng thái hợp lệ được khai báo trong state machine. Những trạng thái chuyển cấp như `ESCALATED_TIER`, `ESCALATED_SLA` và `ESCALATED_FRAUD` tách riêng để phân biệt việc cần cấp duyệt cao hơn, xử lý quá SLA và thẩm định an ninh. `EXECUTION_FAILED` cho phép thử thực hiện lại hoặc đóng hồ sơ nếu không thể khắc phục.
