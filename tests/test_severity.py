"""Module 4, chế độ "Nặng vs chỉ vượt 2σ": hai nhóm không chung đợt, đúng quy tắc chồng thời gian, hình và trang chạy được."""

import pandas as pd
import pytest

from crisis_atlas.analysis import fingerprint as fp
from crisis_atlas.config import PROCESSED_DIR, ROOT

T = pd.Timestamp


def _ep(country, k, onset, end, wave="1997"):
    return dict(country=country, k=k, onset=T(onset), end=T(end), wave=wave, pre_window=False)


def test_mild_episodes_drop_2s_episodes_that_overlap_a_3s_episode_of_the_same_country():
    eps = pd.DataFrame([
        _ep("THA", 3.0, "1997-07", "1998-06"),
        _ep("THA", 2.0, "1997-06", "1998-06"),   # chồng với đợt 3σ cùng nước -> nặng, không phải nhẹ
        _ep("THA", 2.0, "1999-01", "1999-03"),   # sau đợt 3σ, không chồng -> nhẹ
        _ep("PHL", 2.0, "1997-07", "1997-09"),   # cùng thời gian nhưng khác nước -> nhẹ
        _ep("IND", 2.0, "1998-07", "1998-08"),   # chỉ cách đợt 3σ của IND 1 tháng
        _ep("IND", 3.0, "1998-09", "1998-12"),
    ])
    assert sorted(fp.mild_episodes(eps, tolerance=0).country) == ["IND", "PHL", "THA"]
    assert sorted(fp.mild_episodes(eps, tolerance=1).country) == ["PHL", "THA"]  # nới 1 tháng thì IND thành chồng


def test_mild_ignores_pre_window_episodes():
    eps = pd.DataFrame([{**_ep("MEX", 2.0, "1994-12", "1995-03"), "pre_window": True}])
    assert fp.mild_episodes(eps, tolerance=0).empty


needs_data = pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")


@needs_data
def test_real_groups_are_disjoint_and_cover_every_3s_episode():
    from crisis_atlas.viz import data

    ep = pd.read_csv(ROOT / "reports/emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
    ep = ep[ep.country.isin(data.core_countries())]
    win = fp.severity_windows(fp.build_metric_frame(), ep)
    heavy = set(win[win.severity == "nang"].episode)
    mild = set(win[win.severity == "nhe"].episode)
    assert len(heavy) == int(((ep.k == 3.0) & ~ep.pre_window).sum())
    # một đợt nhẹ không nằm trong khoảng của đợt nặng nào cùng nước
    e3 = ep[(ep.k == 3.0) & ~ep.pre_window]
    for e in fp.mild_episodes(ep).itertuples():
        same = e3[e3.country == e.country]
        assert not ((same.onset <= e.end) & (e.onset <= same.end)).any(), e
    assert mild and not ({m.split()[0] for m in mild} - set(data.core_countries()))
    assert win["pressure"].notna().any()


@needs_data
def test_severity_fig_has_two_medians_with_distinct_dash_and_counts_in_titles():
    from crisis_atlas.config import settings
    from crisis_atlas.viz import data
    from crisis_atlas.viz.fingerprint import severity_fig

    ep = pd.read_csv(ROOT / "reports/emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
    ep = ep[ep.country.isin(data.core_countries())]
    win = fp.severity_windows(fp.build_metric_frame(), ep)
    waves = list(settings()["waves"]) + ["none"]
    fig = severity_fig(win, "pressure", waves, "z")
    medians = [t for t in fig.data if t.name in fp.SEVERITY_LABELS.values()]
    assert {t.line.dash for t in medians} == {"solid", "dash"}  # phân biệt được khi in trắng đen
    titles = [a.text for a in fig.layout.annotations if a.text.startswith(("Làn sóng", "Ngoài"))]
    assert len(titles) == len(waves) and all("nặng" in t and "chỉ 2σ" in t for t in titles)
    assert len(severity_fig(win, "PC1", waves, "PC1", show_episodes=True).data) > len(medians)


@needs_data
def test_page4_comparison_mode_runs():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/pages/4_Crisis_Fingerprint.py"), default_timeout=300).run()
    at.radio(key="m4_k").set_value("Nặng vs chỉ vượt 2σ (so sánh)").run()
    assert not at.exception and not at.warning
    at.selectbox(key="m4_metric_sev").set_value("emp_ratio").run()
    at.checkbox(key="m4_eps_sev").check().run()
    assert not at.exception
    assert any("chỉ vượt 2σ" in c.value for c in at.caption)
