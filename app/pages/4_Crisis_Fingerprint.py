"""Module 4 · Crisis Fingerprint: các làn sóng khủng hoảng giống hay khác nhau?"""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis import fingerprint as fp
from crisis_atlas.config import settings
from crisis_atlas.viz import data, ui
from crisis_atlas.viz.fingerprint import fingerprint_fig, severity_fig

st.set_page_config(page_title="Crisis Fingerprint", layout="wide")


@st.cache_data
def _frame():
    return fp.build_metric_frame()


@st.cache_data
def _episodes():
    return pd.read_csv(data.ROOT / "reports" / "emp_episodes.csv", parse_dates=["onset", "end", "peak_month"])


st.header("4 · Crisis Fingerprint")
st.caption("Các làn sóng khủng hoảng giống hay khác nhau? Mỗi ô là một làn sóng, trục ngang là số tháng trước/sau khởi phát (0 = tháng khởi phát), "
           "mọi ô dùng cùng thang đo để mắt so được hình dạng. Đường là trung vị của các đợt trong làn sóng; "
           "chọn một chỉ số đơn để thấy từng đợt (đường mờ) và khoảng tứ phân vị.")

SEVERITY = "Nặng vs chỉ vượt 2σ (so sánh)"
c1, c2, c3 = st.columns([2, 4, 2])
with c1:
    sig = st.radio("Ngưỡng nhãn", ["3σ (chính)", "2σ (độ nhạy)", SEVERITY], key="m4_k")
compare = sig == SEVERITY
frame, episodes = _frame(), _episodes()
episodes = episodes[episodes.country.isin(data.core_countries())]
waves = list(settings()["waves"]) + ["none"]

if compare:
    with c2:
        options = {"pressure": "Áp lực ngoại lực hiệu dụng (trung bình z 5 kênh)", **fp.SINGLE_METRICS}
        metric = st.selectbox("Chỉ số", list(options), format_func=options.get, key="m4_metric_sev")
    with c3:
        show_eps = st.checkbox("Hiện từng đợt", value=False, key="m4_eps_sev")
    win = fp.severity_windows(frame, episodes)
    st.plotly_chart(severity_fig(win, metric, waves, options[metric], show_eps), key="m4_chart_sev", width="stretch")
    ui.sidebar_controls()
    st.caption("Nét liền đen: trung vị các đợt **nặng** (vượt 3σ). Nét đứt xanh: trung vị các đợt **chỉ vượt 2σ**, tức đợt 2σ "
               "không chồng thời gian với đợt 3σ nào của cùng nước. Hai nhóm không chung đợt nào, nên hai đường cùng hình dạng "
               "nghĩa là đợt nhẹ và đợt nặng diễn biến giống nhau; khác hình dạng là một phát hiện. Số đợt mỗi nhóm ghi trên tiêu đề ô: "
               "ô có 1–2 đợt chỉ là vài trường hợp, không phải mẫu hình. "
               f"Đường trung vị được làm trơn bằng trung bình trượt {settings()['fingerprint']['smooth_months']} tháng để dễ so hình dạng; "
               "bảng dưới không làm trơn. Nhãn chính vẫn là 3σ; chế độ này chỉ để so sánh.")
    st.subheader("Áp lực tích tụ: đợt nặng và đợt chỉ vượt 2σ")
    tb = pd.concat([fp.buildup_table(g).assign(severity=fp.SEVERITY_LABELS[sev]) for sev, g in win.groupby("severity")])
    tb = tb.pivot(index="wave", columns="severity", values=["n_episodes", "gan_-12..-1", "sat_-3..0", "tang_xa_den_gan"])
    metrics_order = ["n_episodes", "gan_-12..-1", "sat_-3..0", "tang_xa_den_gan"]
    sev_order = [fp.SEVERITY_LABELS["nang"], fp.SEVERITY_LABELS["nhe"]]
    tb = tb.reindex(waves)[[(m, sv) for m in metrics_order for sv in sev_order if (m, sv) in tb.columns]]
    tb.columns = [f"{c[1]} · " + {"n_episodes": "số đợt", "gan_-12..-1": "gần (−12…−1)", "sat_-3..0": "sát (−3…0)",
                                  "tang_xa_den_gan": "tăng xa→gần"}[c[0]] for c in tb.columns]
    st.dataframe(tb.round(2).reset_index().rename(columns={"wave": "làn sóng"}), hide_index=True, width="stretch")
    st.caption("Áp lực = trung bình z của 5 kênh ngoại lực hiệu dụng, như bảng ở chế độ 3σ. \"Tăng xa→gần\" = gần (−12…−1) trừ xa (−24…−13).")
    st.stop()

with c2:
    options = {"channels": "Ngoại lực hiệu dụng (5 kênh, z)", **fp.SINGLE_METRICS}
    metric = st.selectbox("Chỉ số", list(options), format_func=options.get, key="m4_metric")
with c3:
    show_eps = st.checkbox("Hiện từng đợt", value=True, key="m4_eps", disabled=(metric == "channels"))
k = 3.0 if sig.startswith("3") else 2.0

ep_k = episodes[episodes.k == k]
win = fp.event_windows(frame, ep_k, k=k)
a, b = ui.get_time_range()
full = (frame.date.min(), frame.date.max())
rng = None if (a, b) == full else (a, b)

fig = fingerprint_fig(win, metric, waves, options[metric], show_eps, rng, ui.get_country())
st.plotly_chart(fig, key="m4_chart", width="stretch")
ui.sidebar_controls()

n_small = [w for w in waves if 0 < win[win.wave == w].episode.nunique() < 3]
if n_small:
    st.warning("Các làn sóng " + ", ".join(n_small) + f" chỉ có 1–2 đợt ở ngưỡng {sig[:2]}: trung vị của chúng chỉ là một hoặc hai trường hợp, "
               "không phải mẫu hình chung. Thử ngưỡng 2σ, hoặc chế độ \"Nặng vs chỉ vượt 2σ\" để so đợt nhẹ với đợt nặng.")

st.subheader("Áp lực ngoại lực tích tụ nhanh hay chậm?")
tb = fp.buildup_table(win).rename(columns={"wave": "làn sóng", "n_episodes": "số đợt", "xa_-24..-13": "xa (−24…−13)",
                                           "gan_-12..-1": "gần (−12…−1)", "sat_-3..0": "sát khởi phát (−3…0)",
                                           "tang_xa_den_gan": "tăng từ xa đến gần"})
st.dataframe(tb.round(2), hide_index=True, width="stretch")
st.caption("Áp lực = trung bình z của 5 kênh ngoại lực hiệu dụng, trung bình theo từng giai đoạn rồi theo các đợt trong làn sóng. "
           "Giá trị nhỏ (gần 0) nghĩa là ngoại lực hiệu dụng không nổi bật so với toàn lịch sử trước các đợt này.")

with st.expander("Danh sách đợt trong từng làn sóng"):
    lst = ep_k[~ep_k.pre_window][["wave", "country", "onset", "end", "n_exceed_months", "peak_emp"]].sort_values(["wave", "onset"])
    st.dataframe(lst.assign(onset=lst.onset.dt.strftime("%Y-%m"), end=lst.end.dt.strftime("%Y-%m")).round(3), hide_index=True, width="stretch")
