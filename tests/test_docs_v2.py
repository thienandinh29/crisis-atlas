"""Hạng mục 9: báo cáo Word v2 có đủ mục theo rubric và việc dựng v2 không đụng tới các file Word khác."""

import importlib.util
import re

from docx import Document

from crisis_atlas.config import FIGURES_DIR, ROOT

SPEC = importlib.util.spec_from_file_location("make_docs", ROOT / "scripts" / "make_docs.py")
make_docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(make_docs)

RUBRIC_SECTIONS = {
    "3.7": "1.1", "3.8": "2.3", "4.6": "1.2, 1.3", "4.7": "1.3", "4.8": "2.1", "4.9": "2.1",
    "5.7": "2.2", "5.8": "2.2", "5.9": "2.3", "6.1": "2.3",
}


def _headings(doc):
    return [p.text for p in doc.paragraphs if p.style.name.startswith("Heading")]


def test_v2_report_has_every_rubric_section_with_figures_and_tables(tmp_path):
    out = tmp_path / "v2.docx"
    make_docs.build_report_v2(out)
    doc = Document(str(out))
    heads = _headings(doc)
    for num, code in RUBRIC_SECTIONS.items():
        hit = [h for h in heads if h.startswith(num + ".")]
        assert len(hit) == 1, num
        assert f"rubric {code}" in hit[0], (num, hit[0])
    assert len(doc.inline_shapes) >= 25  # ảnh chụp, wireframe, kiểm tra màu
    assert len(doc.tables) >= 12
    text = "\n".join(p.text for p in doc.paragraphs)
    for sid in ("US1", "US2"):
        assert sid in text
    assert "Chưa đánh giá" in " ".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    assert not re.search(r"thiếu ảnh", text)  # mọi ảnh dẫn tới đều tồn tại


def test_v1_report_unchanged_by_the_v2_option(tmp_path):
    out = tmp_path / "v1.docx"
    make_docs.build_report(out)
    heads = _headings(Document(str(out)))
    assert not any("rubric" in h for h in heads) and not any(h.startswith("3.7.") for h in heads)


def test_v2_flag_builds_only_the_v2_file(tmp_path, monkeypatch):
    monkeypatch.setattr(make_docs, "DOCS", tmp_path)
    monkeypatch.setattr("sys.argv", ["make_docs.py", "--v2"])
    make_docs.main()
    assert [p.name for p in tmp_path.iterdir()] == [make_docs.REPORT_V2]


def test_rubric_mapping_points_to_existing_figures_and_all_codes():
    md = (ROOT / "docs" / "rubric_mapping.md").read_text(encoding="utf-8")
    for code in ("1.1", "1.2", "1.3", "2.1", "2.2", "2.3"):
        assert f"| {code} |" in md, code
    names = set(re.findall(r"`([\w.\-]+\.(?:jpg|png))`", md))
    assert names
    assert {n for n in names if not (FIGURES_DIR / n).exists()} == set()
    for brace in re.findall(r"`([\w.\-]*\{[\w,]+\}[\w.\-]*)`", md):  # dạng item1_m1_{light,dark}.jpg
        stem, opts, tail = re.match(r"(.*)\{(.*)\}(.*)", brace).groups()
        for o in opts.split(","):
            assert (FIGURES_DIR / f"{stem}{o}{tail}").exists(), brace
