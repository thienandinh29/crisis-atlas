"""Vẽ wireframe dashboard cho hai User Story bằng khối đơn giản.

    uv run python scripts/make_wireframes.py

Ghi reports/figures/wireframe_us1.png và wireframe_us2.png. Chỉ dùng khối chữ nhật, nhãn và số thứ tự đọc; không có dữ liệu thật.
Màu lấy từ crisis_atlas.viz.colors (xám trung tính; màu nhấn dùng cho chỗ mắt cần dừng lại).
"""

from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from crisis_atlas.config import FIGURES_DIR
from crisis_atlas.viz.colors import ACCENT, BG, GRID, TEXT, TEXT_MUTED, THRESHOLD, hsl

BLOCK = hsl(0, 0, 94)
BLOCK_EDGE = hsl(0, 0, 62)
FOCUS = hsl(205, 60, 92)   # khối chính của câu chuyện: nền xanh nhạt, viền màu nhấn
W, H = 16.0, 9.6


def block(ax, x, y, w, h, title, sub="", n=None, focus=False, fs=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", linewidth=2.2 if focus else 1.2,
                                edgecolor=ACCENT if focus else BLOCK_EDGE, facecolor=FOCUS if focus else BLOCK))
    ax.text(x + 0.2, y + h - 0.22, title, ha="left", va="top", fontsize=fs, fontweight="bold", color=TEXT)
    if sub:
        ax.text(x + 0.2, y + h - 0.62, sub, ha="left", va="top", fontsize=fs - 2, color=TEXT_MUTED, linespacing=1.35)
    if n is not None:  # số thứ tự đọc
        ax.add_patch(plt.Circle((x - 0.05, y + h - 0.05), 0.28, color=ACCENT, zorder=5))
        ax.text(x - 0.05, y + h - 0.05, str(n), ha="center", va="center", color=BG, fontsize=11, fontweight="bold", zorder=6)


def sidebar(ax, items):
    block(ax, 0.2, 0.2, 2.6, H - 1.5, "Thanh bên")
    for i, t in enumerate(items):
        ax.add_patch(FancyBboxPatch((0.4, H - 2.55 - i * 0.95), 2.2, 0.65, boxstyle="round,pad=0,rounding_size=0.08", linewidth=1,
                                    edgecolor=BLOCK_EDGE, facecolor=BG))
        ax.text(0.55, H - 2.22 - i * 0.95, t, fontsize=9, va="center", color=TEXT)


def mini_bars(ax, x, y, w, h, n=36, seed=3):
    """Vài thanh xám trong khối để gợi dạng biểu đồ (không phải dữ liệu)."""
    import numpy as np

    rng = np.random.default_rng(seed)
    hs = rng.uniform(0.15, 1.0, n)
    for i, v in enumerate(hs):
        ax.add_patch(plt.Rectangle((x + i * w / n, y), w / n * 0.7, v * h, color=hsl(0, 0, 80), linewidth=0))


def arrow(ax, p, q, text="", color=THRESHOLD, rad=0.15):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, linewidth=2, color=color,
                                 connectionstyle=f"arc3,rad={rad}", zorder=4))
    if text:
        ax.text((p[0] + q[0]) / 2 + 0.15, (p[1] + q[1]) / 2, text, fontsize=9, color=color, fontweight="bold", va="center")


def canvas(title: str):
    fig, ax = plt.subplots(figsize=(W, H), dpi=100)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.text(0.2, H - 0.25, title, fontsize=15, fontweight="bold", va="top", color=TEXT)
    ax.plot([0.2, W - 0.2], [H - 0.95, H - 0.95], color=GRID, linewidth=1.5)
    return fig, ax


def us1():
    fig, ax = canvas("Wireframe US1 · Giám đốc rủi ro: ngoại lực đang tích tụ ở đâu, nước nào phơi nhiễm nhiều nhất")
    sidebar(ax, ["Khoảng thời gian", "Quốc gia", "Chế độ"])
    x0, wmain = 3.1, W - 3.3
    block(ax, x0, 6.45, wmain, 1.9, "Module 1 · Global Force Spectrum",
          "5 hàng lực toàn cầu × 360 tháng; viền chấm = các làn sóng; thanh dưới = số nước khởi phát", n=1, focus=True)
    mini_bars(ax, x0 + 0.4, 6.6, wmain - 0.8, 0.6)
    block(ax, x0, 3.35, wmain, 2.9, "Module 2 · Exposure Matrix", "12 nước × tháng, mỗi kênh một tab; chấm trắng = khởi phát", n=2, focus=True)
    for i in range(12):
        ax.add_patch(plt.Rectangle((x0 + 0.4, 3.5 + i * 0.15), wmain - 0.8, 0.14, color=hsl(0, 0, 86 + (i % 3) * 3), linewidth=0))
    block(ax, x0, 0.2, wmain * 0.55 - 0.1, 2.95, "Bản đồ 12 nước", "chọn tháng và đại lượng; viền đỏ sẫm = khởi phát; bấm nước để chọn", n=3, focus=True)
    block(ax, x0 + wmain * 0.55 + 0.1, 0.2, wmain * 0.45 - 0.1, 2.95, "3 nước chịu áp lực lớn nhất",
          "bảng theo từng kênh trong khoảng đang chọn", n=4)
    arrow(ax, (x0 + wmain * 0.3, 3.2), (x0 + wmain * 0.3, 3.55), "bấm nước → hàng sáng", rad=0.0)
    ax.text(x0, 0.0, "Thứ tự đọc: xu hướng chung (1) → ai bị nặng, qua kênh nào (2) → ở đâu (3) → con số xếp hạng (4).",
            fontsize=9.5, color=TEXT_MUTED, va="bottom")
    fig.savefig(FIGURES_DIR / "wireframe_us1.png", dpi=100, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def us2():
    fig, ax = canvas("Wireframe US2 · Chuyên viên: trạng thái hiện tại giống giai đoạn nào trong lịch sử, và chúng kết thúc ra sao")
    sidebar(ax, ["Quốc gia", "Chế độ (historical / blind)", "Khoảng thời gian"])
    x0, wmain = 3.1, W - 3.3
    block(ax, x0, 7.75, wmain, 0.95, "Chọn nước và tháng khóa (Blind Replay)", "chỉ dữ liệu đến hết tháng đã khóa", n=1, fs=10)
    half = wmain / 2 - 0.1
    block(ax, x0, 4.35, half, 3.25, "Module 3 · Bản đồ trạng thái PCA", "màu và marker theo pha; quỹ đạo nước đang chọn; phương sai giữ lại", n=2, focus=True)
    ax.add_patch(plt.Circle((x0 + half * 0.45, 5.4), 0.55, color=hsl(0, 0, 82)))
    ax.add_patch(plt.Circle((x0 + half * 0.6, 5.0), 0.35, color=hsl(0, 0, 70)))
    block(ax, x0 + half + 0.2, 4.35, half, 3.25, "Lift theo thời gian", "đường = k mặc định; dải = khoảng qua k; ẩn khi thiếu láng giềng", n=3, focus=True)
    block(ax, x0, 1.55, half, 2.6, "Giai đoạn tương tự (Module 5)", "5 giai đoạn gần nhất đã biết kết cục: có / không khởi phát", n=4)
    block(ax, x0 + half + 0.2, 1.55, half, 2.6, "Module 4 · Crisis Fingerprint", "mỗi làn sóng một ô, cùng thang, −24 đến +12 tháng", n=5, focus=True)
    block(ax, x0, 0.2, wmain, 1.15, "Tự phán đoán, rồi mở kết quả", "bất ổn / ổn + độ tự tin 1–5 → nhãn thật và EMP 24 tháng sau", n=6, fs=10)
    arrow(ax, (x0 + half * 0.5, 4.3), (x0 + half * 0.5, 4.15), "", rad=0.0)
    fig.savefig(FIGURES_DIR / "wireframe_us2.png", dpi=100, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    us1()
    us2()
    print("Đã ghi", FIGURES_DIR / "wireframe_us1.png", "và", FIGURES_DIR / "wireframe_us2.png")


if __name__ == "__main__":
    main()
