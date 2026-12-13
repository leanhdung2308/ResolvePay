import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
process.env.RUNTIME_NODE_MODULES='C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
process.env.RUNTIME_NODE='C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe';
const artifact='C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const {FileBlob,PresentationFile}=await import(pathToFileURL(artifact).href);
const workspaceDir='D:/Downloads/vinapay-dispute-resolution-main/vinapay-dispute-resolution-main';
const sourcePath=path.join(workspaceDir,'output/presentation/VinaPay_Tong_quan_de_tai_12_slides_v2.pptx');
const finalPath=path.join(workspaceDir,'output/presentation/VinaPay_Tong_quan_de_tai_12_slides_v4.pptx');
const stagingDir=path.join(workspaceDir,'tmp/slides/.codex-finalizer-v3');
await fs.mkdir(stagingDir,{recursive:true});
const presentation=await PresentationFile.importPptx(await FileBlob.load(sourcePath));
function updateShape(slideIndex,id,replacement){
  const sh=presentation.resolve(id);
  if(!sh?.text) throw new Error(`Missing text shape ${id}`);
  const old=String(sh.text);
  sh.text.replace(old,replacement);
}
updateShape(3,'sh/ql8jytsj','1998 | Khung tranh chấp thanh toán');
updateShape(3,'sh/doj29oba','Asokan et al.: ngôn ngữ chung cho claim, token chứng cứ và kiến trúc xử lý.');
updateShape(3,'sh/sna103ap','Bài học: nối khiếu nại với giao dịch và chứng cứ; vẫn cần người phân xử.');
updateShape(3,'sh/ih8ju9sn','2012 | Khiếu nại ngân hàng');
updateShape(3,'sh/kbm987y5','Hakiri: phân tích 902 khiếu nại tại 4 ngân hàng, rút ra 7 chủ đề và 34 nhóm con.');
updateShape(3,'sh/5cva1cfq','Bài học: phân loại gắn với hướng xử lý, thời hạn và theo dõi hồ sơ.');
updateShape(3,'sh/jadsz2xk','2016 | Tài chính số (CGAP)');
updateShape(3,'sh/w72947yt','Tổng kết cơ chế recourse ở 6 thị trường; nhiều kênh và đại lý làm quy trình phức tạp.');
updateShape(3,'sh/x8vaxsfe','Bài học: giữ liền mạch ticket giữa các kênh, có trạng thái và chuyển cấp.');
updateShape(3,'sh/v6tsv2xo','2025 | Phân loại khiếu nại');
updateShape(3,'sh/g36tgryd','Pangaribuan et al.: LSTM trên 4.714 khiếu nại Bank Sumut, chia thành 6 nhóm.');
updateShape(3,'sh/h4fa9wfy','Bài học: tự động phân luồng hữu ích; cần kiểm chứng dữ liệu mới và lệch lớp.');
updateShape(3,'sh/oz29krqh','Hàm ý cho VinaPay: kết nối claim, chứng cứ giao dịch, chính sách, trạng thái xử lý và phê duyệt người thật trong một workflow có thể đánh giá.');
const refShape=presentation.slides.items[11].shapes.items.find(x=>String(x.text).startsWith('Assawinjaipetch'));
if(!refShape) throw new Error('Missing reference shape');
const oldRefs=String(refShape.text);
refShape.text.replace(oldRefs,'Asokan, Van Herreweghen & Steiner (1998). “Towards a Framework for Handling Disputes in Payment Systems.” USENIX EC’98. usenix.org\n\nHakiri (2012). “For an Efficient Complaints Management System for Banks: A Conceptual Framework and an Exploratory Study.” Journal of Marketing Research & Case Studies. IBIMA\n\nMazer (2016). “Recourse in Digital Financial Services.” CGAP Research Brief\n\nPangaribuan, Muchtar & Budiman (2025). “Enhancing Complaint Management through Information Systems: LSTM-Based Automatic Classification of Bank Customer Complaints in Indonesia.” JIPI, 10(1), 163–174');
for (const [id,txt] of [
 ['nt/jyx0ra1s','Nguồn nghiên cứu: Asokan, Van Herreweghen & Steiner (1998), “Towards a Framework for Handling Disputes in Payment Systems,” 3rd USENIX Workshop on Electronic Commerce. https://www.usenix.org/conference/3rd-usenix-workshop-electronic-commerce/towards-framework-handling-disputes-payment . Hakiri (2012), “For an Efficient Complaints Management System for Banks: A Conceptual Framework and an Exploratory Study,” nghiên cứu nội dung 902 khiếu nại thực từ 4 ngân hàng, tạo 7 chủ đề/34 nhóm con. https://ibimapublishing.com/articles/JMRCS/2012/624789/ . Mazer / CGAP (2016), “Recourse in Digital Financial Services,” tổng kết kinh nghiệm tại 6 thị trường; đây là research brief/thực tiễn, không phải thử nghiệm mô hình. https://www.cgap.org/research/publication/recourse-in-digital-financial-services . Pangaribuan, Muchtar & Budiman (2025), LSTM phân loại 4,714 khiếu nại nội bộ Bank Sumut thành 6 nhóm; chính tác giả khuyến nghị kiểm chứng trên dữ liệu thực tế chưa thấy và xử lý mất cân bằng. https://garuda.kemdiktisaintek.go.id/documents/detail/5209065 . Tóm lược các nghiên cứu nhằm rút ra bài học thiết kế; không khẳng định project VinaPay đã triển khai hoặc đạt các kết quả của các nghiên cứu này.'],
 ['nt/8f2psfyx','Nguồn nghiên cứu: Asokan et al. (1998), https://www.usenix.org/conference/3rd-usenix-workshop-electronic-commerce/towards-framework-handling-disputes-payment ; Hakiri (2012), https://ibimapublishing.com/articles/JMRCS/2012/624789/ ; Mazer / CGAP (2016), https://www.cgap.org/research/publication/recourse-in-digital-financial-services ; Pangaribuan et al. (2025), https://garuda.kemdiktisaintek.go.id/documents/detail/5209065 . Nguồn nội bộ VinaPay giữ nguyên trên các slide tương ứng.']
]){const note=presentation.resolve(id); if(!note)throw new Error(`Missing note ${id}`); note.text=txt;}
const candidatePath=path.join(stagingDir,'candidate.pptx');
await (await PresentationFile.exportPptx(presentation)).save(candidatePath);
for (const index of [3,11]) { const png=await presentation.export({slide:presentation.slides.items[index],format:'png',scale:1.5}); await fs.writeFile(path.join(stagingDir,`slide-${index+1}.png`),new Uint8Array(await png.arrayBuffer())); }
const {finalizePresentation}=await import(pathToFileURL('C:/Users/ASUS/.codex/plugins/cache/openai-primary-runtime/presentations/26.1011.11113/skills/presentations/container_tools/artifact_tool_utils.mjs').href);
const sourceBytes=await fs.readFile(sourcePath); const referenceSha256=createHash('sha256').update(sourceBytes).digest('hex');
const result=await finalizePresentation({workspaceDir,candidatePath,finalPath,pythonExecutable:'C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',integrityValidatorPath:'C:/Users/ASUS/.codex/plugins/cache/openai-primary-runtime/presentations/26.1011.11113/skills/presentations/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:'C:/Users/ASUS/.codex/plugins/cache/openai-primary-runtime/presentations/26.1011.11113/skills/presentations/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],explicitTotalSlideCount:12,fontPolicy:{basis:'reference',families:['Arial'],referencePath:sourcePath,referenceSha256},verifyArtifactToolImport:true,receiptPath:path.join(stagingDir,'VinaPay_Tong_quan_de_tai_12_slides_v4.validation.json')});
console.log(JSON.stringify({result,finalPath,referenceSha256},null,2));



