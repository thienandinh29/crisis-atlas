import numpy as np
import pandas as pd
import pytest

from crisis_atlas.config import PROCESSED_DIR, RAW_DIR, settings
from crisis_atlas.features.panel import annual_to_monthly

MONTHS = pd.date_range("1999-01-01", "2004-12-01", freq="MS")


def annual(country="AAA", **years):
    return pd.DataFrame({"country": country, "year": [int(y[1:]) for y in years], "value": list(years.values())})


def test_annual_value_appears_only_after_publication_lag():
    # năm 2000 kết thúc 12/2000; lag 12 => dùng được từ 12/2001
    m = annual_to_monthly(annual(y2000=5.0), MONTHS, lag_months=12)["AAA"]
    assert m.loc["2001-11-01"] != 5.0 and np.isnan(m.loc["2001-11-01"])
    assert m.loc["2001-12-01"] == 5.0
    assert m.loc[:"2001-11-01"].isna().all()  # không nội suy ngược


def test_annual_uses_latest_published_year():
    m = annual_to_monthly(annual(y2000=1.0, y2001=2.0), MONTHS, lag_months=12)["AAA"]
    assert m.loc["2001-12-01"] == 1.0 and m.loc["2002-11-01"] == 1.0
    assert m.loc["2002-12-01"] == 2.0 and m.loc["2004-12-01"] == 2.0


def test_longer_lag_delays_availability():
    m = annual_to_monthly(annual(y2000=7.0), MONTHS, lag_months=18)["AAA"]
    assert np.isnan(m.loc["2002-05-01"]) and m.loc["2002-06-01"] == 7.0


# --- các kiểm tra dưới đây cần dữ liệu đã tải và đã dựng (uv run python scripts/build_panel.py)

needs_data = pytest.mark.skipif(
    not (PROCESSED_DIR / "panel.csv").exists() or not (PROCESSED_DIR / "labels.csv").exists(),
    reason="chưa dựng data/processed",
)


@needs_data
def test_panel_complete_for_core_countries():
    p = pd.read_csv(PROCESSED_DIR / "panel.csv", parse_dates=["date"])
    core = p[p.country.isin(settings()["countries"])]
    assert len(core) == 12 * 360
    numeric = core.drop(columns=["date", "country", "st_debt_src"])
    assert numeric.isna().sum().sum() == 0
    assert core.groupby("country").date.min().eq(pd.Timestamp("1995-01-01")).all()


@needs_data
def test_effective_forces_follow_transmission_matrix():
    p = pd.read_csv(PROCESSED_DIR / "panel.csv").dropna(subset=["E_fed_rate", "E_oil", "E_geopolitics", "E_risk_aversion"])
    assert np.allclose(p.E_fed_rate, p.d_fed_funds * p.st_ext_debt_to_reserves)
    assert np.allclose(p.E_oil, p.dlog_brent * p.net_fuel_imports_signed)
    assert np.allclose(p.E_risk_aversion, p.vix * p.chinn_ito_kaopen)
    assert np.allclose(p.E_geopolitics, p.gpr_country)  # không nhân


@needs_data
def test_labels_cover_panel_and_censor_last_year():
    lab = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    assert lab.groupby("country").size().eq(360).all()
    last12 = lab[lab.date > pd.Timestamp("2023-12-01")]
    assert last12.y12_3s.isna().all() and lab[lab.date <= pd.Timestamp("2023-12-01")].y12_3s.notna().all()
    # nhãn không phụ thuộc cột của bảng đặc trưng: 3σ luôn là tập con của 2σ về tháng vượt ngưỡng
    assert (lab.exceed_3s <= lab.exceed_2s).all()


@needs_data
def test_enough_episodes_at_main_threshold():
    ep = pd.read_csv(RAW_DIR.parents[1] / "reports" / "emp_episodes.csv")
    e = ep[(ep.k == 3.0) & (~ep.pre_window) & (ep.country != "VNM")]
    assert len(e) >= 15  # ngưỡng cảnh báo của đề xuất (cổng 2)


@needs_data
def test_st_debt_uses_wdi_when_available_and_bis_otherwise():
    p = pd.read_csv(PROCESSED_DIR / "panel.csv", parse_dates=["date"])
    late = p[p.date == pd.Timestamp("2015-06-01")].set_index("country")
    for c in ("KOR", "MYS", "CHL"):  # WDI không có nợ ngắn hạn
        assert late.loc[c, "st_debt_src"] == "BIS"
    for c in ("THA", "BRA", "MEX", "ARG", "TUR", "ZAF", "IDN", "PHL", "IND"):
        assert late.loc[c, "st_debt_src"] == "WDI"
        assert late.loc[c, "st_ext_debt_to_reserves"] != late.loc[c, "st_ext_debt_to_reserves_bis"]
    for c in ("KOR", "MYS", "CHL"):  # cột chỉ-BIS trùng cột chính ở 3 nước này
        assert late.loc[c, "st_ext_debt_to_reserves"] == late.loc[c, "st_ext_debt_to_reserves_bis"]


@needs_data
def test_chinn_ito_openness_is_zero_to_one():
    """Dùng ka_open (0–1), không phải kaopen chuẩn hóa: VIX × mức mở cửa không được đổi dấu theo nước."""
    p = pd.read_csv(PROCESSED_DIR / "panel.csv").dropna(subset=["chinn_ito_kaopen"])
    assert p.chinn_ito_kaopen.between(0, 1).all()
    assert (p.E_risk_aversion.dropna() >= 0).all()  # VIX > 0 và mở cửa >= 0 nên áp lực VIX không âm
