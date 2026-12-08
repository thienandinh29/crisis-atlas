"""Phần giao diện dùng chung của Blind Replay (CRISIS ATLAS) và baseline: chọn ca, trả lời, mở kết quả, nhật ký.

Hai giao diện dùng đúng một đoạn mã này nên câu hỏi, cách ẩn tương lai, thang tự tin, cách đo thời gian và nhật ký giống hệt nhau;
chỉ phần hiển thị dữ liệu (tab) là khác.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np
import pandas as pd
import streamlit as st

from crisis_atlas.analysis import replay as rp
from crisis_atlas.analysis import study as study_mod

from . import data
from . import replay as vr
from .colors import PHASE_LABELS_VI

QUESTION = ("Theo bạn, trong 12 tháng tới nước này có bị áp lực ngoại hối nghiêm trọng "
            "(EMP vượt ngưỡng 3σ) không?")


@dataclass
class Case:
    country: str
    month: str
    label: str
    key: str
    study: bool
    case_id: str | None
    participant: str
    interface: str


def _mirror(plain: str, widget: str) -> None:
    st.session_state[widget] = st.session_state[plain]


def select_case(rd: rp.ReplayData, interface: str) -> Case | None:
    """Chế độ nghiên cứu (ẩn nước/năm, ca lấy từ user_study/cases.csv) hoặc chế độ tự do (chọn nước và tháng)."""
    months = rp.eligible_months()
    names = data.country_names()
    for k, v in (("replay_country", "TUR"), ("replay_month", "2018-02"), ("study_mode", False), ("participant", ""), ("replay_log", [])):
        st.session_state.setdefault(k, v)

    _mirror("study_mode", "_rp_study")
    st.checkbox("Chế độ nghiên cứu: ẩn tên nước và năm", key="_rp_study",
                on_change=lambda: st.session_state.update(study_mode=st.session_state["_rp_study"]))
    study = st.session_state["study_mode"]
    participant, case_id = st.session_state["participant"], None

    if study:
        cases = study_mod.load_cases()
        if cases is None:
            st.error("Chưa có user_study/cases.csv. Chạy: uv run python scripts/select_cases.py")
            return None
        _mirror("participant", "_rp_participant")
        st.text_input("Mã người tham gia (P1–P8)", key="_rp_participant",
                      on_change=lambda: st.session_state.update(participant=st.session_state["_rp_participant"].strip().upper()))
        participant = st.session_state["participant"]
        if not participant:
            st.info("Nhập mã người tham gia (P1–P8, hoặc P0 để luyện tập) rồi nhấn Enter. Chưa có mã thì không hiện ca nào, để người tham gia không thấy trước nhiệm vụ.")
            return None
        if study_mod.is_practice(participant):
            pr = study_mod.practice()["us2"]
            st.info("Người điều phối: **bài luyện tập** (không tính điểm, không vào kết quả). Sau khi luyện xong, nhập mã thật của người tham gia.")
            country, month, case_id, label = pr["country"], pr["month"], "LUYỆN TẬP", "Ca luyện tập"
            return _make_case(months, country, month, label, True, case_id, participant, interface)
        exp = study_mod.expected_set(participant, interface) if participant else None
        pool = cases
        if participant and exp is None:
            st.warning("Mã người tham gia không có trong sơ đồ P1–P8; hiện tất cả các ca.")
        elif exp:
            pool = cases[cases["set"] == exp]
            st.info(f"Người điều phối: {study_mod.plan_text(participant)}. Với giao diện này: bộ **{exp}** ({len(pool)} ca).")
        case_id = st.selectbox("Ca", list(pool["case"]), key="rp_case")
        row = cases[cases["case"] == case_id].iloc[0]
        country, month, label = row["country"], row["month"], f"Ca {case_id}"
    else:
        c1, c2, c3 = st.columns([2, 4, 3])
        _mirror("replay_country", "_rp_country")
        _mirror("replay_month", "_rp_month")
        with c1:
            st.selectbox("Quốc gia", data.core_countries(), format_func=lambda c: f"{names[c]} ({c})", key="_rp_country",
                         on_change=lambda: st.session_state.update(replay_country=st.session_state["_rp_country"]))
        with c2:
            st.select_slider("Tháng khóa (từ 2006-01; cần 12 tháng sau để biết kết quả)", options=months, key="_rp_month",
                             on_change=lambda: st.session_state.update(replay_month=st.session_state["_rp_month"]))
        with c3:
            kind = st.radio("Ca ngẫu nhiên", ["Đại diện", "Cân bằng 50% tiền khủng hoảng"], horizontal=True, key="rp_kind")
            b1, b2 = st.columns(2)
            if b1.button("Rút ngẫu nhiên"):
                rng = np.random.default_rng()
                d = rd.df[rd.df.date.dt.strftime("%Y-%m").isin(months) & rd.df.y12_3s.notna()]
                pool = d[d.phase_3s == ("pre" if rng.random() < 0.5 else "normal")] if kind.startswith("Cân") else d
                pick = pool.iloc[int(rng.integers(len(pool)))]
                st.session_state["replay_country"], st.session_state["replay_month"] = pick.country, pick.date.strftime("%Y-%m")
                st.rerun()
            if b2.button("Ca mở màn (TUR 2018-02)"):
                st.session_state["replay_country"], st.session_state["replay_month"] = "TUR", "2018-02"
                st.rerun()
        country, month = st.session_state["replay_country"], st.session_state["replay_month"]
        label = f"{names[country]} · {month}"
    return _make_case(months, country, month, label, study, case_id, participant, interface)


def _make_case(months, country, month, label, study, case_id, participant, interface) -> Case | None:
    if month not in months:
        st.error(f"Tháng {month} ngoài phạm vi phát lại ({months[0]} → {months[-1]}).")
        return None
    key = f"{interface}|{country}|{month}"
    st.session_state.setdefault(f"tshow_{key}", time.time())  # bắt đầu tính giờ khi ca hiện lần đầu
    st.subheader(label if not study else f"{label} (tên nước và năm được ẩn)")
    return Case(country, month, label, key, study, case_id, participant, interface)


def answer_and_reveal(rd: rp.ReplayData, case: Case, i: int) -> None:
    key = case.key
    revealed = st.session_state.get(f"revealed_{key}", False)
    st.divider()
    st.markdown(f"**{QUESTION}**")
    ca, cb, cc = st.columns([2, 2, 1])
    mark = ca.radio("Đánh giá", ["—", "Bất ổn", "Ổn"], horizontal=True, key=f"mark_{key}", disabled=revealed)
    conf = cb.slider("Độ tự tin (1–5)", 1, 5, 3, key=f"conf_{key}", disabled=revealed)
    if cc.button("Mở kết quả", disabled=(mark == "—") or revealed, key=f"open_{key}"):
        rv = rp.reveal(rd, i)
        truth = rv["y12"] > 0
        st.session_state[f"revealed_{key}"] = True
        st.session_state["replay_log"].append({
            "participant": case.participant if case.study else "", "interface": case.interface,
            "case": case.case_id if case.study else f"{case.country} {case.month}",
            "mark": mark, "confidence": conf, "truth_unstable": bool(truth), "correct": (mark == "Bất ổn") == bool(truth),
            "seconds": round(time.time() - st.session_state[f"tshow_{key}"], 1),
            "kind": "trong đợt" if rv["in_episode_onset"] is not None else
                    ("bỏ sót" if (truth and mark == "Ổn") else ("báo động giả" if (not truth and mark == "Bất ổn") else "đúng"))})
        st.rerun()
    if revealed:
        rv = rp.reveal(rd, i)
        truth = rv["y12"] > 0
        mine = next((r for r in reversed(st.session_state["replay_log"]) if r["interface"] == case.interface
                     and r["case"] == (case.case_id if case.study else f"{case.country} {case.month}")), None)
        if rv["in_episode_onset"] is not None:
            when = "" if case.study else f" khởi phát tháng {rv['in_episode_onset']:%Y-%m}"
            st.warning(f"**Tháng này thuộc đợt{when}:** nước này đang ở trong một đợt áp lực ngoại hối nghiêm trọng. "
                       "Nhãn 12 tháng chỉ đếm đợt MỚI nên không áp dụng cho tháng đang trong đợt.")
        elif truth:
            when = f" Khởi phát ở tháng {rv['onset']:%Y-%m}." if (rv["onset"] is not None and not case.study) else ""
            st.error(f"**Có khủng hoảng:** EMP vượt ngưỡng 3σ trong 12 tháng sau.{when}")
        else:
            st.success("**Không có khủng hoảng** trong 12 tháng sau (EMP không vượt ngưỡng 3σ).")
        if mine:
            st.info(f"Bạn chọn: **{mine['mark']}** · kết quả: **{mine['kind']}** · {mine['seconds']} giây")
        st.plotly_chart(vr.reveal_fig(rv["future"], rv["onset"], case.study), key=f"reveal_{key}", width="stretch")
        if not case.study:
            st.caption(f"Pha của tháng này theo nhãn: {PHASE_LABELS_VI[rv['phase']]}. Làn sóng: {rv['wave']}.")


def session_log(study: bool) -> None:
    log = pd.DataFrame(st.session_state["replay_log"])
    if log.empty:
        return
    st.subheader("Nhật ký phiên")
    us1 = log[log.kind == "US1"]
    us2 = log[log.kind != "US1"]
    scored = us2[us2.kind != "trong đợt"]
    parts = []
    if len(us2):
        acc = f"{scored.correct.mean():.0%}" if len(scored) else "—"
        parts.append(f"US2: {len(us2)} ca · đúng {acc} · báo động giả {int((us2.kind == 'báo động giả').sum())} "
                     f"· bỏ sót {int((us2.kind == 'bỏ sót').sum())}"
                     + (f" · {int((us2.kind == 'trong đợt').sum())} ca ở tháng đang trong đợt (không chấm)" if len(scored) < len(us2) else ""))
    if len(us1):
        parts.append(f"US1: {len(us1)} nhiệm vụ · trung bình {us1['score'].mean():.1f}/3 nước đúng")
    st.caption(" | ".join(parts))
    st.dataframe(log.drop(columns=["truth_unstable"]) if study else log, hide_index=True, width="stretch")
    st.download_button("Tải nhật ký (CSV)", log.to_csv(index=False).encode("utf-8-sig"), "replay_log.csv", "text/csv")
