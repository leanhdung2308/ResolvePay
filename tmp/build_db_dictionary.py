from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT=Path('output/docx/Thiet_ke_co_so_du_lieu_VinaPay.docx'); OUT.parent.mkdir(parents=True,exist_ok=True)

def c(n,t,d): return (n,t,d)
def table(name, label, rows, note=''):
    return {'name':name,'label':label,'rows':rows,'note':note}
T=[]
T.append(table('customer','Khách hàng',[
c('customer_id','VARCHAR(50)','Khóa chính, định danh duy nhất của khách hàng.'),c('phone_number','VARCHAR(20)','Số điện thoại đăng nhập; bắt buộc và duy nhất.'),c('full_name','VARCHAR(100)','Họ và tên hiển thị của khách hàng; bắt buộc.'),c('kyc_status','ENUM(verified, unverified)','Trạng thái xác minh danh tính KYC.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo hồ sơ khách hàng.')]))
T.append(table('account','Tài khoản ví',[
c('account_id','VARCHAR','Khóa chính, mã tài khoản ví.'),c('customer_id','VARCHAR, NULL','Khóa ngoại đến customer.customer_id; có thể rỗng với tài khoản hệ thống.'),c('type','ENUM(personal, merchant, system)','Loại tài khoản: cá nhân, đơn vị chấp nhận thanh toán hoặc tài khoản nghiệp vụ.'),c('balance','NUMERIC','Số dư tài khoản.'),c('status','ENUM(active, locked)','Trạng thái tài khoản.')]))
T.append(table('transaction','Giao dịch',[
c('tx_id','VARCHAR','Khóa chính, mã giao dịch.'),c('owner_id','VARCHAR','Khóa ngoại đến customer.customer_id; chủ giao dịch.'),c('counterparty_id','VARCHAR, NULL','Khóa ngoại đến customer.customer_id; đối tác giao dịch nếu có.'),c('status','ENUM','Trạng thái SUCCESS, FAILED, PENDING hoặc PROCESSING.'),c('amount','NUMERIC','Số tiền giao dịch.'),c('merchant_id','VARCHAR, NULL','Khóa ngoại đến account.account_id; tài khoản người bán nếu có.'),c('reference_code','VARCHAR, NULL','Mã tham chiếu nghiệp vụ/đối tác.'),c('money_deducted','BOOLEAN','Cho biết tiền đã bị trừ khỏi tài khoản hay chưa.'),c('partner_status','VARCHAR, NULL','Trạng thái phản hồi từ đối tác.'),c('partner_reference','VARCHAR, NULL','Mã tham chiếu do đối tác cung cấp.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm phát sinh giao dịch; dùng kiểm tra cửa sổ khiếu nại 60 ngày.'),c('is_simulated','BOOLEAN','Đánh dấu giao dịch mô phỏng; mặc định false.')]))
T.append(table('ticket','Hồ sơ khiếu nại',[
c('ticket_id','VARCHAR(50)','Khóa chính, mã hồ sơ khiếu nại.'),c('customer_id','VARCHAR(50)','Khóa ngoại đến customer.customer_id; khách hàng tạo hồ sơ.'),c('tx_id','VARCHAR, NULL','Khóa ngoại đến transaction.tx_id; giao dịch bị khiếu nại.'),c('category','VARCHAR(50)','Nhóm khiếu nại.'),c('reason_code','VARCHAR(100)','Mã lý do khiếu nại.'),c('form_data','JSON, NULL','Dữ liệu khách hàng gửi trong biểu mẫu.'),c('classification','VARCHAR(100), NULL','Kết quả phân loại ban đầu hoặc sau xem xét.'),c('state','VARCHAR(50)','Trạng thái xử lý hiện tại của ticket.'),c('clause_code','VARCHAR(100), NULL','Mã điều khoản chính sách được áp dụng.'),c('evidence','JSON, NULL','Danh sách/chụp bằng chứng phục vụ điều tra.'),c('sla_deadline','DATETIME WITH TIME ZONE, NULL','Hạn xử lý theo SLA nếu được xác định.'),c('appeal_count','INTEGER','Số lần khiếu nại lại; mặc định 0.'),c('workflow_version_id','VARCHAR(50), NULL','Mã phiên bản workflow được đóng băng lúc tiếp nhận; hiện không khai báo FK.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo hồ sơ.'),c('updated_at','DATETIME WITH TIME ZONE','Thời điểm cập nhật gần nhất.')]))
T.append(table('activity_log','Nhật ký hoạt động',[
c('log_id','VARCHAR(64)','Khóa chính, mã bản ghi nhật ký.'),c('ticket_id','VARCHAR(64), NULL','Mã ticket liên quan; được đánh chỉ mục nhưng không khai báo FK.'),c('actor','VARCHAR(128)','Tác nhân thực hiện thao tác, ví dụ khách hàng, AI hoặc mã nhân viên.'),c('action','VARCHAR(128)','Tên hành động được ghi nhận.'),c('input_hash','VARCHAR(64)','SHA-256 của dữ liệu đầu vào; không lưu payload nhạy cảm dạng thô.'),c('output_summary','TEXT','Tóm tắt kết quả thao tác.'),c('approval_id','VARCHAR(64), NULL','Mã lượt phê duyệt nếu có; không khai báo FK.'),c('workflow_version_id','VARCHAR(64), NULL','Phiên bản workflow liên quan; không khai báo FK.'),c('context','JSON, NULL','Metadata bổ sung cho sự kiện.'),c('timestamp','DATETIME WITH TIME ZONE','Thời điểm ghi nhật ký; bảng được sử dụng theo cơ chế chỉ thêm.')]))
T.append(table('refund_proposals','Đề xuất hoàn tiền',[
c('proposal_id','VARCHAR','Khóa chính, mã đề xuất.'),c('ticket_id','VARCHAR','Mã hồ sơ khiếu nại liên quan; liên kết logic, không có FK.'),c('amount','FLOAT','Số tiền hoàn đề xuất.'),c('option','VARCHAR','Phương án xử lý được đề xuất.'),c('risk_score','VARCHAR','Mức điểm/rủi ro đánh giá.'),c('fraud_flag','VARCHAR','Cờ hoặc mức cảnh báo gian lận.'),c('clause_code','VARCHAR','Mã điều khoản chính sách làm căn cứ.'),c('txn_snapshot','TEXT','Ảnh chụp dữ liệu giao dịch tại thời điểm lập đề xuất.'),c('recommended_tier','VARCHAR','Cấp phê duyệt đề xuất, từ L1 đến L4.'),c('sla_deadline','VARCHAR','Mốc thời gian SLA lưu dưới dạng chuỗi.'),c('status','VARCHAR','Trạng thái đề xuất hoàn tiền.'),c('evidence','TEXT','Dữ liệu bằng chứng được tuần tự hóa.'),c('created_by','VARCHAR','Tác nhân tạo đề xuất.'),c('created_at','VARCHAR','Thời điểm tạo đề xuất được lưu dưới dạng chuỗi.')], 'Bảng được khai báo bằng SQLAlchemy Core; các cột ngoài khóa chính không đặt nullable=False nên cho phép NULL theo mặc định của SQLAlchemy.'))
T.append(table('approval_chains','Lịch sử phê duyệt đề xuất',[
c('approval_id','VARCHAR','Khóa chính, mã lượt phê duyệt.'),c('proposal_id','VARCHAR','Mã đề xuất; liên kết logic, không khai báo FK.'),c('tier','VARCHAR','Cấp nhân viên xử lý quyết định.'),c('approver_id','VARCHAR','Mã người phê duyệt; không liên kết tới bảng nhân viên riêng.'),c('decision','VARCHAR','Quyết định: phê duyệt, từ chối, sửa số tiền hoặc yêu cầu bổ sung.'),c('note','TEXT','Ghi chú/lý do cho quyết định.'),c('amount_before','FLOAT','Số tiền trước khi điều chỉnh nếu có.'),c('amount_after','FLOAT','Số tiền sau khi điều chỉnh nếu có.'),c('decided_at','VARCHAR','Thời điểm ra quyết định được lưu dưới dạng chuỗi.')], 'Bảng SQLAlchemy Core phục vụ lưu vết chuỗi phê duyệt; không có khóa ngoại tới refund_proposals.'))
T.append(table('idempotency_records','Kết quả xử lý idempotency',[
c('idempotency_key','VARCHAR','Khóa chính, khóa chống thực hiện lặp.'),c('response_json','TEXT','Nội dung phản hồi đã lưu để trả lại khi yêu cầu được gửi lặp.')], 'Bảng hỗ trợ thao tác tiền tệ và xử lý an toàn khi client retry.'))
T.append(table('ledger_entry','Bút toán sổ cái',[
c('entry_id','VARCHAR(36)','Khóa chính, mã bút toán.'),c('journal_id','VARCHAR(36)','Mã nhóm bút toán đối ứng.'),c('tx_id','VARCHAR, NULL','Khóa ngoại đến transaction.tx_id nếu bút toán gắn giao dịch.'),c('proposal_id','VARCHAR(50), NULL','Mã đề xuất hoàn tiền; liên kết logic, không khai báo FK.'),c('account_id','VARCHAR','Khóa ngoại đến account.account_id.'),c('direction','ENUM(DEBIT, CREDIT)','Chiều bút toán ghi nợ hoặc ghi có.'),c('amount','NUMERIC','Giá trị bút toán, lưu số dương.'),c('balance_after','NUMERIC','Số dư tài khoản sau bút toán.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm ghi bút toán; sổ cái chỉ ghi thêm, không sửa/xóa.')]))
T.append(table('conversation','Đoạn hội thoại',[
c('conversation_id','VARCHAR(64)','Khóa chính, mã đoạn hội thoại.'),c('customer_id','VARCHAR(50)','Khóa ngoại đến customer.customer_id.'),c('conversation_type','ENUM','Loại hội thoại: complaint_intake hoặc policy_qa.'),c('ticket_id','VARCHAR(64), NULL, UNIQUE','Mã ticket gắn với thread; duy nhất khi khác NULL, không khai báo FK.'),c('parent_ticket_id','VARCHAR(64), NULL','Mã ticket cha, dùng cho hội thoại khiếu nại lại; không khai báo FK.'),c('phase','ENUM(OPEN, LOCKED, ENDED)','Pha hoạt động của hội thoại.'),c('locked_reason','VARCHAR(50), NULL','Trạng thái ticket khiến hội thoại bị khóa/chờ xử lý.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm mở hội thoại.'),c('ended_at','DATETIME WITH TIME ZONE, NULL','Thời điểm kết thúc hội thoại.')]))
T.append(table('message','Tin nhắn hội thoại',[
c('message_id','VARCHAR(64)','Khóa chính, mã tin nhắn.'),c('conversation_id','VARCHAR(64)','Khóa ngoại đến conversation.conversation_id.'),c('seq','INTEGER','Số thứ tự tin nhắn trong transcript.'),c('role','ENUM(customer, agent, system)','Tác nhân gửi tin nhắn.'),c('body','TEXT','Nội dung tin nhắn.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm ghi nhận tin nhắn.'),c('ticket_state','VARCHAR(50), NULL','Trạng thái ticket được thông báo nếu đây là tin hệ thống.')], 'Có ràng buộc duy nhất theo (conversation_id, seq) và (conversation_id, ticket_state); transcript được bảo vệ theo hướng append-only.'))
T.append(table('conversation_summary','Tóm tắt hội thoại',[
c('summary_id','VARCHAR(64)','Khóa chính, mã bản tóm tắt.'),c('conversation_id','VARCHAR(64), UNIQUE','Khóa ngoại đến conversation.conversation_id; mỗi hội thoại tối đa một bản tóm tắt.'),c('body','TEXT','Nội dung tóm tắt.'),c('message_count','INTEGER','Số tin nhắn được đưa vào tóm tắt.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo bản tóm tắt.')]))
T.append(table('intake_session','Phiên tiếp nhận qua hội thoại',[
c('conversation_id','VARCHAR(64)','Khóa chính đồng thời là khóa ngoại đến conversation.conversation_id.'),c('customer_id','VARCHAR(64)','Mã khách hàng sở hữu phiên; lặp lại để kiểm tra quyền sở hữu.'),c('state','VARCHAR(32)','Trạng thái tiến trình thu thập thông tin.'),c('category','VARCHAR(50), NULL','Nhóm khiếu nại được chọn.'),c('reason_code','VARCHAR(100), NULL','Mã lý do được chọn.'),c('slots','JSON','Các trường dữ liệu đã thu thập; mặc định object rỗng.'),c('candidates','JSON','Danh sách giao dịch ứng viên đã hiển thị; mặc định danh sách rỗng.'),c('selected_tx_id','VARCHAR(64), NULL','Mã giao dịch khách chọn.'),c('note','TEXT, NULL','Nội dung ghi chú do khách cung cấp.'),c('confirmation_token','VARCHAR(64), NULL','Token xác nhận, chống tạo ticket trùng khi retry.'),c('ticket_id','VARCHAR(64), NULL','Mã ticket được tạo sau khi xác nhận; không khai báo FK.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo phiên.'),c('updated_at','DATETIME WITH TIME ZONE','Thời điểm cập nhật phiên gần nhất.')]))
T.append(table('workflow_param','Tham số workflow',[
c('param_version_id','VARCHAR(64)','Khóa chính, mã phiên bản tham số.'),c('version','INTEGER, UNIQUE','Số phiên bản tham số; duy nhất.'),c('payload','JSON','Cấu hình tham số nghiệp vụ.'),c('status','ENUM(DRAFT, ACTIVE, SUPERSEDED, ARCHIVED)','Trạng thái phiên bản.'),c('created_by','VARCHAR(128)','Mã người tạo.'),c('activated_at','DATETIME WITH TIME ZONE, NULL','Thời điểm kích hoạt.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo.')]))
T.append(table('workflow_definition','Định nghĩa workflow',[
c('workflow_id','VARCHAR(64)','Khóa chính, mã định nghĩa workflow.'),c('category','VARCHAR(100), UNIQUE','Loại nghiệp vụ gắn với workflow; duy nhất.'),c('description','TEXT, NULL','Mô tả workflow.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo định nghĩa.')]))
T.append(table('workflow_version','Phiên bản workflow',[
c('version_id','VARCHAR(64)','Khóa chính, mã phiên bản.'),c('workflow_id','VARCHAR(64)','Khóa ngoại đến workflow_definition.workflow_id.'),c('version','INTEGER','Số thứ tự phiên bản trong workflow.'),c('status','ENUM','Trạng thái: DRAFT, INVALID, VALIDATED, DRY_RUN_DONE, AWAITING_SIGNATURES, ACTIVE, SUPERSEDED hoặc ARCHIVED.'),c('compiled_artifact','JSON, NULL','Workflow đã biên dịch.'),c('content_hash','VARCHAR(128), NULL','Mã băm nội dung phiên bản.'),c('source_yaml','TEXT, NULL','Mã nguồn YAML của workflow.'),c('authored_by','VARCHAR(128)','Mã người soạn.'),c('based_on_version','VARCHAR(64), NULL','Mã phiên bản cơ sở; không khai báo self-FK.'),c('param_version_id','VARCHAR(64), NULL','Khóa ngoại đến workflow_param.param_version_id.'),c('dry_run_report','JSON, NULL','Kết quả chạy mô phỏng.'),c('dry_run_blocking_flags','JSON, NULL','Các cảnh báo chặn kích hoạt.'),c('dry_run_orange_flags','JSON, NULL','Các cảnh báo cần xem xét.'),c('effective_from','DATETIME WITH TIME ZONE, NULL','Thời điểm bắt đầu hiệu lực.'),c('activated_at','DATETIME WITH TIME ZONE, NULL','Thời điểm kích hoạt.'),c('superseded_at','DATETIME WITH TIME ZONE, NULL','Thời điểm bị phiên bản mới thay thế.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo phiên bản.')], 'Có ràng buộc duy nhất theo (workflow_id, version) và chỉ một phiên bản ACTIVE cho mỗi workflow.'))
T.append(table('workflow_change_request','Yêu cầu thay đổi workflow',[
c('request_id','VARCHAR(64)','Khóa chính, mã yêu cầu; mặc định sinh theo tiền tố CR-.'),c('version_id','VARCHAR(64)','Khóa ngoại đến workflow_version.version_id.'),c('submitted_by','VARCHAR(128)','Mã người trình duyệt.'),c('submitted_at','DATETIME WITH TIME ZONE','Thời điểm trình yêu cầu.'),c('summary','TEXT','Tóm tắt nội dung thay đổi.'),c('natural_language_input','TEXT, NULL','Mô tả thay đổi bằng ngôn ngữ tự nhiên nếu có.'),c('status','ENUM','Trạng thái: AWAITING_SIGNATURES, APPROVED, REJECTED, ACTIVATED hoặc ROLLED_BACK.'),c('decided_at','DATETIME WITH TIME ZONE, NULL','Thời điểm có quyết định.')]))
T.append(table('workflow_signature','Chữ ký phê duyệt workflow',[
c('signature_id','VARCHAR(64)','Khóa chính, mã chữ ký; mặc định sinh theo tiền tố SIG-.'),c('request_id','VARCHAR(64)','Khóa ngoại đến workflow_change_request.request_id.'),c('approver_id','VARCHAR(128)','Mã người ký; không tham chiếu bảng nhân viên.'),c('role','VARCHAR(64)','Vai trò của người ký.'),c('note','TEXT, NULL','Ghi chú khi ký.'),c('signed_at','DATETIME WITH TIME ZONE','Thời điểm ký; mỗi người ký một lần trên một yêu cầu.')]))
T.append(table('transfer_intent','Ý định chuyển tiền',[
c('intent_id','VARCHAR','Khóa chính, mã ý định chuyển tiền.'),c('owner_id','VARCHAR','Khóa ngoại đến customer.customer_id; chủ thể chuyển tiền.'),c('idempotency_key','VARCHAR(128), UNIQUE','Khóa duy nhất chống tạo lệnh chuyển tiền lặp.'),c('status','ENUM(CREATED, POSTED, REJECTED)','Trạng thái xử lý ý định chuyển tiền.'),c('tx_id','VARCHAR, NULL','Khóa ngoại đến transaction.tx_id sau khi giao dịch được tạo.'),c('created_at','DATETIME WITH TIME ZONE','Thời điểm tạo ý định chuyển tiền.')]))
T.append(table('policy_document','Tài liệu chính sách',[
c('doc_id','VARCHAR','Khóa chính, mã tài liệu.'),c('source_type','VARCHAR','Loại nguồn tài liệu.'),c('path','VARCHAR','Đường dẫn đến tài liệu gốc.'),c('title','VARCHAR','Tiêu đề tài liệu.'),c('indexed_at','DATETIME, NULL','Thời điểm lập chỉ mục; model có giá trị mặc định thời điểm UTC.'),c('content_hash','VARCHAR, NULL','Mã băm nội dung tài liệu.')]))
T.append(table('policy_chunk','Đoạn trích chính sách',[
c('chunk_id','VARCHAR','Khóa chính, mã đoạn nội dung.'),c('doc_id','VARCHAR','Mã tài liệu gốc; hiện không khai báo khóa ngoại.'),c('clause_code','VARCHAR, NULL','Mã điều khoản; có chỉ mục tra cứu.'),c('heading','VARCHAR','Tiêu đề/đề mục của đoạn.'),c('body','TEXT','Nội dung đoạn chính sách.'),c('indexed_at','DATETIME, NULL','Thời điểm đưa đoạn vào chỉ mục; mặc định UTC.')]))
T.append(table('auth_session','Phiên xác thực (bảng tương thích)',[
c('session_token','VARCHAR(1024)','Khóa chính, token phiên.'),c('customer_id','VARCHAR(50)','Khóa ngoại đến customer.customer_id.'),c('issued_at','DATETIME WITH TIME ZONE','Thời điểm cấp token.'),c('expires_at','DATETIME WITH TIME ZONE','Thời điểm hết hạn.'),c('otp_attempt_count','INTEGER','Số lần thử OTP; mặc định 0.')], 'Model này còn được đăng ký trong metadata, nhưng luồng đăng nhập hiện tại phát hành JWT ký số và không ghi phiên vào bảng này.'))

# Document shell
D=Document(); sec=D.sections[0]; sec.top_margin=Inches(.55); sec.bottom_margin=Inches(.55); sec.left_margin=Inches(.55); sec.right_margin=Inches(.55)
styles=D.styles
for nm in ('Normal','Title','Heading 1','Heading 2','Heading 3'):
 st=styles[nm]; st.font.name='Times New Roman'; st._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
styles['Normal'].font.size=Pt(10.5)
styles['Normal'].paragraph_format.space_after=Pt(4)
styles['Normal'].paragraph_format.line_spacing=1.05
styles['Title'].font.size=Pt(18); styles['Title'].font.bold=True; styles['Title'].font.color.rgb=RGBColor(0,0,0)
styles['Heading 1'].font.size=Pt(16); styles['Heading 1'].font.bold=True; styles['Heading 1'].font.color.rgb=RGBColor(0,0,0)
styles['Heading 2'].font.size=Pt(13); styles['Heading 2'].font.bold=True; styles['Heading 2'].font.color.rgb=RGBColor(0,0,0)
styles['Heading 3'].font.size=Pt(11); styles['Heading 3'].font.bold=True; styles['Heading 3'].font.color.rgb=RGBColor(0,0,0)

def shade(cell,fill):
 tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)
def set_cell_margins(cell,top=60,start=70,bottom=60,end=70):
 tc=cell._tc; tcPr=tc.get_or_add_tcPr(); m=tcPr.first_child_found_in('w:tcMar')
 if m is None: m=OxmlElement('w:tcMar'); tcPr.append(m)
 for k,v in [('top',top),('start',start),('bottom',bottom),('end',end)]:
  node=m.find(qn('w:'+k))
  if node is None: node=OxmlElement('w:'+k); m.append(node)
  node.set(qn('w:w'),str(v)); node.set(qn('w:type'),'dxa')
def set_repeat_table_header(row):
 trPr=row._tr.get_or_add_trPr(); tblHeader=OxmlElement('w:tblHeader'); tblHeader.set(qn('w:val'),'true'); trPr.append(tblHeader)
def no_split(row):
 trPr=row._tr.get_or_add_trPr(); e=OxmlElement('w:cantSplit'); trPr.append(e)
def set_borders(table):
 tblPr=table._tbl.tblPr; borders=OxmlElement('w:tblBorders')
 for edge in ('top','left','bottom','right','insideH','insideV'):
  e=OxmlElement('w:'+edge); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'5'); e.set(qn('w:color'),'9AA9B5'); borders.append(e)
 tblPr.append(borders)

p=D.add_paragraph('2.7. Thiết kế cơ sở dữ liệu',style='Heading 1'); p.paragraph_format.keep_with_next=True
p=D.add_paragraph('2.7.1. Mô tả các bảng',style='Heading 2'); p.paragraph_format.keep_with_next=True
p=D.add_paragraph('Cơ sở dữ liệu của hệ thống được tổ chức thành các bảng phục vụ khách hàng, tài khoản ví, giao dịch, hồ sơ khiếu nại, phê duyệt, hội thoại, workflow, kiểm toán và sổ cái. Bảng dưới đây liệt kê các cột theo model/migration hiện có; PK là khóa chính, FK là khóa ngoại, UNIQUE là giá trị duy nhất, NULL là trường có thể để trống.')
p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
p=D.add_paragraph('Các kiểu DATETIME WITH TIME ZONE và ENUM được SQLAlchemy ánh xạ theo hệ quản trị dữ liệu đang cấu hình (SQLite hoặc PostgreSQL). Với một số bảng khai báo bằng SQLAlchemy Core, các cột không phải khóa chính được để NULL theo mặc định nếu mã nguồn không đặt ràng buộc khác.')
p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY

for i,t in enumerate(T,1):
    h=D.add_paragraph(f"{i}. Bảng {t['name']} ({t['label']})",style='Heading 3'); h.paragraph_format.keep_with_next=True
    tb=D.add_table(rows=1,cols=4); tb.alignment=WD_TABLE_ALIGNMENT.CENTER; tb.autofit=False
    widths=[Inches(.45),Inches(1.55),Inches(1.65),Inches(3.45)]
    for col,w in zip(tb.columns,widths): col.width=w
    headers=['STT','Tên cột','Kiểu dữ liệu','Mô tả']
    for j,val in enumerate(headers):
        cell=tb.rows[0].cells[j]; cell.width=widths[j]; cell.text=val; shade(cell,'DCEAF2'); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; set_cell_margins(cell)
        for p0 in cell.paragraphs:
            p0.alignment=WD_ALIGN_PARAGRAPH.CENTER
            for run in p0.runs: run.bold=True; run.font.name='Times New Roman'; run.font.size=Pt(10)
    set_repeat_table_header(tb.rows[0]); no_split(tb.rows[0])
    for si,(col,typ,desc) in enumerate(t['rows'],1):
        cells=tb.add_row().cells
        vals=[str(si),col,typ,desc]
        for j,val in enumerate(vals):
            cell=cells[j]; cell.width=widths[j]; cell.text=val; cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP; set_cell_margins(cell)
            for pp in cell.paragraphs:
                pp.paragraph_format.space_after=Pt(0); pp.paragraph_format.line_spacing=1.0
                pp.alignment=WD_ALIGN_PARAGRAPH.CENTER if j==0 else WD_ALIGN_PARAGRAPH.LEFT
                for run in pp.runs: run.font.name='Times New Roman'; run._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman'); run.font.size=Pt(9.5)
        no_split(tb.rows[-1])
    set_borders(tb)
    if t['note']:
        pp=D.add_paragraph(); pp.paragraph_format.space_before=Pt(3); pp.paragraph_format.space_after=Pt(7)
        rr=pp.add_run('Ghi chú: '+t['note']); rr.italic=True; rr.font.size=Pt(9); rr.font.name='Times New Roman'
    else:
        D.add_paragraph().paragraph_format.space_after=Pt(2)

h=D.add_paragraph('Ghi chú về phạm vi dữ liệu',style='Heading 2'); h.paragraph_format.keep_with_next=True
p=D.add_paragraph('Trong schema hiện tại không có bảng users lưu nhân viên. Mã người xử lý/phê duyệt và vai trò được lưu tại các cột như approver_id, actor, created_by, authored_by, submitted_by và role; định danh này chưa được khai báo khóa ngoại đến một bảng nhân viên. Bảng auth_session được giữ trong danh mục model nhưng luồng đăng nhập hiện tại dùng JWT ký số không trạng thái nên không ghi phiên đăng nhập vào bảng đó.')
p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
p=D.add_paragraph('Các bảng refund_proposals, approval_chains và idempotency_records được khai báo bằng SQLAlchemy Core trong dịch vụ phê duyệt; các bảng còn lại trong danh mục được ánh xạ từ ORM model. Bảng policy_chunk.doc_id, ticket.workflow_version_id, conversation.ticket_id/parent_ticket_id, activity_log.ticket_id/approval_id/workflow_version_id và các proposal_id liên quan là liên kết logic, không phải khóa ngoại trong schema hiện tại.')
p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
# Footer page field
for section in D.sections:
    fp=section.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run=fp.add_run('Trang '); run.font.name='Times New Roman'; run.font.size=Pt(9)
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); fp._p.append(fld)
D.core_properties.title='Thiết kế cơ sở dữ liệu hệ thống VinaPay'
D.core_properties.subject='Từ điển dữ liệu các bảng hệ thống khiếu nại ví điện tử'
D.save(OUT)
print(OUT.resolve(), 'tables=',len(T),'rows=',sum(len(x['rows']) for x in T),'bytes=',OUT.stat().st_size)
