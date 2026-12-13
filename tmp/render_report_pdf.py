from pathlib import Path
from zipfile import ZipFile
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table as DocxTable
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER,TA_RIGHT,TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph as RP,Spacer,PageBreak,Image as RImage,Table,TableStyle,KeepTogether
from xml.etree import ElementTree as ET

ROOT=Path(r"D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main")
DOCX=ROOT/"output"/"docx"/"Do_an_VinaPay_chi_tiet_70_trang.docx"
PDF=ROOT/"output"/"pdf"/"Do_an_VinaPay_chi_tiet_70_trang.pdf"
TMP=ROOT/"tmp"/"report_build"/"docx_media";TMP.mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont("TNR",r"C:\Windows\Fonts\times.ttf"))
pdfmetrics.registerFont(TTFont("TNRB",r"C:\Windows\Fonts\timesbd.ttf"))
pdfmetrics.registerFont(TTFont("TNRI",r"C:\Windows\Fonts\timesi.ttf"))
styles={
"body":ParagraphStyle("body",fontName="TNR",fontSize=10.5,leading=15,alignment=TA_JUSTIFY,firstLineIndent=.65*cm,spaceAfter=5),
"center":ParagraphStyle("center",fontName="TNR",fontSize=10.5,leading=15,alignment=TA_CENTER,spaceAfter=5),
"right":ParagraphStyle("right",fontName="TNR",fontSize=10.5,leading=15,alignment=TA_RIGHT,spaceAfter=5),
"h1":ParagraphStyle("h1",fontName="TNRB",fontSize=15,leading=19,textColor=colors.HexColor("#17385D"),spaceBefore=9,spaceAfter=6,keepWithNext=True),
"h2":ParagraphStyle("h2",fontName="TNRB",fontSize=12.5,leading=16,textColor=colors.HexColor("#17385D"),spaceBefore=8,spaceAfter=5,keepWithNext=True),
"h3":ParagraphStyle("h3",fontName="TNRB",fontSize=11,leading=14,textColor=colors.HexColor("#314E6E"),spaceBefore=6,spaceAfter=4,keepWithNext=True),
"list":ParagraphStyle("list",fontName="TNR",fontSize=10.2,leading=14,leftIndent=15,firstLineIndent=-8,spaceAfter=3),
"cap":ParagraphStyle("cap",fontName="TNRB",fontSize=9,leading=12,alignment=TA_CENTER,spaceAfter=6),
"cover":ParagraphStyle("cover",fontName="TNRB",fontSize=20,leading=28,alignment=TA_CENTER,textColor=colors.HexColor("#17385D"),spaceAfter=22),
"cover2":ParagraphStyle("cover2",fontName="TNRB",fontSize=24,leading=30,alignment=TA_CENTER,spaceAfter=22),
"small":ParagraphStyle("small",fontName="TNR",fontSize=8,leading=10),
}
def esc(s):
 return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\n","<br/>")
def page(canvas,doc):
 canvas.saveState();w,h=A4
 if doc.page>1:
  canvas.setFont("TNR",8);canvas.setFillColor(colors.HexColor("#66717D"));canvas.drawRightString(w-2*cm,h-1.25*cm,"ĐỒ ÁN TỐT NGHIỆP  |  HỆ THỐNG XỬ LÝ KHIẾU NẠI")
  canvas.drawCentredString(w/2,1.15*cm,str(doc.page))
 canvas.restoreState()
def ImageAspect(path):
 from PIL import Image
 im=Image.open(path);return im.height/im.width
def blocks(parent):
 for child in parent.element.body.iterchildren():
  if isinstance(child,CT_P):yield Paragraph(child,parent)
  elif isinstance(child,CT_Tbl):yield DocxTable(child,parent)
doc=Document(DOCX)
# Extract inline diagram assets in document order from OOXML relationships.
imgs=[]
for p in doc.paragraphs:
 for blip in p._p.iter():
  if blip.tag==qn("a:blip"):
   rid=blip.get(qn("r:embed"));part=doc.part.related_parts[rid];path=TMP/f"figure-{len(imgs)+1}.png";path.write_bytes(part.blob);imgs.append(path)
story=[];image_index=0
for item in blocks(doc):
 if isinstance(item,DocxTable):
  rows=[]
  for row in item.rows:
   rows.append([RP(esc(c.text),styles["small"]) for c in row.cells])
  if rows:
   n=len(rows[0]);available=A4[0]-5*cm;colw=[available/n]*n
   # Approximate relative widths from first row cells.
   try:
    twips=[int(c._tc.tcPr.tcW.w) for c in item.rows[0].cells];total=sum(twips);colw=[available*v/total for v in twips]
   except Exception:pass
   tab=Table(rows,colWidths=colw,repeatRows=1,hAlign="CENTER")
   cmds=[("GRID",(0,0),(-1,-1),.35,colors.HexColor("#AAB6C3")),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5),("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17385D"))]
   for ri in range(1,len(rows),2):cmds.append(("BACKGROUND",(0,ri),(-1,ri),colors.HexColor("#F0F4F8")))
   for c in range(n):rows[0][c]=RP(f'<font color="white"><b>{esc(item.rows[0].cells[c].text)}</b></font>',styles["small"])
   tab=Table(rows,colWidths=colw,repeatRows=1,hAlign="CENTER",style=TableStyle(cmds));story.extend([tab,Spacer(1,5)])
  continue
 text=item.text or ""
 haspic=any(e.tag==qn("a:blip") for e in item._p.iter())
 if haspic:
  path=imgs[image_index];image_index+=1
  image=RImage(str(path),width=15.3*cm,height=15.3*cm*ImageAspect(path))
  story.append(KeepTogether([image]));continue
 if any(br.get(qn("w:type"))=="page" for br in item._p.iter(qn("w:br"))):
  story.append(PageBreak());continue
 if not text.strip():story.append(Spacer(1,4));continue
 sty=item.style.name if item.style else "Normal"
 if sty=="Title":style=styles["cover2"]
 elif sty=="Heading 1":style=styles["h1"]
 elif sty=="Heading 2":style=styles["h2"]
 elif sty=="Heading 3":style=styles["h3"]
 elif "List Bullet" in sty or "List Number" in sty:
  prefix="• " if "Bullet" in sty else "– ";style=styles["list"];text=prefix+text
 else:style=styles["body"]
 align=item.alignment
 if align==1 and style==styles["body"]:style=styles["center"]
 elif align==2 and style==styles["body"]:style=styles["right"]
 story.append(RP(esc(text),style))
pdf=SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=2*cm,leftMargin=3*cm,topMargin=2.1*cm,bottomMargin=2*cm,title="Đồ án VinaPay xử lý khiếu nại")
pdf.build(story,onFirstPage=page,onLaterPages=page)
print(PDF,"figures",image_index)

