# AI log

Three records in one file: how you used AI, what the critic found, and your examiner practice. Add
rows as you go; the rubric (criterion 5) looks for this file.

## 1. AI use
One row per meaningful use, as the syllabus requires. It also shows which parts you need to be able
to explain at the demo.

| Date | Who | Tool and model | What we asked | What we kept or changed | How we checked it |
|---|---|---|---|---|---|
| 2026-11-25 | Xhuliano Marku | Claude (Sonnet 5.5) | Help choosing a small app scope that fits the rubric, and independent reference values for the put payout tests | Kept: the question (baseline choice vs strike, payout and hedge). Two of the reference values were given wrong (swapped) and corrected later, see the Copilot Agent row | Reference values computed outside our code, then compared with the formula in pricing.py (pytest) |
| 2026-11-25 | Xhuliano Marku | GitHub Copilot, Auto (Plan mode) | Plan the app and list assumptions and test limits | Changed: Copilot pointed out that strike = baseline with one shared sigma makes all three expected payouts equal, so we added a separate "assumed true expected winter HDD" input | Read the plan against RUBRIC.md; added a test with strike different from the mean |
| 2026-11-27 | Xhuliano Marku | Claude (Sonnet 5.5) | Build data/philadelphia_winter_hdd.csv from the Penn State monthly HDD table for Philadelphia airport (32 winters, Nov-Mar) | Kept at the time, then deleted: the CSV had 31 of 32 winters wrong (see the data correction row below) | Tests recomputed the means from the CSV rows, but the CSV itself was not compared against the source until the spot check |
| 2026-11-27 | Xhuliano Marku | GitHub Copilot, Auto (Agent mode) | Implement pricing.py and tests/test_pricing.py | Changed: two of our hard-coded reference values were wrong (swapped); Copilot flagged the conflict instead of changing them, and we corrected them | Ran pytest myself (30 passed); expected payout cross-checked against numerical integration |
| 2026-11-27 | Xhuliano Marku | GitHub Copilot, Auto (Agent mode) | Build app.py; then add P&L standard deviations, a premium caption, a baseline name column, chart colors | Changed: after review, the average hedged P&L looked like a free gain because payouts exclude premium, so we added SD columns and a caption | Ran the app; unhedged SD = $4,000 x 415.1 = $1,660,430 matches the table; pytest 31 passed |
| 2026-11-27 | Xhuliano Marku | Claude Sonnet 5.5 + Copilot (Agent) | Spot-check the winter HDD CSV against the Penn State site, find the real source, and rebuild the data | The earlier CSV (written by Claude, no source URL) had 31 of 32 winters wrong, so it was deleted. Replaced with NOAA/NWS NOWData totals for Nov-Mar (Philadelphia Area), raw PDF kept in data/. Means, sigma and tests were recomputed | 2005-06 hand sum (3,591) matched both Penn State and NOWData. Three hand-sum tests added. I recomputed mean, sigma and the detrended baseline separately and they matched Copilot. 34 pytest passed |
| 2026-12-01 | Xhuliano Marku | Claude Sonnet 5.5 | Draft the README and starter text for the teammates' README sections | Kept the structure and most of the text. Teammate sections started from Claude's starters, so their wording is close to the originals; the "Starter:" labels were removed | Read the README against the app and code; numbers match the app table; each teammate must be able to explain their own paragraph |
| 2026-12-01 | Xhuliano Marku | GitHub Copilot, Auto (Agent mode) | Fix the critic's data findings: rename the PDF (doubled .pdf extension), add direct source links, fix the live-app link in the README | Kept all changes; no formulas or numbers touched | Confirmed no references to the old file name remain; git diff --check clean; 34 pytest passed |
| 2026-12-02 | Xhuliano Marku | GitHub Copilot, Auto (examiner agent) | Review commit 29ddc36 against RUBRIC.md and produce a practice report with evidence, evidence gaps, levels, maximum points, and awarded points | Kept the examiner's levels and its "not assessed" for the demo; no repository files changed. The report is pasted in section 3 | Examiner ran pytest (34 passed), started the app locally (HTTP 200) and checked the four own-account commits. I checked the public app myself in a private window (loads with no login) |

## 2. Critic review
Run the critic agent in a **new chat session**, before each milestone and before the demo. Log every
finding, including the ones you decide not to fix, and say why. Check each finding yourself: a
second agent's opinion is not proof.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-11-27 | efb7945 | README is still a template (placeholders) | high | Fixed: teammates filled 3 sections under their own accounts (895d66a, 6341793, 5708fc1); the rest was completed in the "Complete README" commit | Not applicable (documentation) |
| 2026-11-27 | efb7945 | README Tests section still describes Black-Scholes | high | Fixed in the "Complete README" commit: Tests section now describes the real tests | Not applicable |
| 2026-11-27 | efb7945 | CSV not checked against the Penn State source | high | Fixed: the spot check found a mismatch (2005-06: CSV 3,621 vs source 3,591); the whole CSV was rebuilt from NOAA NOWData (c6aa6f7) | Three hand-sum tests against the NOWData monthly table |
| 2026-11-27 | efb7945 | CSV filename does not follow the repo convention | med | Fixed: renamed with source and date (7e377d4); the replacement file also follows the convention | Existing tests keep passing |
| 2026-11-27 | efb7945 | Assumptions not documented in the README | med | Fixed: Assumptions section added by Brooks Ellerman (6341793) | Not applicable |
| 2026-11-27 | efb7945 | Test reference values have no cited source | med | Fixed: CME sources added for the 310 HDD example and the $20 multiplier, and a note on how the other values were computed (7e377d4) | Comments only |
| 2026-11-27 | efb7945 | No test of the Streamlit page wiring | med | Not fixing now: pricing logic is tested; the page was checked by running it and reconciling the numbers by hand | None |
| 2026-11-27 | efb7945 | Critic and examiner sections empty | high | Fixed by logging this review | Not applicable |
| 2026-11-27 | efb7945 | Team usernames and own-commit links missing | med | Fixed: all three teammates committed under their own accounts; usernames and links are in section 3 | Not applicable |
| 2026-11-27 | efb7945 | PLAN.md is a placeholder | low | Fixed: short summary of goal and decisions (7e377d4) | Not applicable |
| 2026-12-01 | f4be112 | PDF file name had a doubled .pdf extension | med | Fixed: renamed to data/nowdata_philadelphia_monthly_hdd_2026-11-27.pdf and references updated | Existing tests keep passing (34 passed) |
| 2026-12-01 | f4be112 | Data sources had no direct links in the README | med | Fixed: NOWData and Penn State source URLs added to the README | Not applicable |
| 2026-12-01 | f4be112 | Live-app link in the README had a stray ")" | low | Fixed in the same commit as the source links | Not applicable |
| 2026-12-01 | f4be112 | No test of the Streamlit page wiring (repeat finding) | med | Not fixing now: same reason as above; pricing logic is tested and the page was reconciled by hand | None |
| 2026-12-01 | f4be112 | Data terms of use not verified | low | Not fixing: README states "Not verified" | Not applicable |

## 3. Examiner practice
Before the demo, run the examiner agent with `RUBRIC.md` and paste its report here. Practice scores
do not determine grades.

- Date and commit reviewed: 2026-12-02, commit 29ddc36
- Team members (3-5), GitHub usernames, and own-commit links: Xhuliano Marku (XhulianoMarku), Peter Weaver (Pweaver25), Brooks Ellerman (bellerma), Jack McClain (JackMcClain07). Links are in the student table below.
- Evidence inspected: RUBRIC.md, pricing.py, app.py, tests/test_pricing.py, README.md, AI_LOG.md, the NOAA NOWData snapshot in data/, git history and the four own-account commits, the CI workflow (.github/workflows/tests.yml), pytest (34 passed), and a local Streamlit start (HTTP 200).
- Evidence it could not see: the public Streamlit page (the examiner's web fetch hit a redirect loop, so it could not render it; I checked it myself in a private window and it loads with no login). It also saw no presentation, recording, screenshots, or live answers to questions.

| Criterion | Level | Maximum | Awarded | Evidence and next step |
|---|---|---|---|---|
| 1. Finance | 4 | 25 | 25.0 | Method is bounded, clearly labeled and consistent. README separates observations, assumptions and limitations; pricing and P&L formulas match the stated conventions. Next: be able to explain every formula at the demo |
| 2. Verification | 4 | 25 | 25.0 | Hand sums of the data, a standard-library regression, numerical integration, CME payout arithmetic, P&L identities, boundary and invalid-input tests. Next: optional Streamlit page smoke test |
| 3. Working app | 4 | 10 | 10.0 | Local app returned HTTP 200; README has setup and run steps, dependencies and sample data. The public link could not be rendered by the examiner (see above). Next: save backup screenshots or a recording of the app |
| 4. Data and privacy | 3 | 10 | 8.5 | Sources, retrieval date, units, transformations, observed data and hypothetical assumptions are documented. Public-use terms are marked "Not verified", a minor gap. Next: check the NOAA terms of use and update the README |
| 5. Agent supervision | 3 | 10 | 8.5 | AI use and two critic reviews are logged with findings and responses. The examiner section was blank before this report. Next: run the critic once more on the final commit and log it |
| 6. Group presentation and demo (practice) | Not assessed | 15 | Not assessed | No recording or direct observation of the presentation, demo, or answers to questions. Next: rehearse with all four members, each presenting |

Assessed team subtotal: 77.0 of 80.0 available team points. Criterion 6 (15 points) is not assessed,
so no complete total is reported.

| Student | GitHub username | Own-account commit link | Criterion 7 (5 or 0) |
|---|---|---|---|
| Xhuliano Marku | XhulianoMarku | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/c6aa6f7 | 5 |
| Peter Weaver | Pweaver25 | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/895d66a | 5 |
| Brooks Ellerman | bellerma | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/6341793 | 5 |
| Jack McClain | JackMcClain07 | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/5708fc1 | 5 |

Use the level conversion in `RUBRIC.md`. Mark evidence the examiner could not see "not assessed",
and report a complete total only when every criterion is assessed.