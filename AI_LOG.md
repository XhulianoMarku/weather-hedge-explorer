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
| 2026-11-27 | Xhuliano Marku | Claude (Sonnet 5.5) | Build data/philadelphia_winter_hdd.csv from the Penn State monthly HDD table for Philadelphia airport (32 winters, Nov-Mar) | Kept: the CSV as saved | Tests recompute the 30-year and 10-year means from the CSV rows. NOT yet compared against the Penn State site (to do) |
| 2026-11-27 | Xhuliano Marku | GitHub Copilot, Auto (Agent mode) | Implement pricing.py and tests/test_pricing.py | Changed: two of our hard-coded reference values were wrong (swapped); Copilot flagged the conflict instead of changing them, and we corrected them | Ran pytest myself (30 passed); expected payout cross-checked against numerical integration |
| 2026-11-27 | Xhuliano Marku | GitHub Copilot, Auto (Agent mode) | Build app.py; then add P&L standard deviations, a premium caption, a baseline name column, chart colors | Changed: after review, the average hedged P&L looked like a free gain because payouts exclude premium, so we added SD columns and a caption | Ran the app; unhedged SD = $4,000 x 415.1 = $1,660,430 matches the table; pytest 31 passed |
| 2026-11-27 | Xhuliano Marku | Claude Sonnet 5.5 + Copilot (Agent) | Spot-check the winter HDD CSV against the Penn State site, find the real source, and rebuild the data | The earlier CSV (written by Claude, no source URL) had 31 of 32 winters wrong, so it was deleted. Replaced with NOAA/NWS NOWData totals for Nov-Mar (Philadelphia Area), raw PDF kept in data/. Means, sigma and tests were recomputed | 2005-06 hand sum (3,591) matched both Penn State and NOWData. Three hand-sum tests added. I recomputed mean, sigma and the detrended baseline separately and they matched Copilot. 34 pytest passed |

## 2. Critic review
Run the critic agent in a **new chat session**, before each milestone and before the demo. Log every
finding, including the ones you decide not to fix, and say why. Check each finding yourself: a
second agent's opinion is not proof.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-11-27 | efb7945 | README is still a template (placeholders) | high | Will fix: teammates fill 3 sections, rest drafted by us | Not applicable (documentation) |
| 2026-11-27 | efb7945 | README Tests section still describes Black-Scholes | high | Will fix with the README rewrite | Not applicable |
| 2026-11-27 | efb7945 | CSV not checked against the Penn State source | high | Will fix: compare 3 winters by hand against the source and record it | Existing tests recompute baselines from CSV rows |
| 2026-11-27 | efb7945 | CSV filename does not follow the repo convention | med | Will fix: rename with source and date, update references | Existing tests keep passing |
| 2026-11-27 | efb7945 | Assumptions not documented in the README | med | Will fix with the README | Not applicable |
| 2026-11-27 | efb7945 | Test reference values have no cited source | med | Will fix: add CME sources for the 310 HDD example and $20 multiplier, and note how the other values were computed | Comments only |
| 2026-11-27 | efb7945 | No test of the Streamlit page wiring | med | Not fixing now: pricing logic is tested; the page was checked by running it and reconciling the numbers by hand | None |
| 2026-11-27 | efb7945 | Critic and examiner sections empty | high | Fixed by logging this review | Not applicable |
| 2026-11-27 | efb7945 | Team usernames and own-commit links missing | med | Pending: each teammate's commit | Not applicable |
| 2026-11-27 | efb7945 | PLAN.md is a placeholder | low | Will fix: short summary of goal and decisions | Not applicable |

## 3. Examiner practice
Before the demo, run the examiner agent with `RUBRIC.md` and paste its report here. Practice scores
do not determine grades.

- Date and commit reviewed:
- Team members (3-5), GitHub usernames, and own-commit links: Xhuliano Marku (XhulianoMarku), Peter Weaver (Pweaver25), Brooks Ellerman (bellerma), Jack McClain (JackMcClain07). Links are in the student table below.
- Evidence inspected and evidence it could not see:

| Criterion | Level | Maximum | Awarded | Evidence and next step |
|---|---|---|---|---|
| 1. Finance | | 25 | | |
| 2. Verification | | 25 | | |
| 3. Working app | | 10 | | |
| 4. Data and privacy | | 10 | | |
| 5. Agent supervision | | 10 | | |
| 6. Group presentation and demo (practice) | | 15 | | |

| Student | GitHub username | Own-account commit link | Criterion 7 (5 or 0) |
|---|---|---|---|
| Xhuliano Marku | XhulianoMarku | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/c6aa6f7 | 5 |
| Peter Weaver | Pweaver25 | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/895d66a | 5 |
| Brooks Ellerman | bellerma | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/6341793 | 5 |
| Jack McClain | JackMcClain07 | https://github.com/XhulianoMarku/weather-hedge-explorer/commit/5708fc1 | 5 |

Use the level conversion in `RUBRIC.md`. Mark evidence the examiner could not see "not assessed",
and report a complete total only when every criterion is assessed.