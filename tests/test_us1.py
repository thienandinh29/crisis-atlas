"""Hạng mục 8: nhiệm vụ US1 trong mini user study."""

from itertools import pairwise

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from crisis_atlas.analysis import study
from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz import data, us1_ui

TASKS = ROOT / "user_study" / "us1_tasks.csv"
KEY = ROOT / "user_study" / "us1_tasks_key.csv"
needs_tasks = pytest.mark.skipif(not (TASKS.exists() and KEY.exists() and (PROCESSED_DIR / "panel.csv").exists()),
                                 reason="chưa chạy scripts/select_us1_tasks.py")


@needs_tasks
def test_task_file_has_no_answers_and_follows_the_fixed_rules():
    rule = settings()["user_study"]["us1"]
    tasks = pd.read_csv(TASKS)
    assert list(tasks.columns) == ["task", "set", "month", "channel"]  # không có cột đáp án
    assert len(tasks) == rule["n_tasks"] and tasks.channel.is_unique
    assert {s: list(g.task.str[1:].astype(int)) for s, g in tasks.groupby("set")} == rule["sets"]
    lo, hi = rule["months"]
    assert tasks.month.between(lo, hi).all()
    m = pd.to_datetime(tasks.month + "-01")
    from crisis_atlas.analysis.spaces import wave_of_month

    assert not any(wave_of_month(t, settings()["waves"]) in rule["exclude_waves"] for t in m)
    idx = sorted(t.year * 12 + t.month for t in m)
    assert all(b - a >= rule["min_months_apart"] for a, b in pairwise(idx))


@needs_tasks
def test_answers_keep_the_same_top_three_with_as_of_standardization():
    rule = settings()["user_study"]["us1"]
    key = pd.read_csv(KEY)
    panel = data.load_panel()
    for _, r in key.iterrows():
        t = pd.Timestamp(r.month + "-01")
        z, _, _ = data.exposure_matrix(panel, r.channel)
        historical_rank = z[t].sort_values(ascending=False)
        as_of_z, _, _ = data.exposure_matrix(panel, r.channel, as_of=t)
        study_rank = as_of_z[t].sort_values(ascending=False)
        assert study_rank.index[:3].tolist() == historical_rank.index[:3].tolist() == r.answer.split()
        assert historical_rank.iloc[2] - historical_rank.iloc[3] >= rule["min_gap_3rd_4th"]


def test_as_of_standardization_uses_only_months_through_the_task_month():
    t = pd.Timestamp("2006-02-01")
    panel = pd.DataFrame({
        "date": pd.to_datetime(["2006-01-01", "2006-02-01", "2006-01-01", "2006-02-01", "2006-03-01"]),
        "country": ["THA", "THA", "MEX", "MEX", "THA"],
        "E_geopolitics": [1.0, 2.0, 3.0, 4.0, 1000.0],
    })

    z, raw, exposure = data.exposure_matrix(panel, "geopolitics", as_of=t)
    assert z.columns.max() == raw.columns.max() == exposure.columns.max() == t
    assert z.loc["MEX", t] == pytest.approx((4.0 - 2.5) / pd.Series([1.0, 2.0, 3.0, 4.0]).std())


@needs_tasks
def test_window_never_contains_months_after_the_task_month():
    panel = data.load_panel()
    z, _, _ = data.exposure_matrix(panel, "oil")
    t = pd.Timestamp("2010-04-01")
    w = us1_ui.window(z, t)
    assert w.columns.max() == t and len(w.columns) == settings()["user_study"]["us1"]["window_months"]


def _run_us1(page: str, participant: str) -> AppTest:
    at = AppTest.from_file(str(ROOT / "app" / "pages" / page), default_timeout=300)
    at.session_state["study_task_type"], at.session_state["participant"] = "US1", participant
    at.run()
    assert not at.exception
    return at


@needs_tasks
@pytest.mark.parametrize("page,iface", [("6_Baseline_TimeSeries.py", "baseline"), ("5_Blind_Replay.py", "atlas")])
def test_us1_flow_uses_the_planned_set_scores_overlap_and_logs(page, iface):
    tasks, key = pd.read_csv(TASKS), pd.read_csv(KEY)
    at = _run_us1(page, "P5")  # P5: baseline với bộ S1, ATLAS với bộ S2
    exp = study.expected_set("P5", iface)
    options = list(at.selectbox(key=f"us1_task_{iface}").options)
    assert options == list(tasks[tasks["set"] == exp]["task"])
    tid = options[0]
    k = f"us1|{iface}|{tid}"
    assert at.button(key=f"submit_{k}").disabled  # chưa đủ 3 nước
    answer = key[key.task == tid].iloc[0].answer.split()
    wrong = next(c for c in data.core_countries() if c not in answer)
    at.multiselect(key=f"pick_{k}").set_value(answer[:2] + [wrong]).run()
    at.button(key=f"submit_{k}").click().run()
    assert not at.exception
    log = at.session_state["replay_log"]
    assert len(log) == 1 and log[0]["kind"] == "US1" and log[0]["score"] == 2 and log[0]["interface"] == iface
    assert log[0]["participant"] == "P5" and log[0]["case"] == tid
    assert any("Đáp án" in s.value for s in at.success)  # đáp án chỉ hiện sau khi nộp


@needs_tasks
def test_atlas_us1_view_has_heatmap_and_map_and_baseline_has_line_chart():
    atl = _run_us1("5_Blind_Replay.py", "P1")
    assert len(atl.get("plotly_chart")) == 2
    base = _run_us1("6_Baseline_TimeSeries.py", "P1")
    assert len(base.get("plotly_chart")) == 1


def test_no_study_task_is_shown_before_a_participant_code_is_entered():
    """Sau khi tải lại trang, mã người tham gia mất: không được để lộ nhiệm vụ thật trước khi nhập mã."""
    for page in ("5_Blind_Replay.py", "6_Baseline_TimeSeries.py"):
        at = _run_us1(page, "")
        assert not at.get("plotly_chart") and not at.multiselect
        assert any("Nhập mã người tham gia" in i.value for i in at.info)


def test_evaluation_covers_both_stories_with_valid_levels_and_existing_evidence():
    from crisis_atlas.config import FIGURES_DIR
    from crisis_atlas.viz import stories

    assert set(stories.EVALUATION) == set(stories.USER_STORIES)
    for sid, rows in stories.EVALUATION.items():
        assert all(len(r) == len(stories.EVAL_COLUMNS) and r[2] in stories.LEVELS for r in rows)
        study_rows = [r for r in rows if "user study" in r[0]]
        assert len(study_rows) == 1 and study_rows[0][2] in ("Đủ", "Chưa đạt")  # đã có kết quả 3 người (2026-12-09)
        for fname, _ in stories.EVIDENCE_IMAGES[sid]:
            assert (FIGURES_DIR / fname).exists(), fname


def test_response_summary_is_descriptive_per_task_type_and_interface(tmp_path):
    rows = [
        {"participant": "P1", "interface": "atlas", "case": "C1", "mark": "Ổn", "confidence": 4, "correct": True, "seconds": 30, "kind": "đúng"},
        {"participant": "P1", "interface": "atlas", "case": "C2", "mark": "Ổn", "confidence": 2, "correct": False, "seconds": 50, "kind": "bỏ sót"},
        {"participant": "P1", "interface": "baseline", "case": "U1", "mark": "A B C", "confidence": 3, "correct": False, "score": 2,
         "seconds": 40, "kind": "US1"},
    ]
    pd.DataFrame(rows).to_csv(tmp_path / "p1.csv", index=False, encoding="utf-8-sig")
    log = study.load_responses(tmp_path, rescore=False)  # chỉ kiểm phần tổng hợp; chấm lại US1 có test riêng
    s = study.summarize_responses(log).set_index(["Nhiệm vụ", "Giao diện"])
    assert s.loc[("US2", study.INTERFACE_NAMES["A"])].iloc[2] == 0.5  # tỷ lệ đúng US2
    assert s.loc[("US1", study.INTERFACE_NAMES["B"])].iloc[2] == 2.0  # số nước đúng trung bình US1
    assert study.load_responses(tmp_path / "trống") is None


def test_cumulative_exports_count_six_answers_per_interface(tmp_path):
    rows = []
    for interface, cases, tasks in [
        ("atlas", ["C1", "C2", "C3", "C4"], ["U1", "U2"]),
        ("baseline", ["C5", "C6", "C7", "C8"], ["U3", "U4"]),
    ]:
        for case in cases + tasks:
            is_us1 = case in tasks
            rows.append({"participant": "P1", "interface": interface, "case": case,
                         "kind": "US1" if is_us1 else "đúng", "correct": True,
                         "score": 3 if is_us1 else None, "seconds": 20, "confidence": 4})
    pd.DataFrame(rows[:6]).to_csv(tmp_path / "P1_A.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(rows).to_csv(tmp_path / "P1_B.csv", index=False, encoding="utf-8-sig")

    log = study.load_responses(tmp_path, rescore=False)
    assert len(log) == 12
    counts = study.summarize_responses(log).set_index(["Nhiệm vụ", "Giao diện"])["Số câu"]
    assert counts.to_dict() == {
        (task_type, interface): count
        for task_type, count in [("US1", 2), ("US2", 4)]
        for interface in study.INTERFACE_NAMES.values()
    }


def test_state_space_map_allows_click_selection():
    """Streamlit tắt chọn bằng cú bấm khi dragmode là select/lasso; bản đồ Module 3 phải dùng dragmode khác."""
    import pandas as pd

    from crisis_atlas.viz.map import state_space_fig

    ss = pd.DataFrame({"date": pd.to_datetime(["2010-01-01", "2010-02-01"]), "country": ["THA", "THA"], "PC1": [0.0, 1.0],
                       "PC2": [0.0, 1.0], "phase_3s": ["normal", "pre"], "lift": [1.0, 1.2], "lift_lo": [0.9, 1.0], "lift_hi": [1.1, 1.4]})
    fig = state_space_fig(ss, pd.DataFrame(), [0.2, 0.1])
    assert fig.layout.dragmode not in ("select", "lasso") and "select" in fig.layout.clickmode
