"""US1 (giám đốc rủi ro): Module 1 và 2 ở chế độ Blind Replay không dùng tương lai; danh sách theo dõi; kịch bản theo vai ở trang 11."""

import json

import pandas as pd
import pytest

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings

pytestmark = pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")
NOW = pd.Timestamp("2018-02-01")


def test_frozen_exposure_and_watchlist_ignore_every_month_after_now():
    from crisis_atlas.viz import data

    panel = data.load_panel()
    shaken = panel.copy()
    future = shaken["date"] > NOW
    for c in [c for c in shaken.columns if c.startswith("E_")]:
        shaken.loc[future, c] = shaken.loc[future, c] * 50 + 7  # đổi hẳn tương lai
    names = data.country_names()
    chs = list(settings()["transmission_channels"])
    a = {ch: data.exposure_matrix(panel, ch, as_of=NOW, frozen=True)[0] for ch in chs}
    b = {ch: data.exposure_matrix(shaken, ch, as_of=NOW, frozen=True)[0] for ch in chs}
    for ch in chs:
        assert a[ch].columns.max() <= NOW
        pd.testing.assert_frame_equal(a[ch], b[ch])
    pd.testing.assert_frame_equal(data.vulnerability_table(a, NOW, names), data.vulnerability_table(b, NOW, names))


def test_frozen_spectrum_uses_calibration_stats_and_stops_at_now():
    from crisis_atlas.viz import data

    spec = data.load_spectrum()
    s = data.spectrum_as_of(spec, NOW)
    assert s["date"].max() == NOW
    calib = spec[spec["date"] <= data.calibration_end()]
    expect = (s["raw_fed"] - calib["raw_fed"].mean()) / calib["raw_fed"].std()
    assert (s["z_fed"] - expect).abs().max() < 1e-12


def test_historical_mode_is_unchanged():
    from crisis_atlas.viz import data

    panel = data.load_panel()
    z, raw, _ = data.exposure_matrix(panel, "fed_rate")
    expect = (raw - raw.stack().mean()) / raw.stack().std()
    pd.testing.assert_frame_equal(z, expect)


def _x_max(at) -> pd.Timestamp:
    xs = []
    for el in at.get("plotly_chart"):
        for tr in json.loads(el.proto.spec)["data"]:
            xs += [x for x in (tr.get("x") or []) if isinstance(x, str) and x[:2] in ("19", "20")]
    return pd.to_datetime(xs).max()


@pytest.mark.parametrize("page", ["1_Global_Force_Spectrum.py", "2_Exposure_Matrix.py"])
def test_blind_mode_pages_show_nothing_after_the_month_you_stand_on(page):
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/pages" / page), default_timeout=300)
    at.session_state["mode"], at.session_state["time_range"] = "blind", ("2016-03", "2018-02")
    at.run()
    assert not at.exception
    assert any("đang đứng ở tháng 2018-02" in i.value for i in at.info)
    assert _x_max(at) <= NOW

    hist = AppTest.from_file(str(ROOT / "app/pages" / page), default_timeout=300)
    hist.session_state["time_range"] = ("2016-03", "2018-02")
    hist.run()
    assert _x_max(hist) > NOW  # chế độ Historical vẫn vẽ toàn bộ lịch sử


def test_us1_scenarios_match_the_fed_story():
    """2018 (câu chuyện chính) và 2022 (đối chiếu): con số trên trang 11 khớp dữ liệu, kể cả chỗ danh sách bỏ sót."""
    from crisis_atlas.analysis.role_scenarios import us1_scenario

    assert settings()["us1_watch"]["scenario_months"] == ["2018-02", "2022-03"]
    s18 = us1_scenario("2018-02")
    assert set(s18["hit3"]) == {"TUR", "ARG"} and s18["hit2"] == ["ZAF"] and set(s18["quiet"]) == {"KOR", "CHL"}
    assert s18["missed3"] == []
    s22 = us1_scenario("2022-03")
    assert s22["hit3"] == [] and s22["missed3"] == [("CHL", "2022-06")]
    assert len(s18["table"]) == settings()["us1_watch"]["list_size"]


def test_page11_shows_the_us1_role_scenario():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/pages/11_Đáp_ứng_User_Stories.py"), default_timeout=300).run()
    assert not at.exception
    assert any(m.value.startswith("#### Đứng ở vai giám đốc rủi ro") for m in at.markdown)
    assert sum("Chạy thật: đứng ở" in m.value for m in at.markdown) == 4  # 2 tháng × 2 vai (US1, US2)
