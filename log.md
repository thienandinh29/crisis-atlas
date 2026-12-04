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
- Per-country calibration means IND (6 episodes) and CHL (5) get low thresholds and many small episodes, while IDN gets few. Noted in `reports/labels_summary.md`.
