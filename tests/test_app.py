"""Chạy các trang Streamlit không cần trình duyệt (streamlit.testing): kiểm tra không lỗi và trạng thái dùng chung."""

import pytest
from streamlit.testing.v1 import AppTest

from crisis_atlas.config import PROCESSED_DIR, ROOT

pytestmark = pytest.mark.skipif(not (PROCESSED_DIR / "force_spectrum.csv").exists(), reason="chưa dựng data/processed")

PAGE1 = str(ROOT / "app/pages/1_Global_Force_Spectrum.py")
PAGE2 = str(ROOT / "app/pages/2_Exposure_Matrix.py")
PAGE3 = str(ROOT / "app/pages/3_Economic_State_Space.py")
PAGE4 = str(ROOT / "app/pages/4_Crisis_Fingerprint.py")
PAGE5 = str(ROOT / "app/pages/5_Blind_Replay.py")
PAGE6 = str(ROOT / "app/pages/6_Baseline_TimeSeries.py")
PAGE7 = str(ROOT / "app/pages/7_Before_After.py")
PAGE8 = str(ROOT / "app/pages/8_Dữ_liệu_và_dữ_liệu_thiếu.py")
PAGE9 = str(ROOT / "app/pages/9_Phân_phối_và_bất_định.py")
PAGE10 = str(ROOT / "app/pages/10_User_Stories_và_wireframe.py")
PAGE11 = str(ROOT / "app/pages/11_Đáp_ứng_User_Stories.py")
PAGE12 = str(ROOT / "app/pages/12_Đối_chiếu_nhãn.py")
PAGES = [str(ROOT / "app/Home.py"), PAGE1, PAGE2, PAGE3, PAGE4, PAGE5, PAGE6, PAGE7, PAGE8, PAGE9, PAGE10, PAGE11, PAGE12]


@pytest.mark.parametrize("page", [p for p in PAGES if "Crisis_Fingerprint" not in p])  # trang 4 cố ý cảnh báo ở 3σ
def test_page_runs_without_exception_or_warning(page):
    at = AppTest.from_file(page, default_timeout=300).run()
    assert not at.exception
    assert not at.warning  # ví dụ cảnh báo "widget có giá trị mặc định nhưng cũng đặt qua session_state"


def test_time_range_sliders_update_shared_state_and_page1_metric():
    at = AppTest.from_file(PAGE1, default_timeout=120).run()
    full = [m.value for m in at.metric]
    at.sidebar.select_slider[0].set_value("2008-01").run()
    at.sidebar.select_slider[1].set_value("2009-06").run()
    assert at.session_state["time_range"] == ("2008-01", "2009-06")
    assert int(next(m.value for m in at.metric)) < int(full[0])  # ít đợt khởi phát hơn toàn giai đoạn
    assert not at.exception and not at.warning


def test_start_after_end_is_swapped():
    at = AppTest.from_file(PAGE1, default_timeout=120).run()
    at.sidebar.select_slider[1].set_value("2000-01").run()
    at.sidebar.select_slider[0].set_value("2010-01").run()
    assert at.session_state["time_range"] == ("2000-01", "2010-01")


def test_page2_reads_shared_state_and_has_one_tab_per_channel():
    at = AppTest.from_file(PAGE2, default_timeout=120)
    at.session_state["time_range"] = ("2013-04", "2014-03")
    at.session_state["country"] = "IND"
    at.run()
    assert len(at.tabs) == 5
    assert at.sidebar.selectbox[0].value == "IND"
    assert any("2013-04" in s.value for s in at.subheader)


def test_page3_layers_modes_and_click_state():
    at = AppTest.from_file(PAGE3, default_timeout=300)
    at.session_state["country"], at.session_state["time_range"] = "TUR", ("2017-01", "2018-12")
    at.run()
    for layer in ("density", "lift", "phase"):
        at.radio(key="m3_layer").set_value(layer).run()
        assert not at.exception and not at.warning
    at.session_state["mode"] = "blind"
    at.run()
    assert not at.exception
    assert any("PC1+PC2" in c.value for c in at.caption)  # nói rõ phần phương sai giữ lại


def test_page4_metrics_and_threshold_switch():
    at = AppTest.from_file(PAGE4, default_timeout=300).run()
    assert not at.exception and at.warning  # cảnh báo các làn sóng chỉ có 1-2 đợt ở 3σ
    at.selectbox(key="m4_metric").set_value("PC1").run()
    at.radio(key="m4_k").set_value("2σ (độ nhạy)").run()
    assert not at.exception


def test_page5_answer_and_reveal_flow():
    at = AppTest.from_file(PAGE5, default_timeout=300)
    at.session_state["replay_country"], at.session_state["replay_month"] = "TUR", "2018-02"
    at.run()
    assert not at.exception and not at.warning
    assert not any("2018-08" in str(m.value) for m in at.markdown)  # chưa lộ khởi phát
    assert at.button(key="open_atlas|TUR|2018-02").disabled  # phải chọn Bất ổn/Ổn trước
    at.radio(key="mark_atlas|TUR|2018-02").set_value("Ổn").run()
    at.button(key="open_atlas|TUR|2018-02").click().run()
    assert not at.exception
    log = at.session_state["replay_log"]
    assert len(log) == 1 and log[0]["truth_unstable"] is True and log[0]["correct"] is False and log[0]["kind"] == "bỏ sót"
    assert any("2018-08" in e.value for e in at.error)  # sau khi mở mới thấy khởi phát


def test_page5_study_mode_hides_country_and_year():
    if not (ROOT / "user_study" / "cases.csv").exists():
        pytest.skip("chưa chạy scripts/select_cases.py")
    at = AppTest.from_file(PAGE5, default_timeout=300)
    at.session_state["study_mode"], at.session_state["participant"] = True, "P1"  # từ 2026-12-08 phải có mã mới hiện ca
    at.run()
    assert not at.exception
    text = " ".join(str(x.value) for x in [*at.subheader, *at.markdown, *at.caption])
    import re

    assert not re.search(r"\b(19|20)\d\d-\d\d\b", text)
    assert "tên nước và năm được ẩn" in text
