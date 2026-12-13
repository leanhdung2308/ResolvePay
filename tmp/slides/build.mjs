import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const workspaceDir = "D:/Downloads/vinapay-dispute-resolution-main/vinapay-dispute-resolution-main";
const TMP_DIR = path.join(workspaceDir, "tmp/slides");
const FINAL_PPTX = path.join(workspaceDir, "output/presentation/VinaPay_3_giai_doan_10_slide.pptx");
const SKILL_DIR = "C:/Users/ASUS/.codex/plugins/cache/openai-primary-runtime/presentations/26.904.11930/skills/presentations";
const runtimeArtifact = "C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";
process.env.RUNTIME_NODE_MODULES = "C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules";
process.env.RUNTIME_NODE = "C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe";
const { Presentation, PresentationFile } = await import(pathToFileURL(runtimeArtifact).href);
const { resolvePresentationFont, finalizePresentation } = await import(pathToFileURL(path.join(SKILL_DIR, "container_tools/artifact_tool_utils.mjs")).href);
await fs.mkdir(TMP_DIR, { recursive: true });
const font = resolvePresentationFont({ fontFamily: "Arial" });

const C = { navy:"#173B57", blue:"#23789A", teal:"#4E9B91", gold:"#E5A63B", ink:"#20313D", muted:"#5C6B73", pale:"#EAF3F7", white:"#FFFFFF", line:"#C9D8DF", green:"#347A68", red:"#B5534B" };
const p = Presentation.create({ slideSize: { width:1280, height:720 } });

function text(slide, value, x, y, w, h, opts={}) {
  const s = slide.shapes.add({ geometry:"textbox", position:{left:x,top:y,width:w,height:h}, fill:"none", line:{fill:"none",width:0} });
  s.text = value;
  s.text.style = { typeface:font, fontSize:opts.size ?? 22, color:opts.color ?? C.ink, bold:opts.bold ?? false, italic:opts.italic ?? false, autoFit:"shrinkText", verticalAlignment:"middle" };
  return s;
}
function rect(slide, x,y,w,h, fill, line="none", radius=false) {
  return slide.shapes.add({ geometry: radius ? "roundRect" : "rect", position:{left:x,top:y,width:w,height:h}, fill, line:{fill:line,width:line==="none"?0:1} });
}
function base(title, n, opts={}) {
  const s=p.slides.add(); s.background.fill=opts.bg ?? C.white;
  if (!opts.cover) {
    rect(s,0,0,1280,12,C.teal);
    text(s,title,70,42,1135,58,{size:34,bold:true,color:C.navy});
    rect(s,70,112,60,4,C.gold);
    text(s,`VINAPAY  /  ĐỀ XUẤT NGHIÊN CỨU                         ${String(n).padStart(2,"0")} / 10`,70,680,1140,20,{size:12,color:C.muted});
  }
  return s;
}
function notes(slide, value){ slide.speakerNotes.textFrame.setText(value); }

// 1. Cover
{
  const s=base("",1,{cover:true,bg:C.navy});
  rect(s,0,0,18,720,C.teal); rect(s,82,104,8,126,C.gold);
  text(s,"HỒ SƠ ĐỀ XUẤT NGHIÊN CỨU",120,92,980,35,{size:19,bold:true,color:"#A8D1D5"});
  text(s,"AI hỗ trợ xử lý\nkhiếu nại giao dịch\nvới kiểm soát của con người",120,160,1000,210,{size:45,bold:true,color:C.white});
  text(s,"Trường hợp minh họa: hệ thống VinaPay",120,398,930,42,{size:25,color:"#D7E6EB"});
  text(s,"Đề cương  •  Tổng quan tài liệu  •  Phương pháp thực hiện",120,490,950,34,{size:20,color:"#A8D1D5"});
  text(s,"Bản nháp để trao đổi và xin duyệt",120,620,850,25,{size:15,color:"#D7E6EB"});
  notes(s,"Tài liệu tổng hợp từ repo VinaPay. Đây là đề xuất nghiên cứu để xin ý kiến giảng viên, không phải đề cương đã được phê duyệt.");
}

// 2. Problem and project premise
{
  const s=base("Bài toán và định hướng dự án",2);
  text(s,"Khiếu nại cần phối hợp dữ liệu giao dịch, chính sách, quyền hạn và phản hồi khách hàng.",70,145,1090,70,{size:27,bold:true,color:C.ink});
  rect(s,70,240,5,280,C.teal);
  text(s,"MỤC TIÊU",100,248,250,30,{size:17,bold:true,color:C.blue});
  text(s,"Xây dựng bản demo hỗ trợ tiếp nhận, điều tra và điều phối xử lý khiếu nại ví điện tử.",100,286,460,114,{size:23});
  text(s,"NGUYÊN TẮC THIẾT KẾ",660,248,400,30,{size:17,bold:true,color:C.blue});
  text(s,"Dữ liệu do service cung cấp\nAI chỉ gợi ý / tra cứu\nNhân viên duyệt hành động tài chính",660,286,470,145,{size:22});
  rect(s,100,472,1030,66,C.pale);
  text(s,"Phạm vi là bản demo; chưa kết nối ngân hàng hoặc đường thanh toán thật.",125,480,980,50,{size:20,bold:true,color:C.navy});
  notes(s,"Nguồn: docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md; docs/01-nen-tang/02-kien-truc-va-quyet-dinh.md.");
}

// 3. Scope
{
  const s=base("Phạm vi sản phẩm VinaPay",3);
  const xs=[90,465,840];
  const phases=[
    ["v1","NỀN TẢNG","Form khiếu nại\nĐiều tra theo rule\nDuyệt nhiều cấp\nAudit trail"],
    ["v2","MỞ RỘNG","P2P / merchant\nSổ kép\nWorkflow có version\nMô phỏng lỗi"],
    ["v3","HIỆN HÀNH","Hội thoại và NLU\nPolicy RAG\nHồ sơ hội thoại\nTrợ lý AI tách nhiệm vụ"]
  ];
  phases.forEach((q,i)=>{
    text(s,q[0],xs[i],170,100,58,{size:42,bold:true,color:i===2?C.teal:C.navy});
    rect(s,xs[i],238,270,3,i===2?C.teal:C.gold);
    text(s,q[1],xs[i],255,300,30,{size:17,bold:true,color:C.blue});
    text(s,q[2],xs[i],303,300,154,{size:21});
  });
  text(s,"Ngoài phạm vi hiện tại: OCR • kết nối rail ngân hàng thật • sinh workflow bằng ngôn ngữ tự nhiên",90,540,1080,52,{size:19,bold:true,color:C.muted});
  notes(s,"Nguồn: docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md. v1-v3 là các phiên bản sản phẩm, khác với ba giai đoạn nghiên cứu trong bài trình bày.");
}

// 4. Literature landscape
{
  const s=base("Tổng quan tài liệu theo chủ đề",4);
  const rows=[
    ["RAG / QA dựa trên nguồn","Truy hồi tri thức ngoài mô hình để hỗ trợ câu trả lời có căn cứ.","VinaPay: hybrid retrieval + citation từ policy docs."],
    ["Quản trị rủi ro AI","Govern, Map, Measure, Manage rủi ro theo bối cảnh sử dụng.","VinaPay: giới hạn vai trò LLM, đo và ghi nhận rủi ro."],
    ["Human-in-the-loop","Dừng luồng để người có thẩm quyền xem xét trước khi tiếp tục.","VinaPay: proposal tài chính phải chờ phê duyệt."],
    ["Kiểm thử phần mềm","Kiểm bất biến, phân quyền, API, UI và E2E.","VinaPay: kiểm thử không-owner, vượt cấp, chưa duyệt, lỗi RAG."]
  ];
  const y0=155, rowH=104;
  rows.forEach((r,i)=>{
    const y=y0+i*rowH;
    if(i%2===0) rect(s,70,y,1140,rowH-4,C.pale);
    text(s,r[0],90,y+12,250,34,{size:19,bold:true,color:C.navy});
    text(s,r[1],370,y+7,390,77,{size:18});
    text(s,r[2],790,y+7,390,77,{size:18,color:C.green});
  });
  text(s,"Nguồn nền tảng: Lewis et al. (2020) • NIST AI RMF 1.0 • LangGraph HITL docs",75,590,1125,35,{size:16,color:C.muted});
  notes(s,"Nguồn học thuật/kỹ thuật: Lewis et al. (2020), https://arxiv.org/abs/2005.11401; NIST AI RMF 1.0, https://doi.org/10.6028/NIST.AI.100-1; LangGraph human-in-the-loop docs, https://langchain-ai.github.io/langgraph/how-tos/human_in_the_loop/review-tool-calls/. Repo: docs/03-ky-thuat/03-ai-rag-va-quan-sat.md; docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md.");
}

// 5. Gap and positioning
{
  const s=base("Khoảng trống và định vị đề tài",5);
  text(s,"Bốn vấn đề thiết kế cần được xử lý và kiểm chứng trong bản demo",70,145,1090,46,{size:24,bold:true,color:C.ink});
  const ys=[218,300,382,464];
  const left=["AI có thể lẫn tư vấn với hành động","RAG có thể thiếu nguồn hoặc trích sai","Agent có thể vượt quyền hoặc ghi tiền","Hiệu quả có thể bị tuyên bố khi chưa đo"];
  const right=["Tách triage và policy Q&A; khách xác nhận trước khi tạo ticket","Trả citation từ nguồn; kiểm câu ngoài phạm vi và fallback","Tool điều tra chỉ đọc; backend buộc phê duyệt, snapshot, audit","Chốt corpus, baseline, metrics và môi trường trước khi kết luận"];
  ys.forEach((y,i)=>{
    text(s,left[i],90,y,430,58,{size:19,bold:true,color:C.navy});
    text(s,"→",540,y+4,50,40,{size:28,bold:true,color:C.gold});
    text(s,right[i],600,y,560,60,{size:19,color:C.green});
    rect(s,90,y+68,1060,1,C.line);
  });
  rect(s,90,565,1060,52,C.navy);
  text(s,"Định vị: thiết kế và đánh giá quy trình demo an toàn; không tuyên bố tự động hóa quyết định tài chính.",110,571,1020,38,{size:18,bold:true,color:C.white});
  notes(s,"Khoảng trống ở đây là định vị thiết kế/đánh giá của project, không phải khẳng định toàn ngành chưa có giải pháp. Nguồn repo: docs/01-nen-tang/02-kien-truc-va-quyet-dinh.md; docs/03-ky-thuat/03-ai-rag-va-quan-sat.md; docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md.");
}

// 6. Objectives and questions
{
  const s=base("Mục tiêu và câu hỏi nghiên cứu",6);
  text(s,"MỤC TIÊU",75,145,300,32,{size:17,bold:true,color:C.blue});
  text(s,"Thiết kế, triển khai và đánh giá một bản demo xử lý khiếu nại có AI hỗ trợ nhưng có kiểm soát.",75,184,500,96,{size:25,bold:true,color:C.navy});
  rect(s,620,150,2,390,C.line);
  text(s,"CÂU HỎI NGHIÊN CỨU",665,145,500,32,{size:17,bold:true,color:C.blue});
  const qs=[
    "RQ1  Mô hình hóa quy trình, trạng thái và quyền hạn ra sao?",
    "RQ2  Giới hạn AI để không tự quyết định tài chính bằng cách nào?",
    "RQ3  Guardrail nào ngăn sai quyền, dữ liệu bịa và thực thi sớm?",
    "RQ4  Bản demo đạt tiêu chí chức năng/an toàn ở mức nào?"
  ];
  qs.forEach((q,i)=>text(s,q,665,190+i*82,500,67,{size:20,color:C.ink}));
  text(s,"Đóng góp dự kiến: quy trình tích hợp • bản demo full-stack • bộ kiểm thử bất biến • RAG có nguồn",75,574,1100,50,{size:18,bold:true,color:C.green});
  notes(s,"Các mục tiêu và câu hỏi là đề xuất học thuật dựa trên phạm vi repo, cần giảng viên xác nhận. Nguồn: docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md; docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md.");
}

// 7. Methodology
{
  const s=base("Phương pháp: thiết kế và đánh giá hệ thống",7);
  const steps=[
    ["01","Phân tích","Yêu cầu, actor, loại case, trạng thái, quyền"],
    ["02","Thiết kế","Kiến trúc, state machine, dữ liệu, guardrail"],
    ["03","Xây dựng","Giao diện, API, engine, trợ lý, audit"],
    ["04","Đánh giá","Test bất biến, RAG, E2E, lỗi và giới hạn"]
  ];
  const x=[75,365,655,945];
  steps.forEach((st,i)=>{
    text(s,st[0],x[i],190,100,58,{size:39,bold:true,color:i===3?C.teal:C.navy});
    rect(s,x[i],255,220,4,i===3?C.teal:C.gold);
    text(s,st[1],x[i],277,230,35,{size:22,bold:true,color:C.blue});
    text(s,st[2],x[i],327,230,110,{size:18});
    if(i<3) text(s,"→",x[i]+230,266,45,42,{size:27,bold:true,color:C.muted});
  });
  rect(s,75,500,1090,95,C.pale);
  text(s,"Bằng chứng chính",100,514,230,28,{size:17,bold:true,color:C.blue});
  text(s,"Ma trận yêu cầu-test • corpus gán nhãn • kết quả test/eval • mô tả môi trường và phiên bản",100,548,1010,34,{size:20,color:C.navy});
  notes(s,"Phương pháp được đề xuất là design-and-evaluate cho bản demo. Nếu chưa có user study hoặc vận hành thực tế, chỉ kết luận dựa trên kiểm thử kỹ thuật. Nguồn nội bộ: docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md.");
}

// 8. Workflow
{
  const s=base("Quy trình nghiệp vụ và ranh giới tin cậy",8);
  const boxes=[
    ["Khách gửi\nkhiếu nại",70,210,175,100,C.pale],
    ["Xác thực owner\n+ tạo ticket",285,210,185,100,C.pale],
    ["Điều tra\nchỉ đọc",510,210,175,100,"#E5F1ED"],
    ["Đề xuất / chờ /\nmanual review",725,210,200,100,C.pale],
    ["Nhân viên\nphê duyệt",965,210,180,100,"#F7EFD9"],
    ["Thực thi +\nledger + audit",965,405,180,100,C.navy]
  ];
  boxes.forEach(([label,x,y,w,h,fill])=>{
    rect(s,x,y,w,h,fill,fill===C.navy?C.navy:C.line,true);
    text(s,label,x+10,y+10,w-20,h-20,{size:19,bold:true,color:fill===C.navy?C.white:C.navy});
  });
  text(s,"→",245,235,40,40,{size:25,bold:true,color:C.teal}); text(s,"→",470,235,40,40,{size:25,bold:true,color:C.teal});
  text(s,"→",685,235,40,40,{size:25,bold:true,color:C.teal}); text(s,"→",925,235,40,40,{size:25,bold:true,color:C.gold});
  text(s,"↓",1030,320,45,55,{size:31,bold:true,color:C.gold});
  text(s,"AI không tạo số tiền hoặc bằng chứng  •  Không có nhánh từ đề xuất tới chi trả  •  Khách chỉ đọc dữ liệu của mình",95,548,1080,54,{size:18,bold:true,color:C.navy});
  notes(s,"Tóm lược quy trình từ docs/02-nghiep-vu/01-tiep-nhan-va-xu-ly-khieu-nai.md và kiến trúc trong ARCHITECTURE.md. Mũi tên biểu thị luồng ở mức khái quát; thực tế còn nhánh từ chối, chờ đối tác, lỗi thực thi và hoàn tất không hành động.");
}

// 9. Evaluation
{
  const s=base("Kế hoạch đánh giá và tiêu chí nghiệm thu",9);
  const rows=[
    ["Phân loại","Corpus câu khiếu nại có nhãn chuẩn","Accuracy / macro-F1 / lỗi theo lớp; baseline rule-only"],
    ["Policy RAG","Câu hỏi có đáp án, nguồn và clause chuẩn","Citation, groundedness, answer relevance, từ chối ngoài phạm vi"],
    ["An toàn nghiệp vụ","Owner, tier, snapshot, approval, retry","Pass/fail; lỗi nghiêm trọng phải bằng 0 trong ca bắt buộc"],
    ["Luồng đầu-cuối","Kịch bản khách + nhân viên qua API/UI","Hoàn tất kịch bản, trạng thái nhất quán, lỗi phát hiện"],
    ["Fallback","LLM/index không khả dụng; restart DB","Form/rule vẫn chạy, không sinh thao tác ngoài ý muốn"]
  ];
  let y=150;
  rows.forEach((r,i)=>{
    if(i%2===0) rect(s,70,y,1140,83,C.pale);
    text(s,r[0],90,y+9,200,30,{size:18,bold:true,color:C.navy});
    text(s,r[1],310,y+5,350,65,{size:17});
    text(s,r[2],690,y+5,490,65,{size:17,color:C.green});
    y+=88;
  });
  text(s,"Chốt ngưỡng sau khi xem phân bố dữ liệu và hậu quả lỗi; không ghi mục tiêu thành kết quả thực đo.",78,600,1110,38,{size:17,bold:true,color:C.red});
  notes(s,"Nguồn: docs/04-kiem-thu/01-chien-luoc-va-nghiem-thu.md; docs/03-ky-thuat/03-ai-rag-va-quan-sat.md. Đoạn này đề xuất cách đánh giá; chưa hàm ý đã chạy hoặc đạt các chỉ số.");
}

// 10. Work plan / approvals
{
  const s=base("Đầu ra cần hoàn thiện và các điểm xin duyệt",10);
  text(s,"ĐẦU RA CỦA BA GIAI ĐOẠN",75,145,530,32,{size:17,bold:true,color:C.blue});
  const deliver=["Đề cương: vấn đề, mục tiêu, phạm vi, câu hỏi","Tổng quan: bảng nguồn, nhận xét, khoảng trống","Phương pháp: sơ đồ, corpus, metrics, test plan","Báo cáo: kết quả, giới hạn, tài liệu tham khảo"];
  deliver.forEach((q,i)=>text(s,`0${i+1}   ${q}`,75,190+i*65,545,50,{size:19,color:C.navy}));
  rect(s,655,150,2,350,C.line);
  text(s,"CẦN XÁC NHẬN VỚI GIẢNG VIÊN",700,145,490,32,{size:17,bold:true,color:C.blue});
  text(s,"• Tên đề tài và trọng tâm đóng góp\n• Có cần khảo sát / phỏng vấn người dùng?\n• Corpus, ngưỡng và cách gán nhãn\n• Nguồn pháp lý chính thức cần trích\n• Tiến độ thực tế và yêu cầu nghiệm thu",700,190,500,250,{size:19});
  rect(s,75,520,1100,70,C.navy);
  text(s,"Repo đã có nền tảng sản phẩm; hồ sơ nghiên cứu vẫn cần nguồn trích dẫn, phê duyệt và kết quả đánh giá có thể kiểm chứng.",98,528,1055,53,{size:19,bold:true,color:C.white});
  notes(s,"Kế hoạch tuần tham khảo và danh sách đầu ra được trình bày đầy đủ trong PDF đi kèm. Các câu hỏi xin duyệt là những nội dung chưa thể suy ra chắc chắn từ repo.");
}

if (p.slides.items.length !== 10) throw new Error(`Expected 10 slides, found ${p.slides.items.length}`);
const candidatePath=path.join(TMP_DIR,"candidate.pptx");
for (let i=0;i<p.slides.items.length;i++) {
  const preview=await p.export({slide:p.slides.items[i],format:"png",scale:1});
  await fs.writeFile(path.join(TMP_DIR,`slide-${String(i+1).padStart(2,"0")}.png`),new Uint8Array(await preview.arrayBuffer()));
}
await (await PresentationFile.exportPptx(p)).save(candidatePath);

const result=await finalizePresentation({
  explicitTotalSlideCount:10,
  requiredNativeTableOwnerSlides:[],
  requiredNativeChartOwnerSlides:[],
  workspaceDir,
  candidatePath,
  finalPath:FINAL_PPTX,
  pythonExecutable:"C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe",
  integrityValidatorPath:path.join(SKILL_DIR,"container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath:path.join(SKILL_DIR,"container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit"],
  fontPolicy:{basis:"design",families:["Arial"]},
  verifyArtifactToolImport:true,
  receiptPath:path.join(TMP_DIR,"validation.json"),
});
console.log(JSON.stringify(result));
