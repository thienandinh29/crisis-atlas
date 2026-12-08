"""Module 3 · Economic State Space: trạng thái tiền khủng hoảng có tụ lại không?"""

import pandas as pd
import streamlit as st

from crisis_atlas.config import settings
from crisis_atlas.viz import data, ui
from crisis_atlas.viz import map as vmap
from crisis_atlas.viz.colors import PHASE_LABELS_VI
from crisis_atlas.viz.dist_fig import lift_over_k_fig

st.set_page_config(page_title="Economic State Space", layout="wide")


@st.cache_data
def _load(mode: str, per_country: bool):
    return data.load_state_space(mode, per_country), data.load_loadings(mode, per_country), data.load_pca_meta()


st.header("3 · Economic State Space")
mode = ui.get_mode()
per_country = False
c1, c2, c3 = st.columns([2, 2, 3])
with c1:
    layer = st.radio("Lớp hiển thị", list(vmap.LAYERS), format_func=vmap.LAYERS.get, horizontal=True, key="m3_layer")
with c2:
    show_arrows = st.checkbox("Mũi tên loading", value=True, key="m3_arrows")
with c3:
    if mode == "historical":
        per_country = st.checkbox("Chuẩn hóa theo từng nước (thay vì chung)", value=False, key="m3_percountry",
                                  help="Kiểm tra xem bản đồ có phụ thuộc cách chuẩn hóa không. Bản này không có lớp Lift.")
    else:
        st.caption("Blind Replay: chuẩn hóa và PCA fit đến 2005 rồi đóng băng; Lift chỉ dùng láng giềng đã biết kết quả.")
if per_country and layer == "lift":
    st.info("Bản chuẩn hóa theo từng nước chưa tính Lift; chọn lớp Pha hoặc Mật độ.")
    layer = "phase"

ss, loadings, meta = _load(mode, per_country)
key = "historical_percountry" if per_country else mode
explained, trust = meta[key]["explained"], meta[key]["trust"]
st.caption(
    f"Mỗi chấm là một quốc gia–tháng (12 nước, 1995–2024) trong không gian D (ngoại lực hiệu dụng + dễ tổn thương + chống chịu). "
    f"**PC1+PC2 chỉ giữ {sum(explained[:2]):.0%} phương sai; độ tin cậy của bản chiếu 2D là {trust:.2f} (1 = hoàn hảo).** "
    "Khoảng cách trên bản đồ bị bóp méo, vì vậy Lift được tính trên không gian gốc, không phải trên bản chiếu này.")

full = (ss.date.min(), ss.date.max())
a, b = ui.get_time_range()
country = ui.get_country()
names = data.country_names()
months = [d.strftime("%Y-%m") for d in sorted(ss[(ss.country == country) & (ss.date >= a) & (ss.date <= b)].date)]
if months:
    st.session_state.setdefault("map_month", months[-1])
    if st.session_state["map_month"] not in months:
        st.session_state["map_month"] = months[-1]
    st.session_state["_map_month_widget"] = st.session_state["map_month"]
    cm1, cm2 = st.columns([3, 1])
    with cm1:
        st.select_slider(f"Tháng hiện tại của quỹ đạo {names[country]} (trong khoảng đã chọn)", options=months, key="_map_month_widget",
                         on_change=lambda: st.session_state.update(map_month=st.session_state["_map_month_widget"]))
    with cm2:
        tail = st.slider("Độ dài đuôi (tháng)", 6, 60, 24, key="m3_tail")
    current = pd.Timestamp(st.session_state["map_month"] + "-01")
else:
    current, tail = None, 24
if mode == "blind" and current is not None:  # đứng ở tháng hiện tại của quỹ đạo: không thấy tháng sau, không thấy pha chưa biết
    ss = data.state_space_as_of(ss, current)
    st.info(f"**Chế độ Blind Replay: bạn đang đứng ở tháng {current:%Y-%m}.** Bản đồ không có tháng nào sau đó; "
            f"pha của {settings()['labels']['pre_crisis_horizon_months']} tháng gần nhất là \"Chưa biết kết quả\" vì kết cục của chúng chưa xảy ra.")

fig = vmap.state_space_fig(ss, loadings, explained, layer, (a, b), country, current, tail, show_arrows, full)
event = st.plotly_chart(fig, key=f"m3_chart_{mode}_{layer}_{per_country}", on_select="rerun", selection_mode=("points",), width="stretch")
if ui.apply_point_click(event, "m3"):
    st.rerun()
# ngay dưới bản đồ: mức méo của bản chiếu 2D (số cụ thể, để người xem biết bản đồ đáng tin tới đâu)
st.caption(f"**Bản chiếu 2D này:** PC1 giữ {explained[0]:.0%} và PC2 giữ {explained[1]:.0%} phương sai (PC1 + PC2 = {sum(explained[:2]):.0%}; "
           f"phần còn lại nằm ở các chiều không vẽ được). Độ tin cậy láng giềng (trustworthiness, 20 láng giềng) = {trust:.2f}, "
           "trong đó 1 là hoàn hảo: hai điểm gần nhau trên bản đồ có thể không gần nhau trong không gian gốc.")
ui.sidebar_controls()

if not per_country:
    # Lift của nước đang chọn theo thời gian, kèm khoảng qua k; ẩn khi không đủ láng giềng tối thiểu
    min_n = settings()["lift"]["min_neighbors"]
    sc = ss[(ss.country == country) & (ss.date >= a) & (ss.date <= b)]
    n_hidden = int((sc.lift.isna() | (sc.n_cand < min_n)).sum())
    st.markdown(f"**Lift của {names[country]} theo thời gian** (đường = k 20, dải = khoảng qua k 10–50)")
    st.plotly_chart(lift_over_k_fig(sc, current, min_n), key=f"m3_liftk_{mode}_{country}", width="stretch")
    st.caption(f"Lift = tỷ lệ tiền khủng hoảng ở vùng lân cận chia cho tỷ lệ nền (1 = bằng nền), tính trên không gian gốc. "
               f"Dải rộng nghĩa là kết quả đổi nhiều theo số láng giềng k. Lift **bị ẩn** ở {n_hidden} tháng trong khoảng đang chọn "
               f"vì không đủ {min_n} láng giềng đã biết kết quả (ở chế độ blind: mọi tháng trước 2006). "
               "Số liệu mô tả trong mẫu, không phải dự báo. Nguồn: data/processed/state_space_*.csv.")

if current is not None:
    row = ss[(ss.country == country) & (ss.date == current)]
    if len(row):
        r = row.iloc[0]
        left, right = st.columns([3, 2])
        with left:
            lift_txt = "chưa tính (dưới ngưỡng láng giềng tối thiểu hoặc trước 2006 ở chế độ blind)" if pd.isna(r.lift) else \
                f"{r.lift:.2f} (khoảng qua k = 10–50: {r.lift_lo:.2f}–{r.lift_hi:.2f}; tỷ lệ nền π = {r.pi:.3f})"
            st.markdown(f"**{names[country]} · {current:%Y-%m}**  \n"
                        f"Pha: **{PHASE_LABELS_VI[r.phase_3s]}**  \nNeighborhood Lift: {lift_txt}  \n"
                        f"Toạ độ: PC1 = {r.PC1:.2f}, PC2 = {r.PC2:.2f}")
        with right:
            ok = pd.Timestamp(settings()["period"]["replay_start"] + "-01") <= current <= pd.Timestamp("2023-12-01")
            if st.button("Xem tháng này trong Blind Replay", disabled=not ok,
                         help="Blind Replay chỉ phát lại từ 2006-01 đến 2023-12 (cần 12 tháng sau để biết kết quả)."):
                st.session_state["replay_country"], st.session_state["replay_month"] = country, st.session_state["map_month"]
                st.switch_page("pages/5_Blind_Replay.py")

with st.expander("Cách đọc và giới hạn"):
    st.markdown(
        "- **Pha:** màu theo bốn pha (bình thường, tiền khủng hoảng 12 tháng, khủng hoảng, hậu khủng hoảng 6 tháng). Khoảng thời gian chọn ở Module 1 "
        "được tô sáng, phần còn lại mờ đi; nhấp một chấm để chọn quốc gia và tháng.\n"
        "- **Mật độ:** nơi đông điểm. Đông điểm **không** có nghĩa nguy hiểm.\n"
        "- **Lift:** tỷ lệ tiền khủng hoảng ở vùng lân cận so với tỷ lệ nền toàn mẫu (cam > 1, xanh dương < 1). Loại láng giềng cùng nước ±12 tháng, "
        "cùng làn sóng, và các tháng khủng hoảng/hậu khủng hoảng. Đây là số liệu mô tả trong mẫu, không phải dự báo.\n"
        "- **Mũi tên:** hướng của từng biến (đã nhân trọng số nhóm) trên mặt phẳng PC1–PC2; chỉ vẽ 8 biến có loading lớn nhất.\n"
        "- Kết quả ablation cho thấy tiền khủng hoảng chồng lấn mạnh với tháng bình thường trên bản đồ này (xem `reports/ablation.md`).")
