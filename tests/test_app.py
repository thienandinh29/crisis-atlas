"""Chạy các trang Streamlit không cần trình duyệt (streamlit.testing): kiểm tra không lỗi và trạng thái dùng chung."""

import pytest
from streamlit.testing.v1 import AppTest

from crisis_atlas.config import PROCESSED_DIR, ROOT

pytestmark = pytest.mark.skipif(not (PROCESSED_DIR / "force_spectrum.csv").exists(), reason="chưa dựng data/processed")

PAGE1 = str(ROOT / "app/pages/1_Global_Force_Spectrum.py")
PAGE2 = str(ROOT / "app/pages/2_Exposure_Matrix.py")
PAGES = [str(ROOT / "app/Home.py"), PAGE1, PAGE2]


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_without_exception_or_warning(page):
    at = AppTest.from_file(page, default_timeout=120).run()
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
