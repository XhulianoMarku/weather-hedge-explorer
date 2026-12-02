# Philadelphia HDD put: baseline and hedge comparison

MSF 8615 Derivatives, Villanova University · Team: Peter Weaver, Brooks Ellerman, Xhuliano Marku, Jack McClain

**Live app:** [Streamlit app](https://weather-hedge-explorer-i22qshbhfg7e34fek6g6oq.streamlit.app)

## The question
For a Philadelphia heating-fuel business, how does the choice of baseline (30-year average, 10-year average, or 30-year trend) change the HDD put strike, the expected payout, and the historical hedged vs unhedged results?

## Inputs and outputs
- **Inputs:** Inputs are in the sidebar: profit per HDD, sigma, expected winter HDD (mu), number of contracts, plus a baseline dropdown.
- **Outputs:** Outputs are a table showing, for each baseline, the strike, expected payout per contract, average results, and how much results swing (standard deviation) with and without the hedge, plus a chart of winter-by-winter profit and loss.

## Data
Observed data: the winter heating degree day (HDD) totals, saved from NOAA/NWS NOWData. Assumed (not observed): the four sidebar inputs, which describe a hypothetical heating-fuel business.

| File in `data/` | Source | Date and time saved | Terms of use: can it be public? |
|---|---|---|---|
| `nowdata_philadelphia_monthly_hdd_2026-11-27.pdf` | [NOAA/NWS NOWData](https://nowdata.rcc-acis.org/phi/), Philadelphia Area (ThreadEx), monthly total HDD (base 65), as downloaded | Retrieved 2026-11-27 | Yes. NWS states that information on its web pages is in the public domain unless noted otherwise and may be used for any lawful purpose if not claimed as your own ([NWS disclaimer](https://www.weather.gov/disclaimer)). NOWData is an NWS product; we found no separate license for it. We cite the source and did not alter the values |
| `nowdata_philadelphia_winter_hdd_2026-11-27.csv` | [NOAA/NWS NOWData](https://nowdata.rcc-acis.org/phi/); winter totals (Nov-Mar) summed from the monthly table above, 32 winters 1991-92 to 2022-23 | Built 2026-11-27 | Same as above |

The 2005-06 winter total (3,591) also matches the [Penn State State Climatologist monthly table](https://climate.met.psu.edu/data/state/degreeday.php).

## Method
**Heating degree days (HDD).** One HDD is one degree that a day's average temperature falls below 65°F (never below zero). A winter total is the sum from November through March.

**Baselines (what counts as a "normal" winter).** 30-year mean: the average of the latest 30 winters (1993-94 to 2022-23), 3,683.9. 10-year mean: the average of the latest 10 winters (2013-14 to 2022-23), 3,582.0. Detrended 30-year: a straight line fitted through the latest 30 winters and read at the latest winter, 3,500.9 (the trend is about -12.6 HDD per winter). The put strike is set equal to the chosen baseline.

**Expected payout.** A CME HDD contract pays $20 per HDD. A put with strike K pays $20 x max(0, K - winter HDD). If winter HDD is Normal with mean mu and standard deviation sigma, the expected payout per contract is $20 x [(K - mu) x Phi(d) + sigma x phi(d)], where d = (K - mu) / sigma, and Phi and phi are the standard normal cumulative distribution and density.

**Hedge.** Contracts needed = profit per HDD / $20 (4,000 / 20 = 200). For each past winter, unhedged result = profit per HDD x (observed HDD - baseline). Hedged result = unhedged result + contracts x $20 x max(0, K - observed HDD). Both are before option premium and costs, so the hedge's value shown is lower variability (standard deviation), not higher average profit.

Sources: CME Group HDD futures contract specifications ($20 per index point); Hull, the weather derivatives chapter.

## Tests
Run `pytest`. Each test compares the code with a number checked independently:
- `tests/test_pricing.py`: the CME example (310 HDD x $20 = $6,200); the expected put payout matches a numerical integration of the same normal model; baseline means and the trend line match hand calculations from the CSV rows; fixed reference payouts for chosen strike and mean; the contract count (200); the winter totals for 2005-06 (3,591), 2015-16 (2,911) and 2021-22 (3,374) match hand sums of the monthly NOWData table; boundary cases and rejection of invalid inputs.

The agent skill in `.agents/skills/check-the-numbers/` tells coding agents how to add checks like these.

## How to run
In a GitHub Codespace, or in VS Code on your laptop (first follow
[`docs/local-setup.md`](docs/local-setup.md); this also works where Codespaces are blocked):
```
pip install -r requirements.txt
pytest
streamlit run app.py
```
New to Streamlit? [`docs/streamlit.md`](docs/streamlit.md) explains how an app works (the script
reruns from top to bottom on every click), with caching, layout and deployment.

## Assumptions
A winter is November through March, measured in heating degree days (65F minus the day's average temperature, never below zero). Each HDD is assumed to be worth $4,000 of profit to the business. Winter HDD is assumed to vary with a standard deviation (sigma) of 378, taken from the 32 observed winters, and the true expected winter is set to 3,501 HDD (the trend-adjusted baseline). Each put contract pays $20 per HDD below the strike (the CME HDD contract size), so 200 contracts match the $4,000 exposure. The strike is set from one of three baselines: 30-year average (3,684), 10-year average (3,582), or 30-year trend (3,501).

## Limitations
The results don't include the price of the put (the premium) or trading costs, so the app can't say whether the hedge is profitable, only that it makes results less jumpy. Profit per HDD ($4,000) is a made-up scenario number, and the app assumes profit moves in a straight line with the weather. Expected payouts assume winter HDD follows a bell curve. The app only tests 32 past winters (1991-92 to 2022-23) at one weather station, so it is not a forecast, and it ignores basis risk (the contract's weather station may not match where the business sells).

## AI use
Claude (Sonnet 5.5) helped plan the project, supplied reference values, drafted the first data file and drafted starter text for the teammates' README sections. GitHub Copilot (Agent mode) wrote `pricing.py`, `app.py` and the tests under our supervision. Problems we caught and fixed: two swapped reference values, equal payouts across baselines (so we added a separate assumed mean), and a first winter data file that did not match its source (31 of 32 winters were wrong; we replaced it with NOAA NOWData totals and added hand-sum tests). Each teammate reviewed and committed their own README section. Details are in `AI_LOG.md`.

## Team contributions
| Name | GitHub username | Main contributions |
|---|---|---|
| Xhuliano Marku | XhulianoMarku | Pricing code, app, tests, data correction, deployment, AI log |
| Peter Weaver | Pweaver25 | Limitations section |
| Brooks Ellerman | bellerma | Assumptions section |
| Jack McClain | JackMcClain07 | The question, inputs and outputs sections |

---

## Project objective: explain and verify
The team can explain what the app computes, why the method fits the question, and how each
displayed number was verified, and every member presents part of the group demo. The team is
responsible for the output, whoever or whatever wrote the code. The evidence: tests against
independent numbers (`tests/`) and `AI_LOG.md` (AI use, the critic's review, examiner practice),
scored against [`RUBRIC.md`](RUBRIC.md). Every member also makes at least one commit under their
own GitHub account (criterion 7).

## Files in this repository
| File | Who uses it | What it is for |
|---|---|---|
| `README.md` | You | This page: the question, data, method, checks, limitations and team |
| `AI_LOG.md` | You | How you used AI, the critic's findings and your fixes, and examiner practice |
| `RUBRIC.md` | You read it | How the app is graded |
| `AGENTS.md` | The agent | Standing rules it reads every session. Add a rule when it repeats a mistake |
| `PLAN.md` | The agent | Notes on the current task, so a new session can pick up where the last one stopped |
| `app.py`, `pricing.py`, `tests/`, `data/` | Code | The page, the formulas, the checks, the dated data files |
| `docs/` | You, when needed | Guides: [laptop setup](docs/local-setup.md), [coding agents](docs/agent-setup.md), [Streamlit](docs/streamlit.md), [git as a team](docs/git-and-teamwork.md) |

To read a `.md` file with its formatting: on github.com, click it. In a Codespace, right-click it
and choose **Open Preview** (Ctrl+Shift+V).

## Working with agents
Set up the agent you want with [`docs/agent-setup.md`](docs/agent-setup.md): GitHub Copilot (free
for students), Antigravity CLI, Codex or Claude Code. All of them read `AGENTS.md`. Use each tool's
built-in plan mode to plan a step. Two review helpers live in `.github/agents/`:
- `critic`: adversarial review in a new session; cannot edit files; findings go in `AI_LOG.md`
- `examiner`: asks practice questions for the group demo and scores them against `RUBRIC.md`

In Copilot, pick them from the agent menu. In other tools, start a new session and ask the agent
to read the file and follow it (`docs/agent-setup.md` has the prompt).

## Working as a team
See [`docs/git-and-teamwork.md`](docs/git-and-teamwork.md): pull before you start, one owner per
file, push when a piece of work is done, and what to do when git reports a merge conflict.