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
- Commit `c90f2f1`.

## 2026-12-04 · Week 4 · Started

- Goal: modules 3 (Economic State Space), 4 (Crisis Fingerprint), 5 (Blind Replay), linking between modules, and the user-study cases. Recruiting participants is on the user's side.
- Lift refactor: the neighbor-selection rules now live in one function (`candidates` in `analysis/lift.py`) used by both Lift and the new `analogs` finder (similar past periods), so the two cannot drift apart. Re-ran: Lift values identical to the saved ones (max difference 0).
- Build outputs extended: `data/processed/pca_meta.json` (variance explained, trustworthiness), `reports/pca_loadings_historical_percountry.csv`, `data/processed/fx_reserves.csv`.
- **Module 3** (`viz/map.py`, `app/pages/3_Economic_State_Space.py`): PCA 2D map with three layers (phase colors, density, Neighborhood Lift), loading arrows (top 8 variables), country trajectory with fading tail and a current-month slider, shared time range dims the other months, click a point to select country and month, per-country scaling switch (historical only, no Lift layer), mode switch (historical / blind) now in the shared sidebar. Page states that PC1+PC2 keep about one third of the variance and the 2D map has trustworthiness 0.78–0.79. Button to open the chosen month in Blind Replay.
- **Module 4** (`analysis/fingerprint.py`, `viz/fingerprint.py`, `app/pages/4_Crisis_Fingerprint.py`): small multiples by wave on event time (−24 to +12 months), same scale in every panel; either the 5 effective-force channels (median per wave) or one metric with faint per-episode lines and an interquartile band; 3σ / 2σ switch; episodes in the selected time range or the selected country are highlighted. Table of external-pressure build-up (far / near / at onset) per wave.
  - Finding: at 3σ the 2013, 2018, 2020 and 2022 waves have only 1–2 episodes each (2020 is Mexico alone), so those panels are single cases; the page warns about it and 2σ gives more. The proposal's "1997 builds slowly, 2020 collapses at once" is **not visible** in the composite effective-force pressure: both are small (z between −0.2 and +0.6 in every wave), and the 2020 panel is one episode.
- **Module 5 (Blind Replay)** (`analysis/replay.py`, `viz/replay.py`, `app/pages/5_Blind_Replay.py`):
  - The viewer locks a month from 2006-01 to 2023-12 (a country is chosen separately) and sees only data up to that month: FX, reserves, EMP against the 3σ threshold, the 5 effective-force channels (z frozen at 2005), the frozen blind PCA map (phase colors only for months whose outcome is already known, i.e. at least 12 months old; the recent 12 months are grey), Neighborhood Lift, and 5 similar past periods.
  - Similar periods: the best match per country, only from months with a known outcome, under the same exclusion rules as Lift (same function), so it compares across countries instead of listing one country's consecutive months.
  - The viewer picks "unstable" or "stable" and a confidence 1–5, then opens the result: truth, onset month, and the next 24 months of EMP. A session log records mark, confidence, correct or not, false alarm or miss, and seconds; it can be downloaded as CSV.
  - Study mode hides country and year (relative months on the axes, "Country A, 12 months ago" in the table, hover and legend blanked) and takes cases from `user_study/cases.csv`.
  - Buttons for a random case (representative or 50% pre-crisis) and for the defense opening (Turkey 2018-02). For Turkey 2018-02 the blind Lift is 0.0, i.e. the map does not flag it, while the Aug 2018 onset follows.
- **Study cases** (`scripts/select_cases.py`, `user_study/cases.csv`, answer key `user_study/cases_key.csv`, git-ignored): 8 cases in two sets (S1, S2), each with 2 true crises and 2 false alarms, country and year hidden in study mode. Rules fixed in `config/settings.yaml` (`user_study`): 3σ labels, 2006–2023, true case = onset minus 6 months, waves 2008 and 2020 and a list of famous episodes excluded, at most 2 cases per country at least 36 months apart.
  - Two decisions you should know about: (1) with one case per country only 2 true cases were available, so I allowed 2 per country; (2) the famous-episode list originally included Argentina 2015-12, and I removed it to reach 4 true cases (it is much less well known than 2001, 2018, 2023).
  - **Selection bias caught and fixed:** I first picked false alarms by highest blind Lift, which made the new interface's Lift anti-informative on the set (true cases Lift 0–3, false alarms 4.9–7.5) and the baseline dashboard has no Lift. Now false alarms are chosen by recent stress (largest EMP/threshold in the previous 12 months, which both interfaces show). Mean Lift is now balanced (1.1 for true cases, 1.1 for false alarms).
  - Selected: C1 IDN 2020-07 (false), C2 ARG 2015-06 (true), C3 CHL 2007-02 (true), C4 ZAF 2021-02 (false), C5 IND 2011-03 (true), C6 CHL 2019-07 (true), C7 MYS 2015-11 (false), C8 ARG 2006-01 (false). The country and month are in `cases.csv` in plain text, so the participant-facing hiding is in the app only.
- Linking: shared time range and country (modules 1 to 4), mode switch in the sidebar (3 and Home), click a map point sets country and month, module 3 button opens the month in module 5 via `replay_country` / `replay_month`.
- Leak fixes found while testing: the map legend named the trajectory "Quỹ đạo ARG" in study mode (fixed), and hover customdata carried country and month into the browser (now blank in study mode).
- Tests: 60 pass (new `tests/test_replay.py`: nothing after t in history or map, phases of recent months hidden, analogs only from known outcomes and not same-wave or same-country within 12 months, changing future labels does not change analogs, reveal matches the labels, anonymized figures contain no country name, code or year-month, case file has no answers and is balanced; page tests for modules 3 to 5 including the answer and reveal flow).
- Bug in my own test code worth recording: a regex with `\b` was written with real backspace characters (the shell tool turned the escape into a control character), so one anonymity assertion could pass without checking anything. Found by lint, fixed, repo scanned for the character.
- **Not verified:** none of the pages (3 to 5) has been seen rendered; the browser pane was hidden. Click-to-select on the map and the Module 3 to 5 button (`st.switch_page`) were not exercised in a browser. The baseline time-series dashboard for the user study does not exist yet.
- Commit `8a070e9` (the answer key `user_study/cases_key.csv` is git-ignored and was not committed).

## 2026-12-04 · Week 5 · Started

- Goal: build the baseline dashboard for the mini user study (conventional time-series dashboard, same variables, same period, same future-hiding rule, same case and answer flow; only the presentation differs), so the 2 × 2 within-subjects study in `docs/03_User_study.docx` can run. Deploying the app and running the study are still ahead.
- **Baseline dashboard** (`analysis/baseline.py`, `viz/baseline.py`, `app/pages/6_Baseline_TimeSeries.py`): 15 conventional line charts in a 5 × 3 grid, each variable with its own axis, over the same 60 months up to the locked month as the ATLAS history tab.
  - Variables: FX and reserves (indexed to 100 at the start of the window), EMP against the 3σ threshold with exceed months marked, Fed funds rate, VIX, Brent, USD index, the country's GPR, short-term debt over reserves, Chinn–Ito openness, net fuel imports over GDP, change in private credit over GDP, inflation, current account, reserves in months of imports. Annual variables are drawn as steps and appear only from their publication month, exactly as in the panel ATLAS uses.
  - What it does not have, on purpose: the map, Lift, similar periods, and the effective forces (the raw forces and exposures are shown separately, so the viewer has to combine them).
  - Information parity is enforced by tests: the baseline reuses the same `history()` function and the same rows as ATLAS (dates, FX, reserves and EMP series are identical), contains no ATLAS-only product, has no row after the locked month, and the anonymized figure has no country name, country code or year-month.
- **Shared case and answer UI** (`viz/replay_ui.py`): page 5 was refactored so ATLAS and the baseline use one piece of code for case selection, the question, the 1–5 confidence, hiding the future, the timer, the reveal and the session log. The question and recording therefore cannot differ between interfaces. Widget and state keys now include the interface (`open_atlas|TUR|2018-02`).
- **Study helper** (`analysis/study.py`, `user_study.design` in config): in study mode the coordinator types a participant code (P1–P8); the app shows the planned order (e.g. "part 1: ATLAS with set S2, part 2: baseline with set S1") and offers only that set's four cases for the current interface. The log now has `participant` and `interface` columns. A test checks the design is a balanced Latin square (4 cells of 2 people; every person gets both interfaces and both sets once; 4 start with each interface; each interface–set pair appears 4 times).
- Tests: 76 pass (new `tests/test_baseline.py`; app tests updated for the renamed keys and the new page).
- **Not verified:** the baseline page and the refactored page 5 were run headlessly only; they have not been seen rendered. The step lines and a 5 × 3 grid at laptop width have not been looked at.
- **Not built yet:** analysis of the study logs (`user_study/responses/` is empty and git-ignored); deploying the app (Gate 3); the baseline cannot show other countries' history, which ATLAS's similar-periods table effectively provides (see plan.md).
- Commit `0b8a759`.

## 2026-12-05 · Review against the original proposal

- Read every module in `src/`, the pages in `app/`, `config/settings.yaml` and the reports, and compared them with `docs/references/proposal_original.md` (identical to the copy in Downloads). No code changed.
- Ran `uv run pytest` (76 pass) and `uv run ruff check .` (clean) on a copy of the data from the main checkout.
- **First time the app was seen rendered** (built-in browser, 1440×900, fresh server on port 8503; the server already on 8501 was stale and showed `AttributeError: ... MODE_LABELS` because it was started before `viz/ui.py` changed). Module 1 renders, box-select sets the shared time range; module 2 highlights that range and the selected country; module 3 renders with the trajectory and loading arrows; the "Xem tháng này trong Blind Replay" button opens module 5 at the same country and month. First load of module 5 takes about 20 seconds (PCA and data are built on load).
- **Bug found: the VIX channel has the wrong sign for closed economies.** `chinn_ito_kaopen` uses the `kaopen` column, which runs from about −1.9 to +2.3, not the 0–1 `ka_open`. For IND, THA, TUR, ZAF (always below 0) and for BRA, ARG in most years, `E_risk_aversion = VIX × kaopen` is negative and becomes *more* negative when VIX rises. In module 2 the October 2008 VIX spike shows India, Brazil, Turkey and South Africa in deep blue (lowest pressure) on the crisis-onset dots. It feeds space C and D, the ablation, module 4 and module 5. Fix: use `ka_open` (0–1). Not fixed; waiting for the user.
- Other findings (details in plan.md, open questions): same-wave exclusion uses calendar waves, so pre-crisis months before a wave window (e.g. 1996) still get same-time neighbors from other countries, which the strict variant suggests drives the historical D result; module 1 shows monthly changes, which look like a barcode rather than a build-up; the before/after chart in the proposal is not in the plan; the reveal message in free mode can say "EMP did not exceed 3σ" for 7 crisis months where it did (study cases are not affected); `sources.yaml` still says Chinn–Ito 2024 carries 2023 forward; no `.python-version`, so uv picked Python 3.12 while CLAUDE.md says 3.11.
- Not verified: modules 4 and 6 and study mode were not opened in the browser; the effect of the `ka_open` fix on the ablation numbers is unknown until it is rebuilt.

## 2026-12-05 · Fixes from the review and rebuild

Decisions (written to plan.md before re-running): VIX channel uses `ka_open`; main same-wave rule = wave of the next onset, calendar rule = sensitivity.

- **VIX channel:** `features/panel.py::chinn_ito` now reads `ka_open` (0–1) instead of `kaopen` (−1.9..+2.3). No other channel changed. Test `test_chinn_ito_openness_is_zero_to_one` (openness in [0, 1], VIX pressure never negative). Checked in the browser: Oct 2008 in module 2 is now near white for IND, TUR, ZAF (closed) and red for IDN, KOR, MEX, CHL (open); before it was deep blue for the closed ones.
- **Same-wave rule:** `config/settings.yaml` `lift.wave_rule: onset`, `wave_rule_sensitivity: calendar`. `analysis/lift.py::wave_arrays` gives each row the wave of its next onset within 12 months when that onset lies in a wave, otherwise the calendar wave. Blind mode: the query row keeps the calendar wave (its own next onset is the future); neighbors use their onset wave (known because j + 12 <= t). Used by Lift (`state_space_*.csv`), the ablation, and the similar-periods table in Blind Replay. Tests: toy case where the onset rule drops 10 same-wave neighbors the calendar rule keeps; KOR 1996-12 gets wave 1997; blind query never uses its own onset wave.
- **Ablation for both rules** (`reports/ablation.md`, `ablation_summary.csv`, `ablation_by_wave.csv`, `ablation_bootstrap.csv` all have a `rule` column). Lift gap = Lift at pre months − Lift at normal months, 3σ:

  | mode | rule | B | C | D | D − B | C − B |
  | --- | --- | --- | --- | --- | --- | --- |
  | historical | onset (main) | −0.26 | +0.15 | +0.01 | +0.27 | +0.41 |
  | historical | calendar | −0.05 | +0.24 | +0.17 | +0.22 | +0.29 |
  | blind | onset (main) | +0.16 | +0.26 | +0.34 | +0.18 | +0.10 |
  | blind | calendar | +0.16 | +0.26 | +0.33 | +0.18 | +0.10 |

  Cluster bootstrap 95% intervals (3σ): historical, onset: D − B [+0.03, +0.54] by episode, [0.00, +0.55] by wave; C − B [+0.07, +0.74] and [+0.09, +0.70]. Historical, calendar: D − B [−0.05, +0.50] and [−0.00, +0.48]. Blind, both rules: D − B [−0.08, +0.45] and about [−0.05, +0.49]; C − B includes 0.
  **How to read it:** under the main rule, D on its own no longer separates pre from normal months (gap +0.01, AUC 0.54); D − B is positive mainly because B gets worse (−0.26), not because D gets better. The one interval clearly above 0 is C − B in historical mode. Blind numbers barely move between rules, as expected (neighbors there are already at least 12 months older than the query).
- **Rebuilt:** `scripts/build_panel.py`, `scripts/build_analysis.py`, `scripts/select_cases.py`. Labels are unchanged (32 episodes at 3σ, 69 at 2σ). **Study cases unchanged** (`user_study/cases.csv` identical); only the Lift column in the git-ignored key changed. PCA: PC1+PC2 34.6% historical, 33.6% blind; trustworthiness 0.79 / 0.78.
- **Module 1** shows 12-month changes for Fed, USD and oil (`d12_fed_funds`, `dlog12_usd_neer`, `dlog12_brent`); the transmission matrix still uses monthly changes. In the browser the Fed rows now show 2004–06, 2017–18 and 2022 tightening as solid blocks.
- **Blind Replay reveal:** months already inside an episode now say "Tháng này thuộc đợt khởi phát tháng X" (`analysis/replay.py::reveal` returns `in_episode_onset`), and the session log marks them "trong đợt" and leaves them out of accuracy. Checked in the browser on TUR 2018-08.
- **New page 7 Before / After** (`app/pages/7_Before_After.py`, `viz/beforeafter.py`): the default chart (12 exchange-rate lines, 1995-01 = 100, linear axis, default colors, optional log axis) above module 2's heatmap, plus a table of six design decisions and what each fixes. Home lists it; page test added.
- **Episode list:** `reports/emp_episode_list.csv` (country, threshold, onset month, end month, `length_months`, months above the threshold, wave, before-window flag), both thresholds, 12 countries, 109 rows. `length_months` also added to `reports/emp_episodes.csv`.
- **Laeven & Valencia: not compared.** The file is not on this machine (not in `data/external/`, not in Downloads) and the IMF site refuses scripts. `scripts/compare_laeven_valencia.py` is written: with no file it says so and exits; with a file it lists sheets and columns and only proceeds if it finds a currency-crisis column. The matching step is not written because the file's layout is unknown.
- **Housekeeping:** `.python-version` = 3.11 (uv rebuilt the worktree venv on 3.11.5), `config/sources.yaml` (ka_open, stale Chinn–Ito note), `.claude/launch.json` port 8765, `CLAUDE.md` rules for the wave rule and `ka_open`.
- **Seen in the browser on a fresh server:** home, pages 1, 2, 4, 5, 7. Fixed while looking: the before/after decisions table was cut off (`st.dataframe` → `st.table`); subplot titles in modules 4, 5 and the baseline were dark text on the dark theme (now dark text on a white chip).
- **Verified:** 82 tests pass (6 new), ruff clean.
- **Not verified:** pages 3 and 6 were not reopened after the changes (their page tests pass); the x-axis title in module 4 still crowds the bottom tick labels; nothing committed.
- **Commits:** split into three (rule and VIX fix, ablation results, interface). The order is not proof that the rule was fixed before the results were seen: all three commits were made after the results existed. The record of the order of decisions is plan.md's section "Plan for the rebuild (written before re-running)", which was written before the rebuild but after the review's strict-variant numbers and an interim run with `ka_open` under the old calendar rule.

## 2026-12-05 · Public repo and pull request

- Created the public GitHub repo `thienandinh29/crisis-atlas` (the project had no remote), pushed `master` as the default branch and this branch, and opened PR #1 into `master`: https://github.com/thienandinh29/crisis-atlas/pull/1
- Before pushing, scanned all history for keys, tokens, emails and phone numbers: none found (`.env.example` has an empty `FRED_API_KEY`); the Word files only carry the author `python-docx`. `data/` and `user_study/cases_key.csv` are git-ignored and were not pushed.
- No CI workflow in the repo, so the PR has no checks; tests were run locally (82 pass).
- Made the repo private (user decision) so the study case list is not public before the user study. It was public for a short time first; anything fetched in that window cannot be taken back.

## 2026-12-05 · PR #1 merged; rubric work started

- PR #1 merged into `master` with a merge commit (`8959e0b`), keeping the five commits. The main checkout (`D:\anthien\lmao\ProjectK`) was fast-forwarded to it; its one uncommitted line in `log.md` (`- Commit 0b8a759.`) was already in the merged file, so it was dropped (diff kept in the scratchpad). Its `data/processed/` is still the build from before the `ka_open` fix (see dolater.md).
- New branch `feat/rubric` from `master`, no upstream (nothing is pushed). Plan, the two user stories and the decisions are in plan.md ("Rubric work on branch feat/rubric").
- New `dolater.md`: what only the user can do or must check.

## 2026-12-05 · Rubric item 1: colors in HSL, colour-blind and grayscale check (2.1)

- `src/crisis_atlas/viz/colors.py` rewritten: every color is `hsl(H, S, L)` with the reason next to it.
  - Diverging z-score scale: blue (low) – orange (high) around a near-white 0. The HSL lightness of each anchor was solved so that the *perceived* lightness (CIELAB L*) is symmetric: 31 / 50 / 76 / 97 / 76 / 50 / 31 (orange at the same HSL L looks much lighter than blue).
  - Four phases ordered by lightness: L* 86 (normal) / 63 (pre) / 43 (post) / 22 (crisis), smallest gap 19.9 (target ≥ 15), plus backup marker shapes (circle / triangle / x / square).
  - Five channels: Paul Tol "muted" rewritten in HSL; they are almost the same grey in print (ΔE 2.0), so each channel also gets its own dash style.
  - One shared `style(fig)`: white background, near-black text (about 16:1), grey 38% secondary text (about 6:1), very light grid, set directly in the layout, legend and colorbar fonts included, so Streamlit's dark theme cannot turn text dark-on-dark.
- All hard-coded colors moved out of `figures.py`, `map.py`, `fingerprint.py`, `replay.py`, `baseline.py`; a test fails if a hex or rgba color appears outside `colors.py` (fully transparent excepted).
- `scripts/check_palette.py`: simulates protanopia, deuteranopia, tritanopia (Machado 2009 matrices, numpy only) and grayscale; writes `reports/figures/palette_check.png`; prints the phase L* values, the smallest L* gap and the smallest ΔE per view; exits 1 if the L* gap < 15. Output: smallest ΔE between phases 25.1 (deuteranopia), 27.6 (protanopia), 43.8 (tritanopia), 19.9 (grayscale).
- Contrast fixes: Module 4 legend moved above the panels (it overlapped the x-axis title); captions that said "đỏ/xanh" now say "cam/xanh dương" (pages 1, 2, 3, 7).
- Before/After decisions table: five new rows (diverging scale, phase lightness + markers, channel dashes, shared white style, Module 4 legend).
- Bug I introduced and fixed before committing: the first version of `style()` touched `marker.colorbar` on every trace, which made Plotly draw a stray red–blue colorbar on the Module 3 map. Now only traces that already have a color scale are touched; regression test added.
- Screenshots (1280×800, light and dark): `reports/figures/item1_m1_{light,dark}.jpg`, `item1_m3_{light,dark}.jpg`, `item1_m4_{light,dark}.jpg`.
- Tests: 90 pass (8 new in `tests/test_colors.py`), ruff clean.
- Not verified: an actual grayscale print on paper; screenshots are 800×500 captures of a 1280×800 viewport (lower resolution than the screen).
- Note: the PCA report figures (`reports/figures/pca_D_*.png`) still use the old phase colors; they are regenerated by `build_analysis.py`, which runs again in item 4.

## 2026-12-05 · Rubric item 2: data-ink pass and before/after pairs (2.1)

- Direct labels instead of separate legends (`src/crisis_atlas/viz/labels.py`: labels at the line ends, same color as the line, spread so they never overlap): Module 4 (channel view labels the last panel of the first row; single-metric view labels "trung vị") and the external-force row of Blind Replay. Module 2's one-item legend removed (the caption already explains the white dots). Grids: no vertical grid on time axes, very light horizontal grid (from item 1's `style()`).
- Before/After page (`app/pages/7_Before_After.py`, `viz/beforeafter.py`) rebuilt as pairs. Each "before" is redrawn from the same data with the same drawing function, changing only one design flag, so the difference is the design:
  1. 12 overlaid exchange-rate lines → Exposure Matrix (kept).
  2. Module 1 monthly changes (barcode) → 12-month changes (the "before" uses the monthly columns already in `panel.csv`).
  3. Module 4 with a separate legend → direct labels.
  4. Red used for both "high pressure" and "crisis" (RdBu) → orange for pressure, dark red only for crisis and the 3σ threshold.
  Each pair states the design error fixed and the principle (Munzner task-driven data form, Tufte data-ink, Gestalt proximity, consistent color meaning). Every chart caption names the source and the unit.
- **Correction of item 1's decision row:** it said RdBu was dropped because red–blue is a common colour-blind confusion. That was wrong (RdBu is red–blue, not red–green, and is fairly colour-blind safe). The row now gives the real reasons: red had two meanings across modules, and the old palette did not control perceived lightness.
- Decision table: four new rows for item 2.
- New flags on drawing functions (default = current design): `force_spectrum_fig(row_labels=…)`, `exposure_fig(colorscale=…)`, `fingerprint_fig(direct_labels=…)`.
- Tests: `tests/test_beforeafter.py` (6 tests: pairs have title/error/principle, no stale color names, label spreading, the monthly "before" uses the panel's monthly columns, direct labels replace the legend). 96 pass, ruff clean.
- Screenshots: `reports/figures/item2_m4_labels_light.jpg`, `item2_m5_labels_light.jpg`, `item2_beforeafter_pair2_light.jpg`, `item2_beforeafter_pair4_light.jpg`, `item2_beforeafter_pair3_dark.jpg`.
- Not done: decimals were checked on the pages (z to 2 decimals, Lift to 2, π to 3) and left as they are; no change seemed needed.

## 2026-12-05 · Rubric item 3: page "Dữ liệu & dữ liệu thiếu" (1.1, 2.3)

- New page `app/pages/8_Dữ_liệu_và_dữ_liệu_thiếu.py` (Vietnamese file name so the sidebar entry has diacritics; Streamlit and the page test handle it). Five sections, each titled with its finding:
  1. Variable catalog (`viz/catalog.py`): 24 variables with group (G/B/V/R/E/nhãn/khóa), data type (nominal, ordinal, interval, ratio, time, spatial; all six appear), source, frequency, unit.
  2. Pipeline diagram (Graphviz, bundled with Streamlit so it works offline): download → coverage check → cleaning and substitutes → publication lag → EMP labels and effective forces → state space → Lift/ablation → dashboard.
  3. Coverage heatmap country × variable from `reports/coverage_long.csv` (100% near white, missing cells darker and labelled with their %). Finding: the primary sources are missing only for WDI short-term debt (Korea, Malaysia, Chile, 0%) and Argentina CPI (23%); after substitution every series the panel uses is 100%. Caption explains BIS 92% (semi-annual before 2000, checked in the raw file; the panel uses Q4 only, present every year) and Chinn–Ito 97% (ends 2023).
  4. Status heatmap variable × year for one country (`analysis/missing.py`, reading `data/raw` with the same reader functions as `features/panel.py`): present / substituted / not yet published (12/Y + lag after 12/2024) / truly missing. Each annual variable starts at the first year the panel actually uses (1993 for a 12-month lag, 1992 for Chinn–Ito's 18). Result: **no truly missing cell in the 12 countries**; Vietnam (illustrative, in the panel but not in the analysis) has 23, mostly 1993–2000, and is offered in the selector to show what real gaps look like.
  5. How missing data is handled: forward fill only, no backward interpolation; documented substitutes; "not yet published" is not "missing".
- Colors: four status colors added to `colors.py`, ordered by lightness (truly missing darkest, present almost white) so they survive grayscale; substituted uses a muted blue distinct from the accent.
- Bug fixed while looking at the page: the variable table and the pipeline diagram were cut off / too small (st.dataframe → st.table; left-to-right diagram → top-to-bottom at natural size).
- Tests: `tests/test_missing.py` (first used year per lag, no truly missing cell in the 12 countries, substitutes match the panel rules, "not yet published" only at the end, Vietnam has real gaps, catalog covers all six data types); page 8 added to `tests/test_app.py`. 103 pass, ruff clean.
- Screenshots: `reports/figures/item3_pipeline_light.jpg`, `item3_coverage_light.jpg`, `item3_missing_vnm_light.jpg`, `item3_coverage_dark.jpg`.
- Note for the analysis (not changed): the rule "nothing missing in the 12 countries" relies on forward fill; a year missing in the middle of a WDI series would be silently replaced by the previous year. The status heatmap shows there is no such case in the 12 countries.

## 2026-12-05 · Rubric item 4: distributions (2.2)

- **Row-level Lift saved from the same run, results unchanged.** `analysis/ablation.py` now also returns the row index of each Lift value (`rows` in the detail dict; no change to how anything is computed) and `scripts/build_analysis.py` writes `data/processed/lift_rows.csv` (B, C, D; pre and normal months; main rule; 3σ; Lift averaged over k, the exact number the ablation uses). Before re-running I hashed every result file; after the run all 20 (`reports/ablation*`, `reports/pca_*`, `reports/emp_*`, every file in `data/processed/`) are **byte-identical**. Only `reports/figures/pca_D_*.png` changed, because they now use item 1's phase colors. A test checks that the row-level file reproduces `reports/ablation_summary.csv` (pre mean, normal mean, row counts) for every mode and space.
- New page `app/pages/9_Phân_phối_và_bất_định.py`:
  1. EMP small multiples, 12 countries, same x and y axes; 1995–2005 (calibration) stacked darker than 2006–2024; dotted mean, dashed 2σ, solid 3σ; panel titles give the 3σ threshold and the number of episodes; thresholds outside the shared axis are pointed to at the right edge (Indonesia 2σ 0.35, 3σ 0.53). Title: Indonesia's 3σ (0.53) is 8× India's (0.06); the caption explains why episode counts differ (σ is per country, from the calibration period).
  2. Lift distribution, box (median, quartiles, dashed mean) with all points, pre vs normal months, spaces B, C, D, historical or blind. Title states the mean gaps (historical: B −0.26, C +0.15, D +0.01), the same as `reports/ablation.md`.
- Bugs found in the browser and fixed: Plotly's histogram with a shared y axis stuck at −1…4 (bars cut off) → counts computed with numpy and drawn as stacked bars with an explicit y range; stray "new text" labels (annotation arguments passed with no text) → passed only when there is a label; a first title said pre months were "slightly higher" in every space, which was false for B → the title now lists all three signed gaps.
- Tests: `tests/test_dist.py` (row-level Lift reproduces the ablation summary; shared bins; every month counted; no "new text"); page 9 in `tests/test_app.py`. 106 pass, ruff clean.
- Screenshots: `reports/figures/item4_emp_distribution_light.jpg`, `item4_lift_distribution_dark.jpg`.

## 2026-12-05 · Rubric item 5: uncertainty and confidence intervals (2.2)

- **Forest plot** (page 9, section 3), read straight from `reports/ablation_bootstrap.csv` (no recomputation; a test compares every point and bound with the file). One row per pair (C − B, D − B, D − C) × mode (historical, blind) × cluster kind (by episode, by wave); point = estimate, bar = 95% paired cluster-bootstrap interval, intervals printed at the right edge, dark-red line at 0; switches for the neighbor rule (main / calendar) and the label threshold (3σ / 2σ). Caption states "interval contains 0 = no reliable difference yet" and the optimism of by-episode clusters.
- Main rule, 3σ result shown in the title: **3 of 12 intervals clearly exclude 0**, all historical: C − B (both cluster kinds) and D − B (by episode). **A fourth, D − B historical by wave, has lower bound +0.0047**, so it only just clears 0; with 2,000 bootstrap draws that is not a stable conclusion. I added a third state for it (hollow diamond, "sát 0": a bound within 0.01 of zero) instead of counting it as a clear result. Every blind interval contains 0. D − C contains 0 everywhere.
- **Module 3**: (a) a line chart under the map of the selected country's Lift over time, line = k 20, band = range over k 10–50, a black marker with error bars for the month being viewed; months without the minimum neighbors (`lift.min_neighbors`) are hidden and counted in the caption (blind mode hides 1995–2005, 132 months, by design). Not shown for the per-country-scaling variant, which has no Lift. (b) Under the map: PC1 and PC2 shares of variance, their sum, and the trustworthiness with its meaning (historical 19% + 15% = 35%, 0.79; blind 18% + 15% = 34%, 0.78).
- Tests: `tests/test_uncertainty.py` (forest rows and the CSV agree number by number; borderline state; zero line; hidden months and marker error bars; Module 3 page shows the PCA note and the Lift chart). 110 pass, ruff clean. Results files still byte-identical to the hashes taken before item 4.
- Screenshots: `reports/figures/item5_forest_dark.jpg`, `item5_m3_lift_k_light.jpg`, `item5_m3_lift_k_blind_dark.jpg`.
- Tooling: my line-ending helper failed on the Vietnamese page names (git quotes non-ASCII paths); fixed (UTF-8 and `core.quotepath=false`). No file had its line endings changed.

## 2026-12-05 · Rubric item 6: offline world map linked to Module 2 (2.3)

- **Download (approved by the user in the plan question):** `ne_110m_admin_0_countries.geojson` from the Natural Earth vector mirror on GitHub (838,726 bytes, sha256 `6866c877…c977f`), saved outside the repo and only read as JSON. `scripts/make_world_geojson.py` keeps the ISO-3 code (`ADM0_A3`) and name and rounds coordinates to 3 decimals → `src/crisis_atlas/viz/assets/world_110m.geojson` (196 KB, 177 countries, all 12 present). `assets/README.md` records source, licence (public domain), date, hash and the transformation. It lives under `src/`, not `data/`, because `data/` is git-ignored.
- **Offline check — the first version failed it.** I built the map with `go.Choropleth` and all base layers off, then listed the page's requests in the browser: plotly.js still fetched `https://cdn.plot.ly/un/world_110m.json` for the `geo` subplot, so without a network the map would not render even with the bundled GeoJSON. Rebuilt in `viz/worldmap.py`: the same GeoJSON drawn as filled polygons on a plain x–y plot (Miller projection), country codes as direct labels, invisible click targets at each country's centroid, a dummy trace for the colorbar. After the change: **0 requests to plot.ly, 0 `geo` subplots** (checked in the browser; a test asserts no trace has a geo type). The only external request left is Streamlit's own usage telemetry (`webhooks.fivetran.com`), not from this app; it can be switched off with `browser.gatherUsageStats = false`.
- **Map** (below the Module 2 heatmaps): month slider limited to the shared time range (default last month), quantity selector (the 5 effective-force channels as the same z-scores as the heatmaps, or EMP / 3σ threshold), orange = high, blue = low, grey = outside the 12. Dark-red outline = 3σ onset in that month; blue outline = the shared selected country. The title states the finding (country with the highest value, and which countries have an onset that month; October 2008 lists Chile, Indonesia, Korea, Mexico, Turkey, South Africa). Values are read from `panel.csv` and `labels.csv`; nothing recomputed.
- **Linking:** clicking a country sets the shared country, so the heatmaps above highlight its row (checked: clicking Brazil changed the sidebar country to Brazil). `ui.apply_country_click` changes only the country, not the month or time range.
- **Click behaviour found by testing:** Streamlit forces `clickmode` to plain `event` when the drag mode is `select` or `lasso`, which silently turns off click-to-select; the map therefore uses a non-select drag mode and `selection_mode="points"` (a drag box is ignored by design; the caption says to click the country code). **This also means Module 3's click-on-point and Module 2's heatmap click are probably affected only if they use `dragmode="select"` with single-point clicks; I did not test or change them** (the heatmaps keep box select, which works).
- Tests: `tests/test_worldmap.py` (bundled GeoJSON has the 12 countries, small, sourced; valid lon/lat; no geo subplot; colors clip at the shared ±3 scale and onset/selected outlines exist; centroids lie inside each country; country click changes only the country; the Module 2 page responds to the shared range, month and quantity). 117 pass, ruff clean. Analysis result files still byte-identical to the hashes taken before item 4.
- Screenshots: `reports/figures/item6_map_2008-10_light.jpg`, `item6_map_2024-12_dark.jpg`.
- Not verified: a real offline run (network disabled): I verified there are no requests to the CDN, not that the page loads with the network off. Streamlit's own front end and fonts are served locally.

## 2026-12-05 · Rubric item 7: IN PROGRESS, not committed (usage limit reached)

- Written but **uncommitted and not tested**: `src/crisis_atlas/viz/stories.py` (the two user stories verbatim, chart-choice tables, pre-attentive and Gestalt tables, image names), `scripts/make_wireframes.py`, and its output `reports/figures/wireframe_us1.png` and `wireframe_us2.png` (rendered, not yet looked at).
- Still to do for item 7: look at the two wireframes and fix layout; write `scripts/make_gestalt_crops.py` (crop `item7_ex_*.png` from the existing screenshots; crop boxes in 800×499 pixels: Module 1 heatmap (240,172,745,432); map (235,35,745,275); Module 4 panel (595,232,725,400); Module 3 map and legend (230,35,745,360); Module 5 force row (245,90,715,330)); write the page `app/pages/10_User_Stories_và_wireframe.py`; add it to `tests/test_app.py`; add tests (stories equal the verbatim text, referenced images exist); check light and dark in the browser; commit.
- Correction to the item 6 log entry: the sentence about Module 3 and Module 2 clicks was muddled. What was found: Streamlit turns single-click selection off when `dragmode` is `select` or `lasso`. Module 3's map uses `dragmode="select"` with `selection_mode=("points",)`, so its click-on-a-point feature (country and month) is probably not working; not tested, not changed. Module 2's heatmaps use box select, which works. A likely fix is `dragmode=False` in `viz/map.py`, then a browser check.
- Items 8 and 9 not started.

## 2026-12-05 · Rubric item 7 completed

Added page 10 with two user stories, chart choices, wireframes, pre-attentive attributes and Gestalt examples. Fixed wireframe spacing and corrected the US2 reading order in its caption. Six screenshot crops can be regenerated with scripts/make_gestalt_crops.py. Added page smoke coverage and checks for approved story wording and readable images. All 120 tests passed (8 pandas xlrd deprecation warnings), ruff clean. Chrome loaded the heading and all eight images with both light and dark scheme preferences. Items 8 and 9 remain pending.

## 2026-12-05 · Rubric item 8: US1 tasks in the user study, page "Đáp ứng User Stories", Module 3 click fix (2.3)

- **US1 task rule fixed in `config/settings.yaml` (`user_study.us1`) before choosing any month:** 4 tasks, 4 different channels, months 2006-01 to 2023-12, waves 2008 and 2020 excluded, gap between the 3rd and 4th country z at least 0.3, tasks at least 12 months apart, window 60 months, seed 20261205. `scripts/select_us1_tasks.py` applies it; output `user_study/us1_tasks.csv` (task, set, month, channel; no answers) is committed, the answer file `user_study/us1_tasks_key.csv` is git-ignored. Sets: S1 = U1, U2; S2 = U3, U4 (same 2 × 2 design as the US2 cases). The user approved the rule before it was run.
- **Question:** "In month X, by channel Y, which 3 countries carry the largest effective external force?" Answer = top 3 of the Module 2 z-score at month X (same `data.exposure_matrix`), checked by a test.
- **Pages 5 and 6** get a task-type radio (US2 default, US1). ATLAS shows the Module 2 heatmap (60 months up to X, X column outlined) plus the world map at X; the baseline shows a 12-line chart of the same z-scores with a legend (ColorBrewer Paired, 12 distinct colors). Nothing after X appears (episodes with onset after X are filtered; a test checks the window). Participant code P1-P8 picks the planned set; submit logs `kind=US1`, score 0-3, seconds, confidence; the answer is shown only after submitting. The session log shows US1 and US2 metrics separately.
- **Page 11 "Đáp ứng User Stories":** per story, a 4-row evaluation table (criterion taken from the story's own words, module, level Đủ / Một phần / Chưa đánh giá, evidence). US1: 2 full, 1 partial (blind confidence intervals contain 0), 1 waiting for the study. US2: 2 full, 1 partial (gaps B −0.26, C +0.15, D +0.01), 1 waiting. A results section reads `user_study/responses/*.csv` (git-ignored) and shows descriptive figures per task type and interface; empty placeholder until the study runs.
- **Module 3 click fix:** same cause as the map in item 6 (Streamlit forces `clickmode` to `event` when `dragmode` is `select`). `dragmode="pan"`, `clickmode="event+select"`. **Verified in the browser:** clicking the Mexico 2016-04 point changed the sidebar country from Thailand to Mexico.
- **Bugs found while checking the screenshots, fixed:** (1) the world map showed an empty "quốc gia đang chọn" legend entry in US1 (no country selected) - hidden; (2) in the dark theme the baseline legend title was dark on dark and Plotly's default 10-color palette repeated two colors for 12 countries - set the legend title font and use a 12-color palette. Palette choice recorded in the decision table.
- **Decision table** (page 7, 3 new rows): baseline line chart for US1, fixed selection rule, Module 3 drag mode.
- Tests: `tests/test_us1.py` (9: task file has no answers and follows the rule; answers equal the Module 2 top 3 with the gap; window has nothing after X; full flow on both pages with P5, score 2 with one wrong pick, log fields, answer shown only after submit; ATLAS has 2 charts and the baseline 1; evaluation levels and evidence files; response summary; Module 3 click mode). `PAGE11` added to `tests/test_app.py`. Ruff clean. Results files untouched (no analysis code changed).
- Screenshots (1280×800): `reports/figures/item8_us1_atlas_heatmap_{light,dark}.jpg`, `item8_us1_atlas_map_{light,dark}.jpg`, `item8_us1_baseline_lines_{light,dark}.jpg`, `item8_page11_us1_{light,dark}.jpg`, `item8_page11_us2_light.jpg`, `item8_m3_click_mex_light.jpg`.
- **Not verified:** the study itself (no participants yet, so the response summary only ran on synthetic rows in a test); that US1 is answerable in about 2 minutes per task (needs the pilot run in `dolater.md`); page 11 in the dark theme below the first table (only the top was captured).

## 2026-12-05 · Rubric item 9: rubric mapping and Word report v2

- **`docs/rubric_mapping.md`:** each rubric item 1.1 to 2.3, in two tables (mid-term, final): requirement → page or chart → screenshot paths → commit, then a list of what is not done or not verified and the analysis doubts (not fixed). A test checks that every code appears and every figure it names exists (including the `{light,dark}` forms).
- **`scripts/make_docs.py`:** `build_report(path, v2=False)`; with `v2=True` it adds 10 sections tagged `rubric x.y` in the heading: 3.7 variable taxonomy and pipeline (1.1), 3.8 missing data (2.3), 4.6 user stories, chart choice, wireframes (1.2, 1.3), 4.7 pre-attentive and Gestalt (1.3), 4.8 HSL color and accessibility (2.1), 4.9 design decision table (2.1), 5.7 distributions (2.2), 5.8 uncertainty (2.2), 5.9 spatial data (2.3), 6.1 and 6.2 story evaluation and the study tasks (2.3). The content is read from the app's own modules (`viz/catalog.py`, `viz/stories.py`, `viz/beforeafter.py`) and the screenshots in `reports/figures/`, so the report and the app cannot drift apart. 26 pictures, 15 tables, 29 pages when exported by Word.
- **Only the new file is written:** `docs/01_Bao_cao_do_an_v2.docx`. The option `--v2` rebuilds only that file; the default run still skips files that exist; `--force` is unchanged (it would overwrite the hand-edited originals, as before). SHA-256 of the six existing Word files was compared before and after: identical.
- Tests: `tests/test_docs_v2.py` (4: every rubric section appears once with its code, enough pictures and tables, no missing-figure placeholder; v1 unchanged by the option; `--v2` writes only the v2 file; mapping file complete). Ruff clean.
- Table widths in the first build were 16.4 to 16.6 cm against a 16 cm text width; narrowed and rebuilt.
- **Not verified:** how the pages look (this machine has Word, which exported the PDF, but no tool to render PDF pages to images, so I checked page count, picture count and table widths, not the visual layout). The original six Word files were never opened or changed. Chapters 1, 2, 5.1 to 5.6, 7 and 8 of the v2 report are still the gray template notes from the original skeleton; only the rubric sections have content.

## 2026-12-05 · Report draft v2, defense script v2, study protocol v2 (branch `feat/report-draft`)

Work that did not need the user: drafting the empty parts of the report from the finished results. No analysis code, config or results file was changed.

- **`scripts/report_v2.py` (new), called by `make_docs.py --v2`:** `docs/01_Bao_cao_do_an_v2.docx` is now a full draft: abstract; chapter 1 (context, three questions, contributions, scope); chapter 2 (literature, with positioning table); chapter 3 (countries and period, channel matrix from config, EMP definition and a per-country episode table, anti-leak rules with the real publication lags, PCA and Lift settings); chapter 4 (Munzner table, five modules with screenshots, linking); chapter 5 (5.1-5.6: Module 1, 2, state space, ablation tables with bootstrap, by wave, fingerprint, sensitivity); chapter 6 (design and 2 × 2 table, results table left empty); chapter 7 (traps table, limits); chapter 8; references; appendix B pastes `config/settings.yaml`. The rubric sections (3.7, 3.8, 4.6-4.9, 5.7-5.9, 6.1, 6.2) are kept. Every number is read from `reports/*.csv`, `reports/*.md` and config when the file is built, not typed.
- **Red `[CẦN ĐIỀN]` marks** where only the user can write: user-study results (abstract, table 6.0b, Q3), the Laeven & Valencia column of table 3.4, chapter 2 check against the papers, the data-log dates, the appendix C attachments.
- **Wording I corrected after reading my own text against the numbers:** an AUC of 0.59 was first called "very close to 0.5" (now "only slightly above 0.5"); a sentence said D − B vanishes under the strict variant, but it is still +0.28 under the main rule (the true statement is that D itself is about 0 or negative there: D −0.02 strict, −0.04 without FX, so D − B is positive mainly because B is negative); a sentence about Vietnam lacking monthly reserves had no source (now only "illustrative case" per config); a sentence claiming a per-country-scaling ablation was not run had no source (removed).
- **`docs/kich_ban_bao_ve_v2.md` (new):** 10-minute defense script with timings, spoken text and 15 expected questions, matching the current results. **The original `docs/04_Kich_ban_bao_ve.docx` (not touched) contains three claims the results no longer support:** "Fed thắt chặt 2013" (the Fed funds series is flat that year), "lớp Lift cho thấy vùng thật sự nguy hiểm" (Lift AUC for D is 0.54 historical, 0.59 blind), "so 1997 với 2020, tích tụ chậm và đổ ập" (2020 has 1 episode; the pattern is not visible in effective-force pressure). The new script uses 2004-06 / 2022 Fed episodes, says plainly that no pre-crisis zone separates, and compares 1997 (6 episodes) with 2008 (7).
- **`user_study/protocol_us1_us2.md` (new):** protocol for both task types (US2 4 cases and US1 2 tasks per interface), the 2 × 2 table, coordinator script, where to save the CSV logs (`user_study/responses/P<n>_<A|B>.csv`; do not reload the page, the session log is in memory), measures, reporting, privacy. Estimated time about 30 minutes, **not measured**: the Word protocol says 20 minutes for US2 alone. Contains no case countries or months and no answers.
- Tests: `tests/test_defense_v2.py` (3: every number in the defense script matches `reports/`, the three outdated claims are absent from the story, the 2 × 2 table matches config and no case month or country appears) and a new test in `tests/test_docs_v2.py` (all chapters present, no `nan`, numbers from the reports, at least 5 red marks).
- Process note: my session was bound to the worktree the user had just deleted, and a hook blocked edits in the main checkout; I switched the main checkout back to `master` (I had created a branch there by mistake, empty, deleted) and, with the user's choice, created a new worktree `report-draft`.
- **Not verified:** how the v2 Word file looks (no PDF-to-image tool here; only structure, table widths and numbers checked); chapter 2 descriptions of the papers (written from general knowledge, flagged in the file); the 30-minute estimate.

## 2026-12-06 · Laeven & Valencia file: read, compared descriptively (branch `feat/lv-crosscheck`)

- **What the file is.** The user placed `SYSTEMIC_BANKING_CRISES_DATABASE_2026.xlsx` in `data/external/` (47 KB, read only, never executed; read with `python -I`). Cover sheet: "Systemic Banking Crises: 1970-2025", Laeven & Valencia (2026). Sheets: CRISES (cover), Crisis Resolution and Outcomes (179 rows, 121 countries, columns Country, Start, End as years, output loss, fiscal costs, NPLs...), Resolution Details (policy table). **No currency-crisis column; no months.** The word "currency" appears once, about deposit freezes. So it cannot validate the EMP currency labels.
- **What I did instead (descriptive only, no label, threshold or result changed):** `scripts/compare_laeven_valencia.py` rewritten. It reads the sheet, strips footnote markers (`Argentina 5/`, `1985 5/`), maps `Türkiye` to Turkey, keeps the 12 countries, and matches in both directions. Rule fixed in config **before** looking at results: `labels.cross_check.lv_tolerance_years: 1` (an EMP onset within [start − 1, start + 1] counts; L&V only has years, so the window is 3 years and some coincidence is random). Output: `reports/laeven_valencia_check.md`, `laeven_valencia_check.csv`, `laeven_valencia_check_emp.csv`.
- **Result:** 10 banking crises of the 12 countries start from 1994 (BRA 1994, MEX 1994, ARG 1995 and 2001, TUR 2000, and 1997 for THA, IDN, KOR, MYS, PHL); **9 of 10 have a 3σ EMP onset within ±1 year** (not: ARG 1995). Conversely **7 of 32 EMP 3σ episodes have a banking crisis nearby**. This is expected (banking crises are rarer than exchange-market-pressure episodes); the 6 countries with an onset in 2008-10 have no banking crisis in this group. ZAF has no row at all; IND (1993) and CHL (1981) have only earlier crises, not matched. Nothing here suggests a labelling error, so no stop.
- **Report v2:** Table 3.4 gets a column "Khủng hoảng ngân hàng L&V (năm bắt đầu)" and a paragraph that says plainly it is a different crisis type and not a validation; the limits section and the defense script (expected-question table and the closing text) were updated; all numbers are read from the CSVs. The old red mark about L&V is replaced by a smaller one: decide whether to download the 2018 edition (1970-2017, has currency crises), which is the right check for the currency labels.
- **Open for the user:** the 2018 edition. I did not download anything.
- Tests: `tests/test_lv.py` (name and year cleaning, loading from a synthetic workbook, window of ± tolerance in both directions, the saved CSVs agree with a fresh run on the real file, skipped when the file is absent) and a check in `tests/test_defense_v2.py` that the defense script's 9/10 and 7/32 match the CSVs. Ruff clean.
- Fixed while doing this: my line-ending helper had rewritten the `.docx` as text once (it skips binary files now); the v2 file is rebuilt, not repaired.
- The data file is in `data/external/` (git-ignored); the main checkout has the original, this worktree has a copy so the script and the tests can run.

## 2026-12-06 · Laeven & Valencia 2018 (currency crises): read and compared (branch `feat/lv-crosscheck`)

- **File:** the user placed `SYSTEMIC BANKING CRISES DATABASE_2018.xlsx` in `data/external/` (114 KB, IMF WP/18/206, Laeven & Valencia 2018; read only, `python -I`, never executed). Sheets: Cover, **Crisis Years** (Country, banking crisis start years, **Currency Crisis years**, sovereign debt years), Crisis Frequency, Crisis Resolution and Outcomes, Additional Details (month-level banking crisis dates only). Currency crises are **years only**; the file ends in 2017.
- **Rule:** the same ±1 year window already in config (`labels.cross_check.lv_tolerance_years`, fixed before I had any L&V file); two new config keys: `lv2018_file` and `lv2018_last_year: 2017` (EMP onsets after 2017 are not compared, they are not "misses"). I saw the L&V year lists of the 12 countries before writing the matching code, but not any match result; the window was not tuned.
- **Script** `scripts/compare_laeven_valencia.py` now does two independent parts, each only if its file exists: currency (2018, the right type) and banking (2026, descriptive). Outputs: `reports/laeven_valencia_currency_check.md` and two CSVs (new); the banking files were regenerated with the same numbers (CSV only lost the unused `in_window` column and shows end years as integers).
- **Result (currency, 1995-2017):** L&V lists 13 currency crises for the 12 countries (ARG 2002 and 2013, BRA 1999 and 2015, IDN 1998, KOR 1998, MYS 1998, MEX 1995, PHL 1998, ZAF 2015, THA 1998, TUR 1996 and 2001; IND and CHL none). **9/13 have a 3σ EMP onset within ±1 year, 11/13 counting 2σ.** The Asian crisis is dated 1998 by L&V and 1997 by EMP, which the window absorbs. In the other direction **8/24 EMP 3σ onsets up to 2017 have an L&V currency crisis nearby**; 8 more 3σ onsets (2018 onwards) cannot be compared.
- **Two things I did not fix and the user should know (analysis doubts, not errors that stop work):**
  1. **BRA 2015 and ZAF 2015 have no EMP episode at 3σ or 2σ.** The same two events were also missed in the hand-written list check (18/24, 20/24), so this is consistent, not new. Plausible cause (unchecked): a gradual depreciation over a year does not exceed a monthly per-country threshold calibrated on 1995-2005, a period that contains large crises (BRA 1999, ARG 2002, TUR 2001) and so has a high σ. I did not test that.
  2. **16 of 24 EMP 3σ onsets have no L&V currency crisis nearby, and 9 of those 16 are in India (6 onsets) and Chile (3), two countries for which L&V lists no currency crisis in 1995-2017.** India's 3σ threshold is 0.06 against 0.53 for Indonesia (`emp_params.csv`). This fits the earlier open question that per-country calibration makes thresholds very different (a pooled σ was never tried as a sensitivity). It does not prove the labels are wrong: L&V needs a ≥ 30% yearly depreciation, EMP also counts reserve losses. Six more unmatched onsets are the October 2008 group (one is Chile, counted above).
  No label, threshold or result was changed. Whether to run a pooled-σ sensitivity, or to extend or shorten anything, is the user's decision.
- **Report v2, Table 3.4:** two L&V columns (2018 currency, 2026 banking) with the type of nearby EMP episode in brackets; a paragraph with the numbers read from the CSVs (including both doubts above, stated as unexplained); limits bullet and defense script updated; the red mark about the 2018 edition is gone.
- Tests: `tests/test_lv_currency.py` (5: several years per cell split into rows; a sheet without the currency column is refused, not guessed; onsets after the last year are not compared; saved CSVs agree with a fresh run on the real workbook, skipped when absent; the defense script's numbers match the CSVs). Ruff clean. The six existing Word files and all earlier results untouched.

## 2026-12-06 · Case: why the EMP labels differ from L&V currency crises, answered with charts (branch `feat/lv-crosscheck`)

The user chose to diagnose the two L&V doubts with charts first, before any re-run. Nothing in the labels, thresholds or results changed.

- **What was checked before drawing.** The EMP in `labels.csv` splits exactly into an exchange-rate part (Δe/e from `fx_reserves.csv`) and a reserve part (EMP − Δe/e = −σe/σr·Δr/r with σ from `emp_params.csv`): largest difference 7e-5 over 4,308 rows (rounding). So the chart can show "due to the exchange rate" and "due to reserves" truthfully.
- **New code (reads existing data only):** `src/crisis_atlas/analysis/label_audit.py` (`audit_panel`: EMP/3σ, 2σ/3σ, the two parts, 12-month rise of the local-currency-per-USD rate; `audit_events`: one row per L&V crisis plus one per unmatched EMP 3σ onset, with the largest 12-month rise and largest EMP/3σ in the same ±1-year window as the matching rule; `reserve_driven`); `src/crisis_atlas/viz/audit_fig.py` (overview scatter and a three-panel country chart); page `app/pages/12_Đối_chiếu_nhãn.py`; config `labels.cross_check.lv_depreciation_pct: 30` (reference line only; L&V's own yearly formula is not in their file, so the line is labelled as a reference).
- **What the charts show (four kinds of mismatch, all explained by definitions):**
  1. *Gradual depreciation* (only L&V, 4): ARG 2013, BRA 2015, TUR 1996, ZAF 2015 rose 39-93% in 12 months while monthly EMP peaked at 0.49-0.94 of the 3σ threshold; Brazil's threshold is high partly because the 1999 devaluation (2.47× threshold) is inside the 1995-2005 calibration. ARG 2013 and TUR 1996 cross 2σ.
  2. *Small per-country threshold* (only EMP, rise under 30%, 9): India 6, Chile 2, South Africa 1; rises of 4-29%. India's 3σ threshold is 0.063 against 0.529 for Indonesia.
  3. *Reserve-driven* (all onsets, 7/32 have a larger reserve part than exchange-rate part at onset). Extreme: Chile 2007-08, reserves −15% in one month with the exchange rate flat (−2% over 12 months), while the month before and after reserves rose 3.8%. Possibly a data break or a large official transaction; **not checked**.
  4. *L&V's yearly rule does not record* (only EMP, rise 30% or more, 7): the six October 2008 onsets (CHL, IDN, KOR, MEX, TUR, ZAF) and ARG 2015-12, rises of 32-81%.
  Conclusion written into the case: no evidence of a computation error; two real limits of the labels (per-country calibration makes sensitivity differ by country; monthly labels miss depreciation spread over a year) and one data point to check (Chile reserves 2007-08).
- **Corrections to what I told the user earlier in the conversation:** I said Chile's reserves "recovered the next month"; they only rose 3.8% after the 15% drop. Fixed in the case document and the page.
- **Bugs found while looking at the page in the browser:** the "only L&V" markers (open diamonds) were invisible because Plotly draws open symbols in `marker.color` and I had set it to the background colour (now a test); the shared legend of the country chart covered the "L&V 1999" label (replaced by direct labels, the two lines differ in colour and dash); the section heading said "three kinds" over four bullets.
- **Case document** `docs/case_doi_chieu_nhan_LV.md`: problem, charts, table of the four kinds, conclusion, five next steps for the user to choose (1 put the case in the report, 2 check Chile's reserve series, 3 pooled-σ sensitivity, 4 cumulative 12-month depreciation as a second sensitivity label, 5 change the σ calibration, not recommended). A test checks every number in it against the data.
- **Report v2:** section 3.4 gets a paragraph and Figure 3.10 (overview). `docs/rubric_mapping.md` gets a row for page 12. Three rows added to the design-decision table (page 7).
- Screenshots (1280×800): `reports/figures/case_lv_overview_{light,dark}.jpg`, `case_lv_bra_{light,dark}.jpg`, `case_lv_chl_light.jpg`, `case_lv_patterns_dark.jpg`.
- Tests: `tests/test_label_audit.py` (6: parts add up, events built once per L&V crisis, open markers visible, real events match the saved check files, case document numbers, page headings and country switch); page 12 added to `tests/test_app.py`. Full suite 148 passed (this worktree now has copies of `data/processed`, `data/raw` and the manual files in `data/external`, all git-ignored). Ruff clean.
- **Not verified:** the cause behind kinds 1, 3 and 4 beyond what the chart shows (L&V's exact yearly formula; what happened to Chile's reserves in August 2007).

## 2026-12-06 · Case next steps 1 and 2 done (user's choice): case in the report and defense script; Chile reserves checked

- **Step 2, Chile reserves around 2007-08 (read raw data only, no label changed).** `data/raw/imf_reserves_usd.csv` goes from 18.52 to 15.69 bn USD in August 2007 (−15.3%), so the drop is in the source, not in our processing; the stored EMP decomposes exactly from it. World Bank year-end (FI.RES.TOTL.CD) 19.40 (2006) and 16.84 (2007), −13%, equal to the IMF December values (World Bank uses IMF data, so not an independent confirmation). In the 12 months up to the onset there are four monthly moves of ±10% or more, alternating in sign: 2006-12 +13.2%, 2007-01 −10.7%, 2007-04 +14.0%, 2007-08 −15.3%, while the exchange rate barely moved (−2% over 12 months). Chile had 1/132 such months in 1995-2005 and 6/228 in 2006-2024. Conclusion recorded as such: the label is correct for the formula and data, but this onset most likely reflects a non-market reserve movement (official transaction or accounting), not pressure on the peso; **the specific cause is not verified** (needs the Central Bank of Chile's 2007 reports). Label kept.
- **New on page 12:** section 4 "Kiểm dữ liệu", picks the onset whose reserve part exceeds the exchange-rate part the most (Chile 2007-08), bar chart of monthly reserve changes from the raw IMF series with the ±10% band, the onset marked, and the four facts above computed from the files. Code: `label_audit.reserve_moves`, `label_audit.jump_counts`, `audit_fig.reserve_moves_fig`; config `labels.cross_check.reserve_jump_pct: 10` (a data-check threshold, not used for labels).
- **Step 1:** `docs/case_doi_chieu_nhan_LV.md` gets section 6 (the Chile result) and marks steps 1 and 2 done; report v2 section 3.4 paragraph states the checked result; the limits section gets two bullets (labels' sensitivity differs by country and misses gradual depreciation; the reserve part of EMP can react to non-market moves); the defense script gets an expected question "Nhãn lệch với L&V, nhãn có đáng tin không?" with the answer from the case.
- Screenshots: `reports/figures/case_lv_chl_reserves_{light,dark}.jpg`. I took them in a separate browser tab because the user was using the browser pane; I briefly stopped the preview server the user was viewing and restarted it right away.
- Tests: two more in `tests/test_label_audit.py` (reserve moves and jump counts on toy data; the page's section 4 heading) and the case-document test now checks section 6's numbers against the raw file. One run of the case test took 15 minutes against seconds before; the result passed, the cause of the slowness was not found (the machine was also running the user's app).

## 2026-12-06 · Chống đếm trùng nhật ký user study

- Quy trình và trang Đáp ứng User Stories hướng dẫn lưu một CSV cuối phiên cho mỗi người. `study.load_responses` giữ một dòng cho mỗi người, giao diện, mã câu và loại nhiệm vụ.
- Hai test tổng hợp đạt. Kịch bản có một bản xuất 6 dòng và một bản xuất tích lũy 12 dòng cho ra đúng 12 câu. Buổi thử với người tham gia còn chờ.

## 2026-12-06 · Chuẩn hóa US1 đến tháng được hỏi

- Hai giao diện US1 lọc panel đến hết tháng X trước khi tính trung bình và độ lệch chuẩn chung. Cửa sổ hiển thị vẫn là 60 tháng. Module 2 và quy tắc chọn ca giữ thang toàn giai đoạn.
- Đã cập nhật quy trình và mục 6.2 của báo cáo v2. 11 test US1 đạt, gồm phép kiểm tra với dữ liệu tương lai khác biệt lớn và đối chiếu nguyên thứ tự top 3 của cả bốn nhiệm vụ. Các ảnh chụp US1 trong báo cáo vẫn là ảnh minh họa bố cục trước chỉnh sửa.

## 2026-12-06 · Sửa cách diễn giải bootstrap

- Mục 5.4 và 5.8 của báo cáo v2, mã dựng báo cáo, kịch bản v2 và ghi chú bàn giao cùng ghi rằng C − B và D − B có cận dưới dương ở 3σ historical theo cả hai cách gom cụm. Cận dưới của D − B theo cụm làn sóng là +0,0047. Đối chiếu theo `reports/ablation_bootstrap.csv`.
- Chín test báo cáo và kịch bản đạt. Kiểm tra cấu trúc Word xác nhận chỉ ba đoạn thay đổi nội dung qua hai mục sửa. Chưa kiểm bố cục sau khi dàn trang vì môi trường thiếu LibreOffice và Word bị treo khi xuất PDF.

## 2026-12-06 · Đóng gói app theo phương án (c)

- **Dựng lại dữ liệu trước khi đóng gói.** Worktree này không có dữ liệu, nên mình chép `data/raw` và các file tải tay từ checkout chính rồi chạy `build_panel.py` và `build_analysis.py` (gồm cả ablation). `reports/` không đổi byte nào, và 9 file trong `data/processed/` giống từng byte với checkout chính. Như vậy dữ liệu ở checkout chính đã là bản sau khi sửa `ka_open`, và mục "Đồng bộ checkout chính" trong dolater.md không còn cần làm.
- **Script mới `scripts/package_app.py`:** chép app, src, config, reports, 9 file processed, `data/raw` và hai file tải tay mà trang 8 cần (GPR, Chinn–Ito) vào `dist/crisis_atlas_<profile>/`. Script không tính lại gì. Kèm theo `requirements.txt` (từ `uv export`, có `-e .` để `config.ROOT` trỏ vào chính thư mục gói), `uv.lock`, `.streamlit/config.toml` và `PACKAGE_MANIFEST.json` (commit, thời điểm đóng gói, mã băm từng file dữ liệu).
  - `--profile public`: không có `cases.csv`, `us1_tasks.csv` và đáp án. Chế độ nghiên cứu báo thiếu file, chế độ tự do chạy đủ.
  - `--profile study [--zip] [--with-keys]`: có danh sách ca; đáp án chỉ khi thêm `--with-keys`.
  - Gói bị hủy nếu có file đáp án hoặc phản hồi người tham gia ở chỗ không được phép. File Laeven–Valencia không được đưa vào gói.
- `dist/` được thêm vào `.gitignore`. `.claude/launch.json` có thêm cấu hình `crisis-atlas-package` (cổng 8766) để chạy bản study.
- **Hướng dẫn** `docs/trien_khai.md`: dựng dữ liệu, hai bản, chạy bản dự phòng, đưa bản public lên Streamlit Community Cloud qua một repo riêng chỉ chứa gói (repo chính vẫn không chứa dữ liệu).
- **Kiểm tra:** `tests/test_package.py` có 17 test: không lọt đáp án; dữ liệu khớp mã băm nguồn; từ chối `--with-keys` cho bản public; `ROOT` trỏ vào gói; cả 13 trang chạy không lỗi từ thư mục gói (mỗi trang một tiến trình riêng, `PYTHONPATH` là `src` của gói). Lần chạy đầu: 16/17 đạt; test sai là assert của mình (requirements mở đầu bằng chú thích). Sau khi sửa, 4 test nhanh đạt; 13 test trang không chạy lại vì phần sửa không đụng tới chúng. Ruff sạch.
  - Mình chạy bản study thật bằng `uv sync --frozen` trong thư mục gói rồi mở bằng trình duyệt: Module 2 hiện đủ; Blind Replay ở chế độ nghiên cứu hiện ca C1, tên nước và năm được ẩn.
  - Kích thước mỗi gói 14,9 MB; zip 6,2 MB.
- **Chưa kiểm chứng:** chưa triển khai lên Streamlit Community Cloud (cần tài khoản của bạn), nên chưa biết nền tảng đó cài từ `uv.lock` hay từ `requirements.txt`, mất bao lâu để dựng, giới hạn RAM có đủ không, và app có để công khai được không khi repo gói riêng tư. Lần tải đầu mỗi trang khá chậm trên máy này (Blind Replay mất khoảng một phút khi bộ test chạy song song). Chưa xem xét điều khoản phân phối lại dữ liệu thô của từng nguồn.

## 2026-12-06 · Câu chuyện Fed trong kịch bản bảo vệ: 2018 chính, 2022 đối chiếu (nhánh `feat/fed-story-2018`)

- **Quyết định của bạn:** bỏ ví dụ "Fed thắt chặt 2013" (chuỗi Fed funds phẳng năm đó). Kể đợt 2017–18 làm câu chuyện chính, 2022–23 làm đối chiếu. Định nghĩa lực Fed giữ nguyên, không thêm lợi suất 10 năm.
- **Số liệu đã kiểm trước khi viết** (chỉ đọc dữ liệu có sẵn, không đổi gì):
  - Fed funds 6/2017 → 8/2018: 1,04% → 1,91%. 3/2022 → 7/2023: 0,20% → 5,12%. Trên Module 1 (z của thay đổi 12 tháng), z cao nhất là 0,68 cho 2017–18 và 3,03 cho 2022–23. Đợt 2004–06 có z 1,38 nhưng không có đợt 3σ nào, nên không dùng.
  - Module 2, tab Fed: ở cả 8 tháng có ô đáng kể trong 6/2017–8/2018, hai hàng đậm nhất luôn là Argentina và Thổ Nhĩ Kỳ. Nợ ngắn hạn/dự trữ trung bình: ARG 157%, TUR 89%, ZAF 80%, CHL 59%; thấp nhất KOR 21%, PHL 18%, BRA 15%.
  - Đợt áp lực: ARG và TUR khởi phát 3σ tháng 2018-08; ZAF 2σ cùng tháng. KOR, PHL, BRA không có đợt nào (kể cả 2σ) trong 6/2017–8/2019.
  - 2022–23: thứ tự phơi nhiễm TUR, ARG, ZAF, CHL; ở 3σ chỉ CHL 2022-06 và ARG 2023-12.
- **Sửa** `docs/kich_ban_bao_ve_v2.md`: bảng "ba chỗ đã đổi", dòng thời gian (mục 2 "Ngoại lực Fed" tăng lên 2', mục 5 giảm còn 1', tổng vẫn 10'), lời thoại mục 2 (Module 1 rồi Module 2 tab Fed, nối với câu đố Thổ Nhĩ Kỳ 02/2018), thêm hai câu hỏi dự kiến (Fed hay chuyện trong nước; proxy nợ ngắn hạn của Argentina), checklist đặt sẵn khoảng thời gian ở Module 2. File Word `docs/04_Kich_ban_bao_ve.docx` không đụng tới.
- **Test** `tests/test_defense_v2.py::test_defense_fed_story_2018_and_2022_matches_the_data` tính lại mọi con số và thứ hạng nói trên từ `data/` và `reports/`. 5/5 test của file đạt, ruff sạch.
- **Chưa kiểm chứng:** chưa bấm giờ đoạn thoại mới. Năm 2018 Argentina và Thổ Nhĩ Kỳ còn có vấn đề trong nước; kịch bản nói rõ đây là trùng khớp mô tả, không phải nhân quả. Báo cáo v2 (Word) chưa sửa theo câu chuyện này; nếu báo cáo có nhắc ví dụ Fed thì cần đọc lại.

## 2026-12-06 · Module 4: chế độ "Nặng vs chỉ vượt 2σ" (nhánh `feat/fingerprint-severity`)

- **Quyết định của bạn:** giữ 3σ làm mặc định của Module 4 (đúng quy tắc trong CLAUDE.md), thêm một chế độ so sánh. Mình chọn hai nhóm **không chung đợt** thay cho vẽ chồng 3σ lên 2σ: tập 2σ chứa gần hết đợt 3σ (năm 2008: 7/8), nên nếu vẽ chồng thì hai đường trùng nhau chỉ vì trùng dữ liệu.
- **Định nghĩa** (config `fingerprint`): đợt nặng = đợt 3σ; đợt chỉ vượt 2σ = đợt 2σ có khoảng onset..end không chồng với đợt 3σ nào của cùng nước (`mild_overlap_tolerance_months: 0`). Nhãn, ngưỡng và danh sách đợt không đổi.
- **Code:** `analysis/fingerprint.py` thêm `mild_episodes`, `severity_windows` (thêm cột `pressure` = trung bình z 5 kênh, cùng định nghĩa với bảng tích tụ); `viz/fingerprint.py` thêm `severity_fig`: trung vị đợt nặng vẽ nét liền đen, trung vị đợt nhẹ vẽ nét đứt xanh; số đợt mỗi nhóm ghi trên tiêu đề ô; từng đợt (mờ) tắt mặc định. Trung vị được làm trơn bằng trung bình trượt 3 tháng, chỉ để vẽ (`fingerprint.smooth_months`); bảng không làm trơn. Trang 4 thêm lựa chọn thứ ba ở "Ngưỡng nhãn" và một bảng tích tụ cho hai nhóm.
- **Số đợt** (nặng / chỉ 2σ): 1997 6/5, 2008 7/1, 2013 1/2, 2018 2/1, 2020 1/4, 2022 1/2, ngoài làn sóng 14/23.
- **Áp lực tích tụ, xa → gần** (nặng / chỉ 2σ): 1997 +0,16 / +0,16; 2022 +0,11 / +0,22; 2020 −0,18 / −0,19; 2008 −0,01 / −0,14 (nhóm nhẹ chỉ 1 đợt). Năm 1997 đợt nhẹ và đợt nặng tích tụ như nhau. Năm 2020 không có tích tụ ở cả hai nhóm.
- **Sửa sau khi xem trên trình duyệt:** tiêu đề ô đè nhau (đổi thành hai dòng), đường trung vị theo tháng quá nhiễu (làm trơn 3 tháng), trục y không cắt phân vị khi chỉ vẽ trung vị, cột bảng xếp nhóm nặng trước. Server Streamlit phải khởi động lại mới nạp module đã sửa.
- **Test** `tests/test_severity.py` (5): quy tắc chồng thời gian trên dữ liệu giả (cùng nước, khác nước, nới 1 tháng), bỏ đợt trước cửa sổ, hai nhóm thật không chung đợt và đủ đợt 3σ, hình có hai nét khác nhau và số đợt trên tiêu đề, trang 4 chạy ở chế độ mới không lỗi, không cảnh báo. Cùng các test Module 4 cũ: 15 đạt. Ruff sạch.
- **Chưa kiểm chứng:** kịch bản bảo vệ chưa nhắc chế độ này; ảnh trong báo cáo v2 chưa cập nhật; chưa xem ở theme sáng.

## 2026-12-06 · Chốt: không làm thêm phân tích, ghi vào hạn chế; dùng kịch bản v2 (nhánh `docs/limits-and-script`)

- **Quyết định của bạn:** sáu hướng còn mở không làm thêm, ghi vào phần hạn chế: ngưỡng σ gộp, nhãn phụ theo mất giá cộng dồn 12 tháng, mở rộng danh sách làn sóng, baseline mạnh hơn, ablation có và không có biến nợ ngắn hạn, lợi suất 10 năm cho lực Fed. Kịch bản bảo vệ dùng `docs/kich_ban_bao_ve_v2.md`.
- **Kịch bản v2:** thêm mục 3 "Hạn chế đã chốt" (bảng: hướng chưa làm, hạn chế nó để lại, vì sao không làm bây giờ); câu cuối lời thoại mục 7 nhắc đến sáu hướng này. Các mục sau đánh số lại (4 câu hỏi dự kiến, 5 checklist). Chế độ "Nặng vs chỉ vượt 2σ" của Module 4 chưa đưa vào lời thoại mục 5.
- **Báo cáo:** `scripts/report_v2.py` mục 7.2 thêm ba gạch (proxy nợ ngắn hạn; lực Fed không thấy 2013; chưa có nhãn cộng dồn) và một câu nói các hướng được cố ý để lại. **Không chạy lại** `make_docs.py --v2` nên `docs/01_Bao_cao_do_an_v2.docx` chưa đổi; dolater.md ghi cách chép tay. Test dựng báo cáo vào thư mục tạm vẫn đạt.
- **Test:** `tests/test_defense_v2.py` thêm một test kiểm bảng hạn chế có đủ sáu hướng và các con số (ngưỡng 3σ của Ấn Độ và Indonesia, 14/32 đợt ngoài làn sóng) khớp `reports/`. Test kịch bản, báo cáo và L&V: 16 đạt (sau khi sửa tên cột trong test mới). Ruff sạch.
- plan.md: đóng năm câu hỏi mở, thêm hai dòng vào bảng quyết định.

## 2026-12-06 · Bản nháp slide bảo vệ (nhánh `docs/slide-deck`)

- **Deck:** https://claude.ai/artifact/NouPxMkS6wcWDeQgZ8Dgbz (Slides type, riêng tư cho tới khi bạn chia sẻ). 13 slide theo kịch bản v2: bìa, câu đố Blind Replay (Thổ Nhĩ Kỳ 02/2018, demo trực tiếp), câu hỏi trung tâm và 5 module, Fed 2017–18 (Module 1), phơi nhiễm 2017–18 (Module 2), đối chiếu 2022–23, cú sốc VIX 10/2008, bản đồ trạng thái, forest plot ablation, dấu vân tay "Nặng vs chỉ vượt 2σ", user study (ô trống), sáu hạn chế, kết. Lời thoại của kịch bản v2 nằm trong ghi chú người trình bày của từng slide.
- **Biểu đồ vẽ lại ngay trên slide** (SVG và thanh ngang), không dùng ảnh chụp: ảnh có sẵn trong `reports/figures` chỉ 800×500 và còn dính thanh bên của app. Mọi con số tính lại từ `data/` và `reports/`, có `assert` cho các khẳng định chính: ARG và TUR dẫn đầu 2017–18; khởi phát 8/2018; hai đợt 3σ 2022–24; 6 nước khởi phát 10/2008.
- **Script** `scripts/make_slide_deck.py <thư mục ra>` sinh lại toàn bộ file của deck (`project/deck.json`, `deck.css`, `slides/*.html`). Mình đã kiểm: bản do script trong repo sinh ra giống từng byte với bản đã đăng. Script không ghi vào repo.
- **Đã xem trước** cả 13 slide ở 1920×1080 bằng trang ghép từ chính các file. Đã sửa: đường Fed bị cắt (trục y đặt cứng ở −1,5), nhãn Argentina xuống dòng, forest plot sát chân trang, nhãn trục forest lệch khỏi vạch 0, chú thích chân trang của slide dấu vân tay quá dài. Bản xem trước chỉ gần đúng với trình xem Slides: khoảng cách và chỗ xuống dòng có thể khác một chút.
- **Chưa làm hoặc chưa kiểm chứng:** chưa xem trong trình xem Slides thật; các ô trong ngoặc vuông (tên, ngày, kết quả study, link) là của bạn; slide 10/2008 cho thấy Thổ Nhĩ Kỳ và Nam Phi khởi phát dù lực VIX hiệu dụng thấp (độ mở vốn thấp): đúng số liệu, nhưng hội đồng có thể hỏi; chưa có video.

## 2026-12-06 · Thêm hạn chế thứ bảy: dự trữ chưa loại biến động định giá (nhánh `docs/limit-reserves`)

- **Vì sao:** trong lúc trả lời câu hỏi "dữ liệu có sạch không", mình nhận ra một hạn chế chưa ghi rõ. Chuỗi dự trữ IMF (`RXF11_REVS`, không gồm vàng, tính bằng USD) còn đổi theo tỷ giá của phần dự trữ không phải USD và theo giao dịch chính thức, nên phần dự trữ của EMP có nhiễu: 7/32 đợt 3σ có phần dự trữ lớn hơn phần tỷ giá lúc khởi phát, ví dụ Chile 8/2007. Báo cáo v2 mục 7.2 đã có ý về Chile nhưng chưa nói thẳng cơ chế. Bạn đồng ý ghi vào kịch bản và slide; không đổi nhãn.
- **Sửa:** `docs/kich_ban_bao_ve_v2.md` mục 3 thêm một dòng, "sáu" đổi thành "bảy" (cả lời thoại mục 7); `scripts/make_slide_deck.py` thêm dòng vào bảng của slide "Giới hạn" và đổi tiêu đề; đã đăng lại riêng slide đó lên deck (các slide khác giống hệt bản cũ, đã so). Trước khi đăng, mình đọc lại slide trên deck: không có chỉnh sửa tay.
- **Test:** test bảng hạn chế kiểm thêm chủ đề "định giá" và con số 7/32, lấy cùng con số với case L&V (con số đó đã được `tests/test_label_audit.py` kiểm với dữ liệu). 6/6 đạt, ruff sạch.
- **Chưa kiểm chứng:** chưa xem lại slide "Giới hạn" sau khi thêm dòng thứ bảy; theo ước tính chiều cao thì vẫn vừa khung (khoảng 750/792 px), nhưng khá sát. File Word báo cáo không đổi.

## 2026-12-06 · Kiểm tra toàn bộ 13 slide; sửa slide forest plot bị tràn (nhánh `fix/slide-evidence-fit`)

- So mã băm 15 file trên deck với bản mình sinh: giống hệt, không có chỉnh sửa tay.
- Đo từng slide ở 1920×1080 trên trang xem trước dựng từ chính các file (sau khi font đã tải): không slide nào tràn ngang; 12/13 nằm trong vùng an toàn (920 px, chân trang bắt đầu ở 982 px). Slide `evidence` (forest plot) xuống tới 929 px; đã giảm chiều cao mỗi dòng từ 46 xuống 42 px trong `scripts/make_slide_deck.py`, còn 881 px. Chỉ đăng lại slide đó.
- Không có nhãn thanh ngang hay ô bảng nào bị xuống dòng hoặc cắt chữ. Tiêu đề slide `map` trông nghiêng trong một ảnh chụp, nhưng kiểu chữ tính ra là bình thường (lỗi lúc chụp).
- Chưa kiểm chứng: trình xem Slides thật có thể xuống dòng hơi khác bản xem trước.

## 2026-12-08 · Các việc tự kiểm được (nhánh `chore/self-checks`)

- **Chạy thử user study bằng dữ liệu giả.** Script tạm (ở scratchpad, không commit) dùng AppTest để giả 3 người P1, P3, P5 bấm qua trang 5 và 6, mỗi người đủ US2 và US1. Sơ đồ đối trọng chọn đúng bộ ca: P1 làm A–S1 và B–S2; P3, P5 làm A–S2 và B–S1. Không có lỗi nào. Nhật ký xuất ra cùng định dạng nút "Tải nhật ký (CSV)"; trang 11 đọc được 3 file. Bảng tổng hợp khớp với số mình đếm tay (US2: atlas 0,50, baseline 0,58; US1: atlas 1,33, baseline 0,50). Đã xóa file giả khỏi `user_study/responses/`. File đáp án chép tạm từ checkout chính vào worktree (nằm ngoài git).
- **Xem trên trình duyệt.** Trang Baseline (trang 6) hiện đủ 15 biểu đồ nhỏ và phần trả lời. Bấm bản đồ ở Module 2 chọn được nước: sidebar, hàng heatmap và viền bản đồ đều đổi theo. Lần bấm đầu vào vùng nước chỉ hiện tooltip, bấm lại mới chọn được (chưa rõ nguyên nhân, chưa sửa). Ghi chú cũ "map click" thuộc Module 2, không phải Module 3.
- **Đóng gói lại** bản public và bản study zip ở commit 6ba9e33. `tests/test_package.py` đạt. Đã chép zip vào `dist/` của checkout chính.
- **Chile 8/2007:** đã tìm ra nguyên nhân. Bản tin tháng 11/2007 của Ngân hàng Trung ương Chile, tr. 99, cho thấy −2.726 triệu trên tổng −2.819 triệu USD đến từ việc ngân hàng thương mại rút tiền gửi tại Ngân hàng Trung ương; mua bán ngoại tệ với ngân hàng bằng 0. Đã ghi vào `docs/case_doi_chieu_nhan_LV.md` mục 6 và câu trả lời Q&A trong `docs/kich_ban_bao_ve_v2.md`. Nhãn không đổi.
- **Rà nguồn chương 2 và ngày tải file tay:** xem `docs/ra_soat_nguon.md`. Tên tác giả Ostrensky & da Frota (2023) đã xác nhận. Chỉ số của Eichengreen–Rose–Wyplosz có thêm lãi suất, nên câu mô tả trong báo cáo chưa đủ. Danh mục thiếu L&V 2018. File Word không bị sửa. Đồng thời sửa tên file Chinn–Ito trong `data/external/README.md`.
- **Chưa kiểm chứng:** mới đọc tóm tắt các bài, chưa đọc toàn văn; KLR 1998, Rey, Caldara–Iacoviello, Munzner chưa tra lại. Mối liên hệ giữa Chile 8/2007 và đợt khan hiếm thanh khoản đô la tháng 8/2007 là suy luận của mình. Lỗi phải bấm hai lần trên bản đồ chưa tái hiện lại lần nữa.

## 2026-12-08 · Chốt cách giải thích EMP không có lãi suất (cùng nhánh `chore/self-checks`)

- Bạn chốt: công thức EMP trong đề xuất là dạng hai thành phần của Kaminsky, Lizondo và Reinhart (1998). Lý do bỏ lãi suất: lãi suất thị trường theo tháng ở các nước mới nổi thường thiếu hoặc bị điều tiết hành chính.
- `docs/ra_soat_nguon.md` thêm mục 1.1, có câu thay thế cho mục 2.1 của báo cáo; file Word không sửa. `docs/kich_ban_bao_ve_v2.md` thêm một dòng hỏi đáp.
- Chưa kiểm chứng: lý do lấy từ hai bài tổng quan (Vlaar, Tanner), chưa đọc toàn văn KLR 1998. Chưa kiểm xem 12 nước có chuỗi lãi suất theo tháng hay không, nên không nói đồ án thiếu số liệu lãi suất.

## 2026-12-08 · Hướng kết hợp: walkthrough và chuẩn bị cho 3 người (nhánh `feat/study-practice-walkthrough`)

- **Quyết định của bạn:** không đủ 8 người; làm walkthrough trước, sau đó chạy với khoảng 3 người. Báo cáo là đánh giá định tính.
- **Walkthrough** (`docs/danh_gia_walkthrough.md`): đi qua US1 và US2 ở cả hai giao diện, trong trình duyệt và bằng AppTest, trên bài luyện tập. Tìm được 8 điểm; 3 điểm sửa luôn trong app:
  - Mã **P0** mở bài luyện tập cố định: US2 Hàn Quốc 2014-06; US1 kênh USD mạnh tháng 2014-12, là tháng hợp lệ đầu tiên từ 2014-01 theo đúng quy tắc US1. Bài này nằm trong config `user_study.practice`, khác mọi ca chính. Nhật ký của P0 bị loại khi tổng hợp.
  - Chưa nhập mã thì app không hiện ca nào. Trước đây, sau khi tải lại trang, app hiện ngay nhiệm vụ thật U1 hoặc C1.
  - Trong chế độ nghiên cứu, thanh bên không hiện ô chọn nước và khoảng thời gian. Trước đây nó ghi "Thái Lan" trong lúc tên nước của ca đang bị ẩn.
- **Tài liệu:**
  - `user_study/materials/huong_dan_nguoi_tham_gia.md`: tờ hướng dẫn cho người tham gia, có bảng giải thích từ.
  - `user_study/materials/checklist_dieu_phoi.md`: danh sách việc của người điều phối, dùng mã P1, P3, P5; tải nhật ký sau mỗi phần; không tải lại trang.
  - `user_study/protocol_us1_us2.md`: thêm mục 9.
- **Test:** thêm `tests/test_practice.py` (6 test). Sửa một test trong `tests/test_us1.py` cho đúng hành vi mới (phải có mã thì mới hiện nhiệm vụ) và thêm một test cho trường hợp chưa có mã.
- **Chưa kiểm chứng:**
  - Walkthrough do chính người làm đồ án thực hiện, nên dễ bỏ sót chỗ khó hiểu.
  - Tờ hướng dẫn chưa được người thật đọc thử.
  - Bản zip study chưa đóng gói lại sau thay đổi này.
  - Ảnh chụp có sẵn trong `reports/figures/` không đổi. Nếu chụp lại màn hình US1 thì thanh bên sẽ không còn ô chọn nước và khoảng thời gian.

## 2026-12-08 · User story theo vai: US1 (giám đốc rủi ro) (nhánh `feat/us1-role-scenario`)

- **Cách hiểu đã chốt:** mục 2.3 chấm theo vai người dùng: người đó dùng dữ liệu làm được gì, và app có đáp ứng việc họ cần không. Làm từng vai một, US1 trước. User study chỉ là bằng chứng phụ.
- **Đi qua bằng vai US1** (quyết định giảm tỷ trọng *trước khi* áp lực bùng phát). Phát hiện chính: Module 1 và 2 bỏ qua chế độ Blind Replay. Chúng luôn vẽ cả 1995–2024, kể cả các đợt khởi phát sau tháng đang xem, và z chuẩn hóa trên toàn lịch sử. Vì vậy người dùng không đứng được ở một tháng để ra quyết định.
- **Sửa:**
  - Ở chế độ Blind Replay, Module 1 và 2 đứng ở tháng cuối của khoảng đã chọn (không sớm hơn `replay_start`): bỏ mọi tháng và mọi khởi phát sau tháng đó; z chuẩn hóa bằng trung bình và độ lệch chuẩn đến `calibration_end` rồi đóng băng, đúng quy tắc Blind Replay. Code: `data.spectrum_as_of`, `exposure_matrix(..., frozen=True)`, `ui.blind_now`.
  - Chế độ Historical không đổi (có test).
- **Danh sách theo dõi** dưới bản đồ Module 2 (`data.vulnerability_table`, config `us1_watch`):
  - Mỗi kênh tính áp lực dương trung bình trong 12 tháng gần nhất. Ban đầu mình thử ảnh chụp đúng một tháng, nhưng quá nhiễu: tháng 2/2018 Fed không tăng nên kênh Fed gần 0.
  - Xếp theo số kênh mà nước nằm trong top 3, rồi theo thứ hạng trung bình. Không so z giữa các kênh: Hàn Quốc có z địa chính trị khoảng 6,7 và sẽ lấn át nếu so.
- **Trang 11:** thêm "Đứng ở vai giám đốc rủi ro": việc cần làm, các bước, đầu ra, chạy thật ở hai tháng trong config (2018-02, 2022-03, theo câu chuyện Fed đã chốt), điều không làm được, và mức đáp ứng. Số liệu tính từ dữ liệu (`analysis/role_scenarios.py`). Sửa dòng "Quyết định trước khi áp lực bùng phát" (vẫn ở mức một phần).
  - 2018-02: danh sách là TUR, KOR, CHL, ARG, ZAF. Sau đó TUR và ARG khởi phát 3σ tháng 8/2018; ZAF chỉ vượt 2σ; KOR và CHL không có gì.
  - 2022-03: danh sách là KOR, TUR, ARG, ZAF, IND. Không nước nào khởi phát 3σ; IND vượt 2σ; danh sách **bỏ sót CHL**, nước khởi phát 3σ tháng 6/2022.
- **Test:** `tests/test_us1_role.py` (7 test):
  - đổi hẳn dữ liệu tương lai thì z và danh sách theo dõi không đổi;
  - Module 1 và 2 ở chế độ Blind Replay không vẽ tháng nào sau tháng đang đứng, còn chế độ Historical vẫn vẽ đủ;
  - số liệu của kịch bản khớp dữ liệu;
  - trang 11 hiện phần kịch bản theo vai.
- **Xem trên trình duyệt:** Module 2 ở chế độ Blind Replay hiện thông báo tháng đang đứng và danh sách theo dõi. Lần tải đầu sau khi khởi động server mất khoảng 20 giây. Phần tính thêm chỉ tốn khoảng 0,2 giây cho 15 lần gọi.
- **Chưa kiểm chứng:**
  - Chưa chụp lại ảnh cho báo cáo.
  - Kéo thanh "Đến tháng" qua 360 tháng hơi vụng; chưa có ô nhập tháng.
  - Đối chiếu chỉ ở 2 tháng, nên đây là minh họa, không phải đánh giá khả năng dự báo.
- **Sửa lỗi sót từ PR #13:** `tests/test_app.py::test_page5_study_mode_hides_country_and_year` hỏng sau khi app yêu cầu mã người tham gia mới hiện ca. Lần đó mình báo "toàn bộ test đạt" là sai: lệnh chạy nền đọc mã thoát của `tail` chứ không phải của pytest, nên lỗi bị che. Đã sửa test (đặt mã P1). Toàn bộ test giờ đạt: 196 đạt, có file đáp án, đọc đúng mã thoát của pytest.

## 2026-12-09 · User story theo vai: US2 (chuyên viên phân tích) (nhánh `feat/us2-role-scenario`)

- Đã merge PR #14 (US1). Để không tự chọn ca có lợi, chuyên viên nối tiếp quy trình của US1: xem đúng 5 nước trong danh sách theo dõi của US1 ở 2018-02 và 2022-03.
- **Đi qua bằng vai US2.** Phát hiện:
  - (1) **Module 3 ở chế độ Blind Replay lộ tương lai.** Bản đồ hiện mọi điểm đến 2024 kèm pha khủng hoảng, và ô thông tin ghi "Pha: Tiền khủng hoảng" cho Thổ Nhĩ Kỳ 2018-02, tức là báo trước khủng hoảng 8/2018. Module 5 thì đã làm đúng.
  - (2) Bảng giai đoạn tương tự chỉ ghi "có/không", chưa nói các giai đoạn đó kết thúc ra sao.
  - (3) Chưa có cách mang bằng chứng ra để viết báo cáo.
  - (4) Module 4 vẽ mọi làn sóng 1995–2024. Chưa sửa; đã ghi trong các bước của kịch bản.
- **Sửa:**
  - (1) `data.state_space_as_of`: Module 3 ở chế độ Blind Replay đứng ở tháng hiện tại của quỹ đạo, bỏ mọi tháng sau đó, và pha của 12 tháng gần nhất là "Chưa biết kết quả", như bản đồ của Blind Replay.
  - (2) `analog_table` thêm "sau bao lâu" và "EMP cao nhất 12 tháng sau so với ngưỡng". Cả hai nằm trong 12 tháng sau giai đoạn tương tự, nên đã xảy ra trước t (có assert).
  - (3) `replay.evidence_note`: nút "Tải ghi chú bằng chứng" (Markdown) ở chế độ tự do của Blind Replay, có Lift, 5 giai đoạn tương tự với kết cục, và giới hạn. Không có ở chế độ nghiên cứu.
- **Trang 11:** thêm "Đứng ở vai chuyên viên". Quy tắc đặt trước trong config (`us2_role.warn_if_lift_lo_above: 1.0`): cảnh báo khi cả dải Lift qua k nằm trên tỷ lệ nền.
  - 2018-02: cảnh báo Argentina (Lift 5,15, dải 3,66–5,72, 2/5 giai đoạn tương tự có khủng hoảng); đúng, Argentina khởi phát 3σ tháng 8/2018. **Bỏ sót Thổ Nhĩ Kỳ** (Lift 0, 0/5), dù nước này cũng khởi phát tháng 8/2018. Hàn Quốc, Chile, Nam Phi không cảnh báo; Nam Phi chỉ vượt 2σ.
  - 2022-03: không cảnh báo nước nào, và không nước nào trong 5 nước khởi phát 3σ.
  - Mức đáp ứng: đủ ở bước so sánh và xem kết cục; một phần ở bước "có căn cứ", vì căn cứ yếu.
- **Test:** `tests/test_us2_role.py` (6 test):
  - Module 3 không lộ pha hiện tại;
  - kết cục của giai đoạn tương tự nhất quán và đã biết ở t;
  - ghi chú không nhắc tháng nào sau t;
  - số liệu kịch bản khớp dữ liệu;
  - trang 11 có cả hai vai; nút ghi chú chỉ có ở chế độ tự do.
  - Sửa số đếm trong một test US1 (giờ có 4 lần chạy thật: 2 tháng × 2 vai).
- **Chưa kiểm chứng:**
  - Module 4 chưa có chế độ đứng ở một tháng.
  - Ghi chú bằng chứng mới thử trên Argentina 2018-02.
  - Chưa chụp lại ảnh cho báo cáo.
  - Trên trình duyệt, khung xem hẹp nên chỉ thấy 3 cột đầu của bảng; AppTest xác nhận đủ 5 cột.

## 2026-12-09 · Khung v3 cho slide và báo cáo (nhánh `docs/frame-v3`)

- Viết `docs/khung_v3_slide_bao_cao.md`. Khung bỏ cách kể Q1/Q2/Q3 của v2 và kể theo hai vai: giám đốc rủi ro lập danh sách, chuyên viên xem từng nước; chạy thật ở 2/2018 và đối chiếu 3/2022.
- **Slide:** 14 slide trong 10 phút, mỗi tiêu đề là một câu khẳng định, có cột nguồn trong repo và mục rubric.
  - Giữ: bìa, câu đố Thổ Nhĩ Kỳ 2/2018, Fed, bằng chứng, giới hạn, kết.
  - Mới: hai vai, dữ liệu, thiết kế, chuyên viên, ghép hai vai, thiết kế để đọc đúng, đánh giá.
  - Chuyển sang 5 slide dự phòng: đối chiếu 2022, bản đồ 10/2008, dấu vân tay, đối chiếu nhãn, độ nhạy 2σ.
- **Báo cáo:** 9 chương theo thứ tự rubric (1.1 → 2.3), kết quả nghiên cứu đặt sau phần thiết kế, chương 8 là đánh giá theo vai. Mỗi mục có cột "có sẵn ở" (v2, trang app, ảnh) và đánh dấu phần mới. Có bảng chuyển từ v2 sang v3.
- Danh sách 5 ảnh cần chụp mới.
- Không sửa slide đã đăng, file Word hay kịch bản v2. Không có con số mới; mọi số liệu lấy từ phần đã có test.
- **Chưa làm (chờ bạn chọn):**
  - áp vào deck;
  - kịch bản v3;
  - báo cáo: bạn sắp lại v2 bằng tay, hay mình tạo file v3 mới.

## 2026-12-09 · Áp khung v3 vào slide và báo cáo (nhánh `feat/slides-report-v3`)

- Đã merge PR #16 (khung).
- **Slide:** viết lại `scripts/make_slide_deck.py` theo khung v3. Mọi số tính từ dữ liệu và từ `role_scenarios` (cùng nguồn với trang 11), có assert.
  - 14 slide chính: bìa, câu đố Thổ Nhĩ Kỳ 2/2018, hai người dùng, dữ liệu, thiết kế (hai wireframe), Fed, US1 đứng ở 2/2018 (thanh kênh Fed + danh sách theo dõi), US2 (Argentina so với Thổ Nhĩ Kỳ: Lift và giai đoạn tương tự kèm kết cục), ghép hai vai (2018 và 2022), căn cứ toàn mẫu (forest), thiết kế để đọc đúng (kiểm tra màu, độ phủ dữ liệu), đánh giá (4 lỗi đã sửa, user study 3 người [CẦN ĐIỀN]), giới hạn, kết.
  - 6 slide dự phòng: fed-exposure, fed-contrast, who (10/2008), map (PCA), fingerprint, labels (L&V 2018 và Chile 8/2007).
  - Lời thoại nằm trong ghi chú từng slide, có thời lượng.
- **Đăng lại deck:** trước khi đăng, so mã băm của deck đang đăng với bản sinh từ `master`: giống hệt, nên không có chỉnh sửa tay. Tải 4 ảnh lên deck (2 wireframe, kiểm tra màu, độ phủ dữ liệu). Gỡ 2 slide cũ (question, users). Phiên bản mới `1796758523-86a1`.
- **Đo trên trang xem trước 1920×1080:**
  - Lần đầu, us1-who tràn (1034 px) và 7 slide có chân trang 2 dòng. Đã rút gọn chân trang, nhãn thanh và khoảng cách giữa các thanh.
  - Sau khi sửa: mọi slide nằm trong 920 px, chân trang 1 dòng.
  - Sửa thẻ quy trình không có nền trên slide nền tối màu.
- **Báo cáo v3:** thêm `scripts/report_v3.py`, ghi `docs/01_Bao_cao_do_an_v3.docx`. Nếu file đã có thì từ chối ghi đè (trừ khi có `--force`), để giữ phần bạn sửa tay sau này.
  - Dùng lại hàm dựng Word của `make_docs.py` và các con số của `report_v2.py`. Không chạy `make_docs.py`; file v2 không đổi.
  - Cấu trúc 9 chương theo khung, 22 bảng, 29 ảnh, không thiếu ảnh, 6 chỗ [CẦN ĐIỀN].
  - Đã áp các chỗ sửa của `docs/ra_soat_nguon.md` (EMP dạng KLR, Ostrensky & da Frota, L&V 2018, DOI), nguyên nhân Chile 8/2007, chương đánh giá theo vai và walkthrough, kèm phụ lục D đối chiếu rubric.
- **Test:** `tests/test_v3_outputs.py` (4 test):
  - deck đúng thứ tự khung;
  - mỗi slide đúng định dạng (một section, ghi chú là con cuối, ≤ 200 phần tử, SVG ≤ 52 KB, không ảnh ngoài);
  - số liệu hai vai có trên slide;
  - báo cáo có đủ 9 chương và không ghi đè.
- **Chưa kiểm chứng:**
  - Trình xem Slides thật có thể xuống dòng khác trang xem trước.
  - Chưa mở file Word v3 bằng Word để xem bố cục.
  - Kịch bản bảo vệ dạng văn bản (v3) chưa viết riêng; lời thoại hiện nằm trong ghi chú slide.
  - Chưa chụp 5 ảnh mới; báo cáo có chỗ [CẦN ĐIỀN] để chèn.

## 2026-12-09 · Sửa: dòng ở chế độ tự do làm trang 11 báo lỗi (nhánh `fix/study-free-mode-rows`)

- **Phát hiện từ ảnh nhật ký thật của bạn.** Phiên của P1 có một dòng "CHL 2009-10" không có mã người tham gia: ai đó đã thử một ca ở chế độ tự do trước khi bật chế độ nghiên cứu.
- **Hậu quả nếu không sửa:** khi file CSV có ô mã để trống, `study.load_responses` gặp giá trị trống và báo lỗi, nên trang 11 không hiện bảng kết quả. Trước đó, dòng loại này cũng có thể bị tính vào kết quả.
- **Sửa:** chỉ giữ dòng có mã trong sơ đồ P1–P8 (chuẩn hóa khoảng trắng và chữ hoa); bỏ dòng luyện tập P0 và dòng chế độ tự do.
- **Test:** thêm 1 test vào `tests/test_practice.py`. Toàn bộ test đạt: 207 (có file đáp án, đọc đúng mã thoát của pytest).
- **Chưa kiểm chứng:** chưa chạy trang 11 với chính file CSV của bạn (file đó nằm trên máy bạn, ngoài git).

## 2026-12-09 · Sửa: US1 bị chấm 0 khi app chạy trên máy thiếu file đáp án (nhánh `fix/us1-rescore`)

- **Phát hiện từ log thật của P1.** Cả 4 nhiệm vụ US1 ghi 0 điểm. So với file đáp án thì P1 đúng U1 3/3, U2 3/3, U4 2/3, U3 0/3.
- **Nguyên nhân:** app chạy từ thư mục worktree `.claude\worktrees\project-remaining-tasks-e99023`. Ở đó không có file đáp án, vì mình chỉ chép vào tạm khi chạy test. Thiếu đáp án thì app ghi điểm 0 thay vì để trống.
- **Sửa:**
  - (1) `study.rescore_us1`: khi tổng hợp, chấm lại US1 từ file đáp án dựa trên 3 mã nước đã chọn; không có đáp án thì để trống, không ghi 0. `load_responses` gọi bước này mặc định.
  - (2) Trang US1 hiện ô đỏ cho người điều phối khi máy thiếu file đáp án, ngay trước câu hỏi.
  - (3) Danh sách việc của người điều phối ghi rõ phải chạy app từ thư mục chính.
- **Kết quả P1 sau khi chấm lại:** US1 ATLAS 3,00/3, baseline 1,00/3; US2 ATLAS 0,75, baseline 0,25. Log gốc không cần sửa, vì trang 11 tự chấm lại.
- **Lệch quy trình ở P1:** thứ tự là ATLAS US2 → baseline US2 → baseline US1 → ATLAS US1. Quy trình là xong US2 và US1 ở một giao diện rồi mới sang giao diện kia. Ghi lại để nêu khi báo cáo.
- **Ca C3 (Chile 2/2007):** P1 bỏ sót ca này. Nhãn của C3 đến từ đợt Chile 8/2007, do ngân hàng rút tiền gửi đô la, không phải áp lực lên đồng peso. Nên nêu khi diễn giải.
- **Test:** thêm 1 test chấm lại; hai test tổng hợp cũ dùng `rescore=False` vì dữ liệu giả của chúng không phải mã nước thật. Toàn bộ test đạt: 208 (có file đáp án).

## 2026-12-09 · Kết quả mini user study, 3 người (nhánh `docs/study-results`)

- **Nhật ký** P1, P3, P5 (từ Downloads) đã chép vào `user_study/responses/` của thư mục chính, không ghi đè. P1.csv đã có sẵn và giống hệt file tải về.
- **Kết quả,** tính bằng đúng hàm của trang 11, US1 chấm lại từ đáp án:
  - US1: ATLAS 2,83/3, baseline 2,00/3; thời gian trung vị 20 và 27 giây.
  - US2: ATLAS đúng 0,33, baseline 0,75.
  - Tách theo bộ: S1 là ATLAS 3/4, baseline 8/8; S2 là ATLAS 1/8, baseline 1/4. Bộ S2 khó hơn hẳn; ATLAS gặp S2 hai lần. Trong từng bộ, baseline vẫn bằng hoặc cao hơn.
  - Theo ca: C5 bị cả 3 người bỏ sót; C8 (báo động giả) bị cả 3 người báo bất ổn.
- **Phát hiện định tính** (bạn tổng hợp):
  - US1 dễ: chỉ cần nhìn ô đỏ hoặc cao nhất.
  - US2 khó: nhiều chỉ số, không biết chỉ số nào là gì.
  - Giai đoạn tương tự không giúp: cả 5 giai đoạn đều "không" mà vẫn khủng hoảng.
  - Bản đồ PCA khó đọc.
  - Nên ghi chỉ số nào tăng là hại, giảm là lợi.
  - (P5) Cú sốc ập đến không báo trước.
- **Ghi vào:**
  - `docs/ket_qua_user_study.md`.
  - Trang 11: US1 "đọc ra đúng và nhanh" là **Đủ**; US2 "phán đoán đúng hơn" là **Chưa đạt**. Thêm mức "Chưa đạt" vào `stories.LEVELS`.
  - Báo cáo v3 mục 8.6: bảng kết quả, bảng theo bộ, phát hiện định tính, kết luận; thêm câu ở tóm tắt và 9.3. File docx dựng lại sau khi kiểm thấy bản ở thư mục chính chưa bị sửa tay.
  - Slide "Đánh giá": số liệu thật và "Người dùng nói". Bộ sinh đọc nhật ký nếu có, nếu không thì để chỗ trống. Đăng lại riêng slide này (phiên bản `1796782009-25b7`) sau khi so mã băm: deck đang đăng không có chỉnh sửa tay.
- **Test:** cập nhật hai test cũ vốn khẳng định còn dòng "Chưa đánh giá". Toàn bộ test đạt: 208, có nhật ký thật và đáp án.
- **Chưa kiểm chứng:**
  - Câu "cả ba người không chuyên" là theo lời bạn; cần xác nhận.
  - Chưa làm các cải tiến rút ra (ghi chiều tốt/xấu cho chỉ số, chế độ đọc nhanh).
  - `scripts/make_slide_deck.py` chuyển hẳn sang LF; trước đó lẫn CRLF và LF.

## 2026-12-09 · Cải tiến sau study: giải thích chỉ số bằng lời thường (nhánh `feat/plain-indicators`)

- Bạn xác nhận cả ba người tham gia đều không chuyên về kinh tế, tài chính; báo cáo đã ghi đúng như vậy.
- **Theo góp ý của người tham gia** (không biết các chỉ số là gì; nên ghi chỉ số nào tăng là hại, giảm là lợi). Làm sau khi chạy xong cả ba người, nên không ảnh hưởng kết quả study.
  - `src/crisis_atlas/viz/plain.py`: một bảng duy nhất cho mỗi chỉ số, gồm tên dễ hiểu, nghĩa bằng lời thường và chiều (tăng là xấu, giảm là xấu, hay tùy nước). Có cả Lift ("Lift thấp không có nghĩa là an toàn").
  - Tiêu đề 15 biểu đồ ở trang Baseline và 4 biểu đồ ở tab Chuỗi thời gian của Blind Replay có nhãn "↑ xấu" / "↓ xấu" / "tùy nước".
  - Cả hai trang có mục mở rộng "Các chỉ số nghĩa là gì?", dùng chung bảng để hai giao diện vẫn công bằng.
- **Xem trên trình duyệt:** 15 tiêu đề ở trang Baseline không chồng nhau, không tràn khung. Lúc đầu dùng lưới dữ liệu thì câu giải thích bị cắt; đã đổi sang bảng tĩnh để chữ tự xuống dòng.
- **Báo cáo v3 mục 8.6** thêm đoạn "Thay đổi sau study"; `docs/ket_qua_user_study.md` đánh dấu cải tiến 1 đã làm. Đã dựng lại docx sau khi kiểm bản ở thư mục chính chưa bị sửa tay.
- **Test:** thêm `tests/test_plain.py` (2 test). Toàn bộ test đạt: 210.
- **Chưa làm hoặc chưa kiểm chứng:**
  - chưa thử lại với người dùng;
  - chưa có chế độ đọc nhanh, chưa có câu cảnh báo khi căn cứ của giai đoạn tương tự yếu;
  - Module 1–4 chưa có bảng giải thích;
  - ảnh chụp cũ trong báo cáo chưa có nhãn mới.

## 2026-12-09 · Sửa slide sau user study (nhánh `fix/slides-after-study`)

- Trước khi đăng, so mã băm deck đang đăng với bản mình đăng lần trước: giống hệt, không có chỉnh sửa tay. Phiên bản đổi là do loại slide cập nhật.
- Sửa 4 slide trong `scripts/make_slide_deck.py`:
  - **craft:** thêm thẻ "Lời thường" (thêm sau study: nhãn ↑ xấu / ↓ xấu, bảng giải thích chỉ số); rút gọn chữ hai thẻ còn lại để vừa khung; thêm ý này vào ghi chú.
  - **evaluation:** thêm dòng "Sau study, theo góp ý…".
  - **limits:** "Ngoài ra" thêm "user study chỉ 3 người, đều không chuyên".
  - **end:** bước tiếp theo thêm "thử lại với người dùng chuyên môn".
- **Đo ở 1920×1080:** lần đầu craft tràn 986 px; sau khi rút gọn còn 878. Evaluation 801, limits 848, end 736.
- Đăng lại riêng 4 slide này; phiên bản mới `1796783061-29f1`.
- **Test:** `tests/test_v3_outputs.py` đạt.
- **Chưa kiểm chứng:** trình xem Slides thật có thể xuống dòng khác trang xem trước; craft còn dư 42 px.

## 2026-12-09 · Deck giữa kỳ (nhánh `feat/midterm-deck`)

- Bạn cho biết giữa kỳ cần trình bày đầy đủ trên slide, còn báo cáo cuối kỳ nộp sau. Deck cuối kỳ phủ tốt phần cuối kỳ nhưng thiếu ba mục giữa kỳ: phân loại dữ liệu, bảng chọn nhóm biểu đồ cho từng story, và tiền chú ý cùng Gestalt; phần bối cảnh cũng yếu.
- **Tạo deck mới** "CRISIS ATLAS · Slide giữa kỳ" (https://claude.ai/artifact/ERTTWUGwCXgq2tDTBgdThr), cùng kiểu chữ và màu với deck cuối kỳ. Tải 8 ảnh lên deck: 2 wireframe và 6 ảnh minh họa `item7_ex_*`.
- **13 slide theo thứ tự rubric:** bìa, bối cảnh, phân loại dữ liệu, quy trình dữ liệu, hai user story, chọn nhóm biểu đồ US1, chọn nhóm biểu đồ US2, wireframe, tiền chú ý, Gestalt, năm module (demo), tiến độ, kết.
  - Ba slide quy trình dữ liệu, hai user story và wireframe dùng lại từ deck cuối kỳ.
  - Lời thoại có thời lượng, khoảng 10 phút. Mình giả định 10 phút, bạn chưa xác nhận.
  - Số liệu lấy từ dữ liệu: 32 đợt 3σ; 1997 có 6, 2008 có 7, 14/32 ngoài làn sóng; 24 biến.
  - Bảng chọn biểu đồ, tiền chú ý và Gestalt lấy từ `stories.py`, cùng nguồn với trang 10.
- **Bộ sinh:** `scripts/make_slide_deck.py <thư mục> --midterm`. Mỗi deck có đường dẫn ảnh riêng (`BLOBS_FINAL`, `BLOBS_MID`). Deck cuối kỳ sinh ra vẫn giống hệt bản đang đăng (đã so mã băm).
- **Đo ở 1920×1080:** mọi slide nằm trong 920 px, ảnh tải đủ. Đã đăng (phiên bản `1796783752-1269`).
- **Test:** thêm một test cho deck giữa kỳ vào `tests/test_v3_outputs.py`; 5 test đạt.
- **Chưa làm:** tên, mã SV, GVHD, ngày và link app ở bìa và slide kết; chưa bấm giờ thật; trình xem Slides thật có thể xuống dòng khác trang xem trước.

## 2026-12-09 · Deck giữa kỳ: hình là chính (nhánh `feat/midterm-visual`)

- **Góp ý của bạn:** môn trực quan hóa chấm theo những gì nhìn thấy, nên slide phải tập trung vào biểu đồ. Đã lưu thành ghi nhớ cho các lần sau.
- **Xuất biểu đồ thật của app** (không có kaleido, không tải gói mới): `scripts/export_slide_figures.py` dựng 8 biểu đồ bằng chính hàm của app, phóng chữ 1,5 lần.
  - Các biểu đồ: Module 1; Module 2 kênh Fed và kênh VIX; bản đồ 10/2008; bản đồ trạng thái; Lift qua k; Module 4 nặng/nhẹ; Blind Replay Thổ Nhĩ Kỳ 2/2018.
  - Trình duyệt trong app vẽ từng biểu đồ rồi gửi PNG 2400×1350 về `scripts/slide_figure_server.py` (chỉ nghe ở localhost). Đã tải 8 ảnh lên deck giữa kỳ.
- **Làm lại 6 slide:**
  - Bối cảnh: hình Module 1 là chính, ba con số ở bên.
  - Phân loại dữ liệu: thêm cột "Trông như thế nào", vẽ mẫu mã hóa bằng đúng màu của app (marker theo pha, nét liền/đứt, thang phân kỳ, thanh từ 0, trục thời gian, bản đồ).
  - Hai user story: slide mới `m-roles`, mỗi vai kèm màn hình chính của vai đó (Module 2 kênh Fed; Blind Replay). Slide `roles` cũ đã gỡ khỏi deck giữa kỳ.
  - Chọn nhóm biểu đồ US1, US2: thay bảng bằng lưới 2 × 2, mỗi câu hỏi kèm đúng biểu đồ đó. Ô "giai đoạn tương tự" là bảng thật của Argentina 2/2018, vì nhóm biểu đồ của câu hỏi này là bảng.
  - Năm module: 5 ảnh thu nhỏ của 5 module.
- **Đo ở 1920×1080:** lần đầu bối cảnh 979 px và hai user story 967 px; đã thu nhỏ ảnh, còn 911 và 891. Mọi slide nằm trong 920 px, ảnh tải đủ. Đăng lại 6 slide và `deck.json` (phiên bản `1796784474-4064`).
- **Test:** `tests/test_v3_outputs.py` đạt.
- **Chưa kiểm chứng:** chữ trong ảnh thu nhỏ (slide năm module, ảnh 312 px) có thể khó đọc trên máy chiếu; trình xem Slides thật có thể khác trang xem trước. Deck cuối kỳ chưa làm lại theo hướng này.

## 2026-12-09 · Gộp 6 slide dự phòng vào luồng chính của deck cuối kỳ (nhánh `feat/merge-backup-slides`)

- **Yêu cầu của bạn:** thấy các slide dự phòng khá hay nên đưa vào phần chính.
- **Thứ tự mới (20 slide):** cover, quiz, roles, data, **labels**, design, fed-force, us1-who, **fed-exposure, fed-contrast, who**, **map**, us2-analogs, outcome, evidence, **fingerprint**, craft, evaluation, limits, end.
  - `labels` đứng sau `data` (nhãn EMP có đáng tin không). Ba slide Fed/VIX nối sau `us1-who` thành chuỗi "lực toàn cầu không đập đều" của vai 1. `map` đứng trước `us2-analogs` vì giai đoạn tương tự lấy từ bản đồ trạng thái. `fingerprint` (bốn làn sóng) đứng sau `evidence`.
- **Sửa trong `scripts/make_slide_deck.py`:**
  - Gộp MAIN và BACKUP thành `ORDER`; bỏ phần s6 "dự phòng"; viết lại mô tả các phần s2–s5.
  - Eyebrow "Dự phòng · …" đổi thành tên vai hoặc phần tương ứng.
  - Ghi chú của 6 slide đổi từ "Dùng khi bị hỏi" sang lời thoại chính, có thời lượng.
  - Bỏ câu "slide dự phòng nằm sau" ở slide kết.
  - Bỏ nền xám liền nhau ở `labels` (sau `data`) và `fed-exposure` (sau `us1-who`).
- **Đo ở 1920×1080:** cả 20 slide nằm trong 920 px (cao nhất 903), chân trang một dòng.
- **Đăng lại:** `deck.json`, `end`, `fed-exposure`, `fed-contrast`, `who`, `map`, `fingerprint`, `labels` (phiên bản `1796784904-e8ca`). **Không đăng đè `cover` và `evaluation`**: hai file này trên bản đã đăng khác bản script sinh (bạn đã điền bìa; evaluation có số liệu study từ máy chính).
- **Test:** `tests/test_v3_outputs.py` đạt (kiểm đúng thứ tự 20 slide, năm phần, không còn chữ "Dự phòng").
- **Chưa kiểm chứng:** thời lượng bài nói dài thêm khoảng 5 phút (6 slide × 45 giây đến 1 phút), chưa bấm giờ; nếu giới hạn thời gian chặt, cân nhắc bỏ `fed-contrast` hoặc `who`.
## 2026-12-09 · Kịch bản thuyết trình (nhánh `docs/kich-ban-thuyet-trinh`)

- **Làm gì:** soạn `docs/kich_ban_thuyet_trinh.md` cho deck cuối kỳ 20 slide, nối ghi chú từng slide thành lời nói liền mạch, kèm thời lượng, chỉ dẫn hành động, mục "nếu thiếu giờ" và bảy câu hỏi có thể gặp.
- **Nguồn số liệu:** lấy từ ghi chú trong deck (bản script sinh và bản đã đăng của slide đánh giá); không thêm số mới.
- **Chưa kiểm chứng:** thời lượng cộng từ ghi chú khoảng 15 đến 16 phút, chưa bấm giờ thật; người nói cần đọc thử và sửa theo giọng của mình. Chưa điền tên, mã sinh viên, giảng viên ở bìa.
