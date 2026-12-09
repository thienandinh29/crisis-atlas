# CRISIS ATLAS: plan and status

Updated as work proceeds. History of what was done is in [log.md](log.md).

## 6-week plan

| Week | Work | Status |
| --- | --- | --- |
| 0 | Workspace, environment, config, Word templates | done |
| 1 | Download data, coverage check, **Gate 1** (enough monthly data? yes) | done |
| 2 | Country-month panel, EMP labels, Laeven–Valencia cross-check, effective forces | done; L&V 2018 (currency) and 2026 (banking) compared descriptively, see below |
| 3 | Modules 1 and 2, PCA (two modes), Neighborhood Lift, ablation B/C/D. **Gate 2:** at least about 15 episodes at 3σ? Does the map separate phases? | built; Gate 2: episodes yes (32), phase separation weak (see below); seen rendered 2026-12-05; VIX channel fixed and wave rule changed 2026-12-05 (see Gate 2) |
| 4 | Modules 3, 4, 5, linking; recruit user-study participants | modules built and tested headlessly; study cases selected; recruiting is yours; modules 3, 4, 5 seen rendered 2026-12-05 |
| 5 | Run user study, deploy app. **Gate 3:** does the app run reliably? | baseline dashboard built and tested headlessly; deploy and study not started |
| 6 | Report, slides, 2-minute video, defense rehearsal | report draft v2 written (`docs/01_Bao_cao_do_an_v2.docx`, red [CẦN ĐIỀN] marks are yours), defense script draft `docs/kich_ban_bao_ve_v2.md`, study protocol `user_study/protocol_us1_us2.md`; slide deck draft (13 slides, 2026-12-06): https://claude.ai/artifact/NouPxMkS6wcWDeQgZ8Dgbz, rebuilt by `scripts/make_slide_deck.py`; video and rehearsal not started |

## Week 2 steps

- [x] Config: publication lags per source, EMP rules written down
- [x] Panel: global forces, annual exposure/vulnerability/resilience with publication lag, effective forces
- [x] EMP index per country, 3σ and 2σ episodes, phases, 12-month pre-crisis flag
- [x] Laeven–Valencia comparison (2026-12-06): the 2026 file is a **banking**-crisis database by year, so it does not validate the currency labels; descriptive result in `reports/laeven_valencia_check.md` (9/10 banking crises have a 3σ EMP onset within ±1 year; 7/32 EMP 3σ episodes have a banking crisis nearby). Stop-gap kept: 18/24 known events matched at 3σ, 20/24 at 2σ. **2018 edition (currency crises, years, to 2017) compared 2026-12-06, same ±1 year rule:** 9/13 L&V currency crises have a 3σ EMP onset nearby (11/13 with 2σ; BRA 2015 and ZAF 2015 have none at either threshold); only 8/24 EMP 3σ onsets up to 2017 have an L&V crisis nearby, 9 of the 16 others in India and Chile (L&V lists none for them); `reports/laeven_valencia_currency_check.md`. Two analysis doubts, not fixed, in the log and the open questions below
- [x] Tests for leakage rules, labels, merge rule (19 pass)
- [x] Reports: panel quality, list of episodes (`reports/`)

## Week 3 steps

- [x] Config: feature groups, spaces B/C/D/G, transforms, equal group weights, Lift rules
- [x] PCA in two modes (historical full fit; blind fit to 2005, frozen)
- [x] Neighborhood Lift in the original space (historical and blind; strict-window variant)
- [x] Ablation B/C/D (+G separately, +no-FX sensitivity) with paired cluster bootstrap
- [x] Module 1 (Global Force Spectrum) and module 2 (Exposure Matrix) with shared time range and country
- [x] Tests (36 pass), headless page runs
- [x] Look at modules 1 and 2 rendered in a browser and test box selection (done 2026-12-05; click on a module 2 cell not tried)

## Week 4 steps

- [x] Refactor Lift neighbor rules into one function; add similar-periods finder
- [x] Module 3 Economic State Space (3 layers, loading arrows, trajectory with fading tail, mode and scaling switches)
- [x] Module 4 Crisis Fingerprint (small multiples on event time, 3σ/2σ)
- [x] Module 5 Blind Replay (locked month, hidden future, analogs, answer/reveal, session log, study mode)
- [x] Linking between modules (time range, country, mode, click and open-in-replay)
- [x] Study cases selected (8, two sets) with an answer key kept out of git
- [x] Tests (60 pass), headless runs
- [ ] **Recruit participants (yours).** Decided 2026-12-08: about 3 people (P1, P3, P5) plus an author walkthrough; reported as qualitative
- [x] Build the baseline time-series dashboard (same variables, same future hiding) for the user study (done in week 5, page 6)
- [x] Look at modules 3 to 5 rendered in a browser (done 2026-12-05; open-in-replay button works; map click on Module 2 tried 2026-12-08: selects the country, heatmap row and outline follow; the first click sometimes only shows the tooltip)

## Week 5 steps

- [x] Baseline time-series dashboard (page 6): same variables, same window, same future hiding
- [x] Shared case / answer / reveal / log code for both interfaces
- [x] Participant code, 2 × 2 plan in config, only the planned set offered per interface; log has participant and interface
- [x] Tests (76 pass)
- [x] Look at page 5 rendered in a browser (done 2026-12-05). Baseline page 6 looked at 2026-12-08: all 15 small charts and the answer row render
- [ ] Dry run of the whole protocol on one person (about 20 minutes), then fix wording
- [x] Script to summarize `user_study/responses/*.csv` (descriptive only): `study.summarize_responses` plus page 11. Dry run 2026-12-08 with 3 fake participants driven through pages 5 and 6 matched a hand count; fake files deleted
- [ ] Deploy the app publicly (Gate 3) and make a 2-minute backup video. Packaging done 2026-12-06 (`scripts/package_app.py`, guide `docs/trien_khai.md`); putting it on Streamlit Community Cloud needs the user's accounts

## Gate 2 assessment

- **Episodes:** 32 at 3σ (20 from 2006) against the ~15 warning level: pass.
- **Does the map separate phases?** Weakly. 2D PCA keeps 33–35% of variance (trustworthiness 0.78–0.79). Pre-crisis months overlap normal months; crisis/post months sit toward the edges. Lift AUC is 0.52–0.64. Per the proposal's fallback, higher components and Lift in the original space were checked: they add little.
- **D vs B:** D beats B in every variant, but all bootstrap intervals include 0 and C ≥ D. Report as an initial, uncertain signal; do not claim more.
- Proposal says to keep going rather than conclude from the 2D map, so weeks 4+ continue; the finding goes into the report as is.
- **Update 2026-12-05 (ka_open + next-onset wave rule, main):** historical 3σ gaps are B −0.26, C +0.15 and D +0.01. C − B is +0.41 with both bootstrap lower bounds above +0.07. D − B is +0.27 with lower bounds +0.0252 (episode) and +0.0047 (wave), and the small gap for D means the negative gap for B accounts for most of this contrast. Both D − C intervals include 0. In blind mode, D − B is +0.18 and both intervals include 0. Under the calendar sensitivity rule, D − B is +0.22 and both intervals include 0. Full tables in `reports/ablation.md`.

## Decisions made (and where)

| Decision | Why | Where |
| --- | --- | --- |
| Start 1995-01, all 12 countries kept | Gate 1: complete monthly FX and reserves | `config/settings.yaml` |
| Short-term debt for KOR, MYS, CHL from BIS bank claims | WDI has no figure | `config/sources.yaml` |
| ARG inflation from GDP deflator | no CPI before 2017 | `config/sources.yaml` |
| Private credit series `FD.AST.PRVT.GD.ZS` | complete for 12 countries | `config/sources.yaml` |
| Publication lags: WDI 12, BIS-composite 12, Chinn–Ito 18 months | conservative, no vintage data to check | `config/settings.yaml` |
| EMP threshold = country mean + k·sd of EMP over 1995-01..2005-12, one-sided | one label for both modes, no dependence on data after 2005 | `config/settings.yaml` |
| Episodes before 1995 kept only as phase context (BRA, MEX, TUR 1994) | MEX 12/1994 crisis months fall in Jan–Mar 1995 | `labels/emp.py` |
| `y12` is NaN for the last 12 months | the future window is not observed | `labels/emp.py` |
| Stop-gap check uses a hand-written list of 24 known events | L&V not downloadable; list fixed before seeing results | `config/known_episodes.yaml` |
| Transforms before z-score (asinh inflation/GPR, log1p FX/reserves changes), clip ±5 | inflation reaches 2076%; heavy tails would dominate PCA and distances | `config/settings.yaml` |
| Equal weight per group (C, V, R); each group's columns scaled by 1/sqrt(n) | "each group weighted equally" in the ablation | `analysis/spaces.py` |
| Space G = 4 common global forces (GPR left in C) | G must be identical across countries in a month | `config/settings.yaml` |
| Lift pool = normal + pre months with known outcome; crisis/post excluded | those months are not "normal" | `config/settings.yaml` |
| Blind Lift uses only neighbors with month_j + 12 <= month_x, π likewise | outcome of j must be known at x | `analysis/lift.py` |
| Ablation metric = Lift at pre months minus Lift at normal months (+ descriptive AUC), mean over k | mean Lift over all rows is about 1 by construction | `analysis/ablation.py` |
| Time range = two sliders (from, to) + chart box-select, shared across pages | a single select_slider cannot hold a range | `viz/ui.py` |
| Similar periods = best match per country, from months with known outcome | compare across countries, not consecutive months of one country | `analysis/replay.py` |
| Study false alarms chosen by recent stress (max EMP/threshold in last 12 months), not by Lift | picking by Lift biased the set against the new interface | `scripts/select_cases.py` |
| Study cases: up to 2 per country (36 months apart); Argentina 2015-12 removed from the "famous" list | only 2 true cases existed with one per country | `config/settings.yaml` |
| Study mode hides country, year, hover and legend; relative months on axes | participants must not identify the case | `viz/replay.py`, `viz/map.py` |
| Baseline = 15 raw-variable line charts, same 60-month window and rows as ATLAS | "same variables, same period, same future-hiding rule; only presentation differs" | `analysis/baseline.py` |
| One shared UI module for case, question, confidence, reveal, log | the two interfaces cannot differ in anything but the display | `viz/replay_ui.py` |
| 2 × 2 design stored in config; the app offers only the planned set per interface | prevents the coordinator picking the wrong set | `config/settings.yaml`, `analysis/study.py` |
| Chinn–Ito openness = `ka_open` (0–1), not `kaopen` (−1.9..+2.3) | `kaopen` is negative for closed economies, so VIX × kaopen fell when VIX rose; only this channel changed (user decision 2026-12-05) | `features/panel.py`, `config/sources.yaml` |
| **Main same-wave rule = wave of the NEXT ONSET** (historical); calendar-wave rule kept as a **sensitivity** | The calendar rule tags pre-crisis months that fall before a wave window (e.g. KOR 1996-12 before the 1997 wave) as "none", so they keep same-month neighbors from other countries heading into the same crisis; the strict variant (all countries ±6 months excluded) cuts D's own Lift gap from about +0.16 to +0.01 to +0.04, which suggests same-time neighbors lifted the historical numbers (B falls too, so D − B itself stays about +0.2). Row wave = wave of the next onset within 12 months if it lies in a wave, else the calendar wave. (user decision 2026-12-05) | `config/settings.yaml` (`lift.wave_rule`), `analysis/lift.py` |
| Blind mode: the query's wave stays the calendar wave; neighbors use their own next-onset wave | The query's own next onset is future information; a neighbor j has j + 12 <= t, so its onset is already observed | `analysis/lift.py` |
| Module 1 shows 12-month changes for Fed, USD, oil; the transmission matrix keeps monthly changes | Monthly changes look like a barcode and hide build-up; the proposal's matrix uses monthly changes of the forces | `features/panel.py` |
| Reveal text for months already inside an episode: "belongs to the episode that began in month X" | Those months have y12 = 0 but EMP can exceed again inside the same episode | `viz/replay_ui.py` |
| No further analysis before the defense: pooled σ, cumulative 12-month depreciation label, extended wave list, stronger baseline, ablation with/without short-term debt, 10-year yield as the Fed force are all left out and listed as limitations | Each would change a definition or a result after the numbers were seen (user decision 2026-12-06) | `docs/kich_ban_bao_ve_v2.md` section 3, `scripts/report_v2.py` 7.2 |
| Defense script = `docs/kich_ban_bao_ve_v2.md`; the Word file `docs/04_Kich_ban_bao_ve.docx` is not used | v2 matches the current numbers (user decision 2026-12-06) | `docs/kich_ban_bao_ve_v2.md` |
| Module 4 default stays 3σ; new mode "Nặng vs chỉ vượt 2σ": heavy = 3σ episodes, mild = 2σ episodes whose onset..end overlaps no 3σ episode of the same country (`fingerprint.mild_overlap_tolerance_months: 0`); medians smoothed for display only (`fingerprint.smooth_months: 3`) | Overlaying 3σ on 2σ would compare nested sets (7 of 8 2σ episodes in 2008 are also 3σ), so agreement would be mechanical; disjoint groups make agreement evidence. CLAUDE.md keeps 3σ as the main label (user decision 2026-12-06) | `config/settings.yaml`, `analysis/fingerprint.py`, `viz/fingerprint.py`, page 4 |
| Defense Fed story = 2017–18 (main), 2022–23 (contrast); the Fed force definition is unchanged (no 10-year yield) | 2017-06 → 2018-08 the Fed rate rose only 1.04% → 1.91%, yet in every hike month ARG and TUR are the two darkest Fed cells in module 2, and both have a 3σ onset in 2018-08 (ZAF 2σ the same month); 2022–23 is the largest rise in 30 years with the same exposure order, but only CHL 2022-06 and ARG 2023-12 at 3σ. Descriptive coincidence, not causation (user decision 2026-12-06) | `docs/kich_ban_bao_ve_v2.md`, `tests/test_defense_v2.py` |

## Open questions

- CLOSED 2026-12-06 (user: no more analysis, list as a limitation; see `docs/kich_ban_bao_ve_v2.md` section 3 and report v2 7.2). Short-term debt proxy is weak in ARG, THA, ZAF: run the Fed and USD channels with and without it in the ablation.
- ~~**Laeven & Valencia file needs a manual download**~~ DONE 2026-12-06 for both editions (see the Week 2 steps).
- **L&V 2018 mismatches, diagnosed with charts 2026-12-06 (page 12 "Đối chiếu nhãn", `docs/case_doi_chieu_nhan_LV.md`); labels unchanged.** Four kinds, all from definitions, no computation error found: gradual depreciation not crossing a monthly threshold (ARG 2013, BRA 2015, TUR 1996, ZAF 2015); small per-country threshold (India 6, Chile 2, ZAF 1); reserve-driven onsets (7/32; Chile 2007-08 is a one-month 15% reserve drop with a flat exchange rate, **data not yet checked**); 2008-10 rises that L&V's yearly rule does not record. **Done 2026-12-06 (user chose 1 and 2):** (1) case in the report v2 (3.4, limits) and the defense script; (2) Chile's reserves checked: the August 2007 drop is in the raw IMF series, inside alternating ±10-15% monthly swings with a flat exchange rate, most likely a non-market move, cause not verified (page 12 section 4). **Closed 2026-12-06, not done (limitation):** (3) pooled-σ sensitivity, (4) cumulative 12-month depreciation as a second sensitivity label; changing the σ calibration is not recommended (post hoc). Original note: BRA 2015 and ZAF 2015 are L&V currency crises with no EMP episode at 3σ or 2σ; India (6 onsets, threshold 0.06) and Chile (3) have 3σ onsets but no L&V currency crisis in 1995-2017.
- CLOSED 2026-12-06 (user: no more analysis, list as a limitation; see `docs/kich_ban_bao_ve_v2.md` section 3 and report v2 7.2). Per-country calibration makes thresholds very different across countries (IND low, IDN high). Alternative to try as a sensitivity: pooled σ. Not changed, because thresholds are meant to be fixed from the start.
- ~~**The proposal's "2013 Fed tightening" example does not exist in the Fed funds series**~~ DECIDED 2026-12-06: option (a), 2017–18 main and 2022–23 contrast (see decisions table). (flat, monthly change within ±0.04). Options: (a) tell the defense story with 2022 (8 months of ≥0.2-point rises) or 2004–06 and 2018; (b) add the change in the 10-year Treasury yield (FRED) or a shadow rate as the Fed force, which does capture the 2013 taper tantrum. (b) changes the force definition, so it needs your decision.
- Modules 1 to 5 were seen in a browser on 2026-12-05 (box select, open-in-replay button); the map click and page 6 are still untried.
- CLOSED 2026-12-06 (user: no more analysis, list as a limitation; see `docs/kich_ban_bao_ve_v2.md` section 3 and report v2 7.2). **Baseline fairness limit:** ATLAS's similar-periods table and Lift draw on other countries' histories; the baseline shows only the case country's own series plus global series. That is part of what is being compared, but a committee could call it unfair. A stronger baseline would let the viewer switch to other countries' series up to the locked month (anonymized). Not built; your call.
- **Deploying (packaging DONE 2026-12-06, hosting is yours, see `docs/trien_khai.md`):** `data/` is git-ignored, so a hosted copy needs either the processed files shipped with it or a build step; the raw download cannot run on a typical free host if it depends on the IMF and BIS endpoints. Decide where to host before building (Streamlit Community Cloud needs the repo on GitHub).
- **User study:** the case file `user_study/cases.csv` lists country and month in plain text; hiding is only in the app. The baseline dashboard is not built. Paper forms (docs/03_User_study.docx) need the case codes C1 to C8 filled in; I did not touch the Word file to avoid overwriting your edits.
- ~~**Fingerprint:**~~ DECIDED 2026-12-06: 3σ stays the default; a third option "Nặng vs chỉ vượt 2σ" compares 3σ episodes with 2σ episodes that overlap no 3σ episode of the same country (disjoint groups), see decisions table. Original note: at 3σ the 2013, 2018, 2020 and 2022 panels are 1 to 2 episodes. The proposal's "1997 builds slowly, 2020 collapses at once" is not visible in the effective-force pressure. Decide whether to present the fingerprint with 2σ, or show another metric as the headline.
- CLOSED 2026-12-06 (user: no more analysis, list as a limitation; see `docs/kich_ban_bao_ve_v2.md` section 3 and report v2 7.2). 3σ episodes cluster in 1997 (6) and 2008 (7); 14 of 32 are outside any defined wave. Check whether the wave list in config should be extended (e.g. 1998–99 Russia/Brazil, 2001–02 Turkey/Argentina, 2015–16, 2021–23).
- ~~**Fix needed (review 2026-12-05): VIX × Chinn–Ito has the wrong sign for closed economies.**~~ DONE 2026-12-05 (see decisions table). `kaopen` runs about −1.9 to +2.3, so for IND, THA, TUR, ZAF the effective force falls when VIX rises (Oct 2008 is deep blue for them in module 2). Proposed fix: use the 0–1 `ka_open` column, then rebuild panel, analysis and the case Lift values, and re-check the ablation. Changes reported numbers, so it needs your go-ahead.
- ~~**Same-wave exclusion is by calendar month.**~~ DECIDED 2026-12-05: next-onset wave is main, calendar is sensitivity (see decisions table). Pre-crisis months before a wave window (e.g. KOR 1996-12 before the 1997 wave starts 1997-01) are tagged "none" and can take same-month neighbors from other countries heading into the same crisis. The strict variant (D +0.16 → +0.01) suggests this drives the historical D result. Option: tag each pre month with the wave of its next onset (already computed in `next_onset`) and exclude on that. Your call, since the proposal only says "cùng làn sóng".
- DONE 2026-12-05 (12-month changes): Module 1 drew Fed, USD and oil as monthly changes, which look like a barcode; the proposal's "lực tích tụ" reads better with a 12-month change or level for display (the transmission matrix can keep monthly changes).
- DONE 2026-12-05 (page 7): the proposal's before/after section (12 overlaid exchange-rate lines next to module 2).
- DONE 2026-12-05: free-mode reveal said "EMP không vượt ngưỡng 3σ" whenever no new onset follows, which is wrong for 7 crisis-phase months 2006–2023 where EMP exceeds again within the same episode. Study cases are not affected.
- DONE 2026-12-05: `config/sources.yaml` said Chinn–Ito 2024 carries 2023 forward (moot with the 18-month lag); no `.python-version`, so uv may pick 3.12 while CLAUDE.md says 3.11; `.claude/launch.json` fixes port 8501, so a preview fails if another app holds it.
- Module 4: the x-axis title crowds the bottom tick labels and legend (cosmetic, not fixed).
- Page 6 (baseline) not looked at in a browser yet.

## Plan for the rebuild (2026-12-05, written before re-running) · DONE except step 5 (L&V file missing)

1. `ka_open` for the VIX channel only. Interim run done with the OLD calendar rule (kept in the scratchpad for comparison): D − B at 3σ moved from +0.21 to +0.22 (historical) and from +0.22 to +0.17 (blind), all bootstrap intervals still include 0; study cases unchanged (labels do not depend on features).
2. Wave rule `onset` becomes the main rule; `calendar` is a sensitivity. Ablation tables (B/C/D, 3σ and 2σ, historical and blind) and cluster bootstrap are reported for both rules.
3. Rebuild panel, state space, Lift, ablation, study cases (check `cases.csv` is unchanged).
4. Module 1 on 12-month changes; reveal wording; new page 7 "Before / After".
5. `reports/emp_episode_list.csv` (country, onset, length) and a Laeven & Valencia comparison script. **The L&V file is not on this machine** (not in `data/external/`, not in Downloads), so the comparison cannot run yet.
6. `.python-version` (3.11), `config/sources.yaml`, `.claude/launch.json` port.
- **Repo made PRIVATE 2026-12-05 until the user study is done.** Before that it was public for a short time (no forks or stars seen). Original note: `user_study/cases.csv` (country and month of the 8 study cases) and `reports/emp_episodes.csv` are now public, so anyone who finds the repo can work out the answers. If participants might see it, make the repo private until the study is done (`gh repo edit thienandinh29/crisis-atlas --visibility private --accept-visibility-change-consequences`) or move the case list out of git.

## Rubric work on branch `feat/rubric` (started 2026-12-05)

Goal: cover the course rubric (mid-term 1.1–1.3, final 2.1–2.3) without changing the analysis. Fixed and **not to be changed**: EMP labels, σ, panel, Lift, ablation, the neighbor rule, the chosen study cases. New charts read only existing data (`data/processed/`, `reports/*.csv`, `data/raw` for the missing-data view). Any doubt about the analysis goes into `log.md` and stops the work until the user answers. One commit per item, no push. Things only the user can do are in [dolater.md](dolater.md).

User stories (verbatim from the user):
- **US1 (strategic):** "Là giám đốc rủi ro của một quỹ đầu tư vào thị trường mới nổi, tôi muốn xem ngoại lực toàn cầu đang tích tụ ở đâu và nước nào phơi nhiễm nhiều nhất để quyết định giảm tỷ trọng ở những thị trường dễ tổn thương trước khi áp lực bùng phát." → Module 1, Module 2, map.
- **US2 (analyst):** "Là chuyên viên phân tích rủi ro quốc gia, tôi muốn so sánh trạng thái hiện tại của một nước với các giai đoạn lịch sử tương tự và xem chúng đã kết thúc ra sao để viết báo cáo cảnh báo có căn cứ." → Module 3, Module 4, Module 5.

| # | Rubric | Item | Status |
| --- | --- | --- | --- |
| 0 | | Branch, plan, log of PR #1 merge, dolater.md | done `911a635` |
| 1 | 2.1 | Colors in HSL (blue–orange diverging, 4 phase colors with distinct lightness + marker/dash backup), `scripts/check_palette.py` (Machado 2009 + grayscale), contrast fixes | done `1026784` |
| 2 | 2.1 | Data-ink pass on every module; 3 more before/after pairs | done `8d192b2` |
| 3 | 1.1, 2.3 | Page "Dữ liệu & dữ liệu thiếu": variable taxonomy, pipeline diagram, missing-data heatmap (present / substituted / not yet published / truly missing) | done `42a230f` |
| 4 | 2.2 | EMP distributions (12 small multiples); Lift distribution pre vs normal for B, C, D | done `f925f9e` |
| 5 | 2.2 | Forest plot from `ablation_bootstrap.csv`; Lift error bars over k in Module 3 | done `9858447` |
| 6 | 2.3 | Offline choropleth (Natural Earth 110m GeoJSON in repo) on the Module 2 page, linked to the heatmap | done (see log) |
| 7 | 1.2, 1.3 | Page "User Stories & wireframe", wireframe PNGs, pre-attentive and Gestalt list with screenshots | done (see log) |
| 8 | 2.3 | US1 tasks in the study (baseline gets a 12-country line chart), page "Đáp ứng User Stories", Module 3 click fix | done (see log) |
| 9 | | `docs/rubric_mapping.md`; `make_docs.py` writes `docs/01_Bao_cao_do_an_v2.docx` only | done (see log) |

Decisions taken with the user (2026-12-05):

| Decision | Why |
| --- | --- |
| Bundle Natural Earth 110m country GeoJSON (public domain) | Plotly's default world map loads from cdn.plot.ly and is blank offline |
| Save row-level Lift for B, C, D from the same ablation run (`data/processed/lift_rows.csv`); reports must stay byte-identical | Only D's row-level Lift was saved; B and C were only summarized |
| `make_docs.py` writes a new file `docs/01_Bao_cao_do_an_v2.docx`; the six existing Word files are not touched | Re-running would overwrite any hand edits |
| US1 tasks: the baseline shows a 12-country line chart of the same channel, same future hiding; answers computed from the panel, kept out of git | The baseline otherwise cannot answer a 12-country comparison |
| Histogram "calibration period" = 1995–2005 months stacked in a separate shade | A histogram has no time axis |
| Map month = a month slider inside the shared time range (default: last month) | Module 2 uses a range, a map needs one month |

### Rà soát trước khi nộp (2026-12-06)

- [x] Lưu một CSV cuối phiên và loại câu trả lời trùng khi gộp.
- [x] Chuẩn hóa US1 đến tháng được hỏi và kiểm tra lại top 3.
- [x] Đồng bộ cách diễn giải bootstrap trong báo cáo và kịch bản.
- [x] Đóng gói theo phương án (c) đã chọn (2026-12-06): `scripts/package_app.py` dựng bản `public` (không có danh sách ca và đáp án) và bản `study` (zip, có danh sách ca, đáp án chỉ khi `--with-keys`). Hướng dẫn ở `docs/trien_khai.md`.
- [ ] Đưa bản public lên Streamlit Community Cloud qua một repo riêng chỉ chứa gói (bạn làm, cần tài khoản GitHub và Streamlit). Repo chính vẫn không chứa dữ liệu.

## 2026-12-08 self-checks

- [x] Study pipeline dry run: P1, P3, P5 counterbalance shows the right sets on both pages; log CSV -> page 11 summary matches a hand count
- [x] Baseline page and Module 2 map click looked at in the browser
- [x] Packages rebuilt at 6ba9e33 (public, study zip); package tests pass; zip copied to `dist/` of the main checkout
- [x] Chile 8/2007 reserves cause found (central bank bulletin Nov 2007, p. 99): banks withdrew dollar deposits at the central bank, no FX sales. Recorded in the case doc and defense Q&A
- [x] Chapter 2 sources and manual-download dates reviewed: `docs/ra_soat_nguon.md` (Word file not touched)
- Decided 2026-12-08: the EMP is the two-component Kaminsky-Lizondo-Reinhart (1998) form; interest rates left out because monthly market rates in emerging markets are often missing or administered (two review papers, KLR full text not read). Wording in `docs/ra_soat_nguon.md` 1.1 and a defense Q&A row; adding rates stays a limitation, not run

## 2026-12-08 evaluation without 8 people

- [x] Decision: combined route. Author cognitive walkthrough (`docs/danh_gia_walkthrough.md`) now, about 3 real participants later
- [x] Fixed before any participant: practice code P0 (config `user_study.practice`, excluded from results); no study item shown before a code is entered; sidebar country/time controls hidden in study mode
- [x] Participant guide with glossary and coordinator checklist in `user_study/materials/`
- [x] Ran with 3 people (P1, P3, P5) 2026-12-09; results in `docs/ket_qua_user_study.md`, page 11 levels, report v3 section 8.6, evaluation slide

## 2026-12-08 user stories by role (US1 first)

- [x] Reading of rubric 2.3 agreed: judge each story from the user's role (what they can do with the data, whether the app meets their need), one role at a time; user study is supporting evidence
- [x] US1 walk found the core gap: Modules 1 and 2 ignored Blind Replay mode (future months, full-history z), so the risk director could not stand at a month and decide before the pressure. Fixed: in Blind mode both stop at the month you stand on, z frozen to calibration_end
- [x] US1 watchlist under the Module 2 map: trailing 12-month positive pressure per channel, ranked by number of channels in the top 3 (config `us1_watch`)
- [x] Page 11 role scenario for US1, computed from data: 2018-02 list TUR, KOR, CHL, ARG, ZAF (TUR, ARG 3σ in 2018-08; ZAF 2σ); 2022-03 list misses CHL (3σ 2022-06)
- [x] US2 role (analyst) 2026-12-09: Module 3 Blind mode leaked the future (all points to 2024 and the current month's phase, e.g. "Tiền khủng hoảng" for TUR 2018-02); fixed with `data.state_space_as_of`. Analog table now says how each analog ended (months to onset, peak EMP/threshold in the next 12 months, all before t). Evidence note download (Markdown) in Blind Replay free mode. Page 11 US2 role scenario: the analyst checks the 5 countries of the US1 list with a rule set beforehand (warn if the whole Lift range over k is above 1, config `us2_role`): 2018-02 warns ARG (hit), misses TUR; 2022-03 warns none, none had 3σ

## 2026-12-09 frame v3 for slides and report

- [x] Frame v3 written: `docs/khung_v3_slide_bao_cao.md`. One storyline told through the two roles; 14 slides (10 minutes) plus 5 backup slides; report in 9 chapters ordered by the rubric (mid-term, then final), each rubric item placed
- [x] Slide deck rebuilt to frame v3 and republished 2026-12-09 (version 1796758523-86a1): 14 main + 6 backup slides; no hand edits existed (hashes matched)
- [ ] Defense script v3 following the 14 slides
- [x] Report v3: `scripts/report_v3.py` -> `docs/01_Bao_cao_do_an_v3.docx` (refuses to overwrite without --force); v2 untouched
- [ ] Retake the 5 new screenshots listed in the frame
- [x] Confirmed 2026-12-09: all three participants are non-specialists
- [x] Post-study change: plain-language indicator guide (`viz/plain.py`), direction tags on time-series titles (baseline page, Blind Replay series tab), same guide table on both pages; noted in report v3 8.6 as made after the study
- [ ] Not done: quick-read mode for non-specialists; warning text when analog evidence is weak

## 2026-12-09 mid-term deck

- [x] Separate mid-term deck (https://claude.ai/artifact/ERTTWUGwCXgq2tDTBgdThr), 13 slides, rubric 1.1–1.3: context, data classification, pipeline, two user stories, chart choice per story (2 slides), wireframes, preattentive, Gestalt, modules demo, progress; built by `make_slide_deck.py --midterm`; final deck unchanged
- [ ] User: fill name, student id, lecturer, date and app link on the cover and end slides; check the 10-minute timing
- [x] Mid-term deck reworked chart-first 2026-12-09 (user: visualization course, show charts): real app charts exported at 2400×1350 via `scripts/export_slide_figures.py` + browser; context, user stories, chart choice (2×2 grids), modules and data-type swatches now lead with visuals
- [x] Slide dự phòng của deck cuối kỳ đã nhập vào luồng chính 2026-12-09 (20 slide, 5 phần, không còn mục dự phòng)
- [x] Kịch bản thuyết trình cuối kỳ: `docs/kich_ban_thuyet_trinh.md` (20 slide, khoảng 15–16 phút) 2026-12-09
