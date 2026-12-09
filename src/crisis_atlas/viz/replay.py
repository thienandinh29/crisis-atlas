"""Hình cho module 5 (Blind Replay). Mọi hàm chỉ nhận dữ liệu đến hết tháng t, trừ `reveal_fig` (sau khi đã trả lời)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from crisis_atlas.analysis.fingerprint import CHANNELS

from .colors import ACCENT, CHANNEL_COLORS, CHANNEL_DASH, NEUTRAL, TEXT, THRESHOLD, WAVE_BAND, style
from .fingerprint import CHANNEL_NAMES, CHANNEL_SHORT
from .labels import end_labels
from .plain import titled


def _x(h: pd.DataFrame, anonymize: bool) -> pd.Series:
    """Ẩn danh: trục thời gian là số tháng so với t (… −2, −1, 0), không có năm."""
    if not anonymize:
        return h["date"]
    n = len(h)
    return pd.Series(range(-(n - 1), 1), index=h.index)


def series_fig(h: pd.DataFrame, anonymize: bool = False) -> go.Figure:
    x = _x(h, anonymize)
    fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                        subplot_titles=(titled("fx_idx", "Tỷ giá nội tệ/USD (đầu cửa sổ = 100; tăng = mất giá)"),
                                        titled("reserves_idx", "Dự trữ ngoại hối (đầu cửa sổ = 100)"),
                                        titled("emp_ratio", "Chỉ số áp lực ngoại hối EMP so với ngưỡng 3σ (1 = chạm ngưỡng)"),
                                        titled("forces", "Ngoại lực hiệu dụng theo 5 kênh (z-score đóng băng đến 2005)")))
    fig.add_trace(go.Scatter(x=x, y=h["fx_idx"], mode="lines", line=dict(color=TEXT, width=2), showlegend=False,
                             hovertemplate="%{y:.0f}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=x, y=h["reserves_idx"], mode="lines", line=dict(color=ACCENT, width=2), showlegend=False,
                             hovertemplate="%{y:.0f}<extra></extra>"), row=2, col=1)
    fig.add_trace(go.Scatter(x=x, y=h["emp_ratio"], mode="lines", line=dict(color=NEUTRAL, width=1.5), showlegend=False,
                             hovertemplate="%{y:.2f}<extra></extra>"), row=3, col=1)
    hit = h[h["exceed_3s"].astype(bool)]
    if len(hit):
        fig.add_trace(go.Scatter(x=_x(h, anonymize)[hit.index], y=hit["emp_ratio"], mode="markers", name="Vượt ngưỡng 3σ",
                                 marker=dict(color=THRESHOLD, size=9, line=dict(color="white", width=1)), showlegend=False,
                                 hovertemplate="vượt ngưỡng<extra></extra>"), row=3, col=1)
    fig.add_hline(y=1, line_dash="dash", line_color=THRESHOLD, row=3, col=1)
    for ch in CHANNELS:
        fig.add_trace(go.Scatter(x=x, y=h[ch], mode="lines", name=CHANNEL_NAMES[ch], line=dict(color=CHANNEL_COLORS[ch], width=1.8, dash=CHANNEL_DASH[ch]),
                                 showlegend=False, hovertemplate=f"{CHANNEL_NAMES[ch]}: %{{y:.2f}}<extra></extra>"), row=4, col=1)
    # nhãn trực tiếp ở đầu cuối đường thay cho chú giải dưới hình (mắt không phải đi lại giữa chú giải và đường)
    zz = h[CHANNELS].to_numpy(dtype=float)
    end_labels(fig, [(CHANNEL_SHORT[ch], float(h[ch].iloc[-1]), CHANNEL_COLORS[ch]) for ch in CHANNELS], x=x.iloc[-1],
               y_span=float(np.nanmax(zz) - np.nanmin(zz)) or 1.0, row=4, col=1, gap_frac=0.11)
    fig.add_vline(x=x.iloc[-1], line_dash="dot", line_color=TEXT)
    fig.update_xaxes(title_text="Tháng so với hiện tại (t = 0)" if anonymize else None, row=4, col=1)
    fig.update_layout(height=760, margin=dict(l=10, r=50, t=40, b=10), hovermode="x unified", showlegend=False)
    for a in fig.layout.annotations[:4]:  # 4 tiêu đề ô (các nhãn trực tiếp giữ cỡ riêng)
        a.font.size = 12
    return style(fig)


def reveal_fig(fut: pd.DataFrame, onset: pd.Timestamp | None, anonymize: bool = False) -> go.Figure:
    """EMP/ngưỡng từ t đến t+24; dải xám là cửa sổ 12 tháng mà câu hỏi hỏi tới."""
    x = pd.Series(range(len(fut)), index=fut.index) if anonymize else fut["date"]
    fig = go.Figure(go.Scatter(x=x, y=fut["emp_ratio"], mode="lines+markers", line=dict(color=NEUTRAL, width=2),
                               marker=dict(size=5), showlegend=False, hovertemplate="%{y:.2f}<extra></extra>"))
    fig.add_hline(y=1, line_dash="dash", line_color=THRESHOLD, annotation_text="ngưỡng 3σ", annotation_position="top left")
    end12 = x.iloc[min(12, len(x) - 1)]
    fig.add_vrect(x0=x.iloc[0], x1=end12, fillcolor=WAVE_BAND, line_width=0,
                  annotation_text="12 tháng được hỏi", annotation_position="top left")
    if onset is not None:
        pos = fut.index[fut["date"] == onset]
        if len(pos):
            fig.add_vline(x=x[pos[0]], line_color=THRESHOLD, line_width=2, annotation_text="khởi phát", annotation_position="top right")
    fig.update_xaxes(title_text="Tháng sau t" if anonymize else None)
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=30, b=10), yaxis_title="EMP / ngưỡng 3σ")
    return style(fig)
