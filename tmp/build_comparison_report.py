from pathlib import Path
from docx import Document
from docx.shared import Inches, Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r'D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main')
OUT = ROOT / 'output' / 'docx' / 'Bao_cao_so_sanh_VinaPay_Visa_dispute_agent.docx'
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY='173B57'; BLUE='23789A'; PALE='EAF2F6'; PALE2='F5F8FA'; TEXT='20313D'; MUTED='5C6B73'; GOLD='D99A2B'

doc=Document()
sec=doc.sections[0]
sec.page_width=Mm(210); sec.page_height=Mm(297)
sec.top_margin=Mm(18); sec.bottom_margin=Mm(18); sec.left_margin=Mm(20); sec.right_margin=Mm(20)

styles=doc.styles
normal=styles['Normal']; normal.font.name='Arial'; normal._element.rPr.rFonts.set(qn('w:eastAsia'),'Arial'); normal.font.size=Pt(10.2); normal.font.color.rgb=RGBColor.from_string(TEXT); normal.paragraph_format.space_after=Pt(6); normal.paragraph_format.line_spacing=1.12
for nm,size,color,before,after in [('Title',25,'000000',0,10),('Heading 1',16,NAVY,14,6),('Heading 2',12,BLUE,9,4),('Heading 3',10.5,NAVY,7,3)]:
 s=styles[nm]; s.font.name='Arial'; s._element.rPr.rFonts.set(qn('w:eastAsia'),'Arial'); s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor.from_string(color); s.paragraph_format.space_before=Pt(before); s.paragraph_format.space_after=Pt(after); s.paragraph_format.keep_with_next=True

# Header and page number
header=sec.header.paragraphs[0]; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=header.add_run('VINAPAY  |  BÁO CÁO SO SÁNH'); r.font.name='Arial'; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(MUTED)
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=footer.add_run('Báo cáo phân tích dự án  •  27/10/2026  •  Trang '); r.font.name='Arial'; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(MUTED)
f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'PAGE'); footer._p.append(f)

def para(text='',style=None,boldlead=None,italic=False):
 p=doc.add_paragraph(style=style)
 if boldlead and text.startswith(boldlead):
  p.add_run(boldlead).bold=True; p.add_run(text[len(boldlead):])
 else:
  rr=p.add_run(text); rr.italic=italic
 return p

def bullet(text,level=0):
 p=doc.add_paragraph(style='List Bullet' if level==0 else 'List Bullet 2'); p.paragraph_format.space_after=Pt(3); p.add_run(text); return p

def cell_fill(cell,color):
 pr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),color); pr.append(sh)

def set_cell_margins(cell,top=80,start=100,bottom=80,end=100):
 tc=cell._tc; pr=tc.get_or_add_tcPr(); mar=OxmlElement('w:tcMar')
 for side,val in [('top',top),('start',start),('bottom',bottom),('end',end)]:
  el=OxmlElement('w:'+side); el.set(qn('w:w'),str(val)); el.set(qn('w:type'),'dxa'); mar.append(el)
 pr.append(mar)

def table(headers,rows,widths=None,font=8.4):
 t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
 if widths:
  for i,w in enumerate(widths): t.columns[i].width=Inches(w)
 for j,h in enumerate(headers):
  c=t.rows[0].cells[j]; c.text=h; cell_fill(c,NAVY); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; set_cell_margins(c)
  for rr in c.paragraphs[0].runs: rr.font.name='Arial'; rr.font.size=Pt(font); rr.font.bold=True; rr.font.color.rgb=RGBColor(255,255,255)
 trPr=t.rows[0]._tr.get_or_add_trPr(); rep=OxmlElement('w:tblHeader'); rep.set(qn('w:val'),'true'); trPr.append(rep)
 for ri,row in enumerate(rows):
  cells=t.add_row().cells
  for j,val in enumerate(row):
   c=cells[j]; c.text=str(val); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; set_cell_margins(c)
   if ri%2==1: cell_fill(c,PALE2)
   if widths: c.width=Inches(widths[j])
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.04
    for rr in p.runs: rr.font.name='Arial'; rr.font.size=Pt(font); rr.font.color.rgb=RGBColor.from_string(TEXT)
  pr=t.rows[-1]._tr.get_or_add_trPr(); pr.append(OxmlElement('w:cantSplit'))
 doc.add_paragraph().paragraph_format.space_after=Pt(2)
 return t

def link(p,label,url):
 rid=p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
 hl=OxmlElement('w:hyperlink'); hl.set(qn('r:id'),rid); run=OxmlElement('w:r'); rp=OxmlElement('w:rPr'); col=OxmlElement('w:color'); col.set(qn('w:val'),BLUE); rp.append(col); und=OxmlElement('w:u'); und.set(qn('w:val'),'single'); rp.append(und); run.append(rp); tx=OxmlElement('w:t'); tx.text=label; run.append(tx); hl.append(run); p._p.append(hl)

# Cover
p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(52); p.paragraph_format.space_after=Pt(8)
r=p.add_run('BÁO CÁO PHÂN TÍCH'); r.font.name='Arial'; r.font.size=Pt(11); r.font.bold=True; r.font.color.rgb=RGBColor.from_string(BLUE)
p=doc.add_paragraph(style='Title'); p.add_run('So sánh VinaPay với các hệ thống xử lý tranh chấp giao dịch')
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(18); r=p.add_run('Đối chiếu Visa Resolve và dispute-agent, đánh giá khác biệt và đề xuất cải tiến'); r.font.size=Pt(13); r.font.color.rgb=RGBColor.from_string(MUTED)
para('Ngày lập: 27/10/2026')
para('Phạm vi: project VinaPay Dispute Resolution trong workspace; nền tảng Visa Resolve và repository mã nguồn mở dispute-agent.')
doc.add_heading('Kết luận chính',level=1)
para('VinaPay mô phỏng một quy trình xử lý khiếu nại ví điện tử có đầu cuối: khách hàng gửi yêu cầu, hệ thống kiểm tra dữ kiện và chính sách, AI hỗ trợ điều tra, nhân viên có thẩm quyền xem xét đề xuất và khách hàng theo dõi kết quả. Visa Resolve mạnh ở quy mô mạng thanh toán và giải quyết tranh chấp sớm; dispute-agent mạnh ở việc chuẩn hóa reason code, kiểm tra độ đầy đủ của bằng chứng và soạn hồ sơ phản hồi. VinaPay có thể học hỏi checklist bằng chứng và khả năng kết nối hệ sinh thái, đồng thời cần chứng minh chất lượng trên dữ liệu kiểm định trước khi tuyên bố hiệu quả vận hành.')
para('Báo cáo phân biệt giữa năng lực được mô tả trong tài liệu/mã nguồn và khuyến nghị phát triển. Các dự án được so sánh không có cùng quy mô, vai trò hay mức độ trưởng thành.')

doc.add_heading('1. Mục tiêu và cách so sánh',level=1)
para('Mục tiêu là xác định các dự án có chức năng gần với VinaPay, mô tả cách chúng xử lý tranh chấp, rồi so sánh theo phạm vi nghiệp vụ, tự động hóa, kiểm soát rủi ro, khả năng tích hợp và mức độ trưởng thành. Báo cáo không coi các chỉ số tiếp thị của nhà cung cấp là kết quả kiểm thử độc lập và không suy diễn các chức năng chưa được mô tả trong nguồn.')
para('Hai đối tượng được chọn có tính bổ sung: Visa Resolve đại diện cho nền tảng thương mại gắn với mạng thanh toán và luồng pre-dispute; dispute-agent đại diện cho một công cụ mã nguồn mở tập trung vào phân tích hồ sơ chargeback. VinaPay là prototype/ứng dụng mô phỏng quy trình xử lý khiếu nại cho ví điện tử, do đó so sánh nhằm rút ra bài học thiết kế, không phải xếp hạng năng lực sản phẩm.')

doc.add_heading('2. Tóm tắt dự án VinaPay',level=1)
para('Theo README và cấu trúc mã nguồn, giao diện VinaPay có cổng khách hàng và cổng nhân viên. Khách hàng có thể gửi khiếu nại, tương tác với trợ lý và theo dõi ticket; phía nhân viên có hàng chờ phê duyệt, hồ sơ đề xuất và audit trail. Backend FastAPI mô phỏng dữ liệu và workflow, với LangGraph cho điều tra, RAG để truy xuất chính sách, cùng cơ sở dữ liệu SQL cho hồ sơ nghiệp vụ. Những mô tả này phản ánh thiết kế repository, không chứng minh kết nối tới hệ thống ví thật.')

doc.add_heading('2.1. Luồng nghiệp vụ và ranh giới quyết định',level=2)
for x in [
'Khách hàng khởi tạo khiếu nại từ giao dịch và theo dõi trạng thái ticket.',
'Workflow điều tra dùng công cụ đọc dữ liệu như trạng thái giao dịch, lịch sử, giao dịch trùng, trạng thái đối tác và tín hiệu rủi ro.',
'RAG truy vấn văn bản chính sách để hỗ trợ giải thích và đưa căn cứ vào phản hồi.',
'AI tạo kết quả phân loại/đề xuất; quyết định chi trả bị chặn tới khi nhân viên đủ thẩm quyền phê duyệt.',
'Hệ thống mô phỏng phân cấp phê duyệt và lưu vết hoạt động để phục vụ kiểm tra.'
]: bullet(x)
para('Thiết kế này nhấn mạnh human-in-the-loop (HITL): tự động hóa phần thu thập và sắp xếp thông tin, nhưng giữ quyền quyết định tài chính ở con người. Đây là ranh giới an toàn quan trọng trong bối cảnh hoàn tiền.')

doc.add_heading('2.2. Điểm cần thẩm định trước khi coi là sản phẩm vận hành',level=2)
para('Repository chứa fixture và dữ liệu demo; các tài khoản, giao dịch, ticket và kịch bản minh họa không đại diện cho hoạt động thực tế của ngân hàng hay ví điện tử. Trước triển khai thật cần xác minh nguồn dữ liệu, tích hợp API, bảo vệ dữ liệu cá nhân, kiểm soát quyền, xử lý sai lệch dữ liệu và kế hoạch giám sát. Việc có một cổng web hoặc agent không đồng nghĩa hệ thống đã có quyền truy cập hoặc khả năng thực hiện hoàn tiền thật.')

doc.add_heading('3. Dự án đối chiếu thứ nhất Visa Resolve',level=1)
para('Visa Resolve Online (VROL) được Visa mô tả là nền tảng quản lý toàn bộ vòng đời tranh chấp, phục vụ issuers, issuer processors, acquirers và acquirer processors; có giao diện người dùng và quyền truy cập qua API. Các dịch vụ liên quan cung cấp thêm khả năng trả lời thắc mắc giao dịch bằng receipt số và giảm tranh chấp không cần thiết [1].')
para('Visa Resolve/Verifi RESOLVE tập trung mạnh vào giải quyết pre-dispute: thương nhân thiết lập tiêu chí trong decision engine để xử lý một số trường hợp sớm; RDR tự động quyết định một số pre-dispute Visa, còn CDRN kết nối issuer và seller để xử lý case được chuyển tới. Trang Verifi mô tả RDR xử lý theo thời gian thực và CDRN giải quyết trong thời hạn tối đa 72 giờ theo chương trình [2]. Đây là mô tả nhà cung cấp về sản phẩm và điều kiện tham gia áp dụng; không nên hiểu mọi loại khiếu nại đều được giải quyết tự động.')

doc.add_heading('3.1. Điểm mạnh so với phạm vi của VinaPay',level=2)
for x in [
'Gắn với hạ tầng và quan hệ giữa issuer, acquirer, merchant và các bên xử lý thanh toán; đây là lợi thế hệ sinh thái mà một prototype độc lập chưa có.',
'Có khả năng quản lý nhiều bước của vòng đời tranh chấp và cung cấp giao diện/API cho tổ chức tham gia.',
'Giải quyết sớm pre-dispute theo quy tắc thương nhân định nghĩa, qua đó có thể tránh escalation thành chargeback trong các trường hợp thuộc chương trình.',
'Visa thông báo năm 2026 về Dispute Case Manager có AI để thống nhất quy trình across card networks; thông cáo nêu tình trạng khả dụng Bắc Mỹ trong năm 2026 [3]. Mức khả dụng cụ thể cần được xác nhận theo thị trường và hợp đồng.'
]: bullet(x)

doc.add_heading('3.2. Khác biệt và bài học cho VinaPay',level=2)
table(['Chiều so sánh','VinaPay','Visa Resolve / VROL'],[
('Khách hàng và nghiệp vụ','Mô phỏng luồng khiếu nại ví từ giao diện khách hàng tới nhân viên xử lý.','Hạ tầng dispute thanh toán phục vụ các tổ chức tham gia mạng thẻ; Resolve còn tập trung pre-dispute.'),
('Tự động hóa','AI hỗ trợ điều tra và RAG; phê duyệt tài chính được giữ lại cho nhân viên.','Một số luồng tiền tranh chấp có thể ra quyết định theo quy tắc và xử lý refund sớm.'),
('Tích hợp','Trong repo là API/backend và dữ liệu demo; chưa chứng minh kết nối đối tác thật.','Có giao diện và API; lợi thế đến từ mạng lưới participant và thông điệp thanh toán hiện hữu.'),
('Khả năng giải thích','Có thể gắn câu trả lời với tài liệu RAG và lưu dấu vết nội bộ.','Tài liệu sản phẩm nhấn mạnh quản lý quy trình, dữ liệu giao dịch và các dịch vụ thuộc hệ sinh thái.'),
('Bài học phù hợp','Bổ sung tuyến xử lý sớm, quy tắc rõ và cảnh báo khi case có thể giải quyết trước khi thành tranh chấp chính thức.','Không nên sao chép quy mô mạng thẻ; cần bắt đầu bằng tích hợp API sandbox/đối tác và SLA phù hợp ví điện tử.')
],[1.25,2.55,2.55],8.0)
para('Cải tiến có thể áp dụng cho VinaPay: xây dựng một tuyến phân loại “có thể giải quyết ngay / cần điều tra / cần đối soát”, dùng quy tắc minh bạch và chỉ tự động xử lý những trường hợp rủi ro thấp đã được kiểm chứng. Việc hoàn tiền tự động, nếu có, cần nằm ngoài phạm vi demo hiện tại và chỉ được đề xuất sau khi có kiểm soát hạn mức, đối soát trạng thái và quy trình khôi phục sai sót.')

doc.add_heading('4. Dự án đối chiếu thứ hai dispute-agent',level=1)
para('dispute-agent là thư viện và CLI Python mã nguồn mở cho phản hồi chargeback. Người dùng cung cấp reason code, bối cảnh giao dịch và bằng chứng hiện có; engine chuẩn hóa lý do, xác định các loại bằng chứng cần thiết, tính mức độ đầy đủ, liệt kê phần còn thiếu và gợi ý “fight” hay “accept”. Lớp LLM tùy chọn soạn narrative, nhưng phần quyết định cốt lõi là engine có quy tắc [4].')
para('README của repository mô tả mapping cho các nhóm như fraudulent, product_not_received, duplicate, subscription_canceled và credit_not_processed; yêu cầu bằng chứng có trọng số, cờ critical, phương án thay thế và hướng dẫn thu thập. Ngưỡng mặc định được nêu là đề xuất fight khi điểm ít nhất 0.55 và không còn thiếu mục critical. Công cụ chấp nhận cấu trúc dữ liệu tổng quát, Stripe và Razorpay nhưng loader không gọi mạng; phiên bản mô tả không upload hoặc nộp hồ sơ tới gateway [4].')

doc.add_heading('4.1. Điểm mạnh và giới hạn',level=2)
para('Điểm mạnh chính là tính tập trung và khả năng kiểm thử: evidence map, gap list và score có thể chạy ngoại tuyến, không cần API key; LLM chỉ là lớp bổ sung để diễn đạt phản hồi. Dự án phù hợp làm trợ lý cho nhóm merchant chuẩn bị representment, không phải hệ thống xử lý hồ sơ trực tiếp từ đầu đến cuối.')
para('Giới hạn do chính repository nêu: không lấy dispute trực tiếp từ Stripe/Razorpay, không upload tài liệu, không gọi API thanh toán và không theo dõi win rate. Vì vậy nó hữu ích như một engine phân tích/checklist hơn là một portal vận hành [4].')

doc.add_heading('4.2. So sánh nghiệp vụ với VinaPay',level=2)
table(['Chiều so sánh','VinaPay','dispute-agent'],[
('Use case','Tiếp nhận và điều phối khiếu nại giao dịch ví; đề xuất kết quả và phê duyệt nội bộ.','Chuẩn bị hồ sơ phản hồi chargeback dựa trên reason code và bằng chứng.'),
('Đối tượng người dùng','Khách hàng cuối, nhân viên phê duyệt, nhóm an ninh/kiểm soát.','Nhà phát triển hoặc nhân viên vận hành merchant; thao tác qua thư viện/CLI.'),
('Nguồn tri thức','Tài liệu chính sách được truy xuất qua RAG.','Reason-code evidence map có trọng số và critical requirements.'),
('Tính giải thích','Cần đảm bảo từng kết luận AI gắn với dữ kiện và điều khoản đúng.','Hiển thị điểm độ phủ, bằng chứng thiếu và tiêu chí fight/accept theo rule.'),
('Tác động hệ thống','Mô phỏng ticket, approval queue và audit; chưa có bằng chứng thanh toán thật.','Không gửi quyết định ra gateway; trả về plan và draft narrative.'),
('Bài học cho VinaPay','Bổ sung checklist evidence có trọng số và lý do thiếu, ngay trong hồ sơ nhân viên.','Có thể học cách tách engine quy tắc kiểm tra bằng chứng khỏi LLM soạn lời giải thích.')
],[1.25,2.55,2.55],8.0)

doc.add_heading('5. So sánh tổng hợp ba hệ thống',level=1)
table(['Tiêu chí','VinaPay','Visa Resolve','dispute-agent'],[
('Vai trò','Prototype quy trình khiếu nại ví.','Nền tảng thương mại gắn hệ sinh thái thẻ; có xử lý dispute/pre-dispute.','Thư viện/CLI hỗ trợ hồ sơ phản hồi chargeback.'),
('Bước giải quyết','Nhận khiếu nại, điều tra, tra cứu chính sách, duyệt và theo dõi.','Quản lý dispute và giải quyết một số pre-dispute qua quy tắc/tích hợp.','Chuẩn hóa lý do, tính độ đủ bằng chứng, gợi ý và soạn narrative.'),
('AI/rules','Agent workflow + RAG; con người phê duyệt quyết định tài chính.','Decisioning theo quy tắc cho luồng được hỗ trợ; các chức năng AI mới được Visa công bố riêng.','Rule engine xác định kết quả; LLM tùy chọn tạo nội dung phản hồi.'),
('Tích hợp thật','Chưa xác minh ngoài repo.','Sản phẩm triển khai qua Visa/participant, có UI/API.','Không có live API submission theo README.'),
('Bài học chính','Tích hợp workflow và HITL thành trải nghiệm thống nhất.','Học về giải quyết sớm, tích hợp mạng lưới và vận hành quy mô.','Học về checklist bằng chứng, điểm số và giải thích quyết định.')
],[1.05,1.9,1.9,1.9],7.5)

doc.add_heading('6. Điểm khác biệt và cải tiến đề xuất cho VinaPay',level=1)
doc.add_heading('6.1. Khác biệt có giá trị trong thiết kế hiện tại',level=2)
for x in [
'Kết nối trải nghiệm khách hàng với hàng chờ xử lý nội bộ trong cùng ứng dụng thay vì chỉ cung cấp công cụ phân tích cho một nhóm vận hành.',
'Đặt ranh giới HITL cho quyết định tiền: agent giúp chuẩn bị hồ sơ nhưng không được tự quyết định chi trả.',
'Kết hợp truy xuất chính sách với dữ kiện giao dịch để hướng tới câu trả lời có căn cứ, thay vì chỉ sinh một narrative từ reason code.'
]: bullet(x)
para('Các điểm này là khác biệt thiết kế thể hiện trong repository. Chúng chỉ trở thành “cải thiện” đã được chứng minh khi có tiêu chí đo lường và đánh giá so sánh trên cùng tập hồ sơ.')

doc.add_heading('6.2. Khoảng trống cần giải quyết',level=2)
for x in [
'Bằng chứng và giải thích: hồ sơ cần cho thấy dữ kiện nào được dùng, nguồn chính sách nào được truy hồi, mục nào còn thiếu và quy tắc nào dẫn tới nhánh xử lý.',
'Đánh giá định lượng: cần tách độ chính xác phân loại, chất lượng retrieval, tính đúng của citation, tỷ lệ chuyển người thật, thời gian xử lý và tỷ lệ đề xuất bị nhân viên sửa.',
'Độ tin cậy dữ liệu: fixture demo không thể đại diện phân bố thực; cần dữ liệu đã ẩn danh hoặc sinh tổng hợp theo kịch bản có kiểm soát và bộ test độc lập.',
'Tích hợp vận hành: cần hợp đồng API, xác thực, retry/idempotency, webhook, reconciliation và xử lý trạng thái bất đồng với đối tác.',
'Quản trị chính sách: lưu phiên bản nguồn, ngày hiệu lực, chủ sở hữu nội dung, lịch rà soát và cơ chế dừng truy vấn khi tài liệu không đủ căn cứ.'
]: bullet(x)

doc.add_heading('6.3. Lộ trình cải tiến gợi ý',level=2)
table(['Giai đoạn','Việc cần làm','Tiêu chí nghiệm thu gợi ý'],[
('1. Minh bạch hồ sơ','Thêm checklist evidence theo loại khiếu nại; hiển thị dữ kiện, đoạn chính sách, nguồn/version và lý do thiếu.','100% đề xuất trong bộ test có trace tới nguồn dữ kiện hoặc đánh dấu “không đủ căn cứ”; không tạo citation giả.'),
('2. Đánh giá offline','Tạo gold set theo từng loại case; đo intent/classification, retrieval recall/precision, citation correctness và quyết định workflow.','Báo cáo metric theo nhóm case; ngưỡng chấp nhận được nhóm nghiệp vụ phê duyệt trước khi pilot.'),
('3. Pilot có người giám sát','Chạy shadow mode với hồ sơ giả lập/đã ẩn danh, không tạo giao dịch tiền; nhân viên ghi lại đề xuất đúng/sai và lý do.','Không có hành động tài chính tự động; lỗi nghiêm trọng có cơ chế dừng; audit đầy đủ.'),
('4. Tích hợp giới hạn','Kết nối sandbox hoặc đối tác, xác minh webhook, đối soát snapshot và idempotency; mở rộng từng case rủi ro thấp.','Đối soát được trạng thái đầu-cuối, có rollback/escalation và phê duyệt vận hành.'),
('5. Mở rộng quyết định','Chỉ xem xét tự động hóa trường hợp hẹp sau khi đạt chỉ số, kiểm soát pháp lý và phê duyệt rủi ro.','Có giới hạn tiền, giám sát drift, sample review định kỳ và nút kill switch.')
],[1.05,2.75,2.85],7.8)
para('Các ngưỡng số cụ thể không được áp đặt trong báo cáo này vì cần xác định bằng baseline, yêu cầu pháp lý, khẩu vị rủi ro và dữ liệu pilot của tổ chức. Không nên lấy ngưỡng 0.55 trong dispute-agent làm chuẩn trực tiếp cho VinaPay: đó là cấu hình của một engine chargeback khác, trên tập reason/evidence khác.')

doc.add_heading('7. Kết luận',level=1)
para('Visa Resolve và dispute-agent cho thấy hai hướng giải quyết khác nhau. Visa giải quyết bài toán kết nối và vận hành dispute trong hệ sinh thái thanh toán, đặc biệt có các tuyến giải quyết pre-dispute. dispute-agent tập trung vào một nhiệm vụ hẹp hơn nhưng minh bạch: đánh giá bằng chứng và chuẩn bị hồ sơ chargeback. VinaPay nằm ở giữa hai hướng này về mặt ý tưởng: mô phỏng trải nghiệm xử lý nội bộ đầu-cuối, dùng AI/RAG để hỗ trợ nhân viên và giữ con người trong quyết định tài chính.')
para('Ưu tiên phát triển phù hợp nhất là đưa checklist bằng chứng và giải thích theo nguồn vào hồ sơ xử lý, sau đó chứng minh chất lượng retrieval và workflow bằng bộ dữ liệu đánh giá độc lập. Tích hợp thật và tự động hoàn tiền chỉ nên đến sau khi các kiểm soát dữ liệu, quyền hạn, đối soát và giám sát đã được xác minh.')

doc.add_heading('Nguồn tham khảo',level=1)
refs=[
('[1] Visa, “Visa Resolve Online” — phạm vi quản lý vòng đời dispute, đối tượng sử dụng, giao diện và API. ','https://www.visa.com/en-us/products/visa-resolve-online'),
('[2] Verifi, “Resolve Disputes with CDRN and RDR” — xử lý pre-dispute, RDR, CDRN và thông tin về thời gian xử lý. ','https://www.verifi.com/resolve-disputes.html'),
('[3] Visa Newsroom, “Visa Unveils New Services to Modernize Dispute Resolution Process” — công bố các dịch vụ AI và mốc availability được Visa nêu trong năm 2026. ','https://usa.visa.com/about-visa/newsroom/press-releases.releaseId.22261.html'),
('[4] opensyndicate/dispute-agent, README và mã nguồn — phạm vi, luồng, mapping reason/evidence, giới hạn không submit. ','https://github.com/opensyndicate/dispute-agent'),
('Nguồn nội bộ: VinaPay README.md; src/services/rag_service.py; frontend/app/; src/agents/ — dùng để mô tả thiết kế của project trong workspace. ',None)]
for label,url in refs:
 p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(.18); p.paragraph_format.first_line_indent=Inches(-.18); p.paragraph_format.space_after=Pt(5); p.add_run(label);
 if url: link(p,'Mở nguồn',url)
para('Thời điểm truy cập các nguồn web: 27/10/2026. Thông tin tính năng Visa là mô tả của nhà cung cấp; chức năng và khả năng tiếp cận có thể phụ thuộc quốc gia, tổ chức tham gia và hợp đồng.',italic=True)

doc.core_properties.title='Báo cáo so sánh VinaPay với các hệ thống xử lý tranh chấp giao dịch'
doc.core_properties.subject='Đối chiếu Visa Resolve và dispute-agent; đánh giá khác biệt và đề xuất cải tiến'
doc.core_properties.author='VinaPay Project'
doc.save(OUT)
print(OUT)


