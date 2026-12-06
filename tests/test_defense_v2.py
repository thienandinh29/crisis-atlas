"""Bản nháp kịch bản bảo vệ và quy trình study v2: mọi con số phải khớp reports/, và không còn ba câu đã lỗi thời."""

import re

import pandas as pd

from crisis_atlas.config import ROOT, settings

DEFENSE = (ROOT / "docs" / "kich_ban_bao_ve_v2.md").read_text(encoding="utf-8")
PROTOCOL = (ROOT / "user_study" / "protocol_us1_us2.md").read_text(encoding="utf-8")
REPORTS = ROOT / "reports"


def _vn(x: float, d: int = 2, sign: bool = False) -> str:
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return s.replace(".", ",")


def test_defense_numbers_match_the_reports():
    s = pd.read_csv(REPORTS / "ablation_summary.csv", encoding="utf-8-sig")
    b = pd.read_csv(REPORTS / "ablation_bootstrap.csv", encoding="utf-8-sig")
    main = s[(s.label == "3s") & (~s.strict) & (s.rule == "onset")]

    def d(space, mode):
        return float(main[(main.space == space) & (main["mode"] == mode)].iloc[0]["diff"])

    def auc(space, mode):
        return float(main[(main.space == space) & (main["mode"] == mode)].iloc[0].auc)

    bootstrap = b[(b["mode"] == "historical") & (b.label == "3s") & (~b.strict) & (b.rule == "onset")]
    cb = bootstrap[(bootstrap.cluster == "ep_cluster") & (bootstrap.pair == "C − B")].iloc[0]
    for lower_bound in bootstrap[bootstrap.pair == "D − B"].ci_lo:
        assert _vn(lower_bound, 4, True) in DEFENSE
    pca = (REPORTS / "pca_summary.md").read_text(encoding="utf-8")
    pc12 = float(re.search(r"PC1\+PC2 = ([\d.]+)%", pca).group(1))
    trust = float(re.search(r"\*\*(0\.\d+)\*\* \(1 là hoàn hảo\)", pca).group(1))
    for needle in (_vn(auc("D", "historical")), _vn(auc("D", "blind")), _vn(d("D", "historical"), 2, True),
                   _vn(d("B", "historical")).replace("-", "−"), _vn(cb.diff_point, 2, True), _vn(cb.ci_lo, 2, True), _vn(cb.ci_hi, 2, True),
                   _vn(pc12, 1) + "%", _vn(trust)):
        assert needle in DEFENSE, needle
    known = (REPORTS / "known_episodes_check.md").read_text(encoding="utf-8")
    k3, k2 = (re.search(rf"\*\*{s_}:\*\* khớp (\d+)/24", known).group(1) for s_ in ("3σ", "2σ"))
    assert f"khớp {k3}/24 ở 3σ và {k2}/24 ở 2σ" in DEFENSE
    ep = pd.read_csv(REPORTS / "emp_episode_list.csv", encoding="utf-8-sig")
    ep = ep[(ep.threshold == "3σ") & (ep.onset_month >= settings()["period"]["start"])]
    assert f"chỉ {len(ep)} đợt 3σ" in DEFENSE
    wave = ep.wave.astype(str).value_counts()
    assert f"{int(wave['none'])} đợt nằm ngoài" in DEFENSE
    assert "1997 (6 đợt) với 2008 (7 đợt)" in DEFENSE and int(wave["1997"]) == 6 and int(wave["2008"]) == 7


def test_defense_does_not_repeat_the_three_outdated_claims_in_its_story():
    story = DEFENSE.split("## 2. Lời thoại gợi ý")[1].split("## 3.")[0]
    assert "Fed thắt chặt 2013" not in story and "vùng thật sự nguy hiểm" not in story and "So 1997 với 2020" not in story
    assert "[CẦN ĐIỀN]" in DEFENSE  # kết quả study và đối chiếu L&V chưa có


def test_protocol_matches_the_design_in_config_and_never_lists_answers():
    cfg = settings()["user_study"]
    section = PROTOCOL.split("## 2.")[1].split("## 3.")[0]
    in_doc = {}
    for a, b2, ph1, ph2 in re.findall(r"\| (P\d), (P\d) \| ([AB] \+ S\d) \| ([AB] \+ S\d) \|", section):
        in_doc[a] = in_doc[b2] = (ph1, ph2)
    expected = {p: tuple(f"{i} + {s}" for i, s in plan) for p, plan in cfg["design"].items()}
    assert in_doc == expected  # sơ đồ trong tài liệu khớp từng người với config
    assert cfg["us1"]["n_tasks"] == 4 and "| Số nhiệm vụ mỗi giao diện | 4 (2 ca thật, 2 báo động giả) | 2 |" in PROTOCOL
    key = ROOT / "user_study" / "cases_key.csv"
    if key.exists():  # protocol là file trong git: không được chứa nước hay tháng của ca study
        k = pd.read_csv(key, encoding="utf-8-sig")
        assert not any(m in PROTOCOL for m in k.month) and not any(f" {c} " in PROTOCOL for c in k.country)
    tasks = pd.read_csv(ROOT / "user_study" / "us1_tasks.csv")
    assert not any(m in PROTOCOL for m in tasks.month)

def test_defense_laeven_valencia_numbers_match_the_check_files():
    lv = pd.read_csv(REPORTS / "laeven_valencia_check.csv", encoding="utf-8-sig").fillna("")
    lv_emp = pd.read_csv(REPORTS / "laeven_valencia_check_emp.csv", encoding="utf-8-sig").fillna("")
    a, a3 = len(lv), int((lv.emp3_near != "").sum())
    b, b3 = len(lv_emp), int((lv_emp.lv_start_near != "").sum())
    assert f"{a3}/{a} khủng hoảng ngân hàng" in DEFENSE and f"{b3}/{b} đợt EMP 3σ" in DEFENSE


def test_defense_fed_story_2018_and_2022_matches_the_data():
    """Câu chuyện Fed (2017–18 chính, 2022–23 đối chiếu, chốt 2026-12-06): mỗi con số và thứ hạng khớp dữ liệu."""
    import pytest

    from crisis_atlas.config import PROCESSED_DIR, RAW_DIR
    from crisis_atlas.viz import data

    if not (PROCESSED_DIR / "panel.csv").exists():
        pytest.skip("chưa dựng data/processed")
    ff = pd.read_csv(RAW_DIR / "fed_funds.csv", parse_dates=["date"]).set_index("date")["value"]
    for month in ("2017-06", "2018-08", "2022-03", "2023-07"):
        assert _vn(ff[month].iloc[0]) + "%" in DEFENSE, month
    fs = pd.read_csv(PROCESSED_DIR / "force_spectrum.csv", parse_dates=["date"]).set_index("date")
    assert f"khoảng {_vn(fs.loc['2017-06':'2018-12', 'z_fed'].max())}" in DEFENSE
    assert f"lên tới {_vn(fs.loc['2022-03':'2023-07', 'z_fed'].max())}" in DEFENSE

    panel = pd.read_csv(PROCESSED_DIR / "panel.csv", parse_dates=["date"])
    core = panel[panel.country.isin(data.core_countries())]
    z, _, _ = data.exposure_matrix(panel, "fed_rate")
    hike = z.loc[:, "2017-06":"2018-08"]
    hike = hike.loc[:, hike.abs().max() > 0.5]
    assert len(hike.columns) >= 6
    assert all(set(hike[c].nlargest(2).index) == {"ARG", "TUR"} for c in hike.columns)  # "mọi tháng Fed tăng"
    w18 = core[(core.date >= "2017-06") & (core.date <= "2018-08")].groupby("country").st_ext_debt_to_reserves.mean()
    order = list(w18.sort_values(ascending=False).index)
    assert order[:2] == ["ARG", "TUR"] and set(order[-3:]) == {"KOR", "PHL", "BRA"}
    for c in ("ARG", "TUR", "BRA"):
        assert f"{w18[c]:.0f}%" in DEFENSE, c
    w22 = core[(core.date >= "2022-03") & (core.date <= "2023-07")].groupby("country").st_ext_debt_to_reserves.mean()
    assert list(w22.sort_values(ascending=False).index[:4]) == ["TUR", "ARG", "ZAF", "CHL"]

    ep = pd.read_csv(REPORTS / "emp_episodes.csv", parse_dates=["onset"])
    on = {(r.country, r.onset.strftime("%Y-%m"), r.k) for r in ep.itertuples()}
    assert {("ARG", "2018-08", 3.0), ("TUR", "2018-08", 3.0), ("ZAF", "2018-08", 2.0)} <= on
    assert ("ZAF", "2018-08", 3.0) not in on
    assert not any(c in {"KOR", "PHL", "BRA"} and "2017-06" <= m <= "2019-08" for c, m, _ in on)
    on3_22 = sorted((c, m) for c, m, k in on if k == 3.0 and "2022-03" <= m <= "2024-12")
    assert on3_22 == [("ARG", "2023-12"), ("CHL", "2022-06")]


def test_defense_limits_table_lists_the_seven_open_directions_with_numbers_from_the_reports():
    limits = DEFENSE.split("## 3. Hạn chế đã chốt")[1].split("## 4.")[0]
    for topic in ("σ gộp", "mất giá cộng dồn 12 tháng", "danh sách làn sóng", "Baseline mạnh hơn", "nợ ngắn hạn", "Lợi suất 10 năm", "định giá"):
        assert topic in limits, topic
    params = pd.read_csv(REPORTS / "emp_params.csv", encoding="utf-8-sig")
    thr = params[params.k == 3.0].set_index("country")["threshold"]
    for c in ("IND", "IDN"):
        assert _vn(thr[c], 3) in limits, c
    ep = pd.read_csv(REPORTS / "emp_episode_list.csv", encoding="utf-8-sig")
    ep = ep[(ep.threshold == "3σ") & (ep.onset_month >= settings()["period"]["start"])]
    assert f"{int((ep.wave.astype(str) == 'none').sum())}/{len(ep)} đợt 3σ" in limits
    # số đợt khởi phát do dự trữ: cùng con số với case L&V (tests/test_label_audit.py kiểm con số đó với dữ liệu)
    case = (ROOT / "docs" / "case_doi_chieu_nhan_LV.md").read_text(encoding="utf-8")
    n_res = re.search(r"(\d+)/" + str(len(ep)) + r"\)", case).group(1)
    assert f"{n_res}/{len(ep)} đợt 3σ có phần dự trữ lớn hơn" in limits
