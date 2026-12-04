import json
import re

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from crisis_atlas.analysis import replay as rp
from crisis_atlas.analysis import study
from crisis_atlas.analysis.baseline import PANELS, baseline_view
from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz.baseline import baseline_fig

needs_data = pytest.mark.skipif(not (PROCESSED_DIR / "state_space_blind.csv").exists() or not (PROCESSED_DIR / "fx_reserves.csv").exists(),
                                reason="chưa dựng data/processed")

CASES = [("TUR", "2018-02"), ("THA", "2006-06"), ("ARG", "2015-06"), ("CHL", "2007-02"), ("BRA", "2023-12")]


@pytest.fixture(scope="module")
def rd():
    return rp.load_replay_data()


# ---- sơ đồ đối trọng 2 × 2 (không cần dữ liệu)

def test_design_is_a_balanced_latin_square():
    d = settings()["user_study"]["design"]
    assert sorted(d) == [f"P{i}" for i in range(1, 9)]
    cells = pd.Series([tuple(map(tuple, v)) for v in d.values()]).value_counts()
    assert len(cells) == 4 and (cells == 2).all()  # 4 ô, mỗi ô 2 người
    for p, parts in d.items():
        assert sorted(i for i, _ in parts) == ["A", "B"], p     # mỗi người dùng cả hai giao diện
        assert sorted(s for _, s in parts) == ["S1", "S2"], p   # và cả hai bộ ca, mỗi bộ đúng một lần
    first = [v[0][0] for v in d.values()]
    assert first.count("A") == 4 and first.count("B") == 4      # thứ tự giao diện cân bằng
    pairs = pd.Series([(i, s) for v in d.values() for i, s in v]).value_counts()
    assert len(pairs) == 4 and (pairs == 4).all()               # mỗi cặp giao diện–bộ ca xuất hiện 4 lần


def test_expected_set_matches_design():
    assert study.expected_set("P1", "atlas") == "S1" and study.expected_set("P1", "baseline") == "S2"
    assert study.expected_set("p5", "atlas") == "S2" and study.expected_set("P5", "baseline") == "S1"
    assert study.expected_set("P9", "atlas") is None


# ---- baseline: cùng thông tin, không lộ tương lai

@needs_data
@pytest.mark.parametrize("country,month", CASES)
def test_baseline_has_nothing_after_t_and_same_window_as_atlas(rd, country, month):
    i = rp.row_index(rd, country, month)
    t = pd.Timestamp(month + "-01")
    b, h = baseline_view(rd, i), rp.history(rd, i)
    assert b.date.max() == t
    assert b.date.tolist() == h.date.tolist()  # đúng cùng cửa sổ 60 tháng với CRISIS ATLAS
    for col in ("fx_idx", "reserves_idx", "emp_ratio"):  # đúng cùng số liệu với tab chuỗi thời gian của ATLAS
        assert b[col].tolist() == h[col].tolist()


@needs_data
def test_baseline_annual_variables_are_the_as_published_values_used_by_atlas(rd):
    i = rp.row_index(rd, "TUR", "2018-02")
    b = baseline_view(rd, i).set_index("date")
    src = rd.df[(rd.df.country == "TUR")].set_index("date")
    for col in ("st_ext_debt_to_reserves", "chinn_ito_kaopen", "credit_growth", "inflation", "current_account", "reserves_months_imports"):
        assert b[col].tolist() == src.loc[b.index, col].tolist()
    # biến năm chỉ đổi giá trị khi có số mới công bố: tối đa 6 giá trị khác nhau trong 60 tháng (5 năm + 1)
    assert b["inflation"].nunique() <= 6


def test_baseline_shows_only_raw_variables_not_atlas_products():
    cols = [p[0] for p in PANELS]
    forbidden = {"lift", "PC1", "PC2", "E_fed_rate", "E_usd_strength", "E_risk_aversion", "E_oil", "E_geopolitics"}
    assert not forbidden & set(cols)
    titles = " ".join(p[1] for p in PANELS).lower()
    assert "lift" not in titles and "bản đồ" not in titles and "tương tự" not in titles
    assert len(PANELS) == 15


def _text(fig) -> str:
    return json.dumps(fig.to_plotly_json(), default=str, ensure_ascii=False)


@needs_data
@pytest.mark.parametrize("country,month", CASES[:3])
def test_anonymized_baseline_does_not_leak_country_or_year(rd, country, month):
    i = rp.row_index(rd, country, month)
    txt = _text(baseline_fig(baseline_view(rd, i), True))
    assert not any(re.search(f'"{c}"', txt) for c in settings()["countries"])
    assert not any(v["name_vi"] in txt for v in settings()["countries"].values())
    assert not re.search(r"\b(19|20)\d\d-\d\d", txt)


@needs_data
def test_non_anonymized_baseline_dates_end_at_t(rd):
    i = rp.row_index(rd, "TUR", "2018-02")
    dates = set(re.findall(r"\b((?:19|20)\d\d-\d\d)\b", _text(baseline_fig(baseline_view(rd, i), False))))
    assert dates and max(dates) == "2018-02"


# ---- trang baseline

PAGE6 = str(ROOT / "app/pages/6_Baseline_TimeSeries.py")


@needs_data
def test_baseline_page_study_flow_uses_the_planned_set_and_logs_interface():
    if study.load_cases() is None:
        pytest.skip("chưa chạy scripts/select_cases.py")
    cases = study.load_cases()
    at = AppTest.from_file(PAGE6, default_timeout=300)
    at.session_state["study_mode"], at.session_state["participant"] = True, "P5"  # P5: giao diện B với bộ S1
    at.run()
    assert not at.exception
    assert list(at.selectbox(key="rp_case").options) == list(cases[cases["set"] == "S1"]["case"])
    case_id = at.selectbox(key="rp_case").options[0]
    key = f"baseline|{cases[cases['case'] == case_id].iloc[0].country}|{cases[cases['case'] == case_id].iloc[0].month}"
    at.radio(key=f"mark_{key}").set_value("Bất ổn").run()
    at.button(key=f"open_{key}").click().run()
    assert not at.exception
    log = at.session_state["replay_log"]
    assert len(log) == 1 and log[0]["interface"] == "baseline" and log[0]["participant"] == "P5" and log[0]["case"] == case_id
    # nhật ký ở chế độ nghiên cứu không hiện đáp án trên màn hình
    assert "truth_unstable" not in at.dataframe[-1].value.columns


@needs_data
def test_atlas_page_uses_the_other_set_for_the_same_participant():
    if study.load_cases() is None:
        pytest.skip("chưa chạy scripts/select_cases.py")
    cases = study.load_cases()
    at = AppTest.from_file(str(ROOT / "app/pages/5_Blind_Replay.py"), default_timeout=300)
    at.session_state["study_mode"], at.session_state["participant"] = True, "P5"  # P5: ATLAS với bộ S2
    at.run()
    assert list(at.selectbox(key="rp_case").options) == list(cases[cases["set"] == "S2"]["case"])
