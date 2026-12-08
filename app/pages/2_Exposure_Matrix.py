"""Module 2 · Exposure Matrix: ai hứng đòn nặng nhất, qua kênh nào?"""

import pandas as pd
import streamlit as st

from crisis_atlas.config import settings
from crisis_atlas.viz import data, figures, ui
from crisis_atlas.viz.worldmap import choropleth_fig

st.set_page_config(page_title="Exposure Matrix", layout="wide")


@st.cache_data
def _load():
    return data.load_panel(), data.load_episodes(3.0), data.emp_ratio_matrix()


panel, episodes, emp_ratio = _load()
names = data.country_names()
channels = list(settings()["transmission_channels"])
now = ui.blind_now()
if now is not None:  # Blind Replay: đứng ở tháng `now`, chuẩn hóa đóng băng đến calibration_end, không có gì sau `now`
    episodes = episodes[episodes.onset <= now]
    emp_ratio = emp_ratio.loc[:, emp_ratio.columns <= now]


def _z(ch: str):
    return data.exposure_matrix(panel, ch, as_of=now, frozen=now is not None)


st.header("2 · Exposure Matrix")
st.caption("Ai hứng đòn nặng nhất, qua kênh nào? Cùng một cú sốc toàn cầu nhưng màu khác nhau theo hàng, vì mỗi nước phơi nhiễm khác nhau. "
           "Mỗi tab là một kênh trong ma trận truyền dẫn; chấm trắng viền đen là tháng khởi phát khủng hoảng (3σ). "
           "Ô đậm là ngoại lực hiệu dụng cao (cam) hoặc thấp (xanh dương) so với mọi nước-tháng của cùng kênh.")
if now is not None:
    st.info(f"**Chế độ Blind Replay: bạn đang đứng ở tháng {now:%Y-%m}.** Không hiện tháng nào sau đó, kể cả các đợt khởi phát. "
            f"Z-score chuẩn hóa trên 1995 → {data.calibration_end():%Y-%m} rồi đóng băng. Đổi tháng đứng bằng thanh \"Đến tháng\" ở thanh bên.")

tabs = st.tabs([data.CHANNEL_LABELS[c] for c in channels])
changed = False
for ch, tab in zip(channels, tabs, strict=True):
    with tab:
        z, raw, expo = _z(ch)
        st.markdown(f"**Cơ chế:** {settings()['transmission_channels'][ch]['mechanism']}")
        fig = figures.exposure_fig(z, raw, expo, episodes, names, data.CHANNEL_UNITS[ch],
                                   ui.get_time_range(), ui.get_country())
        ev = st.plotly_chart(fig, key=f"m2_{ch}", on_select="rerun", selection_mode=("box", "points"), width="stretch")
        changed = ui.apply_selection(ev, f"m2_{ch}", set_country=True) or changed

# ---------------------------------------------------------------- bản đồ (cùng khoảng thời gian và quốc gia dùng chung)
a, b = ui.get_time_range()
months = [d.strftime("%Y-%m") for d in pd.date_range(a, b, freq="MS")]
if len(months) > 1:
    st.session_state.setdefault("m2_map_month", months[-1])
    if st.session_state["m2_map_month"] not in months:
        st.session_state["m2_map_month"] = months[-1]
    st.session_state["_m2_map_widget"] = st.session_state["m2_map_month"]
    mc1, mc2 = st.columns([3, 2])
    with mc1:
        st.select_slider("Tháng trên bản đồ (trong khoảng đã chọn)", options=months, key="_m2_map_widget",
                         on_change=lambda: st.session_state.update(m2_map_month=st.session_state["_m2_map_widget"]))
    with mc2:
        qty = st.selectbox("Đại lượng", [*channels, "emp"], key="m2_map_qty",
                           format_func=lambda k: "EMP / ngưỡng 3σ (1 = chạm ngưỡng)" if k == "emp" else data.CHANNEL_LABELS[k])
    month = st.session_state["m2_map_month"]
else:
    month = months[0]
    qty = st.selectbox("Đại lượng", [*channels, "emp"], key="m2_map_qty",
                       format_func=lambda k: "EMP / ngưỡng 3σ (1 = chạm ngưỡng)" if k == "emp" else data.CHANNEL_LABELS[k])
t = pd.Timestamp(month + "-01")
if qty == "emp":
    vals = emp_ratio[t]
    extra = pd.Series("<br>1 = EMP chạm ngưỡng 3σ của nước đó", index=vals.index)
    cb_title, what = "EMP / ngưỡng 3σ", "chỉ số áp lực ngoại hối EMP so với ngưỡng 3σ"
else:
    zq, rawq, expoq = _z(qty)
    vals = zq[t]
    extra = pd.Series([f"<br>ngoại lực = {rawq.at[c, t]:.3g}<br>phơi nhiễm = {expoq.at[c, t]:.3g}" for c in vals.index], index=vals.index)
    cb_title, what = "z-score", f"ngoại lực hiệu dụng kênh {data.CHANNEL_LABELS[qty]}"
on_now = sorted(episodes[episodes.onset == t].country)
top = vals.idxmax()
finding = f"Bản đồ {month}: {names[top]} có {what} cao nhất trong 12 nước ({vals[top]:+.1f})"
finding += f"; {', '.join(names[c] for c in on_now)} khởi phát khủng hoảng 3σ trong tháng này" if on_now else "; không nước nào khởi phát trong tháng này"
st.subheader(finding)
map_ev = st.plotly_chart(choropleth_fig(vals, names, month, cb_title, extra, on_now, ui.get_country()), key=f"m2_map_{qty}",
                         on_select="rerun", selection_mode=("points",), width="stretch")
changed = ui.apply_country_click(map_ev, "m2_map") or changed
st.caption("Màu theo mã ISO-3 của 12 nước (cam = cao, xanh dương = thấp, thang giống các heatmap phía trên); nước xám nằm ngoài phân tích. "
           "Viền đỏ sẫm = có khởi phát khủng hoảng 3σ trong đúng tháng này; viền xanh = quốc gia đang chọn: **bấm một nước để chọn nước đó, "
           "heatmap phía trên sẽ tô sáng hàng của nước đó** (nên bấm vào mã nước, không kéo chuột). Bản đồ vẽ từ ranh giới Natural Earth 110m đóng gói trong repo nên không cần mạng. "
           "Nguồn: data/processed/panel.csv, labels.csv; ranh giới: Natural Earth (public domain).")

# ---------------------------------------------------------------- US1: nước nào dễ tổn thương nhất ở tháng đang xem
wcfg = settings()["us1_watch"]
st.subheader(f"Danh sách theo dõi ở tháng {month}: nước nào chịu ngoại lực lớn ở nhiều kênh nhất?")
watch = data.vulnerability_table({ch: _z(ch)[0] for ch in channels}, t, names)
n_top, which = f"Số kênh trong top {wcfg['top']}", f"Các kênh trong top {wcfg['top']}"
st.dataframe(watch, hide_index=True, width="stretch")
lead = watch.iloc[0]
st.caption(f"Mỗi ô: áp lực dương trung bình (z) của kênh đó trong {wcfg['window_months']} tháng tính đến hết {month}; không dùng tháng nào sau đó. "
           f"Xếp theo số kênh mà nước nằm trong {wcfg['top']} nước đầu, rồi theo thứ hạng trung bình; không so z giữa các kênh vì mỗi kênh một thang. "
           f"Đầu bảng: {lead['Nước']} ({lead[n_top]} kênh: {lead[which]}). "
           "Đây là áp lực đang có, **không phải xác suất khủng hoảng**: đồ án chỉ mô tả, không dự báo. "
           "Dùng làm danh sách cần xem kỹ, rồi đối chiếu Module 3 và Blind Replay cho từng nước.")
if changed:
    st.rerun()
ui.sidebar_controls()

a, b = ui.get_time_range()
st.subheader(f"Khoảng đang chọn: {a:%Y-%m} → {b:%Y-%m}")
cols = st.columns(len(channels))
for ch, col in zip(channels, cols, strict=True):
    z, _, _ = _z(ch)
    with col:
        st.markdown(f"**{data.CHANNEL_LABELS[ch]}**")
        st.caption("3 nước chịu áp lực lớn nhất trong khoảng chọn")
        st.dataframe(figures.top_exposed(z, (a, b), names), hide_index=True, width="stretch")

with st.expander("Cách đọc và giới hạn"):
    st.markdown(
        "- Ngoại lực hiệu dụng = lực toàn cầu của tháng × mức phơi nhiễm **đã công bố** (trễ 12–18 tháng); đây là chỉ báo áp lực theo giả thuyết, "
        "không phải hệ số nhân quả.\n"
        "- Tab giá dầu: nước nhập khẩu ròng nhiên liệu và nước xuất khẩu có dấu ngược nhau (xuất khẩu ròng thì giá dầu tăng là lợi).\n"
        "- Nợ ngắn hạn của Hàn Quốc, Malaysia, Chile lấy từ số liệu ngân hàng BIS (hẹp hơn định nghĩa của World Bank), "
        "nên hai kênh Fed và USD của ba nước này kém chắc chắn hơn.\n"
        "- Chọn một ô hoặc một hàng để đổi quốc gia đang chọn (viền xanh); kéo hộp để đổi khoảng thời gian.")
