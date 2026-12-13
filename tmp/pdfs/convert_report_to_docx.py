from pathlib import Path
import runpy
from html.parser import HTMLParser

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Mm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r"D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main")
PDF_BUILDER = ROOT / "tmp" / "pdfs" / "build_data_rag_report.py"
OUT = ROOT / "output" / "docx" / "VinaPay_Bao_cao_du_lieu_chinh_sach_RAG.docx"
OUT.parent.mkdir(parents=True, exist_ok=True)

# Reuse the report's structured paragraphs and tables so Word keeps the same content editable.
source = PDF_BUILDER.read_text(encoding="utf-8")
source = source[:source.rfind("doc.build(story, onFirstPage=footer, onLaterPages=footer)")]
state = {}
exec(compile(source, str(PDF_BUILDER), "exec"), state)
story = list(state["story"])

class InlineParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.href = None
    def handle_starttag(self, tag, attrs):
        if tag.lower() == "br":
            self.parts.append(("\n", False, self.href))
        elif tag.lower() == "link":
            self.href = dict(attrs).get("href")
    def handle_endtag(self, tag):
        if tag.lower() == "link":
            self.href = None
    def handle_data(self, data):
        if data:
            self.parts.append((data, False, self.href))

def parse_html(text):
    parser = InlineParser()
    parser.feed(text or "")
    return parser.parts

def add_hyperlink(paragraph, text, url):
    rid = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rid)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "23789A")
    rpr.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    rpr.append(underline)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)

def add_parts(paragraph, parts, bold_prefix=False, font_name=None, font_size=None):
    raw_text = "".join(x[0] for x in parts)
    bold_until = 0
    if bold_prefix and raw_text:
        colon = raw_text.find(":")
        period = raw_text.find(".")
        candidates = [i for i in (colon, period) if i >= 0]
        bold_until = min(candidates) + 1 if candidates else min(len(raw_text), 80)
    cursor = 0
    for text, _, href in parts:
        if text == "\n":
            paragraph.add_run().add_break()
            cursor += 1
            continue
        if href:
            add_hyperlink(paragraph, text, href)
            cursor += len(text)
            continue
        run = paragraph.add_run(text)
        run.bold = cursor < bold_until
        if font_name:
            run.font.name = font_name
            run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
        if font_size:
            run.font.size = Pt(font_size)
        cursor += len(text)

def clean_heading(text):
    if text.startswith("Phụ lục A. "):
        return text.replace("Phụ lục A. ", "Phụ lục A ", 1)
    if text.startswith("Phụ lục B. "):
        return text.replace("Phụ lục B. ", "Phụ lục B ", 1)
    if len(text) > 2 and text[0].isdigit() and text[1:3] == ". ":
        return text[0] + " " + text[3:]
    return text

def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:fill"), fill)

def set_cell_margins(cell, top=95, start=105, bottom=95, end=105):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, v in (("top",top),("start",start),("bottom",bottom),("end",end)):
        node = tcMar.find(qn("w:"+m))
        if node is None:
            node = OxmlElement("w:"+m)
            tcMar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")

def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = tblPr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tblPr.append(borders)
    for edge in ("top","left","bottom","right","insideH","insideV"):
        tag = "w:"+edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "D9D9D9")

def add_table(doc, flowable, available_width):
    rows = flowable._cellvalues
    col_widths = list(flowable._argW)
    scale = available_width / sum(col_widths) if sum(col_widths) else 1
    table = doc.add_table(rows=len(rows), cols=len(col_widths))
    table.autofit = False
    table.alignment = 0
    set_table_borders(table)
    for j, width in enumerate(col_widths):
        table.columns[j].width = Inches((width * scale) / 72)
    for i, row in enumerate(rows):
        trPr = table.rows[i]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for j, cell_content in enumerate(row):
            cell = table.cell(i,j)
            cell.width = Inches((col_widths[j] * scale) / 72)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            if i == 0:
                set_cell_shading(cell, "173B57")
            elif i % 2 == 0:
                set_cell_shading(cell, "F3F7F9")
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.03
            if hasattr(cell_content, "text"):
                parts = parse_html(cell_content.text)
                style_name = getattr(getattr(cell_content, "style", None), "name", "")
                size = 8.6 if "Small" not in style_name else 8.1
                add_parts(p, parts, font_name="Arial", font_size=size)
            else:
                add_parts(p, parse_html(str(cell_content)), font_name="Arial", font_size=8.6)
            for run in p.runs:
                run.font.color.rgb = RGBColor(255,255,255) if i == 0 else RGBColor(32,49,61)
                if i == 0:
                    run.bold = True
    return table

doc = Document()
sec = doc.sections[0]
sec.page_width = Mm(210)
sec.page_height = Mm(297)
sec.top_margin = Mm(17)
sec.bottom_margin = Mm(20)
sec.left_margin = Mm(18)
sec.right_margin = Mm(18)

normal = doc.styles["Normal"]
normal.font.name = "Arial"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor(32,49,61)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.12

title_style = doc.styles["Title"]
title_style.font.name = "Arial"
title_style._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
title_style.font.size = Pt(26)
title_style.font.bold = True
title_style.font.color.rgb = RGBColor(0,0,0)
title_style.paragraph_format.space_before = Pt(0)
title_style.paragraph_format.space_after = Pt(8)

for nm,size,color,before,after in [
    ("Heading 1",16,"173B57",12,5),
    ("Heading 2",12,"23789A",8,3),
]:
    st=doc.styles[nm]
    st.font.name="Arial"
    st._element.rPr.rFonts.set(qn("w:eastAsia"),"Arial")
    st.font.size=Pt(size)
    st.font.bold=True
    st.font.color.rgb=RGBColor.from_string(color)
    st.paragraph_format.space_before=Pt(before)
    st.paragraph_format.space_after=Pt(after)
    st.paragraph_format.keep_with_next=True

# Footer with a live Word page number field.
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
footer.paragraph_format.space_before = Pt(0)
footer.paragraph_format.space_after = Pt(0)
run=footer.add_run("VINAPAY | BÁO CÁO DỮ LIỆU, CHÍNH SÁCH VÀ RAG     Trang ")
run.font.name="Arial"
run.font.size=Pt(8)
run.font.color.rgb=RGBColor(92,107,115)
fld=OxmlElement("w:fldSimple")
fld.set(qn("w:instr"),"PAGE")
footer._p.append(fld)

available_width = (sec.page_width - sec.left_margin - sec.right_margin) / 12700
first_title_done = False

for item in story:
    cls = item.__class__.__name__
    if cls in ("Paragraph", "P"):
        style_name = getattr(getattr(item,"style",None),"name","")
        parts = parse_html(item.text)
        text = "".join(x[0] for x in parts).strip()
        if style_name == "CoverTitle":
            p=doc.add_paragraph(style="Title")
            parts=parse_html("Báo cáo dữ liệu chính sách và truy xuất RAG")
            add_parts(p,parts)
            first_title_done=True
            continue
        if style_name == "H1x":
            p=doc.add_paragraph(style="Heading 1")
            add_parts(p,parse_html(clean_heading(text)))
            continue
        if style_name == "H2x":
            p=doc.add_paragraph(style="Heading 2")
            add_parts(p,parts)
            continue
        p=doc.add_paragraph()
        p.paragraph_format.widow_control=True
        if style_name == "CoverSub":
            p.paragraph_format.space_after=Pt(8)
            for part_text,_,href in parts:
                if href: add_hyperlink(p,part_text,href)
                else:
                    r=p.add_run(part_text); r.font.name="Arial"; r.font.size=Pt(13); r.font.color.rgb=RGBColor(35,120,154)
        elif style_name == "Smallx" or style_name == "Tinyx":
            p.paragraph_format.space_after=Pt(3)
            add_parts(p,parts,font_name="Arial",font_size=9.2)
        elif style_name == "Calloutx":
            p.paragraph_format.left_indent=Inches(0.18)
            p.paragraph_format.right_indent=Inches(0.08)
            p.paragraph_format.space_before=Pt(4)
            p.paragraph_format.space_after=Pt(10)
            add_parts(p,parts,bold_prefix=True,font_name="Arial",font_size=10)
        elif style_name == "CodeX":
            p.paragraph_format.left_indent=Inches(0.18)
            p.paragraph_format.right_indent=Inches(0.08)
            p.paragraph_format.space_before=Pt(4)
            p.paragraph_format.space_after=Pt(6)
            add_parts(p,parts,font_name="Consolas",font_size=9.2)
        elif style_name == "CenterSmall":
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            add_parts(p,parts,font_name="Arial",font_size=9)
        else:
            add_parts(p,parts,font_name="Arial",font_size=10.5)
    elif cls == "Table":
        add_table(doc,item,available_width)
        spacer=doc.add_paragraph()
        spacer.paragraph_format.space_after=Pt(3)
        spacer.paragraph_format.line_spacing=Pt(2)
    elif cls == "PageBreak":
        doc.add_page_break()
    elif cls == "Spacer":
        p=doc.add_paragraph()
        p.paragraph_format.space_after=Pt(max(1,min(float(getattr(item,"height",0)),14)))
        p.paragraph_format.line_spacing=Pt(1)
    # HRFlowable is intentionally omitted: Word Title style remains clean and editable.

doc.core_properties.title = "Báo cáo dữ liệu chính sách và truy xuất RAG"
doc.core_properties.subject = "VinaPay Dispute Resolution"
doc.core_properties.author = "VinaPay Project"
doc.save(OUT)
print(OUT)


