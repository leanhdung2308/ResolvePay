from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    KeepTogether, HRFlowable
)
from reportlab.lib.colors import HexColor
from pathlib import Path
from datetime import date

ROOT = Path(r"D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main")
OUT = ROOT / "output" / "pdf" / "VinaPay_Bao_cao_du_lieu_chinh_sach_RAG.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
TMP = ROOT / "tmp" / "pdfs"
TMP.mkdir(parents=True, exist_ok=True)

pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", r"C:\Windows\Fonts\ariali.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-Bold")

NAVY = HexColor("#173B57")
TEAL = HexColor("#23789A")
GOLD = HexColor("#E5A63B")
PALE = HexColor("#EAF3F7")
PALE2 = HexColor("#F3F7F9")
INK = HexColor("#20313D")
MUTED = HexColor("#5C6B73")
RULE = HexColor("#CBD9DF")
WHITE = colors.white

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", fontName="Arial-Bold", fontSize=28, leading=34, textColor=NAVY, spaceAfter=9))
styles.add(ParagraphStyle(name="CoverSub", fontName="Arial", fontSize=14, leading=21, textColor=TEAL, spaceAfter=8))
styles.add(ParagraphStyle(name="H1x", fontName="Arial-Bold", fontSize=17, leading=22, textColor=NAVY, spaceBefore=2, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="H2x", fontName="Arial-Bold", fontSize=11.5, leading=15, textColor=TEAL, spaceBefore=7, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyx", fontName="Arial", fontSize=9.4, leading=14, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name="Smallx", fontName="Arial", fontSize=8.1, leading=11, textColor=INK, spaceAfter=3))
styles.add(ParagraphStyle(name="Tinyx", fontName="Arial", fontSize=7.2, leading=9.3, textColor=INK))
styles.add(ParagraphStyle(name="TableHeadx", fontName="Arial-Bold", fontSize=8.2, leading=10.5, textColor=WHITE))
styles.add(ParagraphStyle(name="TableCellx", fontName="Arial", fontSize=7.75, leading=10.1, textColor=INK))
styles.add(ParagraphStyle(name="TableCellSmallx", fontName="Arial", fontSize=7.1, leading=9.1, textColor=INK))
styles.add(ParagraphStyle(name="Calloutx", fontName="Arial-Bold", fontSize=9.1, leading=13.5, textColor=NAVY, backColor=PALE, borderColor=TEAL, borderWidth=0.6, borderPadding=8, spaceBefore=10, spaceAfter=14))
styles.add(ParagraphStyle(name="CodeX", fontName="Arial", fontSize=8, leading=11.5, textColor=NAVY, backColor=PALE2, borderColor=RULE, borderWidth=0.4, borderPadding=7, leftIndent=4, rightIndent=4, spaceBefore=3, spaceAfter=7))
styles.add(ParagraphStyle(name="CenterSmall", fontName="Arial", fontSize=9, leading=13, textColor=MUTED, alignment=TA_CENTER))

def P(text, style="Bodyx"):
    return Paragraph(text, styles[style])

def make_table(rows, widths, font="TableCellx", header=True, padd=5):
    converted=[]
    for ri,row in enumerate(rows):
        converted.append([cell if isinstance(cell, Paragraph) else P(str(cell), "TableHeadx" if header and ri==0 else font) for cell in row])
    t=Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    ts=[
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),padd),("RIGHTPADDING",(0,0),(-1,-1),padd),
        ("TOPPADDING",(0,0),(-1,-1),padd),("BOTTOMPADDING",(0,0),(-1,-1),padd),
        ("LINEBELOW",(0,-1),(-1,-1),0.5,RULE),
        ("INNERGRID",(0,0),(-1,-1),0.25,RULE),
        ("BOX",(0,0),(-1,-1),0.5,RULE),
    ]
    if header:
        ts += [("BACKGROUND",(0,0),(-1,0),NAVY)]
        for ri in range(1,len(rows)):
            if ri%2==0: ts.append(("BACKGROUND",(0,ri),(-1,ri),PALE2))
    t.setStyle(TableStyle(ts))
    return t

def footer(canvas, doc):
    canvas.saveState()
    w,h=A4
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.5)
    canvas.line(18*mm, 16*mm, w-18*mm, 16*mm)
    canvas.setFont("Arial",7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(18*mm, 10.5*mm, "VINAPAY | BÁO CÁO DỮ LIỆU, CHÍNH SÁCH VÀ RAG")
    canvas.drawRightString(w-18*mm, 10.5*mm, f"Trang {doc.page}")
    canvas.restoreState()

doc=SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=17*mm, bottomMargin=22*mm, title="VinaPay - Báo cáo dữ liệu, chính sách và RAG", author="OpenAI")
W=A4[0]-36*mm
story=[]

# Cover and executive summary
story += [Spacer(1,24*mm), P("VINAPAY | BÁO CÁO KỸ THUẬT","CoverSub"), HRFlowable(width="100%", thickness=2, color=GOLD, spaceBefore=2, spaceAfter=18)]
story += [P("Dữ liệu, chính sách<br/>và truy xuất RAG","CoverTitle"), P("Kiểm kê dữ liệu trong project, nguồn đối chiếu nghiệp vụ và thuật toán hỏi đáp chính sách","CoverSub"), Spacer(1,9*mm)]
story += [P("Phạm vi báo cáo","H2x"), P("Báo cáo dựa trên snapshot repository VinaPay Dispute Resolution đang có trong workspace ngày 26/10/2026. Nội dung mô tả cấu trúc file và cách mã nguồn sử dụng chúng; phần luật được trình bày theo mapping của project, không thay thế rà soát pháp lý chính thức.", "Bodyx"), Spacer(1,4*mm)]
story += [P("Tóm tắt điều hành","H2x"), P("Project chứa nhiều nhóm dữ liệu với vai trò khác nhau: fixture JSON để dựng demo, corpus gán nhãn để đánh giá NLU và rule engine, YAML để cấu hình workflow và chính sách, cùng Markdown làm văn bản nguồn cho việc trích dẫn và RAG. Các hồ sơ phát sinh khi ứng dụng chạy được lưu trong cơ sở dữ liệu; file seed không phải kho vận hành.", "Bodyx")]
story += [P("Phần RAG dùng tìm kiếm lai: điểm BM25 kiểu từ khóa kết hợp điểm semantic từ ChromaDB, sau đó có heuristic tăng điểm cho một số câu hỏi về thời hạn. Top các đoạn truy hồi được đưa vào prompt LLM; metadata của chính các đoạn tạo citation. Khi vector index hoặc LLM không sẵn sàng, project có đường dự phòng bằng registry/JSON và câu trả lời tĩnh.", "Bodyx")]
story += [P("Điểm cần chú ý khi đọc kết quả: corpus là nhỏ và được thiết kế cho kiểm thử; SOP nội bộ là tài liệu giả định do nhóm soạn; model embedding Chroma chưa được cấu hình tường minh trong code; có một mã clause của heuristic hoàn tiền không khớp mã trong registry.", "Calloutx")]
story += [Spacer(1,10*mm), P("Mục lục","H2x")]
story += [P("1. Danh mục và quan hệ dữ liệu<br/>2. Cách tạo seed, corpus và cấu hình<br/>3. Chính sách nội bộ và văn bản pháp lý<br/>4. Dựng chỉ mục RAG<br/>5. Truy hồi, xếp hạng và sinh câu trả lời<br/>6. Giới hạn, điểm cần rà soát và nguồn tham khảo", "Bodyx"), PageBreak()]

# Page 2: data inventory seeds
story += [P("1. Danh mục dữ liệu và dữ liệu seed","H1x"), P("Thư mục data/ không phải một tập dữ liệu đồng nhất. Các file bên dưới có thể là dữ liệu demo được nạp vào cơ sở dữ liệu, fixture kiểm thử, hoặc dữ liệu cấu hình được đọc trực tiếp bởi service.", "Bodyx")]
rows=[
["Tệp","Nội dung trong snapshot","Vai trò / cách tạo"],
["seed_transactions.json","6 accounts, 21 transactions. Giao dịch có tx_id, chủ sở hữu, trạng thái, amount, merchant, reference, thời điểm và cờ tiền đã trừ.","Fixture JSON tĩnh, dùng seed giao dịch. Đọc tại src/services/seed_data.py."],
["seed_customers.json","3 khách mẫu, gồm customer_id, tên, số điện thoại, KYC.","Fixture nhỏ. Không tìm thấy consumer runtime trực tiếp trong src/scripts/tests ở snapshot này."],
["seed_tickets.json","10 ticket, tất cả state NEW; mỗi record có khách, account, tx, category, reason_code, form_data và activity_logs.","Dữ liệu ví dụ cho state machine; được nạp từ src/services/state_machine.py."],
["seed_proposals.json","3 đề xuất, gắn ticket; có phương án, tiền, risk, tier, evidence, clause_code, txn_snapshot và status.","Fixture phê duyệt; service chỉ seed proposal khi bật ENABLE_DEMO_FIXTURES."],
["seed_approvers.json","8 hồ sơ nhân viên mẫu với approver_id, tên và role.","Registry người duyệt demo, dùng bởi approval_service.py."],
["seed_conversations.json","11 hội thoại, 57 messages: OPEN 2, ENDED 3, LOCKED 6.","Tạo bởi scripts/build_conversation_fixture.py từ kịch bản hội thoại; thông điệp hệ thống lấy theo luồng nghiệp vụ, không phải transcript thật."],
["seed_transactions_min.json","4 giao dịch tối giản: tx_id, owner_id, amount, status.","Fixture rất nhỏ; không thấy tham chiếu sử dụng runtime trong mã hiện tại."]
]
story += [make_table(rows,[104,152,W-256],font="TableCellx",padd=5),Spacer(1,5)]
story += [P("Quan hệ giữa các fixture","H2x")]
story += [P("Khách hàng sở hữu tài khoản và giao dịch; ticket tham chiếu đến khách, tài khoản và giao dịch; conversation gắn với ticket hoặc có thể tồn tại độc lập; proposal tham chiếu ticket và lưu snapshot giao dịch; approver review proposal theo role. Đây là quan hệ mô phỏng cho quy trình, không phải dữ liệu liên thông một ngân hàng thật.", "Bodyx")]
story += [P("Seed và cơ sở dữ liệu vận hành","H2x")]
story += [P("Các service nạp một số fixture từ JSON, sau đó thao tác trên model và database SQL. Các file chỉ tạo trạng thái khởi đầu cho demo/kiểm thử. Ví dụ: seed_data.py đọc giao dịch; state_machine.py đọc seed_tickets; conversation_service.py có fixture hội thoại; approval_service.py quản lý seed approver/proposal. SQLite/PostgreSQL là lớp lưu hồ sơ trong lúc chạy.", "Bodyx")]
story += [P("Lưu ý về dữ liệu nhận dạng","H2x"),P("Một số fixture có tên và số điện thoại dạng mẫu. Khi trình bày hoặc phát hành dữ liệu demo, nên tiếp tục xem chúng là dữ liệu giả lập, không dùng làm bằng chứng cho quy mô hay hành vi khách hàng thật.", "Smallx"),PageBreak()]

# Page 3: corpus & configs
story += [P("2. Corpus đánh giá và cấu hình nghiệp vụ","H1x"),P("Hai corpus dưới data/corpus/ đánh giá những phần khác nhau: R1 kiểm tra đề xuất nhãn từ văn bản; R2 kiểm tra nhánh quyết định workflow từ dữ kiện có cấu trúc.", "Bodyx")]
rows=[
["File","Số lượng / cấu trúc","Cách tạo và mục tiêu"],
["corpus/r1_nlu_corpus.json","126 ca; 4 nhóm: chuyen_nham 37, tien_chua_ve 35, tru_tien_hai_lan 26, hoan_tien 28. Độ khó: easy 46, medium 54, hard 26.","scripts/build_nlu_corpus.py ghi các câu và nhãn vàng theo category, reason_code, difficulty, tags. Tài liệu code nói nhãn viết tay, không dùng LLM để tránh tự chấm mô hình."],
["corpus/r2_decision_corpus.json","20 ca, mỗi rule A1-D5 có một ca kiểm tra.","scripts/build_corpus.py tạo dữ kiện/facts và outcome mong đợi theo workflow WF-000001/1.0.0; dùng replay/mô phỏng bao phủ nhánh luật."]
]
story += [make_table(rows,[127,165,W-292],font="TableCellx",padd=5),Spacer(1,6)]
story += [P("Cách đọc các corpus","H2x"),P("R1 đo khả năng phân loại và trải nghiệm intake; sai nhãn khiến khách cần xác nhận/sửa. Đây không phải tập huấn luyện được chia train/test theo cấu hình lưu trong file. R2 đo đúng-sai trên các nhánh quy tắc đã xác định, không phải benchmark thống kê ngoài đời. Cả hai không chứng minh độ chính xác khi gặp dữ liệu mới.", "Bodyx")]
story += [P("Workflow version và tham số","H2x")]
rows=[
["Tệp","Vai trò"],
["workflow_versions/1.0.0.yaml","Registry luật đang khai báo WF-000001, semver 1.0.0, status ACTIVE; có intake schema, category/reason_code, required_fields, điều kiện when và kết quả then như outcome, target_state, clause_code, có tạo proposal hay không. Phần đầu file ghi workflow được seed từ engine v1; 18 nhánh được tách thành 20 rule để biểu diễn bằng DSL."],
["workflow/params.yaml","Tham số vận hành đọc được: hạn mức L1 200.000đ, L2 500.000đ, L3 5.000.000đ, L4 không trần; SLA duyệt 2/4/8/16 giờ làm việc; dò trùng ±600 giây; nâng cấp khi có từ 3 ca trong 30 ngày; đối soát đối tác 30 ngày làm việc; hold hết hạn sau 30 phút."]
]
story += [make_table(rows,[142,W-142],font="TableCellx",padd=5),Spacer(1,5)]
story += [P("Đối chiếu giữa intake và R1","H2x"),Spacer(1,5),P("Workflow có nhóm other_problem dành cho xem xét thủ công, trong khi corpus NLU R1 hiện đánh giá bốn category chính. Đây là khác biệt phạm vi có chủ ý: không nên cộng thành một con số nhãn hoặc hiểu corpus đã bao phủ đầy đủ mọi loại intake.", "Calloutx")]
story += [P("File cấu hình bổ trợ","H2x"),P("settlement_registry.yaml ánh xạ merchant m_772 sang internal và m_ext_01 sang merchant_third_party; đây là bảng phân loại nguồn settlement nhỏ, không phải ledger đối soát. holidays.yaml lưu 11 ngày nghỉ năm 2026 để tính ngày làm việc trong các SLA.", "Bodyx"),PageBreak()]

# Page 4 legal and policy docs
story += [P("3. Chính sách và luật dùng để đối chiếu","H1x"),P("Project tách registry điều khoản khỏi văn bản nguồn. data/policies.yaml có 20 điều khoản: 4 pháp lý, 15 SOP nội bộ và 1 chính sách merchant. Mỗi record chứa mã, điều kiện áp dụng, thời điểm hiệu lực, kết quả, câu chữ khách/nội bộ, source_doc và anchor_text để tìm đoạn nguồn.", "Bodyx")]
rows=[
["Nguồn pháp lý được map trực tiếp","Mã / cách project dùng"],
["Bản hợp nhất 26/VBHN-NHNN: TT 15/2024 và sửa đổi TT 30/2025; Điều 6","TT23-15A-THOIHIEU60: kiểm thời hiệu gửi; TT23-15A-SLA30: nhánh chờ đối soát, 30 ngày làm việc; TT23-15A-BOIHOAN5: thời gian bồi hoàn 5 ngày làm việc sau kết quả."],
["Luật 91/2025/QH15 về bảo vệ dữ liệu cá nhân; Điều 7","ND13-PDPA-KHONGTIETLO: không cung cấp thông tin giao dịch của người khác; hỗ trợ owner guard và giới hạn mục đích đọc."]
]
story += [make_table(rows,[190,W-190],font="TableCellx",padd=5),Spacer(1,5)]
story += [P("Các văn bản pháp lý khác trong corpus","H2x")]
story += [P("Thư mục phap_ly/ còn có Nghị định 52/2024/NĐ-CP về thanh toán không dùng tiền mặt; Thông tư 15/2024/TT-NHNN bản gốc; Thông tư 17/2024/TT-NHNN về tài khoản thanh toán; Thông tư 40/2024/TT-NHNN về dịch vụ trung gian thanh toán; Nghị định 356/2025/NĐ-CP hướng dẫn Luật Bảo vệ dữ liệu cá nhân. Theo data/policy_docs/README.md và _index.md, bốn clause pháp lý hiện được map trực tiếp từ hai file nguồn: văn bản hợp nhất 26/VBHN và Luật 91; các file còn lại được lưu để đối chiếu.", "Bodyx")]
story += [P("SOP và chính sách nội bộ","H2x")]
story += [P("Bảy SOP do nhóm soạn: chuyển nhầm; điều tra giao dịch; đối soát đối tác/hoàn trả kỹ thuật; rà soát gian lận; hoàn tiền dịch vụ; giao dịch trùng lặp; xem xét thủ công. Một chính sách merchant quy định xử lý giao dịch qua ứng dụng bên thứ ba. README của kho ghi rõ các tài liệu nội bộ là giả định học tập, không phải quy trình của doanh nghiệp có thật và không có hiệu lực pháp lý.", "Bodyx")]
story += [P("Cách registry nối luật với workflow","H2x")]
story += [P("Workflow trả clause_code; policies.yaml cung cấp điều kiện/outcome và đường dẫn; policy_service tìm anchor_text đúng một lần trong source_doc rồi đọc excerpt từ file. data/policy_docs/_index.md là bảng ánh xạ tự sinh, không phải nguồn sự thật. Câu citation_customer dùng để thông báo, còn excerpt đọc từ nguồn để kiểm tra căn cứ.", "Bodyx")]
story += [P("Kiểm tra cập nhật pháp lý","H2x"),Spacer(1,5),P("Báo cáo mô tả snapshot repo, không xác nhận hiệu lực hay khả năng áp dụng cho một tổ chức cụ thể. Cổng văn bản Chính phủ hiện có Thông tư 22/2026/TT-NHNN sửa đổi Thông tư 40/2024; trong snapshot policy_docs có TT40/2024 nhưng chưa thấy TT22/2026. Trước khi dùng ngoài demo cần rà soát liệu sửa đổi này có tác động đến các điều khoản/project hay không.", "Calloutx"),PageBreak()]

# Page 5 indexing
story += [P("4. Cách project dựng chỉ mục RAG","H1x"),P("Chỉ mục không được ghi tay như nội dung chính. Script build đọc registry và tài liệu nguồn, chuẩn hóa thành các chunk có metadata, lưu cache JSON và upsert vào ChromaDB. Cấu hình hiện định đường dẫn persistence mặc định là ./data/chroma; trong snapshot hiện tại chưa có data/policy_index_chunks.json, manifest hoặc thư mục Chroma được sinh sẵn.", "Bodyx")]
rows=[
["Bước","Cách làm trong mã","Kết quả"],
["1. Chọn nguồn","Registry data/policies.yaml; Markdown trong data/policy_docs; code có hỗ trợ PDF tin cậy có text layer.","Đầu vào có thể truy nguyên về file nguồn và clause."],
["2. Tạo chunk registry","Với từng clause_code, policy service đọc source_doc, xác nhận anchor_text xuất hiện đúng một lần, lấy đoạn từ anchor đến section kế tiếp. Phần body ghép citation_customer và excerpt.","Chunk ưu tiên mã clause rõ; metadata có source_doc, type, heading, page, hash."],
["3. Chia Markdown","Markdown tách tại heading cấp ##; cố gắng lấy clause_code từ dòng Mã tra cứu; gắn relative path và heading.","Chunk có ID từ path đã chuẩn hóa, thứ tự section và phần đầu hash SHA256 của nội dung."],
["4. Cache và vector hóa","Lưu data/policy_index_chunks.json cho BM25/fallback; xây collection policy_chunks tại ChromaDB. Text nạp vào embedding gồm clause, citation khách, heading và body.","Vector collection giữ ID và metadata để truy ra nguồn."],
["5. Cập nhật tăng dần","Manifest lưu content hash. Chỉ chunk mới/sửa mới upsert; xóa ID mồ côi khi nguồn bị xóa/đổi tên; batch tối đa 100.","Giảm chi phí embedding lại và tránh entry cũ còn trong index."]
]
story += [make_table(rows,[88,270,W-358],font="TableCellx",padd=5),Spacer(1,6)]
story += [P("Chunking và PDF","H2x"),P("Với Markdown, cách cắt chính là theo đề mục ##, không phải cửa sổ token có kích thước cố định. Điều này giữ section/clause tương đối nguyên vẹn nhưng chunk dài-ngắn theo tài liệu. PDF loader chỉ nhận file trong thư mục corpus do quản trị cấu hình, kiểm tra header, tối đa 50 MB và 500 trang, yêu cầu text layer; PDF scan/rỗng bị bỏ qua. Hiện repo chứa Markdown nguồn, không thấy PDF trong data/policy_docs.", "Bodyx")]
story += [P("Sinh lại chỉ mục","H2x"),P("Sau khi sửa policies.yaml hoặc policy_docs, dùng lệnh được tài liệu dự án chỉ định: docker compose exec backend python scripts/build_policy_vector_index.py. Chỉ mục JSON, manifest và dữ liệu Chroma là artifact sinh ra; chúng không phải nguồn chính sách chuẩn. data/policy_docs/_index.md được sinh riêng bằng scripts/gen_policy_docs_index.py để kiểm tra anchor và mapping.", "Calloutx"),PageBreak()]

# Page 6 retrieval math
story += [P("5. Truy hồi và xếp hạng thông tin","H1x"),P("Hàm hybrid_search_policy_chunks trong rag_service.py lấy các chunk đã nạp, chấm từ khóa và semantic, cộng heuristic theo ý định, rồi trả về tối đa ba đoạn. Tham số mặc định là top_k=3, alpha=0.5.", "Bodyx")]
story += [P("A. Nhánh từ khóa: BM25-style","H2x"),P("Query và text chunk được chuyển chữ thường, tách bằng regex từ/ký tự số, bỏ token dài một ký tự. Chunk được token hóa từ heading + body + clause_code + source_doc. Điểm BM25 trong code dùng tần suất term và chuẩn hóa độ dài tài liệu (k1=1.5, b=0.75):", "Bodyx")]
story += [P("score(q,d) = tổng trên token q duy nhất: f(t,d) * (k1+1) / [f(t,d) + k1 * (1-b + b * |d|/avgdl)]","CodeX")]
story += [P("Đây là công thức BM25-style đã rút gọn: code không nhân IDF theo độ hiếm của term trong toàn bộ kho. Sau đó điểm từng chunk được chia cho BM25 cao nhất trong tập để tạo norm_bm25.", "Bodyx")]
story += [P("B. Nhánh semantic: ChromaDB","H2x"),P("Chroma collection policy_chunks nhận query_texts và lấy tối đa 10 kết quả cùng distances. Code chuyển distance thành similarity bằng 1/(1+distance), sau đó ghép điểm theo chunk_id. Chroma được tạo với provider mặc định; project không pin embedding function/model một cách tường minh trong đoạn build hiện tại.", "Bodyx")]
story += [P("C. Hợp nhất và lọc top","H2x")]
story += [P("hybrid_score = alpha * norm_bm25 + (1-alpha) * semantic_score + intent_boost<br/>Với alpha=0.5: hai nhánh cơ bản được cân trọng số ngang nhau. intent_boost có thể cộng 1.0 khi từ khóa câu hỏi khớp một loại câu hỏi thời hạn cụ thể và mã clause phù hợp. Hệ thống sắp điểm giảm dần, lấy top_k, giữ score > 0.05.", "CodeX")]
story += [P("Ví dụ ý định thời hạn","H2x")]
story += [P("Heuristic phân biệt câu hỏi về thời hiệu gửi yêu cầu (60 ngày), SLA xử lý (30 ngày làm việc) và thời gian bồi hoàn (5 ngày làm việc). Mục đích là tránh để embedding nhầm các mốc cùng nằm trong một văn bản. Heuristic chỉ kiểm tra cụm từ đơn giản sau bỏ dấu, không phải bộ phân loại ngôn ngữ tổng quát.", "Bodyx")]
story += [P("Điểm không khớp mã clause","H2x"),Spacer(1,5),P("Ở nhánh hoàn tiền, rag_service.py so sánh với TT23-15A-HOANTIEN5, trong khi registry policies.yaml và policy_docs/_index.md dùng TT23-15A-BOIHOAN5. Vì vậy chunk hoàn tiền thực tế có thể không nhận được intent_boost 1.0. Test hiện kiểm tra mã HOANTIEN5 giả lập nên chưa phát hiện lệch giữa reranker và registry. Đây là điểm nên đồng bộ mã trong code và test.", "Calloutx"),PageBreak()]

# Page 7 end-to-end and limitations
story += [P("6. Từ câu hỏi đến câu trả lời có nguồn","H1x"),P("query_policy_chat điều phối guardrail, retrieval, prompt LLM và citation. Trình tự này quan trọng: không phải mọi câu hỏi đều đưa thẳng vào vector search.", "Bodyx")]
rows=[
["Giai đoạn","Hành vi"],
["Chuẩn hóa ngữ cảnh","Lấy tối đa bốn tin nhắn ngữ cảnh gần nhất, cắt mỗi mục tối đa 500 ký tự rồi ghép với câu hiện tại."],
["Guardrail","Chặn một số pattern prompt injection/jailbreak; kiểm tra câu hỏi có thuộc phạm vi chính sách hay không. Câu ngoài phạm vi bị từ chối trước retrieval."],
["Tra cứu hồ sơ tùy chọn","Nếu allow_ticket_lookup bật và câu hỏi có ticket/giao dịch hoặc hỏi trạng thái, đọc ticket/proposal/activity log từ database rồi trả trạng thái và bằng chứng. Nhánh này có thể kết thúc trước RAG chính sách."],
["Retrieval","Tìm kiếm lai top 3; mỗi context block kèm heading, trang nếu có, mã clause và excerpt được làm sạch/cắt gọn."],
["Generation","Gọi invoke_chat với prompt chuyên biệt và temperature 0.2. Prompt yêu cầu trả lời theo nguồn RAG và không tự quyết định ticket/số tiền."],
["Citation / fallback","Citation được dựng từ metadata chunk (clause_code, source_doc, page, heading, excerpt), không yêu cầu LLM tự phát minh nguồn. Nếu LLM lỗi, trả câu static dựa vào chunk đầu; nếu index/vector unavailable, dùng JSON hoặc registry/source fallback."]
]
story += [make_table(rows,[117,W-117],font="TableCellx",padd=5),Spacer(1,6)]
story += [P("Các artifact và đường fallback","H2x"),P("Build script ghi policy_index_chunks.json để lexical search/static fallback. ChromaDB lưu vector bền vững theo CHROMA_PERSIST_DIR, mặc định ./data/chroma. Manifest content hash điều khiển cập nhật tăng dần. Khi không có JSON chunk, RAG ghép chunk tạm từ từng policy registry record và đọc excerpt lại từ source_doc; điều này giữ được căn cứ có mã ngay cả khi vector index chưa build.", "Bodyx")]
story += [P("Giới hạn của snapshot hiện tại","H2x")]
story += [P("1. Chất lượng tiếng Việt của embedding chưa được định danh/pin trong code; cần kiểm tra model Chroma default và đánh giá trên câu tiếng Việt có dấu/không dấu.<br/>2. BM25-style thiếu IDF, không có stemming/tách từ tiếng Việt chuyên biệt hoặc dừng từ; cần đo retrieval thay vì suy từ câu trả lời.<br/>3. Ngưỡng score và phép đổi distance sang similarity chưa được hiệu chỉnh bằng benchmark.<br/>4. Clause boost hoàn tiền lệch mã như nêu ở trên.<br/>5. R1 có 126 câu, R2 có 20 ca; chúng hữu ích để kiểm thử chức năng nhưng còn nhỏ để suy luận tổng quát hóa.", "Smallx")]
story += [P("Gợi ý nghiệm thu RAG","H2x"),Spacer(1,5),P("Tạo bộ câu hỏi truy hồi có nhãn đoạn nguồn đúng; đo Recall@3, MRR hoặc nDCG; tách các câu hỏi 5/30/60 ngày; kiểm tra top chunk và citation cùng nhau; chạy lại khi sửa nguồn. Đồng thời pin embedding multilingual/version và đồng bộ mã clause trong registry, code và test.", "Calloutx")]
story += [P("Dữ liệu không thay quyết định tài chính","H2x"),P("Theo cấu trúc project, RAG cung cấp căn cứ giải thích chính sách; workflow quyết định hướng xử lý từ facts/rules; đề xuất hoàn tiền vẫn chuyển tới nhân viên có thẩm quyền. RAG không phải nguồn để tự thực thi hoàn tiền.", "Bodyx"),PageBreak()]

# Page 8 file inventory and references
story += [P("Phụ lục A. Kiểm kê file dưới data/","H1x"),P("Danh sách nguồn trong repository snapshot. Các artifact sinh khi build index chưa có sẵn trong cây data hiện tại.", "Bodyx")]
inventory=[
["Nhóm","File / nội dung"],
["Seed JSON","seed_transactions.json; seed_transactions_min.json; seed_customers.json; seed_tickets.json; seed_proposals.json; seed_approvers.json; seed_conversations.json"],
["Corpus","corpus/r1_nlu_corpus.json; corpus/r2_decision_corpus.json"],
["Workflow / cấu hình","workflow_versions/1.0.0.yaml; workflow/params.yaml; settlement_registry.yaml; holidays.yaml"],
["Policy registry","policies.yaml"],
["Văn bản merchant","policy_docs/chinh_sach_merchant/csm-ung-dung-ben-thu-ba.md"],
["Văn bản pháp lý","policy_docs/phap_ly/luat-91-2025-qh15-bvdlcn.md; nd-356-2025-cp.md; nd-52-2024-cp.md; tt-15-2024-nhnn.md; tt-17-2024-nhnn.md; tt-40-2024-nhnn.md; vbhn-26-nhnn-thanh-toan-khong-dung-tien-mat.md"],
["SOP nội bộ","policy_docs/sop_noi_bo/sop-chuyen-nham.md; sop-dieu-tra-giao-dich.md; sop-doi-soat-doi-tac.md; sop-gian-lan.md; sop-hoan-tien-dich-vu.md; sop-trung-lap.md; sop-xem-xet-thu-cong.md"],
["Tài liệu giải thích / mapping","policy_docs/README.md; policy_docs/_index.md (index sinh tự động)"]
]
story += [make_table(inventory,[112,W-112],font="TableCellx",padd=5),Spacer(1,7)]
story += [P("Artifact sinh khi lập RAG index","H2x"),P("data/policy_index_chunks.json: nội dung chunk và metadata dùng cho BM25/static fallback. data/policy_index_manifest.json: content hash để nhận diện chunk mới/sửa. data/chroma/: persistent vector collection policy_chunks. Các artifact này được tạo bởi build_policy_vector_index.py; chúng không xuất hiện trong snapshot hiện tại và không nên chỉnh tay.", "Bodyx")]
story += [P("Phụ lục B. Bản đồ mã nguồn và tài liệu","H1x")]
sources=[
["Chủ đề","Nguồn repo"],
["Nạp seed","src/services/seed_data.py; src/services/state_machine.py; src/services/approval_service.py; src/services/conversation_service.py"],
["Sinh corpus","scripts/build_nlu_corpus.py; scripts/build_corpus.py; scripts/build_conversation_fixture.py"],
["Registry và trích dẫn","data/policies.yaml; src/services/policy_service.py; data/policy_docs/_index.md; scripts/gen_policy_docs_index.py"],
["Chunk và vector index","src/services/policy_index_service.py; src/services/pdf_policy_loader.py; scripts/build_policy_vector_index.py"],
["Truy hồi và trả lời","src/services/rag_service.py; src/services/llm_provider.py; docs/03-ky-thuat/03-ai-rag-va-quan-sat.md"]
]
story += [make_table(sources,[137,W-137],font="TableCellx",padd=4),Spacer(1,5)]
story += [P("Nguồn chính thức để rà soát tham chiếu pháp luật","H2x")]
story += [P('C\u1ed5ng v\u0103n b\u1ea3n Ch\u00ednh ph\u1ee7: <link href="https://vanban.chinhphu.vn/?classid=1&amp;docid=214590&amp;pageid=27160" color="#23789A">Lu\u1eadt 91/2025/QH15 v\u1ec1 b\u1ea3o v\u1ec7 d\u1eef li\u1ec7u c\u00e1 nh\u00e2n</link> (trang ghi ng\u00e0y hi\u1ec7u l\u1ef1c 01/01/2026); <link href="https://vanban.chinhphu.vn/?classid=1&amp;docid=210262&amp;orggroupid=2&amp;pageid=27160" color="#23789A">Ngh\u1ecb \u0111\u1ecbnh 52/2024/N\u0110-CP</link>; <link href="https://vanban.chinhphu.vn/?classid=1&amp;docid=215526&amp;pageid=27160" color="#23789A">Th\u00f4ng t\u01b0 30/2025/TT-NHNN</link> s\u1eeda \u0111\u1ed5i Th\u00f4ng t\u01b0 15/2024; v\u00e0 <link href="https://vanban.chinhphu.vn/?classid=0&amp;docid=218213&amp;pageid=27160" color="#23789A">Th\u00f4ng t\u01b0 22/2026/TT-NHNN</link> s\u1eeda \u0111\u1ed5i Th\u00f4ng t\u01b0 40/2024. \u0110\u00e2y l\u00e0 danh s\u00e1ch ki\u1ec3m tra ngu\u1ed3n, kh\u00f4ng ph\u1ea3i k\u1ebft lu\u1eadn ph\u00e1p l\u00fd v\u1ec1 ph\u1ea1m vi \u00e1p d\u1ee5ng.', "Smallx")]
story += [Spacer(1,5),P("Kết luận","H2x"),P("Project tổ chức dữ liệu theo chuỗi truy nguyên: dữ kiện giao dịch và khiếu nại; ruleset và parameters; mã điều khoản; văn bản nguồn; chunk truy hồi; câu trả lời có citation. Giá trị kỹ thuật chính là giữ tách biệt dữ liệu demo, logic quyết định và căn cứ giải thích. Để nâng độ tin cậy cần cập nhật corpus pháp lý theo nguồn chính thức, đồng bộ mã điều khoản và đánh giá retrieval độc lập với chất lượng văn phong LLM.", "Bodyx")]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)



