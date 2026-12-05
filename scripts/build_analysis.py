"""Tuần 3: PCA hai chế độ, Neighborhood Lift, ablation B/C/D, hình tĩnh cho cổng 2.

    uv run python scripts/build_analysis.py            # đầy đủ (vài phút)
    uv run python scripts/build_analysis.py --quick    # bỏ ablation và bootstrap

Ghi:
  data/processed/state_space_historical.csv, state_space_blind.csv   PC1..PC6 + pha + Lift (không gian main_space, nhãn 3σ)
  data/processed/state_space_historical_percountry.csv                bản chuẩn hóa theo từng nước
  data/processed/pca_meta.json                                         phương sai giải thích, trustworthiness (cho app)
  reports/pca_summary.md, reports/pca_loadings_*.csv
  reports/ablation_summary.csv, ablation_by_wave.csv, ablation_bootstrap.csv, ablation.md
  reports/figures/pca_*.png
  data/processed/lift_rows.csv                                          Lift từng dòng của B, C, D (pre, normal; quy tắc chính, 3σ)
"""

from __future__ import annotations

import argparse
import json
import sys

import numpy as np
import pandas as pd

from crisis_atlas.analysis.ablation import paired_bootstrap, rules, run_ablation
from crisis_atlas.analysis.lift import neighbor_lift, summarize_over_k, wave_arrays
from crisis_atlas.analysis.pca import phase_separation, run_pca, trust_2d
from crisis_atlas.analysis.spaces import load_dataset
from crisis_atlas.config import FIGURES_DIR, PROCESSED_DIR, ROOT, settings
from crisis_atlas.viz.colors import PHASE_COLORS, PHASE_LABELS_VI, PHASE_ORDER

REPORTS = ROOT / "reports"


def state_space(df: pd.DataFrame, mode: str, space: str, scaling: str | None = None, with_lift: bool = True,
                episodes: pd.DataFrame | None = None):
    run = run_pca(df, mode, space, scaling)
    out = run.coords.copy()
    out["phase_3s"], out["y12_3s"], out["wave"] = df["phase_3s"].to_numpy(), df["y12_3s"].to_numpy(), df["wave"].to_numpy()
    if with_lift:
        cfg = settings()
        if mode == "blind":
            query = np.flatnonzero((df.date >= pd.Timestamp(cfg["period"]["replay_start"] + "-01")).to_numpy())
        else:
            query = np.arange(len(df))
        waves = wave_arrays(df, episodes, 3.0, mode)  # quy tắc làn sóng chính (lift.wave_rule)
        res = neighbor_lift(run.X, df, df.y12_3s.to_numpy(), df.phase_3s.to_numpy(), mode=mode, query=query, waves=waves)
        s = summarize_over_k(res)
        for c in ("lift", "lift_lo", "lift_hi"):
            out[c] = np.nan
            out.loc[query, c] = s[c].to_numpy()
        out["pi"], out["n_cand"] = np.nan, np.nan
        out.loc[query, "pi"], out.loc[query, "n_cand"] = res["pi"].to_numpy(), res["n_cand"].to_numpy()
    return run, out


def pca_figure(path, coords: pd.DataFrame, title: str, ev: np.ndarray) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
    ax = axes[0]
    for ph in PHASE_ORDER:
        s = coords[coords.phase_3s == ph]
        ax.scatter(s.PC1, s.PC2, s=7 if ph == "normal" else 14, alpha=0.35 if ph == "normal" else 0.8,
                   c=PHASE_COLORS[ph], label=f"{PHASE_LABELS_VI[ph]} (n={len(s)})", linewidths=0)
    ax.set_xlabel(f"PC1 ({ev[0]:.0%})")
    ax.set_ylabel(f"PC2 ({ev[1]:.0%})")
    ax.set_title(title + ": pha")
    ax.legend(fontsize=7, loc="best", markerscale=1.6)
    ax = axes[1]
    s = coords.dropna(subset=["lift"])
    sc = ax.scatter(s.PC1, s.PC2, c=np.clip(s.lift, 0, 4), cmap="viridis", s=8, linewidths=0)
    fig.colorbar(sc, ax=ax, label="Neighborhood Lift (k=20, cắt ở 4)")
    ax.set_xlabel(f"PC1 ({ev[0]:.0%})")
    ax.set_ylabel(f"PC2 ({ev[1]:.0%})")
    ax.set_title("Lift (tính trên không gian gốc, vẽ trên PC1-PC2)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    quick = ap.parse_args().quick
    cfg = settings()
    main_space = cfg["features"]["main_space"]
    df = load_dataset()
    episodes = pd.read_csv(REPORTS / "emp_episodes.csv", parse_dates=["onset", "end"])
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # ---------------- PCA + Lift cho không gian chính
    lines = [f"# PCA và Neighborhood Lift (không gian {main_space})\n",
             f"Mỗi dòng dữ liệu là một quốc gia–tháng của 12 nước; nhãn 3σ. Chế độ historical: chuẩn hóa và PCA fit toàn lịch sử. "
             f"Blind: fit đến {cfg['period']['calibration_end']} rồi đóng băng.\n"]
    meta: dict = {"space": main_space}
    for mode in ("historical", "blind"):
        run, out = state_space(df, mode, main_space, episodes=episodes)
        out.to_csv(PROCESSED_DIR / f"state_space_{mode}.csv", index=False)
        run.loadings.round(4).to_csv(REPORTS / f"pca_loadings_{mode}.csv", encoding="utf-8-sig")
        trust = trust_2d(run)
        meta[mode] = {"explained": [round(float(v), 4) for v in run.explained], "trust": round(trust, 4)}
        sep = phase_separation(run.coords, df.phase_3s)
        lines += [f"## Chế độ {mode}\n",
                  "Phương sai giải thích: " + ", ".join(f"PC{i + 1} {v:.1%}" for i, v in enumerate(run.explained))
                  + f". **PC1+PC2 = {run.explained[:2].sum():.1%}.**",
                  f"Độ tin cậy của bản chiếu 2D (trustworthiness, 20 láng giềng): **{trust:.3f}** (1 là hoàn hảo).\n",
                  "Loading của PC1, PC2 (đã nhân trọng số nhóm):\n", run.loadings[["PC1", "PC2"]].round(2).to_markdown(), "",
                  "Khác biệt giữa pha pre và normal trên từng thành phần (Cohen's d, mô tả):\n", sep.round(3).to_markdown(index=False), ""]
        pca_figure(FIGURES_DIR / f"pca_{main_space}_{mode}.png", out, f"PCA {main_space} · {mode}", run.explained)
        print(f"{mode}: PC1+PC2 {run.explained[:2].sum():.1%}, trust {trust:.3f}")
    run_pc, out_pc = state_space(df, "historical", main_space, scaling="per_country", with_lift=False)
    out_pc.to_csv(PROCESSED_DIR / "state_space_historical_percountry.csv", index=False)
    run_pc.loadings.round(4).to_csv(REPORTS / "pca_loadings_historical_percountry.csv", encoding="utf-8-sig")
    meta["historical_percountry"] = {"explained": [round(float(v), 4) for v in run_pc.explained], "trust": round(trust_2d(run_pc), 4)}
    (PROCESSED_DIR / "pca_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    lines += ["## Chuẩn hóa theo từng nước (historical)\n",
              f"PC1+PC2 = {run_pc.explained[:2].sum():.1%}; trustworthiness = {trust_2d(run_pc):.3f}. "
              "So sánh với bản chuẩn hóa chung ở trên: nếu hai bản đồ cho cùng câu chuyện thì kết luận không phụ thuộc cách chuẩn hóa.", ""]
    (REPORTS / "pca_summary.md").write_text("\n".join(lines), encoding="utf-8")

    if quick:
        return

    # ---------------- Ablation
    spaces = cfg["ablation"]["spaces"] + cfg["ablation"]["report_separately"] + cfg["ablation"]["sensitivity_spaces"]
    summ, by_wave, details = run_ablation(df, episodes, spaces)
    write_lift_rows(df, details)
    summ.round(4).to_csv(REPORTS / "ablation_summary.csv", index=False)
    by_wave.round(4).to_csv(REPORTS / "ablation_by_wave.csv", index=False)

    boots = []
    for rule in rules():
        for mode in ("historical", "blind"):
            for label in ("3s", "2s"):
                for cluster in ("ep_cluster", "wave_cluster"):
                    boots.append(paired_bootstrap(details, [("D", "B"), ("D", "C"), ("C", "B"), ("D_nofx", "B_nofx")],
                                                  mode, label, False, cluster, rule=rule))
    boot = pd.concat(boots, ignore_index=True)
    boot.round(4).to_csv(REPORTS / "ablation_bootstrap.csv", index=False)
    write_ablation_report(summ, by_wave, boot)
    print("ablation xong")


def write_lift_rows(df: pd.DataFrame, details: dict) -> None:
    """Lift từng dòng (trung bình qua k, đúng con số ablation dùng) cho B, C, D ở tháng pre và normal, quy tắc chính, 3σ.

    Chỉ ghi lại kết quả của cùng lần chạy ablation (không tính khác); dùng cho biểu đồ phân phối Lift.
    """
    rule = rules()[0]
    parts = []
    for mode in ("historical", "blind"):
        for space in ("B", "C", "D"):
            d = details[(space, mode, "3s", False, rule)]
            keep = d["pre"] | d["nor"]
            rows = d["rows"][keep]
            parts.append(pd.DataFrame({"date": df["date"].to_numpy()[rows], "country": df["country"].to_numpy()[rows],
                                       "mode": mode, "space": space, "rule": rule,
                                       "phase": np.where(d["pre"][keep], "pre", "normal"), "lift": d["lift"][keep]}))
    pd.concat(parts, ignore_index=True).to_csv(PROCESSED_DIR / "lift_rows.csv", index=False)


def write_ablation_report(summ: pd.DataFrame, by_wave: pd.DataFrame, boot: pd.DataFrame) -> None:
    main_rule, sens_rule = rules()
    names = {main_rule: f"quy tắc chính: làn sóng của đợt khởi phát kế tiếp ({main_rule})",
             sens_rule: f"độ nhạy: làn sóng theo lịch ({sens_rule})"}

    def fmt(g: pd.DataFrame) -> pd.DataFrame:
        t = g.assign(**{"Lift tại tháng pre (khoảng qua k)": g.apply(
            lambda r: f"{r.lift_pre:.2f} ({r.lift_pre_min:.2f}–{r.lift_pre_max:.2f})", axis=1)})
        return t[["space", "Lift tại tháng pre (khoảng qua k)", "lift_normal", "diff", "auc", "n_pre", "n_normal"]].rename(
            columns={"space": "không gian", "lift_normal": "Lift tại tháng normal", "diff": "hiệu", "auc": "AUC mô tả"}).round(3)

    out = ["# Ablation: không gian nào lộ ra cấu trúc khủng hoảng?\n",
           "B = nội tại (V, R); C = ngoại lực hiệu dụng; D = C + B; G = lực toàn cầu thô, báo cáo riêng. "
           "Lift tính trên không gian gốc, trung bình qua k = 10, 20, 30, 50; hiệu = Lift tháng pre − Lift tháng normal. "
           "**Đây là số liệu mô tả trong mẫu, không phải dự báo.**\n",
           "Hai quy tắc loại láng giềng cùng làn sóng được báo cáo song song: "
           f"**{main_rule}** (chính, chốt 2026-12-05) gán cho mỗi tháng làn sóng của đợt khởi phát kế tiếp (chế độ blind: tháng truy vấn dùng làn sóng theo lịch, "
           f"vì khởi phát kế tiếp của nó là tương lai) và **{sens_rule}** (độ nhạy) chỉ dùng làn sóng theo lịch của tháng.\n"]

    # bảng tóm tắt hai quy tắc cạnh nhau (3σ, hiệu pre − normal, không gian B/C/D)
    cmp_rows = []
    for mode in ("historical", "blind"):
        for rule in (main_rule, sens_rule):
            g = summ[(summ["mode"] == mode) & (summ.label == "3s") & (~summ.strict) & (summ.rule == rule)].set_index("space")
            cmp_rows.append({"chế độ": mode, "quy tắc": rule, **{f"{sp}": round(g.loc[sp, "diff"], 3) for sp in ("B", "C", "D")},
                             "D − B": round(g.loc["D", "diff"] - g.loc["B", "diff"], 3),
                             "C − B": round(g.loc["C", "diff"] - g.loc["B", "diff"], 3)})
    out += ["## Tóm tắt: hiệu (Lift pre − Lift normal), 3σ, theo hai quy tắc\n", pd.DataFrame(cmp_rows).to_markdown(index=False), ""]

    for rule in (main_rule, sens_rule):
        out += [f"# Bảng B/C/D · {names[rule]}\n"]
        for mode in ("historical", "blind"):
            for label, name in (("3s", "3σ (chính)"), ("2s", "2σ (độ nhạy)")):
                g = summ[(summ["mode"] == mode) & (summ.label == label) & (~summ.strict) & (summ.rule == rule)
                         & summ.space.isin(["B", "C", "D", "G"])]
                out += [f"## {mode} · {name} · {rule}\n", fmt(g).to_markdown(index=False), ""]
        g = summ[(summ["mode"] == "historical") & (summ.label == "3s") & (summ.strict) & (summ.rule == rule)
                 & summ.space.isin(["B", "C", "D", "G"])]
        out += [f"## historical · 3σ · biến thể nghiêm (loại mọi nước trong ±6 tháng) · {rule}\n", fmt(g).to_markdown(index=False),
                "Ở chế độ blind biến thể này trùng với bản thường vì láng giềng đã phải cách ít nhất 12 tháng.\n"]
        for mode in ("historical", "blind"):
            g = summ[(summ["mode"] == mode) & (summ.label == "3s") & (~summ.strict) & (summ.rule == rule)
                     & summ.space.isin(["B_nofx", "D_nofx", "B", "D"])]
            out += [f"## Độ nhạy: bỏ tỷ giá và dự trữ theo tháng khỏi nhóm R · {mode} · 3σ · {rule}\n", fmt(g).to_markdown(index=False), ""]
        w = by_wave[(by_wave.label == "3s") & (~by_wave.strict) & (by_wave.rule == rule) & by_wave.space.isin(["B", "C", "D"])].copy()
        w["hiệu"] = w.lift_pre - w.lift_normal
        for mode in ("historical", "blind"):
            pv = w[w["mode"] == mode].pivot(index="wave", columns="space", values="hiệu").round(2)
            n = w[(w["mode"] == mode) & (w.space == "D")].set_index("wave")["n_pre"]
            pv["n_pre (tháng)"] = n
            pv["D > B?"] = np.where(pv["D"] > pv["B"], "có", "không")
            out += [f"## Theo làn sóng của đợt kế tiếp · hiệu (pre − normal) · {mode} · 3σ · {rule}\n", pv.to_markdown(), "",
                    f"D hơn B ở {int((pv['D'] > pv['B']).sum())}/{len(pv)} làn sóng; D hơn C ở {int((pv['D'] > pv['C']).sum())}/{len(pv)}.\n"]
        b = boot[(boot.label == "3s") & (boot.rule == rule)].copy()
        b["khoảng 95%"] = b.apply(lambda r: f"[{r.ci_lo:.2f}, {r.ci_hi:.2f}]", axis=1)
        out += [f"## Bootstrap theo cụm, ghép đôi giữa hai không gian (3σ) · {rule}\n",
                "Cụm theo đợt coi các nước cùng làn sóng là độc lập nên khoảng quá hẹp (lạc quan). "
                "Cụm theo làn sóng thận trọng hơn nhưng có ít cụm. Khoảng chứa 0 nghĩa là chưa thấy khác biệt đáng tin.\n",
                b[["mode", "cluster", "pair", "diff_point", "khoảng 95%", "share_positive", "n_clusters_pre"]].round(3).to_markdown(index=False), ""]
    (REPORTS / "ablation.md").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
