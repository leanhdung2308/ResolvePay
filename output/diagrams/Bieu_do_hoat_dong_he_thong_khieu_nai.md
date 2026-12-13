# 2.5. Biểu đồ hoạt động

Các biểu đồ dưới đây mô tả những luồng nghiệp vụ trọng tâm của hệ thống tiếp nhận và xử lý khiếu nại giao dịch ví điện tử. Biểu đồ xác thực được tách theo hai loại người dùng vì khách hàng xác thực bằng OTP, còn nhân viên đăng nhập bằng passcode và được gán cấp L1–L4 hoặc vai trò An ninh. Các nhánh thể hiện điều kiện kiểm tra và kết quả xử lý tương ứng trong hệ thống.

## 2.5.1. Biểu đồ hoạt động xác thực hệ thống

**Hình 2.10: Biểu đồ hoạt động xác thực hệ thống**

```mermaid
flowchart LR
  subgraph KH[Khách hàng]
    A((Bắt đầu)) --> B[Nhập số điện thoại và OTP]
  end
  subgraph NV[Nhân viên]
    C[Nhập mã nhân viên và passcode]
  end
  subgraph HT[Hệ thống]
    D{Loại người dùng?}
    E{OTP hợp lệ và chưa bị khóa?}
    F{Passcode hợp lệ?}
    G[Tạo phiên JWT khách hàng]
    H[Tra cứu hồ sơ và cấp vai trò, cấp L1–L4/An ninh]
    I[Tạo phiên JWT nhân viên]
    J[Trả lỗi xác thực / khóa tạm khi vượt số lần thử]
    K((Kết thúc))
  end
  B --> D
  C --> D
  D -->|Khách hàng| E
  D -->|Nhân viên| F
  E -->|Có| G --> K
  E -->|Không| J --> K
  F -->|Có| H --> I --> K
  F -->|Không| J
```

Biểu đồ mô tả hai đường xác thực riêng. Khách hàng gửi OTP để hệ thống kiểm tra và cấp phiên đăng nhập; nhân viên cung cấp mã nhân viên cùng passcode, sau đó hệ thống kiểm tra hồ sơ và gán vai trò/cấp xử lý. Khi thông tin sai hoặc OTP bị khóa do thử nhiều lần, hệ thống trả lỗi và không cấp phiên. Hệ thống hiện không có luồng đổi mật khẩu trong nghiệp vụ này.

## 2.5.2. Biểu đồ hoạt động gửi khiếu nại giao dịch

**Hình 2.11: Biểu đồ hoạt động gửi khiếu nại**

```mermaid
flowchart LR
  subgraph KH[Khách hàng]
    A((Bắt đầu)) --> B[Chọn giao dịch và loại khiếu nại]
    B --> C[Nhập lý do và thông tin bổ sung]
  end
  subgraph HT[Hệ thống]
    D[Kiểm tra phiên đăng nhập và dữ liệu bắt buộc]
    E{Giao dịch thuộc khách hàng?}
    F{Giao dịch trong thời hạn 60 ngày?}
    G{Đã có khiếu nại đang mở trùng giao dịch/loại?}
    H{Mã lý do phù hợp danh mục?}
    I[Tạo hồ sơ khiếu nại, gắn giao dịch và phiên bản workflow]
    J{Cần nhân viên xem xét ngay?}
    K[Đặt trạng thái PENDING_HUMAN_REVIEW]
    L[Đặt trạng thái NEW, sẵn sàng điều tra]
    X[Thông báo lỗi phù hợp, không tạo hồ sơ]
    Z((Kết thúc))
  end
  C --> D --> E
  E -->|Không| X --> Z
  E -->|Có| F
  F -->|Không| X
  F -->|Có| G
  G -->|Có| X
  G -->|Không| H
  H -->|Không| X
  H -->|Có| I --> J
  J -->|Có| K --> Z
  J -->|Không| L --> Z
```

Trước khi tạo hồ sơ, hệ thống kiểm tra quyền sở hữu giao dịch, thời hạn khiếu nại 60 ngày, dữ liệu bắt buộc, mã lý do và hồ sơ trùng đang xử lý. Nếu hợp lệ, hệ thống tạo ticket, lưu phiên bản workflow đang áp dụng tại thời điểm tiếp nhận và khởi tạo trạng thái phù hợp. Một số trường hợp cần xử lý thủ công được chuyển thẳng sang `PENDING_HUMAN_REVIEW`; các hồ sơ còn lại bắt đầu ở `NEW`.

## 2.5.3. Biểu đồ hoạt động điều tra và phân loại khiếu nại

**Hình 2.12: Biểu đồ hoạt động điều tra hồ sơ khiếu nại**

```mermaid
flowchart LR
  subgraph KH[Khách hàng]
    A((Bắt đầu)) --> B[Gửi yêu cầu bắt đầu xử lý hồ sơ]
  end
  subgraph HT[Hệ thống và bộ máy điều tra]
    C[Kiểm tra chủ sở hữu và trạng thái NEW]
    D[Chuyển VERIFYING_IDENTITY rồi INVESTIGATING]
    E[Đọc dữ liệu giao dịch, bằng chứng và phiên bản workflow đã đóng băng]
    F[Đối chiếu quy tắc, chính sách và dấu hiệu rủi ro]
    G{Kết quả điều tra}
    H[Phân loại và lập đề xuất xử lý/hoàn tiền]
    I[Đặt PENDING_HUMAN_REVIEW]
    J[Đặt ESCALATED_FRAUD]
    K[Đặt AWAITING_PARTNER hoặc AWAITING_MERCHANT]
    L[Đặt NO_ACTION_NEEDED hoặc CLOSED]
  end
  subgraph NV[Nhân viên / An ninh]
    M[Nhân viên xem xét thủ công]
    N[An ninh thẩm định hồ sơ nghi gian lận]
    O[Nhân viên cập nhật kết quả hoặc chuyển cấp phù hợp]
  end
  B --> C --> D --> E --> F --> G
  G -->|Đủ căn cứ, cần phê duyệt| H
  G -->|Thiếu dữ liệu hoặc ngoại lệ| I --> M --> O
  G -->|Có dấu hiệu gian lận| J --> N --> O
  G -->|Chờ đối tác hoặc đơn vị chấp nhận| K
  G -->|Không cần hành động thêm| L
```

Sau khi được kích hoạt, hồ sơ đi qua bước xác minh và điều tra theo workflow đã gắn lúc tạo ticket. Kết quả có thể hình thành đề xuất để trình phê duyệt, chuyển nhân viên xem xét thủ công, chờ phản hồi đối tác/đơn vị chấp nhận hoặc kết thúc khi không cần hành động. Hồ sơ có dấu hiệu gian lận được chuyển sang trạng thái `ESCALATED_FRAUD` và giới hạn quyền xem cho vai trò An ninh.

## 2.5.4. Biểu đồ hoạt động phê duyệt và thực hiện hoàn tiền

**Hình 2.13: Biểu đồ hoạt động phê duyệt đề xuất hoàn tiền**

```mermaid
flowchart LR
  subgraph NV[Nhân viên các cấp L1–L4]
    A((Bắt đầu)) --> B[Mở hàng chờ và xem hồ sơ, bằng chứng, mức đề xuất]
    B --> C[Thực hiện quyết định theo quyền của cấp hiện tại]
  end
  subgraph HT[Hệ thống]
    D[Kiểm tra phiên nhân viên, cấp duyệt, trạng thái và hạn mức]
    E{Quyết định?}
    F{Đủ cấp phê duyệt cuối?}
    G[Lưu chữ ký/ý kiến và chuyển cấp cao hơn]
    H[Đánh dấu REJECTED, lưu lý do]
    I[Yêu cầu bổ sung thông tin hoặc điều chỉnh số tiền]
    J[Đánh dấu APPROVED và xếp hàng thực thi]
    K[Thực thi hoàn tiền theo khóa idempotency]
    L{Ghi sổ và cập nhật giao dịch thành công?}
    M[Ghi LedgerEntry, cập nhật EXECUTED]
    N[Ghi nhận EXECUTION_FAILED hoặc trả về xử lý]
    Z((Kết thúc))
  end
  C --> D --> E
  E -->|Từ chối| H --> Z
  E -->|Yêu cầu bổ sung / sửa số tiền| I --> Z
  E -->|Phê duyệt| F
  F -->|Chưa đủ cấp theo yêu cầu| G --> B
  F -->|Đã đủ| J --> K --> L
  L -->|Có| M --> Z
  L -->|Không| N --> Z
```

Nhân viên vừa xử lý vừa phê duyệt trong phạm vi quyền của cấp L1–L4; hệ thống không tách thành hai loại tài khoản riêng. Hệ thống kiểm tra danh tính, cấp duyệt, trạng thái đề xuất và quy tắc hạn mức trước khi ghi nhận quyết định. Đề xuất có thể bị từ chối, yêu cầu bổ sung/điều chỉnh hoặc được phê duyệt. Khi đủ phê duyệt, hệ thống thực hiện hoàn tiền với khóa idempotency; kết quả thành công được ghi vào sổ cái và chuyển trạng thái hồ sơ sang `EXECUTED`, nếu lỗi thì ghi nhận nhánh thất bại để xử lý tiếp.

## 2.5.5. Biểu đồ hoạt động khiếu nại lại quyết định bị từ chối

**Hình 2.14: Biểu đồ hoạt động khiếu nại lại quyết định**

```mermaid
flowchart LR
  subgraph KH[Khách hàng]
    A((Bắt đầu)) --> B[Yêu cầu khiếu nại lại hồ sơ]
  end
  subgraph HT[Hệ thống]
    C[Kiểm tra đăng nhập và quyền sở hữu ticket]
    D{Ticket đang ở trạng thái REJECTED?}
    E{Đã khiếu nại lại lần nào chưa?}
    F[Tạo đề xuất mới và liên kết đề xuất cũ]
    G[Tăng cấp xử lý đề xuất trong giới hạn L1–L4]
    H[Tăng appeal_count và chuyển PENDING_APPROVAL]
    X[Từ chối yêu cầu và trả mã lỗi phù hợp]
    Z((Kết thúc))
  end
  subgraph NV[Nhân viên]
    I[Đưa đề xuất mới vào hàng chờ phê duyệt]
  end
  B --> C --> D
  D -->|Không| X --> Z
  D -->|Có| E
  E -->|Đã dùng lượt| X
  E -->|Chưa| F --> G --> H --> I --> Z
```

Khách hàng chỉ có thể gửi yêu cầu khi hồ sơ đang ở trạng thái `REJECTED` và chưa sử dụng lượt khiếu nại lại. Hệ thống tạo đề xuất mới, ghi nhận liên kết với đề xuất cũ, nâng cấp xử lý lên một cấp (không vượt L4), tăng bộ đếm khiếu nại lại và chuyển hồ sơ về `PENDING_APPROVAL`.

## 2.5.6. Biểu đồ hoạt động tiếp nhận khiếu nại qua hội thoại

**Hình 2.15: Biểu đồ hoạt động tiếp nhận qua hội thoại**

```mermaid
flowchart LR
  subgraph KH[Khách hàng]
    A((Bắt đầu)) --> B[Mở hội thoại và cung cấp nội dung theo từng lượt]
    B --> C[Trả lời câu hỏi / bổ sung thông tin]
    C --> D[Xem lại và xác nhận nội dung gửi]
  end
  subgraph HT[Hệ thống]
    E[Kiểm tra người dùng là khách hàng và quyền sở hữu hội thoại]
    F[Thu thập trường dữ liệu, phân loại và kiểm tra thông tin còn thiếu]
    G{Thông tin đã đủ để xác nhận?}
    H[Yêu cầu bổ sung trường còn thiếu]
    I[Kiểm tra confirmation_token để chống tạo trùng]
    J[Tạo ticket, gắn vào hội thoại, khóa hội thoại]
    K{Ticket ở trạng thái NEW?}
    L[Kích hoạt điều tra nền]
    M[Giữ hồ sơ ở hàng chờ xem xét thủ công]
    Z((Kết thúc))
  end
  B --> E --> F --> G
  G -->|Chưa| H --> C
  G -->|Đủ| D --> I --> J --> K
  K -->|Có| L --> Z
  K -->|Không| M --> Z
```

Kênh hội thoại thu thập dữ liệu theo từng lượt và chỉ tạo ticket sau khi khách hàng xác nhận. Token xác nhận giúp thao tác gửi lại hoặc tải lại trang không tạo hồ sơ trùng. Ticket được gắn vào hội thoại, hội thoại bị khóa sau khi gửi; nếu ticket ở trạng thái `NEW`, hệ thống kích hoạt điều tra nền, còn hồ sơ cần xem xét thủ công được giữ trong hàng chờ nhân viên.

## 2.5.7. Biểu đồ hoạt động cập nhật và kích hoạt workflow

**Hình 2.16: Biểu đồ hoạt động quản lý phiên bản workflow**

```mermaid
flowchart LR
  subgraph NV[Nhân viên được phân quyền]
    A((Bắt đầu)) --> B[Tạo bản nháp hoặc chỉnh sửa luật xử lý]
    B --> C[Kiểm tra cấu trúc và mô phỏng trên dữ liệu thử]
    C --> D[Trình yêu cầu thay đổi]
  end
  subgraph HT[Hệ thống]
    E{Hợp lệ và mô phỏng đạt yêu cầu?}
    F[Trả lỗi / cảnh báo để chỉnh sửa]
    G[Lưu Change Request và chuyển chờ chữ ký]
    H{Đủ chữ ký hợp lệ?}
    I[Chờ bổ sung chữ ký hoặc ghi nhận từ chối]
    J{Người kích hoạt có quyền L4?}
    K[Đặt phiên bản ACTIVE và ghi thời điểm hiệu lực]
    L[Giữ nguyên workflow đang hoạt động]
    Z((Kết thúc))
  end
  subgraph PD[Người ký / quản lý L4]
    M[Xem xét và ký duyệt yêu cầu]
    N[Kích hoạt phiên bản đã đủ chữ ký]
  end
  D --> E
  E -->|Không| F --> B
  E -->|Có| G --> M --> H
  H -->|Chưa đủ / bị từ chối| I --> Z
  H -->|Đủ| N --> J
  J -->|Không| L --> Z
  J -->|Có| K --> Z
```

Workflow mới được tạo hoặc chỉnh sửa ở dạng bản nháp, sau đó phải qua kiểm tra và mô phỏng trước khi trình duyệt. Hệ thống lưu yêu cầu thay đổi và các chữ ký; chỉ phiên bản đáp ứng điều kiện phê duyệt mới được kích hoạt. Quyền kích hoạt được kiểm tra riêng, hiện thuộc cấp L4. Mỗi ticket đã tiếp nhận tiếp tục sử dụng phiên bản workflow đã được gắn tại thời điểm tạo hồ sơ.
