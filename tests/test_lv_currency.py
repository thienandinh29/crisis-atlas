"""Đối chiếu đợt EMP với Laeven & Valencia 2018 (khủng hoảng tiền tệ, theo năm)."""

import importlib.util

import pandas as pd
import pytest

from crisis_atlas.config import EXTERNAL_DIR, ROOT, settings

SPEC = importlib.util.spec_from_file_location("lv", ROOT / "scripts" / "compare_laeven_valencia.py")
lv = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lv)

CFG = settings()
CC = CFG["labels"]["cross_check"]
ISO = {v["name_en"].lower(): k for k, v in CFG["countries"].items()}
REPORTS = ROOT / "reports"


def test_currency_cells_with_several_years_are_split_one_row_per_year(tmp_path):
    raw = pd.DataFrame({"Country": ["Argentina", "Korea", "India", "Albania", "Türkiye", "Turkey"],
                        "Systemic Banking Crisis (starting date)": ["1980, 1989, 1995, 2001", "1997", "1993", "1994", None, "1982, 2000"],
                        "Currency Crisis": ["1975, 1981, 1987, 2002, 2013", "1998", None, "1997", None, "1978, 2001"]})
    path = tmp_path / "lv2018.xlsx"
    with pd.ExcelWriter(path) as w:
        raw.to_excel(w, sheet_name=lv.SHEET_2018, index=False)
    c = lv.load_currency(path, ISO)
    assert list(zip(c.country, c.start)) == [("ARG", 1975), ("ARG", 1981), ("ARG", 1987), ("ARG", 2002), ("ARG", 2013), ("KOR", 1998), ("TUR", 1978), ("TUR", 2001)]
    assert (c.start == c.end).all()  # khủng hoảng tiền tệ chỉ có một năm


def test_currency_sheet_without_the_currency_column_is_refused_instead_of_guessed(tmp_path):
    path = tmp_path / "x.xlsx"
    with pd.ExcelWriter(path) as w:
        pd.DataFrame({"Country": ["Korea"], "Start": [1997]}).to_excel(w, sheet_name=lv.SHEET_2018, index=False)
    with pytest.raises(ValueError):
        lv.load_currency(path, ISO)


def test_episodes_after_the_last_year_of_the_file_are_not_compared():
    emp = pd.DataFrame({"country": ["KOR", "KOR"], "threshold": ["3σ", "3σ"], "onset_month": ["1997-11", "2020-03"], "wave": ["1997", "2020"]})
    cur = pd.DataFrame({"country": ["KOR"], "start": [1998], "end": [1998]})
    _, b = lv.match(emp, cur, tol=1, window_start="1995-01", last_year=2017)
    assert list(b.onset_month) == ["1997-11"] and list(b.lv_start_near) == ["1998"]
    _, b_all = lv.match(emp, cur, tol=1, window_start="1995-01")
    assert list(b_all.onset_month) == ["1997-11", "2020-03"]


needs_file = pytest.mark.skipif(not (EXTERNAL_DIR / CC["lv2018_file"]).exists(), reason="chưa tải file Laeven & Valencia 2018 vào data/external/")


@needs_file
def test_saved_currency_check_agrees_with_a_fresh_run_on_the_real_workbook():
    cur = lv.load_currency(EXTERNAL_DIR / CC["lv2018_file"], ISO)
    w0, last = CFG["period"]["start"], int(CC["lv2018_last_year"])
    inwin = cur[(cur.start >= int(w0[:4])) & (cur.start <= last)]
    emp = pd.read_csv(REPORTS / "emp_episode_list.csv", encoding="utf-8-sig")
    a, b = lv.match(emp, inwin, int(CC["lv_tolerance_years"]), w0, last_year=last)
    sa = pd.read_csv(REPORTS / "laeven_valencia_currency_check.csv", encoding="utf-8-sig", dtype=str).fillna("")
    sb = pd.read_csv(REPORTS / "laeven_valencia_currency_check_emp.csv", encoding="utf-8-sig", dtype=str).fillna("")
    assert list(sa.emp3_near) == list(a.emp3_near) and list(sb.lv_start_near) == [str(x) for x in b.lv_start_near]
    assert len(a) == 13 and len(b) == 24  # số khủng hoảng tiền tệ L&V của 12 nước trong 1995-2017 và số đợt EMP 3σ tới 2017


def test_defense_script_and_report_numbers_match_the_currency_check_files():
    a = pd.read_csv(REPORTS / "laeven_valencia_currency_check.csv", encoding="utf-8-sig", dtype=str).fillna("")
    b = pd.read_csv(REPORTS / "laeven_valencia_currency_check_emp.csv", encoding="utf-8-sig", dtype=str).fillna("")
    defense = (ROOT / "docs" / "kich_ban_bao_ve_v2.md").read_text(encoding="utf-8")
    n_a3, n_a23 = int((a.emp3_near != "").sum()), int(((a.emp3_near != "") | (a.emp2_near != "")).sum())
    n_b3 = int((b.lv_start_near != "").sum())
    assert f"{n_a3}/{len(a)} khủng hoảng tiền tệ" in defense and f"({n_a23}/{len(a)} nếu tính 2σ)" in defense
    assert f"{n_b3}/{len(b)} đợt EMP 3σ đến 2017" in defense
    no_lv = {k for k in CFG["countries"] if k not in set(a.country)}
    unmatched = b[b.lv_start_near == ""]
    assert f"{int(unmatched.country.isin(no_lv).sum())}/{len(unmatched)} đợt không khớp thuộc Ấn Độ và Chile" in defense and no_lv == {"IND", "CHL"}
