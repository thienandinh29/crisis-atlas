"""Hình chẩn đoán nhãn EMP đặt cạnh khủng hoảng tiền tệ của Laeven & Valencia 2018 (trang "Đối chiếu nhãn"). Chỉ đọc dữ liệu đã dựng."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .colors import (
    ACCENT,
    BG,
    HIGH,
    NEUTRAL,
    ONSET_MARKER,
    TEXT,
    TEXT_MUTED,
    THRESHOLD,
    WAVE_BAND,
    style,
)

KIND_STYLE = {  # hình dạng khác nhau để không phụ thuộc màu (in xám, mù màu)
    "cả hai": dict(symbol="circle", color=TEXT, size=10, name="Cả hai (L&V có đợt EMP 3σ trong ±1 năm)"),
    "chỉ L&V": dict(symbol="diamond-open", color=ACCENT, size=14, name="Chỉ L&V (không có đợt EMP 3σ)"),
    "chỉ EMP": dict(symbol="triangle-up", color=HIGH, size=11, name="Chỉ EMP (L&V không ghi khủng hoảng tiền tệ)"),
}
X_MIN = 1.0  # trục log: mức tăng tỷ giá lớn nhất dưới 1% (hoặc âm) đặt ở 1%


def overview_fig(events: pd.DataFrame, names: dict[str, str], dep_line: float, r2: float, label_codes: list[str]) -> go.Figure:
    """Mỗi điểm một sự kiện: x = tỷ giá nội tệ/USD tăng nhiều nhất trong 12 tháng (cửa sổ ±1 năm), y = EMP/ngưỡng 3σ cao nhất trong cùng cửa sổ."""
    fig = go.Figure()
    for kind, st in KIND_STYLE.items():
        d = events[events.kind == kind]
        if d.empty:
            continue
        x = d.rise12_max.clip(lower=X_MIN)
        text = [lab if lab in label_codes else "" for lab in d.label]
        fig.add_trace(go.Scatter(
            x=x, y=d.ratio_max, mode="markers+text", name=st["name"], text=text, textposition="middle right",
            textfont=dict(size=11, color=st["color"]),
            # ký hiệu "-open" của Plotly vẽ viền bằng marker.color, nên màu phải là màu viền (không phải nền trắng)
            marker=dict(symbol=st["symbol"], size=st["size"], color=st["color"], line=dict(color=st["color"], width=2)),
            customdata=np.column_stack([[names.get(c, c) for c in d.country], d["when"], d.rise12_max.round(0), d.ratio_max.round(2)]),
            hovertemplate="<b>%{customdata[0]} · %{customdata[1]}</b><br>tỷ giá tăng tối đa %{customdata[2]}% / 12 tháng"
                          "<br>EMP cao nhất = %{customdata[3]} × ngưỡng 3σ<extra>" + kind + "</extra>"))
    fig.add_hline(y=1, line_color=THRESHOLD, line_width=1.5,
                  annotation_text="ngưỡng 3σ", annotation_position="bottom right", annotation_font=dict(color=THRESHOLD, size=11))
    fig.add_hline(y=r2, line_color=THRESHOLD, line_dash="dot", line_width=1.2,
                  annotation_text="≈ ngưỡng 2σ", annotation_position="bottom right", annotation_font=dict(color=THRESHOLD, size=11))
    fig.add_vline(x=dep_line, line_color=TEXT_MUTED, line_dash="dash", line_width=1.2,
                  annotation_text=f"mốc {dep_line:.0f}% của L&V", annotation_position="top left", annotation_font=dict(color=TEXT_MUTED, size=11))
    ymax = max(2.7, float(events.ratio_max.max()) * 1.08)
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.16, x=0))
    fig.update_xaxes(type="log", range=[np.log10(X_MIN * 0.9), np.log10(max(700, float(events.rise12_max.max()) * 1.3))],
                     title_text="Tỷ giá nội tệ/USD tăng nhiều nhất trong 12 tháng (%, thang log)", tickvals=[1, 3, 10, 30, 100, 300])
    fig.update_yaxes(range=[0, ymax], title_text="EMP tháng cao nhất / ngưỡng 3σ của nước")
    return style(fig)


def country_fig(pc: pd.DataFrame, lv_years: list[int], onsets: list[str], dep_line: float) -> go.Figure:
    """Ba tầng cùng trục thời gian cho một nước: EMP/ngưỡng 3σ; phần do tỷ giá và phần do dự trữ; tỷ giá tăng trong 12 tháng."""
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.4, 0.3, 0.3])
    r2 = float(pc.r2.iloc[0])
    fig.add_trace(go.Scatter(x=pc.date, y=pc.ratio, mode="lines", line=dict(color=NEUTRAL, width=1.3), name="EMP / ngưỡng 3σ",
                             hovertemplate="%{x|%Y-%m}: %{y:.2f} × ngưỡng 3σ<extra></extra>", showlegend=False), row=1, col=1)
    on = pc[pc.date.dt.strftime("%Y-%m").isin(onsets)]
    fig.add_trace(go.Scatter(x=on.date, y=on.ratio, mode="markers", name="khởi phát 3σ",
                             marker=dict(symbol="circle", size=10, color=BG, line=dict(color=ONSET_MARKER, width=2)),
                             hovertemplate="khởi phát %{x|%Y-%m}<extra></extra>", showlegend=False), row=1, col=1)
    fig.add_hline(y=1, line_color=THRESHOLD, line_width=1.5, row=1, col=1,
                  annotation_text="3σ", annotation_position="top left", annotation_font=dict(color=THRESHOLD, size=11))
    fig.add_hline(y=r2, line_color=THRESHOLD, line_dash="dot", line_width=1.2, row=1, col=1,
                  annotation_text="2σ", annotation_position="bottom left", annotation_font=dict(color=THRESHOLD, size=11))
    for i, (part, color, dash, name) in enumerate((("fx_part", ACCENT, "solid", "phần do tỷ giá"), ("res_part", HIGH, "dot", "phần do dự trữ"))):
        fig.add_trace(go.Scatter(x=pc.date, y=pc[part], mode="lines", line=dict(color=color, width=1.2, dash=dash), name=name, showlegend=False,
                                 hovertemplate="%{x|%Y-%m}: %{y:.2f}<extra>" + name + "</extra>"), row=2, col=1)
        # nhãn trực tiếp ở góc trên trái của tầng giữa (chú giải chung đè lên nhãn năm L&V ở tầng trên); nét khác nhau để không phụ thuộc màu
        fig.add_annotation(x=0.01 + 0.2 * i, y=1.0, xref="x2 domain", yref="y2 domain", xanchor="left", yanchor="bottom", showarrow=False,
                           text=("━ " if dash == "solid" else "┅ ") + name, font=dict(size=11, color=color))
    fig.add_hline(y=0, line_color=TEXT_MUTED, line_width=0.8, row=2, col=1)
    fig.add_trace(go.Scatter(x=pc.date, y=pc.rise12, mode="lines", line=dict(color=NEUTRAL, width=1.3), name="tỷ giá tăng trong 12 tháng",
                             hovertemplate="%{x|%Y-%m}: %{y:.0f}%<extra></extra>", showlegend=False), row=3, col=1)
    fig.add_hline(y=dep_line, line_color=TEXT_MUTED, line_dash="dash", line_width=1.2, row=3, col=1,
                  annotation_text=f"{dep_line:.0f}%", annotation_position="top left", annotation_font=dict(color=TEXT_MUTED, size=11))
    for y in lv_years:  # năm L&V ghi khủng hoảng tiền tệ: dải xám qua cả ba tầng, nhãn ở tầng trên
        fig.add_vrect(x0=f"{y}-01-01", x1=f"{y}-12-31", fillcolor=WAVE_BAND, line_width=0, layer="below", row="all", col=1)
        fig.add_annotation(x=f"{y}-07-01", y=1, yref="y domain", xref="x", text=f"L&V {y}", showarrow=False, yanchor="bottom",
                           font=dict(size=11, color=TEXT))
    top = float(np.nanmax([pc.ratio.max(), 1.2])) * 1.1
    fig.update_yaxes(title_text="EMP / 3σ", range=[min(-1.0, float(pc.ratio.min()) * 1.1), top], row=1, col=1)
    fig.update_yaxes(title_text="phần của EMP / 3σ", row=2, col=1)
    fig.update_yaxes(title_text="tỷ giá tăng 12 th (%)", row=3, col=1)
    fig.update_layout(height=640, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=1.06, x=0), hovermode="x unified")
    return style(fig)


def reserve_moves_fig(mc: pd.DataFrame, jump_pct: float, onset: str | None) -> go.Figure:
    """Cột: % thay đổi dự trữ theo tháng (chuỗi thô IMF) của một nước; cột vượt ±jump_pct tô đậm; vạch dọc ở tháng khởi phát cần kiểm."""
    big = mc.pct.abs() >= jump_pct
    fig = go.Figure()
    fig.add_trace(go.Bar(x=mc.date, y=mc.pct, marker=dict(color=[HIGH if b else NEUTRAL for b in big], line=dict(width=0)),
                         hovertemplate="%{x|%Y-%m}: %{y:+.1f}%<extra></extra>", showlegend=False))
    for y in (jump_pct, -jump_pct):
        fig.add_hline(y=y, line_color=TEXT_MUTED, line_dash="dash", line_width=1)
    fig.add_annotation(x=0, y=jump_pct, xref="x domain", yref="y", text=f"±{jump_pct:.0f}%", showarrow=False, xanchor="left", yanchor="bottom",
                       font=dict(size=11, color=TEXT_MUTED))
    if onset:
        fig.add_vline(x=f"{onset}-01", line_color=THRESHOLD, line_width=1.5,
                      annotation_text=f"khởi phát 3σ {onset}", annotation_position="top right", annotation_font=dict(color=THRESHOLD, size=11))
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=30, b=10), bargap=0.1)
    fig.update_yaxes(title_text="dự trữ thay đổi so với tháng trước (%)")
    return style(fig)
