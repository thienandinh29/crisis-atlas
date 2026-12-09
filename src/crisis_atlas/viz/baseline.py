"""Hình cho baseline: lưới 5 × 3 biểu đồ đường thông thường, mỗi biến một trục riêng."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from crisis_atlas.analysis.baseline import PANELS

from .colors import TEXT, THRESHOLD, style
from .plain import titled

LINE = TEXT


def baseline_fig(b: pd.DataFrame, anonymize: bool = False) -> go.Figure:
    ncol = 3
    nrow = -(-len(PANELS) // ncol)
    fig = make_subplots(rows=nrow, cols=ncol, subplot_titles=[titled(p[0], p[1]) for p in PANELS], vertical_spacing=0.07, horizontal_spacing=0.06)
    x = pd.Series(range(-(len(b) - 1), 1), index=b.index) if anonymize else b["date"]
    for n, (col, _, kind) in enumerate(PANELS):
        r, c = n // ncol + 1, n % ncol + 1
        fig.add_trace(go.Scatter(x=x, y=b[col], mode="lines", line=dict(color=LINE, width=1.8, shape="hv" if kind == "step" else "linear"),
                                 showlegend=False, hovertemplate="%{y:.3g}<extra></extra>"), row=r, col=c)
        if col == "emp_ratio":
            hit = b[b["exceed_3s"].astype(bool)]
            if len(hit):
                fig.add_trace(go.Scatter(x=x[hit.index], y=hit["emp_ratio"], mode="markers", marker=dict(color=THRESHOLD, size=8),
                                         showlegend=False, hovertemplate="vượt ngưỡng 3σ<extra></extra>"), row=r, col=c)
            fig.add_hline(y=1, line_dash="dash", line_color=THRESHOLD, row=r, col=c)
    if anonymize:
        fig.update_xaxes(title_text="Tháng so với hiện tại (t = 0)", row=nrow, title_font=dict(size=10))
    fig.update_layout(height=1000, margin=dict(l=10, r=10, t=40, b=10), hovermode="x")
    for a in fig.layout.annotations:
        a.font.size = 11
    style(fig)
    fig.update_xaxes(tickfont=dict(size=10))
    fig.update_yaxes(tickfont=dict(size=10))
    return fig
