"""Build the reviewable HMAOS manuscript from its Markdown source."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont
from check_manuscript_results import check as check_manuscript_results


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "HMAOS_MANUSCRIPT_2026.md"
OUTPUT = ROOT / "output" / "HMAOS_manuscript_draft.docx"
SUNFLOWER = ROOT / "results" / "figures" / "sunflower_transfer.png"
EQUATION = Path("/tmp/hmaos_manuscript_equation.png")


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_border(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for side in ("top", "left", "bottom", "right"):
        elem = OxmlElement(f"w:{side}")
        elem.set(qn("w:val"), "single")
        elem.set(qn("w:sz"), "4")
        elem.set(qn("w:color"), "D9D9D9")
        borders.append(elem)


def set_cell_margins(cell):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    mar = tc_pr.first_child_found_in("w:tcMar")
    if mar is None:
        mar = OxmlElement("w:tcMar")
        tc_pr.append(mar)
    for side, value in (("top", 95), ("bottom", 95), ("left", 90), ("right", 90)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)


def add_inline(paragraph, raw: str):
    raw = raw.replace("`", "")
    raw = raw.replace("\\(D_t\\)", "Dₜ").replace("\\(E_t\\)", "Eₜ")
    raw = raw.replace("\\(K_t\\)", "Kₜ").replace("\\(P_t\\)", "Pₜ")
    raw = raw.replace("\\(I_t\\)", "Iₜ")
    raw = raw.replace("\\(a=b=1\\)", "a = b = 1")
    raw = raw.replace("\\(a\\geq0\\)", "a ≥ 0").replace("\\(0\\leq b\\leq1\\)", "0 ≤ b ≤ 1")
    raw = raw.replace("\\(n^{-1}\\sum_i|\\hat y_i-y_i|\\)", "the average absolute prediction error")
    raw = raw.replace("\\(r_i\\)", "rᵢ").replace("\\(B\\)", "B")
    raw = raw.replace("\\(q_i=r_i\\min(1,B/\\sum_j r_j)\\)", "qᵢ = rᵢ × min(1, B / Σrⱼ)")
    raw = raw.replace("\\(\\sum_iq_i\\leq B\\)", "Σqᵢ ≤ B")
    parts = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", raw)
    for part in parts:
        if not part:
            continue
        bold = part.startswith("**") and part.endswith("**")
        italic = not bold and part.startswith("*") and part.endswith("*")
        if bold:
            part = part[2:-2]
        elif italic:
            part = part[1:-1]
        run = paragraph.add_run(part)
        run.bold = bold
        run.italic = italic


def add_equation(doc):
    main_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/STIXGeneral.otf", 105)
    sub_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/STIXGeneral.otf", 62)
    parts = [
        ("D", False), ("t+1", True), (" = max{0, D", False), ("t", True),
        (" + a E", False), ("t", True), (" K", False), ("t", True),
        (" − b(P", False), ("t", True), (" + I", False), ("t", True), (")}", False),
    ]
    probe = Image.new("RGBA", (1, 1), "white")
    drawer = ImageDraw.Draw(probe)
    widths = [drawer.textlength(value, font=sub_font if sub else main_font) for value, sub in parts]
    img = Image.new("RGBA", (int(sum(widths)) + 70, 170), "white")
    drawer = ImageDraw.Draw(img)
    x = 35.0
    for (value, sub), width in zip(parts, widths):
        drawer.text((x, 74 if sub else 15), value, font=sub_font if sub else main_font, fill="black")
        x += width
    EQUATION.parent.mkdir(parents=True, exist_ok=True)
    img.save(EQUATION)
    p = doc.add_paragraph(style="Equation")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EQUATION), width=Inches(4.1))


def add_table(doc, rows):
    count = len(rows[0])
    table = doc.add_table(rows=0, cols=count)
    table.autofit = False
    widths = ([0.58, 0.45, 0.96, 0.82, 0.82, 0.9, 1.62] if count == 7
              else [1.65, 0.7, 1.0, 1.15, 1.1, 1.0] if count == 6
              else [2.1, 0.65, 1.1, 1.05, 1.2] if count == 5
              else [0.85, 2.55, 2.75] if count == 3
              else [2.35, 1.3, 1.85, 0.65])
    for ridx, values in enumerate(rows):
        cells = table.add_row().cells
        no_split = OxmlElement("w:cantSplit")
        table.rows[-1]._tr.get_or_add_trPr().append(no_split)
        for cidx, value in enumerate(values):
            cell = cells[cidx]
            cell.width = Inches(widths[cidx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_border(cell)
            set_cell_margins(cell)
            if ridx == 0:
                set_cell_shading(cell, "E9EDF2")
            elif ridx % 2 == 0:
                set_cell_shading(cell, "F8FAFC")
            p = cell.paragraphs[0]
            p.paragraph_format.keep_with_next = len(rows) <= 8 and ridx < len(rows) - 1
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if cidx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            run = p.add_run(value)
            run.bold = ridx == 0
            run.font.size = Pt(8.1 if count == 7 else 8.8 if count == 3 else 9)
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    tr_pr.append(repeat)
    return table


def add_page_num(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run("HMAOS manuscript draft  •  ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def main():
    check_manuscript_results()
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = Inches(0.9)
    sec.right_margin = Inches(0.9)
    sec.top_margin = Inches(0.78)
    sec.bottom_margin = Inches(0.72)
    sec.header_distance = Inches(0.28)
    sec.footer_distance = Inches(0.34)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.12
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.widow_control = True
    for name, size, before, after in (("Title", 15.5, 0, 13), ("Heading 1", 12.5, 14, 6), ("Heading 2", 10.8, 10, 4)):
        s = styles[name]
        s.font.name = "Times New Roman"
        s.font.size = Pt(size)
        s.font.color.rgb = RGBColor(0, 0, 0)
        s.font.bold = True
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(after)
        s.paragraph_format.keep_with_next = True
        rfonts = s.element.get_or_add_rPr().rFonts
        if rfonts is not None:
            for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "csTheme"):
                rfonts.attrib.pop(qn("w:" + attr), None)
            rfonts.set(qn("w:ascii"), "Times New Roman")
            rfonts.set(qn("w:hAnsi"), "Times New Roman")
        ppr = s.element.get_or_add_pPr()
        for border in list(ppr.findall(qn("w:pBdr"))):
            ppr.remove(border)
    styles["Title"].paragraph_format.line_spacing = 1.05
    styles["Title"].paragraph_format.keep_with_next = True
    eqstyle = styles.add_style("Equation", 1)
    eqstyle.base_style = normal
    eqstyle.paragraph_format.space_before = Pt(4)
    eqstyle.paragraph_format.space_after = Pt(9)
    add_page_num(sec.footer.paragraphs[0])

    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    i = 0
    in_refs = False
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("# "):
            doc.add_paragraph(line[2:], style="Title")
            i += 1
            continue
        if line.startswith("!["):
            match = re.fullmatch(r"!\[([^]]*)\]\(([^)]+)\)", line)
            if not match:
                raise ValueError(f"Malformed figure: {line}")
            path = (SOURCE.parent / match.group(2)).resolve()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            shape = p.add_run().add_picture(str(path), width=Inches(6.0))
            shape._inline.docPr.set("descr", match.group(1))
            i += 1
            continue
        if line.startswith(("**Provisional authors:", "**Affiliation from", "**Manuscript status:")):
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, line)
            i += 1
            continue
        if line.startswith("## "):
            heading = line[3:]
            in_refs = heading == "References"
            doc.add_paragraph(heading, style="Heading 1")
            i += 1
            continue
        if line.startswith("### "):
            doc.add_paragraph(line[4:], style="Heading 2")
            i += 1
            continue
        if line.startswith("\\["):
            add_equation(doc)
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                values = [v.strip() for v in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"[-:]+", v) for v in values):
                    rows.append(values)
                i += 1
            add_table(doc, rows)
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.add_run(" ").font.size = Pt(2)
            continue
        if line.startswith("**Table "):
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)
            add_inline(p, line)
            i += 1
            continue

        para_lines = [line.rstrip("  ")]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "\\[")):
            para_lines.append(lines[i].strip())
            i += 1
        text = " ".join(para_lines)
        p = doc.add_paragraph()
        if in_refs:
            p.paragraph_format.left_indent = Inches(0.22)
            p.paragraph_format.first_line_indent = Inches(-0.22)
            p.paragraph_format.space_after = Pt(2)
            for run in p.runs:
                run.font.size = Pt(9)
        if text.startswith("**Provisional authors:") or text.startswith("**Affiliation") or text.startswith("**Manuscript status"):
            p.paragraph_format.space_after = Pt(2)
        add_inline(p, text)
        if in_refs:
            for run in p.runs:
                run.font.size = Pt(9)

        if text.startswith("In sunflower, the fixed rule"):
            figp = doc.add_paragraph()
            figp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            figp.paragraph_format.keep_with_next = True
            figp.add_run().add_picture(str(SUNFLOWER), width=Inches(5.6))
            cap = doc.add_paragraph()
            cap.paragraph_format.space_after = Pt(9)
            cap.add_run("Figure 1. ").bold = True
            cap.add_run("Same-farm cross-crop sunflower transfer. The updated-mode year-block improvement interval crosses zero. The source canopy fraction was interpolated retrospectively; both maize and sunflower were studied at the same Colorado research farm.")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
