"""Ablation: không gian nào lộ ra cấu trúc khủng hoảng?

Cùng tập quan sát, cùng quy tắc tìm láng giềng; chỉ đổi không gian đặc trưng (B, C, D; G báo cáo riêng).
Chỉ số mô tả (không phải dự báo), tính trên tháng có nhãn y rõ ràng:
  - Lift trung bình tại tháng "pre" (tiền khủng hoảng, y = 1);
  - Lift trung bình tại tháng "normal" (bình thường, y = 0);
  - hiệu hai số trên và AUC xếp hạng giữa hai nhóm (mô tả trong mẫu);
  - tất cả tính trung bình qua k = 10, 20, 30, 50, kèm khoảng min/max qua k;
  - tách theo làn sóng của đợt khủng hoảng kế tiếp.
Tháng crisis và post không vào chỉ số vì không phải "bình thường".
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

from crisis_atlas.config import settings

from .lift import neighbor_lift, next_onset, wave_arrays
from .pca import run_pca

LABELS = {"3s": 3.0, "2s": 2.0}


def cfg_rule() -> str:
    return settings()["lift"]["wave_rule"]


def rules() -> list[str]:
    lc = settings()["lift"]
    return [lc["wave_rule"], lc["wave_rule_sensitivity"]]


def _auc(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    if len(a) == 0 or len(b) == 0:
        return np.nan
    return float(mannwhitneyu(a, b).statistic / (len(a) * len(b)))


def run_combo(df: pd.DataFrame, episodes: pd.DataFrame, space: str, mode: str, label: str,
              strict: bool, run=None, rule: str | None = None) -> tuple[dict, list[dict], dict]:
    """Trả về (dòng tóm tắt, các dòng theo làn sóng, chi tiết từng dòng để bootstrap). `run`: PcaRun dựng sẵn.

    rule: quy tắc làn sóng khi loại láng giềng ('onset' chính, 'calendar' độ nhạy; mặc định theo config).
    """
    rule = rule or cfg_rule()
    cfg = settings()
    ks = cfg["lift"]["k_values"]
    run = run or run_pca(df, mode, space)
    y, phase = df[f"y12_{label}"].to_numpy(), df[f"phase_{label}"].to_numpy()
    if mode == "blind":
        query = np.flatnonzero((df.date >= pd.Timestamp(cfg["period"]["replay_start"] + "-01")).to_numpy())
    else:
        query = np.arange(len(df))
    waves = wave_arrays(df, episodes, LABELS[label], mode, rule)
    res = neighbor_lift(run.X, df, y, phase, mode=mode, query=query, strict=strict, waves=waves)
    ph, yy = phase[query], y[query]
    pre = (ph == "pre") & ~np.isnan(yy)
    nor = (ph == "normal") & ~np.isnan(yy)
    kcols = [f"lift_k{k}" for k in ks]
    L = res[kcols].to_numpy()
    pre_by_k = np.nanmean(L[pre], axis=0)
    nor_by_k = np.nanmean(L[nor], axis=0)
    auc_by_k = np.array([_auc(L[pre, c], L[nor, c]) for c in range(len(ks))])
    summary = {
        "space": space, "mode": mode, "label": label, "strict": strict, "rule": rule,
        "lift_pre": pre_by_k.mean(), "lift_pre_min": pre_by_k.min(), "lift_pre_max": pre_by_k.max(),
        "lift_normal": nor_by_k.mean(), "diff": (pre_by_k - nor_by_k).mean(), "auc": auc_by_k.mean(),
        "n_pre": int(pre.sum()), "n_normal": int(nor.sum()),
    }
    nxt = next_onset(df, episodes, LABELS[label])
    waves = nxt["wave"].to_numpy()[query]
    onset = nxt["onset_idx"].to_numpy()[query]
    country = df["country"].to_numpy()[query]
    year = df["date"].dt.year.to_numpy()[query]
    # cụm để bootstrap: pre -> đợt (nước + khởi phát) hoặc làn sóng; normal -> khối nước-năm
    ep_cluster = np.where(pre, [f"{c}|{o}" for c, o in zip(country, onset, strict=True)],
                          [f"{c}|{y}" for c, y in zip(country, year, strict=True)])
    wave_cluster = np.where(pre & (waves != "none") & (waves != ""), waves, ep_cluster)
    detail = {"lift": L.mean(axis=1), "pre": pre, "nor": nor, "ep_cluster": ep_cluster, "wave_cluster": wave_cluster,
              "rows": query}  # chỉ số dòng của df ứng với từng phần tử (để lưu Lift từng dòng; không đổi cách tính)
    by_wave = []
    for w in sorted(set(waves[pre])):
        sel = pre & (waves == w)
        by_wave.append({"space": space, "mode": mode, "label": label, "strict": strict, "rule": rule, "wave": w,
                        "n_pre": int(sel.sum()), "lift_pre": np.nanmean(L[sel], axis=0).mean(),
                        "lift_normal": nor_by_k.mean()})
    return summary, by_wave, detail


def run_ablation(df: pd.DataFrame, episodes: pd.DataFrame, spaces: list[str],
                 modes=("historical", "blind"), labels=("3s", "2s"), stricts=(False, True),
                 progress=print) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    rows, wave_rows, details = [], [], {}
    for space in spaces:
        for mode in modes:
            run = run_pca(df, mode, space)  # PCA không cần cho Lift nhưng cho X đã chuẩn hóa đúng chế độ
            for label in labels:
                for rule in rules():
                    for strict in stricts:
                        if strict and mode == "blind":
                            continue  # blind đã loại láng giềng trong 12 tháng gần nhất nên strict (±6 tháng) trùng lặp
                        s, w, d = run_combo(df, episodes, space, mode, label, strict, run, rule)
                        rows.append(s)
                        wave_rows += w
                        details[(space, mode, label, strict, rule)] = d
            progress(f"  ablation {space} / {mode} xong")
    return pd.DataFrame(rows), pd.DataFrame(wave_rows), details


def paired_bootstrap(details: dict, pairs: list[tuple[str, str]], mode: str, label: str, strict: bool,
                     cluster: str = "ep_cluster", n_boot: int = 2000, seed: int = 0,
                     rule: str | None = None) -> pd.DataFrame:
    """Bootstrap theo cụm, ghép đôi giữa hai không gian (cùng cụm được chọn cho cả hai).

    Chỉ số: diff = Lift TB tại tháng pre − Lift TB tại tháng normal. Khoảng 95% theo phân vị.
    cluster='ep_cluster': cụm theo đợt (lạc quan: coi các nước cùng làn sóng độc lập).
    cluster='wave_cluster': cụm theo làn sóng (thận trọng, ít cụm nên khoảng rộng).
    """
    rng = np.random.default_rng(seed)
    rule = rule or cfg_rule()
    rows = []
    spaces = sorted({s for p in pairs for s in p})
    base = details[(spaces[0], mode, label, strict, rule)]
    pre, nor = base["pre"], base["nor"]

    def groups(mask):
        keys = base[cluster][mask]
        u, inv = np.unique(keys, return_inverse=True)
        return np.flatnonzero(mask), inv, len(u)

    gp, gp_inv, n_pre_c = groups(pre)
    gn, gn_inv, n_nor_c = groups(nor)

    def stat(space, w_pre, w_nor):
        L = details[(space, mode, label, strict, rule)]["lift"]
        lp, ln = L[gp], L[gn]
        okp, okn = ~np.isnan(lp), ~np.isnan(ln)
        return (np.sum(w_pre[gp_inv] * lp * okp) / np.sum(w_pre[gp_inv] * okp)
                - np.sum(w_nor[gn_inv] * ln * okn) / np.sum(w_nor[gn_inv] * okn))

    draws = {s: np.empty(n_boot) for s in spaces}
    for b in range(n_boot):
        w_pre = np.bincount(rng.integers(0, n_pre_c, n_pre_c), minlength=n_pre_c).astype(float)
        w_nor = np.bincount(rng.integers(0, n_nor_c, n_nor_c), minlength=n_nor_c).astype(float)
        for s in spaces:
            draws[s][b] = stat(s, w_pre, w_nor)
    ones_p, ones_n = np.ones(n_pre_c), np.ones(n_nor_c)
    for a, c in pairs:
        d = draws[a] - draws[c]
        rows.append({"mode": mode, "label": label, "strict": strict, "rule": rule, "cluster": cluster, "pair": f"{a} − {c}",
                     "diff_point": stat(a, ones_p, ones_n) - stat(c, ones_p, ones_n),
                     "ci_lo": np.percentile(d, 2.5), "ci_hi": np.percentile(d, 97.5),
                     "share_positive": float((d > 0).mean()), "n_clusters_pre": n_pre_c})
    return pd.DataFrame(rows)
