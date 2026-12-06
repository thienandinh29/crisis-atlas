"""Trang "Đối chiếu nhãn": chẩn đoán nhãn EMP cạnh khủng hoảng tiền tệ L&V 2018, chỉ đọc dữ liệu đã dựng."""

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from crisis_atlas.analysis import label_audit as la
from crisis_atlas.config import PROCESSED_DIR, ROOT, settings

PAGE12 = str(ROOT / "app" / "pages" / "12_Đối_chiếu_nhãn.py")
CHECK = ROOT / "reports" / "laeven_valencia_currency_check.csv"
needs_data = pytest.mark.skipif(not ((PROCESSED_DIR / "labels.csv").exists() and CHECK.exists()), reason="chưa dựng dữ liệu hoặc chưa ghép L&V")


def _toy():
    dates = pd.date_range("2000-01-01", periods=14, freq="MS")
    lab = pd.DataFrame({"date": dates, "country": "AAA", "emp": [0.0] * 13 + [0.3], "thr_3s": 0.2, "thr_2s": 0.13})
    fx = pd.DataFrame({"date": dates, "country": "AAA", "fx": [10.0] * 12 + [10.0, 11.0], "reserves": 1.0})
    return lab, fx


def test_panel_splits_emp_into_exchange_rate_and_reserve_parts_that_add_up():
    lab, fx = _toy()
    p = la.audit_panel(lab, fx)
    last = p.iloc[-1]
    assert last.ratio == pytest.approx(1.5) and last.fx_part == pytest.approx(0.1 / 0.2) and last.res_part == pytest.approx((0.3 - 0.1) / 0.2)
    assert last.rise12 == pytest.approx(10.0)  # 11 so với 10 của 12 tháng trước
    assert p.rise12.iloc[:12].isna().all() and last.r2 == pytest.approx(0.65)


def test_events_put_each_lv_crisis_once_and_add_only_unmatched_emp_onsets():
    lab, fx = _toy()
    p = la.audit_panel(lab, fx)
    lv = pd.DataFrame({"country": ["AAA", "AAA"], "lv_start": ["2001", "1990"], "emp3_near": ["2001-02", ""]})
    lv_emp = pd.DataFrame({"country": ["AAA", "AAA"], "onset_month": ["2001-02", "2000-06"], "lv_start_near": ["2001", ""]})
    ev = la.audit_events(p, lv, lv_emp, 1)
    assert list(ev.kind) == ["cả hai", "chỉ L&V", "chỉ EMP"] and list(ev.label) == ["AAA 2001", "AAA 1990", "AAA 2000-06"]
    assert ev.iloc[0].ratio_max == pytest.approx(1.5) and ev.iloc[0].rise12_max == pytest.approx(10.0)


def test_open_markers_are_drawn_in_their_colour_not_in_the_background():
    """Lỗi đã gặp: ký hiệu "-open" của Plotly vẽ viền bằng marker.color; đặt màu nền trắng thì hình thoi biến mất."""
    from crisis_atlas.viz.audit_fig import KIND_STYLE, overview_fig
    from crisis_atlas.viz.colors import BG

    ev = pd.DataFrame({"kind": list(KIND_STYLE), "country": ["AAA"] * 3, "label": ["A", "B", "C"], "when": ["2000"] * 3,
                       "rise12_max": [50.0, 40.0, 10.0], "ratio_max": [1.5, 0.5, 1.2], "emp3_near": ["", "", ""]})
    fig = overview_fig(ev, {"AAA": "A"}, 30, 0.66, ["B"])
    for tr in fig.data:
        assert tr.marker.color != BG, tr.name


def test_reserve_moves_and_jump_counts_by_period():
    raw = pd.DataFrame({"date": pd.date_range("2000-01-01", periods=5, freq="MS"), "country": "AAA", "value": [100, 115, 100, 101, 89.0]})
    m = la.reserve_moves(raw)
    assert m.pct.iloc[1] == pytest.approx(15.0) and m.pct.iloc[2] == pytest.approx(-100 * 15 / 115)
    c = la.jump_counts(m, "AAA", 10, [("2000-01-01", "2000-03-01"), ("2000-04-01", "2000-05-01")])
    assert list(c.jumps) == [2, 1] and list(c.months) == [2, 2] and list(c.period) == ["2000–2000", "2000–2000"]


@needs_data
def test_real_events_match_the_saved_check_files():
    lab = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    fx = pd.read_csv(PROCESSED_DIR / "fx_reserves.csv", parse_dates=["date"])
    p = la.audit_panel(lab, fx)
    ok = p.dropna(subset=["fx_part", "res_part"])
    assert (ok.fx_part + ok.res_part - ok.ratio).abs().max() < 1e-9
    lv = pd.read_csv(CHECK, encoding="utf-8-sig", dtype=str).fillna("")
    le = pd.read_csv(ROOT / "reports" / "laeven_valencia_currency_check_emp.csv", encoding="utf-8-sig", dtype=str).fillna("")
    ev = la.audit_events(p, lv, le, settings()["labels"]["cross_check"]["lv_tolerance_years"])
    counts = ev.kind.value_counts()
    assert counts["cả hai"] == int((lv.emp3_near != "").sum()) and counts["chỉ L&V"] == int((lv.emp3_near == "").sum())
    assert counts["chỉ EMP"] == int((le.lv_start_near == "").sum())
    assert (ev[ev.kind == "chỉ L&V"].ratio_max < 1).all()  # đúng nghĩa "không chạm ngưỡng 3σ" trong cửa sổ


@needs_data
def test_case_document_numbers_match_the_data():
    doc = (ROOT / "docs" / "case_doi_chieu_nhan_LV.md").read_text(encoding="utf-8")
    cc = settings()["labels"]["cross_check"]
    lab = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    p = la.audit_panel(lab, pd.read_csv(PROCESSED_DIR / "fx_reserves.csv", parse_dates=["date"]))
    lv = pd.read_csv(CHECK, encoding="utf-8-sig", dtype=str).fillna("")
    le = pd.read_csv(ROOT / "reports" / "laeven_valencia_currency_check_emp.csv", encoding="utf-8-sig", dtype=str).fillna("")
    ev = la.audit_events(p, lv, le, cc["lv_tolerance_years"])
    ep = pd.read_csv(ROOT / "reports" / "emp_episode_list.csv", encoding="utf-8-sig")
    ep = ep[(ep.threshold == "3σ") & (ep.onset_month >= settings()["period"]["start"])]
    dep = cc["lv_depreciation_pct"]

    def vn(x, d=0):
        return f"{x:.{d}f}".replace(".", ",")

    lvonly, emponly = ev[ev.kind == "chỉ L&V"], ev[ev.kind == "chỉ EMP"]
    small, big = emponly[emponly.rise12_max < dep], emponly[emponly.rise12_max >= dep]
    assert f"{int((lv.emp3_near != '').sum())}/{len(lv)} khủng hoảng L&V" in doc and f"{int((le.lv_start_near != '').sum())}/{len(le)} đợt EMP 3σ" in doc
    assert f"(chỉ L&V, {len(lvonly)})" in doc and f"{vn(lvonly.rise12_max.min())}–{vn(lvonly.rise12_max.max())}% trong 12 tháng" in doc
    assert f"{vn(lvonly.ratio_max.min(), 2)}–{vn(lvonly.ratio_max.max(), 2)} ngưỡng 3σ" in doc
    assert f"dưới 30%, {len(small)})" in doc and f"tăng {vn(small.rise12_max.min())}–{vn(small.rise12_max.max())}%" in doc
    assert f"từ 30%, {len(big)})" in doc and f"tăng {vn(big.rise12_max.min())}–{vn(big.rise12_max.max())}%" in doc
    assert f"{len(la.reserve_driven(p, ep))}/{len(ep)})" in doc
    bra = ev[ev.label == "BRA 2015"].iloc[0]
    assert f"tăng {vn(bra.rise12_max)}% năm 2015, EMP cao nhất {vn(bra.ratio_max, 2)}" in doc
    thr = lab.groupby("country").thr_3s.first()
    assert f"Ấn Độ là {vn(thr['IND'], 3)}, của Indonesia {vn(thr['IDN'], 3)}" in doc
    raw = ROOT / "data" / "raw" / "imf_reserves_usd.csv"
    if raw.exists():  # mục 6: kiểm dự trữ Chile
        m = la.reserve_moves(pd.read_csv(raw, parse_dates=["date"]))
        c = m[m.country == "CHL"].set_index("date")
        aug, jul = c.loc["2007-08-01"], c.loc["2007-07-01"]
        assert f"đi từ {vn(jul.value / 1e9, 2)} xuống {vn(aug.value / 1e9, 2)} tỷ USD trong tháng 8/2007 ({vn(aug.pct, 1).replace('-', '−')}%)" in doc
        jp = settings()["labels"]["cross_check"]["reserve_jump_pct"]
        cnt = la.jump_counts(m, "CHL", jp, [("1995-01-01", "2005-12-01"), ("2006-01-01", "2024-12-01")])
        assert f"{cnt.jumps.iloc[0]}/{cnt.months.iloc[0]} tháng như vậy; 2006–2024 có {cnt.jumps.iloc[1]}/{cnt.months.iloc[1]}" in doc


@needs_data
def test_page_titles_state_the_finding_and_country_switch_works():
    at = AppTest.from_file(PAGE12, default_timeout=300).run()
    assert not at.exception and not at.warning
    heads = [s.value for s in at.subheader]
    assert heads[0].startswith("1 · ") and "khủng hoảng L&V không chạm ngưỡng 3σ" in heads[0]
    assert heads[1].startswith("2 · Brazil") and "L&V 2015" in heads[1]
    assert len(at.get("plotly_chart")) == 3  # tổng quan, chi tiết nước, kiểm dữ liệu dự trữ
    if (ROOT / "data" / "raw" / "imf_reserves_usd.csv").exists():  # mục 4 kiểm đúng đợt do dự trữ rõ nhất
        assert heads[3].startswith("4 · Kiểm dữ liệu Chile 2007-08") and "chuỗi thô của IMF" in heads[3]
    at.selectbox(key="audit_country").set_value("CHL").run()
    assert not at.exception and "do dự trữ" in at.subheader[1].value  # Chile 2007-08: khởi phát do dự trữ
