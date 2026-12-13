from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(r"D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main")
FIG=ROOT/"tmp"/"report_build"; OUT=ROOT/"output"/"docx"/"Do_an_VinaPay_chi_tiet_70_trang.docx"; OUT.parent.mkdir(parents=True,exist_ok=True)
D=Document(); S=D.sections[0]
S.page_width=Cm(21); S.page_height=Cm(29.7); S.top_margin=Cm(2.3); S.bottom_margin=Cm(2.2); S.left_margin=Cm(3); S.right_margin=Cm(2); S.header_distance=Cm(1.1); S.footer_distance=Cm(1.1); S.different_first_page_header_footer=True
N=D.styles["Normal"]; N.font.name="Times New Roman"; N.font.size=Pt(12); N._element.rPr.rFonts.set(qn("w:eastAsia"),"Times New Roman"); N.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY; N.paragraph_format.line_spacing=1.22; N.paragraph_format.space_after=Pt(5); N.paragraph_format.first_line_indent=Cm(.65)
for name,size,col in [("Title",23,"17385D"),("Heading 1",16,"17385D"),("Heading 2",14,"17385D"),("Heading 3",12,"314E6E")]:
 st=D.styles[name]; st.font.name="Times New Roman"; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string(col); st._element.rPr.rFonts.set(qn("w:eastAsia"),"Times New Roman"); st.paragraph_format.keep_with_next=True; st.paragraph_format.space_before=Pt(10); st.paragraph_format.space_after=Pt(5)
def p(txt="",align=None,first=True,italic=False,bold=False):
 x=D.add_paragraph(); x.paragraph_format.first_line_indent=Cm(.65 if first else 0)
 if align is not None:x.alignment=align
 r=x.add_run(txt); r.italic=italic; r.bold=bold; return x
def h(txt,l=1):D.add_heading(txt,level=l)
def bullet(txt):
 x=D.add_paragraph(style="List Bullet"); x.paragraph_format.left_indent=Cm(.8); x.paragraph_format.first_line_indent=Cm(-.4); x.paragraph_format.space_after=Pt(3); x.add_run(txt)
def table(headers,rows,widths=None,fs=9.2):
 t=D.add_table(rows=1,cols=len(headers)); t.style="Table Grid"; t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
 for j,v in enumerate(headers):cell(t.rows[0].cells[j],v,True,"FFFFFF",fs,"17385D")
 pr=t.rows[0]._tr.get_or_add_trPr(); rep=OxmlElement("w:tblHeader"); rep.set(qn("w:val"),"true"); pr.append(rep)
 for i,row in enumerate(rows):
  cells=t.add_row().cells
  for j,v in enumerate(row):
   if i%2: shade(cells[j],"F0F4F8")
   cell(cells[j],str(v),False,"202830",fs)
 if widths:
  for row in t.rows:
   for j,w in enumerate(widths):row.cells[j].width=Cm(w)
 D.add_paragraph().paragraph_format.space_after=Pt(1)
def shade(c,color):
 sh=OxmlElement("w:shd");sh.set(qn("w:fill"),color);c._tc.get_or_add_tcPr().append(sh)
def cell(c,txt,bold,color,fs,fill=None,align=WD_ALIGN_PARAGRAPH.LEFT):
 c.text=""
 if fill:shade(c,fill)
 x=c.paragraphs[0];x.alignment=align;x.paragraph_format.first_line_indent=Cm(0);x.paragraph_format.space_after=Pt(1);x.paragraph_format.line_spacing=1.02
 r=x.add_run(txt);r.bold=bold;r.font.name="Times New Roman";r.font.size=Pt(fs);r.font.color.rgb=RGBColor.from_string(color);r._element.rPr.rFonts.set(qn("w:eastAsia"),"Times New Roman");c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
def fig(name,caption,width=15.3):
 x=D.add_paragraph();x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.paragraph_format.first_line_indent=Cm(0);x.paragraph_format.keep_together=True;x.add_run().add_picture(str(FIG/name),width=Cm(width))
 x=D.add_paragraph();x.alignment=WD_ALIGN_PARAGRAPH.CENTER;x.paragraph_format.first_line_indent=Cm(0);x.paragraph_format.space_after=Pt(6);r=x.add_run(caption);r.bold=True;r.italic=True;r.font.size=Pt(10)
def br():D.add_page_break()
H=S.header.paragraphs[0];H.alignment=WD_ALIGN_PARAGRAPH.RIGHT;H.paragraph_format.first_line_indent=Cm(0);rr=H.add_run("ĐỒ ÁN TỐT NGHIỆP  |  HỆ THỐNG XỬ LÝ KHIẾU NẠI");rr.font.size=Pt(9);rr.font.color.rgb=RGBColor(100,110,122)
F=S.footer.paragraphs[0];F.alignment=WD_ALIGN_PARAGRAPH.CENTER;F.paragraph_format.first_line_indent=Cm(0);ff=OxmlElement("w:fldSimple");ff.set(qn("w:instr"),"PAGE");F._p.append(ff);S.first_page_header.paragraphs[0].text="";S.first_page_footer.paragraphs[0].text=""

# Trang bìa theo bố cục đồ án tham khảo; thông tin cá nhân để trống.
for _ in range(2):p()
p("TRƯỜNG / HỌC VIỆN: ........................................................",WD_ALIGN_PARAGRAPH.CENTER,False,False,True)
p("KHOA / VIỆN: ........................................................................",WD_ALIGN_PARAGRAPH.CENTER,False,False,True)
for _ in range(2):p()
p("ĐỒ ÁN TỐT NGHIỆP",WD_ALIGN_PARAGRAPH.CENTER,False,False,True).runs[0].font.size=Pt(25)
p("XÂY DỰNG HỆ THỐNG TIẾP NHẬN VÀ XỬ LÝ\nKHIẾU NẠI GIAO DỊCH VÍ ĐIỆN TỬ\nỨNG DỤNG AI AGENT",WD_ALIGN_PARAGRAPH.CENTER,False,False,True).runs[0].font.size=Pt(20)
for _ in range(2):p()
for label in ["Giảng viên hướng dẫn","Sinh viên thực hiện","Lớp","Khóa","Hệ đào tạo"]:p(label+":  ................................................................",first=False,bold=True)
for _ in range(3):p()
p("..................................., tháng 11 năm 2026",WD_ALIGN_PARAGRAPH.CENTER,False,False,True);br()

h("LỜI CẢM ƠN")
p("Em xin chân thành cảm ơn các thầy cô đã trang bị cho em nền tảng kiến thức về công nghệ thông tin, phân tích hệ thống và phát triển phần mềm. Những kiến thức đó là cơ sở để em tiếp cận bài toán xử lý khiếu nại giao dịch và xây dựng sản phẩm trong đồ án này.")
p("Em xin cảm ơn giảng viên hướng dẫn vì những góp ý trong quá trình xác định phạm vi, lựa chọn phương pháp và hoàn thiện báo cáo. Em cũng cảm ơn gia đình, bạn bè và những người đã hỗ trợ, trao đổi cùng em trong quá trình thực hiện.")
p("Đồ án sử dụng một hệ thống phần mềm gồm giao diện web, API, dịch vụ nghiệp vụ, lưu trữ dữ liệu và các chức năng AI hỗ trợ. Do thời gian và nguồn lực có hạn, báo cáo tập trung mô tả phạm vi hiện có trong repository. Em mong nhận được ý kiến đóng góp để tiếp tục hoàn thiện sản phẩm và báo cáo.")
p("Em xin chân thành cảm ơn!",WD_ALIGN_PARAGRAPH.RIGHT,False)
p("..................................., tháng 11 năm 2026",WD_ALIGN_PARAGRAPH.RIGHT,False);br()
for title in ["GIẢNG VIÊN HƯỚNG DẪN","GIẢNG VIÊN PHẢN BIỆN"]:
 h("NHẬN XÉT VÀ ĐÁNH GIÁ");p("Của "+title.lower(),WD_ALIGN_PARAGRAPH.CENTER,False,True)
 for _ in range(11):p("........................................................................................................................................",first=False)
 p("Điểm: ........................................  Bằng chữ: ........................................................",first=False)
 p("Đồng ý / Không đồng ý cho sinh viên bảo vệ trước hội đồng.",first=False)
 p("Ngày ........ tháng ........ năm ........",WD_ALIGN_PARAGRAPH.RIGHT,False);p(title,WD_ALIGN_PARAGRAPH.RIGHT,False,False,True);p("(Ký và ghi rõ họ tên)",WD_ALIGN_PARAGRAPH.RIGHT,False,True)
 if title.endswith("DẪN"):br()
br();h("MỤC LỤC")
for title,indent in [
("LỜI CẢM ƠN",0),("NHẬN XÉT VÀ ĐÁNH GIÁ",0),("DANH MỤC HÌNH, DANH MỤC BẢNG",0),("LỜI MỞ ĐẦU",0),
("CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI VÀ CÔNG NGHỆ SỬ DỤNG",0),("1.1. Lý do chọn đề tài",1),("1.2. Mục tiêu và phạm vi",1),("1.3. Người dùng và giá trị hệ thống",1),("1.4. Công nghệ sử dụng",1),
("CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG",0),("2.1. Khảo sát yêu cầu hệ thống",1),("2.2. Use case và kịch bản",1),("2.3. Kiến trúc tổng thể",1),("2.4. Luồng xử lý nghiệp vụ",1),("2.5. Thiết kế dữ liệu",1),("2.6. Bảo mật và an toàn",1),
("CHƯƠNG 3. CÀI ĐẶT VÀ KẾT QUẢ TRIỂN KHAI",0),("3.1. Môi trường và cấu trúc",1),("3.2. Các phân hệ",1),("3.3. Nhóm API",1),("3.4. AI và truy hồi chính sách",1),("3.5. Kiểm thử và nghiệm thu",1),("3.6. Giới hạn và hướng phát triển",1),
("CHƯƠNG 4. ĐẶC TẢ CHI TIẾT CÁC CA SỬ DỤNG",0),("4.1–4.22. Kịch bản khách hàng, nhân viên và quản trị",1),
("CHƯƠNG 5. THIẾT KẾ DỮ LIỆU, WORKFLOW VÀ AN TOÀN",0),("5.1–5.18. Mô hình và bất biến hệ thống",1),
("CHƯƠNG 6. KIỂM THỬ, VẬN HÀNH VÀ QUẢN TRỊ RỦI RO",0),("6.1–6.12. Kế hoạch nghiệm thu theo tầng",1),
("KẾT LUẬN",0),("TÀI LIỆU THAM KHẢO",0),("PHỤ LỤC A. KỊCH BẢN NGHIỆM THU",0)]:
 x=p(title,first=False,bold=(indent==0));x.paragraph_format.left_indent=Cm(.6 if indent else 0);x.paragraph_format.space_after=Pt(2)
br()
h("DANH MỤC HÌNH")
for s in ["Hình 2.1. Các ca sử dụng chính","Hình 2.2. Kiến trúc tổng quan và ranh giới tin cậy","Hình 2.3. Luồng xử lý khiếu nại và kiểm soát tài chính","Hình 2.4. Mô hình dữ liệu nghiệp vụ rút gọn"]:p(s,first=False)
h("DANH MỤC BẢNG")
for s in ["Bảng 1.1. Công nghệ sử dụng","Bảng 2.1. Tác nhân và quyền hạn","Bảng 2.2. Yêu cầu chức năng","Bảng 2.3. Yêu cầu phi chức năng","Bảng 2.4. Tóm tắt ca sử dụng","Bảng 2.5. Nhóm dữ liệu nghiệp vụ","Bảng 3.1. Nhóm API chính","Bảng 3.2. Kế hoạch kiểm thử"]:p(s,first=False)
br();h("LỜI MỞ ĐẦU")
p("Giao dịch trên ví điện tử diễn ra nhanh và có thể liên quan đến nhiều hệ thống như ví người gửi, tài khoản người nhận, đơn vị chấp nhận thanh toán và đối tác trung gian. Khi phát sinh vấn đề, khách hàng cần quy trình rõ ràng để cung cấp thông tin, theo dõi tiến độ và nhận giải thích có căn cứ. Phía vận hành cần tập hợp dữ liệu giao dịch, phân loại nguyên nhân và xử lý hồ sơ nhất quán.")
p("Đồ án trình bày project VinaPay/ResolvePay, một hệ thống web mô phỏng việc tiếp nhận và điều phối khiếu nại giao dịch. Hệ thống kết hợp form chuẩn hóa, trợ lý AI cho hai tác vụ giới hạn, engine nghiệp vụ dạng đồ thị, công cụ điều tra chỉ đọc, quản lý phê duyệt và sổ cái. Thao tác ảnh hưởng đến tiền được tách khỏi bước điều tra: AI và engine không tự thực thi hoàn tiền; đề xuất phải qua người duyệt.")
p("Mục tiêu báo cáo là giải thích bài toán, phân tích tác nhân và yêu cầu, mô tả kiến trúc, mô hình dữ liệu, luồng nghiệp vụ, cách triển khai và phương pháp nghiệm thu. Báo cáo căn cứ vào mã nguồn, cấu hình dữ liệu và tài liệu trong repository tại thời điểm biên soạn. Thông tin cá nhân và đánh giá của cơ sở đào tạo được để trống để bổ sung khi nộp.")
h("Bố cục báo cáo",2);p("Chương 1 giới thiệu bài toán, mục tiêu, phạm vi và công nghệ. Chương 2 phân tích yêu cầu và thiết kế hệ thống. Chương 3 mô tả triển khai, các luồng chức năng, kiểm thử và giới hạn hiện tại. Phần cuối tổng kết kết quả và hướng phát triển.")

# CHƯƠNG 1
br();h("CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI VÀ CÔNG NGHỆ SỬ DỤNG")
h("1.1. Lý do chọn đề tài",2)
p("Khi số lượng giao dịch số tăng, việc tiếp nhận khiếu nại bằng trao đổi rời rạc dễ làm thiếu thông tin, khó truy vết và mất thời gian chuyển hồ sơ giữa các bộ phận. Một nền tảng tập trung có thể liên kết yêu cầu của khách với giao dịch, lưu quyết định và cung cấp hàng chờ xử lý cho nhân viên.")
p("AI tạo sinh có thể hỗ trợ hiểu mô tả tự nhiên và trả lời câu hỏi chính sách, nhưng không phù hợp để tự quyết định hoàn tiền hoặc tạo dữ liệu nghiệp vụ. Đề tài kết hợp mô hình ngôn ngữ ở khâu trợ giúp; dữ liệu sự thật, quy tắc quyết định, phân quyền và ghi sổ nằm trong service có cấu trúc. Cách tiếp cận này giới hạn quyền tác động tới tài sản.")
h("1.2. Mục tiêu và phạm vi",2)
for s in ["Xây dựng cổng khách hàng để xác thực, gửi khiếu nại, theo dõi hồ sơ và sử dụng trợ lý AI có giới hạn.","Xây dựng cổng nhân viên để xem hồ sơ, xử lý thủ công, phê duyệt đề xuất và kiểm tra audit theo quyền.","Điều phối điều tra bằng workflow có phiên bản và tool đọc dữ liệu giao dịch, lịch sử, đối tác, trùng lặp và rủi ro.","Bảo đảm hoàn tiền chỉ xảy ra sau phê duyệt; kiểm tra idempotency, snapshot và ledger trước khi ghi nhận.","Lưu hội thoại, ticket, proposal, quyết định và audit để truy vết sau khi dịch vụ khởi động lại."]:bullet(s)
p("Project hiện là hệ thống mô phỏng có thể chạy local bằng SQLite hoặc qua Docker với PostgreSQL. Tích hợp rail ngân hàng thật, OCR, hoàn tiền tự động không có người duyệt và soạn workflow bằng ngôn ngữ tự nhiên nằm ngoài phạm vi [1][2].")
h("1.3. Người dùng và giá trị hệ thống",2)
table(["Nhóm","Nhu cầu","Giá trị"],[
("Khách hàng","Gửi thông tin, theo dõi tiến độ, nhận giải thích có căn cứ.","Form chuẩn; tra cứu trạng thái; chat gắn ticket."),
("Nhân viên xử lý","Có dữ liệu giao dịch và lịch sử để phân loại, yêu cầu bổ sung hoặc xử lý thủ công.","Hàng chờ, decision trace, transcript và activity log."),
("Người phê duyệt","Ra quyết định đúng hạn mức và lưu lý do.","Hàng chờ theo cấp, RBAC, nhật ký và tái kiểm trước thực thi."),
("Quản trị workflow","Thay đổi luật có kiểm soát, mô phỏng tác động.","Draft, validate, simulate, submit, approve, activate và rollback.")],[3,6.2,6.1])
h("1.4. Công nghệ sử dụng",2)
table(["Lớp","Công nghệ theo repository","Vai trò"],[
("Giao diện","React 19, TypeScript, Vinext/Vite","Cổng khách và nhân viên; tích hợp backend qua API seam."),
("Backend","Python 3.11+, FastAPI, Pydantic","REST API, xác thực, validation và nghiệp vụ."),
("Agent workflow","LangGraph, LangChain","StateGraph; facts từ tool cho rule engine."),
("Persistence","SQLAlchemy, SQLite / PostgreSQL 16","Lưu khách, giao dịch, ticket, ledger và audit."),
("Tìm kiếm chính sách","ChromaDB persistent + BM25","Truy hồi vector kết hợp từ khóa."),
("LLM","Mistral, OpenAI, Gemini theo cấu hình","Hỗ trợ phân loại/hỏi đáp; fallback có kiểm soát."),
("Vận hành","Docker Compose, Ruff, mypy, pytest, Vitest, CI","Đóng gói và kiểm tra chất lượng.")],[2.8,5.4,6.7])
# CHƯƠNG 2
br();h("CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG")
h("2.1. Khảo sát yêu cầu hệ thống",2);h("2.1.1. Phạm vi nghiệp vụ",3)
p("Hệ thống xử lý năm nhóm khiếu nại: chuyển nhầm người nhận, tiền chưa về, trừ tiền hai lần, yêu cầu hoàn tiền dịch vụ và vấn đề khác. Nhóm ngoài luồng chuẩn cần mô tả và chuyển sang hàng chờ nhân viên thay vì ép phân loại tự động [4].")
h("2.1.2. Tác nhân và quyền hạn",3)
table(["Tác nhân","Quyền và trách nhiệm","Giới hạn"],[
("Khách hàng","Xác thực; xem giao dịch của mình; tạo/theo dõi/khiếu nại lại ticket; chat và hỏi chính sách.","Không đọc dữ liệu khách khác; không quyết định hoặc thực thi hoàn tiền."),
("Nhân viên xử lý","Xem hồ sơ, transcript, evidence; yêu cầu thêm thông tin; xử lý thủ công.","Quyền tùy role và phạm vi."),
("Người duyệt L1–L4","Duyệt, từ chối, sửa số tiền hoặc yêu cầu thông tin theo cấp.","Không vượt tier; một số cấp yêu cầu ghi chú/duyệt kép."),
("Security officer","Xử lý hồ sơ có dấu hiệu gian lận.","Vai trò riêng với duyệt tiền thường."),
("Workflow editor/admin","Soạn, validate, mô phỏng và trình duyệt version.","Người soạn không tự phê duyệt/kích hoạt.")],[2.8,7,5.5])
h("2.1.3. Yêu cầu chức năng",3)
table(["Mã","Yêu cầu","Kết quả"],[
("FR-01","Xác thực khách OTP và nhân viên.","Phiên hợp lệ, gắn danh tính/vai trò."),
("FR-02","Tạo khiếu nại từ giao dịch được chọn.","Kiểm owner, trường bắt buộc và tạo ticket."),
("FR-03","Hỗ trợ tiếp nhận qua hội thoại và NLU.","NLU đề xuất nhãn; khách xác nhận trước khi vào form."),
("FR-04","Điều tra và phân loại theo workflow.","Tool chỉ đọc trả facts; lưu căn cứ và trạng thái."),
("FR-05","Trả lời câu hỏi chính sách.","Chỉ trả lời trong phạm vi, có citation từ nguồn."),
("FR-06","Theo dõi ticket và hội thoại.","Hiển thị trạng thái; khóa chat khi cần."),
("FR-07","Đề xuất và phê duyệt xử lý tài chính.","Định tuyến theo tier; thực thi sau duyệt."),
("FR-08","Lưu audit và decision trace.","Truy lại thao tác, actor và kết quả."),
("FR-09","Quản lý workflow version.","Validate, dry-run, duyệt, activate, rollback.")],[1.3,6.3,7.7])
h("2.1.4. Yêu cầu phi chức năng",3)
table(["Nhóm","Yêu cầu thiết kế"],[
("Bảo mật","Owner guard; RBAC; production từ chối secret mặc định; giới hạn context gửi LLM."),
("Toàn vẹn","Refund kiểm snapshot/idempotency; ledger kép; transcript/audit append-only."),
("Sẵn sàng","Form và rule engine vẫn hoạt động khi LLM lỗi; fallback có nguồn."),
("Truy vết","Ticket ghim workflow version; log quyết định liên kết hồ sơ."),
("Kiểm thử","Unit/service, API, UI, E2E, PostgreSQL và build container."),
("Bảo trì","Schema, workflow, chính sách và giao diện chia module; luật version hóa.")],[3,12.3])
h("2.2. Use case và kịch bản",2);h("2.2.1. Use case tổng quan",3)
fig("usecase.png","Hình 2.1. Các ca sử dụng chính")
p("Khách dùng chức năng tiếp nhận và tra cứu; nhân viên tham gia điều tra, xử lý thủ công và phê duyệt. Quản trị workflow hoạt động trên trục riêng. AI hỗ trợ trao đổi nhưng không thay bước xác nhận của khách hoặc quyền quyết định của nhân viên.")
h("2.2.2. Tóm tắt kịch bản",3)
table(["Use case","Tác nhân","Tiền điều kiện","Luồng chính và hậu điều kiện"],[
("Đăng nhập","Khách/NV","Có thông tin hợp lệ.","Xác thực OTP/passcode; backend cấp phiên; sai thông tin thì không cấp quyền."),
("Tạo khiếu nại","Khách","Phiên hợp lệ; giao dịch thuộc khách.","Chọn giao dịch/lý do; API kiểm ownership và tạo ticket."),
("Trợ lý phân loại","Khách","Có mô tả.","Trả nhãn/confidence/evidence; khách xác nhận; form tạo ticket."),
("Hỏi chính sách","Khách","Có câu hỏi.","Kiểm phạm vi, truy hồi nguồn và citation; ngoài phạm vi thì từ chối."),
("Theo dõi","Khách","Ticket thuộc phiên.","Owner guard; trả nhãn trạng thái, timeline và căn cứ được phép."),
("Duyệt đề xuất","NV đúng cấp","Proposal chờ duyệt.","Kiểm role/tier; ghi quyết định; duyệt cuối mới chuyển thực thi."),
("Thực thi refund","Service nội bộ","Proposal hợp lệ, idempotency mới.","Tái kiểm snapshot/quyền; ghi bút toán cân bằng hoặc dừng."),
("Thay đổi workflow","Editor/approver","Bản nháp.","Validate, simulate, submit/sign, người khác duyệt, activate/rollback.")],[2.2,2.1,3.5,7.8],8.7)
h("2.3. Kiến trúc tổng thể",2);fig("architecture.png","Hình 2.2. Kiến trúc tổng quan và ranh giới tin cậy")
p("Frontend là lớp trình bày; backend giữ kiểm tra quyền và nghiệp vụ. API FastAPI gọi engine điều tra với tool đọc dữ liệu; trợ lý AI/RAG có phạm vi riêng. Dữ liệu lưu SQLite local hoặc PostgreSQL theo cấu hình [2][3].")
p("Ranh giới quan trọng nằm giữa đề xuất và ghi sổ. Đồ thị điều tra không gọi thẳng thực thi. Service phê duyệt/thực thi kiểm tra quyền, trạng thái, snapshot và idempotency trước khi ghi ledger [2][5].")
h("2.4. Luồng xử lý nghiệp vụ",2);fig("workflow.png","Hình 2.3. Luồng xử lý khiếu nại và kiểm soát tài chính")
h("2.4.1. Tiếp nhận và điều tra",3)
for s in ["Khách chọn giao dịch và nhóm khiếu nại trên form; trợ lý có thể đề xuất nhãn nhưng không tự chọn giao dịch hoặc tạo ticket.","API xác thực người gửi, kiểm tra giao dịch thuộc khách và dữ liệu đầu vào; ticket được lưu trước khi engine xử lý.","Engine nạp facts từ tool về trạng thái, lịch sử, trùng lặp, đối tác và tín hiệu rủi ro. Workflow version gắn ticket quyết định nhánh tiếp theo.","Kết quả có thể là đề xuất, chờ đối tác/merchant, chuyển nhân viên, từ chối hoặc không cần hành động; trạng thái đi kèm trace/audit."]:
 x=D.add_paragraph(style="List Number");x.paragraph_format.left_indent=Cm(.8);x.paragraph_format.first_line_indent=Cm(-.4);x.add_run(s)
h("2.4.2. Phê duyệt và thực thi",3)
p("Proposal lưu số tiền, tier và snapshot giao dịch. Người duyệt thao tác theo quyền. Ở bước thực thi, hệ thống kiểm snapshot để tránh dùng dữ liệu cũ, dùng idempotency ngăn ghi trùng và tạo bút toán DEBIT/CREDIT cân bằng. Nếu điều kiện thay đổi, thao tác dừng để xem xét lại [2][5].")
h("2.4.3. Hội thoại",3)
p("Conversation có thể tồn tại trước ticket; mỗi ticket tối đa một thread. Transcript nối thêm, không sửa/xóa. Khi hồ sơ chờ xử lý, service khóa thread; thread kết thúc không mở lại. Tóm tắt AI không thay thế transcript hoặc audit gốc [1][6].")
h("2.5. Thiết kế dữ liệu",2);fig("er.png","Hình 2.4. Mô hình dữ liệu nghiệp vụ rút gọn")
table(["Thực thể","Trường/quan hệ","Vai trò"],[
("Customer, Account","customer_id, account_id, balance","Danh tính và tài khoản ví."),
("Transaction","tx_id, owner_id, amount, status, created_at","Giao dịch và trạng thái."),
("Ticket","ticket_id, customer_id, tx_id, category, state","Vòng đời khiếu nại."),
("Proposal, ApprovalChain","proposal/ticket, amount, status, decision","Đề xuất và lịch sử phê duyệt."),
("LedgerEntry","journal, account, tx, direction, amount","Bút toán bất biến, cân bằng theo journal."),
("Conversation, Message","conversation, ticket, phase, role, content","Transcript và trạng thái hội thoại."),
("ActivityLog, DecisionTrace","actor, action, event, evidence","Vết vận hành và căn cứ."),
("WorkflowVersion, Policy","version, hiệu lực, rule/source","Luật điều phối và căn cứ chính sách.")],[3.1,6.3,5.9])
p("Khóa ngoại nối khách với tài khoản, giao dịch và ticket; proposal gắn ticket; ledger gắn tài khoản và có thể tham chiếu giao dịch. Conversation gắn ticket khi hội thoại trở thành hồ sơ. Workflow version lưu theo ticket để bảo toàn ý nghĩa quyết định lịch sử.")
h("2.6. Bảo mật và an toàn",2)
table(["Bất biến","Cách thực thi","Ý nghĩa"],[
("Owner guard","Kiểm tra customer_id/owner_id ở API/service.","Khách không đọc hồ sơ người khác."),
("RBAC và tier","Phiên nhân viên có role; backend kiểm tra thẩm quyền.","Không nâng quyền từ UI hoặc duyệt vượt cấp."),
("AI giới hạn quyền","NLU đề xuất; RAG lấy nguồn; engine quyết định.","Model không tự tạo ticket, tiền hoặc evidence."),
("HITL bắt buộc","Tách node proposal khỏi service execute.","Không hoàn tiền tự động từ câu trả lời AI."),
("Idempotency/snapshot","Tái kiểm khóa và trạng thái giao dịch.","Chặn hoàn tiền trùng hoặc dữ liệu lỗi thời."),
("Audit append-only","Lưu activity, approval chain, message.","Hỗ trợ điều tra và giải trình.")],[3,6.2,6.1])
h("2.7. Kết luận chương",2)
p("Thiết kế phân biệt vai trò khách, nhân viên và quản trị; tách điều tra khỏi quyết định tài chính; liên kết ticket, proposal, ledger, hội thoại và audit. Ranh giới an toàn được thực thi trong backend, không phụ thuộc riêng vào lời nhắc cho mô hình [1][2][4].")

# CHƯƠNG 3
br();h("CHƯƠNG 3. CÀI ĐẶT VÀ KẾT QUẢ TRIỂN KHAI",1)
h("3.1. Môi trường và cấu trúc",2)
p("Backend nằm trong src/api, src/agents, src/services và src/models. Giao diện nằm trong frontend/app theo route khách hàng, nhân viên và feature. Thư mục data chứa workflow version, tham số, seed và nguồn chính sách. Kiểm thử nằm trong tests/ và frontend/tests/ [1][3][7].")
table(["Thành phần","Công cụ","Cách chạy"],[
("Backend","Python 3.11+, FastAPI, SQLAlchemy, LangGraph","Local hoặc backend service trong Docker Compose."),
("Frontend","Node.js 22+, React 19, TypeScript, Vinext/Vite","Build và serve theo cấu hình frontend."),
("Database","SQLite local; PostgreSQL 16","DATABASE_URL; khởi tạo/seed bằng service dự án."),
("Vector index","ChromaDB persistent + BM25","Lập chỉ mục tài liệu Markdown chính sách."),
("Triển khai","Docker Compose; frontend/backend/database","Khởi chạy stack local theo hướng dẫn repository.")],[2.7,5.7,6.9])
h("3.2. Các phân hệ",2);h("3.2.1. Cổng khách hàng",3)
p("Route khách hàng gồm trang ví, xác thực, form khiếu nại, theo dõi ticket, chat và trợ lý. API seam tập trung việc gọi backend và chuyển lỗi thành thông báo dễ hiểu. Form là đường tạo khiếu nại chính thức, không phụ thuộc provider LLM [1][8].")
h("3.2.2. Cổng nhân viên",3)
p("Cổng nhân viên cung cấp danh sách và chi tiết hồ sơ, evidence/hội thoại, xử lý thủ công, hàng chờ phê duyệt, audit và quản trị workflow. Backend tiếp tục kiểm quyền ở API/service thay vì tin dữ liệu từ trình duyệt [2][8].")
h("3.2.3. Backend và workflow",3)
p("Router FastAPI phụ trách auth, complaints, tickets, proposals, approval queue, policy, assistant, conversation và workflow. Agent graph gọi tool lấy trạng thái giao dịch, lịch sử, trùng lặp, đối tác và fraud signal. Facts được kiểm tra trước khi tạo trace hoặc proposal. LLM chỉ dùng cho triage và hỏi đáp chính sách [3][4].")
h("3.2.4. Quản lý workflow version",3)
p("Workflow đi qua draft, validate, simulate, submit, approve và activate; người viết tách khỏi người duyệt. Ticket lưu version đã dùng để thay đổi rule không diễn giải lại hồ sơ cũ [2][4].")
h("3.3. Nhóm API",2)
table(["Nhóm","Ví dụ endpoint","Chức năng"],[
("Xác thực","POST /api/v1/auth/verify; /auth/staff/login","Xác thực khách/nhân viên."),
("Ví/giao dịch","/wallet/transactions; POST /transfers; /payments","Tra cứu và mô phỏng giao dịch."),
("Khiếu nại","POST /complaints; GET /tickets/{id}; /appeal","Tạo, theo dõi, khiếu nại lại."),
("Phê duyệt","/approval-queue; /proposals/{id}/approve|reject","Hàng chờ và quyết định theo quyền."),
("Thực thi nội bộ","/internal/proposals/{id}/execute","Thực thi sau duyệt và kiểm lại."),
("AI/chính sách","/assistant/complaint-triage; /policy-question; /policies/search","Đề xuất nhãn; trả lời có nguồn."),
("Hội thoại","/conversations; /messages; /tickets/{id}/conversation","Transcript và tin nhắn theo quyền."),
("Workflow","/workflow/versions/*; /workflows/*; /workflow/params","Version, mô phỏng và cấu hình.")],[2.5,7.1,5.7],8.8)
p("Schema cụ thể được định nghĩa bởi router/Pydantic và OpenAPI khi backend chạy. Bảng này phân nhóm theo nghiệp vụ, không thay tài liệu API sinh từ ứng dụng [3].")
h("3.4. AI và truy hồi chính sách",2)
p("Complaint triage nhận mô tả và trả nhãn, confidence, evidence cùng câu xác nhận. Service kiểm tra nhãn trong tập đóng và dùng simulation fallback khi không có provider. Khách vẫn phải xác nhận và tạo ticket qua form. Policy question được giới hạn vào quy trình/chính sách; tài liệu được chunk và truy hồi lai bằng BM25 và ChromaDB. Citation được lấy từ nguồn, không coi nội dung model là evidence [5].")
h("3.5. Kiểm thử và nghiệm thu",2)
p("Tài liệu dự án xác định các lớp unit/service, API, UI, E2E smoke, tương thích PostgreSQL và build Docker. Kiểm thử nên tập trung vào bất biến an toàn và luồng nghiệp vụ thay vì so khớp nguyên văn câu do LLM sinh [7]. Báo cáo mô tả kế hoạch kiểm thử; không đưa số pass rate hoặc coverage do chưa có lần chạy nghiệm thu được ghi nhận khi biên soạn.")
table(["Lớp","Phạm vi","Bằng chứng cần lưu"],[
("Unit/service","Rule, ledger, owner guard, workflow, LLM fallback.","Kết quả pytest và danh sách case."),
("API","Auth, schema, RBAC, ticket/proposal.","Response cho tình huống hợp lệ và bị chặn."),
("UI","Điều hướng, form, khóa chat, lỗi.","Vitest và ảnh trạng thái đại diện."),
("E2E smoke","Tạo ticket, dispatch, proposal, luồng nhân viên.","Log smoke có mã hồ sơ và trạng thái."),
("PostgreSQL","Enum/upsert và khởi tạo dữ liệu.","Kết quả job CI tương thích."),
("Build","Hai image và route frontend.","Kết quả CI/Docker Compose.")],[2.7,6.1,6.5])
h("3.6. Giới hạn và hướng phát triển",2)
p("Project là demo mô phỏng: trạng thái đối tác và một số giao dịch được seed; chưa kết nối rail ngân hàng thật. Provider LLM phụ thuộc cấu hình và fallback có thể trả simulation; kết quả AI không phải cam kết vận hành. Quản lý luật dùng giao diện workflow, chưa có soạn rule bằng ngôn ngữ tự nhiên [1][2][5].")
for s in ["Tích hợp sandbox đối tác trước khi kết nối thật; xây đối soát và xử lý timeout có idempotency.","Bổ sung quản trị danh tính, MFA, secret management và rà soát bảo mật trước khi dùng dữ liệu thật.","Đánh giá NLU/RAG bằng tập dữ liệu gán nhãn; đo độ đúng nhãn, citation và tỷ lệ fallback.","Tăng cường giám sát ledger và quy trình khôi phục; không tự sửa lịch sử sổ.","Bổ sung screenshot giao diện đã chạy và báo cáo E2E trên môi trường sạch cho hồ sơ bảo vệ."]:bullet(s)
h("3.7. Kết luận chương",2)
p("Repository có các phân hệ cốt lõi cho tiếp nhận khiếu nại, điều tra, AI hỗ trợ, phê duyệt, hội thoại và workflow. Thiết kế nhấn mạnh kiểm tra ở backend, dữ liệu có nguồn, người duyệt trước khi ghi tiền và audit truy vết. Trước khi vận hành thật cần hoàn thiện tích hợp đối tác, bảo mật, kiểm thử định lượng và bằng chứng triển khai.")

exec(compile((ROOT/"tmp"/"report_expansion.py").read_text(encoding="utf-8"),"report_expansion.py","exec"))
br();h("KẾT LUẬN")
p("Đồ án mô tả hệ thống xử lý khiếu nại ví điện tử từ góc nhìn phần mềm, kết nối khách hàng, nhân viên, workflow điều tra và phê duyệt trong cùng vòng đời hồ sơ. Dữ liệu giao dịch và ticket liên kết; quyết định truy được về đầu vào, trạng thái và người thao tác.")
p("Thiết kế giới hạn AI: trợ lý giúp diễn đạt vấn đề và tra cứu chính sách, nhưng không tự tạo ticket, đặt số tiền hay ra quyết định tài chính. Engine dùng facts từ tool; đề xuất cần người đúng thẩm quyền; thực thi kiểm snapshot, idempotency và ledger kép. Owner guard, RBAC, version workflow và audit tạo các lớp kiểm soát ở backend.")
p("Project hiện là demo với dữ liệu mô phỏng; báo cáo không khẳng định hiệu quả định lượng hoặc kết quả nghiệm thu chưa đo. Hướng tiếp theo là kết nối sandbox, kiểm định AI, hoàn thiện bảo mật và thu thập bằng chứng E2E.")
br();h("TÀI LIỆU THAM KHẢO")
for s in ["[1] Project VinaPay/ResolvePay, README.md và ARCHITECTURE.md, repository tại thời điểm biên soạn.","[2] Project, docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md và 02-kien-truc-va-quyet-dinh.md.","[3] Project, docs/03-ky-thuat/01-tech-stack.md và 02-api-du-lieu-va-bao-mat.md.","[4] Project, docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md và 02-giao-dich-va-workflow.md.","[5] Project, docs/03-ky-thuat/03-ai-rag-va-quan-sat.md; src/agents/ và src/services/.","[6] Project, src/models/conversation.py; src/models/ledger.py; src/models/ticket.py.","[7] Project, docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md; tests/ và frontend/tests/.","[8] Project, frontend/app/ và src/api/, các route và service hiện hành.","[9] Đồ án tốt nghiệp do người dùng cung cấp, Do an Nguyen Hoai Linh D19 HTTT.pdf, tham khảo bố cục và thứ tự phần."]:p(s,first=False)
br();h("PHỤ LỤC A. KỊCH BẢN NGHIỆM THU ĐỀ XUẤT")
table(["Mã","Kịch bản","Điều kiện đạt"],[
("AT-01","Khách truy cập ticket/giao dịch người khác.","Backend từ chối và không làm lộ dữ liệu."),
("AT-02","Trợ lý đề xuất nhãn khiếu nại.","Nhãn hợp lệ; ticket chỉ tạo sau xác nhận/form."),
("AT-03","Hỏi ngoài phạm vi chính sách.","Từ chối; không tạo citation giả."),
("AT-04","Transaction đổi trước thực thi proposal.","Snapshot mismatch chặn ledger."),
("AT-05","Gửi lặp thực thi cùng idempotency key.","Không ghi refund lần hai."),
("AT-06","Nhân viên duyệt vượt cấp.","RBAC/tier guard từ chối."),
("AT-07","Ticket vào trạng thái chờ.","Conversation khóa và giải thích chờ ai/SLA."),
("AT-08","Khởi động lại sau khi tạo ticket/proposal.","Persistence nạp lại đúng."),
("AT-09","Kích hoạt workflow version mới.","Ticket cũ giữ version cũ."),
("AT-10","Ledger journal sau refund.","Tổng DEBIT bằng CREDIT; số dư khớp.")],[1.4,7,6.9])
p("Đây là danh sách gợi ý rút ra từ bất biến của project; cần chạy trên môi trường cấu hình và lưu output trước khi ghi kết quả kiểm thử chính thức.",first=False,italic=True)
D.core_properties.title="Xây dựng hệ thống tiếp nhận và xử lý khiếu nại giao dịch ví điện tử ứng dụng AI Agent";D.core_properties.subject="Đồ án tốt nghiệp dựa trên project VinaPay/ResolvePay";D.core_properties.author="";D.core_properties.keywords="VinaPay, ResolvePay, AI Agent, FastAPI, LangGraph"
D.save(OUT);print(OUT)
