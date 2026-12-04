# CRISIS ATLAS: plan and status

Updated as work proceeds. History of what was done is in [log.md](log.md).

## 6-week plan

| Week | Work | Status |
| --- | --- | --- |
| 0 | Workspace, environment, config, Word templates | done |
| 1 | Download data, coverage check, **Gate 1** (enough monthly data? yes) | done |
| 2 | Country-month panel, EMP labels, Laeven–Valencia cross-check, effective forces | done except the L&V cross-check (needs a manual download) |
| 3 | Modules 1 and 2, PCA (two modes), Neighborhood Lift, ablation B/C/D. **Gate 2:** at least about 15 episodes at 3σ? Does the map separate phases? | built; Gate 2: episodes yes (32), phase separation weak (see below); pages not yet seen rendered |
| 4 | Modules 3, 4, 5, linking; recruit user-study participants | modules built and tested headlessly; study cases selected; recruiting is yours; not yet seen rendered |
| 5 | Run user study, deploy app. **Gate 3:** does the app run reliably? | baseline dashboard built and tested headlessly; deploy and study not started |
| 6 | Report, slides, 2-minute video, defense rehearsal | not started |

## Week 2 steps

- [x] Config: publication lags per source, EMP rules written down
- [x] Panel: global forces, annual exposure/vulnerability/resilience with publication lag, effective forces
- [x] EMP index per country, 3σ and 2σ episodes, phases, 12-month pre-crisis flag
- [ ] Laeven–Valencia cross-check: **blocked** (IMF site refuses scripts). Stop-gap done: 18/24 known events matched at 3σ, 20/24 at 2σ
- [x] Tests for leakage rules, labels, merge rule (19 pass)
- [x] Reports: panel quality, list of episodes (`reports/`)

## Week 3 steps

- [x] Config: feature groups, spaces B/C/D/G, transforms, equal group weights, Lift rules
- [x] PCA in two modes (historical full fit; blind fit to 2005, frozen)
- [x] Neighborhood Lift in the original space (historical and blind; strict-window variant)
- [x] Ablation B/C/D (+G separately, +no-FX sensitivity) with paired cluster bootstrap
- [x] Module 1 (Global Force Spectrum) and module 2 (Exposure Matrix) with shared time range and country
- [x] Tests (36 pass), headless page runs
- [ ] Look at modules 1 and 2 rendered in a browser and test box/click selection (the pane was hidden)

## Week 4 steps

- [x] Refactor Lift neighbor rules into one function; add similar-periods finder
- [x] Module 3 Economic State Space (3 layers, loading arrows, trajectory with fading tail, mode and scaling switches)
- [x] Module 4 Crisis Fingerprint (small multiples on event time, 3σ/2σ)
- [x] Module 5 Blind Replay (locked month, hidden future, analogs, answer/reveal, session log, study mode)
- [x] Linking between modules (time range, country, mode, click and open-in-replay)
- [x] Study cases selected (8, two sets) with an answer key kept out of git
- [x] Tests (60 pass), headless runs
- [ ] **Recruit 8 participants (yours).** 5 still allows a qualitative study; end of week 4 is the check
- [ ] Build the baseline time-series dashboard (same variables, same future hiding) for the user study
- [ ] Look at modules 3 to 5 rendered in a browser; try click selection and the open-in-replay button

## Week 5 steps

- [x] Baseline time-series dashboard (page 6): same variables, same window, same future hiding
- [x] Shared case / answer / reveal / log code for both interfaces
- [x] Participant code, 2 × 2 plan in config, only the planned set offered per interface; log has participant and interface
- [x] Tests (76 pass)
- [ ] Look at the baseline page and page 5 rendered in a browser (the pane was hidden)
- [ ] Dry run of the whole protocol on one person (about 20 minutes), then fix wording
- [ ] Script to summarize `user_study/responses/*.csv` (descriptive only: means, dot plots, quotes; no significance claims)
- [ ] Deploy the app publicly (Gate 3) and make a 2-minute backup video

## Gate 2 assessment

- **Episodes:** 32 at 3σ (20 from 2006) against the ~15 warning level: pass.
- **Does the map separate phases?** Weakly. 2D PCA keeps 33–35% of variance (trustworthiness 0.78–0.79). Pre-crisis months overlap normal months; crisis/post months sit toward the edges. Lift AUC is 0.52–0.64. Per the proposal's fallback, higher components and Lift in the original space were checked: they add little.
- **D vs B:** D beats B in every variant, but all bootstrap intervals include 0 and C ≥ D. Report as an initial, uncertain signal; do not claim more.
- Proposal says to keep going rather than conclude from the 2D map, so weeks 4+ continue; the finding goes into the report as is.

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

## Open questions

- Short-term debt proxy is weak in ARG, THA, ZAF: run the Fed and USD channels with and without it in the ablation.
- **Laeven & Valencia file needs a manual download** (IMF WP 2026/094, https://ideas.repec.org/p/imf/imfwpa/2026-094.html). Save it to `data/external/` and tell me the file name; I will write the cross-check. Note the 2026 paper is described as a *banking* crisis database; check it lists currency crises, otherwise the 2018 edition (1970–2017) has them.
- Per-country calibration makes thresholds very different across countries (IND low, IDN high). Alternative to try as a sensitivity: pooled σ. Not changed, because thresholds are meant to be fixed from the start.
- **The proposal's "2013 Fed tightening" example does not exist in the Fed funds series** (flat, monthly change within ±0.04). Options: (a) tell the defense story with 2022 (8 months of ≥0.2-point rises) or 2004–06 and 2018; (b) add the change in the 10-year Treasury yield (FRED) or a shadow rate as the Fed force, which does capture the 2013 taper tantrum. (b) changes the force definition, so it needs your decision.
- Modules 1 to 5 are tested headlessly only; open them in a browser and try box/click selection, the map click, and the Module 3 to Module 5 button.
- **Baseline fairness limit:** ATLAS's similar-periods table and Lift draw on other countries' histories; the baseline shows only the case country's own series plus global series. That is part of what is being compared, but a committee could call it unfair. A stronger baseline would let the viewer switch to other countries' series up to the locked month (anonymized). Not built; your call.
- **Deploying:** `data/` is git-ignored, so a hosted copy needs either the processed files shipped with it or a build step; the raw download cannot run on a typical free host if it depends on the IMF and BIS endpoints. Decide where to host before building (Streamlit Community Cloud needs the repo on GitHub).
- **User study:** the case file `user_study/cases.csv` lists country and month in plain text; hiding is only in the app. The baseline dashboard is not built. Paper forms (docs/03_User_study.docx) need the case codes C1 to C8 filled in; I did not touch the Word file to avoid overwriting your edits.
- **Fingerprint:** at 3σ the 2013, 2018, 2020 and 2022 panels are 1 to 2 episodes. The proposal's "1997 builds slowly, 2020 collapses at once" is not visible in the effective-force pressure. Decide whether to present the fingerprint with 2σ, or show another metric as the headline.
- 3σ episodes cluster in 1997 (6) and 2008 (7); 14 of 32 are outside any defined wave. Check whether the wave list in config should be extended (e.g. 1998–99 Russia/Brazil, 2001–02 Turkey/Argentina, 2015–16, 2021–23).
