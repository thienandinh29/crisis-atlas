# CRISIS ATLAS: work log

What was done, in order, newest at the bottom. Each entry says what changed, which files, and what is not verified.
Plan and decisions: [plan.md](plan.md). Original proposal: [docs/references/proposal_original.md](docs/references/proposal_original.md).

---

## 2026-12-04 · Week 0 · Workspace setup

- Created the folder tree: `config/`, `data/{raw,external,interim,processed}`, `src/crisis_atlas/{data,features,labels,analysis,viz}`, `scripts/`, `app/`, `notebooks/`, `docs/`, `reports/`, `user_study/`, `tests/`.
- Python 3.11 environment with `uv` (`pyproject.toml`, `uv.lock`): pandas, scikit-learn, statsmodels, plotly, streamlit, python-docx, jupyterlab, pytest, ruff. UMAP is optional.
- `config/settings.yaml` holds the proposal's fixed parameters (period 1995-01 to 2024-12, calibration to 2005-12, EMP thresholds 3σ main / 2σ sensitivity, merge gap 6 months, 6 crisis waves, transmission-channel matrix, Lift settings, ablation spaces B/C/D). `config/sources.yaml` holds series codes.
- Streamlit app shell: `app/Home.py` plus 5 placeholder pages for the 5 modules.
- Six Word templates in `docs/` built by `scripts/make_docs.py` (proposal, report outline, data log, user study, defense script, 6-week plan). Do not re-run with `--force` after editing them by hand.
- `README.md`, `CLAUDE.md` (project rules, anti-leakage), `.gitignore` (data not committed).
- Commit `2d45610`.

## 2026-12-04 · Week 1 · Data download and coverage (Gate 1)

- Downloaders in `src/crisis_atlas/data/`: FRED, BIS, IMF (new SDMX API), World Bank WDI (bulk CSV: the JSON API timed out), GPR and Chinn–Ito Excel files. `scripts/download_data.py` fetches all and writes `data/raw/MANIFEST.csv`.
- `scripts/check_coverage.py` writes `reports/coverage_summary.md` and `reports/coverage_long.csv`.
- **Gate 1 result:** monthly exchange rate and reserves are complete for all 12 countries from 1995-01 to 2024-12. The 2000 fallback is not needed.
- Gaps found and how they were filled:
  - Short-term external debt missing for KOR, MYS, CHL in WDI: use BIS bank claims with remaining maturity up to 1 year (`bis_st_claims_usd`) divided by IMF reserves. Weak match with WDI in ARG, THA, ZAF (see `reports/bis_vs_wdi.csv`).
  - Argentina inflation: no CPI before 2017 in WDI, IMF or FRED. Use GDP-deflator inflation for ARG.
  - Chinn–Ito ends 2023 (no newer file): carry 2023 forward.
  - Private credit: switched to `FD.AST.PRVT.GD.ZS` (complete for all 12).
- IMF and FRED exchange rates agree (median difference about 0.1%).
- Not done: Laeven & Valencia crisis list (manual download needed).
- Commit `3f9b195`.

## 2026-12-04 · Week 2 · Started

- Goal: build the country-month panel and the EMP crisis labels.
- This log and `plan.md` created.
- Config (`config/settings.yaml`): wrote down the publication lags (WDI 12 months, BIS-composite 12, Chinn–Ito 18; annual year Y is usable from month 12/Y + lag) and the EMP rules (threshold = country mean + k·sd of EMP over 1995-01..2005-12, one-sided; episodes merge when exceed-months are less than 6 months apart; onset = first exceed month).
- BIS short-term claims re-downloaded from 1990 (was 1995) so KOR, MYS, CHL have a debt ratio from 1995-01 after the 12-month lag.
- `src/crisis_atlas/features/panel.py`: country-month panel (13 countries × 360 months, 25 columns): global forces, exposure, vulnerability, resilience, effective forces `E_*` from the transmission matrix in config. The 12 main countries have **no missing cells**; VNM (illustrative) has some early gaps.
- `src/crisis_atlas/labels/emp.py`: EMP index, calibration, episodes, phases (normal / pre / crisis / post), `y12` flag (NaN for the last 12 months because the future window is not observed).
- `scripts/build_panel.py` writes `data/processed/panel.csv`, `data/processed/labels.csv`, `reports/emp_episodes.csv`, `reports/emp_params.csv`, `reports/panel_quality.md`, `reports/labels_summary.md`.
- **First result:** 3σ gives 32 episodes with onset in 1995–2024 across the 12 countries (20 from 2006 on), plus 3 that began before 1995 (BRA 1994-02, MEX 1994-12, TUR 1994-01). 2σ gives 69. Gate 2's count check (about 15) passes.
- Laeven & Valencia: the IMF website returns 403 to scripts, so it cannot be downloaded automatically (not bypassed). Needs a manual download.
- **Stop-gap cross-check** (`config/known_episodes.yaml`, `scripts/check_labels.py`, `reports/known_episodes_check.md`): 24 widely documented currency episodes, written from general knowledge (NOT an official list) and fixed before looking at results. Labels match **18/24 at 3σ and 20/24 at 2σ** (onset within ±3 months). Misses at 3σ: IDN 1997-08 (IDN's calibration spread is inflated by the 1997–98 crash itself), ZAF 2001-12, BRA 2002-09, BRA 2015-09, ZAF 2015-12, BRA 2020-03. At 2σ Brazil's 1999 episode starts 1998-09 (merged Sep 1998–Jan 1999), which counts as a miss under the ±3 rule.
- **Bug found and fixed:** the short-term-debt series picked BIS over WDI for every country (alphabetical sort kept "BIS" first), so all 12 countries used the BIS proxy. Fixed: WDI where it exists; BIS for KOR, MYS, CHL and 11 months of ZAF. Labels were not affected; `E_fed_rate` and `E_usd_strength` were, and are now correct. Added test `test_st_debt_uses_wdi_when_available_and_bis_otherwise`.
- Added column `st_ext_debt_to_reserves_bis` (BIS-only for all countries) so the ablation can run the debt channels with and without the proxy.
- `scripts/check_coverage.py` now imports the variable definitions from `features/panel.py` (they were duplicated). Coverage output unchanged.
- Tests: `tests/test_labels.py` (merge rule, phases, y12 censoring, calibration ignores the future), `tests/test_panel.py` (publication lag, complete panel, effective forces follow the matrix). 19 tests pass, ruff clean.
- Not verified: the Laeven & Valencia comparison; whether Argentina's deflator-based inflation and the BIS debt proxy distort the effective forces (plan: ablation).
- Commit `30bb4ad`.
- Per-country calibration means IND (6 episodes) and CHL (5) get low thresholds and many small episodes, while IDN gets few. Noted in `reports/labels_summary.md`.

## 2026-12-04 · Week 3 · Started

- Goal: modules 1 and 2 (Global Force Spectrum, Exposure Matrix), PCA in two modes (Historical Atlas fit on all data, Blind Replay fit to 2005 and frozen), Neighborhood Lift, ablation B/C/D, Gate 2.
- Config: added `features` (groups G, V, R, R_nofx, C; spaces B, C, D, G, B_nofx, D_nofx; transforms; z-score clip ±5; equal weight per group), `lift` rules (pool = normal + pre months, strict-window variant, blind rule date_j + 12 <= date_x) and `ablation`. Reason for transforms: inflation peaks at 2076% (Brazil) and several features have skew 4–13, which would let a few points dominate PCA and distances. `asinh` for inflation and GPR, `log1p` for the 12-month FX/reserves changes, then z-score, then clip at ±5.
- `src/crisis_atlas/analysis/`: `spaces.py` (transform, frozen scaler, group weights), `pca.py` (two modes, sign convention, trustworthiness, phase separation), `lift.py` (Neighborhood Lift in the original space; next-onset helper), `ablation.py` (B/C/D/G ablation, per-wave table, paired cluster bootstrap).
- `src/crisis_atlas/viz/colors.py`: shared palette (RdBu diverging; Okabe–Ito based phase colors).
- `scripts/build_analysis.py` writes `data/processed/state_space_*.csv`, `reports/pca_summary.md`, `reports/ablation*.{csv,md}`, `reports/figures/pca_D_*.png`.
- PCA result: PC1+PC2 keep only 34.6% (historical) and 33.6% (blind) of the variance; trustworthiness of the 2D map is 0.79 / 0.78. The 2D map distorts neighborhoods noticeably, which is why Lift is computed in the original space.
- **Lift and ablation result** (`reports/ablation.md`, descriptive, not prediction; 3σ labels, mean over k = 10/20/30/50):
  - Historical: Lift at pre-crisis months minus Lift at normal months is B −0.05, C +0.30, D +0.16 (G +0.43, but G neighbors are other countries in the same month, so it mostly says "time", not structure). Descriptive AUC is 0.52 (B), 0.60 (C), 0.56 (D).
  - Blind (from 2006): B +0.16, C +0.40, D +0.38; AUC 0.52 / 0.64 / 0.59.
  - D beats B in every variant (3σ, 2σ, historical, blind, strict window, and with FX/reserves dropped), and by wave D > B in 4/7 historical waves and 6/6 blind waves. But C ≥ D almost everywhere, so adding internal variables to the effective forces did not help.
  - **Uncertainty:** paired cluster bootstrap on D − B gives 95% intervals that all include 0 (e.g. historical by wave: [−0.05, +0.53]; blind by wave: [−0.01, +0.55]). So this is at best an initial signal, not a demonstrated one. With 19 to 31 independent clusters and a few global waves, the proposal's caveat about few, clustered crises applies.
  - The strict window (±6 months, all countries) shrinks every historical effect, D from +0.16 to +0.01, which suggests part of the historical signal comes from neighbors in nearby months. In blind mode it is identical to the standard rule (already ≥ 12 months apart).
- **Does the map separate phases? (Gate 2):** not cleanly. Pre-crisis months sit in the dense middle of the map overlapping normal months; crisis and post-crisis months sit toward the edges (high PC1 in the historical fit). Cohen's d pre vs normal is 0.55 on PC1 and −0.38 on PC2 (historical); higher components add little (`reports/pca_phase_separation_all_components.csv`).
- Modules 1 and 2: `src/crisis_atlas/viz/{data,figures,ui}.py`, pages `app/pages/1_Global_Force_Spectrum.py` and `2_Exposure_Matrix.py`, `app/Home.py` updated. Module 1: 5 force rows × 360 months, RdBu z-score, dotted wave outlines, onset-count strip, box-select time range. Module 2: one tab per channel, 12 countries × 360 months, onset dots, top-3 pressured countries in the selected range, shared country and time range (sidebar "from"/"to" sliders; box select on the chart also sets them).
- `data/processed/force_spectrum.csv` (5 global forces, raw and z) is now written by `scripts/build_panel.py`; the module 1 GPR row is the global GPR index (not a country series).
- Bugs found while testing: stray "new text" labels on the module 1 onset strip (fixed); the time-range control was a single slider and could not hold a range (replaced by two sliders; caught by the headless test).
- Verified: 36 tests pass (new `tests/test_analysis.py`, `tests/test_app.py`), ruff clean. The pages were run headlessly with Streamlit's AppTest (no exceptions or warnings; sliders, shared state and page 2 reading shared state checked).
- **Not verified:** the pages were never seen rendered. The browser pane was hidden, so screenshots and in-page scripts timed out. Box-select and click-select on the charts (the invisible overlay points that make a heatmap selectable) have not been exercised in a real browser.
- **Content problem found:** the Fed funds rate is flat in 2013 (monthly changes within ±0.04), so the proposal's defense story "the 2013 Fed tightening colors only a few rows" cannot be shown with this series. Real tightening in the data: 2004–06, 2018, 2022–23 (2022 has 8 months with a rise of at least 0.2 points). See plan.md.
