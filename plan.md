# CRISIS ATLAS: plan and status

Updated as work proceeds. History of what was done is in [log.md](log.md).

## 6-week plan

| Week | Work | Status |
| --- | --- | --- |
| 0 | Workspace, environment, config, Word templates | done |
| 1 | Download data, coverage check, **Gate 1** (enough monthly data? yes) | done |
| 2 | Country-month panel, EMP labels, Laeven–Valencia cross-check, effective forces | built; waiting on the L&V manual download |
| 3 | Modules 1 and 2, PCA (two modes), Neighborhood Lift, ablation B/C/D. **Gate 2:** at least about 15 episodes at 3σ? Does the map separate phases? | not started |
| 4 | Modules 3, 4, 5, linking; recruit user-study participants | not started |
| 5 | Run user study, deploy app. **Gate 3:** does the app run reliably? | not started |
| 6 | Report, slides, 2-minute video, defense rehearsal | not started |

## Week 2 steps

- [x] Config: publication lags per source, EMP rules written down
- [x] Panel: global forces, annual exposure/vulnerability/resilience with publication lag, effective forces
- [x] EMP index per country, 3σ and 2σ episodes, phases, 12-month pre-crisis flag
- [ ] Laeven–Valencia cross-check: **blocked** (IMF site refuses scripts). Stop-gap done: 18/24 known events matched at 3σ, 20/24 at 2σ
- [x] Tests for leakage rules, labels, merge rule (19 pass)
- [x] Reports: panel quality, list of episodes (`reports/`)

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

## Open questions

- Short-term debt proxy is weak in ARG, THA, ZAF: run the Fed and USD channels with and without it in the ablation.
- **Laeven & Valencia file needs a manual download** (IMF WP 2026/094, https://ideas.repec.org/p/imf/imfwpa/2026-094.html). Save it to `data/external/` and tell me the file name; I will write the cross-check. Note the 2026 paper is described as a *banking* crisis database; check it lists currency crises, otherwise the 2018 edition (1970–2017) has them.
- Per-country calibration makes thresholds very different across countries (IND low, IDN high). Alternative to try as a sensitivity: pooled σ. Not changed, because thresholds are meant to be fixed from the start.
- 3σ episodes cluster in 1997 (6) and 2008 (7); 14 of 32 are outside any defined wave. Check whether the wave list in config should be extended (e.g. 1998–99 Russia/Brazil, 2001–02 Turkey/Argentina, 2015–16, 2021–23).
