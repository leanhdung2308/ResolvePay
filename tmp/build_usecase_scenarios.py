from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r"D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main")
OUT = ROOT / "output" / "docx" / "Kich_ban_chi_tiet_cac_Use_Case_VinaPay.docx"
OUT.parent.mkdir(parents=True, exist_ok=True)

groups = [
    ("2.3.1. Nhóm Use Case xác thực hệ thống", [
        ("UC-01", "Đăng nhập khách hàng bằng OTP", "Khách hàng (CUSTOMER)",
         "Khách hàng xác thực số điện thoại để bắt đầu phiên sử dụng các chức năng dành cho khách hàng.",
         "Khách hàng truy cập màn hình xác thực và có số điện thoại để sử dụng.",
         ["Khách hàng nhập số điện thoại và mã OTP.", "Giao diện gửi thông tin xác thực đến backend.", "Backend kiểm tra trạng thái khóa, đối chiếu OTP và xác định hồ sơ khách hàng theo cấu hình demo.", "Nếu hợp lệ, hệ thống phát hành session token có chữ ký, thời hạn 15 phút, rồi trả hồ sơ khách hàng cho giao diện."],
         "Nếu nhập sai OTP, hệ thống tăng số lần thử và trả lỗi để khách hàng nhập lại. Sau 5 lần thử trong cửa sổ 10 phút, số điện thoại bị khóa xác thực trong 30 phút.",
         "Phiên khách hàng được lưu ở giao diện và có thể dùng cho các yêu cầu tiếp theo cho đến khi hết hạn hoặc người dùng đăng xuất.",
         "OTP sai, hết hạn phiên khóa, token không hợp lệ hoặc lỗi khi cấp phiên. Môi trường trình diễn dùng OTP giả lập; việc gửi OTP thực tế cần tích hợp dịch vụ riêng."),
        ("UC-02", "Đăng nhập cổng nhân viên", "Nhân viên L1–L4 hoặc nhân viên an ninh", "Nhân viên xác thực để truy cập hàng chờ, hồ sơ và các thao tác phù hợp với vai trò.",
         "Nhân viên có mã tài khoản nằm trong danh sách được hệ thống cấu hình; cổng nhân viên đang hoạt động.",
         ["Nhân viên mở trang đăng nhập cổng nhân viên.", "Nhân viên nhập mã nhân viên và passcode.", "Backend kiểm tra passcode cấu hình và tìm hồ sơ nhân viên theo mã.", "Hệ thống nạp vai trò, cấp thẩm quyền và phát hành session token nhân viên có chữ ký, thời hạn 8 giờ."],
         "Nếu passcode sai hoặc mã nhân viên không tồn tại, hệ thống từ chối đăng nhập và hiển thị lỗi tương ứng. Vai trò security_officer được nạp như một vai trò riêng có ánh xạ thẩm quyền L4.",
         "Nhân viên được chuyển vào cổng nghiệp vụ; các API tiếp theo tiếp tục kiểm tra token và quyền của vai trò.",
         "Thiếu thông tin đăng nhập, passcode sai, mã nhân viên không hợp lệ, phiên phát hành lỗi hoặc backend không sẵn sàng."),
        ("UC-03", "Đăng xuất và kết thúc phiên trên giao diện", "Khách hàng, nhân viên L1–L4, nhân viên an ninh", "Người dùng kết thúc phiên trên thiết bị hiện tại để giao diện không tiếp tục gửi token đã lưu.",
         "Người dùng đang có session được lưu tại trình duyệt.",
         ["Người dùng chọn chức năng Đăng xuất.", "Giao diện xóa session token và hồ sơ phiên khỏi sessionStorage.", "Giao diện chuyển về màn hình đăng nhập tương ứng."],
         "Nếu người dùng đóng tab hoặc phiên hết hạn, lần gọi API sau yêu cầu đăng nhập lại. Hệ thống hiện kết thúc phiên ở phía giao diện, không có endpoint thu hồi token riêng.",
         "Token không còn được giao diện gửi trong các yêu cầu tiếp theo; phiên phía máy chủ tự hết hiệu lực theo thời hạn token.",
         "Không xóa được dữ liệu phiên do lỗi trình duyệt; khi token hết hạn, backend trả lỗi xác thực và giao diện yêu cầu đăng nhập lại."),
        ("UC-04", "Truy cập chức năng được bảo vệ", "Khách hàng hoặc nhân viên đã đăng nhập", "Hệ thống xác minh danh tính và quyền trước khi trả dữ liệu hoặc thực hiện nghiệp vụ.",
         "Người dùng gửi yêu cầu kèm session token.",
         ["Backend nhận yêu cầu và đọc token trong header xác thực.", "Backend kiểm tra chữ ký, thời hạn và danh tính trong token.", "Backend kiểm tra quyền theo vai trò; với dữ liệu khách hàng, kiểm tra quan hệ sở hữu hồ sơ hoặc giao dịch.", "Nếu các điều kiện hợp lệ, hệ thống thực hiện yêu cầu và trả dữ liệu trong phạm vi được phép."],
         "Nhân viên cấp cao có thể xem hàng chờ ở cấp thấp hơn theo quy tắc phân quyền. Vai trò an ninh có quyền xem hồ sơ gian lận và audit theo phạm vi riêng.",
         "Dữ liệu chỉ được trả sau khi xác thực và kiểm tra quyền thành công.",
         "Token thiếu, sai chữ ký, hết hạn; người dùng truy cập hồ sơ không thuộc quyền; vai trò không đủ thẩm quyền."),
    ]),
    ("2.3.2. Nhóm Use Case tiếp nhận khiếu nại và trợ lý khách hàng", [
        ("UC-05", "Gửi khiếu nại qua biểu mẫu", "Khách hàng (CUSTOMER)", "Khách hàng tạo hồ sơ khiếu nại gắn với giao dịch của chính mình.",
         "Khách hàng đã xác thực; giao dịch tồn tại và thuộc khách hàng; giao dịch nằm trong cửa sổ khiếu nại 60 ngày.",
         ["Khách hàng chọn giao dịch từ danh sách của mình.", "Khách hàng chọn nhóm vấn đề, mã lý do và nhập thông tin được yêu cầu như loại merchant, tình trạng cung cấp dịch vụ và mô tả.", "Backend kiểm tra danh mục lý do, trường bắt buộc, chủ sở hữu giao dịch, thời hạn 60 ngày và hồ sơ trùng đang mở.", "Hệ thống tạo ticket, lưu dữ liệu biểu mẫu và ghim phiên bản workflow đang hoạt động tại thời điểm tiếp nhận.", "Nếu là other_problem hoặc lý do cần xem xét thủ công, ticket vào PENDING_HUMAN_REVIEW; các hồ sơ khác bắt đầu ở NEW để chờ dispatch điều tra."],
         "Khách hàng có thể sửa thông tin biểu mẫu trước khi gửi. Sau khi tạo ticket thành công, hệ thống trả mã ticket để theo dõi.",
         "Ticket được lưu cùng giao dịch, chủ sở hữu, category, reason_code, dữ liệu biểu mẫu và workflow_version_id.",
         "Giao dịch không thuộc khách hàng, quá 60 ngày, thiếu trường bắt buộc, mã lý do không hợp lệ, ticket trùng đang mở hoặc lỗi lưu dữ liệu."),
        ("UC-06", "Nhận gợi ý phân loại khiếu nại bằng AI", "Khách hàng (CUSTOMER)", "Trợ lý phân tích mô tả để đề xuất nhóm khiếu nại và lý do; khách hàng vẫn xác nhận trước khi gửi biểu mẫu.",
         "Khách hàng đã đăng nhập và nhập mô tả vấn đề trong giới hạn độ dài được hệ thống chấp nhận.",
         ["Khách hàng nhập mô tả sự cố và yêu cầu trợ lý phân loại.", "Backend xác thực khách hàng trước khi chuyển nội dung đến dịch vụ phân loại.", "Dịch vụ trả category, reason_code, confidence, evidence, mode và thông điệp xác nhận.", "Giao diện hiển thị kết quả để khách hàng xem lại, chỉnh sửa hoặc xác nhận rồi tiếp tục biểu mẫu khiếu nại."],
         "Nếu độ tin cậy thấp, nội dung không đủ rõ, đầu ra sai cấu trúc hoặc nhà cung cấp AI không sẵn sàng, hệ thống yêu cầu khách hàng chọn danh mục thủ công hoặc tiếp tục qua luồng hỗ trợ phù hợp. AI không tự chọn giao dịch và không tự tạo ticket.",
         "Khách hàng có gợi ý phân loại để hoàn thiện biểu mẫu; ticket chỉ được tạo sau bước gửi biểu mẫu hợp lệ.",
         "Chưa xác thực, mô tả rỗng/quá dài, dịch vụ AI lỗi hoặc trả category/reason_code ngoài danh mục."),
        ("UC-07", "Tra cứu và hỏi đáp chính sách", "Khách hàng (CUSTOMER)", "Khách hàng hỏi về điều kiện hoặc quy trình xử lý và nhận câu trả lời dựa trên nội dung chính sách tìm được.",
         "Khách hàng đã đăng nhập; câu hỏi có nội dung và không vượt giới hạn đầu vào.",
         ["Khách hàng nhập câu hỏi về chính sách.", "Backend xác thực phiên và giới hạn ngữ cảnh hội thoại được gửi kèm.", "Dịch vụ tra cứu tìm điều khoản hoặc đoạn tài liệu liên quan.", "Trợ lý tạo câu trả lời dựa trên kết quả truy xuất và trả nguồn/trích dẫn khi có căn cứ.", "Giao diện hiển thị câu trả lời cùng thông tin nguồn để khách hàng đối chiếu."],
         "Nếu câu hỏi ngoài phạm vi hoặc không tìm thấy căn cứ phù hợp, hệ thống trả lời rằng chưa đủ thông tin để kết luận hoặc hướng khách hàng đến nhân viên.",
         "Câu hỏi được trả lời bằng nội dung có thể truy nguyên tới nguồn tra cứu; việc hỏi đáp không tự tạo ticket.",
         "Phiên không hợp lệ, câu hỏi rỗng/quá dài, lỗi truy xuất hoặc không có bằng chứng phù hợp để trả lời."),
    ]),
    ("2.3.3. Nhóm Use Case theo dõi hồ sơ và hội thoại", [
        ("UC-08", "Theo dõi hồ sơ khiếu nại", "Khách hàng (CUSTOMER)", "Khách hàng xem trạng thái, thông tin được phép hiển thị và tiến trình của ticket.",
         "Khách hàng đăng nhập và có mã ticket cần tra cứu.",
         ["Khách hàng mở danh sách hồ sơ hoặc nhập mã ticket.", "Backend xác thực token và nạp ticket.", "Backend so sánh chủ sở hữu ticket với danh tính khách hàng trong token.", "Hệ thống dựng nhãn trạng thái, thông điệp hiện tại, timeline được phép hiển thị và thông tin đề xuất phù hợp.", "Giao diện trình bày tiến trình và thời điểm cập nhật."],
         "Khách hàng có thể làm mới trang để lấy trạng thái mới nhất. Nếu hồ sơ chưa có hội thoại gắn kèm, thông tin ticket vẫn được hiển thị bình thường.",
         "Khách hàng xem được tiến trình của hồ sơ thuộc mình; dữ liệu nội bộ không thuộc quyền không được trả về.",
         "Ticket không tồn tại, khách hàng không phải chủ hồ sơ, token hết hạn hoặc trạng thái thực thi chưa thành công nhưng nội dung phản hồi cần được chặn không cho báo đã hoàn tiền."),
        ("UC-09", "Trao đổi và gắn hội thoại với ticket", "Khách hàng; nhân viên xem hội thoại theo quyền", "Lưu nội dung trao đổi theo chủ sở hữu và liên kết hội thoại với hồ sơ khi phù hợp.",
         "Khách hàng đã đăng nhập; hội thoại thuộc khách hàng hoặc khách hàng đang tạo hội thoại mới.",
         ["Khách hàng mở hội thoại mới hoặc tiếp tục một hội thoại hiện có.", "Khi gửi tin nhắn, hệ thống kiểm tra quyền sở hữu và trạng thái OPEN/LOCKED/ENDED.", "Nếu hội thoại đang mở, nội dung được thêm vào transcript theo thứ tự thời gian.", "Sau khi ticket được tạo từ biểu mẫu, hệ thống có thể gắn hội thoại với ticket theo quan hệ được phép.", "Nhân viên có quyền có thể đọc transcript; bản tóm tắt AI chỉ dùng hỗ trợ xem nhanh."],
         "Hội thoại LOCKED hoặc ENDED không nhận thêm tin nhắn. Ticket đến từ biểu mẫu có thể không có hội thoại liên kết; trường hợp đó không được xem là ticket không tồn tại.",
         "Tin nhắn được lưu append-only; hội thoại và ticket được liên kết khi thao tác gắn thành công.",
         "Hội thoại không thuộc người dùng, trạng thái không cho ghi, ticket không phù hợp để gắn hoặc nội dung tin nhắn không hợp lệ."),
        ("UC-10", "Thông báo khi trạng thái ticket thay đổi", "Khách hàng là người nhận; hệ thống tạo thông báo", "Thông báo cho khách hàng về thay đổi quan trọng bằng system message trong hội thoại liên kết.",
         "Ticket có hội thoại liên kết và một chuyển trạng thái hợp lệ vừa được ghi nhận.",
         ["Dịch vụ nghiệp vụ lưu chuyển trạng thái ticket.", "Hook thông báo tìm hội thoại được liên kết với ticket.", "Hệ thống tạo system message mô tả trạng thái mới và ghi khóa chống tạo trùng theo ticket/trạng thái.", "Khách hàng mở hội thoại để đọc thông báo."],
         "Nếu ticket không có hội thoại, trạng thái vẫn được lưu và hiển thị trên trang theo dõi. Nếu event được gửi lại, khóa idempotency ngăn tạo thông báo thứ hai.",
         "Trạng thái ticket và thông báo trong hội thoại nhất quán; thông báo không thay thế dữ liệu trạng thái gốc.",
         "Không tìm thấy hội thoại liên kết, lỗi lưu message hoặc event được phát lại. Không thông báo thành công tài chính khi ticket chưa ở trạng thái EXECUTED."),
        ("UC-11", "Gửi yêu cầu xem xét lại quyết định", "Khách hàng (CUSTOMER)", "Khách hàng đề nghị xem xét lại ticket bị từ chối theo giới hạn của hệ thống.",
         "Ticket thuộc khách hàng, đang ở trạng thái REJECTED và chưa vượt quá một lần yêu cầu xem xét lại.",
         ["Khách hàng mở ticket bị từ chối và chọn yêu cầu xem xét lại.", "Backend kiểm tra chủ sở hữu, trạng thái REJECTED và appeal_count.", "Hệ thống tạo proposal mới, liên kết proposal cũ và nâng cấp đề xuất lên cấp thẩm quyền tiếp theo nhưng không vượt L4.", "Proposal mới chuyển sang AWAITING_APPROVAL và hệ thống trả mã hồ sơ mới."],
         "Nếu ticket chưa bị từ chối, đã dùng hết lượt hoặc không thuộc khách hàng, hệ thống từ chối yêu cầu và trả mã lỗi phù hợp.",
         "Proposal gốc được giữ lại; proposal mới có mã riêng, liên kết hồ sơ cũ và chờ phê duyệt.",
         "Không tìm thấy ticket, sai chủ sở hữu, trạng thái không phải REJECTED hoặc appeal_count đã đạt giới hạn."),
    ]),
    ("2.3.4. Nhóm Use Case hàng chờ và điều tra của nhân viên", [
        ("UC-12", "Xem và lọc hàng chờ xử lý", "Nhân viên L1–L4", "Nhân viên tìm hồ sơ đang chờ xử lý hoặc phê duyệt trong phạm vi thẩm quyền.",
         "Nhân viên đã đăng nhập cổng nghiệp vụ.",
         ["Nhân viên mở hàng chờ.", "Giao diện gửi token cùng bộ lọc trạng thái hoặc cấp xử lý.", "Backend kiểm tra vai trò và giới hạn hồ sơ theo quyền xem hàng chờ.", "Hệ thống trả danh sách tóm tắt; nhân viên chọn một hồ sơ để xem chi tiết."],
         "Nhân viên cấp cao có thể xem hàng chờ ở cấp thấp hơn hoặc bằng nếu quy tắc cho phép. Hồ sơ gian lận chỉ hiển thị cho L4 hoặc nhân viên an ninh.",
         "Danh sách hồ sơ được hiển thị theo bộ lọc và quyền của phiên hiện tại.",
         "Phiên hết hạn, vai trò không đủ quyền, bộ lọc không hợp lệ hoặc lỗi truy vấn dữ liệu."),
        ("UC-13", "Điều tra giao dịch bằng AI Agent", "Hệ thống Agent điều tra; khách hàng kích hoạt qua ticket của mình", "Thu thập dữ kiện read-only để phân loại và đề xuất hướng xử lý ticket.",
         "Ticket thuộc khách hàng; ticket ở NEW và chưa được xử lý trước đó; dữ liệu giao dịch có thể truy cập.",
         ["Khách hàng yêu cầu xử lý ticket đã tạo.", "Backend xác minh chủ sở hữu và kiểm tra ticket ở trạng thái NEW.", "Ticket chuyển sang VERIFYING_IDENTITY/INVESTIGATING; Agent chạy workflow đã được ghim.", "Agent gọi công cụ chỉ đọc để kiểm tra trạng thái, lịch sử, giao dịch trùng, đối tác và tín hiệu rủi ro khi cần.", "Workflow tổng hợp evidence, cập nhật trace và chuyển ticket sang trạng thái phù hợp như chờ duyệt, chờ đối tác hoặc xem xét thủ công."],
         "Ticket đã xử lý không được dispatch lại như hồ sơ mới. Lỗi công cụ được phân biệt với kết quả phủ định; lỗi Agent được ghi nhận để hồ sơ có thể được xem xét tiếp.",
         "Kết quả điều tra, evidence, workflow version và lịch sử chuyển trạng thái được lưu; công cụ điều tra không tự ghi tiền.",
         "Ticket không tồn tại, không thuộc khách hàng, trạng thái không phải NEW, dữ liệu đối tác timeout hoặc lỗi workflow/Agent."),
        ("UC-14", "Xem xét thủ công và ghi nhận kết quả", "Nhân viên L1–L4; L4/an ninh với hồ sơ gian lận", "Xử lý các hồ sơ được chuyển vào hàng chờ xem xét thủ công.",
         "Nhân viên đăng nhập; ticket nằm trong một trạng thái cho phép review thủ công.",
         ["Nhân viên mở hồ sơ từ hàng chờ thủ công.", "Backend tải dữ kiện ticket, giao dịch, evidence và lịch sử cần thiết.", "Nhân viên chọn hành động phù hợp như phân loại lại, không cần hành động, chuyển an ninh, thử lại thực thi hoặc đóng hồ sơ tùy trạng thái.", "Backend kiểm tra hành động có hợp lệ với trạng thái hiện tại không.", "Hệ thống ghi actor, thời điểm, ghi chú và chuyển ticket sang trạng thái đích."],
         "Nếu hồ sơ cần bổ sung dữ kiện, nhân viên chọn luồng yêu cầu thông tin thay vì đóng hồ sơ. Hồ sơ ESCALATED_FRAUD chỉ do L4 hoặc an ninh xử lý.",
         "Kết quả review và chuyển trạng thái được ghi vào lịch sử; khách hàng nhận nhãn trạng thái mới nếu thuộc nhóm hiển thị.",
         "Ticket không còn ở trạng thái cần review, hành động không được phép với trạng thái hiện tại hoặc nhân viên không đủ quyền."),
        ("UC-15", "Yêu cầu bổ sung thông tin cho đề xuất", "Nhân viên có quyền xem xét đề xuất", "Tạm dừng quyết định để yêu cầu thêm thông tin cần thiết trước khi tiếp tục phê duyệt.",
         "Proposal tồn tại và đang ở trạng thái cho phép yêu cầu bổ sung; nhân viên đã xác thực.",
         ["Nhân viên mở chi tiết proposal và xem evidence hiện có.", "Nhân viên nhập lý do hoặc thông tin còn thiếu.", "Backend kiểm tra quyền, trạng thái proposal và dữ liệu ghi chú.", "Hệ thống ghi nhận quyết định request-info và cập nhật vòng đời proposal/ticket.", "Khách hàng được thông báo qua trạng thái hoặc hội thoại theo luồng hiện có."],
         "Nhân viên có thể quay lại hồ sơ sau khi nhận thêm dữ liệu. Nếu proposal đã được xử lý hoặc yêu cầu thiếu lý do bắt buộc, hệ thống không ghi quyết định.",
         "Lý do yêu cầu bổ sung được lưu cùng actor và thời điểm; hồ sơ chưa bị đánh dấu đã hoàn tất.",
         "Proposal không tồn tại, trạng thái không hợp lệ, phiên nhân viên sai hoặc thiếu lý do yêu cầu."),
        ("UC-16", "Xem xét hồ sơ nghi vấn gian lận", "Nhân viên an ninh hoặc nhân viên cấp L4", "Đánh giá hồ sơ đã được gắn cờ rủi ro/gian lận và lựa chọn hướng xử lý phù hợp.",
         "Người dùng đã đăng nhập; ticket ở trạng thái ESCALATED_FRAUD; vai trò là security_officer hoặc staff_l4.",
         ["Nhân viên mở danh sách hồ sơ nghi vấn gian lận.", "Backend kiểm tra vai trò trước khi trả danh sách và chi tiết.", "Nhân viên xem evidence, lịch sử và tín hiệu rủi ro.", "Nhân viên ghi nhận kết luận hoặc chọn hành động được phép như tiếp tục điều tra/đóng hồ sơ.", "Hệ thống lưu quyết định và cập nhật audit trail."],
         "Nhân viên cấp dưới không nhìn thấy nội dung hồ sơ gian lận. Nếu dữ kiện chưa đủ, hồ sơ được giữ ở trạng thái chờ xử lý phù hợp.",
         "Kết quả xem xét được ghi cùng người thực hiện; dữ liệu nhạy cảm chỉ hiển thị trong phạm vi quyền.",
         "Vai trò không đủ quyền, ticket không ở trạng thái gian lận, hồ sơ không tồn tại hoặc lỗi lưu audit."),
        ("UC-17", "Tra cứu audit trail của ticket", "Nhân viên L4 hoặc nhân viên an ninh", "Xem lịch sử hoạt động đầy đủ của hồ sơ để giám sát và truy nguyên quyết định.",
         "Nhân viên có phiên hợp lệ ở cấp L4 hoặc vai trò security_officer; ticket tồn tại.",
         ["Nhân viên mở chức năng audit của ticket.", "Backend xác thực token và vai trò giám sát.", "Hệ thống nạp các sự kiện audit theo ticket, gồm actor, action, thời điểm và thông tin tóm tắt.", "Giao diện hiển thị lịch sử theo thứ tự thời gian."],
         "Nhân viên không đủ quyền nhận lỗi 403; khách hàng chỉ xem timeline rút gọn đã được lọc, không xem toàn bộ audit trail.",
         "Audit trail được trả về ở chế độ đọc; thao tác tra cứu không sửa sự kiện lịch sử.",
         "Ticket không tồn tại, token hết hạn, vai trò không đủ quyền hoặc lỗi truy vấn audit."),
    ]),
    ("2.3.5. Nhóm Use Case phê duyệt và thực thi", [
        ("UC-18", "Phê duyệt đề xuất xử lý", "Nhân viên L1–L4 hoặc vai trò được hệ thống cấp thẩm quyền", "Nhân viên chấp thuận đề xuất khi hồ sơ và cấp duyệt đáp ứng quy tắc.",
         "Proposal đang chờ phê duyệt; nhân viên đã đăng nhập và có cấp thẩm quyền phù hợp.",
         ["Nhân viên mở proposal và xem ticket, evidence, số tiền cùng cấp đề xuất.", "Backend xác thực danh tính và so cấp nhân viên với recommended_tier.", "Nhân viên ghi quyết định approve và ghi chú nếu quy tắc yêu cầu.", "Hệ thống kiểm tra proposal còn ở trạng thái chờ duyệt và lưu ApprovalChain.", "Nếu chưa đủ lượt duyệt, proposal tiếp tục chờ; nếu đủ, hệ thống chuyển sang bước thực thi theo quy trình."],
         "Nếu hồ sơ yêu cầu duyệt kép, lượt đầu chưa làm hồ sơ chuyển sang thực thi. Nhân viên có thể chọn từ chối hoặc yêu cầu bổ sung qua các Use Case tương ứng.",
         "Quyết định và chữ ký được lưu với actor, tier, thời gian; chỉ proposal đủ điều kiện mới được đánh dấu approved.",
         "Không đủ thẩm quyền, proposal đã đổi trạng thái, ghi chú bắt buộc bị thiếu hoặc xung đột người duyệt."),
        ("UC-19", "Từ chối hoặc điều chỉnh đề xuất", "Nhân viên có thẩm quyền phê duyệt", "Từ chối đề xuất hoặc thay đổi số tiền đề nghị trong giới hạn nghiệp vụ.",
         "Proposal tồn tại, đang chờ phê duyệt và nhân viên có quyền thao tác.",
         ["Nhân viên xem chi tiết hồ sơ và căn cứ đề xuất.", "Nhân viên chọn reject hoặc modify-amount.", "Khi từ chối, nhân viên nhập lý do; khi sửa số tiền, nhân viên nhập số tiền mới và ghi chú theo yêu cầu.", "Backend kiểm tra quyền, trạng thái, giá trị số tiền và dữ liệu lý do.", "Hệ thống lưu quyết định, người thao tác và cập nhật trạng thái proposal."],
         "Nhân viên có thể chọn request-info thay vì từ chối nếu cần dữ kiện thêm. Yêu cầu điều chỉnh sai giá trị hoặc thiếu lý do bị từ chối và không ghi một phần.",
         "Proposal phản ánh quyết định mới; lịch sử quyết định trước đó vẫn được lưu.",
         "Proposal không tồn tại/không còn chờ duyệt, số tiền không hợp lệ, ghi chú hoặc lý do bắt buộc bị thiếu, sai thẩm quyền."),
        ("UC-20", "Duyệt kép đề xuất cấp cao", "Hai nhân viên đủ thẩm quyền theo chính sách, trong đó có cấp L4 khi được yêu cầu", "Bảo đảm đề xuất thuộc diện duyệt kép có đủ chữ ký độc lập trước khi thực thi.",
         "Proposal được đánh dấu yêu cầu dual approval và đang chờ phê duyệt.",
         ["Người duyệt thứ nhất xem hồ sơ và gửi quyết định.", "Hệ thống lưu chữ ký thứ nhất và giữ proposal ở trạng thái chờ lượt tiếp theo.", "Một người duyệt đủ thẩm quyền khác mở hồ sơ, hệ thống kiểm tra xung đột người duyệt.", "Người duyệt thứ hai gửi quyết định; hệ thống khóa vùng cập nhật và kiểm tra trạng thái mới nhất.", "Khi đủ điều kiện chữ ký, proposal được chuyển sang trạng thái approved."],
         "Cùng một người không được tính hai lượt nếu quy tắc yêu cầu độc lập. Retry của cùng quyết định không tạo thêm chữ ký; nếu chữ ký thứ hai không hợp lệ, proposal vẫn chờ.",
         "ApprovalChain lưu đủ hai quyết định hợp lệ trước khi thực thi được kích hoạt.",
         "Thiếu chữ ký, cùng actor ký lặp, người duyệt không đủ cấp, trạng thái thay đổi đồng thời hoặc xung đột cập nhật."),
        ("UC-21", "Thực thi đề xuất đã được phê duyệt", "Dịch vụ nội bộ; nhân viên theo dõi kết quả", "Thực hiện hoàn tiền sau khi hệ thống xác nhận proposal đủ phê duyệt và các điều kiện an toàn còn đúng.",
         "Proposal ở trạng thái APPROVED; dịch vụ nội bộ có token phù hợp; request có idempotency key.",
         ["Dịch vụ thực thi nhận proposal_id và idempotency key.", "Backend kiểm tra proposal đã được phê duyệt đầy đủ và chưa thực thi.", "Hệ thống đọc lại transaction snapshot, so trạng thái hiện tại với snapshot lúc lập đề xuất.", "Nếu hợp lệ, hệ thống ghi giao dịch/ledger và cập nhật kết quả thực thi một cách nhất quán.", "Ticket chuyển sang EXECUTED khi thành công; giao diện và khách hàng chỉ nhận thông báo hoàn tất sau trạng thái này."],
         "Nếu snapshot thay đổi, thiếu điều kiện hoặc ledger lỗi, hệ thống dừng thực thi và ghi EXECUTION_FAILED hoặc trạng thái xử lý tiếp phù hợp. Retry cùng idempotency key không tạo khoản hoàn thứ hai.",
         "Kết quả thực thi và journal được lưu; trạng thái khách hàng nhìn thấy phản ánh đúng thành công hoặc thất bại.",
         "Token nội bộ sai, proposal chưa duyệt, snapshot lệch, thiếu số dư, giao dịch đã được thực thi hoặc lỗi ghi ledger."),
    ]),
    ("2.3.6. Nhóm Use Case quản lý phiên bản workflow", [
        ("UC-22", "Tạo hoặc chỉnh sửa bản nháp workflow", "Nhân viên có quyền soạn workflow", "Tạo phiên bản nháp để cập nhật quy tắc xử lý mà không thay đổi workflow đang chạy.",
         "Người dùng có vai trò được phép soạn workflow và workflow mục tiêu tồn tại hoặc có thể tạo mới.",
         ["Người dùng mở danh sách workflow và chọn tạo bản nháp hoặc mở bản nháp hiện có.", "Người dùng cập nhật quy tắc, tham số hoặc mô tả thay đổi.", "Backend xác thực quyền soạn và lưu phiên bản draft cùng tác giả.", "Hệ thống giữ phiên bản active hiện tại nguyên trạng cho đến khi phiên bản mới được duyệt và kích hoạt."],
         "Nếu người dùng không có quyền hoặc phiên bản không ở trạng thái cho phép sửa, hệ thống từ chối cập nhật.",
         "Bản nháp mới được lưu; ticket đang xử lý vẫn tiếp tục dùng workflow version đã ghim lúc tạo.",
         "Token không hợp lệ, quyền soạn thiếu, schema không thể lưu hoặc version đã chuyển sang trạng thái không cho sửa."),
        ("UC-23", "Kiểm tra và mô phỏng workflow", "Nhân viên có quyền xem xét workflow", "Phát hiện lỗi cấu trúc và đánh giá tác động trước khi trình phiên bản.",
         "Có một phiên bản draft đã lưu; người dùng có quyền validate/review.",
         ["Người dùng chọn bản nháp cần kiểm tra.", "Hệ thống kiểm tra schema, tham chiếu fact, điều kiện, hành động và thứ tự quy tắc.", "Người dùng chạy dry-run trên các kịch bản kiểm thử được cấu hình.", "Hệ thống trả báo cáo kết quả, khác biệt và các cờ chặn/cảnh báo.", "Người dùng điều chỉnh bản nháp nếu phát hiện lỗi."],
         "Nếu có cờ chặn, phiên bản không đủ điều kiện trình ký hoặc kích hoạt. Cảnh báo được trình bày để người duyệt xem xét.",
         "Báo cáo validation/dry-run được lưu hoặc đính kèm vào hồ sơ thay đổi để phục vụ phê duyệt.",
         "Draft không tồn tại, quyền không đủ, schema sai hoặc mô phỏng không thể hoàn tất."),
        ("UC-24", "Trình phiên bản workflow để phê duyệt", "Nhân viên có quyền trình workflow", "Tạo change request và chuyển phiên bản đã chuẩn bị vào quy trình ký duyệt.",
         "Phiên bản draft tồn tại; người trình có quyền review/submit; các cờ chặn đã được xử lý.",
         ["Người dùng nhập tóm tắt thay đổi và chọn trình duyệt.", "Backend xác thực token; mã người trình lấy từ token, không tin mã gửi từ giao diện.", "Hệ thống lưu change request, báo cáo dry-run và các cờ liên quan.", "Phiên bản chuyển sang trạng thái chờ chữ ký."],
         "Nếu người dùng gửi actor_id không khớp token, thiếu quyền hoặc phiên bản có cờ chặn, hệ thống từ chối trình duyệt.",
         "Change request được liên kết với version và người trình; bản active hiện tại chưa thay đổi.",
         "Không đủ quyền, giả mạo actor, version không hợp lệ hoặc báo cáo dry-run có lỗi chặn."),
        ("UC-25", "Ký duyệt hoặc từ chối phiên bản workflow", "Người ký có vai trò workflow_editor hoặc staff_l4 theo cấu hình", "Ghi quyết định duyệt hoặc từ chối thay đổi workflow sau khi xem báo cáo tác động.",
         "Change request đang chờ chữ ký; người dùng có quyền ký; phiên bản và báo cáo xem xét tồn tại.",
         ["Người ký mở change request và xem tóm tắt, báo cáo dry-run, cờ cảnh báo.", "Người ký chọn approve hoặc reject và nhập ghi chú khi quy tắc yêu cầu.", "Backend xác thực danh tính và vai trò ký; kiểm tra chữ ký/cờ cảnh báo, bao gồm yêu cầu L4 khi có cờ cam.", "Hệ thống lưu chữ ký hoặc lý do từ chối và cập nhật trạng thái yêu cầu."],
         "Staff L3 và security_officer không được ký theo quyền hiện tại. Nếu chưa đủ số chữ ký hoặc thiếu chữ ký L4 khi cần, phiên bản chưa được kích hoạt.",
         "Quyết định ký/từ chối được lưu với actor và thời gian; trạng thái version phản ánh kết quả.",
         "Vai trò không được ký, ghi chú bắt buộc thiếu, change request đã kết thúc hoặc có cờ cảnh báo chưa đủ điều kiện."),
        ("UC-26", "Kích hoạt phiên bản workflow", "Nhân viên cấp L4", "Đưa phiên bản đã đủ điều kiện vào sử dụng từ thời điểm có hiệu lực.",
         "Phiên bản có đủ chữ ký hợp lệ; người thực hiện có vai trò staff_l4.",
         ["Nhân viên L4 mở phiên bản đã được ký duyệt.", "Backend kiểm tra token, vai trò L4 và số lượng/chất lượng chữ ký.", "Nhân viên xác nhận thời điểm hiệu lực nếu cần.", "Hệ thống chuyển version sang ACTIVE và ghi actor, thời điểm kích hoạt."],
         "Nếu chưa đủ hai chữ ký hoặc có cờ cam chưa có chữ ký L4, hệ thống từ chối kích hoạt. Workflow editor không tự kích hoạt nếu không có quyền staff_l4.",
         "Version mới trở thành active từ thời điểm cấu hình; các ticket cũ tiếp tục dùng version đã ghim.",
         "Người kích hoạt không phải L4, thiếu chữ ký, trạng thái version không hợp lệ hoặc thời điểm hiệu lực sai."),
        ("UC-27", "Rollback phiên bản workflow", "Nhân viên L4 hoặc nhân viên an ninh", "Khôi phục một phiên bản active trước đó khi phát sinh sự cố cần quay lui.",
         "Có phiên bản active trước đó có thể khôi phục; người thao tác là staff_l4 hoặc security_officer; lý do rollback được cung cấp.",
         ["Người thao tác mở danh sách version và chọn version đích.", "Backend xác thực vai trò được phép rollback.", "Người thao tác nhập lý do bắt buộc.", "Hệ thống kiểm tra version đích, thực hiện rollback và ghi audit event.", "Giao diện hiển thị version active sau thao tác."],
         "Nếu version đích không còn hợp lệ hoặc lý do rỗng, hệ thống không đổi version active. Rollback không sửa lại workflow version đã ghim trên ticket cũ.",
         "Version trước được khôi phục theo cơ chế rollback; actor, lý do và thời gian được lưu.",
         "Vai trò không đủ quyền, version đích không tồn tại, thiếu lý do hoặc lỗi khi cập nhật registry/audit."),
    ]),
]

def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); tc_pr.append(shd)

def set_cell_margins(cell, top=80, start=100, bottom=80, end=100):
    tc = cell._tc; tcPr = tc.get_or_add_tcPr(); tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar"); tcPr.append(tcMar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tcMar.find(qn("w:" + m))
        if node is None: node = OxmlElement("w:" + m); tcMar.append(node)
        node.set(qn("w:w"), str(v)); node.set(qn("w:type"), "dxa")

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr(); tblHeader = OxmlElement("w:tblHeader"); tblHeader.set(qn("w:val"), "true"); trPr.append(tblHeader)

def set_cell_text(cell, text, bold=False, color=None, size=10.5, align=None):
    cell.text = ""
    for i, line in enumerate(str(text).split("\n")):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.0
        if align is not None: p.alignment = align
        run = p.add_run(line); run.bold = bold; run.font.name = "Times New Roman"; run.font.size = Pt(size)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        if color: run.font.color.rgb = RGBColor(*color)

def set_table_borders(table):
    tblPr = table._tbl.tblPr; borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge); el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "5"); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "718096"); borders.append(el)
    tblPr.append(borders)

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(1.8); sec.bottom_margin = Cm(1.7); sec.left_margin = Cm(1.7); sec.right_margin = Cm(1.7)
normal = doc.styles["Normal"]; normal.font.name = "Times New Roman"; normal.font.size = Pt(11)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.space_after = Pt(5); normal.paragraph_format.line_spacing = 1.05
for style_name, size in (("Title", 18), ("Heading 1", 15), ("Heading 2", 13)):
    st = doc.styles[style_name]; st.font.name = "Times New Roman"; st.font.size = Pt(size); st.font.bold = True
    st.font.color.rgb = RGBColor(23,56,93); st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

header = sec.header.paragraphs[0]; header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = header.add_run("HỆ THỐNG TIẾP NHẬN VÀ XỬ LÝ KHIẾU NẠI GIAO DỊCH VÍ ĐIỆN TỬ")
r.font.name = "Times New Roman"; r.font.size = Pt(8); r.font.color.rgb = RGBColor(100,110,120); r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run("Trang "); r.font.name = "Times New Roman"; r.font.size = Pt(9)
field = OxmlElement("w:fldSimple"); field.set(qn("w:instr"), "PAGE"); footer._p.append(field)

p = doc.add_paragraph(style="Heading 1"); p.paragraph_format.keep_with_next = True; p.add_run("2.3. XÂY DỰNG KỊCH BẢN USE CASE")
p = doc.add_paragraph("Phần này mô tả các kịch bản chính của hệ thống theo cấu trúc gồm tác nhân, mục đích, tiền điều kiện, luồng sự kiện chính, luồng phụ, hậu điều kiện và ngoại lệ. Các bước phản ánh luồng nghiệp vụ được hệ thống hỗ trợ; các nhánh xác thực và phân quyền được kiểm tra ở backend.")
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
doc.add_paragraph("Các mức L1–L4 là cấp thẩm quyền của nhân viên. Vai trò an ninh có quyền riêng với hồ sơ gian lận và một số chức năng giám sát. Chức năng quản lý workflow chỉ dành cho các tài khoản được cấp quyền tương ứng.")

table_no = 2
for group_title, scenarios in groups:
    p = doc.add_paragraph(style="Heading 2"); p.paragraph_format.keep_with_next = True; p.add_run(group_title)
    for uc_id, name, actor_name, purpose, pre, main, alt, post, exc in scenarios:
        caption = doc.add_paragraph(); caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.paragraph_format.space_before = Pt(5); caption.paragraph_format.space_after = Pt(3); caption.paragraph_format.keep_with_next = True
        rr = caption.add_run(f"Bảng 2.{table_no}: Kịch bản {name.lower()}"); rr.italic = True; rr.font.name = "Times New Roman"; rr.font.size = Pt(10.5); rr._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        table_no += 1
        table = doc.add_table(rows=1, cols=3); table.alignment = WD_TABLE_ALIGNMENT.CENTER; table.autofit = False
        widths = [Cm(1.0), Cm(3.3), Cm(13.0)]
        for col, width in zip(table.columns, widths): col.width = width
        hdr = table.rows[0]; set_repeat_table_header(hdr)
        for cell, text in zip(hdr.cells, ("STT", "Nội dung", f"{uc_id} – {name}")):
            cell.width = widths[hdr.cells.index(cell)] if False else cell.width
            set_cell_shading(cell, "17385D"); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell, top=95, bottom=95)
            set_cell_text(cell, text, bold=True, color=(255,255,255), size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        rows = [
            ("Tác nhân", actor_name), ("Mục đích", purpose), ("Tiền điều kiện", pre),
            ("Luồng sự kiện chính", "\n".join(f"{i}. {s}" for i,s in enumerate(main,1))),
            ("Luồng sự kiện phụ", alt), ("Hậu điều kiện", post), ("Ngoại lệ", exc),
        ]
        for idx, (label, value) in enumerate(rows,1):
            cells = table.add_row().cells
            for cell, width in zip(cells,widths): cell.width=width; cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP; set_cell_margins(cell)
            set_cell_text(cells[0],str(idx),align=WD_ALIGN_PARAGRAPH.CENTER,size=10)
            set_cell_text(cells[1],label,bold=True,size=10)
            set_cell_text(cells[2],value,size=10.2)
            if idx % 2 == 0:
                for cell in cells: set_cell_shading(cell,"F1F5F9")
        set_table_borders(table)
        spacer = doc.add_paragraph(); spacer.paragraph_format.space_after = Pt(2); spacer.paragraph_format.space_before = Pt(0)

doc.core_properties.title = "Kịch bản chi tiết các Use Case của hệ thống VinaPay"
doc.core_properties.subject = "Đặc tả tác nhân, luồng chính, luồng phụ, hậu điều kiện và ngoại lệ"
doc.core_properties.author = ""
doc.save(OUT)
print(OUT)
