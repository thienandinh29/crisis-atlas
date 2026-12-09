"""Khung v3: bộ sinh slide (scripts/make_slide_deck.py) và báo cáo v3 (scripts/report_v3.py) chạy được, đúng khung, không ghi đè."""

import json
import os
import re
import subprocess
import sys

import pytest

from crisis_atlas.config import PROCESSED_DIR, ROOT

pytestmark = pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")
ENV = {"PYTHONIOENCODING": "utf-8"}


def _run(args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, env={**os.environ, **ENV}, capture_output=True, text=True,
                          encoding="utf-8", timeout=900, check=False)


@pytest.fixture(scope="module")
def deck(tmp_path_factory):
    out = tmp_path_factory.mktemp("deck")
    r = _run(["scripts/make_slide_deck.py", str(out)])
    assert r.returncode == 0, r.stderr[-2000:]
    return out / "project"


def test_deck_follows_frame_v3(deck):
    d = json.loads((deck / "deck.json").read_text(encoding="utf-8"))
    # 6 slide dự phòng cũ đã nhập vào luồng chính: không còn mục "dự phòng"
    main = ["cover", "quiz", "roles", "data", "labels", "design", "fed-force", "us1-who", "fed-exposure", "fed-contrast", "who",
            "map", "us2-analogs", "outcome", "evidence", "fingerprint", "craft", "evaluation", "limits", "end"]
    assert d["order"] == main
    assert all(s["start"] in main for s in d["sections"].values()) and len(d["sections"]) == 5
    text = " ".join((deck / "slides" / f"{s}.html").read_text(encoding="utf-8") for s in main)
    assert "Dự phòng" not in text and "Dùng khi bị hỏi" not in text
    assert {p.stem for p in (deck / "slides").glob("*.html")} == set(d["order"])
    assert d["sections"]["s1"]["start"] == d["cover"] == "cover"


def test_each_slide_obeys_the_slides_format(deck):
    for p in (deck / "slides").glob("*.html"):
        html = p.read_text(encoding="utf-8")
        assert html.startswith(f'<section id="{p.stem}"') and html.rstrip().endswith("</section>"), p.name
        assert html.count("<section") == 1
        assert re.search(r"<aside>[^<]*</aside>\s*</section>\s*$", html), f"{p.name}: ghi chú phải là con cuối"
        assert len(re.findall(r"<(?!/)(?!br)[a-z][a-z0-9-]*", html)) <= 200, p.name
        for svg in re.findall(r"<svg.*?</svg>", html, flags=re.DOTALL):
            assert len(svg.encode("utf-8")) <= 52_000, p.name
        assert "data:" not in html and "http" not in html.split("<aside>")[0].replace("http://www.w3.org", ""), p.name


def test_role_slides_carry_the_tested_numbers(deck):
    s = {p.stem: p.read_text(encoding="utf-8") for p in (deck / "slides").glob("*.html")}
    assert "Lift 5,15" in s["us2-analogs"] and "Lift 0,00" in s["us2-analogs"]
    assert "3σ · 2018-08" in s["outcome"] and "Chile (6/2022)" in s["outcome"]
    assert all(n in s["us1-who"] for n in ("Thổ Nhĩ Kỳ", "Hàn Quốc", "Chile", "Argentina", "Nam Phi"))


def test_report_v3_has_the_frame_chapters_and_never_overwrites(tmp_path):
    from docx import Document

    out = tmp_path / "v3.docx"
    r = _run(["scripts/report_v3.py", "--out", str(out)])
    assert r.returncode == 0, r.stderr[-2000:]
    heads = [p.text for p in Document(str(out)).paragraphs if p.style.name == "Heading 1"]
    for n in range(1, 10):
        assert any(h.startswith(f"Chương {n}.") for h in heads), n
    assert any("Đánh giá mức đáp ứng user story" in h for h in heads)
    again = _run(["scripts/report_v3.py", "--out", str(out)])
    assert again.returncode != 0 and "đã có" in (again.stdout + again.stderr)


def test_midterm_deck_covers_rubric_1_1_to_1_3(tmp_path):
    r = _run(["scripts/make_slide_deck.py", str(tmp_path), "--midterm"])
    assert r.returncode == 0, r.stderr[-2000:]
    d = json.loads((tmp_path / "project/deck.json").read_text(encoding="utf-8"))
    assert d["title"].endswith("giữa kỳ") and d["cover"] == "m-cover"
    assert {p.stem for p in (tmp_path / "project/slides").glob("*.html")} == set(d["order"])
    text = " ".join((tmp_path / "project/slides" / f"{s}.html").read_text(encoding="utf-8") for s in d["order"])
    for rubric in ("rubric 1.1", "rubric 1.3", "Phân loại dữ liệu", "Thuộc tính tiền chú ý", "Nguyên lý Gestalt", "Wireframe"):
        assert rubric in text, rubric
    for kind in ("Định danh", "Thứ tự", "Khoảng", "Tỉ lệ", "Thời gian", "Không gian"):
        assert f"<b>{kind}</b>" in text, kind
    assert "/_blob/" in text and "data:" not in text
