"""US2 (chuyên viên): Module 3 ở chế độ Blind Replay không lộ tương lai; giai đoạn tương tự có kết cục chi tiết; ghi chú bằng chứng;
kịch bản theo vai ở trang 11."""

import re

import numpy as np
import pandas as pd
import pytest

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings

pytestmark = pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")
NOW = pd.Timestamp("2018-02-01")


@pytest.fixture(scope="module")
def rd():
    from crisis_atlas.analysis import replay as rp

    return rp.load_replay_data()


def test_state_space_as_of_drops_future_and_hides_unknown_phases():
    from crisis_atlas.viz import data

    ss = data.state_space_as_of(data.load_state_space("blind", False), NOW)
    assert ss["date"].max() == NOW
    h = settings()["labels"]["pre_crisis_horizon_months"]
    recent = ss["date"] > NOW - pd.DateOffset(months=h)
    assert (ss.loc[recent, "phase_3s"] == "unknown").all()
    assert (ss.loc[~recent, "phase_3s"] != "unknown").all()


def test_module3_blind_mode_does_not_reveal_the_current_phase():
    """Trước khi sửa, ô thông tin ghi "Pha: Tiền khủng hoảng" cho Thổ Nhĩ Kỳ 2018-02, tức lộ khủng hoảng 8/2018."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/pages/3_Economic_State_Space.py"), default_timeout=300)
    at.session_state["mode"], at.session_state["country"] = "blind", "TUR"
    at.session_state["time_range"], at.session_state["map_month"] = ("2016-01", "2018-02"), "2018-02"
    at.run()
    assert not at.exception
    box = next(m.value for m in at.markdown if m.value.startswith("**Thổ Nhĩ Kỳ · 2018-02**"))
    assert "Chưa biết kết quả" in box and "Tiền khủng hoảng" not in box
    assert any("đang đứng ở tháng 2018-02" in i.value for i in at.info)


def test_analog_outcomes_are_consistent_and_known_at_t(rd):
    from crisis_atlas.analysis import replay as rp

    for c in ("ARG", "TUR", "KOR"):
        an = rp.analog_table(rd, rp.row_index(rd, c, "2018-02"))
        yes = an["outcome"] == "có"
        assert an.loc[yes, "months_to_onset"].between(1, 12).all()
        assert an.loc[~yes, "months_to_onset"].isna().all()
        assert (an.loc[yes, "peak_emp_ratio"] >= 1).all()  # khởi phát 3σ = EMP vượt ngưỡng
        assert (an["date"] + pd.DateOffset(months=12) <= NOW).all()


def test_evidence_note_mentions_no_month_after_t(rd):
    from crisis_atlas.analysis import replay as rp
    from crisis_atlas.viz import data

    note = rp.evidence_note(rd, rp.row_index(rd, "ARG", "2018-02"), data.country_names())
    months = [pd.Timestamp(m + "-01") for m in re.findall(r"\b(?:19|20)\d\d-\d\d\b", note)]
    assert months and max(months) <= NOW
    assert "5.15" in note and "2/5" in note and "không phải xác suất" in note


def test_us2_scenarios_match_the_data(rd):
    from crisis_atlas.analysis.role_scenarios import us2_scenario

    s18 = us2_scenario("2018-02", rd)
    assert s18["hit"] == ["ARG"] and s18["missed"] == ["TUR"] and s18["false_alarm"] == []
    assert set(s18["quiet"]) == {"KOR", "CHL", "ZAF"}
    s22 = us2_scenario("2022-03", rd)
    assert s22["hit"] == s22["missed"] == s22["false_alarm"] == [] and len(s22["quiet"]) == 5
    assert np.isclose(s18["pi"], 0.0874, atol=1e-3)


def test_page11_shows_both_roles_and_page5_offers_the_note_only_in_free_mode():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/pages/11_Đáp_ứng_User_Stories.py"), default_timeout=300).run()
    assert not at.exception
    roles = [m.value for m in at.markdown if m.value.startswith("#### Đứng ở vai")]
    assert len(roles) == 2 and "chuyên viên" in roles[1]

    p5 = str(ROOT / "app/pages/5_Blind_Replay.py")
    free = AppTest.from_file(p5, default_timeout=300)
    free.session_state["replay_country"], free.session_state["replay_month"] = "ARG", "2018-02"
    free.run()
    assert not free.exception and len(free.get("download_button")) == 1
    study = AppTest.from_file(p5, default_timeout=300)
    study.session_state["study_mode"], study.session_state["participant"] = True, "P1"
    study.run()
    assert not study.exception and not study.get("download_button")
