"""Tuần 2: dựng bảng quốc gia–tháng và nhãn EMP.

    uv run python scripts/build_panel.py

Ghi:
  data/processed/panel.csv          đặc trưng G, B, V, R, E theo quốc gia–tháng
  data/processed/force_spectrum.csv 5 lực toàn cầu (thô và z-score) cho module 1
  data/processed/fx_reserves.csv    tỷ giá và dự trữ theo tháng (cuối kỳ) cho module 5
  data/processed/labels.csv         EMP, đợt, pha, y12 cho ngưỡng 3σ (chính) và 2σ (độ nhạy)
  reports/emp_episodes.csv          danh sách đợt (cả hai ngưỡng)
  reports/emp_episode_list.csv      bản gọn: nước, tháng khởi phát, độ dài (cả hai ngưỡng, 12 nước chính)
  reports/emp_params.csv            σ_e, σ_r, mean, sd, ngưỡng theo nước
  reports/panel_quality.md          thiếu dữ liệu, nguồn nợ ngắn hạn
  reports/labels_summary.md         số đợt theo nước/làn sóng, số tháng theo pha
"""

from __future__ import annotations

import sys

import pandas as pd

from crisis_atlas.config import PROCESSED_DIR, ROOT, settings
from crisis_atlas.features.panel import build_panel, force_spectrum, fx_reserves
from crisis_atlas.labels.emp import build_labels

REPORTS = ROOT / "reports"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    cfg = settings()
    main_k, sens_k = cfg["labels"]["emp"]["threshold_main"], cfg["labels"]["emp"]["threshold_sensitivity"]
    core = list(cfg["countries"])

    # ---- bảng đặc trưng
    panel = build_panel()
    panel.to_csv(PROCESSED_DIR / "panel.csv", index=False)
    print(f"panel: {panel.shape[0]} dòng × {panel.shape[1]} cột")
    spectrum = force_spectrum()
    spectrum.to_csv(PROCESSED_DIR / "force_spectrum.csv", index=False)
    print(f"force_spectrum: {spectrum.shape[0]} tháng, thiếu: {int(spectrum.isna().sum().sum())} ô")
    fxr = fx_reserves()
    fxr.to_csv(PROCESSED_DIR / "fx_reserves.csv", index=False)
    print(f"fx_reserves: {len(fxr)} dòng")

    # ---- nhãn
    lab_main, eps_main, par_main = build_labels(main_k)
    lab_sens, eps_sens, par_sens = build_labels(sens_k)
    keep = ["date", "country", "emp", "threshold", "exceed", "phase", "episode_id", "y_h"]
    labels = lab_main[keep].merge(
        lab_sens[keep].drop(columns=["emp"]), on=["date", "country"], suffixes=("_3s", "_2s"))
    labels = labels.rename(columns={"threshold_3s": "thr_3s", "threshold_2s": "thr_2s",
                                    "y_h_3s": "y12_3s", "y_h_2s": "y12_2s"})
    labels.to_csv(PROCESSED_DIR / "labels.csv", index=False)
    episodes = pd.concat([eps_main, eps_sens], ignore_index=True)
    episodes.to_csv(REPORTS / "emp_episodes.csv", index=False, encoding="utf-8-sig")
    pd.concat([par_main, par_sens]).round(5).to_csv(REPORTS / "emp_params.csv", index=False, encoding="utf-8-sig")

    # bản gọn của danh sách đợt (nước, tháng khởi phát, độ dài) để đối chiếu và nộp
    lst = episodes[episodes.country.isin(core)].copy()
    lst["threshold"] = lst.k.map(lambda k: f"{k:g}σ")
    lst["onset_month"], lst["end_month"] = lst.onset.dt.strftime("%Y-%m"), lst.end.dt.strftime("%Y-%m")
    lst[["country", "threshold", "onset_month", "end_month", "length_months", "n_exceed_months", "wave", "pre_window"]]         .sort_values(["threshold", "onset_month", "country"])         .to_csv(REPORTS / "emp_episode_list.csv", index=False, encoding="utf-8-sig")

    # ---- báo cáo chất lượng bảng
    cols = [c for c in panel.columns if c not in ("date", "country", "st_debt_src")]
    na = panel[panel.country.isin(core)].groupby("country")[cols].apply(lambda g: g.isna().sum())
    src = (panel[panel.country.isin(core)].groupby(["country", "st_debt_src"]).size().unstack(fill_value=0))
    q = ["# Chất lượng bảng quốc gia–tháng\n",
         f"{panel.date.min():%Y-%m} → {panel.date.max():%Y-%m}, {len(core)} nước + VNM minh họa, "
         f"{panel.shape[1]} cột.\n",
         "## Số ô thiếu theo nước (12 nước chính)\n", "Tổng số ô thiếu: " + str(int(na.to_numpy().sum())) + "\n",
         na.loc[:, na.sum() > 0].to_markdown() if na.to_numpy().sum() else "Không thiếu ô nào.", "",
         "## Nguồn nợ ngắn hạn/dự trữ (số tháng dùng WDI vs BIS)\n", src.to_markdown(), "",
         "## Quy tắc thời gian\n",
         "- Biến năm Y chỉ có từ tháng (12/Y + độ trễ): " + str(cfg["anti_leakage"]["annual_publication_lag_months"]) + ".",
         "- Ngoại lực hiệu dụng E = lực toàn cầu tháng t × phơi nhiễm đã công bố (trễ ≥ 12 tháng).",
         "- `fx_chg_12m_lag1`, `reserves_chg_12m_lag1` chỉ dùng tháng ≤ t−1; nhóm này phải bỏ ra để kiểm tra độ nhạy.", ""]
    (REPORTS / "panel_quality.md").write_text("\n".join(q), encoding="utf-8")

    # ---- báo cáo nhãn
    s = ["# Tóm tắt nhãn EMP\n",
         f"Ngưỡng chính {main_k}σ, độ nhạy {sens_k}σ. σ riêng từng nước, tính trên "
         f"{cfg['period']['start']} → {cfg['period']['calibration_end']}. 12 nước chính (không tính VNM).\n"]
    for k, eps in ((main_k, eps_main), (sens_k, eps_sens)):
        e = eps[eps.country.isin(core)]
        inw = e[~e.pre_window]
        s += [f"## Ngưỡng {k}σ\n",
              f"- Số đợt có khởi phát trong cửa sổ nghiên cứu: **{len(inw)}** "
              f"(trong giai đoạn hiệu chỉnh: {int(inw.in_calibration.sum())}, từ 2006: {int((~inw.in_calibration).sum())}).",
              f"- Đợt khởi phát trước {cfg['period']['start']} (chỉ để pha phủ vào đầu cửa sổ): {int(e.pre_window.sum())}.",
              "", "Số đợt theo nước:\n", inw.groupby("country").size().reindex(core, fill_value=0).to_frame("đợt").T.to_markdown(), "",
              "Số đợt theo làn sóng:\n", inw.groupby("wave").size().to_frame("đợt").T.to_markdown(), ""]
        ph = (lab_main if k == main_k else lab_sens)
        ph = ph[ph.country.isin(core)]
        s += ["Số quốc gia–tháng theo pha:\n", ph.phase.value_counts().to_frame("tháng").T.to_markdown(), "",
              f"Tỷ lệ nền π₁₂ (trung bình y12, bỏ tháng chưa quan sát hết): {ph.y_h.mean():.3f}; "
              f"số tháng y12 chưa xác định: {int(ph.y_h.isna().sum())}.", ""]
    s += ["## Lưu ý đọc kết quả\n",
          "- Ngưỡng lấy theo σ riêng từng nước nên nước ít biến động ở giai đoạn hiệu chỉnh (IND, CHL) có ngưỡng thấp "
          "và nhiều đợt biên độ nhỏ; nước có cú sốc lớn ngay trong giai đoạn hiệu chỉnh (IDN) có ngưỡng cao.",
          "- Chưa đối chiếu Laeven & Valencia (cần tải tay, xem plan.md).", ""]
    (REPORTS / "labels_summary.md").write_text("\n".join(s), encoding="utf-8")
    print("episodes 3σ (12 nước, trong cửa sổ):", int((~eps_main[eps_main.country.isin(core)].pre_window).sum()))
    print("episodes 2σ (12 nước, trong cửa sổ):", int((~eps_sens[eps_sens.country.isin(core)].pre_window).sum()))


if __name__ == "__main__":
    main()
