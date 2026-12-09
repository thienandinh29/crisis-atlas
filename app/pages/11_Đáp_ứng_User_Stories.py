"""Đáp ứng User Stories: tiêu chí của từng story → module → mức đáp ứng → bằng chứng; kết quả user study (mô tả) khi đã có."""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis import role_scenarios, study
from crisis_atlas.config import FIGURES_DIR, settings
from crisis_atlas.viz import stories, ui

st.set_page_config(page_title="Đáp ứng User Stories", layout="wide")

def _names(codes: list[str]) -> str:
    return ", ".join(codes) if codes else "không có"


def _role_scenario(sid: str) -> None:
    """Đứng ở vai người dùng của story: việc cần làm, các bước, rồi chạy thật ở các tháng trong config và đối chiếu."""
    r = stories.ROLE_SCENARIOS[sid]
    role = stories.USER_STORIES[sid]["role"]
    st.markdown(f"#### Đứng ở vai {role}")
    st.markdown(f"**Việc cần làm:** {r['job']}")
    st.markdown("**Các bước trong app:**\n" + "\n".join(f"{n}. {x}" for n, x in enumerate(r["steps"], start=1)))
    st.markdown(f"**Đầu ra:** {r['output']}")
    months = settings()["us1_watch"]["scenario_months"]
    for m, col in zip(months, st.columns(len(months)), strict=True):
        with col:
            if sid == "US1":
                sc = role_scenarios.us1_scenario(m)
                st.markdown(f"**Chạy thật: đứng ở {m}** (danh sách lấy từ dữ liệu đến hết {m}; cột cuối là đối chiếu, dùng tương lai)")
                st.dataframe(sc["table"], hide_index=True, width="stretch")
                st.caption(f"Trong danh sách và khởi phát 3σ sau đó: {_names(sc['hit3'])}; chỉ vượt 2σ: {_names(sc['hit2'])}; "
                           f"không có gì: {_names(sc['quiet'])}. Khởi phát 3σ nhưng không có trong danh sách: "
                           f"{_names([f'{c} {d}' for c, d in sc['missed3']])}.")
            else:
                sc = role_scenarios.us2_scenario(m)
                st.markdown(f"**Chạy thật: đứng ở {m}**, xem 5 nước trong danh sách của US1 (bằng chứng đến hết {m}; "
                            "cột cuối là đối chiếu, dùng tương lai)")
                st.dataframe(sc["table"], hide_index=True, width="stretch")
                st.caption(f"Quy tắc đặt trước: cảnh báo khi cả dải Lift qua k nằm trên "
                           f"{settings()['us2_role']['warn_if_lift_lo_above']:g} (tỷ lệ nền π = {sc['pi']:.3f}). "
                           f"Cảnh báo đúng: {_names(sc['hit'])}; cảnh báo nhưng không có gì: {_names(sc['false_alarm'])}; "
                           f"không cảnh báo nhưng khởi phát 3σ: {_names(sc['missed'])}; không cảnh báo, không có gì: {_names(sc['quiet'])}.")
    st.markdown("**Không làm được:**\n" + "\n".join(f"- {x}" for x in r["cannot"]))
    st.markdown(f"**Mức đáp ứng của vai này:** {r['level']}")
    st.caption("Đối chiếu ở hai tháng là minh họa mô tả, không phải đánh giá khả năng dự báo: hai tháng này lấy theo câu chuyện Fed đã chốt "
               "trước (2018 chính, 2022 đối chiếu), không chọn sau khi xem kết quả.")


st.header("Đáp ứng User Stories")
st.caption("Mỗi tiêu chí lấy từ chính câu chữ của story. \"Đủ\" là có module trả lời được và có bằng chứng; \"Một phần\" là trả lời được "
           "nhưng có giới hạn nói rõ; \"Chưa đạt\" là user study cho thấy giao diện chưa giúp được người dùng (3 người không chuyên, "
           "chi tiết ở docs/ket_qua_user_study.md).")

for sid, s in stories.USER_STORIES.items():
    rows = stories.EVALUATION[sid]
    n_full = sum(r[2] == "Đủ" for r in rows)
    st.subheader(f"{sid} ({s['level']}): {n_full}/{len(rows)} tiêu chí đủ, "
                 f"{sum(r[2] == 'Một phần' for r in rows)} một phần, {sum(r[2] == 'Chưa đạt' for r in rows)} chưa đạt")
    st.markdown(f"> {s['text']}")
    if sid in stories.ROLE_SCENARIOS:
        _role_scenario(sid)
    st.table(pd.DataFrame(rows, columns=stories.EVAL_COLUMNS).set_index(stories.EVAL_COLUMNS[0]))
    cols = st.columns(len(stories.EVIDENCE_IMAGES[sid]))
    for col, (fname, cap) in zip(cols, stories.EVIDENCE_IMAGES[sid], strict=True):
        path = FIGURES_DIR / fname
        if path.exists():
            col.image(str(path), caption=cap, width="stretch")
    st.divider()

st.subheader("Kết quả user study (mô tả, chưa có kiểm định)")
log = study.load_responses()
if log is None:
    st.info("Chưa có kết quả. Cuối buổi, sau khi hoàn tất cả hai giao diện, bấm \"Tải nhật ký (CSV)\" một lần và lưu file vào "
            "user_study/responses/ (thư mục này không đưa lên git). Bảng sẽ tự tính: số người, số câu, tỷ lệ đúng (US2) hoặc số nước đúng "
            "trung bình (US1), thời gian trung vị, độ tự tin trung bình, theo từng giao diện.")
    st.table(pd.DataFrame({"Nhiệm vụ": ["US1", "US1", "US2", "US2"],
                           "Giao diện": ["CRISIS ATLAS", "Baseline", "CRISIS ATLAS", "Baseline"],
                           "Kết quả": ["—"] * 4}).set_index("Nhiệm vụ"))
else:
    st.dataframe(study.summarize_responses(log), hide_index=True, width="stretch")
    st.caption(f"Từ {log['file'].nunique()} file nhật ký, {log['participant'].nunique()} người. Chỉ số mô tả; với 8 người không kết luận "
               "\"có ý nghĩa thống kê\". Nguồn: user_study/responses/*.csv.")
ui.sidebar_controls()
