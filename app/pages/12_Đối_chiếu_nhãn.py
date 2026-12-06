"""Đối chiếu nhãn EMP với khủng hoảng tiền tệ của Laeven & Valencia 2018: một ca chẩn đoán bằng biểu đồ (không đổi nhãn)."""

import pandas as pd
import streamlit as st

from crisis_atlas.analysis import label_audit as la
from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz import data, ui
from crisis_atlas.viz.audit_fig import country_fig, overview_fig

st.set_page_config(page_title="Đối chiếu nhãn", layout="wide")

CFG = settings()
CC = CFG["labels"]["cross_check"]
NAMES = data.country_names()
TOL = int(CC["lv_tolerance_years"])
DEP = float(CC["lv_depreciation_pct"])
LAST = int(CC["lv2018_last_year"])


@st.cache_data
def _load():
    lab = pd.read_csv(PROCESSED_DIR / "labels.csv", parse_dates=["date"])
    fx = pd.read_csv(PROCESSED_DIR / "fx_reserves.csv", parse_dates=["date"])
    lab = lab[lab.country.isin(data.core_countries())]
    panel = la.audit_panel(lab, fx)
    lv_path, emp_path = ROOT / "reports" / "laeven_valencia_currency_check.csv", ROOT / "reports" / "laeven_valencia_currency_check_emp.csv"
    if not (lv_path.exists() and emp_path.exists()):
        return panel, None, None, None
    lv = pd.read_csv(lv_path, encoding="utf-8-sig", dtype=str).fillna("")
    lv_emp = pd.read_csv(emp_path, encoding="utf-8-sig", dtype=str).fillna("")
    ep = pd.read_csv(ROOT / "reports" / "emp_episode_list.csv", encoding="utf-8-sig")
    ep = ep[(ep.threshold == "3σ") & (ep.onset_month >= CFG["period"]["start"])]
    return panel, lv, la.audit_events(panel, lv, lv_emp, TOL), ep


st.header("Đối chiếu nhãn với Laeven & Valencia: một ca chẩn đoán")
st.caption(f"Nhãn của đồ án là đợt áp lực ngoại hối (EMP theo tháng, ngưỡng 3σ riêng từng nước, chốt từ đầu). Laeven & Valencia 2018 ghi khủng hoảng "
           f"tiền tệ theo năm, đến {LAST}, khi đồng nội tệ mất giá từ {DEP:.0f}% trong năm. Trang này không đổi nhãn: nó dùng biểu đồ để tìm **vì sao** hai "
           f"danh sách lệch nhau. Ghép theo cửa sổ ±{TOL} năm, đặt trong config trước khi ghép.")
panel, lv, ev, ep = _load()
if ev is None:
    st.info("Chưa có reports/laeven_valencia_currency_check.csv. Tải bản 2018 vào data/external/ rồi chạy: "
            "uv run python scripts/compare_laeven_valencia.py")
    ui.sidebar_controls()
    st.stop()

lvonly, emponly = ev[ev.kind == "chỉ L&V"], ev[ev.kind == "chỉ EMP"]
small = emponly[emponly.rise12_max < DEP]
big = emponly[emponly.rise12_max >= DEP]
r2 = float(panel.groupby("country").r2.first().median())

# ---------------------------------------------------------------- 1. tổng quan
st.subheader(f"1 · {len(lvonly)} khủng hoảng L&V không chạm ngưỡng 3σ dù tỷ giá tăng {lvonly.rise12_max.min():.0f}–{lvonly.rise12_max.max():.0f}% "
             f"trong 12 tháng; {len(small)}/{len(emponly)} đợt EMP không có L&V đi kèm có tỷ giá tăng dưới {DEP:.0f}%")
st.plotly_chart(overview_fig(ev, NAMES, DEP, r2, list(lvonly.label) + list(emponly[emponly.rise12_max < 10].label)), key="audit_overview",
                width="stretch")
st.caption(f"Mỗi điểm là một sự kiện, {CFG['period']['start'][:4]}–{LAST}. Khủng hoảng L&V khớp một đợt EMP 3σ chỉ vẽ một lần (hình tròn). Trục ngang: tỷ giá "
           f"nội tệ/USD tăng nhiều nhất trong 12 tháng, trong cửa sổ ±{TOL} năm (thang log; tăng = nội tệ mất giá). Trục dọc: EMP tháng cao nhất trong "
           f"cùng cửa sổ, chia cho ngưỡng 3σ của nước đó (1 = chạm ngưỡng; ngưỡng 2σ ≈ {r2:.2f}, khác chút ít giữa các nước). Góc trên phải: cả hai "
           f"nguồn cùng thấy. Góc dưới phải: tỷ giá tăng mạnh nhưng EMP tháng không vượt ngưỡng. Góc trên trái: EMP vượt ngưỡng nhưng tỷ giá tăng dưới "
           f"{DEP:.0f}%. Mốc {DEP:.0f}% là mốc tham khảo: L&V tính theo năm và file không ghi đúng công thức. Nguồn: data/processed/labels.csv, "
           "fx_reserves.csv; reports/laeven_valencia_currency_check*.csv.")

# ---------------------------------------------------------------- 2. chi tiết một nước
st.divider()
focus = list(dict.fromkeys(list(lvonly.country) + list(emponly.country)))
default = "BRA" if "BRA" in focus else focus[0]
c = st.selectbox("Xem chi tiết nước", focus, index=focus.index(default), format_func=lambda k: f"{NAMES[k]} ({k})", key="audit_country")
pc = panel[panel.country == c]
lv_years = [int(y) for y in lv[lv.country == c].lv_start]
onsets = list(ep[ep.country == c].onset_month)
parts = []
for r in ev[(ev.country == c) & (ev.kind != "cả hai")].itertuples():
    if r.kind == "chỉ L&V":
        parts.append(f"L&V {r.when}: tỷ giá tăng {r.rise12_max:.0f}% nhưng EMP cao nhất chỉ {r.ratio_max:.2f} × ngưỡng 3σ")
    else:
        x = pc[pc.date == pd.Timestamp(r.when + "-01")].iloc[0]
        drv = "do dự trữ" if x.res_part > x.fx_part else "do tỷ giá"
        parts.append(f"khởi phát {r.when} chủ yếu {drv}, tỷ giá tăng tối đa {r.rise12_max:.0f}%")
st.subheader(f"2 · {NAMES[c]}: " + "; ".join(parts[:3]) + ("; …" if len(parts) > 3 else ""))
st.plotly_chart(country_fig(pc, lv_years, onsets, DEP), key=f"audit_country_{c}", width="stretch")
st.caption("Tầng trên: EMP theo tháng chia cho ngưỡng 3σ của nước (vạch liền = 3σ, chấm = 2σ), chấm tròn = tháng khởi phát 3σ; dải xám = năm L&V ghi khủng "
           "hoảng tiền tệ. Tầng giữa: EMP tách thành phần do tỷ giá (Δe/e) và phần do dự trữ (−σe/σr · Δr/r), cùng đơn vị ngưỡng 3σ, cộng lại bằng "
           f"tầng trên. Tầng dưới: tỷ giá nội tệ/USD tăng bao nhiêu % so với 12 tháng trước, vạch đứt = mốc {DEP:.0f}%. Nguồn: data/processed/labels.csv, "
           "fx_reserves.csv, reports/emp_params.csv (σe/σr).")

# ---------------------------------------------------------------- 3. đọc thành ca
st.divider()
res = la.reserve_driven(panel, ep)
st.subheader("3 · Bốn kiểu lệch đọc được từ biểu đồ (mô tả, chưa sửa gì)")
lv_txt = ", ".join(f"{r.label} ({r.rise12_max:.0f}%, {r.ratio_max:.2f})" for r in lvonly.itertuples())
small_by = small.country.value_counts()
st.markdown(
    f"- **Mất giá dàn trải, EMP tháng không vượt ngưỡng ({len(lvonly)} khủng hoảng chỉ có ở L&V):** {lv_txt}. Tỷ giá tăng mạnh trong 12 tháng nhưng không "
    "có tháng nào đủ lớn so với ngưỡng 3σ của nước, vốn được hiệu chỉnh trên 1995–2005. "
    f"{len(lvonly[lvonly.ratio_max >= r2])} trong số đó vượt ngưỡng 2σ (độ nhạy).\n"
    f"- **Ngưỡng riêng nhỏ, dao động vừa đã vượt ({len(small)} đợt chỉ có ở EMP, tỷ giá tăng dưới {DEP:.0f}%):** "
    + ", ".join(f"{NAMES[k]} {v}" for k, v in small_by.items()) + ". Ngưỡng 3σ của Ấn Độ là "
    f"{float(panel[panel.country == 'IND'].thr_3s.iloc[0]):.3f}, của Indonesia {float(panel[panel.country == 'IDN'].thr_3s.iloc[0]):.3f}.\n"
    f"- **Do dự trữ, không do tỷ giá (nhìn trên mọi đợt, kể cả đợt khớp L&V: {len(res)}/{len(ep)} đợt 3σ có phần dự trữ lớn hơn phần tỷ giá ở "
    "tháng khởi phát):** "
    + ", ".join(f"{r.country} {r.onset_month} (tỷ giá {r.rise12:+.0f}%/12 tháng)" for r in res.itertuples()) + ".\n"
    f"- **Tỷ giá tăng từ {DEP:.0f}% nhưng L&V không ghi ({len(big)} đợt chỉ có ở EMP):** "
    + ", ".join(big.label) + ". Phần lớn là nhóm khởi phát 10/2008; cách L&V tính theo năm (và điều kiện mất giá nhanh hơn năm trước) có thể là lý do, "
    "chưa kiểm.")
st.caption("Đây là mô tả để tìm nguyên nhân. Nhãn 3σ riêng từng nước đã chốt từ đầu và không đổi theo L&V; mọi hướng xử lý tiếp theo là quyết định "
           "riêng, ghi ở plan.md và dolater.md.")
ui.sidebar_controls()
