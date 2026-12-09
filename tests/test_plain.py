"""Giải thích chỉ số bằng lời thường (cải tiến sau mini user study): đủ cho mọi biểu đồ, có nhãn chiều, giống nhau ở hai giao diện."""

import pytest

from crisis_atlas.analysis.baseline import PANELS
from crisis_atlas.config import PROCESSED_DIR, ROOT
from crisis_atlas.viz import plain


def test_every_baseline_panel_and_replay_series_has_a_plain_entry_with_a_direction():
    for key in [p[0] for p in PANELS] + ["forces", "lift"]:
        name, meaning, direction = plain.INDICATORS[key]
        assert name and len(meaning) > 20 and direction in plain.TAG
    assert plain.titled("reserves_idx", "Dự trữ") == "Dự trữ · ↓ xấu"
    assert plain.titled("fx_idx", "Tỷ giá") == "Tỷ giá · ↑ xấu"


@pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")
def test_both_interfaces_show_the_same_guide_for_the_shared_indicators():
    from streamlit.testing.v1 import AppTest

    tables = {}
    for page in ("5_Blind_Replay.py", "6_Baseline_TimeSeries.py"):
        at = AppTest.from_file(str(ROOT / "app/pages" / page), default_timeout=300).run()
        assert not at.exception and len(at.expander) >= 1
        tables[page] = at.table[0].value
    a, b = tables.values()
    for row in ("Tỷ giá nội tệ/USD", "Dự trữ ngoại hối", "Ngoại lực theo 5 kênh"):
        assert (a.loc[row] == b.loc[row]).all(), row
