"""Dựng các file Word khung cho đồ án trong docs/.

    uv run python scripts/make_docs.py           # chỉ tạo file chưa có
    uv run python scripts/make_docs.py --force   # ghi đè (mất phần đã sửa tay!)
    uv run python scripts/make_docs.py --v2      # chỉ dựng lại docs/01_Bao_cao_do_an_v2.docx (các file khác không đụng tới)

Bản v2 của báo cáo là file riêng, sinh hoàn toàn từ reports/, config và reports/figures/ (nội dung ở scripts/report_v2.py), nên dựng lại bao nhiêu lần cũng không mất phần sửa tay
nào ở sáu file kia. Sau khi bạn sửa tay v2 thì đừng chạy --v2 nữa (sẽ ghi đè).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PROPOSAL_MD = DOCS / "references" / "proposal_original.md"

FONT = "Times New Roman"
ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
NOTE = RGBColor(0x6B, 0x6B, 0x6B)
HEADER_FILL = "DCE3EC"


# ---------------------------------------------------------------- helpers


def new_doc(landscape: bool = False) -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = sec.page_height, sec.page_width
    sec.left_margin, sec.right_margin = Cm(3), Cm(2)
    sec.top_margin, sec.bottom_margin = Cm(2), Cm(2)

    st = doc.styles
    normal = st["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(13)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.3

    for name, size in [("Title", 24), ("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 13)]:
        s = st[name]
        s.font.name = FONT
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.italic = False
        s.font.color.rgb = ACCENT
        rpr = s.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(attr), FONT)
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rfonts.attrib.pop(qn(attr), None)  # font theme đè lên Times New Roman
        pf = s.paragraph_format
        pf.space_before = Pt(18 if name == "Heading 1" else 12)
        pf.space_after = Pt(6)
        pf.keep_with_next = True
    for name in ("List Bullet", "List Number"):
        st[name].font.name = FONT
        st[name].font.size = Pt(13)

    add_page_numbers(sec)
    return doc


def add_page_numbers(section) -> None:
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(p, "PAGE")


def add_field(paragraph, instr: str) -> None:
    run = paragraph.add_run()
    for tag, text in (("begin", None), (None, instr), ("separate", None), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)


def add_toc(doc) -> None:
    p = doc.add_paragraph()
    r = p.add_run("MỤC LỤC")
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = ACCENT
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    add_field(p, 'TOC \\o "1-3" \\h \\z \\u')
    note(doc, "Trong Word: bấm chuột phải vào đây → Update Field để hiện mục lục.")
    page_break(doc)


def page_break(doc) -> None:
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\([^)]+\)|`[^`]+`)")


def add_inline(paragraph, text: str) -> None:
    """Markdown tối giản: **đậm**, *nghiêng*, `code`, [link](url)."""
    text = text.replace("&#91;", "[").replace("\\]", "]").replace("\\_", "_")
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`"):
            r = paragraph.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(11)
        elif part.startswith("*"):
            paragraph.add_run(part[1:-1]).italic = True
        elif m := re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", part):
            add_hyperlink(paragraph, *m.groups())
        else:
            paragraph.add_run(part)


def add_hyperlink(paragraph, text: str, url: str) -> None:
    r_id = paragraph.part.relate_to(
        url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1F5FAF")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.extend([color, u])
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    link.append(run)
    paragraph._p.append(link)


def para(doc, text: str = "", style: str | None = None, align=None):
    p = doc.add_paragraph(style=style)
    add_inline(p, text)
    if align is not None:
        p.alignment = align
    return p


def note(doc, text: str):
    """Ghi chú hướng dẫn màu xám, nghiêng: xóa khi viết thật."""
    p = doc.add_paragraph()
    r = p.add_run(f"[Hướng dẫn] {text}")
    r.italic = True
    r.font.size = Pt(11)
    r.font.color.rgb = NOTE
    return p


def bullets(doc, items, numbered: bool = False):
    for it in items:
        para(doc, it, style="List Number" if numbered else "List Bullet")


def shade(cell, fill: str) -> None:
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def table(doc, header: list[str], rows: list[list[str]], widths_cm: list[float] | None = None,
          font_pt: float = 11):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(font_pt)
        shade(c, HEADER_FILL)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            add_inline(p, val)
            for r in p.runs:
                r.font.size = Pt(font_pt)
    # lặp lại hàng tiêu đề khi sang trang
    trpr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trpr.append(th)
    if widths_cm:
        for row in t.rows:
            for i, w in enumerate(widths_cm):
                row.cells[i].width = Cm(w)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.1
    doc.add_paragraph()
    return t


def caption(doc, text: str):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(11)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def figure_slot(doc, label: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("[ chèn hình ]")
    r.font.color.rgb = NOTE
    caption(doc, label)


def title_page(doc, title: str, subtitle: str, extra: list[str]):
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph(style="Title")
    p.add_run(title)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    r = p.add_run(subtitle)
    r.font.size = Pt(15)
    r.italic = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for _ in range(4):
        doc.add_paragraph()
    for line in extra:
        para(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER)
    page_break(doc)


SUBTITLE = ("Hình học của khủng hoảng: trực quan hóa ngoại lực và hành trình "
            "của các nền kinh tế trước khi sụp đổ")
COURSE = "Đồ án môn Trực quan hóa dữ liệu"
COUNTRIES = ["Thái Lan", "Indonesia", "Hàn Quốc", "Malaysia", "Philippines", "Ấn Độ",
             "Brazil", "Mexico", "Argentina", "Thổ Nhĩ Kỳ", "Nam Phi", "Chile"]


# ---------------------------------------------------------------- 00 đề xuất

# Công thức trong đề xuất, viết lại thành chữ có chỉ số trên/dưới để Word đọc được.
FORMULAS = [
    [("E", None), ("oil", "sup"), ("i,t", "sub"), (" = Δlog(Oil", None), ("t", "sub"),
     (") × NetFuelImports", None), ("i,t−1", "sub")],
    [("EMP", None), ("t", "sub"), (" = Δe", None), ("t", "sub"), (" / e", None), ("t−1", "sub"),
     ("  −  (σ", None), ("e", "sub"), (" / σ", None), ("r", "sub"), (") · Δr", None), ("t", "sub"),
     (" / r", None), ("t−1", "sub")],
    [("L", None), ("h", "sub"), ("(x) = [ (1/k) · Σ", None), ("j ∈ N_k(x)", "sub"), (" y", None),
     ("j", "sub"), ("(h)", "sup"), (" ] / π", None), ("h", "sub")],
]


def formula(doc, parts):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text, pos in parts:
        r = p.add_run(text)
        r.font.name = "Cambria Math"
        r.italic = pos is None and text.strip().isalpha()
        if pos == "sub":
            r.font.subscript = True
        elif pos == "sup":
            r.font.superscript = True


def build_proposal(path: Path) -> None:
    lines = PROPOSAL_MD.read_text(encoding="utf-8").splitlines()
    doc = new_doc()
    i, n_formula = 0, 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("```"):
            i += 1
            while not lines[i].startswith("```"):
                i += 1
            formula(doc, FORMULAS[n_formula])
            n_formula += 1
        elif line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            table(doc, block[0], block[2:])
            continue
        elif line.startswith("# "):
            p = doc.add_paragraph(style="Title")
            p.add_run(line[2:])
        elif line.startswith("## "):
            doc.add_paragraph(line[3:], style="Heading 1")
        elif "embedded content" in line:
            note(doc, "Bản gốc nhúng biểu đồ kế hoạch 6 tuần (không xuất được). "
                      "Xem bản nháp ở docs/05_Ke_hoach_va_tien_do.docx.")
        elif line.startswith("- "):
            para(doc, line[2:], style="List Bullet")
        elif re.match(r"^\d+\. ", line):
            para(doc, re.sub(r"^\d+\. ", "", line), style="List Number")
        elif line:
            para(doc, line)
        i += 1
    doc.save(path)


# ---------------------------------------------------------------- 01 báo cáo, bản v2 (các mục theo rubric)
# Mỗi mục thêm vào lấy nội dung từ chính app (viz/catalog.py, viz/stories.py, viz/beforeafter.py) và ảnh trong
# reports/figures/, nên báo cáo và app không lệch nhau. Đối chiếu từng mục rubric: docs/rubric_mapping.md.


def picture(doc, name: str, label: str, width_cm: float = 15.0) -> None:
    """Chèn ảnh trong reports/figures/; nếu thiếu ảnh thì để ô trống để người dùng chèn tay."""
    from crisis_atlas.config import FIGURES_DIR

    path = FIGURES_DIR / name
    if not path.exists():
        figure_slot(doc, label + f" (thiếu ảnh {name})")
        return
    doc.add_picture(str(path), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(doc, label)


def _v2_data(doc, H2) -> None:
    from crisis_atlas.viz import catalog

    H2("3.7. Phân loại biến và quy trình dữ liệu (rubric 1.1)")
    para(doc, "Mỗi biến được phân theo thang đo (định danh, thứ tự, khoảng, tỉ lệ) và hai kiểu riêng của môn học là thời gian "
              "và không gian. Nhóm: G = lực toàn cầu, B = phơi nhiễm, V = dễ tổn thương, R = chống chịu.")
    table(doc, list(catalog.COLUMNS), [list(r) for r in catalog.VARIABLES], [4.4, 1.3, 2.3, 3.6, 2.2, 2.2], font_pt=9)
    caption(doc, "Bảng 3.7. Danh mục biến. Nguồn: app/pages/8_Dữ_liệu_và_dữ_liệu_thiếu.py (viz/catalog.py).")
    picture(doc, "item3_pipeline_light.jpg", "Hình 3.7. Quy trình từ dữ liệu thô đến dashboard")
    H2("3.8. Dữ liệu thiếu và cách xử lý (rubric 2.3)")
    para(doc, "Ô nào thiếu được phân loại thành bốn trạng thái: có dữ liệu, thay thế bằng chuỗi khác, chưa công bố tại tháng đó "
              "và thiếu thật. Biến năm chỉ xuất hiện từ tháng công bố (độ trễ ghi trong config), chỉ điền xuôi, không nội suy ngược, "
              "để Blind Replay không dùng thông tin chưa có.")
    picture(doc, "item3_coverage_light.jpg", "Hình 3.8. Độ phủ dữ liệu theo nước, biến và thời gian (theme sáng)")
    picture(doc, "item3_missing_vnm_light.jpg", "Hình 3.9. Dữ liệu thiếu của một nước (Việt Nam)")


def _v2_design(doc, H2) -> None:
    from crisis_atlas.viz import beforeafter, stories

    H2("4.6. User Stories, chọn nhóm biểu đồ và wireframe (rubric 1.2, 1.3)")
    for sid, s in stories.USER_STORIES.items():
        doc.add_paragraph(f"{sid} ({s['level']})", style="Heading 3")
        para(doc, s["text"])
        para(doc, f"**Đáp ứng bởi:** {s['modules']}.")
        table(doc, list(stories.CHOICE_COLUMNS), [list(r) for r in stories.CHART_CHOICES[sid]], [3.1, 2.9, 2.5, 3.1, 4.4], font_pt=9)
        caption(doc, f"Bảng 4.6 ({sid}). Chọn nhóm biểu đồ theo câu hỏi của người dùng")
        name, label = stories.WIREFRAMES[sid]
        picture(doc, name, "Hình. " + label)
    H2("4.7. Thuộc tính tiền chú ý và nguyên lý Gestalt (rubric 1.3)")
    table(doc, list(stories.PREATTENTIVE_COLUMNS), [list(r) for r in stories.PREATTENTIVE], [3.4, 7.4, 5.2], font_pt=9)
    caption(doc, "Bảng 4.7a. Thuộc tính tiền chú ý được dùng trong app")
    table(doc, list(stories.GESTALT_COLUMNS), [list(r) for r in stories.GESTALT], [3.4, 7.4, 5.2], font_pt=9)
    caption(doc, "Bảng 4.7b. Nguyên lý Gestalt được dùng trong app")
    for name, label in stories.EXAMPLE_IMAGES.values():
        picture(doc, name, "Hình. " + label, width_cm=13)
    H2("4.8. Màu HSL, trắng đen và người mù màu (rubric 2.1)")
    para(doc, "Mọi màu định nghĩa bằng HSL trong viz/colors.py. Thang phân kỳ xanh dương (thấp) – cam (cao) có độ sáng CIELAB "
              "đối xứng quanh điểm giữa; bốn pha có độ sáng L khác nhau (kèm marker khác nhau) để in xám vẫn phân biệt được. "
              "Màu đỏ sẫm dành riêng cho khủng hoảng và ngưỡng 3σ. Kiểm tra bằng mô phỏng Machado (2009) và ảnh xám "
              "(scripts/check_palette.py); chưa kiểm chứng bằng giấy in hay người mù màu thật.")
    picture(doc, "palette_check.png", "Hình 4.8. Kiểm tra bảng màu: bình thường, deuteranopia, protanopia, tritanopia, thang xám")
    picture(doc, "item1_m3_light.jpg", "Hình 4.9. Module 3 sau khi áp bảng màu mới (theme sáng)", width_cm=13)
    picture(doc, "item1_m3_dark.jpg", "Hình 4.10. Module 3 (theme tối)", width_cm=13)
    H2("4.9. Bảng quyết định thiết kế (rubric 2.1)")
    para(doc, "Mỗi dòng ghi lỗi của bản trước, quyết định thiết kế và lý do; bản đầy đủ nằm ở trang Before/After của app.")
    table(doc, ["Lỗi của bản trước", "Quyết định thiết kế", "Lý do"], [list(r) for r in beforeafter.DECISIONS], [5, 5.5, 5.5], font_pt=9)
    caption(doc, "Bảng 4.9. Bảng quyết định thiết kế")
    for name, label in [("item2_beforeafter_pair2_light.jpg", "Hình 4.11. Cặp trước/sau 2"),
                        ("item2_beforeafter_pair4_light.jpg", "Hình 4.12. Cặp trước/sau 4"),
                        ("item2_beforeafter_pair3_dark.jpg", "Hình 4.13. Cặp trước/sau 3 (theme tối)")]:
        picture(doc, name, label, width_cm=14)


def _v2_results(doc, H2) -> None:
    H2("5.7. Phân phối (rubric 2.2)")
    para(doc, "Phân phối EMP của 12 nước vẽ chung thang trục, kèm vạch trung bình, ngưỡng 3σ, 2σ và tô riêng giai đoạn hiệu chỉnh "
              "1995–2005. Số đợt khác nhau giữa các nước vì σ tính riêng từng nước. Phân phối Lift của tháng tiền khủng hoảng "
              "so với tháng bình thường vẽ cho ba không gian B, C, D.")
    picture(doc, "item4_emp_distribution_light.jpg", "Hình 5.7. Phân phối EMP của 12 nước (nguồn: data/processed, đơn vị: độ lệch chuẩn)")
    picture(doc, "item4_lift_distribution_dark.jpg", "Hình 5.8. Phân phối Neighborhood Lift, tháng tiền khủng hoảng và bình thường")
    H2("5.8. Bất định và khoảng tin cậy (rubric 2.2)")
    para(doc, "Forest plot lấy trực tiếp từ reports/ablation_bootstrap.csv, không tính lại. Khoảng chứa 0 nghĩa là chưa thấy khác biệt "
              "đáng tin. Ở quy tắc chính 3σ, chỉ các khoảng của C − B (historical) nằm hẳn trên 0 ở cả hai kiểu cụm; D − B theo làn sóng "
              "chỉ vừa qua 0 (cận dưới +0,0047). Module 3 hiển thị Lift kèm dải theo k, ẩn khi thiếu láng giềng tối thiểu.")
    picture(doc, "item5_forest_dark.jpg", "Hình 5.9. Forest plot chênh lệch Lift giữa các không gian (bootstrap)")
    picture(doc, "item5_m3_lift_k_light.jpg", "Hình 5.10. Module 3: Lift theo thời gian, dải theo k", width_cm=14)
    H2("5.9. Dữ liệu không gian (rubric 2.3)")
    para(doc, "Bản đồ 12 nước chạy ngoại tuyến (đa giác Natural Earth 110m đóng gói trong repo, miền công cộng), liên kết với heatmap "
              "của Module 2: bấm một nước thì hàng của nước đó sáng lên. Viền đỏ sẫm đánh dấu nước khởi phát trong tháng.")
    picture(doc, "item6_map_2008-10_light.jpg", "Hình 5.11. Bản đồ tháng 10/2008: 6 nước khởi phát", width_cm=14)
    picture(doc, "item6_map_2024-12_dark.jpg", "Hình 5.12. Bản đồ tháng 12/2024 (theme tối)", width_cm=14)


def _v2_eval(doc, H2) -> None:
    from crisis_atlas.viz import stories

    H2("6.1. Đáp ứng User Stories (rubric 2.3)")
    para(doc, "Mức đáp ứng: \"Đủ\" khi có module trả lời được và có bằng chứng; \"Một phần\" khi trả lời được nhưng có giới hạn đã nói rõ; "
              "\"Chưa đánh giá\" là phần chờ kết quả user study (chưa có người tham gia, để trống có chủ đích).")
    for sid, s in stories.USER_STORIES.items():
        doc.add_paragraph(f"{sid} ({s['level']})", style="Heading 3")
        table(doc, list(stories.EVAL_COLUMNS), [list(r) for r in stories.EVALUATION[sid]], [4, 3.6, 2, 6.4], font_pt=9)
        caption(doc, f"Bảng 6.1 ({sid}). Tiêu chí, module, mức đáp ứng và bằng chứng")
    H2("6.2. Nhiệm vụ của user study theo story")
    para(doc, "Nhiệm vụ US1: trong tháng X, theo kênh Y, ba nước nào chịu ngoại lực hiệu dụng lớn nhất. Chọn theo luật cố định đặt trong "
              "config trước khi chạy (bốn kênh khác nhau, 2006–2023, loại làn sóng 2008 và 2020, khoảng cách hạng 3 và hạng 4 từ 0,3 "
              "trở lên trên thang của Module 2). Đáp án nằm ngoài git. Hai giao diện dùng cùng z-score tính từ dữ liệu đến hết tháng X "
              "và cùng cửa sổ hiển thị 60 tháng. Baseline hiển thị biểu đồ 12 đường. Nhiệm vụ US2: "
              "phán đoán bất ổn 12 tháng tới ở chế độ Blind Replay.")
    picture(doc, "item8_us1_atlas_heatmap_light.jpg", "Hình 6.1. Nhiệm vụ US1 trên CRISIS ATLAS: heatmap 60 tháng", width_cm=14)
    picture(doc, "item8_us1_atlas_map_light.jpg", "Hình 6.2. Nhiệm vụ US1 trên CRISIS ATLAS: bản đồ tại tháng hỏi", width_cm=14)
    picture(doc, "item8_us1_baseline_lines_light.jpg", "Hình 6.3. Nhiệm vụ US1 trên baseline: 12 đường", width_cm=14)


# ---------------------------------------------------------------- 01 báo cáo


def build_report(path: Path) -> None:
    doc = new_doc()
    title_page(doc, "CRISIS ATLAS", SUBTITLE,
               [COURSE, "Sinh viên thực hiện: ……………………", "Giảng viên hướng dẫn: ……………………",
                "Link app: ……  ·  Repo: ……  ·  Video demo: ……", "Tháng …/2026"])
    add_toc(doc)

    H1 = lambda t: doc.add_paragraph(t, style="Heading 1")
    H2 = lambda t: doc.add_paragraph(t, style="Heading 2")

    H1("Tóm tắt")
    note(doc, "150–250 chữ: vấn đề, dữ liệu (12 nước × 1995–2024 × tháng), 5 module, "
              "Blind Replay, kết quả chính của ablation và user study, giới hạn (mô tả, không dự báo).")

    H1("Chương 1. Giới thiệu")
    H2("1.1. Bối cảnh và động lực")
    note(doc, "Vì sao 30 biểu đồ chuỗi thời gian rời rạc không trả lời được câu hỏi 'nền kinh tế đã ở đâu "
              "trước khi sụp đổ'. Ý tưởng: mỗi nước × tháng là một điểm trên một bản đồ chung.")
    H2("1.2. Câu hỏi nghiên cứu")
    para(doc, "**Câu hỏi trung tâm:** Trước khi sụp đổ, các nền kinh tế đã ở đâu, và ngoại lực đã đẩy "
              "chúng tới đó như thế nào?")
    bullets(doc, [
        "**Q1 Ngoại lực:** Áp lực toàn cầu tích tụ thế nào trước mỗi làn sóng, và nước nào chịu tác động "
        "nặng hơn vì phơi nhiễm cao hơn?",
        "**Q2 Hình học:** Trạng thái tiền khủng hoảng có tụ lại thành vùng riêng không; các làn sóng "
        "1997, 2008, 2013, 2018, 2020, 2022 giống hay khác nhau?",
        "**Q3 Diễn giải:** Bản đồ trạng thái + Blind Replay có giúp nhận ra bất ổn nhanh và đúng hơn "
        "biểu đồ chuỗi thời gian thông thường không?",
    ], numbered=False)
    H2("1.3. Đóng góp")
    note(doc, "Bốn điểm kết hợp: ngoại lực tách theo kênh truyền dẫn; PCA theo tháng + Neighborhood Lift; "
              "đối tượng tương tự là giai đoạn lịch sử gọi tên được; Blind Replay + mini user study.")
    H2("1.4. Phạm vi và cấu trúc báo cáo")
    note(doc, "Nói rõ: đồ án chỉ mô tả; dự báo ngoài mẫu (kNN, expanding window, PR-AUC) để dành cho paper tiếp nối.")

    H1("Chương 2. Tổng quan nghiên cứu")
    H2("2.1. Hệ thống cảnh báo sớm khủng hoảng tiền tệ")
    note(doc, "Kaminsky–Lizondo–Reinhart (1998), Eichengreen–Rose–Wyplosz (1996), Bussière–Fratzscher (2006), "
              "Boonman et al. (2019) về dữ liệu thời gian thực, Ostrensky & Frota (2023).")
    H2("2.2. Bản đồ trạng thái và phân cụm khủng hoảng")
    note(doc, "Sarlin & Peltonen (2013) SOM; Araújo & Louçã (2007); Göbel & Araújo (2020).")
    H2("2.3. Chu kỳ tài chính toàn cầu")
    note(doc, "Rey (2015): lý do tách ngoại lực khỏi chỉ báo nội tại.")
    H2("2.4. Định vị đồ án")
    table(doc, ["Khía cạnh", "Nghiên cứu đã có", "CRISIS ATLAS bổ sung"], [
        ["Ngoại lực", "Gộp chung với chỉ báo nội tại", "Tách theo kênh truyền dẫn"],
        ["Bản đồ và quỹ đạo", "SOM theo quý, 1990–2011", "PCA theo tháng + Neighborhood Lift"],
        ["Đối tượng tương tự", "Ô trên lưới SOM / cụm quốc gia", "Giai đoạn lịch sử cụ thể, gọi tên được"],
        ["Kiểm chứng với con người", "Không có", "Blind Replay không rò rỉ + mini user study"],
    ], [4, 5.5, 6.5])

    H1("Chương 3. Dữ liệu và phương pháp")
    H2("3.1. Phạm vi quốc gia và thời gian")
    para(doc, "Quốc gia: " + ", ".join(COUNTRIES) + ". Việt Nam là case minh họa nếu thiếu dự trữ theo tháng.")
    note(doc, "Ghi kết quả kiểm tra độ phủ ở tuần 1 (cổng 1): mốc bắt đầu thực tế, nước nào bị loại/giữ, vì sao.")
    H2("3.2. Biến và nguồn dữ liệu")
    table(doc, ["Nhóm", "Biến", "Nguồn", "Tần suất"], [
        ["G · Áp lực toàn cầu", "Lãi suất Fed, VIX, giá dầu Brent", "FRED", "Tháng"],
        ["G · Áp lực toàn cầu", "Sức mạnh USD (NEER Mỹ)", "BIS", "Tháng"],
        ["G · Áp lực toàn cầu", "GPR riêng từng nước", "Caldara & Iacoviello", "Tháng"],
        ["B · Phơi nhiễm", "Nợ NN ngắn hạn/dự trữ, nhập khẩu ròng nhiên liệu, Chinn–Ito", "WDI, Chinn–Ito", "Năm"],
        ["V · Dễ tổn thương", "Tăng trưởng tín dụng, lạm phát, CA/GDP", "WDI, IMF", "Năm/quý"],
        ["R · Chống chịu", "Dự trữ (tháng nhập khẩu)", "WDI, IMF", "Năm/tháng"],
        ["Nhãn", "Tỷ giá so với USD, dự trữ ngoại hối", "FRED, IMF", "Tháng"],
        ["Đối chiếu", "Ngày khủng hoảng", "Laeven & Valencia (1970–2025)", "Năm/tháng"],
    ], [3.5, 6, 4, 2.5])
    H2("3.3. Ma trận kênh truyền dẫn")
    table(doc, ["Lực toàn cầu", "Nhân với", "Cơ chế"], [
        ["Δ lãi suất Fed", "Nợ NN ngắn hạn/dự trữ", "Chi phí tái cấp vốn USD tăng"],
        ["Δlog sức mạnh USD", "Nợ NN ngắn hạn/dự trữ", "Nợ ngoại tệ nặng hơn khi quy đổi"],
        ["VIX", "Mức mở cửa vốn Chinn–Ito", "Vốn rút nhanh nhất khỏi nước mở cửa"],
        ["Δlog giá dầu", "Nhập khẩu ròng nhiên liệu (có dấu)", "Nhập khẩu thâm hụt thêm, xuất khẩu ngược dấu"],
        ["Rủi ro địa chính trị", "Không nhân", "Dùng thẳng GPR từng nước"],
    ], [4, 5, 7])
    formula(doc, FORMULAS[0])
    H2("3.4. Nhãn: chỉ số áp lực ngoại hối (EMP)")
    formula(doc, FORMULAS[1])
    note(doc, "Ngưỡng 3σ (chính), 2σ (độ nhạy); gộp đợt cách nhau < 6 tháng. Báo cáo số đợt thu được, "
              "bảng đối chiếu với Laeven & Valencia, các ca khớp/không khớp.")
    table(doc, ["Nước", "Đợt khởi phát (3σ)", "Đợt khởi phát (2σ)", "Laeven & Valencia", "Ghi chú"],
          [[c, "", "", "", ""] for c in COUNTRIES], [3, 3.5, 3.5, 3.5, 2.5])
    caption(doc, "Bảng 3.x. Danh sách đợt áp lực ngoại hối và đối chiếu")
    H2("3.5. Bốn nguyên tắc chống rò rỉ")
    bullets(doc, [
        "Không dùng thông tin trong cửa sổ tương lai dùng để tính nhãn.",
        "Biến năm chỉ xuất hiện từ tháng được công bố; Blind Replay gọi đúng tên là pseudo-real-time.",
        "Chuẩn hóa và PCA của Blind Replay fit đến hết 2005 rồi đóng băng.",
        "Tháng khủng hoảng và 6 tháng sau không tính là 'bình thường'.",
    ], numbered=True)
    H2("3.6. Không gian trạng thái, PCA và Neighborhood Lift")
    formula(doc, FORMULAS[2])
    note(doc, "Tỷ lệ phương sai giữ lại của PC1–PC2; Lift tính trên không gian gốc; quy tắc loại láng giềng; "
              "k = 10/20/30/50 và khoảng biến động.")

    H1("Chương 4. Thiết kế trực quan")
    H2("4.1. Trừu tượng hóa dữ liệu và nhiệm vụ (khung Munzner)")
    note(doc, "Loại dữ liệu (bảng đa biến quốc gia–tháng, chuỗi thời gian, sự kiện) → nhiệm vụ "
              "(khám phá, so sánh, nhận diện xu hướng/ngoại lai) → kênh thị giác.")
    H2("4.2. Năm module liên kết")
    modules = [
        ("Module 1 · Global Force Spectrum", "Ngoại lực tích tụ khi nào?",
         "Heatmap 5 lực × 360 tháng, màu phân kỳ theo z-score, dải dọc cho các làn sóng."),
        ("Module 2 · Exposure Matrix", "Ai hứng đòn nặng nhất, qua kênh nào?",
         "Heatmap 12 nước × tháng của ngoại lực hiệu dụng, một tab mỗi kênh, chấm ở tháng khởi phát."),
        ("Module 3 · Economic State Space", "Trạng thái tiền khủng hoảng có tụ lại không?",
         "PCA 2D, ba lớp pha / mật độ / Lift, mũi tên loading, quỹ đạo có đuôi mờ."),
        ("Module 4 · Crisis Fingerprint", "Các làn sóng giống hay khác nhau?",
         "Small multiples −24 → +12 tháng quanh khởi phát, cùng thang đo."),
        ("Module 5 · Blind Replay", "Nếu đứng ở quá khứ, ta có nhận ra không?",
         "Thanh trượt từ 2006, che tương lai, người xem đánh dấu rồi bấm mở, 5 giai đoạn tương tự."),
    ]
    for k, (name, q, enc) in enumerate(modules, start=1):
        doc.add_paragraph(name, style="Heading 3")
        para(doc, f"**Câu hỏi:** {q}")
        para(doc, f"**Encoding:** {enc}")
        note(doc, "Biện luận: vì sao chọn encoding này, phương án đã loại và lý do; tương tác.")
        figure_slot(doc, f"Hình 4.{k}. {name}")
    H2("4.3. Liên kết giữa các module và hai chế độ")
    note(doc, "Brushing thời gian ở module 1 → tô sáng module 2, 3; chọn nước ở module 2 → quỹ đạo ở module 3. "
              "Historical Atlas (fit toàn bộ) vs Blind Replay (fit đến 2005, đóng băng).")
    H2("4.4. Màu sắc")
    note(doc, "Bảng phân kỳ thân thiện người mù màu cho z-score; 4 màu phân loại cho 4 pha, thống nhất mọi module.")
    H2("4.5. Before / after")
    figure_slot(doc, "Hình 4.6. Trái: 12 đường tỷ giá chồng nhau. Phải: Exposure Matrix")
    note(doc, "Giải thích từng quyết định thiết kế đã sửa gì.")

    H1("Chương 5. Kết quả khám phá")
    for t, n in [("5.1. Ngoại lực tích tụ trước các làn sóng (Q1)", "Module 1."),
                 ("5.2. Ai hứng đòn, qua kênh nào (Q1)", "Module 2: Fed 2013, tab giá dầu xuất/nhập khẩu ngược màu."),
                 ("5.3. Vùng tiền khủng hoảng trên bản đồ trạng thái (Q2)", "Module 3: mật độ vs Lift."),
                 ("5.4. Ablation: không gian nào lộ ra cấu trúc khủng hoảng", "Bảng Lift trung bình B / C / D theo làn sóng; G báo cáo riêng."),
                 ("5.5. Dấu vân tay các làn sóng (Q2)", "Module 4: 1997 tích tụ chậm vs 2020 đổ ập."),
                 ("5.6. Phân tích độ nhạy", "2σ; bỏ tỷ giá và dự trữ khỏi đặc trưng; chuẩn hóa theo từng nước.")]:
        H2(t)
        note(doc, n)
    table(doc, ["Không gian", "Đặc trưng", "Lift TB", "Khoảng (theo k)", "Ổn định qua các làn sóng?"], [
        ["B", "Nội tại (V, R)", "", "", ""],
        ["C", "Ngoại lực hiệu dụng", "", "", ""],
        ["D", "C + B", "", "", ""],
    ], [2.5, 4.5, 2.5, 3, 3.5])
    caption(doc, "Bảng 5.x. Kết quả ablation")

    H1("Chương 6. Đánh giá: mini user study (Q3)")
    note(doc, "Thiết kế within-subjects 2 × 2, 8 người, 4 tình huống mỗi giao diện. Báo cáo mô tả: độ chính xác, "
              "thời gian, độ tự tin (dot plot), trích ý kiến. Không tuyên bố ý nghĩa thống kê. "
              "Chi tiết quy trình: docs/03_User_study.docx.")
    table(doc, ["Chỉ số", "CRISIS ATLAS", "Dashboard chuỗi thời gian"], [
        ["Độ chính xác (TB, /4)", "", ""],
        ["Thời gian trả lời (giây, trung vị)", "", ""],
        ["Độ tự tin (1–5, TB)", "", ""],
        ["Báo động giả", "", ""],
    ], [6.5, 4.5, 5])

    H1("Chương 7. Thảo luận và giới hạn")
    H2("7.1. Kiểm soát sai lệch")
    table(doc, ["Bẫy", "Xử lý"], [
        ["Blind Replay ngầm chứa tương lai", "Fit đến 2005 rồi đóng băng; che nhãn, sự kiện, láng giềng chưa đủ thời gian"],
        ["Thiên kiến nhìn lại", "Vẽ cả báo động giả; Blind Replay"],
        ["Các nước cùng tháng dính nhau", "Loại láng giềng cùng nước ±12 tháng và cùng làn sóng"],
        ["Nhãn và đặc trưng trùng nhau", "Bỏ tỷ giá và dự trữ để kiểm tra độ nhạy"],
        ["Đổi ngưỡng để đủ sự kiện", "3σ/2σ định nghĩa từ đầu"],
        ["'Đông điểm' bị hiểu là 'nguy hiểm'", "Neighborhood Lift so với tỷ lệ nền"],
        ["PCA bóp méo khoảng cách", "Báo cáo phương sai giữ lại; Lift trên không gian gốc"],
        ["Chuẩn hóa quyết định ai gần ai", "Chuẩn hóa chung + nút xem chuẩn hóa từng nước"],
    ], [6, 10])
    H2("7.2. Giới hạn")
    note(doc, "Ít đợt khủng hoảng độc lập, dồn cục theo làn sóng; đồng biến động, không nhân quả; không có vintage.")

    H1("Chương 8. Kết luận và hướng phát triển")
    note(doc, "Trả lời lần lượt Q1–Q3. Hướng tiếp: dự báo ngoài mẫu (kNN, expanding window, PR-AUC).")

    H1("Tài liệu tham khảo")
    for ref in REFERENCES:
        para(doc, ref, style="List Number")

    H1("Phụ lục")
    H2("A. Từ điển dữ liệu")
    note(doc, "Chép từ docs/02_Nhat_ky_du_lieu.docx sau khi chốt.")
    H2("B. Tham số cấu hình")
    note(doc, "Dán nội dung config/settings.yaml bản cuối.")
    H2("C. Tài liệu user study")
    note(doc, "Phiếu đồng ý, phiếu trả lời, bộ tình huống (đã ẩn tên nước/năm).")
    doc.save(path)


REFERENCES = [
    "Sarlin, P., & Peltonen, T. A. (2013). Mapping the state of financial stability. *Journal of "
    "International Financial Markets, Institutions and Money*, 26, 46–76.",
    "Araújo, T., & Louçã, F. (2007). The geometry of crashes: A measure of the dynamics of stock market "
    "crises. *Quantitative Finance*, 7(1), 63–74.",
    "Göbel, M., & Araújo, T. (2020). Indicators of economic crises: A data-driven clustering approach. "
    "*Applied Network Science*, 5, 44.",
    "Kaminsky, G., Lizondo, S., & Reinhart, C. M. (1998). Leading indicators of currency crises. "
    "*IMF Staff Papers*, 45(1), 1–48.",
    "Eichengreen, B., Rose, A. K., & Wyplosz, C. (1996). Contagious currency crises. NBER Working Paper 5681.",
    "Bussière, M., & Fratzscher, M. (2006). Towards a new early warning system of financial crises. "
    "*Journal of International Money and Finance*, 25(6), 953–973.",
    "Boonman, T. M., Jacobs, J. P. A. M., Kuper, G. H., & Romero, A. (2019). Early warning systems for "
    "currency crises with real-time data. *Open Economies Review*, 30(4), 813–835.",
    "Rey, H. (2015). Dilemma not trilemma: The global financial cycle and monetary policy independence. "
    "NBER Working Paper 21162.",
    "Ostrensky, V. P., & Frota, L. M. (2023). Early warning systems via machine learning: A study of "
    "currency crises. *Economia Aplicada*. (Cần đối chiếu tên tác giả với bản PDF.)",
    "Laeven, L., & Valencia, F. (2026). Systemic banking crises database: 1970–2025. IMF Working Paper 2026/094.",
    "Caldara, D., & Iacoviello, M. (2022). Measuring geopolitical risk. *American Economic Review*, "
    "112(4), 1194–1225.",
    "Munzner, T. (2014). *Visualization Analysis and Design*. CRC Press.",
]


# ---------------------------------------------------------------- 02 nhật ký dữ liệu


def build_data_log(path: Path) -> None:
    doc = new_doc(landscape=True)
    doc.add_paragraph("Nhật ký dữ liệu và kiểm tra độ phủ", style="Title")
    para(doc, "CRISIS ATLAS · Cổng 1 (cuối tuần 1): chốt danh sách nước và mốc bắt đầu dựa trên bảng này.")

    doc.add_paragraph("1. Từ điển dữ liệu", style="Heading 1")
    note(doc, "Mã chuỗi lấy từ config/sources.yaml. Cột 'Có từ' và 'Độ trễ công bố' điền sau khi tải.")
    rows = [
        ["G", "Lãi suất Fed", "FRED", "FEDFUNDS", "Tháng", "", "", ""],
        ["G", "VIX", "FRED", "VIXCLS (TB tháng)", "Ngày→Tháng", "", "", ""],
        ["G", "Giá dầu Brent", "FRED", "POILBREUSDM", "Tháng", "", "", ""],
        ["G", "Sức mạnh USD (NEER Mỹ)", "BIS", "WS_EER M.N.B.US (kiểm tra)", "Tháng", "", "", ""],
        ["G", "GPR từng nước", "Caldara & Iacoviello", "data_gpr_export.xls", "Tháng", "", "", ""],
        ["B", "Nợ NN ngắn hạn", "WDI", "DT.DOD.DSTC.CD", "Năm", "", "", ""],
        ["B", "Dự trữ (USD)", "WDI", "FI.RES.TOTL.CD", "Năm", "", "", ""],
        ["B", "Nhập/xuất khẩu nhiên liệu", "WDI", "TM/TX.VAL.FUEL.ZS.UN", "Năm", "", "", ""],
        ["B", "Mở cửa vốn", "Chinn–Ito", "kaopen", "Năm", "", "", ""],
        ["V", "Tín dụng tư nhân/GDP", "WDI", "FS.AST.PRVT.GD.ZS", "Năm", "", "", ""],
        ["V", "Lạm phát", "WDI", "FP.CPI.TOTL.ZG", "Năm", "", "", ""],
        ["V", "Cán cân vãng lai/GDP", "WDI", "BN.CAB.XOKA.GD.ZS", "Năm", "", "", ""],
        ["R", "Dự trữ (tháng nhập khẩu)", "WDI", "FI.RES.TOTL.MO", "Năm", "", "", ""],
        ["Nhãn", "Tỷ giá nội tệ/USD", "FRED / IMF", "EXTHUS, EXKOUS, ...", "Tháng", "", "", ""],
        ["Nhãn", "Dự trữ ngoại hối", "IMF", "(kiểm tra)", "Tháng", "", "", ""],
        ["Đối chiếu", "Ngày khủng hoảng", "Laeven & Valencia", "IMF WP 2026/094", "Năm/tháng", "", "", ""],
    ]
    table(doc, ["Nhóm", "Biến", "Nguồn", "Mã chuỗi", "Tần suất", "Có từ", "Độ trễ công bố",
                "Ghi chú"], rows, [1.6, 4, 3, 4.5, 2.2, 2, 2.6, 4.8], font_pt=10)

    doc.add_paragraph("2. Ma trận độ phủ (năm đầu tiên có dữ liệu)", style="Heading 1")
    note(doc, "Tô đỏ ô nào bắt đầu sau 1995; ô nào sau 2000 thì xem phương án dự phòng.")
    cols = ["Nước", "Tỷ giá (T)", "Dự trữ (T)", "Nợ NN ngắn hạn", "Nhiên liệu", "Chinn–Ito",
            "Tín dụng", "Lạm phát", "CA/GDP", "GPR", "Giữ?"]
    table(doc, cols, [[c] + [""] * (len(cols) - 1) for c in COUNTRIES + ["Việt Nam (minh họa)"]],
          [3.2] + [2.2] * 9 + [1.5], font_pt=10)

    doc.add_paragraph("3. Nhật ký tải dữ liệu", style="Heading 1")
    table(doc, ["Ngày tải", "File / chuỗi", "Nguồn / URL", "Phiên bản", "Người tải", "Ghi chú"],
          [[""] * 6 for _ in range(8)], [2.5, 5, 6, 2.5, 2.5, 5], font_pt=10)

    doc.add_paragraph("4. Nhật ký quyết định", style="Heading 1")
    note(doc, "Mọi quyết định đổi phạm vi (bỏ nước, lùi mốc, đổi nguồn) ghi ở đây kèm lý do.")
    table(doc, ["Ngày", "Quyết định", "Lý do", "Ảnh hưởng tới module"],
          [[""] * 4 for _ in range(8)], [2.5, 7, 8, 6], font_pt=10)

    doc.add_paragraph("5. Checklist cổng 1", style="Heading 1")
    bullets(doc, [
        "Đã tải đủ các chuỗi G (tháng) cho toàn giai đoạn.",
        "Tỷ giá và dự trữ theo tháng cho ≥ 10 nước từ mốc bắt đầu.",
        "Đã chốt mốc bắt đầu (1995 hay 2000) và ghi vào config/settings.yaml.",
        "Đã chốt danh sách nước và ghi vào config/settings.yaml.",
        "Đã xác định độ trễ công bố cho từng biến năm.",
    ])
    doc.save(path)


# ---------------------------------------------------------------- 03 user study


def build_user_study(path: Path) -> None:
    doc = new_doc()
    doc.add_paragraph("Quy trình mini user study", style="Title")
    para(doc, "CRISIS ATLAS so với dashboard chuỗi thời gian · 8 người · khoảng 20 phút/người")

    doc.add_paragraph("1. Mục tiêu", style="Heading 1")
    para(doc, "Trả lời Q3: bản đồ trạng thái kèm Blind Replay có giúp người xem nhận ra bất ổn nhanh và "
              "đúng hơn biểu đồ chuỗi thời gian thông thường không? Chỉ báo cáo mô tả.")

    doc.add_paragraph("2. Thiết kế", style="Heading 1")
    bullets(doc, [
        "Within-subjects: mỗi người dùng cả hai giao diện.",
        "Giao diện A = CRISIS ATLAS; B = dashboard chuỗi thời gian (cùng biến, cùng giai đoạn, cùng quy tắc che tương lai).",
        "Hai bộ tình huống S1, S2, mỗi bộ 4 ca từ 2006 trở đi, có cả khủng hoảng thật và báo động giả.",
        "Đảo thứ tự giao diện và bộ tình huống theo sơ đồ 2 × 2, mỗi ô 2 người.",
    ])
    table(doc, ["Mã người tham gia", "Phần 1", "Phần 2"], [
        ["P1, P2", "A + S1", "B + S2"],
        ["P3, P4", "A + S2", "B + S1"],
        ["P5, P6", "B + S1", "A + S2"],
        ["P7, P8", "B + S2", "A + S1"],
    ], [5, 5, 5])
    caption(doc, "Bảng 1. Sơ đồ đối trọng")

    doc.add_paragraph("3. Bộ tình huống", style="Heading 1")
    note(doc, "Chọn sau khi có nhãn EMP. Ẩn tên nước và năm (dùng mã C1–C8). Tránh các cuộc khủng hoảng "
              "nổi tiếng. Mỗi bộ: 2 ca khủng hoảng thật trong 12 tháng sau, 2 ca không.")
    table(doc, ["Mã ca", "Bộ", "Nước (ẩn)", "Tháng (ẩn)", "Nhãn đúng (12 tháng tới)", "Loại"],
          [[f"C{i}", "S1" if i <= 4 else "S2", "", "", "", ""] for i in range(1, 9)],
          [2, 1.5, 3, 3, 4, 2.5])

    doc.add_paragraph("4. Quy trình (khoảng 20 phút)", style="Heading 1")
    table(doc, ["Bước", "Thời gian", "Nội dung"], [
        ["1", "2 phút", "Giới thiệu, ký phiếu đồng ý"],
        ["2", "2 phút", "Hướng dẫn giao diện thứ nhất trên một ca luyện tập (không tính điểm)"],
        ["3", "6 phút", "4 tình huống với giao diện thứ nhất"],
        ["4", "2 phút", "Hướng dẫn giao diện thứ hai trên ca luyện tập"],
        ["5", "6 phút", "4 tình huống với giao diện thứ hai"],
        ["6", "2 phút", "Hai câu hỏi mở"],
    ], [1.5, 2.5, 12])
    para(doc, "**Câu hỏi cho mỗi tình huống:** \"Nước này, tại tháng này, có bị áp lực ngoại hối nghiêm trọng "
              "trong 12 tháng tới không?\"")

    doc.add_paragraph("5. Đo lường", style="Heading 1")
    bullets(doc, [
        "Độ chính xác so với nhãn EMP (3σ).",
        "Thời gian trả lời (giây, từ khi mở ca đến khi chọn).",
        "Độ tự tin, thang 1–5.",
        "Hai câu hỏi mở về điều giúp quyết định.",
    ])

    page_break(doc)
    doc.add_paragraph("Phụ lục A. Phiếu đồng ý tham gia", style="Heading 1")
    for t in [
        "Bạn được mời tham gia một buổi đánh giá giao diện trực quan hóa dữ liệu kinh tế, kéo dài khoảng 20 phút, "
        "trong khuôn khổ đồ án môn Trực quan hóa dữ liệu.",
        "Bạn sẽ xem một số tình huống trên hai giao diện và trả lời câu hỏi. Chúng tôi đánh giá giao diện, "
        "không đánh giá bạn. Không có câu trả lời đúng hay sai về mặt năng lực.",
        "Dữ liệu được ghi bằng mã người tham gia, không ghi tên. Kết quả chỉ dùng cho báo cáo đồ án. "
        "Bạn có thể dừng bất cứ lúc nào mà không cần giải thích.",
    ]:
        para(doc, t)
    para(doc, "Mã người tham gia: ………   Ngày: ………   Chữ ký: ……………………")

    page_break(doc)
    doc.add_paragraph("Phụ lục B. Phiếu trả lời", style="Heading 1")
    para(doc, "Mã người tham gia: ………   Ô đối trọng: ………")
    table(doc, ["Phần", "Giao diện", "Mã ca", "Áp lực nghiêm trọng trong 12 tháng? (Có / Không)",
                "Tự tin (1–5)", "Thời gian (giây)"],
          [["1", "", "", "", "", ""] for _ in range(4)] + [["2", "", "", "", "", ""] for _ in range(4)],
          [1.3, 2.2, 1.8, 5.5, 2.2, 2.5], font_pt=10)
    doc.add_paragraph("Câu hỏi mở", style="Heading 2")
    para(doc, "1. Với giao diện thứ nhất, điều gì giúp bạn quyết định nhiều nhất?")
    for _ in range(3):
        para(doc, "…………………………………………………………………………")
    para(doc, "2. Với giao diện thứ hai, điều gì giúp bạn quyết định nhiều nhất?")
    for _ in range(3):
        para(doc, "…………………………………………………………………………")

    page_break(doc)
    doc.add_paragraph("Phụ lục C. Bảng tổng hợp", style="Heading 1")
    table(doc, ["Người", "Ô", "Đúng A (/4)", "Đúng B (/4)", "TG A (s)", "TG B (s)",
                "Tự tin A", "Tự tin B"],
          [[f"P{i}", "", "", "", "", "", "", ""] for i in range(1, 9)],
          [1.5, 1.5, 2, 2, 2, 2, 2, 2], font_pt=10)
    note(doc, "Nếu không đủ 8 người: 5 người vẫn đủ để tìm vấn đề khả dụng; khi đó báo cáo là đánh giá định tính.")
    doc.save(path)


# ---------------------------------------------------------------- 04 kịch bản bảo vệ


def build_defense(path: Path) -> None:
    doc = new_doc()
    doc.add_paragraph("Kịch bản bảo vệ (10 phút)", style="Title")
    para(doc, "Mở bằng một câu đố, không mở bằng mục lục. Hội đồng chơi thử trước, nghe giải thích sau.")

    doc.add_paragraph("1. Dòng thời gian", style="Heading 1")
    table(doc, ["#", "Phần", "Thời gian", "Màn hình", "Nói gì / bấm gì"], [
        ["1", "Câu đố", "1'", "Blind Replay", "Thổ Nhĩ Kỳ 02/2018, tương lai bị che. \"Theo thầy cô, nước này ổn không?\" → bấm mở."],
        ["2", "Ngoại lực", "1'30", "Module 1", "Lướt 30 năm, chỉ các cột 'đỏ' trước mỗi làn sóng."],
        ["3", "Ai hứng đòn", "1'30", "Module 2", "Fed thắt chặt 2013: chỉ vài hàng đậm. Tab giá dầu: xuất và nhập khẩu ngược màu."],
        ["4", "Bản đồ", "2'", "Module 3", "Lớp mật độ → lớp Lift: vùng thật sự nguy hiểm. Kết quả ablation B/C/D."],
        ["5", "Dấu vân tay", "1'30", "Module 4", "So 1997 với 2020."],
        ["6", "Bằng chứng", "1'30", "Slide", "Kết quả mini user study."],
        ["7", "Giới hạn", "1'", "Slide", "Mô tả, không dự báo; paper tiếp nối."],
    ], [0.8, 2.5, 1.8, 2.5, 8.4], font_pt=11)

    doc.add_paragraph("2. Lời thoại", style="Heading 1")
    for t in ["Câu đố", "Ngoại lực", "Ai hứng đòn", "Bản đồ", "Dấu vân tay", "Bằng chứng", "Giới hạn"]:
        doc.add_paragraph(t, style="Heading 2")
        note(doc, "Viết lời thoại ở đây, tập bấm giờ.")

    doc.add_paragraph("3. Câu hỏi hội đồng dự kiến", style="Heading 1")
    table(doc, ["Câu hỏi", "Trả lời ngắn"], [
        ["Blind Replay có thật sự không nhìn trước tương lai?", "Chuẩn hóa và PCA fit đến 2005 rồi đóng băng; che nhãn, sự kiện và láng giềng chưa đủ thời gian quan sát; gọi đúng tên là pseudo-real-time."],
        ["Biết trước khủng hoảng thì gạch nào cũng giống điềm báo?", "Vẽ cả báo động giả; Blind Replay để người xem tự trải nghiệm."],
        ["Các nước cùng tháng có dính vào nhau không?", "Loại láng giềng cùng nước ±12 tháng và cùng làn sóng."],
        ["Nhãn có trùng với đặc trưng?", "Không dùng thông tin trong cửa sổ nhãn; chạy lại khi bỏ tỷ giá và dự trữ."],
        ["Có đổi ngưỡng để có thêm sự kiện?", "3σ và 2σ định nghĩa từ đầu; 2σ chỉ để kiểm tra độ nhạy."],
        ["Đông điểm có phải là nguy hiểm?", "Không: dùng Neighborhood Lift so với tỷ lệ nền."],
        ["PCA có bóp méo khoảng cách?", "Báo cáo phương sai giữ lại; Lift tính trên không gian gốc."],
        ["8 người có đủ kết luận?", "Không tuyên bố ý nghĩa thống kê; chỉ mô tả và trích ý kiến."],
        ["Điểm mới so với Sarlin & Peltonen?", "Kết hợp 4 thành phần: kênh truyền dẫn, PCA tháng + Lift, giai đoạn gọi tên được, Blind Replay + user study."],
    ], [6, 10])

    doc.add_paragraph("4. Checklist trước buổi bảo vệ", style="Heading 1")
    bullets(doc, [
        "App công khai chạy được trên mạng của phòng bảo vệ.",
        "Bản chạy local đã mở sẵn phòng khi mạng lỗi.",
        "Video demo 2 phút có trên máy và USB.",
        "Blind Replay đã đặt sẵn Thổ Nhĩ Kỳ 02/2018.",
        "Slide xuất PDF dự phòng.",
        "Đã tập trọn 10 phút ít nhất 3 lần.",
    ])
    doc.save(path)


# ---------------------------------------------------------------- 05 kế hoạch


def build_plan(path: Path) -> None:
    doc = new_doc(landscape=True)
    doc.add_paragraph("Kế hoạch 6 tuần và nhật ký tiến độ", style="Title")
    note(doc, "Bản nháp suy ra từ đề xuất (biểu đồ kế hoạch gốc là nội dung nhúng, không đọc được). "
              "Đối chiếu và sửa lại theo kế hoạch gốc. Nếu hạn nộp gần hơn: gộp tuần 3 và 4, bỏ nút UMAP.")

    doc.add_paragraph("1. Kế hoạch", style="Heading 1")
    table(doc, ["Tuần", "Việc chính", "Sản phẩm", "Cổng kiểm tra"], [
        ["1", "Tải dữ liệu, kiểm tra độ phủ, chốt nước và mốc bắt đầu", "Bảng độ phủ; config chốt", "**Cổng 1:** đủ dữ liệu tháng? Nếu không → lùi mốc về 2000"],
        ["2", "Bảng quốc gia–tháng; EMP và nhãn; đối chiếu Laeven & Valencia; ngoại lực hiệu dụng", "data/processed/panel; danh sách đợt", ""],
        ["3", "Module 1, 2; PCA (2 chế độ), Neighborhood Lift, ablation B/C/D", "Hình module 1–2; bảng ablation", "**Cổng 2:** ≥ ~15 đợt ở 3σ? bản đồ có tách pha?"],
        ["4", "Module 3, 4, 5; liên kết giữa các module; chuẩn bị và tuyển người user study", "App đủ 5 module (bản Streamlit)", "Cuối tuần 4: đủ 8 người?"],
        ["5", "Chạy user study; triển khai app công khai; nâng cấp module 1, 5 nếu còn thời gian", "Link app; dữ liệu user study", "**Cổng 3:** app chạy ổn định? Nếu không → thu gọn + video"],
        ["6", "Báo cáo, slide, video demo 2 phút, tập bảo vệ", "Toàn bộ sản phẩm nộp", ""],
    ], [1.5, 9, 6, 7.5], font_pt=11)

    doc.add_paragraph("2. Rủi ro và phương án dự phòng", style="Heading 1")
    table(doc, ["Rủi ro", "Dấu hiệu", "Phương án dự phòng"], [
        ["Thiếu dữ liệu tháng trước 2000", "Kiểm tra độ phủ cuối tuần 1", "Lùi mốc về 2000; giữ 1997 là case riêng, chỉ dùng tỷ giá"],
        ["Ít đợt khủng hoảng ở 3σ", "Dưới khoảng 15 đợt", "Giữ ngưỡng; thêm nước nếu có dữ liệu; nói rõ giới hạn cỡ mẫu"],
        ["PCA 2D không tách các pha", "Các pha chồng nhau", "Xem Lift trên không gian gốc và PC bậc cao hơn"],
        ["Web app chậm hoặc lỗi", "Không chạy kịp tuần 5", "Thu gọn Streamlit + Plotly; luôn có video dự phòng"],
        ["Không đủ 8 người", "Cuối tuần 4", "5 người vẫn đủ; báo cáo định tính"],
    ], [6, 5, 13])

    doc.add_paragraph("3. Sản phẩm nộp", style="Heading 1")
    table(doc, ["Sản phẩm", "Trạng thái", "Link / đường dẫn"], [
        ["Web app công khai", "", ""],
        ["Repo GitHub tái lập được (1 lệnh tải dữ liệu, 1 lệnh dựng app)", "", ""],
        ["Báo cáo (docs/01_Bao_cao_do_an.docx)", "", ""],
        ["Slide", "", ""],
        ["Video demo 2 phút", "", ""],
    ], [11, 4, 9])

    doc.add_paragraph("4. Nhật ký tiến độ hằng tuần", style="Heading 1")
    table(doc, ["Tuần", "Đã làm", "Vướng mắc", "Quyết định", "Tuần sau"],
          [[str(i), "", "", "", ""] for i in range(1, 7)], [1.5, 7, 5.5, 5, 5])
    doc.save(path)


def build_report_v2(path: Path) -> None:
    """Bản nháp đầy đủ: nội dung ở scripts/report_v2.py, các mục rubric ở các hàm _v2_* phía trên."""
    import importlib.util
    from types import SimpleNamespace

    spec = importlib.util.spec_from_file_location("report_v2", Path(__file__).with_name("report_v2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.build(path, SimpleNamespace(**globals()))


# ---------------------------------------------------------------- main

REPORT_V2 = "01_Bao_cao_do_an_v2.docx"
DOCS_TO_BUILD = {
    "00_De_xuat_do_an.docx": build_proposal,
    "01_Bao_cao_do_an.docx": build_report,
    "02_Nhat_ky_du_lieu.docx": build_data_log,
    "03_User_study.docx": build_user_study,
    "04_Kich_ban_bao_ve.docx": build_defense,
    "05_Ke_hoach_va_tien_do.docx": build_plan,
    REPORT_V2: build_report_v2,
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="ghi đè file đã có")
    ap.add_argument("--v2", action="store_true", help=f"chỉ dựng lại {REPORT_V2}, không đụng các file khác")
    args = ap.parse_args()
    DOCS.mkdir(exist_ok=True)
    for name, fn in DOCS_TO_BUILD.items():
        if args.v2 and name != REPORT_V2:
            continue
        out = DOCS / name
        if out.exists() and not args.force and not (args.v2 and name == REPORT_V2):
            print(f"bỏ qua (đã có): {out.name}")
            continue
        fn(out)
        print(f"đã tạo: {out.name}")


if __name__ == "__main__":
    main()
