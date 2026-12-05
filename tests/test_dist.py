"""Hạng mục 4: phân phối EMP và Lift từng dòng."""

import pandas as pd
import pytest

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings

needs_rows = pytest.mark.skipif(not (PROCESSED_DIR / "lift_rows.csv").exists(), reason="chưa chạy build_analysis.py")
needs_labels = pytest.mark.skipif(not (PROCESSED_DIR / "labels.csv").exists(), reason="chưa dựng data/processed")


@needs_rows
def test_row_level_lift_reproduces_the_ablation_summary():
    """Lift từng dòng là cùng con số ablation đã dùng: trung bình pre − normal phải khớp reports/ablation_summary.csv."""
    rows = pd.read_csv(PROCESSED_DIR / "lift_rows.csv")
    summ = pd.read_csv(ROOT / "reports" / "ablation_summary.csv")
    rule = settings()["lift"]["wave_rule"]
    for (mode, space), g in rows.groupby(["mode", "space"]):
        m = g.groupby("phase").lift.mean()
        s = summ[(summ["mode"] == mode) & (summ.space == space) & (summ.label == "3s") & (~summ.strict) & (summ.rule == rule)]
        assert len(s) == 1
        assert m["pre"] == pytest.approx(s.lift_pre.iloc[0], abs=1e-3)
        assert m["normal"] == pytest.approx(s.lift_normal.iloc[0], abs=1e-3)
        assert (g.phase == "pre").sum() == s.n_pre.iloc[0] and (g.phase == "normal").sum() == s.n_normal.iloc[0]


@needs_labels
def test_emp_small_multiples_share_axes_and_mark_thresholds():
    from crisis_atlas.viz.dist_fig import emp_small_multiples

    cfg = settings()
    countries = list(cfg["countries"])
    lab = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    lab = lab[lab.country.isin(countries)]
    params = pd.read_csv(ROOT / "reports" / "emp_params.csv")
    fig = emp_small_multiples(lab, params, pd.Series(dtype=int), {c: c for c in countries}, countries,
                              cfg["period"]["calibration_end"])
    bars = [t for t in fig.data if t.type == "bar"]
    assert len(bars) == 2 * len(countries)  # hiệu chỉnh + sau đó, mỗi nước
    assert len({tuple(t.x) for t in bars}) == 1  # cùng cột cho mọi nước
    assert sum(int(sum(t.y)) for t in bars) == len(lab)  # mọi tháng đều được đếm (giá trị ngoài dồn vào mép)
    assert fig.layout.barmode == "stack" and fig.layout.yaxis.range[0] == 0
    assert not any(a.text == "new text" for a in fig.layout.annotations)
