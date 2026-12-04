"""Mini user study: sơ đồ đối trọng 2 × 2 và danh sách ca (không có đáp án)."""

from __future__ import annotations

import pandas as pd

from crisis_atlas.config import ROOT, settings

INTERFACE_NAMES = {"A": "CRISIS ATLAS (Blind Replay)", "B": "Baseline (dashboard chuỗi thời gian)"}
INTERFACE_CODE = {"atlas": "A", "baseline": "B"}


def load_cases() -> pd.DataFrame | None:
    path = ROOT / "user_study" / "cases.csv"
    return pd.read_csv(path) if path.exists() else None


def plan(participant: str) -> list[tuple[str, str]] | None:
    """[(giao diện, bộ ca), (giao diện, bộ ca)] theo thứ tự làm của người tham gia; None nếu mã không có trong sơ đồ."""
    p = settings()["user_study"]["design"].get(participant.strip().upper())
    return None if p is None else [(a, b) for a, b in p]


def expected_set(participant: str, interface: str) -> str | None:
    """Bộ ca mà người này phải làm với giao diện `interface` ('atlas' hoặc 'baseline')."""
    pl = plan(participant)
    if pl is None:
        return None
    code = INTERFACE_CODE[interface]
    return next((s for i, s in pl if i == code), None)


def plan_text(participant: str) -> str:
    pl = plan(participant)
    if pl is None:
        return "Mã không có trong sơ đồ (P1–P8)."
    return " → ".join(f"phần {n + 1}: {INTERFACE_NAMES[i]} với bộ {s}" for n, (i, s) in enumerate(pl))
