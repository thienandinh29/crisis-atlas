"""Đối chiếu đợt EMP với Laeven & Valencia (khủng hoảng ngân hàng, theo năm)."""

import importlib.util

import pandas as pd
import pytest

from crisis_atlas.config import EXTERNAL_DIR, ROOT, settings

SPEC = importlib.util.spec_from_file_location("lv", ROOT / "scripts" / "compare_laeven_valencia.py")
lv = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lv)

ISO = {v["name_en"].lower(): k for k, v in settings()["countries"].items()}


def test_names_and_years_are_cleaned_like_the_workbook_writes_them():
    assert lv.clean_name("Argentina 5/") == "argentina"
    assert lv.clean_name("Philippines  ") == "philippines"
    assert lv.clean_name("Türkiye") == "turkey" and ISO[lv.clean_name("Türkiye")] == "TUR"
    assert lv.clean_name("Korea") == "korea" and ISO["korea"] == "KOR"
    assert lv.clean_year("1985 5/") == 1985 and lv.clean_year(1997) == 1997 and lv.clean_year("...") is None and lv.clean_year(None) is None


def test_load_banking_keeps_only_the_12_countries_and_drops_footnote_rows(tmp_path):
    raw = pd.DataFrame({"Country": ["Albania", "Argentina", "Argentina 5/", "Türkiye", "1/ Output losses are computed ..."],
                        "Start": ["1994", "2001", "1995", "2000", None], "End": ["1994", "2003", "1995", "2001 5/", None]})
    path = tmp_path / "lv.xlsx"
    with pd.ExcelWriter(path) as w:
        raw.to_excel(w, sheet_name=lv.SHEET, index=False)
    b = lv.load_banking(path, ISO)
    assert list(b.country) == ["ARG", "ARG", "TUR"] and list(b.start) == [1995, 2001, 2000] and list(b.end) == [1995, 2003, 2001]


def test_match_uses_a_window_of_plus_minus_tolerance_years_in_both_directions():
    emp = pd.DataFrame({"country": ["THA", "THA", "THA", "KOR"], "threshold": ["3σ", "3σ", "2σ", "3σ"],
                        "onset_month": ["1996-12", "1998-12", "1997-08", "2010-05"], "wave": ["none", "1997", "1997", "none"]})
    banking = pd.DataFrame({"country": ["THA"], "start": [1997], "end": [2000]})
    a, b = lv.match(emp, banking, tol=1, window_start="1995-01")
    row = a.iloc[0]
    assert row.emp3_near == "1996-12, 1998-12" and row.emp2_near == "1997-08"  # biên ±1 năm tính cả hai đầu
    assert list(b.lv_start_near) == ["1997", "1997", ""]  # KOR không có khủng hoảng ngân hàng
    a0, _ = lv.match(emp, banking, tol=0, window_start="1995-01")
    assert a0.iloc[0].emp3_near == "" and a0.iloc[0].emp2_near == "1997-08"


needs_file = pytest.mark.skipif(not (EXTERNAL_DIR / settings()["labels"]["cross_check"]["lv_file"]).exists(),
                                reason="chưa tải file Laeven & Valencia vào data/external/")


@needs_file
def test_saved_check_files_agree_with_a_fresh_run_on_the_real_workbook():
    cc = settings()["labels"]["cross_check"]
    banking = lv.load_banking(EXTERNAL_DIR / cc["lv_file"], ISO)
    emp = pd.read_csv(ROOT / "reports" / "emp_episode_list.csv", encoding="utf-8-sig")
    year0 = int(settings()["period"]["start"][:4])
    a, b = lv.match(emp, banking[banking.start >= year0 - cc["lv_tolerance_years"]], cc["lv_tolerance_years"], settings()["period"]["start"])
    saved_a = pd.read_csv(ROOT / "reports" / "laeven_valencia_check.csv", encoding="utf-8-sig", dtype=str).fillna("")
    saved_b = pd.read_csv(ROOT / "reports" / "laeven_valencia_check_emp.csv", encoding="utf-8-sig", dtype=str).fillna("")
    assert list(saved_a.emp3_near) == list(a.emp3_near) and list(saved_b.lv_start_near) == [str(x) for x in b.lv_start_near]
    assert len(b) == 32  # số đợt 3σ trong cửa sổ, khớp reports/labels_summary.md
