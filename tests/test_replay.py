import json
import re

import numpy as np
import pandas as pd
import pytest

from crisis_atlas.analysis import replay as rp
from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz import map as vmap
from crisis_atlas.viz import replay as vr

pytestmark = pytest.mark.skipif(not (PROCESSED_DIR / "state_space_blind.csv").exists() or not (PROCESSED_DIR / "fx_reserves.csv").exists(),
                                reason="chưa dựng data/processed")


@pytest.fixture(scope="module")
def rd():
    return rp.load_replay_data()


CASES = [("TUR", "2018-02"), ("THA", "2006-06"), ("ARG", "2015-06"), ("CHL", "2007-02"), ("BRA", "2023-12")]


@pytest.mark.parametrize("country,month", CASES)
def test_history_and_map_contain_nothing_after_t(rd, country, month):
    i = rp.row_index(rd, country, month)
    t = pd.Timestamp(month + "-01")
    assert rp.history(rd, i).date.max() == t
    mv = rp.map_view(rd, i)
    assert mv.date.max() <= t
    # pha chỉ hiện khi đã biết kết quả (j + 12 <= t); các tháng gần hơn là 'unknown'
    recent = mv[mv.date > t - pd.DateOffset(months=12)]
    assert (recent.phase_3s == "unknown").all()
    older = mv[mv.date <= t - pd.DateOffset(months=12)]
    assert (older.phase_3s != "unknown").all()


@pytest.mark.parametrize("country,month", CASES)
def test_analogs_only_from_months_with_known_outcome(rd, country, month):
    i = rp.row_index(rd, country, month)
    t = pd.Timestamp(month + "-01")
    a = rp.analog_table(rd, i)
    assert len(a) == 5 and a.country.is_unique
    assert (a.date + pd.DateOffset(months=12) <= t).all()
    # không lấy chính nước đang xem trong 12 tháng gần nhất, và không lấy cùng làn sóng
    own = a[a.country == country]
    assert (own.months_ago > 12).all()
    cur_wave = rd.df.at[i, "wave"]
    if cur_wave != "none":
        assert (a.wave != cur_wave).all()


def test_locked_scaler_and_pca_ignore_future_data(rd):
    """Đổi dữ liệu SAU tháng khóa không làm đổi các giai đoạn tương tự (vì fit đến 2005, pool theo month_j + 12 <= t)."""
    i = rp.row_index(rd, "TUR", "2010-06")
    before = rp.analog_table(rd, i)[["country", "date"]]
    rd2 = rp.ReplayData(**{**rd.__dict__, "df": rd.df.copy()})
    late = rd2.df.month_idx > rd2.df.at[i, "month_idx"]
    rd2.df.loc[late, "y12_3s"] = 1.0  # đảo nhãn tương lai
    rd2.df.loc[late, "phase_3s"] = "pre"
    after = rp.analog_table(rd2, i)[["country", "date"]]
    assert before.reset_index(drop=True).equals(after.reset_index(drop=True))


def test_reveal_matches_labels(rd):
    i = rp.row_index(rd, "TUR", "2018-02")
    r = rp.reveal(rd, i)
    assert r["y12"] == 1.0 and r["onset"] == pd.Timestamp("2018-08-01") and len(r["future"]) == 25
    j = rp.row_index(rd, "IND", "2016-06")
    assert rp.reveal(rd, j)["y12"] == 0.0 and rp.reveal(rd, j)["onset"] is None


def test_eligible_months_range():
    m = rp.eligible_months()
    assert m[0] == settings()["period"]["replay_start"] and m[-1] == "2023-12"


def _fig_text(fig) -> str:
    return json.dumps(fig.to_plotly_json(), default=str, ensure_ascii=False)


@pytest.mark.parametrize("country,month", CASES[:3])
def test_anonymized_figures_do_not_leak_country_or_year(rd, country, month):
    i = rp.row_index(rd, country, month)
    codes = list(settings()["countries"])
    names = [v["name_vi"] for v in settings()["countries"].values()]
    meta = {"explained": [0.18, 0.15]}
    figs = [vr.series_fig(rp.history(rd, i), True),
            vmap.state_space_fig(rp.map_view(rd, i), pd.DataFrame(), meta["explained"], "phase", None, country,
                                 pd.Timestamp(month + "-01"), 24, False, None, anonymize=True),
            vr.reveal_fig(rp.reveal(rd, i)["future"], rp.reveal(rd, i)["onset"], True)]
    for f in figs:
        txt = _fig_text(f)
        assert not any(re.search(rf'"{c}"', txt) for c in codes)
        assert not any(n in txt for n in names)
        assert not re.search(r"\b(19|20)\d\d-\d\d", txt)  # không có ngày dạng năm-tháng


def test_non_anonymized_map_may_show_dates_but_only_up_to_t(rd):
    i = rp.row_index(rd, "TUR", "2018-02")
    fig = vmap.state_space_fig(rp.map_view(rd, i), pd.DataFrame(), [0.18, 0.15], "phase", None, "TUR", pd.Timestamp("2018-02-01"))
    dates = set(re.findall(r"\b((?:19|20)\d\d-\d\d)\b", _fig_text(fig)))
    assert dates and max(dates) <= "2018-02"


def test_study_cases_file_has_no_answers_and_is_balanced():
    path = ROOT / "user_study" / "cases.csv"
    if not path.exists():
        pytest.skip("chưa chạy scripts/select_cases.py")
    c = pd.read_csv(path)
    assert list(c.columns) == ["case", "set", "country", "month"]  # không có cột đáp án
    assert len(c) == 8 and c.groupby("set").size().eq(4).all()
    assert c.month.between("2006-01", "2023-12").all()
    assert c.groupby("country").size().max() <= settings()["user_study"]["max_per_country"]
    key = ROOT / "user_study" / "cases_key.csv"
    if key.exists():
        k = pd.read_csv(key)
        assert k.groupby("set").truth.sum().eq(2).all()  # mỗi bộ 2 ca thật, 2 báo động giả
        # cân bằng về Lift giữa ca thật và ca giả (tránh làm giao diện mới bất lợi do cách chọn)
        assert abs(k[k.truth == 1].lift.mean() - k[k.truth == 0].lift.mean()) < 1.5
        assert np.isfinite(k.stress12).all()
