"""Hình Plotly cho module 1 (Global Force Spectrum) và module 2 (Exposure Matrix)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from crisis_atlas.config import settings
from crisis_atlas.features.panel import SPECTRUM_FORCES

from .colors import ACCENT, ACCENT_FILL, DIVERGING, ONSET_MARKER, WAVE_LINE, Z_RANGE, style


def _add_waves(fig: go.Figure, rows: list[int]) -> None:
    for name, w in settings()["waves"].items():
        x0, x1 = pd.Timestamp(w["start"] + "-01"), pd.Timestamp(w["end"] + "-01")
        for r in rows:
            label = {"annotation_text": name, "annotation_position": "top left", "annotation_font_size": 11} \
                if r == rows[0] else {}  # không truyền tham số chú thích khi không có chữ (Plotly sẽ chèn "new text")
            fig.add_vrect(x0=x0, x1=x1, line_width=1, line_dash="dot", line_color=WAVE_LINE,
                          fillcolor="rgba(0,0,0,0)", row=r, col=1, **label)


def _add_range(fig: go.Figure, rows: list[int], time_range: tuple[pd.Timestamp, pd.Timestamp] | None,
               full: tuple[pd.Timestamp, pd.Timestamp]) -> None:
    if time_range is None or time_range == full:
        return
    for r in rows:
        fig.add_vrect(x0=time_range[0], x1=time_range[1], line_width=2.5, line_color=ACCENT,
                      fillcolor=ACCENT_FILL, row=r, col=1, layer="above")


def _selectable_overlay(x: np.ndarray, y: np.ndarray) -> go.Scatter:
    """Heatmap không cho chọn vùng nên đặt thêm các điểm vô hình để Streamlit nhận được lựa chọn hộp/nhấp."""
    return go.Scatter(x=x, y=y, mode="markers", marker=dict(size=9, opacity=0), hoverinfo="skip",
                      showlegend=False, unselected=dict(marker=dict(opacity=0)),
                      selected=dict(marker=dict(opacity=0)))


def force_spectrum_fig(spec: pd.DataFrame, onsets: pd.Series,
                       time_range: tuple[pd.Timestamp, pd.Timestamp] | None = None,
                       row_labels: dict[str, str] | None = None) -> go.Figure:
    """5 hàng lực × tháng, màu phân kỳ theo z-score; dải/viền dọc là các làn sóng; thanh dưới là số nước khởi phát.

    row_labels: đổi nhãn hàng (trang Before/After dùng để vẽ bản "trước" với thay đổi theo tháng).
    """
    keys = list(SPECTRUM_FORCES)
    labels = [(row_labels or {}).get(k, SPECTRUM_FORCES[k][0]) for k in keys]
    dates = spec["date"]
    z = np.vstack([spec[f"z_{k}"].to_numpy() for k in keys])
    raw = np.vstack([spec[f"raw_{k}"].to_numpy() for k in keys])

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.8, 0.2], vertical_spacing=0.04)
    fig.add_trace(go.Heatmap(
        z=np.clip(z, -Z_RANGE, Z_RANGE), x=dates, y=labels, colorscale=DIVERGING, zmin=-Z_RANGE, zmax=Z_RANGE,
        customdata=np.dstack([z, raw]),
        hovertemplate="%{y}<br>%{x|%Y-%m}<br>z = %{customdata[0]:.2f}<br>giá trị thô = %{customdata[1]:.3g}<extra></extra>",
        colorbar=dict(title="z-score", len=0.7, y=0.62, tickvals=[-3, -2, -1, 0, 1, 2, 3]), xgap=0, ygap=1), row=1, col=1)
    fig.add_trace(_selectable_overlay(np.tile(dates, len(labels)), np.repeat(labels, len(dates))), row=1, col=1)
    fig.add_trace(go.Bar(x=onsets.index, y=onsets.values, marker_color=ONSET_MARKER, name="Số nước khởi phát (3σ)",
                         hovertemplate="%{x|%Y-%m}: %{y} nước khởi phát<extra></extra>", showlegend=False), row=2, col=1)
    full = (dates.min(), dates.max())
    _add_waves(fig, [1, 2])
    _add_range(fig, [1, 2], time_range, full)
    fig.update_yaxes(autorange="reversed", row=1, col=1)
    fig.update_yaxes(title_text="Số nước<br>khởi phát", dtick=1, row=2, col=1)
    fig.update_xaxes(range=[dates.min(), dates.max()], row=2, col=1)
    fig.update_layout(height=470, margin=dict(l=10, r=10, t=30, b=10), dragmode="select", selectdirection="h")
    return style(fig)


def exposure_fig(z: pd.DataFrame, raw: pd.DataFrame, expo: pd.DataFrame, episodes: pd.DataFrame,
                 names: dict[str, str], channel_unit: str,
                 time_range: tuple[pd.Timestamp, pd.Timestamp] | None = None,
                 selected_country: str | None = None, colorscale=None) -> go.Figure:
    """Heatmap nước × tháng của ngoại lực hiệu dụng một kênh; chấm là tháng khởi phát khủng hoảng (3σ).

    colorscale: chỉ để vẽ bản "trước" ở trang Before/After; mặc định là thang phân kỳ của dự án.
    """
    countries = list(z.index)
    ylabels = [f"{names[c]} ({c})" for c in countries]
    dates = z.columns
    fig = go.Figure()
    fig.add_trace(go.Heatmap(
        z=np.clip(z.to_numpy(), -Z_RANGE, Z_RANGE), x=dates, y=ylabels, colorscale=colorscale or DIVERGING, zmin=-Z_RANGE,
        zmax=Z_RANGE, customdata=np.dstack([z.to_numpy(), raw.to_numpy(), expo.to_numpy()]),
        hovertemplate=("%{y}<br>%{x|%Y-%m}<br>z = %{customdata[0]:.2f}<br>ngoại lực = %{customdata[1]:.3g}"
                       "<br>phơi nhiễm = %{customdata[2]:.3g}<extra></extra>"),
        colorbar=dict(title="z-score", tickvals=[-3, -2, -1, 0, 1, 2, 3])))
    fig.add_trace(_selectable_overlay(np.tile(dates, len(ylabels)), np.repeat(ylabels, len(dates))))
    if len(episodes):
        lab = episodes.country.map(lambda c: f"{names[c]} ({c})")
        fig.add_trace(go.Scatter(
            x=episodes.onset, y=lab, mode="markers", name="Khởi phát khủng hoảng (3σ)", showlegend=False,
            marker=dict(symbol="circle", size=9, color="white", line=dict(color=ONSET_MARKER, width=2)),
            hovertemplate="%{y}<br>khởi phát %{x|%Y-%m}<extra></extra>"))
    full = (dates.min(), dates.max())
    for name, w in settings()["waves"].items():
        fig.add_vrect(x0=pd.Timestamp(w["start"] + "-01"), x1=pd.Timestamp(w["end"] + "-01"), line_width=1,
                      line_dash="dot", line_color=WAVE_LINE, fillcolor="rgba(0,0,0,0)",
                      annotation_text=name, annotation_position="top left", annotation_font_size=11)
    if time_range is not None and time_range != full:
        fig.add_vrect(x0=time_range[0], x1=time_range[1], line_width=2.5, line_color=ACCENT,
                      fillcolor=ACCENT_FILL, layer="above")
    if selected_country in countries:
        i = countries.index(selected_country)
        fig.add_hrect(y0=i - 0.5, y1=i + 0.5, line_width=2.5, line_color=ACCENT, fillcolor="rgba(0,0,0,0)")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(range=[dates.min(), dates.max()])
    # không chú giải: chú thích dưới hình đã nói chấm trắng là tháng khởi phát (bớt một khối mực không mang dữ liệu)
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=30, b=10), dragmode="select", showlegend=False,
                      title=dict(text=channel_unit, font=dict(size=13), x=0.0))
    return style(fig)


def top_exposed(z: pd.DataFrame, time_range: tuple[pd.Timestamp, pd.Timestamp] | None, names: dict[str, str],
                n: int = 3) -> pd.DataFrame:
    """Các nước chịu áp lực lớn nhất trong khoảng đã chọn.

    Xếp theo áp lực dương trung bình (phần dương của z, trung bình theo tháng): ngoại lực là thay đổi theo tháng nên
    trung bình có dấu gần 0 do các tháng triệt tiêu nhau. Kèm đỉnh z trong khoảng.
    """
    sub = z.loc[:, (z.columns >= time_range[0]) & (z.columns <= time_range[1])] if time_range else z
    score = sub.clip(lower=0).mean(axis=1).sort_values(ascending=False)
    top = score.index[:n]
    return pd.DataFrame({"Nước": [names[c] for c in top], "Áp lực dương TB (z)": score.loc[top].round(2).to_numpy(),
                         "Đỉnh (z)": sub.loc[top].max(axis=1).round(1).to_numpy()})
