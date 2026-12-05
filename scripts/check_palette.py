"""Kiểm tra bảng màu với mù màu và bản in xám.

    uv run python scripts/check_palette.py

- Mô phỏng protanopia, deuteranopia, tritanopia bằng ma trận Machado, Oliveira & Fernandes (2009), mức nặng 1.0,
  áp dụng trên RGB tuyến tính (chỉ numpy, không thêm thư viện).
- Bản xám: độ chói tương đối Y (Rec. 709) rồi đổi sang CIELAB L*.
- Ghi reports/figures/palette_check.png (mỗi hàng một cách nhìn: thang phân kỳ, 4 pha kèm marker, 5 kênh).
- In: L* của 4 pha, chênh L* nhỏ nhất giữa hai pha bất kỳ, và khoảng cách màu ΔE (CIE76) nhỏ nhất giữa hai pha
  dưới từng dạng mù màu. Thoát với mã 1 nếu chênh L* < 15 (không đủ để in xám).
"""

from __future__ import annotations

import sys
from itertools import combinations

import numpy as np

from crisis_atlas.config import FIGURES_DIR
from crisis_atlas.viz.colors import (
    CHANNEL_COLORS,
    CHANNEL_DASH,
    CHANNEL_KEYS,
    DIVERGING,
    PHASE_COLORS,
    PHASE_LABELS_VI,
    PHASE_ORDER,
    PHASE_SYMBOLS,
)

MACHADO = {  # Machado et al. (2009), severity = 1.0
    "protanopia": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    "deuteranopia": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    "tritanopia": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}
MIN_DL = 15.0
CHANNEL_SHORT = ["Fed", "USD", "VIX", "Dầu", "GPR"]
DASH_MPL = {"solid": "-", "dash": (0, (5, 2)), "dot": (0, (1, 1.5)), "dashdot": "-.", "longdash": (0, (9, 3))}  # chênh L* tối thiểu giữa hai pha để in xám vẫn phân biệt


def hex_to_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(rgb: np.ndarray, kind: str) -> np.ndarray:
    """rgb: (..., 3) sRGB 0–1. Trả về sRGB đã mô phỏng."""
    if kind == "bình thường":
        return rgb
    if kind == "xám":
        y = to_linear(rgb) @ np.array([0.2126, 0.7152, 0.0722])
        return np.repeat(to_srgb(y)[..., None], 3, axis=-1)
    return to_srgb(to_linear(rgb) @ MACHADO[kind].T)


def lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB 0–1 -> CIELAB (D65)."""
    lin = to_linear(rgb)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = lin @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def diverging_strip(n: int = 256) -> np.ndarray:
    stops = np.array([s for s, _ in DIVERGING])
    cols = np.array([hex_to_rgb(c) for _, c in DIVERGING])
    t = np.linspace(0, 1, n)
    return np.stack([np.interp(t, stops, cols[:, k]) for k in range(3)], axis=-1)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    views = ["bình thường", "deuteranopia", "protanopia", "tritanopia", "xám"]
    phase_rgb = np.array([hex_to_rgb(PHASE_COLORS[p]) for p in PHASE_ORDER])
    chan_rgb = np.array([hex_to_rgb(CHANNEL_COLORS[c]) for c in CHANNEL_KEYS])
    strip = diverging_strip()
    mk = {"circle": "o", "triangle-up": "^", "x": "x", "square": "s"}

    fig, axes = plt.subplots(len(views), 3, figsize=(13, 1.35 * len(views) + 0.6),
                             gridspec_kw={"width_ratios": [3, 2.2, 2.2]})
    report = []
    for r, v in enumerate(views):
        ax = axes[r, 0]
        ax.imshow(simulate(strip, v)[None, :, :], aspect="auto", extent=[-3, 3, 0, 1])
        ax.set_yticks([])
        ax.set_xticks([-3, -2, -1, 0, 1, 2, 3])
        ax.set_ylabel(v, rotation=0, ha="right", va="center", fontsize=10)
        if r == 0:
            ax.set_title("Thang z-score: xanh dương = thấp, cam = cao", fontsize=10)
        ax = axes[r, 1]
        sim = simulate(phase_rgb, v)
        for i, p in enumerate(PHASE_ORDER):
            ax.add_patch(plt.Rectangle((i, 0), 0.9, 1, color=sim[i]))
            ax.scatter(i + 0.45, 0.5, marker=mk[PHASE_SYMBOLS[p]], s=90, color="white" if p in ("crisis", "post") else "black",
                       linewidths=2)
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 1)
        ax.axis("off")
        if r == 0:
            ax.set_title("4 pha, marker dự phòng:\n" + " · ".join(PHASE_LABELS_VI[p].split(" (")[0] for p in PHASE_ORDER),
                         fontsize=9)
        ax = axes[r, 2]
        simc = simulate(chan_rgb, v)
        for i, ch in enumerate(CHANNEL_KEYS):  # mỗi kênh: một đoạn nét đúng màu và kiểu nét dùng trong app
            y = 1 - (i + 0.5) / len(CHANNEL_KEYS)
            ax.plot([0, 1], [y, y], color=simc[i], linewidth=4, linestyle=DASH_MPL[CHANNEL_DASH[ch]])
            ax.text(1.03, y, CHANNEL_SHORT[i], va="center", fontsize=8)
        ax.set_xlim(0, 1.3)
        ax.set_ylim(0, 1)
        ax.axis("off")
        if r == 0:
            ax.set_title("5 kênh ngoại lực (nét dự phòng)", fontsize=10)
        lab_p = lab(sim)
        de = min(float(np.linalg.norm(lab_p[i] - lab_p[j])) for i, j in combinations(range(4), 2))
        lab_c = lab(simc)
        de_c = min(float(np.linalg.norm(lab_c[i] - lab_c[j])) for i, j in combinations(range(len(CHANNEL_KEYS)), 2))
        report.append((v, de, de_c))
    fig.suptitle("Kiểm tra bảng màu CRISIS ATLAS: mô phỏng mù màu (Machado 2009) và bản in xám", fontsize=12)
    fig.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / "palette_check.png"
    fig.savefig(out, dpi=130)
    plt.close(fig)

    L = lab(phase_rgb)[:, 0]
    print("L* của 4 pha:", ", ".join(f"{p} {v:.1f}" for p, v in zip(PHASE_ORDER, L, strict=True)))
    dl = min(abs(L[i] - L[j]) for i, j in combinations(range(4), 2))
    print(f"Chênh L* nhỏ nhất giữa hai pha: {dl:.1f} (yêu cầu >= {MIN_DL:.0f})")
    for v, de, de_c in report:
        print(f"ΔE nhỏ nhất ({v}): 4 pha {de:.1f} · 5 kênh {de_c:.1f}")
    s = diverging_strip(7)
    Ls = lab(s)[:, 0]
    print("L* của thang phân kỳ tại z = −3..3:", ", ".join(f"{v:.0f}" for v in Ls))
    print(f"Đã ghi {out}")
    if dl < MIN_DL:
        sys.exit(1)


if __name__ == "__main__":
    main()
