"""Đáp ứng User Stories: tiêu chí của từng story → module → mức đáp ứng → bằng chứng; kết quả user study (mô tả) khi đã có."""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis import study
from crisis_atlas.config import FIGURES_DIR
from crisis_atlas.viz import stories, ui

st.set_page_config(page_title="Đáp ứng User Stories", layout="wide")

st.header("Đáp ứng User Stories")
st.caption("Mỗi tiêu chí lấy từ chính câu chữ của story. \"Đủ\" là có module trả lời được và có bằng chứng; \"Một phần\" là trả lời được "
           "nhưng có giới hạn nói rõ; \"Chưa đánh giá\" là phần chờ kết quả user study.")

for sid, s in stories.USER_STORIES.items():
    rows = stories.EVALUATION[sid]
    n_full = sum(r[2] == "Đủ" for r in rows)
    st.subheader(f"{sid} ({s['level']}): {n_full}/{len(rows)} tiêu chí đủ, "
                 f"{sum(r[2] == 'Một phần' for r in rows)} một phần, {sum(r[2] == 'Chưa đánh giá' for r in rows)} chờ user study")
    st.markdown(f"> {s['text']}")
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
