import { pathToFileURL } from 'node:url';
const artifact='C:/Users/ASUS/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const { FileBlob, PresentationFile }=await import(pathToFileURL(artifact).href);
const p='D:/Downloads/vinapay-dispute-resolution-main/vinapay-dispute-resolution-main/output/presentation/VinaPay_Tong_quan_de_tai_12_slides_v2.pptx';
const pres=await PresentationFile.importPptx(await FileBlob.load(p));
const snap=await pres.inspect({kind:'slide,textbox,shape,notes,layout',maxChars:30000});
console.log(snap.ndjson);
console.log('SLIDES',pres.slides.items.length); console.log('SNAP',JSON.stringify(snap).slice(0,12000));
