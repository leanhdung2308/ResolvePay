from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
    PageBreak, Table, TableStyle, KeepTogether, HRFlowable)
from reportlab.lib.colors import HexColor
from xml.sax.saxutils import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "pdf" / "VinaPay_Ho_so_3_giai_doan_nghien_cuu.pdf"
FONT = Path("C:/Windows/Fonts/arial.ttf")
FONT_BOLD = Path("C:/Windows/Fonts/arialbd.ttf")
pdfmetrics.registerFont(TTFont("ArialVN", str(FONT)))
pdfmetrics.registerFont(TTFont("ArialVN-Bold", str(FONT_BOLD)))
pdfmetrics.registerFontFamily("ArialVN", normal="ArialVN", bold="ArialVN-Bold", italic="ArialVN", boldItalic="ArialVN-Bold")

NAVY = HexColor("#173B57")
BLUE = HexColor("#23789A")
PALE = HexColor("#EAF3F7")
INK = HexColor("#20313D")
MUTED = HexColor("#5C6B73")
GOLD = HexColor("#E5A63B")
GREEN = HexColor("#347A68")

class Report(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(19*mm, 18*mm, A4[0]-38*mm, A4[1]-36*mm, id="normal", leftPadding=0, rightPadding=0, topPadding=2*mm, bottomPadding=2*mm)
        self.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=self.decorate)])
    def decorate(self, canvas, doc):
        canvas.saveState()
        w, h = A4
        if doc.page == 1:
            canvas.setFillColor(NAVY); canvas.rect(0, h-12*mm, w, 12*mm, fill=1, stroke=0)
        else:
            canvas.setStrokeColor(HexColor("#D9E3E8")); canvas.line(19*mm, h-13*mm, w-19*mm, h-13*mm)
            canvas.setFont("ArialVN", 8); canvas.setFillColor(MUTED)
            canvas.drawString(19*mm, h-10*mm, "VINAPAY | HỒ SƠ ĐỀ XUẤT NGHIÊN CỨU")
        canvas.setStrokeColor(HexColor("#D9E3E8")); canvas.line(19*mm, 13*mm, w-19*mm, 13*mm)
        canvas.setFont("ArialVN", 8); canvas.setFillColor(MUTED)
        canvas.drawString(19*mm, 8*mm, "Tài liệu tổng hợp từ repo VinaPay và nguồn tham khảo được liệt kê")
        canvas.drawRightString(w-19*mm, 8*mm, f"{doc.page}")
        canvas.restoreState()

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitleVN", fontName="ArialVN-Bold", fontSize=27, leading=33, textColor=NAVY, alignment=TA_LEFT, spaceAfter=8*mm))
styles.add(ParagraphStyle(name="CoverSubVN", fontName="ArialVN", fontSize=13, leading=19, textColor=BLUE, spaceAfter=7*mm))
styles.add(ParagraphStyle(name="H1VN", fontName="ArialVN-Bold", fontSize=19, leading=25, textColor=NAVY, spaceBefore=2*mm, spaceAfter=5*mm, keepWithNext=True))
styles.add(ParagraphStyle(name="H2VN", fontName="ArialVN-Bold", fontSize=13, leading=18, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=True))
styles.add(ParagraphStyle(name="H3VN", fontName="ArialVN-Bold", fontSize=10.5, leading=15, textColor=GREEN, spaceBefore=2*mm, spaceAfter=1.5*mm, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyVN", fontName="ArialVN", fontSize=9.4, leading=14.2, textColor=INK, spaceAfter=2.4*mm, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="SmallVN", fontName="ArialVN", fontSize=8, leading=11.2, textColor=INK, spaceAfter=1*mm))
styles.add(ParagraphStyle(name="TinyVN", fontName="ArialVN", fontSize=7, leading=9, textColor=INK))
styles.add(ParagraphStyle(name="CalloutVN", fontName="ArialVN-Bold", fontSize=10, leading=15, textColor=NAVY, backColor=PALE, borderColor=BLUE, borderWidth=0.6, borderPadding=8, spaceBefore=2*mm, spaceAfter=4*mm))
styles.add(ParagraphStyle(name="CenterVN", fontName="ArialVN", fontSize=9, leading=13, alignment=TA_CENTER, textColor=INK))
styles.add(ParagraphStyle(name="TableHeadVN", fontName="ArialVN-Bold", fontSize=8, leading=10, textColor=colors.white))
styles.add(ParagraphStyle(name="RefVN", fontName="ArialVN", fontSize=8, leading=11, textColor=INK, leftIndent=4*mm, firstLineIndent=-4*mm, spaceAfter=2*mm, wordWrap="CJK"))

def P(text, style="BodyVN"):
    return Paragraph(text, styles[style])
def bullets(items):
    return [Paragraph("• " + item, styles["BodyVN"]) for item in items]
def table(rows, widths, font=7.7):
    cooked=[]
    for ri,row in enumerate(rows):
        cooked.append([Paragraph(str(c), styles["TableHeadVN"] if ri==0 else ParagraphStyle(f"cell{ri}", parent=styles["SmallVN"], fontSize=font, leading=font+2)) for c in row])
    t=Table(cooked, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),NAVY),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),0.35,HexColor("#CAD7DE")),("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,HexColor("#F5F8FA")]),
    ]))
    return t

story=[]
story += [Spacer(1,20*mm), P("HỒ SƠ ĐỀ XUẤT NGHIÊN CỨU", "CoverSubVN"),
          P("Hệ thống hỗ trợ tiếp nhận và xử lý khiếu nại giao dịch ví điện tử VinaPay bằng AI có kiểm soát", "CoverTitleVN"),
          HRFlowable(width="100%", thickness=2, color=GOLD, spaceBefore=1*mm, spaceAfter=7*mm),
          P("Tổng hợp ba giai đoạn: đề cương, tổng quan tài liệu và phương pháp thực hiện", "CoverSubVN"),
          P("Tài liệu nền để hoàn thiện hồ sơ học thuật và thuyết trình dự án. Nội dung được xây dựng từ mã nguồn, tài liệu nghiệp vụ, kiến trúc và kiểm thử hiện có trong repo; các mục được ghi là đề xuất cần được giảng viên/hội đồng xác nhận.", "BodyVN"),
          Spacer(1,12*mm), P("PHIÊN BẢN 1.0  |  09/10/2026", "SmallVN"),
          P("Phạm vi thực tế: bản demo; chưa kết nối đường thanh toán hoặc ngân hàng thật.", "CalloutVN"), PageBreak()]

story += [P("Hướng dẫn đọc và kết luận nhanh", "H1VN"),
          P("Ảnh tham chiếu yêu cầu ba đầu ra: đề cương được duyệt, bảng tổng hợp tài liệu có khoảng trống nghiên cứu, và sơ đồ quy trình/phương án được duyệt. Repo đã có phần lớn nền tảng sản phẩm và kỹ thuật, nhưng chưa tự động tương đương với một bộ hồ sơ nghiên cứu hoàn chỉnh. Báo cáo này gom phần đã có, đề xuất phần cần hoàn thiện và chỉ rõ nội dung nào cần xác nhận.", "BodyVN"),
          P("Phân biệt ba lớp nội dung", "H2VN"),
          table([["Lớp", "Nội dung", "Cách hiểu trong tài liệu này"],
                 ["Đã có trong repo", "Phạm vi v1-v3; kiến trúc; quy trình khiếu nại; AI/RAG; kiểm thử và nghiệm thu.", "Mô tả hiện trạng dựa trên tài liệu/mã nguồn dự án."],
                 ["Đề xuất nghiên cứu", "Tên đề tài, mục tiêu, câu hỏi, phương pháp, tiến độ và tiêu chí đánh giá.", "Bản nháp để xin ý kiến giảng viên; không coi là quyết định đã duyệt."],
                 ["Cần xác minh", "Nguồn pháp lý chính thức, số liệu hiệu quả, khả năng truy cập dữ liệu người dùng, lịch và tiêu chí nghiệm thu.", "Không suy diễn thành kết quả đã đo hoặc cam kết triển khai."]], [35*mm,69*mm,68*mm]),
          Spacer(1,4*mm), P("Kết luận nhanh", "H2VN"),
          P("Đề tài phù hợp với hướng xây dựng và đánh giá một hệ thống phần mềm hỗ trợ xử lý khiếu nại. Đóng góp chính có thể trình bày là sự phối hợp giữa điều tra dựa trên dữ liệu/quy tắc, tra cứu chính sách có dẫn nguồn, trợ lý AI chỉ hỗ trợ, và quy trình phê duyệt bắt buộc cho hành động tài chính. Nên đánh giá bằng kiểm thử nghiệp vụ, bảo mật, độ chính xác trích dẫn và khả năng hoàn thành tác vụ; chưa nên khẳng định rút ngắn thời gian xử lý nếu chưa có đo lường thực nghiệm.", "CalloutVN"),
          P("Mục lục", "H2VN"),
          P("1. Đề cương đề xuất  •  2. Tổng quan tài liệu và khoảng trống  •  3. Phương pháp thực hiện  •  4. Thiết kế đánh giá và tiêu chí nghiệm thu  •  5. Kế hoạch, rủi ro và đầu ra  •  6. Tài liệu tham khảo", "BodyVN"), PageBreak()]

story += [P("1. Đề cương đề xuất", "H1VN"),
          P("1.1 Tên đề tài", "H2VN"),
          P("Xây dựng hệ thống hỗ trợ tiếp nhận và xử lý khiếu nại giao dịch ví điện tử bằng AI có kiểm soát: trường hợp minh họa VinaPay.", "CalloutVN"),
          P("Tên thay thế ngắn hơn: Thiết kế và đánh giá hệ thống AI hỗ trợ xử lý khiếu nại giao dịch ví điện tử theo cơ chế human-in-the-loop.", "BodyVN"),
          P("1.2 Bối cảnh và lý do chọn đề tài", "H2VN"),
          P("Khiếu nại giao dịch thường đòi hỏi xác định đúng giao dịch, kiểm tra trạng thái và lịch sử, đối chiếu quy trình/chính sách, rồi chuyển đúng người có thẩm quyền. Nếu các bước này nằm rải rác, nhân viên phải tra cứu thủ công và khách hàng khó biết hồ sơ đang chờ ai. Mô hình ngôn ngữ có thể hỗ trợ hiểu mô tả tự nhiên và tìm thông tin trong tài liệu, nhưng không nên là nguồn quyết định số tiền, trạng thái giao dịch hay quyền hoàn tiền.", "BodyVN"),
          P("VinaPay là bản demo nhằm thể hiện một cách thiết kế cân bằng: rule/service cung cấp dữ liệu sự thật; trợ lý AI chỉ phân loại hoặc trả lời trên tài liệu truy hồi; quyết định có tác động tài chính dừng ở bước phê duyệt của người có thẩm quyền. Đây là bối cảnh thiết kế của repo, không phải bằng chứng về hiệu quả tại một ví điện tử đang vận hành.", "BodyVN"),
          P("1.3 Mục tiêu", "H2VN"),
          *bullets(["Phân tích yêu cầu nghiệp vụ cho tiếp nhận, điều tra, phê duyệt và theo dõi khiếu nại.",
                    "Thiết kế và triển khai bản demo có cổng khách hàng, cổng nhân viên, API, lưu trữ dữ liệu và luồng điều tra.",
                    "Tích hợp trợ lý AI ở hai nhiệm vụ giới hạn: gợi ý phân loại khiếu nại và hỏi đáp chính sách có trích dẫn.",
                    "Thiết lập kiểm soát an toàn: owner/RBAC guard, audit trail, phê duyệt người thật và kiểm tra trạng thái trước khi ghi sổ.",
                    "Đánh giá bản demo bằng bộ ca nghiệp vụ và kiểm thử bất biến; báo cáo rõ giới hạn và điều kiện cần trước triển khai thật."]),
          P("1.4 Câu hỏi nghiên cứu / câu hỏi thiết kế", "H2VN"),
          table([["Mã", "Câu hỏi", "Bằng chứng cần thu thập"],
                 ["RQ1", "Có thể mô hình hóa quy trình khiếu nại thành luồng có trạng thái, quyền hạn và dấu vết kiểm toán rõ ràng ra sao?", "Sơ đồ quy trình; mô hình trạng thái; ca kiểm thử chuyển trạng thái và RBAC."],
                 ["RQ2", "Trợ lý có thể hỗ trợ phân loại và tra cứu chính sách mà không trở thành nguồn quyết định tài chính như thế nào?", "Schema đầu ra; nguồn trích dẫn; fallback; kiểm thử không có citation/ngoài phạm vi."],
                 ["RQ3", "Các guardrail nào ngăn lỗi quyền truy cập, dữ liệu bịa và thực thi hoàn tiền khi chưa được duyệt?", "Kiểm thử ownership, snapshot, idempotency, approval và audit."],
                 ["RQ4", "Bản demo đạt mức nào theo các tiêu chí chức năng và an toàn đã xác định?", "Kết quả test/eval định lượng trên corpus và kịch bản đã chốt."]], [14*mm,80*mm,78*mm]), PageBreak()]

story += [P("1.5 Phạm vi, đối tượng và giả định", "H2VN"),
          table([["Nội dung", "Phạm vi đề xuất"],
                 ["Đối tượng sử dụng", "Khách hàng ví demo; nhân viên theo cấp duyệt; nhân viên an ninh xử lý hồ sơ nghi gian lận."],
                 ["Loại sự vụ", "Chuyển nhầm; tiền chưa đến; trừ tiền hai lần; hoàn tiền dịch vụ; vấn đề khác chuyển xem xét thủ công."],
                 ["Chức năng", "Form tiếp nhận; trợ lý phân loại có xác nhận; hỏi đáp chính sách RAG; điều tra; ticket; phê duyệt; theo dõi; audit."],
                 ["Dữ liệu", "Dữ liệu seed/demo và policy documents trong repo; không dùng dữ liệu khách hàng thật làm mặc định."],
                 ["Ngoài phạm vi", "Kết nối rail/ngân hàng thật; OCR; tác nghiệp hoàn tiền tự động; soạn workflow bằng ngôn ngữ tự nhiên."],
                 ["Giả định", "Người dùng và nhân viên dùng môi trường demo; nhà cung cấp LLM có thể không sẵn sàng nên cần fallback an toàn."]], [35*mm,137*mm]),
          P("1.6 Đóng góp dự kiến", "H2VN"),
          *bullets(["Một mô hình quy trình kết hợp điều tra tự động chỉ đọc với quyết định tài chính có phê duyệt.",
                    "Một bản demo full-stack có thể trình diễn luồng từ khách gửi khiếu nại đến nhân viên xử lý.",
                    "Một bộ kiểm thử thể hiện các bất biến an toàn: không hoàn tiền khi chưa duyệt, không đọc chéo chủ sở hữu, không báo đã hoàn tiền trước khi thực thi.",
                    "Một cách tổ chức RAG có nguồn/trích đoạn đọc từ tài liệu gốc và có fallback khi vector index hoặc LLM không khả dụng."]),
          P("Các đóng góp này là dự kiến; chỉ mô tả là kết quả sau khi xác minh bằng mã và bằng chứng đánh giá.", "SmallVN"),
          P("1.7 Tiêu chí thành công sơ bộ", "H2VN"),
          table([["Nhóm", "Tiêu chí đề xuất", "Cách chứng minh"],
                 ["Chức năng", "Hoàn thành các kịch bản nhận, điều tra, duyệt, theo dõi và manual review.", "Ma trận yêu cầu - test case - kết quả."],
                 ["An toàn tài chính", "Không có đường tự động từ đề xuất tới ghi sổ; trạng thái và snapshot được kiểm tra lại.", "Test graph/API/service và kiểm tra ledger."],
                 ["Quyền", "Khách không xem được dữ liệu người khác; nhân viên không vượt cấp.", "Negative tests ownership/RBAC."],
                 ["RAG", "Citation/excerpt truy về nguồn; câu ngoài phạm vi bị từ chối hoặc fallback an toàn.", "Bộ câu hỏi có đáp án chuẩn, kiểm tra nguồn."],
                 ["Vận hành", "Khởi chạy theo hướng dẫn và lưu được ticket/audit qua restart theo cấu hình.", "Docker smoke và kiểm tra persistence."]], [29*mm,78*mm,65*mm]), PageBreak()]

story += [P("2. Tổng quan tài liệu và khoảng trống", "H1VN"),
          P("2.1 Cách tổng hợp", "H2VN"),
          P("Tổng quan nên tổ chức theo chủ đề thay vì tóm tắt từng bài riêng lẻ. Bản này dùng nguồn nền tảng cho RAG, quản trị rủi ro AI và human-in-the-loop, kết hợp tài liệu hiện có trong repo về quy trình, kiến trúc, guardrail và kiểm thử. Nguồn pháp lý Việt Nam trong data/policy_docs là đầu vào nghiệp vụ của bản demo; trước khi nộp học thuật hoặc dùng ngoài demo, cần đối chiếu bản gốc chính thức, hiệu lực và điều khoản liên quan.", "BodyVN"),
          table([["Chủ đề", "Điều tài liệu hỗ trợ", "Liên hệ với VinaPay", "Hạn chế / lưu ý"],
                 ["RAG và QA dựa trên nguồn", "Kết hợp truy hồi tri thức và sinh ngôn ngữ để hỗ trợ tác vụ cần tri thức ngoài tham số mô hình.", "Policy RAG tìm đoạn trong tài liệu, đưa citation về câu trả lời.", "RAG không bảo đảm câu trả lời đúng; cần đánh giá truy hồi, groundedness và citation."],
                 ["Quản trị rủi ro AI", "Khung quản trị khuyến khích quản lý rủi ro xuyên suốt thiết kế, phát triển, triển khai và đánh giá.", "Phân định vai trò LLM, service, nhân viên; ghi nhận kiểm soát và rủi ro.", "Khung quản trị không tự cung cấp ngưỡng định lượng cho sản phẩm; ngưỡng phải được xác định theo bối cảnh."],
                 ["Human-in-the-loop", "Luồng agent có thể tạm dừng để nhận đánh giá/đồng ý từ con người rồi mới tiếp tục.", "Luồng phê duyệt là ranh giới bắt buộc trước thao tác có tác động tiền.", "Một nút approve không đủ; cần kiểm quyền, nội dung được duyệt, trạng thái và lưu dấu."],
                 ["Quy trình nghiệp vụ VinaPay", "Nguồn nội bộ mô tả loại khiếu nại, trạng thái ticket, quyền, manual review và trải nghiệm khách.", "Làm căn cứ dựng yêu cầu chức năng và ca kiểm thử.", "Tài liệu repo là mô tả dự án, không phải xác nhận quy định ngành hay hiệu quả ngoài thực tế."],
                 ["Kiểm thử hệ thống", "Unit/service, API, UI, E2E, build và kiểm tương thích DB.", "Có thể kiểm bất biến chứ không chỉ kiểm câu chữ LLM.", "Cần công bố phiên bản code, môi trường, corpus, số lượng ca và cách tính chỉ số."]], [29*mm,44*mm,51*mm,48*mm], 7.1),
          P("2.2 Tổng hợp nguồn nền tảng", "H2VN"),
          P("Lewis và cộng sự trình bày kiến trúc Retrieval-Augmented Generation, kết hợp bộ nhớ tham số của mô hình với bộ nhớ phi tham số được truy hồi cho tác vụ tri thức. Ý nghĩa với VinaPay là có thể giới hạn câu trả lời chính sách bằng corpus kiểm soát và nguồn trích dẫn. Tuy vậy, paper không chứng minh rằng mọi triển khai RAG sẽ trung thực; hệ thống vẫn cần kiểm tra chất lượng retrieval và trích dẫn.", "BodyVN"),
          P("NIST AI RMF 1.0 cung cấp cấu trúc quản trị rủi ro AI theo các chức năng Govern, Map, Measure và Manage. Với đề tài, khung này giúp trình bày rủi ro, bối cảnh sử dụng, cách đo và biện pháp xử lý; nó không thay thế đánh giá nghiệp vụ hoặc quy định áp dụng tại Việt Nam.", "BodyVN"),
          P("Tài liệu LangGraph mô tả các mẫu human-in-the-loop, trong đó thực thi có thể dừng để con người rà soát hoặc cho phép bước tiếp theo. VinaPay áp dụng nguyên tắc kiến trúc tương tự ở cấp sản phẩm: công cụ điều tra chỉ đọc; proposal chờ người duyệt; backend kiểm tra quyền và điều kiện thực thi.", "BodyVN"), PageBreak()]

story += [P("2.3 Khoảng trống nghiên cứu và định vị đề tài", "H2VN"),
          table([["Khoảng trống cần xử lý trong phạm vi demo", "Phản hồi thiết kế của VinaPay", "Bằng chứng đánh giá"],
                 ["Trợ lý chat có thể nhầm lẫn giữa tư vấn, phân loại và hành động tạo hồ sơ.", "Tách policy Q&A khỏi complaint triage; triage chỉ đưa nhãn đề xuất; khách xác nhận và form chính thức tạo ticket.", "Test không tự tạo ticket, chỉ nhận category hợp lệ và yêu cầu xác nhận."],
                 ["Câu trả lời chính sách có thể nghe thuyết phục nhưng thiếu nguồn hoặc trích sai.", "Hybrid retrieval; trả citation/excerpt đọc từ nguồn; từ chối ngoài phạm vi; fallback khi thiếu index/LLM.", "Bộ câu hỏi chuẩn; đối chiếu clause/source/excerpt; đánh giá câu không hỗ trợ."],
                 ["Agent có thể tạo rủi ro nếu được phép ghi tiền hoặc truy cập sai chủ tài khoản.", "Tách tool chỉ đọc khỏi luồng approval/execute; owner guard/RBAC; snapshot/idempotency; audit.", "Negative tests quyền; test approve/execute; test dữ liệu thay đổi và retry."],
                 ["Hiệu quả có thể bị tuyên bố mà chưa đo trên baseline hoặc corpus xác định.", "Xác định trước kịch bản, bộ dữ liệu, metrics, baseline rule-only và điều kiện chạy.", "Báo cáo kết quả có mẫu số, môi trường, phiên bản và lỗi; không suy rộng ra production."]], [51*mm,73*mm,48*mm], 7.3),
          P("Định vị thận trọng", "H2VN"),
          P("Đề tài không nên tuyên bố tạo ra thuật toán RAG mới hoặc tự động hóa quyết định tài chính. Giá trị phù hợp hơn là thiết kế và đánh giá một quy trình demo tích hợp nhiều thành phần đã biết, tập trung vào ranh giới quyền hạn, khả năng truy vết và khả năng fallback. Khoảng trống trên là khoảng trống thiết kế/đánh giá của project, không phải kết luận rằng toàn ngành chưa giải quyết các vấn đề đó.", "CalloutVN"),
          P("2.4 Ma trận nguồn và câu hỏi cần đọc sâu", "H2VN"),
          table([["Nguồn", "Đọc phần nào", "Câu hỏi cho báo cáo"],
                 ["Lewis et al. (2020), RAG", "Kiến trúc retrieval + generation; kết quả và giới hạn của paper.", "Nguồn ngoài tham số mô hình giúp gì và không bảo đảm điều gì?"],
                 ["NIST AI RMF 1.0", "Govern/Map/Measure/Manage; vai trò con người và quản trị.", "Rủi ro nào cần ghi nhận, đo và xử lý trong demo?"],
                 ["LangGraph Human-in-the-Loop docs", "Interrupt/resume, persistence và review flow.", "Điểm dừng phê duyệt cần lưu state và kiểm soát gì?"],
                 ["Tài liệu nghiệp vụ và kỹ thuật repo", "Phạm vi v3, kiến trúc, policy, security, testing.", "Yêu cầu nào đã có mã/test, yêu cầu nào chỉ là mô tả?"],
                 ["Nguồn pháp lý gốc trong corpus", "Bản chính thức, văn bản sửa đổi/thay thế, điều khoản liên quan.", "Nguồn nào còn hiệu lực tại thời điểm sử dụng và áp dụng cho case nào?"]], [50*mm,61*mm,61*mm], 7.5), PageBreak()]

story += [P("3. Phương pháp thực hiện", "H1VN"),
          P("3.1 Thiết kế nghiên cứu", "H2VN"),
          P("Đề xuất dùng phương pháp thiết kế và đánh giá hệ thống (design-and-evaluate) trên một bản demo. Nghiên cứu gồm phân tích yêu cầu, thiết kế kiến trúc, triển khai, và đánh giá theo các ca nghiệp vụ có thể lặp lại. Kết quả chính là sản phẩm phần mềm và bằng chứng kiểm thử; nếu không có người dùng thật hoặc dữ liệu vận hành, không kết luận mức hài lòng hay hiệu quả tại doanh nghiệp.", "BodyVN"),
          P("3.2 Quy trình nghiệp vụ mục tiêu", "H2VN"),
          table([["Bước", "Hoạt động", "Kiểm soát / dữ liệu"],
                 ["1. Tiếp nhận", "Khách chọn giao dịch, loại vấn đề, mô tả; hoặc AI gợi ý nhãn rồi khách xác nhận.", "Xác thực, kiểm tra owner, dữ liệu bắt buộc; form là đường chính thức."],
                 ["2. Tạo ticket", "API tạo ticket và ghi nhận trạng thái ban đầu.", "Không có lệnh tạo ticket trực tiếp từ LLM; audit và liên kết hội thoại đúng owner."],
                 ["3. Điều tra", "Rule/agent gọi công cụ kiểm trạng thái, lịch sử, trùng lặp, đối tác và rủi ro.", "Tool chỉ đọc; số liệu lấy từ service/database; quyết định nghiệp vụ có trace."],
                 ["4. Phân nhánh", "Không cần hành động; chờ đối tác; xem xét thủ công; hoặc tạo proposal.", "State machine; reason và căn cứ rõ; unknown/ngoài luồng chuyển người."],
                 ["5. Phê duyệt", "Đề xuất liên quan tài chính vào queue đúng cấp; nhân viên duyệt/từ chối.", "RBAC backend; dual approval ở tier cao; xác nhận snapshot và idempotency."],
                 ["6. Thực thi", "Chỉ sau phê duyệt mới cập nhật sổ và trạng thái thực tế.", "Ledger/audit; lỗi không hiển thị thành công; khách chỉ thấy trạng thái đã xác nhận."],
                 ["7. Theo dõi", "Khách xem tiến trình; nhân viên xem hồ sơ và transcript liên quan.", "Owner guard; trạng thái dễ hiểu; log append-only."]], [24*mm,69*mm,79*mm], 7.4),
          P("3.3 Kiến trúc đánh giá", "H2VN"),
          P("Đánh giá tách hai lớp: (a) kiểm thử tất định cho trạng thái, quyền, số tiền, ledger, approval và citation; (b) đánh giá AI trên corpus đã gán nhãn để đo chất lượng phân loại/truy hồi/câu trả lời. Không dùng một điểm tổng duy nhất để che lấp lỗi nghiêm trọng: lỗi an toàn (ví dụ thực thi chưa duyệt hoặc lộ dữ liệu) được báo riêng và phải bằng 0 trong bộ kiểm thử bắt buộc.", "BodyVN"), PageBreak()]

story += [P("3.4 Phương án đánh giá chi tiết", "H2VN"),
          table([["Hạng mục", "Thiết kế đánh giá", "Chỉ số / đầu ra"],
                 ["Phân loại khiếu nại", "Tập câu mô tả tiếng Việt; nhãn chuẩn do người gán; chia theo mức rõ/rối/thiếu dữ kiện. So sánh với rule-only baseline.", "Accuracy, macro-F1 theo nhãn, confusion matrix, tỷ lệ abstain/manual review; ghi số lượng và cách chia."],
                 ["Policy RAG", "Câu hỏi có đáp án và clause/source chuẩn; gồm câu rõ, câu gần nghĩa, câu ngoài phạm vi và câu có điều khoản dễ nhầm.", "Citation precision/coverage; answer relevance; groundedness được người đánh giá kiểm mẫu; tỷ lệ từ chối đúng."],
                 ["Bất biến nghiệp vụ", "Tạo kịch bản từ trạng thái đầu vào, quyền, snapshot và hành động approve/execute.", "Pass/fail cho không-owner, vượt cấp, chưa duyệt, snapshot đổi, retry/idempotency, lỗi thực thi."],
                 ["Trải nghiệm luồng", "E2E qua khách và nhân viên cho case thành công, chờ đối tác, pending approval, fraud/manual review.", "Tỷ lệ hoàn thành kịch bản; lỗi giao diện/API; trạng thái hiển thị nhất quán."],
                 ["Khả năng chịu lỗi", "Tắt key LLM/index hoặc mô phỏng provider lỗi; khởi động lại backend và kiểm dữ liệu.", "Fallback hoạt động; không tạo tác vụ ngoài ý muốn; persistence và audit còn đủ."],
                 ["Độ trễ / chi phí", "Đo request trên môi trường đã mô tả nếu đây là yêu cầu của đề tài.", "P50/P95, số lần gọi, token/chi phí nếu provider cho phép; chưa có thì ghi là chưa đo."]], [33*mm,83*mm,56*mm], 7.2),
          P("Lưu ý về ngưỡng", "H2VN"),
          P("Ngưỡng như accuracy, macro-F1 hay citation precision cần chốt sau khi kiểm tra phân bố nhãn, hậu quả của false positive/false negative và năng lực gán nhãn. Không sao chép các con số trong kế hoạch lịch sử thành kết quả hoặc tiêu chí đã duyệt. Báo cáo nên nêu cả ngưỡng mục tiêu được phê duyệt lẫn kết quả thực đo.", "CalloutVN"),
          P("3.5 Dữ liệu và quy trình gán nhãn", "H2VN"),
          *bullets(["Nguồn chính: dữ liệu seed/demo, ca tổng hợp và policy documents hiện có trong repo; ghi rõ nguồn, phiên bản, ngày truy xuất.",
                    "Loại bỏ hoặc giả lập PII; không đưa dữ liệu khách thật vào LLM nếu chưa có cơ sở và quy trình được phê duyệt.",
                    "Tạo guideline gán nhãn cho category, intent chính sách, clause liên quan, answerability và mức độ rủi ro.",
                    "Hai người gán nhãn độc lập cho một mẫu nếu nguồn lực cho phép; giải quyết bất đồng và báo cáo tỷ lệ đồng thuận.",
                    "Chia train/dev/test theo mẫu/nguồn để tránh nội dung gần trùng rò giữa các tập; giữ test cố định."]),
          P("3.6 Đạo đức và quản trị dữ liệu", "H2VN"),
          P("Bản demo nên dùng dữ liệu tổng hợp hoặc đã khử định danh. Hệ thống phải hạn chế truy cập theo chủ sở hữu, phân quyền nhân viên, lưu audit tối thiểu cần thiết và không ghi secret/prompt nhạy cảm. Đối với đề tài học thuật, cần nêu rõ có hay không có người tham gia nghiên cứu; nếu có, xin chấp thuận theo quy định của trường và cung cấp thông báo/đồng ý phù hợp. Phần này là hướng dẫn thiết kế nghiên cứu, không phải ý kiến pháp lý.", "BodyVN"), PageBreak()]

story += [P("4. Sơ đồ quy trình và phương án kỹ thuật", "H1VN"),
          P("4.1 Sơ đồ quy trình đề xuất", "H2VN"),
          table([["Luồng chính", "Điều kiện / nhánh"],
                 ["Khách → xác thực → form/AI gợi ý → khách xác nhận → API tạo ticket → điều tra chỉ đọc → phân nhánh xử lý", "AI gợi ý nhãn không thay thế xác nhận; lỗi AI vẫn dùng form."],
                 ["Điều tra → không cần hành động / chờ đối tác / manual review / đề xuất tài chính", "Mọi kết luận dựa trên dữ liệu service và workflow; không để LLM tự tạo số liệu."],
                 ["Đề xuất tài chính → queue phê duyệt theo tier → kiểm tra quyền và snapshot → execute → ledger/audit → thông báo khách", "Từ chối hoặc lỗi quay về trạng thái phù hợp; không được hiển thị EXECUTED khi chưa ghi sổ thành công."]], [93*mm,79*mm]),
          P("4.2 Phương án thành phần", "H2VN"),
          table([["Tầng", "Thành phần / vai trò", "Repo hiện tại"],
                 ["Giao diện", "Cổng khách hàng, cổng nhân viên, theo dõi ticket, chat.", "frontend/app/"],
                 ["API và bảo mật", "FastAPI, auth, complaint/ticket/proposal routes, owner/RBAC checks.", "src/api/, src/middleware/"],
                 ["Nghiệp vụ", "State machine, workflow, approval, ledger, partner settlement.", "src/services/, src/agents/"],
                 ["AI trợ lý", "Complaint triage, policy Q&A, summary/fallback.", "assistant/nlu/rag services; model provider adapter."],
                 ["Lưu trữ", "SQL cho khách/ticket/giao dịch/proposal/audit; vector index cho policy.", "SQLite local/PostgreSQL; ChromaDB + BM25."],
                 ["Quan sát và kiểm thử", "Log, audit, unit/API/UI/E2E, CI.", "tests/, eval/, GitHub Actions."]], [27*mm,91*mm,54*mm], 7.2),
          P("4.3 Ranh giới tin cậy", "H2VN"),
          *bullets(["Rule engine/service là nguồn quyết định; LLM chỉ hỗ trợ tác vụ được giới hạn.",
                    "Các tool điều tra đọc dữ liệu; đường ghi sổ chỉ chạy qua API/service thực thi sau phê duyệt.",
                    "Backend là nơi thực thi quyền và bất biến; giao diện không được coi là hàng rào bảo mật.",
                    "Citation/excerpt phải được nạp từ nguồn truy hồi/registry; văn bản do model sinh không được dùng làm bằng chứng."]),
          P("Phương án được trình bày ở đây là tổng hợp kiến trúc hiện có và cách đóng khung nghiên cứu; cần được giảng viên duyệt trước khi coi là phương án chính thức.", "SmallVN"), PageBreak()]

story += [P("5. Kế hoạch triển khai, đầu ra và rủi ro", "H1VN"),
          P("5.1 Kế hoạch tham khảo 8 tuần", "H2VN"),
          P("Lịch dưới đây là phương án gợi ý, có thể rút/gia hạn theo lịch học và mức hoàn thiện code. Không phải cam kết tiến độ của repo.", "SmallVN"),
          table([["Tuần", "Công việc", "Đầu ra / cổng rà soát"],
                 ["1", "Chốt đề cương, phạm vi, câu hỏi và tiêu chí với giảng viên.", "Đề cương v1 được góp ý."],
                 ["2", "Tìm kiếm và tổng hợp nguồn; xác minh tài liệu pháp lý/chính sách chính thức.", "Bảng literature matrix và khoảng trống."],
                 ["3", "Rà yêu cầu, stakeholder, use cases và quy trình; hoàn thiện sơ đồ.", "Sơ đồ nghiệp vụ, state model, requirement traceability."],
                 ["4-5", "Rà mã hiện có; hoàn thiện demo hoặc đóng các thiếu hụt ưu tiên.", "Bản demo, cấu hình, hướng dẫn chạy."],
                 ["6", "Xây corpus và chạy test/eval; kiểm soát quyền, approval, RAG và fallback.", "Báo cáo kết quả ban đầu và lỗi đã biết."],
                 ["7", "Sửa lỗi; chạy lại test; phân tích false positive/negative và giới hạn.", "Bảng kết quả cuối, ảnh minh họa, traceability."],
                 ["8", "Viết báo cáo, chuẩn bị slide/demo, rà tài liệu và xin duyệt cuối.", "Bản nộp và bài trình bày."]], [18*mm,87*mm,67*mm]),
          P("5.2 Bộ đầu ra cần bàn giao", "H2VN"),
          *bullets(["Đề cương nghiên cứu đã xác nhận: vấn đề, mục tiêu, câu hỏi, phạm vi, phương pháp, tiến độ.",
                    "Bảng tổng quan tài liệu có trích dẫn, nhận xét, hạn chế và khoảng trống.",
                    "Sơ đồ quy trình nghiệp vụ và sơ đồ thành phần/luồng dữ liệu.",
                    "Ma trận traceability nối yêu cầu → thành phần mã → test/eval → kết quả.",
                    "Bản demo có hướng dẫn chạy; dữ liệu demo; cấu hình biến môi trường an toàn.",
                    "Báo cáo đánh giá ghi môi trường, corpus, số mẫu, phiên bản, chỉ số, lỗi và hạn chế.",
                    "Tài liệu trình bày khoảng 10 slide; demo không dùng dữ liệu thật."]),
          P("5.3 Rủi ro và cách giảm thiểu", "H2VN"),
          table([["Rủi ro", "Tác động", "Giảm thiểu / xử lý"],
                 ["Nguồn chính sách lỗi thời hoặc trích sai", "Trả lời sai, sai căn cứ.", "Đối chiếu nguồn gốc/hiệu lực; kiểm citation; có fallback và từ chối."],
                 ["LLM phân loại sai hoặc prompt injection", "Ticket sai nhánh hoặc nội dung không an toàn.", "Closed-set schema, validate, confidence/manual review, form xác nhận."],
                 ["Dữ liệu demo bị hiểu là dữ liệu production", "Kết luận vượt quá bằng chứng.", "Nêu rõ synthetic/demo; không suy rộng hiệu quả ra người dùng thật."],
                 ["Đánh giá nhỏ hoặc mất cân bằng", "Chỉ số thiếu đại diện.", "Báo phân bố, macro metrics, lỗi theo lớp, giới hạn mẫu."],
                 ["Provider/index không sẵn sàng", "Chat hoặc policy Q&A lỗi.", "Fallback deterministic; form và rule engine vẫn hoạt động."],
                 ["Thiếu đánh giá với người dùng", "Không biết usability/hiệu quả thực tế.", "Ghi giới hạn; chỉ kết luận về test kỹ thuật nếu chưa có study người dùng."]], [39*mm,52*mm,81*mm], 7.2), PageBreak()]

story += [P("6. Những việc cần xác nhận trước khi nộp", "H1VN"),
          table([["Cần chốt", "Câu hỏi cụ thể", "Trạng thái trong bộ tài liệu"],
                 ["Tên chính thức", "Giữ tên đề xuất hay chỉnh theo ngành/chuyên ngành?", "Bản nháp"],
                 ["Đóng góp", "Đề tài thiên về xây dựng phần mềm, nghiên cứu AI hay quy trình nghiệp vụ?", "Giả định hướng thiết kế và đánh giá hệ thống"],
                 ["Phương pháp", "Có cần khảo sát/phỏng vấn chuyên gia hoặc chỉ đánh giá kỹ thuật?", "Đề xuất đánh giá kỹ thuật; chưa giả định có người tham gia"],
                 ["Chỉ số", "Ngưỡng nào được giảng viên chấp nhận và corpus đủ lớn ra sao?", "Chưa chốt; không ghi như kết quả"],
                 ["Nguồn pháp lý", "Bản gốc nào còn hiệu lực và liên quan trực tiếp tới từng case?", "Cần xác minh chính thức"],
                 ["Số liệu hiệu quả", "Có baseline thời gian xử lý hoặc user study không?", "Repo chưa cung cấp bằng chứng vận hành"],
                 ["Lịch", "Thời gian thực tế của học kỳ và ngày bảo vệ?", "Lịch 8 tuần chỉ là gợi ý"]], [35*mm,83*mm,54*mm]),
          P("Checklist đối chiếu repo", "H2VN"),
          *bullets(["Phạm vi và các phiên bản: docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md.",
                    "Kiến trúc và quyết định: docs/01-nen-tang/02-kien-truc-va-quyet-dinh.md; ARCHITECTURE.md.",
                    "Quy trình nghiệp vụ: docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md.",
                    "AI/RAG và fallback: docs/03-ky-thuat/03-ai-rag-va-quan-sat.md.",
                    "Kiểm thử/nghiệm thu: docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md.",
                    "Nguồn chính sách: data/policy_docs/; cần xác minh bản gốc và hiệu lực khi sử dụng."]),
          P("Kết luận đề xuất", "H2VN"),
          P("Có thể dùng bộ tài liệu này làm bản nháp để trao đổi với giảng viên. Phần đã sẵn trong repo là phạm vi sản phẩm, nhiều quyết định kiến trúc, nghiệp vụ và kiểm thử. Phần còn cần hoàn thiện cho hồ sơ nghiên cứu là phê duyệt đề cương, tổng quan có trích dẫn/đánh giá nguồn, xác minh khoảng trống, chốt corpus và chỉ số, cùng kết quả thực nghiệm được ghi nhận. Không nên thay các bước đó bằng tuyên bố chung từ README hoặc kế hoạch kỹ thuật.", "CalloutVN"), PageBreak(),
          P("7. Tài liệu tham khảo", "H1VN"),
          P("Nguồn học thuật và kỹ thuật", "H2VN"),
          P("[1] Lewis, P. et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020. https://arxiv.org/abs/2005.11401", "RefVN"),
          P("[2] National Institute of Standards and Technology (2023). Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1. https://doi.org/10.6028/NIST.AI.100-1", "RefVN"),
          P("[3] LangChain. LangGraph documentation: Human-in-the-loop / review tool calls. https://langchain-ai.github.io/langgraph/how-tos/human_in_the_loop/review-tool-calls/ (truy cập 09/10/2026).", "RefVN"),
          P("Nguồn nội bộ của repo", "H2VN"),
          P("[4] VinaPay Dispute Resolution Center. docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md.", "RefVN"),
          P("[5] VinaPay Dispute Resolution Center. docs/01-nen-tang/02-kien-truc-va-quyet-dinh.md và ARCHITECTURE.md.", "RefVN"),
          P("[6] VinaPay Dispute Resolution Center. docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md.", "RefVN"),
          P("[7] VinaPay Dispute Resolution Center. docs/03-ky-thuat/03-ai-rag-va-quan-sat.md.", "RefVN"),
          P("[8] VinaPay Dispute Resolution Center. docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md.", "RefVN"),
          P("[9] VinaPay Dispute Resolution Center. data/policy_docs/ (các tài liệu chính sách/SOP và văn bản pháp lý được lưu trữ trong repo). Cần đối chiếu bản gốc chính thức và tình trạng hiệu lực trước khi trích dẫn pháp lý.", "RefVN"),
          Spacer(1,5*mm), P("Ghi chú nguồn", "H2VN"),
          P("Các tài liệu repo được dùng để mô tả phạm vi, cấu trúc và ý định thiết kế của bản demo; chúng không tự thân chứng minh tính tuân thủ pháp luật, hiệu quả vận hành hoặc mức độ chính xác của AI. Tài liệu tham khảo bên ngoài được dùng làm nền tảng khái niệm, không được diễn giải thành bằng chứng kiểm thử cho VinaPay.", "BodyVN")]

doc = Report(str(OUT), pagesize=A4, leftMargin=19*mm, rightMargin=19*mm, topMargin=19*mm, bottomMargin=18*mm,
             title="Hồ sơ đề xuất nghiên cứu VinaPay", author="OpenAI")
doc.build(story)
print(OUT)
