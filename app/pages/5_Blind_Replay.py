"""Module 5 · Blind Replay: nếu đứng ở quá khứ, ta có nhận ra không?"""

import time

import numpy as np
import pandas as pd
import streamlit as st

from crisis_atlas.analysis import replay as rp
from crisis_atlas.config import ROOT
from crisis_atlas.viz import data, ui
from crisis_atlas.viz import map as vmap
from crisis_atlas.viz import replay as vr
from crisis_atlas.viz.colors import PHASE_LABELS_VI

st.set_page_config(page_title="Blind Replay", layout="wide")


@st.cache_resource
def _rd():
    return rp.load_replay_data()


rd = _rd()
months = rp.eligible_months()
names = data.country_names()
cases_path = ROOT / "user_study" / "cases.csv"

st.header("5 · Blind Replay")
st.caption("Nếu đứng ở quá khứ, ta có nhận ra không? Bạn đứng ở một tháng đã khóa và chỉ thấy dữ liệu có đến hết tháng đó "
           "(bản đồ dùng PCA fit đến hết 2005 rồi đóng băng). Hãy tự phán đoán trước khi mở kết quả. "
           "Đây là **pseudo-real-time**: không có dữ liệu theo từng phiên bản công bố, nên chỉ che tương lai chứ không tái hiện đúng số liệu lúc đó.")

st.session_state.setdefault("replay_country", "TUR")
st.session_state.setdefault("replay_month", "2018-02")
st.session_state.setdefault("replay_log", [])

study = st.checkbox("Chế độ nghiên cứu: ẩn tên nước và năm", value=False, key="rp_study")
cases = pd.read_csv(cases_path) if cases_path.exists() else None
if study:
    if cases is None:
        st.error("Chưa có user_study/cases.csv. Chạy: uv run python scripts/select_cases.py")
        st.stop()
    case_id = st.selectbox("Ca", list(cases["case"]), key="rp_case")
    row = cases[cases["case"] == case_id].iloc[0]
    country, month = row["country"], row["month"]
    label = f"Ca {case_id}"
else:
    c1, c2, c3 = st.columns([2, 4, 3])
    st.session_state["_rp_country"] = st.session_state["replay_country"]
    st.session_state["_rp_month"] = st.session_state["replay_month"]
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
            if kind.startswith("Cân"):
                pool = d[d.phase_3s == ("pre" if rng.random() < 0.5 else "normal")]
            else:
                pool = d
            pick = pool.iloc[int(rng.integers(len(pool)))]
            st.session_state["replay_country"], st.session_state["replay_month"] = pick.country, pick.date.strftime("%Y-%m")
            st.rerun()
        if b2.button("Ca mở màn (TUR 2018-02)"):
            st.session_state["replay_country"], st.session_state["replay_month"] = "TUR", "2018-02"
            st.rerun()
    country, month = st.session_state["replay_country"], st.session_state["replay_month"]
    label = f"{names[country]} · {month}"
if month not in months:
    st.error(f"Tháng {month} ngoài phạm vi phát lại ({months[0]} → {months[-1]}).")
    st.stop()

i = rp.row_index(rd, country, month)
key = f"{country}|{month}"
st.session_state.setdefault(f"tshow_{key}", time.time())
revealed = st.session_state.get(f"revealed_{key}", False)

st.subheader(label if not study else f"{label} (tên nước và năm được ẩn)")
tab1, tab2, tab3 = st.tabs(["Chuỗi thời gian", "Bản đồ trạng thái", "Giai đoạn tương tự"])
with tab1:
    st.plotly_chart(vr.series_fig(rp.history(rd, i), study), key=f"rp_series_{key}", width="stretch")
with tab2:
    meta = data.load_pca_meta()["blind"]
    ss = rp.map_view(rd, i)
    fig = vmap.state_space_fig(ss, pd.DataFrame(), meta["explained"], "phase", None, country, ss.date.max(), 24, False, None, anonymize=study)
    st.plotly_chart(fig, key=f"rp_map_{key}", width="stretch")
    lf = rp.current_lift(rd, i)
    if pd.notna(lf["lift"]):
        st.markdown(f"**Neighborhood Lift ở tháng này: {lf['lift']:.2f}** (khoảng qua k = 10–50: {lf['lo']:.2f}–{lf['hi']:.2f}; "
                    f"tỷ lệ nền π = {lf['pi']:.3f}; chỉ dùng láng giềng đã biết kết quả). 1 = bằng tỷ lệ nền.")
    st.caption("Chấm xám là các tháng chưa biết kết quả (12 tháng gần nhất). Đây là số liệu mô tả vùng lân cận trong quá khứ, không phải dự báo.")
with tab3:
    an = rp.analog_table(rd, i)
    show = pd.DataFrame({
        "Giai đoạn": [f"Nước {chr(65 + n)}, cách đây {m} tháng" if study else f"{names[c]} {d:%Y-%m}"
                      for n, (c, d, m) in enumerate(zip(an.country, an.date, an.months_ago, strict=True))],
        "Khoảng cách (không gian gốc)": an.distance.round(2),
        "Khởi phát khủng hoảng trong 12 tháng sau đó?": an.outcome})
    st.dataframe(show, hide_index=True, width="stretch")
    st.caption("5 giai đoạn lịch sử gần nhất, mỗi nước một giai đoạn, chỉ lấy từ những tháng đã biết kết quả; cùng quy tắc loại láng giềng như Lift "
               "(không lấy cùng nước trong ±12 tháng, cùng làn sóng, hay tháng khủng hoảng/hậu khủng hoảng).")

st.divider()
st.markdown("**Theo bạn, trong 12 tháng tới nước này có bị áp lực ngoại hối nghiêm trọng (EMP vượt ngưỡng 3σ) không?**")
ca, cb, cc = st.columns([2, 2, 1])
mark = ca.radio("Đánh giá", ["—", "Bất ổn", "Ổn"], horizontal=True, key=f"mark_{key}", disabled=revealed)
conf = cb.slider("Độ tự tin (1–5)", 1, 5, 3, key=f"conf_{key}", disabled=revealed)
if cc.button("Mở kết quả", disabled=(mark == "—") or revealed, key=f"open_{key}"):
    rv = rp.reveal(rd, i)
    truth = rv["y12"] > 0
    st.session_state[f"revealed_{key}"] = True
    st.session_state["replay_log"].append({
        "case": (case_id if study else f"{country} {month}"), "mark": mark, "confidence": conf,
        "truth_unstable": bool(truth), "correct": (mark == "Bất ổn") == bool(truth),
        "seconds": round(time.time() - st.session_state[f"tshow_{key}"], 1),
        "kind": "bỏ sót" if (truth and mark == "Ổn") else ("báo động giả" if (not truth and mark == "Bất ổn") else "đúng")})
    st.rerun()

if revealed:
    rv = rp.reveal(rd, i)
    truth = rv["y12"] > 0
    last = st.session_state["replay_log"][-1] if st.session_state["replay_log"] else None
    if truth:
        when = f" Khởi phát ở tháng {rv['onset']:%Y-%m}." if (rv["onset"] is not None and not study) else ""
        st.error(f"**Có khủng hoảng:** EMP vượt ngưỡng 3σ trong 12 tháng sau.{when}")
    else:
        st.success("**Không có khủng hoảng** trong 12 tháng sau (EMP không vượt ngưỡng 3σ).")
    if last:
        st.info(f"Bạn chọn: **{st.session_state.get(f'mark_{key}')}** · kết quả: **{last['kind']}** · {last['seconds']} giây")
    st.plotly_chart(vr.reveal_fig(rv["future"], rv["onset"], study), key=f"rp_reveal_{key}", width="stretch")
    if not study:
        st.caption(f"Pha của tháng này theo nhãn: {PHASE_LABELS_VI[rv['phase']]}. Làn sóng: {rv['wave']}.")

log = pd.DataFrame(st.session_state["replay_log"])
if len(log):
    st.subheader("Nhật ký phiên")
    acc = log.correct.mean()
    st.caption(f"{len(log)} ca · đúng {acc:.0%} · báo động giả {int((log.kind == 'báo động giả').sum())} · bỏ sót {int((log.kind == 'bỏ sót').sum())}")
    st.dataframe(log if not study else log.drop(columns=["truth_unstable"]), hide_index=True, width="stretch")
    st.download_button("Tải nhật ký (CSV)", log.to_csv(index=False).encode("utf-8-sig"), "replay_log.csv", "text/csv")

ui.sidebar_controls()
