# 2.5. Biểu đồ hoạt động

Các biểu đồ được vẽ theo dạng swimlane, thể hiện luồng điều khiển giữa khách hàng, nhân viên và các bộ phận/hệ thống liên quan. Điểm bắt đầu/kết thúc, hành động, điều kiện rẽ nhánh và nhãn kết quả được trình bày theo quy ước UML hoạt động.

## 2.5.1. Biểu đồ hoạt động xác thực hệ thống

![Hình 2.10: Biểu đồ hoạt động xác thực hệ thống](../figures/hoat_dong/2.10_xac_thuc.png)

*Hình 2.10: Biểu đồ hoạt động xác thực hệ thống*

Khách hàng xác thực bằng OTP; nhân viên sử dụng mã nhân viên và passcode. Hệ thống tra cứu vai trò/cấp L1–L4 hoặc An ninh rồi cấp JWT khi thông tin hợp lệ.

## 2.5.2. Biểu đồ hoạt động gửi khiếu nại giao dịch

![Hình 2.11: Biểu đồ hoạt động gửi khiếu nại giao dịch](../figures/hoat_dong/2.11_gui_khieu_nai.png)

*Hình 2.11: Biểu đồ hoạt động gửi khiếu nại giao dịch*

Hệ thống kiểm tra dữ liệu bắt buộc, quyền sở hữu giao dịch, thời hạn 60 ngày, mã lý do và hồ sơ trùng trước khi tạo ticket.

## 2.5.3. Biểu đồ hoạt động điều tra hồ sơ

![Hình 2.12: Biểu đồ hoạt động điều tra hồ sơ khiếu nại](../figures/hoat_dong/2.12_dieu_tra.png)

*Hình 2.12: Biểu đồ hoạt động điều tra hồ sơ khiếu nại*

Hồ sơ được điều tra theo phiên bản workflow đã gắn lúc tiếp nhận; nhánh nghi gian lận được chuyển cho An ninh, các nhánh khác có thể chờ nhân viên, đối tác hoặc đưa sang phê duyệt.

## 2.5.4. Biểu đồ hoạt động phê duyệt và hoàn tiền

![Hình 2.13: Biểu đồ hoạt động phê duyệt và hoàn tiền](../figures/hoat_dong/2.13_phe_duyet_hoan_tien.png)

*Hình 2.13: Biểu đồ hoạt động phê duyệt và hoàn tiền*

Nhân viên L1–L4 xử lý và phê duyệt theo thẩm quyền. Khi đủ phê duyệt, hệ thống thực thi hoàn tiền, ghi sổ cái và cập nhật trạng thái hoặc ghi nhận lỗi thực thi.

## 2.5.5. Biểu đồ hoạt động khiếu nại lại quyết định

![Hình 2.14: Biểu đồ hoạt động khiếu nại lại quyết định](../figures/hoat_dong/2.14_khieu_nai_lai.png)

*Hình 2.14: Biểu đồ hoạt động khiếu nại lại quyết định*

Chỉ ticket bị từ chối và chưa dùng lượt khiếu nại lại mới được gửi lại. Hệ thống tạo đề xuất mới, nâng cấp xử lý tối đa đến L4 và đưa vào hàng chờ phê duyệt.

## 2.5.6. Biểu đồ hoạt động tiếp nhận qua hội thoại

![Hình 2.15: Biểu đồ hoạt động tiếp nhận khiếu nại qua hội thoại](../figures/hoat_dong/2.15_tiep_nhan_hoi_thoai.png)

*Hình 2.15: Biểu đồ hoạt động tiếp nhận khiếu nại qua hội thoại*

Hội thoại thu thập dữ liệu theo từng lượt; sau khi khách hàng xác nhận, token chống gửi trùng được kiểm tra, ticket được tạo và gắn vào thread.

## 2.5.7. Biểu đồ hoạt động quản lý phiên bản workflow

![Hình 2.16: Biểu đồ hoạt động quản lý phiên bản workflow](../figures/hoat_dong/2.16_quan_ly_workflow.png)

*Hình 2.16: Biểu đồ hoạt động quản lý phiên bản workflow*

Bản nháp workflow được kiểm tra và mô phỏng, trình ký, sau đó cấp L4 kích hoạt khi đạt điều kiện. Ticket cũ tiếp tục dùng phiên bản được gắn khi tiếp nhận.
