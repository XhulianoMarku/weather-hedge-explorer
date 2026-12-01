# [App name]

MSF 8615 Derivatives, Villanova University · Team: [names]

**Live app:** [Streamlit link, once deployed]

> **Using this template.** On this page, click **Use this template → Create a new repository**
> (one per team), then invite your teammates. Work in that new repository, not here: a Codespace
> opened on the template itself saves your commits as a fork of the template, which is public.
> Then replace every [bracketed] placeholder below and delete this note.

## The question
Starter: The question: For a Philadelphia heating-fuel business, how does the choice of baseline (30-year average, 10-year average, or 30-year trend) change the HDD put strike, the expected payout, and the historical hedged vs unhedged results?

## Inputs and outputs
- **Inputs:** Inputs are in the sidebar: profit per HDD, sigma, expected winter HDD (mu), number of contracts, plus a baseline dropdown
- **Outputs:** Outputs are a table showing, for each baseline, the strike, expected payout per contract, average results, and how much results swing (standard deviation) with and without the hedge, plus a chart of winter-by-winter profit and loss.

## Data
[Where each file in `data/` comes from, when it was saved, and what is observed versus assumed.]

| File in `data/` | Source | Date and time saved | Terms of use: can it be public? |
|---|---|---|---|
| `nowdata_philadelphia_winter_hdd_2026-11-27.csv` | NOAA/NWS NOWData, Philadelphia Area (ThreadEx), HDD base 65 (Nov-Mar) | Retrieved 2026-11-27 | Not verified |

- Save market data as dated files, for example `cboe_spx-options_2026-10-20.csv`, and show the date
  on screen.
- Licensed data (Bloomberg, FactSet, Risk.net, WRDS, ...) does not go into a public repository or
  into AI tools. Keep it in `data/licensed/` (ignored by git) and run your code on it yourself.
- Hypothetical inputs and stress scenarios are fine. Label them as such.

## Method
[Formulas and model assumptions, in plain English. Cite the textbook section.]

## Tests
Run `pytest`. Each test compares the code with a number checked independently:
- `tests/test_pricing.py`: Black-Scholes prices match Hull's Chapter 15 example; put-call parity holds.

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
Starter: A winter is November through March, measured in heating degree days (65F minus the day's average temperature, never below zero). Each HDD is assumed to be worth $4,000 of profit to the business. Winter HDD is assumed to vary with a standard deviation (sigma) of 378, taken from the 32 observed winters, and the true expected winter is set to 3,501 HDD (the trend-adjusted baseline). Each put contract pays $20 per HDD below the strike (the CME HDD contract size), so 200 contracts match the $4,000 exposure. The strike is set from one of three baselines: 30-year average (3,684), 10-year average (3,582), or 30-year trend (3,501).

## Limitations
Starter: The results don't include the price of the put (the premium) or trading costs, so the app can't say whether the hedge is profitable, only that it makes results less jumpy. Profit per HDD ($4,000) is a made-up scenario number, and the app assumes profit moves in a straight line with the weather. Expected payouts assume winter HDD follows a bell curve. The app only tests 32 past winters (1991-92 to 2022-23) at one weather station, so it is not a forecast, and it ignores basis risk (the contract's weather station may not match where the business sells).

## AI use
[Short summary. Details in `AI_LOG.md`.]

## Team contributions
| Name | GitHub username | Main contributions |
|---|---|---|
| | | |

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
