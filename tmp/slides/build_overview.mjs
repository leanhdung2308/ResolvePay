import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const root="D:/Downloads/vinapay-dispute-resolution-main/vinapay-dispute-resolution-main";
const build=path.join(root,"tmp/slides");
const out=path.join(root,"output/presentation/VinaPay_Tong_quan_de_tai_12_slides_v2.pptx");
const skill="C:/Users/ASUS/.codex/plugins/cache/openai-primary-runtime/presentations/26.1011.11113/skills/presentations";
process.env.RUNTIME_NODE_MODULES="C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules";
process.env.RUNTIME_NODE="C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe";
const artifact="C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";
const {Presentation,PresentationFile}=await import(pathToFileURL(artifact).href);
const {resolvePresentationFont,finalizePresentation}=await import(pathToFileURL(path.join(skill,"container_tools/artifact_tool_utils.mjs")).href);
const font=resolvePresentationFont({fontFamily:"Arial"});
await fs.mkdir(build,{recursive:true});

const K={navy:"#173B57",blue:"#23789A",teal:"#4E9B91",gold:"#E5A63B",ink:"#20313D",muted:"#5C6B73",pale:"#EAF3F7",mint:"#E5F1ED",paper:"#FFFFFF",line:"#CBD9DF",red:"#A8463D"};
const deck=Presentation.create({slideSize:{width:1280,height:720}});
function box(s,x,y,w,h,fill,stroke="none",shape="rect") { return s.shapes.add({geometry:shape,position:{left:x,top:y,width:w,height:h},fill,line:{fill:stroke,width:stroke==="none"?0:1}}); }
function txt(s,v,x,y,w,h,o={}) { const sh=s.shapes.add({geometry:"textbox",position:{left:x,top:y,width:w,height:h},fill:"none",line:{fill:"none",width:0}}); sh.text=v; sh.text.style={typeface:font,fontSize:o.size??20,bold:o.bold??false,italic:o.italic??false,color:o.color??K.ink,autoFit:"shrinkText",verticalAlignment:o.valign??"middle"}; return sh; }
function note(s,v){s.speakerNotes.textFrame.setText(v);}
function slide(title,n,{cover=false,bg=K.paper}={}){
 const s=deck.slides.add(); s.background.fill=bg;
 if(!cover){ box(s,0,0,1280,11,K.teal); txt(s,title,68,36,1140,59,{size:33,bold:true,color:K.navy}); box(s,68,103,64,4,K.gold); txt(s,`VINAPAY  |  TỔNG QUAN ĐỀ TÀI                                      ${String(n).padStart(2,"0")} / 12`,68,681,1145,18,{size:11,color:K.muted}); }
 return s;
}
function list(s,items,x,y,w,{size=19,gap=50,color=K.ink,bulletColor=K.teal}={}){
 items.forEach((v,i)=>{box(s,x,y+i*gap+13,8,8,bulletColor);txt(s,v,x+22,y+i*gap,w-22,gap-4,{size,color});});
}

// 1. Cover
{
 const s=slide("",1,{cover:true,bg:K.navy});
 box(s,0,0,18,720,K.teal); box(s,78,116,7,136,K.gold);
 txt(s,"ĐỀ TÀI PROJECT",112,106,950,32,{size:18,bold:true,color:"#A8D1D5"});
 txt(s,"AI hỗ trợ tiếp nhận\nvà xử lý khiếu nại\ngiao dịch ví điện tử",112,159,1020,206,{size:44,bold:true,color:K.paper});
 txt(s,"Thiết kế có kiểm soát | Trường hợp minh họa VinaPay",112,398,1000,40,{size:24,color:"#D7E6EB"});
 box(s,112,482,70,4,K.gold);
 txt(s,"Nghiên cứu liên quan • Dữ liệu • Kỹ thuật • Quy trình • Hướng phát triển",112,508,1045,38,{size:18,color:"#B9D3DA"});
 txt(s,"Bản trình bày  |  13/10/2026",112,632,600,24,{size:14,color:"#B9D3DA"});
 note(s,"Phạm vi và mô tả dự án dựa trên repo VinaPay. Đây là bản demo, không phải hệ thống ví đang kết nối ngân hàng thật.");
}

// 2. Introduction
{
 const s=slide("Giới thiệu đề tài",2);
 txt(s,"Bài toán",72,146,180,32,{size:17,bold:true,color:K.blue});
 txt(s,"Khiếu nại giao dịch cần đối chiếu dữ liệu, chính sách, trạng thái đối tác và quyền xử lý.",72,185,510,120,{size:26,bold:true,color:K.navy});
 box(s,624,148,2,366,K.line);
 txt(s,"Mục tiêu project",672,146,400,32,{size:17,bold:true,color:K.blue});
 list(s,["Tiếp nhận khiếu nại qua form hoặc trợ lý hội thoại","Điều tra dựa trên dữ liệu giao dịch và quy tắc","Tra cứu chính sách có dẫn nguồn","Chuyển quyết định tài chính cho nhân viên phê duyệt"],672,190,500,{size:19,gap:72});
 box(s,72,548,1095,56,K.pale);
 txt(s,"Nguyên tắc: AI hỗ trợ phân loại/tra cứu; không tự quyết định hay thực thi hoàn tiền.",91,554,1055,43,{size:19,bold:true,color:K.navy});
 note(s,"Nguồn nội bộ: docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md; docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md.");
}

// 3. Scope and users
{
 const s=slide("Phạm vi và người dùng",3);
 const col=[75,465,850];
 txt(s,"KHÁCH HÀNG",col[0],154,300,32,{size:17,bold:true,color:K.blue});
 txt(s,"Đăng nhập\nChọn giao dịch\nGửi và theo dõi khiếu nại\nHỏi chính sách",col[0],205,300,170,{size:21});
 box(s,410,155,1,310,K.line);
 txt(s,"NHÂN VIÊN",col[1],154,300,32,{size:17,bold:true,color:K.blue});
 txt(s,"Xem hồ sơ\nDuyệt theo cấp\nYêu cầu xem xét thủ công\nKiểm tra audit trail",col[1],205,310,170,{size:21});
 box(s,797,155,1,310,K.line);
 txt(s,"PHẠM VI CASE",col[2],154,300,32,{size:17,bold:true,color:K.blue});
 txt(s,"Chuyển nhầm\nTiền chưa đến\nTrừ tiền hai lần\nHoàn tiền dịch vụ\nVấn đề khác",col[2],205,310,200,{size:21});
 box(s,75,520,1090,64,K.navy);
 txt(s,"Demo với dữ liệu seed. Ngoài phạm vi: kết nối ngân hàng/rail thật, OCR và hoàn tiền tự động.",95,526,1050,50,{size:18,bold:true,color:K.paper});
 note(s,"Nguồn: docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md. Project có năm nhóm tiếp nhận; bộ corpus NLU hiện gồm bốn nhãn, còn other_problem được chuyển người xem xét.");
}

// 4. Related research
{
 const s=slide("Nghiên cứu liên quan",4);
 const y=[145,250,355,460];
 const refs=[
  ["2016 | Phân loại khiếu nại","RNN + word embeddings; thử trên 8.439 khiếu nại của một công ty.","Bài học: ngữ cảnh văn bản hữu ích; dữ liệu theo miền giới hạn khả năng khái quát."],
  ["2020 | RAG","Lewis et al. kết hợp bộ truy hồi với mô hình sinh cho tác vụ cần tri thức ngoài.","Bài học: dùng tài liệu truy hồi; chất lượng vẫn phụ thuộc truy hồi và nguồn."],
  ["2022 | Chất lượng nhãn","Nghiên cứu BANKING77 cảnh báo nhãn lỗi có thể làm sai lệch đánh giá phân loại.","Bài học: cần rà nhãn, taxonomy và các ca mơ hồ."],
  ["2024 | Đánh giá RAG","RAGAs tách đánh giá chất lượng ngữ cảnh, tính faithful và câu trả lời.","Bài học: không đánh giá RAG bằng độ trôi chảy đơn thuần."]
 ];
 refs.forEach((r,i)=>{
  txt(s,r[0],78,y[i],250,28,{size:17,bold:true,color:K.blue});
  txt(s,r[1],340,y[i]-2,415,54,{size:17,bold:true,color:K.navy});
  txt(s,r[2],790,y[i]-2,395,66,{size:16,color:K.muted});
  box(s,78,y[i]+76,1098,1,K.line);
 });
 txt(s,"Khoảng trống của project: tích hợp phân loại, RAG chính sách và phê duyệt người thật trong một luồng có thể kiểm thử.",78,588,1090,44,{size:17,bold:true,color:K.green});
 note(s,"Nguồn nghiên cứu: Assawinjaipetch et al. (2016), https://aclanthology.org/W16-5205/ ; Lewis et al. (2020), https://arxiv.org/abs/2005.11401 ; Ying & Thomas (2022), https://aclanthology.org/2022.insights-1.19/ ; Es et al. (2024), https://aclanthology.org/2024.eacl-demo.16/ . Tóm lược giới hạn theo phạm vi nội dung công bố, không hàm ý so sánh trực tiếp các mô hình.");
}

// 5. Evaluation corpora
{
 const s=slide("Bộ dữ liệu đánh giá",5);
 txt(s,"126",75,142,235,95,{size:66,bold:true,color:K.navy});
 txt(s,"câu NLU tiếng Việt",75,236,310,34,{size:20,bold:true,color:K.blue});
 txt(s,"Gán nhãn thủ công; 4 nhóm:\nchuyển nhầm 37 | tiền chưa đến 35\ntrừ tiền hai lần 26 | hoàn tiền 28",75,284,360,112,{size:18});
 box(s,458,157,2,319,K.line);
 txt(s,"ĐỘ KHÓ",500,152,190,26,{size:16,bold:true,color:K.blue});
 txt(s,"46 dễ",500,197,185,38,{size:24,bold:true,color:K.teal});
 txt(s,"54 trung bình",500,251,245,38,{size:24,bold:true,color:K.navy});
 txt(s,"26 khó",500,305,190,38,{size:24,bold:true,color:K.gold});
 txt(s,"20",830,142,200,95,{size:66,bold:true,color:K.navy});
 txt(s,"case kiểm tra quyết định",830,236,330,34,{size:20,bold:true,color:K.blue});
 txt(s,"Rà logic workflow / rule\nKhông phải corpus hội thoại thật",830,284,340,82,{size:18});
 box(s,75,510,1095,68,K.pale);
 txt(s,"Đây là corpus demo nội bộ; không phải tập log production. Chưa có train/test split được công bố trong file corpus.",94,517,1055,52,{size:17,bold:true,color:K.navy});
 note(s,"Nguồn: data/corpus/r1_nlu_corpus.json (126 case, gán nhãn thủ công theo header scripts/build_nlu_corpus.py); data/corpus/r2_decision_corpus.json (20 case). Phân bố NLU trong file: chuyen_nham 37, tien_chua_ve 35, tru_tien_hai_lan 26, hoan_tien 28; độ khó easy 46, medium 54, hard 26. Không suy diễn các mẫu là dữ liệu khách hàng thật.");
}

// 6. Demo and policy data
{
 const s=slide("Dữ liệu demo và kho chính sách",6);
 txt(s,"DỮ LIỆU SEED",75,144,300,28,{size:17,bold:true,color:K.blue});
 const seeds=[["6","tài khoản"],["21","giao dịch"],["10","ticket"],["11 / 57","hội thoại / tin nhắn"]];
 seeds.forEach((a,i)=>{const xx=75+(i%2)*280,yy=191+Math.floor(i/2)*134;txt(s,a[0],xx,yy,240,57,{size:38,bold:true,color:K.navy});txt(s,a[1],xx,yy+58,245,30,{size:18,color:K.muted});});
 box(s,630,150,2,360,K.line);
 txt(s,"POLICY CORPUS",680,144,400,28,{size:17,bold:true,color:K.blue});
 txt(s,"15",680,187,190,73,{size:52,bold:true,color:K.navy});
 txt(s,"tài liệu Markdown",680,254,340,30,{size:20,bold:true,color:K.blue});
 txt(s,"7 văn bản pháp lý\n8 SOP/chính sách nội bộ\nRegistry có 20 điều khoản gắn nguồn/anchor",680,308,475,120,{size:19});
 box(s,75,530,1095,58,K.mint);
 txt(s,"Nguồn seed phục vụ demo và kiểm thử; không đại diện quy mô hay phân bố khiếu nại ngoài thực tế.",95,537,1050,43,{size:17,bold:true,color:K.green});
 note(s,"Số liệu đếm trực tiếp từ data/seed_transactions.json (6 accounts, 21 transactions), data/seed_tickets.json (10), data/seed_conversations.json (11 conversations, 57 messages). Kho tài liệu: 15 file nội dung .md trong data/policy_docs (7 pháp lý, 8 nội bộ/chính sách; loại _index/README khỏi số đếm); data/policies.yaml và README corpus nêu 20 clauses có source/anchor. Thông tin có thể đổi theo nhánh repo.");
}

// 7. Techniques
{
 const s=slide("Kỹ thuật chính trong hệ thống",7);
 const rows=[
  ["NLU phân loại","Chuẩn hóa tiếng Việt (bỏ dấu/viết tắt), pattern + từ khóa, điểm theo nhãn; output nhãn và evidence span."],
  ["Điều phối nghiệp vụ","LangGraph/state machine; rule engine quyết định nhánh; tool điều tra chỉ đọc."],
  ["Policy RAG","Chunk tài liệu + BM25 + Chroma vector search; weighted fusion, rerank một số ý định thời hạn; citation đọc lại từ nguồn."],
  ["An toàn thực thi","RBAC/owner guard, tier approval, snapshot recheck, idempotency, ledger và audit log."]
 ];
 rows.forEach((r,i)=>{
  const yy=145+i*104;
  txt(s,`0${i+1}`,78,yy+4,70,38,{size:29,bold:true,color:i===2?K.teal:K.gold});
  txt(s,r[0],164,yy,242,38,{size:20,bold:true,color:K.navy});
  txt(s,r[1],426,yy-2,730,69,{size:18});
  box(s,164,yy+70,990,1,K.line);
 });
 txt(s,"Không fine-tune mô hình riêng trong cấu hình hiện tại.",80,575,1080,40,{size:18,bold:true,color:K.red});
 note(s,"Nguồn: src/services/nlu_service.py; src/agents/interpreter.py; src/services/rag_service.py; src/services/policy_index_service.py; docs/03-ky-thuat/02-api-du-lieu-va-bao-mat.md; docs/03-ky-thuat/03-ai-rag-va-quan-sat.md.");
}

// 8. Models and providers
{
 const s=slide("Mô hình AI và vai trò",8);
 txt(s,"PHÂN LOẠI KHIẾU NẠI",75,145,455,30,{size:17,bold:true,color:K.blue});
 txt(s,"Bộ NLU deterministic trong code",75,190,500,43,{size:25,bold:true,color:K.navy});
 txt(s,"Từ điển/pattern + điểm số; tập nhãn đóng; không tự tạo ticket. Khách xác nhận kết quả.",75,250,480,104,{size:19});
 box(s,620,150,2,360,K.line);
 txt(s,"LLM CHO CÁC BỀ MẶT ĐƯỢC PHÉP",675,145,520,30,{size:17,bold:true,color:K.blue});
 const providers=["Mistral  |  mistral-small-2603","OpenAI  |  gpt-5.6-terra","Gemini  |  gemini-2.5-flash"];
 providers.forEach((v,i)=>{const yy=200+i*73;txt(s,`${i+1}`,680,yy,52,45,{size:27,bold:true,color:i===0?K.teal:K.gold});txt(s,v,740,yy,440,45,{size:21,bold:true,color:K.navy});});
 txt(s,"Gọi tuần tự theo fallback; không provider nào khả dụng thì dùng fallback nghiệp vụ.",680,438,480,66,{size:17,color:K.muted});
 box(s,75,550,1095,52,K.pale);
 txt(s,"LLM hỗ trợ sinh câu trả lời chính sách trên context truy hồi; không là nguồn sự thật về giao dịch.",95,556,1055,40,{size:17,bold:true,color:K.navy});
 note(s,"Nguồn: src/services/nlu_service.py; src/services/llm_provider.py; docs/03-ky-thuat/01-tech-stack.md; docs/03-ky-thuat/03-ai-rag-va-quan-sat.md. Provider/model là cấu hình hiện tại theo tài liệu repo, không phải lựa chọn đánh giá so sánh. Không tuyên bố model được fine-tune.");
}

// 9. Process
{
 const s=slide("Quy trình thực hiện và xử lý khiếu nại",9);
 const labels=["1  Tiếp nhận","2  Xác thực\n+ tạo ticket","3  Điều tra\nread-only","4  Kết quả /\nproposal","5  Duyệt nếu có\ntác động tiền","6  Thực thi\nsau duyệt"];
 const xs=[65,265,465,665,865,1065];
 labels.forEach((v,i)=>{
  const fill=i===4?"#F8F0DD":i===5?K.navy:i===2?K.mint:K.pale;
  box(s,xs[i],230,150,116,fill,fill===K.navy?K.navy:K.line);
  txt(s,v,xs[i]+9,244,132,88,{size:18,bold:true,color:fill===K.navy?K.paper:K.navy});
  if(i<5) txt(s,"→",xs[i]+153,266,41,42,{size:24,bold:true,color:i===3?K.gold:K.teal});
 });
 txt(s,"Không cần tác động tiền → kết thúc / chờ đối tác / xem xét thủ công. Chỉ proposal tài chính mới qua duyệt; chỉ sau duyệt mới thực thi.",89,408,1085,52,{size:18,color:K.ink});
 box(s,88,492,1087,74,K.navy);
 txt(s,"Ranh giới bắt buộc: không có đường từ đề xuất AI đi thẳng tới thực thi hoàn tiền.",111,500,1045,56,{size:20,bold:true,color:K.paper});
 note(s,"Nguồn: docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md; ARCHITECTURE.md; src/services/approval_service.py. Sơ đồ rút gọn, các nhánh cụ thể tùy loại khiếu nại và trạng thái.");
}

// 10. Evaluation
{
 const s=slide("Đánh giá: kiểm thử và chỉ số",10);
 const blocks=[
  ["Phân loại","126 ca NLU","Accuracy, macro-F1, lỗi theo nhãn/độ khó"],
  ["Quyết định","20 ca workflow","Pass/fail theo expected route và facts"],
  ["Policy RAG","Câu hỏi có gold source","Citation, context relevance, faithfulness; human spot-check"],
  ["An toàn","Case âm tính","Owner/RBAC, chưa duyệt, snapshot đổi, retry"],
  ["E2E / fallback","Luồng khách-nhân viên","Hoàn tất, trạng thái nhất quán, lỗi provider/index"]
 ];
 blocks.forEach((r,i)=>{
  const yy=144+i*88;
  if(i%2===0) box(s,72,yy,1100,75,K.pale);
  txt(s,r[0],90,yy+6,215,30,{size:18,bold:true,color:K.navy});
  txt(s,r[1],328,yy+5,270,32,{size:17,bold:true,color:K.blue});
  txt(s,r[2],625,yy+2,520,59,{size:17});
 });
 txt(s,"Chưa có kết quả eval hoàn chỉnh trong report.md: các ô Actual vẫn để trống. Không trình bày target như kết quả đạt được.",80,596,1090,41,{size:16,bold:true,color:K.red});
 note(s,"Nguồn: data/corpus/r1_nlu_corpus.json; data/corpus/r2_decision_corpus.json; docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md; eval/results/report.md. File report hiện có target placeholder, chưa có actual metrics. RAGAs là tham khảo đánh giá, không khẳng định đã tích hợp chạy.");
}

// 11. Further development
{
 const s=slide("Hướng phát triển tiếp theo",11);
 const stages=[
  ["01","Dữ liệu và đánh giá","Mở rộng ca khó; kiểm tra nhãn độc lập; tạo tập câu hỏi policy có gold citation; chạy benchmark và lưu actual results."],
  ["02","Trải nghiệm và vận hành","Đo usability/latency; theo dõi fallback, lỗi provider, citation và audit; cải thiện khả năng tiếp cận."],
  ["03","Workflow có quản trị","Mở rộng mô phỏng/replay, version hóa rule, phê duyệt thay đổi workflow và kiểm soát rollback."],
  ["04","Sẵn sàng production","Security review, bảo vệ PII, kiểm tra pháp lý hiện hành, tích hợp đối tác trong sandbox; chỉ cân nhắc production sau phê duyệt riêng."]
 ];
 stages.forEach((r,i)=>{
  const yy=145+i*110;
  txt(s,r[0],78,yy,70,46,{size:31,bold:true,color:i===3?K.teal:K.gold});
  txt(s,r[1],165,yy,280,37,{size:20,bold:true,color:K.navy});
  txt(s,r[2],465,yy-4,700,77,{size:17});
  box(s,165,yy+76,1000,1,K.line);
 });
 txt(s,"Các bước production đòi hỏi dữ liệu/ủy quyền và rà soát bổ sung; không nằm trong cam kết hiện tại của demo.",80,602,1080,34,{size:16,bold:true,color:K.muted});
 note(s,"Hướng phát triển suy ra từ phạm vi hiện tại và các giới hạn ghi trong docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md; docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md; docs/03-ky-thuat/02-api-du-lieu-va-bao-mat.md.");
}

// 12. References and takeaway
{
 const s=slide("Tài liệu tham khảo và kết luận",12);
 txt(s,"KẾT LUẬN",75,143,250,30,{size:17,bold:true,color:K.blue});
 txt(s,"VinaPay minh họa cách dùng AI để hỗ trợ tiếp nhận và tra cứu, trong khi quyết định tiền vẫn qua quy trình kiểm soát của con người.",75,185,475,156,{size:25,bold:true,color:K.navy});
 box(s,615,150,2,398,K.line);
 txt(s,"NGHIÊN CỨU CHÍNH",665,143,400,30,{size:17,bold:true,color:K.blue});
 txt(s,"Assawinjaipetch et al. (2016) | Complaint classification\naclanthology.org/W16-5205/\n\nLewis et al. (2020) | Retrieval-Augmented Generation\narxiv.org/abs/2005.11401\n\nYing & Thomas (2022) | Label Errors in BANKING77\naclanthology.org/2022.insights-1.19/\n\nEs et al. (2024) | RAGAs\naclanthology.org/2024.eacl-demo.16/",665,184,535,326,{size:15});
 box(s,75,578,1095,47,K.pale);
 txt(s,"Repo: docs/01-nen-tang • docs/02-nghiep-vu • docs/03-ky-thuat • docs/04-kiem-thu • data/",92,583,1055,36,{size:15,bold:true,color:K.navy});
 note(s,"Nguồn external: https://aclanthology.org/W16-5205/ ; https://arxiv.org/abs/2005.11401 ; https://aclanthology.org/2022.insights-1.19/ ; https://aclanthology.org/2024.eacl-demo.16/ . Nội dung project: docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md; docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md; docs/03-ky-thuat/01-tech-stack.md; docs/03-ky-thuat/03-ai-rag-va-quan-sat.md; data/.");
}

if(deck.slides.items.length!==12) throw new Error(`Expected 12 slides, got ${deck.slides.items.length}`);
for(let i=0;i<deck.slides.items.length;i++){
 const im=await deck.export({slide:deck.slides.items[i],format:"png",scale:1});
 await fs.writeFile(path.join(build,`overview-${String(i+1).padStart(2,"0")}.png`),new Uint8Array(await im.arrayBuffer()));
}
const candidate=path.join(build,"overview-candidate.pptx");
await(await PresentationFile.exportPptx(deck)).save(candidate);
const res=await finalizePresentation({
 explicitTotalSlideCount:12,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],
 workspaceDir:root,candidatePath:candidate,finalPath:out,
 pythonExecutable:"C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe",
 integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
 layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
 layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit"],
 fontPolicy:{basis:"design",families:["Arial"]},verifyArtifactToolImport:true,
 receiptPath:path.join(build,"overview-validation-v2.json")
});
console.log(JSON.stringify(res));
