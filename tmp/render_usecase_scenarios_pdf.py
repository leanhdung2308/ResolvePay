from pathlib import Path
from docx import Document
from docx.oxml import CT_P, CT_Tbl
from docx.text.paragraph import Paragraph
from docx.table import Table as WordTable
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph as RP, Spacer, Table, TableStyle, KeepTogether

ROOT = Path(r"D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main")
DOCX = ROOT / "output" / "docx" / "Kich_ban_chi_tiet_cac_Use_Case_VinaPay.docx"
PDF = ROOT / "output" / "pdf" / "Kich_ban_chi_tiet_cac_Use_Case_VinaPay.pdf"
PDF.parent.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont("TNR", r"C:\Windows\Fonts\times.ttf"))
pdfmetrics.registerFont(TTFont("TNRB", r"C:\Windows\Fonts\timesbd.ttf"))

styles = {
    "body": ParagraphStyle("body", fontName="TNR", fontSize=10.5, leading=14.5, alignment=TA_JUSTIFY, spaceAfter=5),
    "center": ParagraphStyle("center", fontName="TNR", fontSize=10.5, leading=14, alignment=TA_CENTER, spaceAfter=4, keepWithNext=True),
    "h1": ParagraphStyle("h1", fontName="TNRB", fontSize=15, leading=19, textColor=colors.HexColor("#17385D"), spaceBefore=9, spaceAfter=6, keepWithNext=True),
    "h2": ParagraphStyle("h2", fontName="TNRB", fontSize=12.5, leading=16, textColor=colors.HexColor("#17385D"), spaceBefore=8, spaceAfter=5, keepWithNext=True),
    "table": ParagraphStyle("table", fontName="TNR", fontSize=8.8, leading=11.2, alignment=TA_JUSTIFY, spaceAfter=0),
    "table_center": ParagraphStyle("table_center", fontName="TNR", fontSize=8.8, leading=11, alignment=TA_CENTER, spaceAfter=0),
    "small": ParagraphStyle("small", fontName="TNR", fontSize=8.2, leading=10, spaceAfter=0),
}

def esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")

def blocks(document):
    for child in document.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, document)
        elif isinstance(child, CT_Tbl):
            yield WordTable(child, document)

def draw_page(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFont("TNR", 8)
    canvas.setFillColor(colors.HexColor("#687583"))
    canvas.drawRightString(width-1.7*cm, height-1.1*cm, "HỆ THỐNG TIẾP NHẬN VÀ XỬ LÝ KHIẾU NẠI")
    canvas.drawCentredString(width/2, 0.9*cm, str(doc.page))
    canvas.restoreState()

doc = Document(DOCX)
story = []
for item in blocks(doc):
    if isinstance(item, WordTable):
        rows = []
        for ri, row in enumerate(item.rows):
            cells = []
            for ci, cell in enumerate(row.cells):
                text = esc(cell.text)
                if ri == 0:
                    text = f"<font color='white'><b>{text}</b></font>"
                elif ci == 1:
                    text = f"<b>{text}</b>"
                cells.append(RP(text, styles["table_center"] if ci == 0 or ri == 0 else styles["table"]))
            rows.append(cells)
        if rows:
            usable = A4[0] - 3.4*cm
            widths = [1.0*cm, 3.3*cm, usable-4.3*cm]
            table = Table(rows, colWidths=widths, repeatRows=1, hAlign="CENTER", splitByRow=1)
            commands = [
                ("GRID", (0,0), (-1,-1), .35, colors.HexColor("#718096")),
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17385D")),
                ("VALIGN", (0,0), (-1,-1), "TOP"),
                ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5),
                ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4),
            ]
            for ri in range(2, len(rows), 2):
                commands.append(("BACKGROUND", (0,ri), (-1,ri), colors.HexColor("#F1F5F9")))
            table.setStyle(TableStyle(commands))
            story.extend([table, Spacer(1, 5)])
        continue

    text = item.text or ""
    if not text.strip():
        story.append(Spacer(1, 3)); continue
    style_name = item.style.name if item.style else "Normal"
    if style_name == "Heading 1": style = styles["h1"]
    elif style_name == "Heading 2": style = styles["h2"]
    elif item.alignment == 1: style = styles["center"]
    else: style = styles["body"]
    story.append(RP(esc(text), style))

pdf = SimpleDocTemplate(str(PDF), pagesize=A4, rightMargin=1.7*cm, leftMargin=1.7*cm, topMargin=1.8*cm, bottomMargin=1.7*cm, title="Kịch bản Use Case VinaPay")
pdf.build(story, onFirstPage=draw_page, onLaterPages=draw_page)
print(PDF)
