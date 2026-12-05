"""Before / After: từng cặp trước/sau, mỗi cặp sửa một lỗi thiết kế theo một nguyên tắc; bảng quyết định ở cuối trang."""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis import fingerprint as fp
from crisis_atlas.config import settings
from crisis_atlas.viz import beforeafter as ba
from crisis_atlas.viz import data, figures, ui
from crisis_atlas.viz.fingerprint import fingerprint_fig

st.set_page_config(page_title="Before / After", layout="wide")


@st.cache_data
def _load():
    spec = data.load_spectrum()
    eps = data.load_episodes(3.0)
    return data.load_panel(), eps, ba.load_fx(), spec, data.onset_counts(eps, pd.DatetimeIndex(spec["date"]))


@st.cache_data
def _fingerprint_windows():
    episodes = pd.read_csv(data.ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])
    ep = episodes[(episodes.k == 3.0) & episodes.country.isin(data.core_countries())]
    return fp.event_windows(fp.build_metric_frame(), ep, k=3.0)


panel, episodes, fxr, spec, onsets = _load()
names = data.country_names()
channels = list(settings()["transmission_channels"])
SOURCE = "Nguồn: data/processed (IMF, FRED, BIS, World Bank, Caldara–Iacoviello, Chinn–Ito); xử lý: CRISIS ATLAS."


def pair_header(key: str, n: int) -> None:
    p = ba.PAIRS[key]
    st.subheader(f"Cặp {n} · {p['title']}")
    st.markdown(f"**Lỗi được sửa:** {p['error']}  \n**Nguyên tắc:** {p['principle']}")


st.header("Before / After")
st.caption("Mỗi cặp vẽ CÙNG dữ liệu bằng CÙNG hàm vẽ, chỉ đổi đúng một quyết định thiết kế, nên khác biệt là do thiết kế. "
           "Bảng cuối trang liệt kê mọi quyết định thiết kế và lý do.")

# ---- cặp 1
pair_header("fx_vs_matrix", 1)
st.markdown("**Trước** · 12 đường tỷ giá chồng nhau (mặc định của Plotly)")
log_axis = st.checkbox("Thử trục log", value=False, key="ba_log",
                       help="Trục log giúp đọc được nhiều nước hơn nhưng vẫn là 12 đường chồng nhau.")
st.plotly_chart(ba.default_fx_fig(fxr, names, log_axis), key="ba_before", width="stretch")
st.caption("Tỷ giá nội tệ/USD, 1995-01 = 100 (tăng = đồng tiền mất giá). " + SOURCE)
st.markdown("**Sau** · Exposure Matrix (Module 2)")
ch = st.radio("Kênh", channels, format_func=data.CHANNEL_LABELS.get, horizontal=True, key="ba_channel")
z, raw, expo = data.exposure_matrix(panel, ch)
st.plotly_chart(figures.exposure_fig(z, raw, expo, episodes, names, data.CHANNEL_UNITS[ch], ui.get_time_range(), ui.get_country()),
                key=f"ba_after_{ch}", width="stretch")
st.caption("Ngoại lực hiệu dụng, z-score (cam = cao, xanh dương = thấp); chấm trắng = tháng khởi phát khủng hoảng 3σ. " + SOURCE)
st.divider()

# ---- cặp 2
pair_header("monthly_vs_12m", 2)
st.markdown("**Trước** · thay đổi theo tháng")
st.plotly_chart(figures.force_spectrum_fig(ba.monthly_spectrum(spec, panel), onsets, row_labels=ba.MONTHLY_LABELS),
                key="ba_m1_before", width="stretch")
st.markdown("**Sau** · thay đổi 12 tháng (Module 1)")
st.plotly_chart(figures.force_spectrum_fig(spec, onsets), key="ba_m1_after", width="stretch")
st.caption("z-score trên toàn lịch sử 1995–2024; VIX và GPR ở dạng mức trong cả hai bản. " + SOURCE)
st.divider()

# ---- cặp 3
pair_header("legend_vs_labels", 3)
win = _fingerprint_windows()
waves = list(settings()["waves"]) + ["none"]
label = "Ngoại lực hiệu dụng (5 kênh, z)"
st.markdown("**Trước** · chú giải tách rời")
st.plotly_chart(fingerprint_fig(win, "channels", waves, label, direct_labels=False), key="ba_m4_before", width="stretch")
st.markdown("**Sau** · nhãn trực tiếp (Module 4)")
st.plotly_chart(fingerprint_fig(win, "channels", waves, label, direct_labels=True), key="ba_m4_after", width="stretch")
st.caption("Trung vị theo làn sóng của 5 kênh ngoại lực hiệu dụng (z), từ −24 đến +12 tháng quanh khởi phát 3σ. " + SOURCE)
st.divider()

# ---- cặp 4
pair_header("red_overload", 4)
z, raw, expo = data.exposure_matrix(panel, "risk_aversion")
st.markdown("**Trước** · thang đỏ–xanh dương (RdBu)")
st.plotly_chart(figures.exposure_fig(z, raw, expo, episodes, names, data.CHANNEL_UNITS["risk_aversion"],
                                     colorscale=ba.LEGACY_DIVERGING), key="ba_red_before", width="stretch")
st.markdown("**Sau** · thang xanh dương–cam (HSL); đỏ sẫm chỉ còn cho khủng hoảng và ngưỡng 3σ")
st.plotly_chart(figures.exposure_fig(z, raw, expo, episodes, names, data.CHANNEL_UNITS["risk_aversion"]),
                key="ba_red_after", width="stretch")
st.caption("Kênh VIX × mức mở cửa vốn, z-score. " + SOURCE)
ui.sidebar_controls()
st.divider()

st.subheader("Mọi quyết định thiết kế và lý do")
st.table(pd.DataFrame(ba.DECISIONS, columns=["Lỗi của bản trước", "Quyết định thiết kế", "Lý do"])
         .set_index("Lỗi của bản trước"))  # st.table xuống dòng, không cắt chữ như st.dataframe
