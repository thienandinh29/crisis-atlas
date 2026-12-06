"""Chọn các nhiệm vụ US1 cho mini user study theo quy tắc cố định trong config (user_study.us1).

    uv run python scripts/select_us1_tasks.py

Nhiệm vụ: "Trong tháng X, theo kênh Y, 3 nước nào chịu ngoại lực hiệu dụng lớn nhất?"
Quy tắc chọn ca và độ cách biệt hạng 3–4 tham chiếu thang z của Module 2 trên toàn giai đoạn.
Trong buổi thử, app chuẩn hóa đến tháng được hỏi. Cùng một thang áp dụng cho mọi nước nên top 3 giữ nguyên.
Ghi: user_study/us1_tasks.csv (nhiệm vụ, bộ, tháng, kênh; KHÔNG có đáp án) và user_study/us1_tasks_key.csv (đáp án; không commit).
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from crisis_atlas.analysis.spaces import wave_of_month
from crisis_atlas.config import ROOT, settings
from crisis_atlas.viz import data


def candidate_months(z: pd.DataFrame, rule: dict, waves: dict) -> pd.DataFrame:
    """Các tháng hợp lệ của một kênh: trong khoảng, ngoài các làn sóng bị loại, nước 3 hơn nước 4 ít nhất min_gap."""
    lo, hi = (pd.Timestamp(m + "-01") for m in rule["months"])
    rows = []
    for t in z.columns:
        if not lo <= t <= hi or wave_of_month(t, waves) in rule["exclude_waves"]:
            continue
        s = z[t].dropna().sort_values(ascending=False)
        if len(s) < 4 or s.iloc[2] - s.iloc[3] < rule["min_gap_3rd_4th"]:
            continue
        rows.append({"month": t, "top": list(s.index[:3]), "z": list(s.values[:3].round(2)), "gap": round(s.iloc[2] - s.iloc[3], 2)})
    return pd.DataFrame(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = settings()
    rule = cfg["user_study"]["us1"]
    rng = np.random.default_rng(rule["seed"])
    panel = data.load_panel()
    channels = list(rng.permutation(list(cfg["transmission_channels"])))[: rule["n_tasks"]]
    set_of = {n: s for s, ns in rule["sets"].items() for n in ns}
    chosen: list[pd.Timestamp] = []
    tasks, keys = [], []
    for n, ch in enumerate(channels, start=1):
        z, _, _ = data.exposure_matrix(panel, ch)
        cand = candidate_months(z, rule, cfg["waves"])
        far = cand[[all(abs((m.year - c.year) * 12 + m.month - c.month) >= rule["min_months_apart"] for c in chosen)
                    for m in cand.month]]
        if far.empty:
            raise SystemExit(f"Không còn tháng hợp lệ cho kênh {ch}; nới quy tắc trong config rồi chạy lại.")
        pick = far.iloc[int(rng.integers(len(far)))]
        chosen.append(pick.month)
        tid = f"U{n}"
        tasks.append({"task": tid, "set": set_of[n], "month": f"{pick.month:%Y-%m}", "channel": ch})
        keys.append({"task": tid, "answer": " ".join(pick.top), "z_top3": " ".join(map(str, pick.z)), "gap_3rd_4th": pick.gap,
                     "n_candidate_months": len(cand)})
    out = ROOT / "user_study"
    pd.DataFrame(tasks).to_csv(out / "us1_tasks.csv", index=False, encoding="utf-8-sig")
    key = pd.DataFrame(tasks).merge(pd.DataFrame(keys), on="task")
    key.to_csv(out / "us1_tasks_key.csv", index=False, encoding="utf-8-sig")
    print(pd.DataFrame(tasks).to_string(index=False))
    print(f"Đáp án ghi vào {out / 'us1_tasks_key.csv'} (không commit).")


if __name__ == "__main__":
    main()
