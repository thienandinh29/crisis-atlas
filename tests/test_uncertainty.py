"""Hạng mục 5: forest plot từ ablation_bootstrap.csv và Lift kèm khoảng qua k."""

import numpy as np
import pandas as pd
import pytest

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz.dist_fig import FOREST_PAIRS, forest_fig, forest_rows, lift_over_k_fig

needs_boot = pytest.mark.skipif(not (ROOT / "reports" / "ablation_bootstrap.csv").exists(), reason="chưa chạy build_analysis.py")
needs_ss = pytest.mark.skipif(not (PROCESSED_DIR / "state_space_blind.csv").exists(), reason="chưa dựng data/processed")


@needs_boot
def test_forest_rows_cover_every_pair_mode_and_cluster_and_match_the_csv():
    boot = pd.read_csv(ROOT / "reports" / "ablation_bootstrap.csv")
    rule = settings()["lift"]["wave_rule"]
    fr = forest_rows(boot, rule, "3s")
    assert len(fr) == len(FOREST_PAIRS) * 2 * 2  # 3 cặp × 2 chế độ × 2 kiểu cụm
    assert fr.row.is_unique
    src = boot[(boot.rule == rule) & (boot.label == "3s") & (~boot.strict)].set_index(["pair", "mode", "cluster"])
    for _, r in fr.iterrows():  # đúng từng con số trong file, không tính lại
        s = src.loc[(r.pair, r["mode"], r.cluster)]
        assert (r.diff_point, r.ci_lo, r.ci_hi) == (s.diff_point, s.ci_lo, s.ci_hi)
        assert bool(r.excludes_zero) == bool((s.ci_lo > 0) or (s.ci_hi < 0))
        assert r.status in ("chứa 0", "không chứa 0", "sát 0") and (r.status == "chứa 0") == (not r.excludes_zero)
        if r.status == "sát 0":
            assert min(abs(s.ci_lo), abs(s.ci_hi)) < 0.01


@needs_boot
def test_forest_figure_marks_zero_and_colours_intervals_by_whether_they_contain_it():
    boot = pd.read_csv(ROOT / "reports" / "ablation_bootstrap.csv")
    fr = forest_rows(boot, settings()["lift"]["wave_rule"], "3s")
    fig = forest_fig(fr)
    assert any(s.x0 == 0 and s.line.width >= 2 for s in fig.layout.shapes)  # vạch 0 nổi bật
    assert sum(len(t.y) for t in fig.data) == len(fr)
    texts = [a.text for a in fig.layout.annotations]
    assert all(any(f"{v:+.2f}" in t for t in texts) for v in fr.ci_lo)  # khoảng được ghi trực tiếp


def test_lift_over_k_hides_months_without_enough_neighbours():
    d = pd.DataFrame({"date": pd.date_range("2010-01-01", periods=6, freq="MS"), "country": "AAA",
                      "lift": [1.0, 1.2, 0.8, 1.5, 0.9, 1.1], "lift_lo": [0.8, 1.0, 0.6, 1.2, 0.7, 0.9],
                      "lift_hi": [1.2, 1.4, 1.0, 1.8, 1.1, 1.3], "n_cand": [50, 50, 4, 50, 3, 50]})
    fig = lift_over_k_fig(d, d.date.iloc[3], 10)
    line = next(t for t in fig.data if t.name == "Lift (k = 20)")
    y = np.asarray(line.y, dtype=float)
    assert np.isnan(y[[2, 4]]).all() and not np.isnan(y[[0, 1, 3, 5]]).any()  # tháng thiếu láng giềng bị ẩn
    marker = next(t for t in fig.data if t.name == "tháng đang xem")
    assert marker.error_y.array[0] == pytest.approx(1.8 - 1.5) and marker.error_y.arrayminus[0] == pytest.approx(1.5 - 1.2)


@needs_ss
def test_module3_page_shows_pca_numbers_below_the_map_and_the_lift_chart():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/pages/3_Economic_State_Space.py"), default_timeout=300)
    at.session_state["country"], at.session_state["time_range"] = "TUR", ("2017-01", "2018-12")
    at.run()
    assert not at.exception
    assert any("trustworthiness" in c.value for c in at.caption)
    assert any("Lift của" in m.value for m in at.markdown)
