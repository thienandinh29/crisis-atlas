"""Hình Plotly cho module 3 (Economic State Space): PCA 2D với ba lớp chuyển đổi."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from .colors import (
    ACCENT,
    DIVERGING,
    GHOST,
    GROUP_COLORS,
    PHASE_COLORS,
    PHASE_LABELS_VI,
    PHASE_ORDER,
    PHASE_SYMBOLS,
    SEQUENTIAL_GREY,
    hsl,
    style,
)
from .data import FEATURE_LABELS

LAYERS = {"phase": "Pha", "density": "Mật độ", "lift": "Neighborhood Lift"}


def _in_range(ss: pd.DataFrame, time_range: tuple[pd.Timestamp, pd.Timestamp] | None) -> np.ndarray:
    if time_range is None:
        return np.ones(len(ss), bool)
    return ((ss.date >= time_range[0]) & (ss.date <= time_range[1])).to_numpy()


def _hover(ss: pd.DataFrame) -> np.ndarray:
    return np.column_stack([ss.country, ss.date.dt.strftime("%Y-%m"), ss.phase_3s,
                            ss.lift.round(2).astype(str), ss.lift_lo.round(2).astype(str), ss.lift_hi.round(2).astype(str)])


HOVER = ("%{customdata[0]} · %{customdata[1]}<br>pha: %{customdata[2]}<br>"
         "Lift: %{customdata[3]} (khoảng qua k: %{customdata[4]}–%{customdata[5]})<extra></extra>")


def state_space_fig(ss: pd.DataFrame, loadings: pd.DataFrame, explained: list[float], layer: str = "phase",
                    time_range: tuple[pd.Timestamp, pd.Timestamp] | None = None, country: str | None = None,
                    current: pd.Timestamp | None = None, tail: int = 24, show_arrows: bool = True,
                    full_range: tuple[pd.Timestamp, pd.Timestamp] | None = None, anonymize: bool = False) -> go.Figure:
    fig = go.Figure()
    inside = _in_range(ss, time_range)
    dim = time_range is not None and full_range is not None and tuple(time_range) != tuple(full_range)
    cd = np.full((len(ss), 1), "", dtype=object) if anonymize else _hover(ss)  # ẩn danh: không gửi nước/tháng xuống trình duyệt
    hover = "skip" if anonymize else None  # chế độ ẩn danh: không để lộ nước và năm qua chú giải
    ht = None if anonymize else HOVER

    if layer == "density":
        h, xe, ye = np.histogram2d(ss.PC1, ss.PC2, bins=60)
        fig.add_trace(go.Heatmap(x=(xe[:-1] + xe[1:]) / 2, y=(ye[:-1] + ye[1:]) / 2, z=h.T, colorscale=SEQUENTIAL_GREY,
                                 colorbar=dict(title="Số quốc gia–tháng", len=0.6), hoverinfo="skip", opacity=0.9))
        fig.add_trace(go.Scattergl(x=ss.PC1, y=ss.PC2, mode="markers", marker=dict(size=3, color=hsl(205, 100, 35, 0.25)),
                                   customdata=cd, hovertemplate=HOVER, showlegend=False))
    elif layer == "lift":
        has = ss.lift.notna().to_numpy()
        op = np.where(inside, 0.9, 0.12) if dim else np.full(len(ss), 0.85)
        fig.add_trace(go.Scattergl(x=ss.PC1[~has], y=ss.PC2[~has], mode="markers", name="Không tính được Lift",
                                   marker=dict(size=4, color=GHOST), customdata=cd[~has], hovertemplate=HOVER))
        fig.add_trace(go.Scattergl(
            x=ss.PC1[has], y=ss.PC2[has], mode="markers", name="Lift",
            marker=dict(size=5, color=np.clip(ss.lift[has], 0, 3), colorscale=DIVERGING, cmin=0, cmax=3, cmid=1,
                        opacity=op[has], colorbar=dict(title="Lift<br>(1 = tỷ lệ nền)", len=0.6, tickvals=[0, 1, 2, 3])),
            customdata=cd[has], hovertemplate=HOVER, showlegend=False))
    else:
        for ph in [p for p in [*PHASE_ORDER, "unknown"] if p in set(ss.phase_3s)]:
            sel = (ss.phase_3s == ph).to_numpy()
            op = np.where(inside[sel], 0.85 if ph != "normal" else 0.45, 0.08) if dim else \
                np.full(int(sel.sum()), 0.85 if ph != "normal" else 0.4)
            fig.add_trace(go.Scattergl(
                x=ss.PC1[sel], y=ss.PC2[sel], mode="markers", name=PHASE_LABELS_VI[ph],
                marker=dict(size=5 if ph == "normal" else 7, color=PHASE_COLORS[ph], opacity=op, symbol=PHASE_SYMBOLS[ph],
                            line=dict(width=1.5 if ph == "crisis" else 0, color=PHASE_COLORS[ph])),
                customdata=cd[sel], hovertemplate=ht, hoverinfo=hover))

    # mũi tên loading (nhân trọng số nhóm): chỉ hướng của từng biến trên mặt phẳng PC1–PC2
    if show_arrows and len(loadings):
        ld = loadings[["PC1", "PC2"]]
        scale = 0.8 * max(ss.PC1.abs().quantile(0.98), ss.PC2.abs().quantile(0.98)) / max(np.hypot(ld.PC1, ld.PC2).max(), 1e-9)
        top = np.hypot(ld.PC1, ld.PC2).sort_values(ascending=False).index[:8]
        for name in top:
            g, feat = name.split(":", 1)
            x, y = ld.loc[name, "PC1"] * scale, ld.loc[name, "PC2"] * scale
            fig.add_annotation(x=x, y=y, ax=0, ay=0, xref="x", yref="y", axref="x", ayref="y", showarrow=True,
                               arrowhead=2, arrowwidth=2, arrowcolor=GROUP_COLORS[g[0]],
                               text=f"<b>{FEATURE_LABELS.get(feat, feat)}</b>", font=dict(size=11, color=GROUP_COLORS[g[0]]),
                               bgcolor=hsl(0, 0, 100, 0.7))

    # quỹ đạo của quốc gia đang chọn, đuôi mờ dần
    if country:
        tr = ss[(ss.country == country)]
        if time_range is not None:
            tr = tr[(tr.date >= time_range[0]) & (tr.date <= time_range[1])]
        if current is not None:
            tr = tr[tr.date <= current].tail(tail + 1)
        if len(tr) > 1:
            n = len(tr)
            w = np.linspace(0.08, 1.0, n)
            fig.add_trace(go.Scatter(x=tr.PC1, y=tr.PC2, mode="lines", line=dict(color=hsl(0, 0, 8, 0.35), width=1.5),
                                     hoverinfo="skip", showlegend=False))
            fig.add_trace(go.Scatter(
                x=tr.PC1, y=tr.PC2, mode="markers", name="Quỹ đạo (nước đang xem)" if anonymize else f"Quỹ đạo {country}",
                marker=dict(size=4 + 8 * w, color=[hsl(0, 0, 8, round(float(a), 2)) for a in w], line=dict(color="white", width=0.5)),
                customdata=(np.full((len(tr), 1), "", dtype=object) if anonymize else
                            np.column_stack([tr.country, tr.date.dt.strftime("%Y-%m"), tr.phase_3s, tr.lift.round(2).astype(str),
                                             tr.lift_lo.round(2).astype(str), tr.lift_hi.round(2).astype(str)])),
                hovertemplate=ht, hoverinfo=hover))
            last = tr.iloc[-1]
            fig.add_trace(go.Scatter(x=[last.PC1], y=[last.PC2], mode="markers+text", text=[None if anonymize else f"{country} {last.date:%Y-%m}"],
                                     textposition="top center", showlegend=False, hoverinfo="skip",
                                     marker=dict(size=16, color="rgba(0,0,0,0)", line=dict(color=ACCENT, width=3))))
    fig.update_xaxes(title=f"PC1 ({explained[0]:.0%} phương sai)", zeroline=True)
    fig.update_yaxes(title=f"PC2 ({explained[1]:.0%} phương sai)", zeroline=True,
                     scaleanchor="x", scaleratio=1)
    # dragmode KHÔNG được là "select"/"lasso": khi đó Streamlit ép clickmode về "event" và bấm một điểm sẽ không chọn được gì
    # (đã kiểm trên trình duyệt ở bản đồ thế giới, hạng mục 6). Trang chỉ dùng chọn bằng cú bấm (selection_mode="points").
    fig.update_layout(height=640, margin=dict(l=10, r=10, t=10, b=10), dragmode="pan", hovermode="closest",
                      legend=dict(orientation="h", y=-0.12, itemsizing="constant"), clickmode="event+select")
    style(fig)
    fig.update_xaxes(showgrid=True, gridcolor=hsl(0, 0, 94))  # bản đồ 2 chiều: lưới nhạt cả hai trục để đọc vị trí
    return fig
