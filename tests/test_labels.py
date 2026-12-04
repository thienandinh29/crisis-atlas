import numpy as np
import pandas as pd
import pytest

from crisis_atlas.labels.emp import calibrate, emp_series, find_episodes, label_months

MONTHS = pd.date_range("2000-01-01", periods=60, freq="MS")


def exceed_at(*pos: int) -> pd.Series:
    s = pd.Series(False, index=MONTHS)
    s.iloc[list(pos)] = True
    return s


def test_merge_rule_gap_below_six_merges():
    eps = find_episodes(exceed_at(10, 15), merge_gap=6)  # chênh 5 < 6
    assert len(eps) == 1
    assert eps[0]["onset"] == MONTHS[10] and eps[0]["end"] == MONTHS[15] and eps[0]["n_exceed"] == 2


def test_merge_rule_gap_of_six_splits():
    eps = find_episodes(exceed_at(10, 16), merge_gap=6)  # chênh đúng 6 thì tách
    assert [e["onset"] for e in eps] == [MONTHS[10], MONTHS[16]]


def test_no_exceed_no_episode():
    assert find_episodes(exceed_at(), merge_gap=6) == []


def test_phases_and_y12():
    eps = find_episodes(exceed_at(24, 25), merge_gap=6)
    lab = label_months(MONTHS, eps, post_months=6, horizon=12, last_obs=MONTHS[-1])
    assert (lab.phase.iloc[12:24] == "pre").all()
    assert (lab.phase.iloc[24:26] == "crisis").all()
    assert (lab.phase.iloc[26:32] == "post").all()
    assert (lab.phase.iloc[:12] == "normal").all() and (lab.phase.iloc[32:] == "normal").all()
    assert (lab.y_h.iloc[12:24] == 1).all() and (lab.y_h.iloc[:12] == 0).all()
    assert (lab.episode_id.iloc[24:26] == 0).all() and (lab.episode_id.iloc[:24] == -1).all()


def test_y12_unknown_when_future_window_not_observed():
    lab = label_months(MONTHS, [], post_months=6, horizon=12, last_obs=MONTHS[-1])
    assert lab.y_h.iloc[-12:].isna().all()  # t + 12 vượt tháng cuối
    assert lab.y_h.iloc[:-12].notna().all()


def test_post_crisis_months_are_not_pre_of_next_episode():
    # đợt A kết thúc tháng 20, đợt B khởi phát tháng 30: các tháng 21..26 là post dù cũng nằm trong 12 tháng trước B
    eps = find_episodes(exceed_at(20, 30), merge_gap=6)
    lab = label_months(MONTHS, eps, post_months=6, horizon=12, last_obs=MONTHS[-1])
    assert (lab.phase.iloc[21:27] == "post").all()
    assert (lab.phase.iloc[27:30] == "pre").all()
    assert (lab.y_h.iloc[21:27] == 1).all()  # y_h độc lập với pha


def test_emp_rises_with_depreciation_and_reserve_loss():
    fx = pd.Series([1.0, 1.0, 1.2], index=MONTHS[:3])
    rs = pd.Series([100.0, 100.0, 100.0], index=MONTHS[:3])
    base = emp_series(fx, rs, 0.05, 0.05).iloc[2]
    assert base == pytest.approx(0.2)
    rs_loss = pd.Series([100.0, 100.0, 80.0], index=MONTHS[:3])
    assert emp_series(fx, rs_loss, 0.05, 0.05).iloc[2] > base


def test_calibration_ignores_data_after_cal_end():
    rng = np.random.default_rng(0)
    fx = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.02, 120))), index=pd.date_range("1995-01-01", periods=120, freq="MS"))
    rs = pd.Series(50 * np.exp(np.cumsum(rng.normal(0, 0.03, 120))), index=fx.index)
    a = calibrate(fx, rs, "1995-02", "2002-12")
    fx2, rs2 = fx.copy(), rs.copy()
    fx2.loc["2003-01":] *= 10  # thay đổi dữ liệu sau giai đoạn hiệu chỉnh
    rs2.loc["2003-01":] *= 0.1
    b = calibrate(fx2, rs2, "1995-02", "2002-12")
    assert a == b
