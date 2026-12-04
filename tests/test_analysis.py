import numpy as np
import pandas as pd
import pytest

from crisis_atlas.analysis.lift import neighbor_lift, next_onset
from crisis_atlas.analysis.pca import run_pca
from crisis_atlas.analysis.spaces import Scaler, load_dataset, space_matrix, transform
from crisis_atlas.config import PROCESSED_DIR, settings


def toy(n_per=40):
    """Hai nước, mỗi nước n_per tháng liên tiếp; chỉ số tháng 24000.. để giống dữ liệu thật."""
    rows = []
    for c in ("AAA", "BBB"):
        for i in range(n_per):
            rows.append({"country": c, "month_idx": 24000 + i, "wave": "none"})
    return pd.DataFrame(rows)


def run_lift(df, X, y, phase, mode="historical", query=None, strict=False):
    q = np.array([0]) if query is None else np.asarray(query)
    return neighbor_lift(X, df, y, phase, mode=mode, query=q, ks=[10], strict=strict)


def test_same_country_within_12_months_is_excluded():
    df = toy()
    X = np.zeros((len(df), 1))
    X[:, 0] = np.where(df.country == "AAA", 0.0, 100.0)  # nước AAA gần nhau, BBB rất xa
    y = np.where(df.country == "AAA", 1.0, 0.0)           # láng giềng gần (cùng nước) đều có y = 1
    phase = np.array(["normal"] * len(df), dtype=object)
    # truy vấn dòng 0 của AAA (tháng 24000): AAA ±12 tháng bị loại; còn AAA tháng 24013..24039 (27 dòng) và BBB
    res = run_lift(df, X, y, phase)
    assert res.n_cand.iloc[0] == 27 + 40
    pi = y.mean()
    # 10 láng giềng gần nhất vẫn là AAA xa hơn 12 tháng (y=1), nên Lift = 1/pi: chứng tỏ chỉ các dòng ±12 tháng bị loại
    assert res.lift_k10.iloc[0] == pytest.approx(1.0 / pi)


def test_crisis_and_post_months_are_not_neighbors():
    df = toy()
    X = np.zeros((len(df), 1))
    X[:, 0] = np.arange(len(df)) * 0.001
    y = np.zeros(len(df))
    phase = np.array(["crisis"] * len(df), dtype=object)
    phase[[0, 45]] = "normal"
    res = run_lift(df, X, y, phase, query=[0])
    assert res.n_cand.iloc[0] < 10 or np.isnan(res.lift_k10.iloc[0])  # chỉ còn 1 dòng hợp lệ nên không đủ láng giềng tối thiểu


def test_unknown_outcome_rows_are_not_neighbors():
    df = toy()
    X = np.zeros((len(df), 1))
    y = np.full(len(df), np.nan)
    phase = np.array(["normal"] * len(df), dtype=object)
    assert np.isnan(run_lift(df, X, y, phase).lift_k10.iloc[0])


def test_blind_mode_ignores_neighbors_whose_outcome_is_not_yet_known():
    df = toy(60)
    # truy vấn: BBB tháng 24059 (dòng cuối). Láng giềng gần nhất (BBB cuối, AAA cuối) có y=1 nhưng chưa biết kết quả.
    X = np.zeros((len(df), 1))
    X[:, 0] = -df.month_idx.to_numpy().astype(float) + 24000  # gần về thời gian = gần về khoảng cách
    y = np.where(df.month_idx >= 24048, 1.0, 0.0)   # tháng 24048+ (còn chưa đủ 12 tháng so với truy vấn 24059) có y = 1
    phase = np.array(["normal"] * len(df), dtype=object)
    q = [len(df) - 1]
    hist = run_lift(df, X, y, phase, mode="historical", query=q).lift_k10.iloc[0]
    blind = run_lift(df, X, y, phase, mode="blind", query=q).lift_k10.iloc[0]
    assert blind == 0.0 or np.isnan(blind)  # blind chỉ dùng j có month_j + 12 <= month_x nên không thấy các y = 1 gần đây
    assert hist > 0  # historical thì thấy các y = 1 đó; tháng 24047 đúng 12 tháng trước vẫn được phép (kết quả đã biết)


def test_wave_exclusion_removes_same_wave_neighbors():
    df = toy()
    df["wave"] = "1997"
    X = np.zeros((len(df), 1))
    X[:, 0] = np.where(df.country == "AAA", 0.0, 100.0)
    y = np.where(df.country == "BBB", 1.0, 0.0)
    phase = np.array(["normal"] * len(df), dtype=object)
    res = run_lift(df, X, y, phase)
    assert np.isnan(res.lift_k10.iloc[0])  # mọi dòng đều cùng làn sóng với truy vấn nên không còn láng giềng


def test_scaler_is_frozen_on_fit_rows():
    rng = np.random.default_rng(1)
    cols = ["credit_growth", "inflation"]
    df = pd.DataFrame({"credit_growth": rng.normal(0, 1, 100), "inflation": rng.normal(5, 2, 100), "country": "AAA"})
    mask = np.arange(100) < 50
    a = Scaler.fit(df, cols, mask=mask)
    df2 = df.copy()
    df2.loc[50:, "credit_growth"] += 1000
    b = Scaler.fit(df2, cols, mask=mask)
    assert a.mean.equals(b.mean) and a.std.equals(b.std)
    z = a.transform(df2, cols)
    assert z.abs().to_numpy().max() <= settings()["features"]["zscore_clip"] + 1e-9  # cắt ±clip


def test_transforms_compress_the_tail_and_keep_sign():
    df = pd.DataFrame({"inflation": [-5.0, 0.0, 5.0, 2000.0], "fx_chg_12m_lag1": [-0.5, 0.0, 0.5, 5.0]})
    t = transform(df, ["inflation", "fx_chg_12m_lag1"])
    assert t.inflation.iloc[0] < 0 < t.inflation.iloc[2] and t.inflation.iloc[1] == 0
    assert t.inflation.iloc[3] < 10  # asinh(200) ≈ 6: đuôi bị nén, không còn 2000
    assert np.isclose(t.fx_chg_12m_lag1.iloc[2], np.log(1.5))


needs_data = pytest.mark.skipif(not (PROCESSED_DIR / "labels.csv").exists(), reason="chưa dựng data/processed")


@needs_data
def test_each_group_has_equal_weight_in_space_D():
    df = load_dataset()
    cols = ["C", "V", "R"]
    cfg = settings()["features"]["groups"]
    from crisis_atlas.analysis.spaces import space_columns

    all_cols = space_columns("D")
    sc = Scaler.fit(df, all_cols)
    X, names = space_matrix(sc.transform(df, all_cols), "D")
    X = pd.DataFrame(X, columns=names)
    # sau chuẩn hóa mỗi cột có phương sai ~ (<= 1) rồi chia số cột nên tổng phương sai mỗi nhóm <= 1 và cùng bậc
    totals = {g: X[[f"{g}:{c}" for c in cfg[g]]].var(ddof=0).sum() for g in cols}
    assert max(totals.values()) <= 1.0 + 1e-6
    assert min(totals.values()) > 0.4  # clip làm giảm một chút nhưng không nhóm nào bị lép vế


@needs_data
def test_blind_pca_does_not_depend_on_data_after_calibration():
    df = load_dataset()
    a = run_pca(df, "blind", "D")
    df2 = df.copy()
    late = df2.date > pd.Timestamp(settings()["period"]["calibration_end"] + "-01")
    for c in ("credit_growth", "inflation", "E_fed_rate", "fx_chg_12m_lag1"):
        df2.loc[late, c] = df2.loc[late, c] * 3 + 7  # thay đổi mạnh dữ liệu sau giai đoạn hiệu chỉnh
    b = run_pca(df2, "blind", "D")
    assert np.allclose(a.pca.components_, b.pca.components_)
    assert np.allclose(a.coords.loc[~late, ["PC1", "PC2"]], b.coords.loc[~late, ["PC1", "PC2"]])


@needs_data
def test_historical_pca_fit_uses_all_rows_and_blind_only_calibration():
    df = load_dataset()
    assert run_pca(df, "historical", "D").coords.in_fit.all()
    blind = run_pca(df, "blind", "D").coords
    assert blind.loc[blind.in_fit, "date"].max() == pd.Timestamp(settings()["period"]["calibration_end"] + "-01")


@needs_data
def test_next_onset_marks_only_rows_within_12_months_before_an_onset():
    df = load_dataset()
    ep = pd.read_csv("reports/emp_episodes.csv", parse_dates=["onset", "end"])
    nxt = next_onset(df, ep, 3.0)
    has = nxt.onset_idx >= 0
    assert ((nxt.onset_idx[has] - df.month_idx[has]) <= 12).all() and ((nxt.onset_idx[has] - df.month_idx[has]) >= 1).all()
    # các tháng pre theo nhãn phải trùng với các tháng có đợt kế tiếp trong 12 tháng (trừ khi đang trong đợt/hậu khủng hoảng)
    pre = df.phase_3s == "pre"
    assert has[pre].all()


# ---------------------------------------------------------------- quy tắc làn sóng (lift.wave_rule)


def _wave_toy():
    """Hai nước, 40 tháng. Dòng truy vấn: AAA tháng 0, làn sóng theo lịch 'none' nhưng khởi phát kế tiếp thuộc làn sóng 'W'."""
    df = toy()
    wave_cal = np.array(["none"] * len(df), dtype=object)
    wave_event = wave_cal.copy()
    bbb = np.flatnonzero((df.country == "BBB").to_numpy())
    wave_event[0] = "W"          # AAA tháng 0: đợt kế tiếp thuộc làn sóng W
    wave_event[bbb[20:30]] = "W"  # BBB tháng 20..29 cũng đi vào làn sóng W
    return df, wave_cal, wave_event, bbb


def test_onset_wave_excludes_same_wave_neighbors_that_calendar_rule_keeps():
    df, cal, event, bbb = _wave_toy()
    X = np.zeros((len(df), 1))
    X[bbb[20:30], 0] = 0.001          # gần dòng truy vấn nhất
    X[bbb[:20], 0] = 5.0
    X[bbb[30:], 0] = 5.0
    X[1:40, 0] = 9.0
    y = np.zeros(len(df))
    y[bbb[20:30]] = 1.0               # chỉ các láng giềng cùng làn sóng W có y = 1
    phase = np.array(["normal"] * len(df), dtype=object)
    with_onset = neighbor_lift(X, df, y, phase, mode="historical", query=np.array([0]), ks=[10], waves=(event, event))
    with_calendar = neighbor_lift(X, df, y, phase, mode="historical", query=np.array([0]), ks=[10], waves=(cal, cal))
    assert with_onset.n_cand.iloc[0] == with_calendar.n_cand.iloc[0] - 10  # 10 dòng cùng làn sóng W bị loại
    assert with_calendar.lift_k10.iloc[0] > 0          # quy tắc theo lịch vẫn lấy họ làm láng giềng
    assert with_onset.lift_k10.iloc[0] == pytest.approx(0.0)


def test_calendar_wave_rule_is_what_the_default_context_uses():
    df, _cal, event, _bbb = _wave_toy()
    df["wave"] = event            # nếu không truyền waves thì dùng cột df['wave']
    X = np.zeros((len(df), 1))
    y = np.zeros(len(df))
    phase = np.array(["normal"] * len(df), dtype=object)
    default = neighbor_lift(X, df, y, phase, mode="historical", query=np.array([0]), ks=[10])
    explicit = neighbor_lift(X, df, y, phase, mode="historical", query=np.array([0]), ks=[10], waves=(event, event))
    assert default.n_cand.iloc[0] == explicit.n_cand.iloc[0]


@needs_data
def test_blind_query_never_uses_its_own_next_onset_wave():
    """Ở chế độ blind, làn sóng của dòng truy vấn chỉ là làn sóng theo lịch; khởi phát kế tiếp của nó là tương lai."""
    from crisis_atlas.analysis.lift import wave_arrays

    df = load_dataset()
    ep = pd.read_csv("reports/emp_episodes.csv", parse_dates=["onset", "end"])
    q_blind, n_blind = wave_arrays(df, ep, 3.0, "blind", "onset")
    q_hist, n_hist = wave_arrays(df, ep, 3.0, "historical", "onset")
    assert (q_blind == df["wave"].astype(str).to_numpy()).all()
    assert (n_blind == n_hist).all() and (q_hist == n_hist).all()
    # làn sóng theo khởi phát khác làn sóng theo lịch ở một số tháng tiền khủng hoảng (nếu không thì quy tắc không đổi gì)
    assert (q_hist != q_blind).any()


@needs_data
def test_pre_crisis_month_before_wave_window_gets_the_wave_of_its_onset():
    from crisis_atlas.analysis.lift import wave_arrays

    df = load_dataset()
    ep = pd.read_csv("reports/emp_episodes.csv", parse_dates=["onset", "end"])
    q, _ = wave_arrays(df, ep, 3.0, "historical", "onset")
    r = df[(df.country == "KOR") & (df.date == "1997-05-01")]  # trước đợt KOR 1997-11, trong làn sóng 1997 (theo lịch từ 1997-01)
    r0 = df[(df.country == "KOR") & (df.date == "1996-12-01")]  # trước làn sóng theo lịch, vẫn trong 12 tháng trước 1997-11
    assert q[r.index[0]] == "1997"
    assert df.at[r0.index[0], "wave"] == "none" and q[r0.index[0]] == "1997"
