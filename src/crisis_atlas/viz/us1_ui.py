"""Nhiệm vụ US1 của mini user study, dùng chung cho CRISIS ATLAS (trang 5) và baseline (trang 6).

"Trong tháng X, theo kênh Y, 3 nước nào chịu ngoại lực hiệu dụng lớn nhất?"

Hai giao diện dùng cùng câu hỏi, cùng kênh của Module 2, cùng z-score tính đến hết tháng X, cùng cửa sổ hiển thị
60 tháng, cùng cách trả lời, đo giờ và ghi nhật ký. Cách trình bày của mỗi giao diện:
- ATLAS: heatmap nước × tháng của kênh (cột tháng X được tô viền) và bản đồ tại tháng X;
- baseline: biểu đồ 12 đường thông thường (bảng màu định tính 12 màu, chú giải), vạch đứng ở tháng X.
Đáp án (user_study/us1_tasks_key.csv, ngoài git) chỉ được đọc SAU khi người tham gia nộp.
"""

from __future__ import annotations

import time

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from crisis_atlas.analysis import study as study_mod
from crisis_atlas.config import ROOT, settings

from . import data, figures
from .colors import TEXT, style
from .worldmap import choropleth_fig

PRACTICE_ID = "U0 (luyện tập)"
TASK_TYPES = {"US2": "US2 · nước này có bất ổn trong 12 tháng tới?", "US1": "US1 · 3 nước chịu ngoại lực lớn nhất"}
QUESTION_US1 = "Trong tháng {month}, theo kênh \"{channel}\", 3 nước nào chịu ngoại lực hiệu dụng lớn nhất?"


def load_tasks() -> pd.DataFrame | None:
    path = ROOT / "user_study" / "us1_tasks.csv"
    return pd.read_csv(path) if path.exists() else None


def _load_key() -> pd.DataFrame | None:
    path = ROOT / "user_study" / "us1_tasks_key.csv"
    return pd.read_csv(path) if path.exists() else None


def _practice_answer(row) -> list[str]:
    """Đáp án bài luyện tập: 3 nước có z cao nhất ở tháng đó, đúng z người tham gia thấy (bài luyện tập không bí mật)."""
    t = pd.Timestamp(row["month"] + "-01")
    z, _, _ = data.exposure_matrix(data.load_panel(), row["channel"], as_of=t)
    return list(z[t].dropna().sort_values(ascending=False).index[:3])


def _answer(task_id: str, row) -> list[str] | None:
    if task_id == PRACTICE_ID:
        return _practice_answer(row)
    k = _load_key()
    return None if k is None else k[k["task"] == task_id].iloc[0]["answer"].split()


def task_type_selector() -> str:
    st.session_state.setdefault("study_task_type", "US2")
    return st.radio("Loại nhiệm vụ", list(TASK_TYPES), format_func=TASK_TYPES.get, horizontal=True, key="study_task_type")


def window(z: pd.DataFrame, t: pd.Timestamp) -> pd.DataFrame:
    n = settings()["user_study"]["us1"]["window_months"]
    cols = z.columns[(z.columns > t - pd.DateOffset(months=n)) & (z.columns <= t)]
    return z.loc[:, cols]


def lines_fig(zw: pd.DataFrame, names: dict[str, str], t: pd.Timestamp, unit: str) -> go.Figure:
    """Baseline: biểu đồ 12 đường thông thường (bảng màu định tính thông dụng, chú giải bên phải), vạch đứng ở tháng X.

    Bảng ColorBrewer "Paired" có đủ 12 màu khác nhau (bảng mặc định của Plotly chỉ có 10 nên 2 nước sẽ trùng màu). Ghi rõ bảng màu vì nếu
    để trống, Streamlit tự gán bảng màu riêng và đổi màu từng nước giữa giao diện sáng và tối.
    """
    d = zw.T.rename(columns=names).reset_index(names="date").melt(id_vars="date", var_name="Nước", value_name="z")
    fig = px.line(d, x="date", y="z", color="Nước", labels={"date": "", "z": unit}, color_discrete_sequence=px.colors.colorbrewer.Paired)
    fig.add_vline(x=t, line_dash="dot", line_color=TEXT)
    fig.update_layout(height=460, margin=dict(l=10, r=10, t=20, b=10), hovermode="x unified")
    return style(fig)


def us1_task(interface: str, panel: pd.DataFrame, episodes: pd.DataFrame) -> None:
    """Chọn nhiệm vụ (theo sơ đồ 2 × 2 nếu có mã người tham gia), hiển thị dữ liệu, nhận câu trả lời, chấm và ghi nhật ký."""
    names = data.country_names()
    st.session_state.setdefault("participant", "")
    st.session_state.setdefault("replay_log", [])
    tasks = load_tasks()
    if tasks is None:
        st.error("Chưa có user_study/us1_tasks.csv. Chạy: uv run python scripts/select_us1_tasks.py")
        return
    st.session_state["_us1_participant"] = st.session_state["participant"]
    st.text_input("Mã người tham gia (P1–P8)", key="_us1_participant",
                  on_change=lambda: st.session_state.update(participant=st.session_state["_us1_participant"].strip().upper()))
    participant = st.session_state["participant"]
    if not participant:
        st.info("Nhập mã người tham gia (P1–P8, hoặc P0 để luyện tập) rồi nhấn Enter. Chưa có mã thì không hiện ca nào, để người tham gia không thấy trước nhiệm vụ.")
        return
    if study_mod.is_practice(participant):
        pr = study_mod.practice()["us1"]
        tasks = pd.DataFrame([{"task": PRACTICE_ID, "set": "P", "month": pr["month"], "channel": pr["channel"]}])
        st.info("Người điều phối: **bài luyện tập** (không tính điểm, không vào kết quả). Sau khi luyện xong, nhập mã thật của người tham gia.")
        pool = tasks
    else:
        exp = study_mod.expected_set(participant, interface) if participant else None
        pool = tasks
        if participant and exp is None:
            st.warning("Mã người tham gia không có trong sơ đồ P1–P8; hiện tất cả các nhiệm vụ.")
        elif exp:
            pool = tasks[tasks["set"] == exp]
            st.info(f"Người điều phối: {study_mod.plan_text(participant)}. Với giao diện này: bộ **{exp}** ({len(pool)} nhiệm vụ US1).")
    task_id = st.selectbox("Nhiệm vụ", list(pool["task"]), key=f"us1_task_{interface}" + ("_practice" if study_mod.is_practice(participant) else ""))
    row = tasks[tasks["task"] == task_id].iloc[0]
    t, ch = pd.Timestamp(row["month"] + "-01"), row["channel"]
    key = f"us1|{interface}|{task_id}"
    st.session_state.setdefault(f"tshow_{key}", time.time())

    if task_id != PRACTICE_ID and _load_key() is None:
        st.error("Người điều phối: máy này không có user_study/us1_tasks_key.csv nên không chấm được US1. Dừng lại và chạy app từ thư mục "
                 "có file đáp án (thư mục chính của đồ án) trước khi người tham gia trả lời.")
    st.subheader(QUESTION_US1.format(month=row["month"], channel=data.CHANNEL_LABELS[ch]))
    z, raw, expo = data.exposure_matrix(panel, ch, as_of=t)
    zw, rw, ew = window(z, t), window(raw, t), window(expo, t)
    if interface == "atlas":
        eps = episodes[episodes.onset <= t]  # không lộ khởi phát sau tháng X
        half = pd.Timedelta(days=15)
        st.plotly_chart(figures.exposure_fig(zw, rw, ew, eps, names, data.CHANNEL_UNITS[ch], (t - half, t + half), None),
                        key=f"us1_heat_{key}", width="stretch")
        st.plotly_chart(choropleth_fig(z[t], names, row["month"], "z-score", onset=list(eps[eps.onset == t].country)),
                        key=f"us1_map_{key}", width="stretch")
        st.caption("Heatmap: 60 tháng đến hết tháng được hỏi (cột có viền xanh). Bản đồ: đúng tháng được hỏi. Cam = cao, xanh dương = thấp.")
    else:
        st.plotly_chart(lines_fig(zw, names, t, f"z · {data.CHANNEL_UNITS[ch]}"), key=f"us1_lines_{key}", width="stretch")
        st.caption("Mỗi đường là một nước, 60 tháng đến hết tháng được hỏi (vạch chấm). Giá trị càng cao, ngoại lực càng lớn.")

    done = st.session_state.get(f"revealed_{key}", False)
    st.divider()
    ca, cb, cc = st.columns([3, 2, 1])
    pick = ca.multiselect("Chọn đúng 3 nước", data.core_countries(), format_func=lambda c: f"{names[c]} ({c})", max_selections=3,
                          key=f"pick_{key}", disabled=done)
    conf = cb.slider("Độ tự tin (1–5)", 1, 5, 3, key=f"conf_{key}", disabled=done)
    if cc.button("Nộp", disabled=(len(pick) != 3) or done, key=f"submit_{key}"):
        answer = set(_answer(task_id, row) or [])
        score = len(set(pick) & answer)
        st.session_state[f"revealed_{key}"] = True
        st.session_state["replay_log"].append({
            "participant": participant, "interface": interface, "case": task_id, "mark": " ".join(sorted(pick)),
            "confidence": conf, "truth_unstable": None, "correct": score == 3, "score": score,
            "seconds": round(time.time() - st.session_state[f"tshow_{key}"], 1), "kind": "US1"})
        st.rerun()
    if done:
        ans = _answer(task_id, row)
        mine = next((r for r in reversed(st.session_state["replay_log"]) if r["kind"] == "US1" and r["case"] == task_id
                     and r["interface"] == interface), None)
        if ans is None:
            st.warning("Không có file đáp án user_study/us1_tasks_key.csv trên máy này nên không chấm được.")
        else:
            st.success("Đáp án: " + ", ".join(f"{names[c]} ({c})" for c in ans))
        if mine:
            st.info(f"Bạn chọn: **{mine['mark']}** · đúng **{mine['score']}/3** · {mine['seconds']} giây")
