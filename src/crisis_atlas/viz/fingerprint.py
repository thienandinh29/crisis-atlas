"""Hình Plotly cho module 4 (Crisis Fingerprint): small multiples theo thời gian sự kiện, mỗi làn sóng một ô, cùng thang đo."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from crisis_atlas.analysis.fingerprint import CHANNELS

from .colors import ACCENT, CHANNEL_COLORS, CHANNEL_DASH, GHOST, TEXT, hsl, style
from .data import CHANNEL_LABELS
from .labels import end_labels

CHANNEL_NAMES = dict(zip(CHANNELS, [CHANNEL_LABELS[k] for k in
                                    ("fed_rate", "usd_strength", "risk_aversion", "oil", "geopolitics")], strict=True))
CHANNEL_SHORT = dict(zip(CHANNELS, ["Fed", "USD", "VIX", "Dầu", "GPR"], strict=True))  # nhãn trực tiếp ngắn


def wave_title(wave: str, n: int, n_sel: int | None = None) -> str:
    base = "Ngoài các làn sóng" if wave == "none" else f"Làn sóng {wave}"
    extra = f", {n_sel} trong khoảng chọn" if n_sel is not None else ""
    return f"{base} (n = {n}{extra})"


def _median_by_rel(g: pd.DataFrame, col: str) -> pd.Series:
    return g.groupby("rel")[col].median()


def fingerprint_fig(win: pd.DataFrame, metric: str, waves: list[str], metric_label: str, show_episodes: bool = True,
                    time_range: tuple[pd.Timestamp, pd.Timestamp] | None = None, country: str | None = None,
                    direct_labels: bool = True) -> go.Figure:
    """metric = 'channels' (5 kênh ngoại lực, trung vị mỗi làn sóng) hoặc tên một cột (từng đợt mờ + trung vị + tứ phân vị).

    direct_labels: ghi tên kênh ngay ở đầu cuối đường của ô cuối hàng đầu (mặc định) thay cho chú giải tách rời.
    direct_labels=False giữ chú giải (bản "trước" ở trang Before/After).
    """
    ncol = 4
    nrow = int(np.ceil(len(waves) / ncol))
    titles = []
    for w in waves:
        g = win[win.wave == w]
        n = g.episode.nunique()
        n_sel = None
        if time_range is not None and n:
            ons = g.drop_duplicates("episode").onset
            n_sel = int(((ons >= time_range[0]) & (ons <= time_range[1])).sum())
        titles.append(wave_title(w, n, n_sel))
    fig = make_subplots(rows=nrow, cols=ncol, subplot_titles=titles, shared_xaxes=True, shared_yaxes=True,
                        horizontal_spacing=0.03, vertical_spacing=0.12)
    all_vals: list[float] = []
    ends: dict[int, list[tuple[str, float, str]]] = {}  # ô -> nhãn đầu cuối đường
    for idx, w in enumerate(waves):
        r, c = idx // ncol + 1, idx % ncol + 1
        g = win[win.wave == w]
        if g.empty:
            fig.add_annotation(text="không có đợt", x=0.5, y=0.5, xref=f"x{idx + 1 if idx else ''} domain",
                               yref=f"y{idx + 1 if idx else ''} domain", showarrow=False)
            continue
        if metric == "channels":
            for ch in CHANNELS:
                med = _median_by_rel(g, ch)
                all_vals += med.dropna().tolist()
                fig.add_trace(go.Scatter(x=med.index, y=med.values, mode="lines", name=CHANNEL_NAMES[ch],
                                         line=dict(color=CHANNEL_COLORS[ch], width=2, dash=CHANNEL_DASH[ch]), legendgroup=ch,
                                         showlegend=(idx == 0 and not direct_labels),
                                         hovertemplate=f"{CHANNEL_NAMES[ch]}<br>tháng %{{x}}: z = %{{y:.2f}}<extra></extra>"),
                              row=r, col=c)
                ends.setdefault(idx, []).append((CHANNEL_SHORT[ch], med.iloc[-1] if len(med) else float("nan"),
                                                 CHANNEL_COLORS[ch]))
        else:
            for ep, ge in g.groupby("episode"):
                all_vals += ge[metric].dropna().tolist()
                ons, ctry = ge.onset.iloc[0], ge.country.iloc[0]
                highlight = (time_range is not None and time_range[0] <= ons <= time_range[1]) or (country == ctry)
                if show_episodes:
                    fig.add_trace(go.Scatter(x=ge.rel, y=ge[metric], mode="lines", name=ep, showlegend=False,
                                             line=dict(color=ACCENT if highlight else GHOST, width=2 if highlight else 1),
                                             hovertemplate=f"{ep}<br>tháng %{{x}}: %{{y:.2f}}<extra></extra>"), row=r, col=c)
            med = _median_by_rel(g, metric)
            if g.episode.nunique() >= 4:
                q1, q3 = g.groupby("rel")[metric].quantile(0.25), g.groupby("rel")[metric].quantile(0.75)
                fig.add_trace(go.Scatter(x=list(q3.index) + list(q1.index[::-1]), y=list(q3.values) + list(q1.values[::-1]),
                                         fill="toself", fillcolor=hsl(0, 0, 0, 0.10), line=dict(width=0), hoverinfo="skip",
                                         showlegend=False), row=r, col=c)
            fig.add_trace(go.Scatter(x=med.index, y=med.values, mode="lines", name="Trung vị", line=dict(color=TEXT, width=3),
                                     showlegend=(idx == 0 and not direct_labels),
                                     hovertemplate="trung vị<br>tháng %{x}: %{y:.2f}<extra></extra>"),
                          row=r, col=c)
            ends.setdefault(idx, []).append(("trung vị", med.iloc[-1] if len(med) else float("nan"), TEXT))
        fig.add_vline(x=0, line_dash="dot", line_color=TEXT, row=r, col=c)
    lo, hi = 0.0, 1.0
    if all_vals:
        lo, hi = np.percentile(all_vals, [2, 98]) if metric != "channels" else (min(all_vals), max(all_vals))
        pad = 0.08 * (hi - lo or 1)
        fig.update_yaxes(range=[lo - pad, hi + pad])
    fig.update_xaxes(range=[-24, 12], dtick=12)
    fig.update_xaxes(title_text="Tháng so với khởi phát", row=nrow)
    fig.update_yaxes(title_text=metric_label if nrow == 1 else None, col=1)
    for a in fig.layout.annotations:
        a.font.size = 12
    if direct_labels:
        # nhãn ở ô cuối của hàng đầu có dữ liệu (đầu cuối đường nằm sát lề phải nên nhãn tràn ra lề, không che dữ liệu)
        row1 = [i for i in range(min(ncol, len(waves))) if i in ends]
        if row1:
            k = row1[-1]
            end_labels(fig, ends[k], x=12, y_span=hi - lo or 1, row=1, col=k + 1)
        fig.update_layout(showlegend=False, height=250 * nrow + 110, margin=dict(l=10, r=70, t=50, b=10))
    else:
        # chú giải đặt TRÊN lưới ô (dưới thì chồng lên tiêu đề trục ngang)
        fig.update_layout(height=250 * nrow + 150, margin=dict(l=10, r=10, t=90, b=10),
                          legend=dict(orientation="h", yanchor="bottom", y=1.06, x=0))
    return style(fig)


SEVERITY_STYLE = {  # nét liền đậm và nét đứt: phân biệt được cả khi in trắng đen
    "nang": dict(color=TEXT, width=3, dash="solid", ghost=GHOST),
    "nhe": dict(color=ACCENT, width=2.5, dash="dash", ghost=hsl(205, 100, 35, 0.28)),
}


def severity_title(wave: str, n_heavy: int, n_mild: int) -> str:
    base = "Ngoài các làn sóng" if wave == "none" else f"Làn sóng {wave}"
    return f"{base}<br><span style='font-size:11px'>nặng {n_heavy} · chỉ 2σ {n_mild}</span>"


def severity_fig(win: pd.DataFrame, metric: str, waves: list[str], metric_label: str,
                 show_episodes: bool = False) -> go.Figure:
    """Mỗi ô một làn sóng: trung vị đợt nặng (3σ, nét liền) và trung vị đợt chỉ vượt 2σ (nét đứt), hai nhóm không chung đợt.

    win: kết quả analysis.fingerprint.severity_windows (có cột severity và pressure).
    """
    from crisis_atlas.analysis.fingerprint import SEVERITY_LABELS
    from crisis_atlas.config import settings

    smooth = int(settings()["fingerprint"]["smooth_months"])
    ncol = 4
    nrow = int(np.ceil(len(waves) / ncol))
    counts = win.groupby(["wave", "severity"]).episode.nunique()
    titles = [severity_title(w, int(counts.get((w, "nang"), 0)), int(counts.get((w, "nhe"), 0))) for w in waves]
    fig = make_subplots(rows=nrow, cols=ncol, subplot_titles=titles, shared_xaxes=True, shared_yaxes=True,
                        horizontal_spacing=0.03, vertical_spacing=0.16)
    all_vals: list[float] = []
    ends: dict[int, list[tuple[str, float, str]]] = {}
    for idx, w in enumerate(waves):
        r, c = idx // ncol + 1, idx % ncol + 1
        for sev in ("nang", "nhe"):
            g = win[(win.wave == w) & (win.severity == sev)]
            if g.empty:
                continue
            st = SEVERITY_STYLE[sev]
            if show_episodes:
                for ep, ge in g.groupby("episode"):
                    fig.add_trace(go.Scatter(x=ge.rel, y=ge[metric], mode="lines", showlegend=False,
                                             line=dict(color=st["ghost"], width=1, dash=st["dash"]),
                                             hovertemplate=f"{ep} ({SEVERITY_LABELS[sev]})<br>tháng %{{x}}: %{{y:.2f}}<extra></extra>"),
                                  row=r, col=c)
            med = _median_by_rel(g, metric)
            if smooth > 1:
                med = med.rolling(smooth, center=True, min_periods=1).mean()
            all_vals += g[metric].dropna().tolist() if show_episodes else med.dropna().tolist()
            n = g.episode.nunique()
            fig.add_trace(go.Scatter(x=med.index, y=med.values, mode="lines", name=SEVERITY_LABELS[sev],
                                     line=dict(color=st["color"], width=st["width"], dash=st["dash"]), legendgroup=sev,
                                     showlegend=False,
                                     hovertemplate=f"{SEVERITY_LABELS[sev]}, trung vị {n} đợt<br>tháng %{{x}}: %{{y:.2f}}<extra></extra>"),
                          row=r, col=c)
            ends.setdefault(idx, []).append(("nặng" if sev == "nang" else "chỉ 2σ",
                                             med.iloc[-1] if len(med) else float("nan"), st["color"]))
        fig.add_vline(x=0, line_dash="dot", line_color=TEXT, row=r, col=c)
    lo, hi = 0.0, 1.0
    if all_vals:
        lo, hi = np.percentile(all_vals, [2, 98]) if show_episodes else (min(all_vals), max(all_vals))
        pad = 0.08 * (hi - lo or 1)
        fig.update_yaxes(range=[lo - pad, hi + pad])
    fig.update_xaxes(range=[-24, 12], dtick=12)
    fig.update_xaxes(title_text="Tháng so với khởi phát", row=nrow)
    for a in fig.layout.annotations:
        a.font.size = 12
    row1 = [i for i in range(min(ncol, len(waves))) if len(ends.get(i, [])) == 2]
    if row1:
        end_labels(fig, ends[row1[-1]], x=12, y_span=hi - lo or 1, row=1, col=row1[-1] + 1)
    fig.update_layout(showlegend=False, height=270 * nrow + 120, margin=dict(l=10, r=70, t=70, b=10))
    return style(fig)
