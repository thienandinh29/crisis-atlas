"""Hạng mục 2: các cặp trước/sau và nhãn trực tiếp."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz import beforeafter as ba
from crisis_atlas.viz.labels import end_labels, spread

needs_data = pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")


def test_at_least_four_pairs_each_with_title_error_and_principle():
    assert len(ba.PAIRS) >= 4
    for p in ba.PAIRS.values():
        assert p["title"] and p["error"] and p["principle"]


def test_decision_table_rows_have_three_non_empty_fields_and_no_stale_colour_names():
    for row in ba.DECISIONS:
        assert len(row) == 3 and all(row)
    assert not any("đỏ = áp lực cao" in " ".join(r) for r in ba.DECISIONS)


def test_spread_keeps_order_and_minimum_gap():
    ys = [1.0, 1.01, 1.02, 5.0]
    out = spread(ys, 0.5)
    assert np.all(np.diff(sorted(out)) >= 0.5 - 1e-9)
    assert np.argsort(out).tolist() == np.argsort(ys).tolist()


def test_end_labels_skip_missing_values():
    fig = end_labels(go.Figure(), [("a", 1.0, "#000000"), ("b", float("nan"), "#000000")], x=0, y_span=1)
    assert [a.text for a in fig.layout.annotations] == ["a"]


@needs_data
def test_monthly_spectrum_uses_the_panel_monthly_changes_and_keeps_vix_and_gpr():
    spec = pd.read_csv(PROCESSED_DIR / "force_spectrum.csv", parse_dates=["date"])
    panel = pd.read_csv(PROCESSED_DIR / "panel.csv", parse_dates=["date"])
    panel = panel[panel.country.isin(settings()["countries"])]
    m = ba.monthly_spectrum(spec, panel)
    one = panel[panel.country == panel.country.iloc[0]].set_index("date")["d_fed_funds"]
    assert np.allclose(m.set_index("date")["raw_fed"], one.reindex(m.date).to_numpy())
    assert np.allclose(m["raw_vix"], spec["raw_vix"]) and np.allclose(m["raw_gpr"], spec["raw_gpr"])
    assert not np.allclose(m["raw_fed"], spec["raw_fed"])  # 12 tháng ≠ theo tháng


@needs_data
def test_fingerprint_direct_labels_replace_the_legend():
    from crisis_atlas.analysis import fingerprint as fp
    from crisis_atlas.viz.fingerprint import fingerprint_fig

    ep = pd.read_csv(ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end"])
    ep = ep[(ep.k == 3.0) & ep.country.isin(settings()["countries"])]
    win = fp.event_windows(fp.build_metric_frame(), ep, k=3.0)
    waves = list(settings()["waves"]) + ["none"]
    after = fingerprint_fig(win, "channels", waves, "z", direct_labels=True)
    before = fingerprint_fig(win, "channels", waves, "z", direct_labels=False)
    texts = {a.text for a in after.layout.annotations}
    assert {"Fed", "USD", "VIX", "Dầu", "GPR"} <= texts
    assert after.layout.showlegend is False
    assert any(t.showlegend for t in before.data)
