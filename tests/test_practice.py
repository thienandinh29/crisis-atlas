"""Bài luyện tập cố định (mã P0): khác mọi ca chính, chạy được ở cả hai giao diện, và không bao giờ vào kết quả."""

import pandas as pd
import pytest

from crisis_atlas.analysis import study
from crisis_atlas.config import PROCESSED_DIR, ROOT, settings


def test_practice_code_is_recognised_case_insensitively():
    assert study.is_practice("p0") and study.is_practice(" P0 ")
    assert not study.is_practice("P1")
    assert "luyện tập" in study.plan_text("P0")


def test_practice_logs_never_reach_the_summary(tmp_path):
    row = dict(interface="atlas", case="C1", mark="Ổn", confidence=3, truth_unstable=False, correct=True, seconds=10.0, kind="đúng")
    pd.DataFrame([{**row, "participant": "P0"}]).to_csv(tmp_path / "P0.csv", index=False, encoding="utf-8-sig")
    assert study.load_responses(tmp_path) is None
    pd.DataFrame([{**row, "participant": "P1"}]).to_csv(tmp_path / "P1.csv", index=False, encoding="utf-8-sig")
    assert list(study.load_responses(tmp_path).participant) == ["P1"]


def test_practice_items_differ_from_every_study_item():
    pr = settings()["user_study"]["practice"]
    cases = pd.read_csv(ROOT / "user_study/cases.csv")
    tasks = pd.read_csv(ROOT / "user_study/us1_tasks.csv")
    assert pr["us2"]["country"] not in set(cases.country)
    assert pr["us1"]["channel"] not in set(tasks.channel)
    assert pr["us1"]["channel"] in settings()["transmission_channels"]


needs_data = pytest.mark.skipif(not (PROCESSED_DIR / "panel.csv").exists(), reason="chưa dựng data/processed")


@needs_data
@pytest.mark.parametrize("page,iface", [("5_Blind_Replay.py", "atlas"), ("6_Baseline_TimeSeries.py", "baseline")])
def test_practice_runs_on_both_interfaces_without_answer_keys(page, iface):
    from streamlit.testing.v1 import AppTest

    path = str(ROOT / "app/pages" / page)
    at = AppTest.from_file(path, default_timeout=300).run()
    at.checkbox(key="_rp_study").check().run()
    at.text_input(key="_rp_participant").input("P0").run()
    assert not at.exception
    assert any("bài luyện tập" in i.value for i in at.info)
    next(r for r in at.radio if r.key and r.key.startswith("mark_")).set_value("Ổn").run()
    next(b for b in at.button if b.key and b.key.startswith("open_")).click().run()
    assert not at.exception
    assert at.session_state["replay_log"][-1]["case"] == "LUYỆN TẬP"

    at = AppTest.from_file(path, default_timeout=300).run()
    at.radio(key="study_task_type").set_value("US1").run()
    at.text_input(key="_us1_participant").input("P0").run()
    ms = next(m for m in at.multiselect if m.key and m.key.startswith("pick_"))
    ms.set_value(["ARG", "TUR", "ZAF"]).run()
    next(b for b in at.button if b.key and b.key.startswith("submit_")).click().run()
    assert not at.exception
    log = at.session_state["replay_log"][-1]
    assert log["participant"] == "P0" and log["interface"] == iface and 0 <= log["score"] <= 3
    assert any(s.value.startswith("Đáp án") for s in at.success)


@needs_data
def test_study_mode_shows_no_case_before_a_participant_code_is_entered():
    from streamlit.testing.v1 import AppTest

    for page in ("5_Blind_Replay.py", "6_Baseline_TimeSeries.py"):
        at = AppTest.from_file(str(ROOT / "app/pages" / page), default_timeout=300).run()
        at.checkbox(key="_rp_study").check().run()
        assert not at.exception and not at.get("plotly_chart")
        assert any("Nhập mã người tham gia" in i.value for i in at.info)


def test_free_mode_rows_without_a_code_are_dropped_not_crashing(tmp_path):
    """Nhật ký thật có thể chứa dòng ở chế độ tự do (ô mã trống) trước khi bật chế độ nghiên cứu; trước đây làm trang 11 báo lỗi."""
    base = dict(interface="atlas", mark="Ổn", confidence=3, truth_unstable=False, correct=True, seconds=10.0, kind="đúng")
    rows = [{**base, "participant": "", "case": "CHL 2009-10"}, {**base, "participant": "P0", "case": "LUYỆN TẬP"},
            {**base, "participant": " p1 ", "case": "C1"}, {**base, "participant": "P1", "case": "C2"}]
    pd.DataFrame(rows).to_csv(tmp_path / "P1.csv", index=False, encoding="utf-8-sig")
    log = study.load_responses(tmp_path)
    assert list(log.case) == ["C1", "C2"] and set(log.participant) == {"P1"}
    assert study.summarize_responses(log)["Số câu"].sum() == 2


def test_us1_is_rescored_from_the_key_not_from_the_logged_score(tmp_path):
    """Chạy app trên máy thiếu file đáp án thì log ghi 0 dù chọn đúng (lỗi thật ngày 2026-12-09); tổng hợp phải chấm lại từ đáp án."""
    key = pd.DataFrame({"task": ["U1", "U4"], "answer": ["TUR KOR IND", "KOR CHL THA"]})
    base = dict(participant="P1", interface="atlas", confidence=3, truth_unstable=None, correct=False, seconds=10.0, kind="US1", score=0.0)
    log = pd.DataFrame([{**base, "case": "U1", "mark": "IND KOR TUR"}, {**base, "case": "U4", "mark": "CHL MYS THA"}])
    out = study.rescore_us1(log, key)
    assert list(out.score) == [3.0, 2.0] and list(out.correct) == [True, False]
    blind = study.rescore_us1(log, key=None) if study.load_us1_key() is None else None
    if blind is not None:  # máy không có đáp án: để trống, không ghi 0
        assert blind.score.isna().all()
