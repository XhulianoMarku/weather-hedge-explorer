"""Independent checks for HDD data, option payouts, and hedge calculations."""
import math
from pathlib import Path
from statistics import linear_regression

import pytest

from pricing import (
    CONTRACT_MULTIPLIER,
    WinterHDD,
    calculate_baselines,
    calculate_winter_pnl,
    expected_hdd_put_payout_per_contract,
    hdd_put_payoff_per_contract,
    load_winter_hdd_csv,
    matched_contract_count,
    pnl_standard_deviations,
)


DATA_PATH = (
    Path(__file__).parents[1]
    / "data"
    / "nowdata_philadelphia_winter_hdd_2026-11-27.csv"
)


def _integrated_put_payout(strike: float, mean: float, sigma: float) -> float:
    """Numerically integrate the payoff against a standard normal density."""
    intervals = 100_000
    lower, upper = -10.0, 10.0
    step = (upper - lower) / intervals

    def integrand(z: float) -> float:
        hdd = mean + sigma * z
        density = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
        return max(strike - hdd, 0.0) * density

    total = 0.5 * (integrand(lower) + integrand(upper))
    total += sum(integrand(lower + index * step) for index in range(1, intervals))
    return CONTRACT_MULTIPLIER * total * step


def _write_csv(path: Path, rows: list[str]) -> Path:
    path.write_text(
        "winter,season_start_year,winter_hdd_nov_mar\n" + "\n".join(rows) + "\n",
        encoding="utf-8",
    )
    return path


def test_loads_supplied_philadelphia_snapshot():
    # Source: NOAA/NWS NOWData, Philadelphia Area (ThreadEx), HDD base 65,
    # retrieved 2026-11-27.
    winter_data = load_winter_hdd_csv(DATA_PATH)
    assert len(winter_data) == 32
    assert winter_data[0] == WinterHDD("1991-1992", 1991, 3717.0)
    assert winter_data[-1] == WinterHDD("2022-2023", 2022, 3153.0)


def test_baselines_match_independent_hand_calculations():
    # Source: NOAA/NWS NOWData, Philadelphia Area (ThreadEx), HDD base 65,
    # retrieved 2026-11-27; latest 30 and 10 CSV totals summed independently.
    winter_data = load_winter_hdd_csv(DATA_PATH)
    baselines = calculate_baselines(winter_data)
    assert baselines["mean_30_year"] == pytest.approx(110518 / 30, abs=0.01)
    assert baselines["mean_10_year"] == pytest.approx(35820 / 10, abs=0.01)


def test_2005_2006_winter_matches_nowdata_monthly_hand_sum():
    # Source: NOAA/NWS NOWData, Philadelphia Area (ThreadEx), HDD base 65,
    # retrieved 2026-11-27; monthly Nov-Mar values from the NOWData monthly table.
    winter = next(
        row for row in load_winter_hdd_csv(DATA_PATH) if row.season_start_year == 2005
    )
    monthly_hdd = (463, 941, 743, 816, 628)
    assert sum(monthly_hdd) == 3591
    assert winter.hdd == sum(monthly_hdd)


def test_2015_2016_winter_matches_nowdata_monthly_hand_sum():
    # Source: NOAA/NWS NOWData, Philadelphia Area (ThreadEx), HDD base 65,
    # retrieved 2026-11-27; monthly Nov-Mar values from the NOWData monthly table.
    winter = next(
        row for row in load_winter_hdd_csv(DATA_PATH) if row.season_start_year == 2015
    )
    monthly_hdd = (353, 421, 947, 758, 432)
    assert sum(monthly_hdd) == 2911
    assert winter.hdd == sum(monthly_hdd)


def test_2021_2022_winter_matches_nowdata_monthly_hand_sum():
    # Source: NOAA/NWS NOWData, Philadelphia Area (ThreadEx), HDD base 65,
    # retrieved 2026-11-27; monthly Nov-Mar values from the NOWData monthly table.
    winter = next(
        row for row in load_winter_hdd_csv(DATA_PATH) if row.season_start_year == 2021
    )
    monthly_hdd = (541, 605, 1004, 697, 527)
    assert sum(monthly_hdd) == 3374
    assert winter.hdd == sum(monthly_hdd)


def test_detrended_baseline_matches_standard_library_regression():
    # Independent method: Python statistics.linear_regression on the 30 winter totals.
    winter_data = load_winter_hdd_csv(DATA_PATH)[-30:]
    regression = linear_regression(range(30), [row.hdd for row in winter_data])
    expected = regression.intercept + regression.slope * 29
    actual = calculate_baselines(load_winter_hdd_csv(DATA_PATH))["detrended_30_year"]
    assert actual == pytest.approx(expected, abs=1e-9)


def test_cme_hdd_put_payout_example():
    # CME weather fact card example: 310 HDD shortfall.
    # https://www.cmegroup.com/trading/weather/files/weather-fact-card.pdf
    # CME contract specs: $20 per index point.
    # https://www.cmegroup.com/markets/weather/temperature/us-monthly-weather-heating.contractSpecs.html
    # 310 HDD shortfall x $20 per HDD per contract = $6,200.
    assert hdd_put_payoff_per_contract(4600, 4290) == pytest.approx(6200, abs=0.01)


def test_expected_payout_matches_numerical_integration_when_strike_differs_from_mean():
    # Independent method: trapezoidal numerical integration of payoff times normal density.
    strike, mean, sigma = 4600.0, 4400.0, 300.0
    actual = expected_hdd_put_payout_per_contract(strike, mean, sigma)
    integrated = _integrated_put_payout(strike, mean, sigma)
    assert strike != mean
    assert actual == pytest.approx(integrated, abs=0.01)


@pytest.mark.parametrize(
    ("strike", "mean", "expected"),
    [
        (4600, 4600, 2394),
        (4600, 4400, 4907),
        (4400, 4400, 2394),
        (4400, 4600, 907),
    ],
)
def test_expected_payout_matches_user_supplied_references(strike, mean, expected):
    # These references were computed separately using standard normal formulas, not pricing.py.
    # Sigma = 300 HDD points.
    assert expected_hdd_put_payout_per_contract(strike, mean, 300) == pytest.approx(
        expected, abs=1
    )


def test_matched_contract_count_matches_exposure_identity():
    # Independent arithmetic: $4,000 per HDD / $20 per HDD per contract = 200 contracts.
    assert matched_contract_count(4000) == pytest.approx(200, abs=0)


def test_near_zero_sigma_approaches_intrinsic_payoff():
    # Identity/limit: as sigma approaches zero, expected payoff approaches expiry payoff.
    payout = expected_hdd_put_payout_per_contract(1000, 900, 1e-8)
    assert payout == pytest.approx(2000, abs=1e-6)


def test_put_far_below_expected_hdd_has_near_zero_expected_payout():
    # Boundary case: an extremely out-of-the-money put has negligible expected payoff.
    payout = expected_hdd_put_payout_per_contract(1000, 2000, 100)
    assert payout == pytest.approx(0, abs=1e-12)


def test_winter_pnl_reconciles_hedged_result():
    # Accounting identity: hedged P&L = unhedged P&L + long-put expiry payout.
    pnl = calculate_winter_pnl(
        observed_hdd=4200,
        baseline_hdd=4000,
        profit_per_hdd=4000,
        contracts=200,
    )
    assert pnl.unhedged == pytest.approx(800000)
    assert pnl.put_payout == pytest.approx(0)
    assert pnl.hedged == pytest.approx(pnl.unhedged + pnl.put_payout)


def test_winter_pnl_includes_put_payoff_when_hdd_is_below_strike():
    # Independent hand arithmetic: 100-point shortfall x $20 x 200 contracts = $400,000.
    pnl = calculate_winter_pnl(
        observed_hdd=3900,
        baseline_hdd=4000,
        profit_per_hdd=4000,
        contracts=200,
    )
    assert pnl.unhedged == pytest.approx(-400000)
    assert pnl.put_payout == pytest.approx(400000)
    assert pnl.hedged == pytest.approx(0)


def test_pnl_standard_deviations_match_three_winter_hand_calculation():
    # Independent hand calculation: unhedged [-200, 0, 200] has sample SD 200;
    # hedged [200, 0, 200] has sample SD sqrt(40,000 / 3), about 115.47.
    winter_pnls = [
        calculate_winter_pnl(80, 100, 10, 1),
        calculate_winter_pnl(100, 100, 10, 1),
        calculate_winter_pnl(120, 100, 10, 1),
    ]
    unhedged_sd, hedged_sd = pnl_standard_deviations(winter_pnls)
    assert unhedged_sd == pytest.approx(200, abs=0.01)
    assert hedged_sd == pytest.approx(115.47005, abs=0.01)


def test_rejects_incomplete_duplicate_and_negative_hdd_rows(tmp_path):
    incomplete = _write_csv(
        tmp_path / "incomplete.csv", ["1991-1992,1991,3760", "1993-1994,1993,4040"]
    )
    duplicate = _write_csv(
        tmp_path / "duplicate.csv", ["1991-1992,1991,3760", "1991-1992,1991,3856"]
    )
    negative = _write_csv(tmp_path / "negative.csv", ["1991-1992,1991,-1"])

    for path in (incomplete, duplicate, negative):
        with pytest.raises(ValueError):
            load_winter_hdd_csv(path)


def test_rejects_missing_csv_columns(tmp_path):
    path = tmp_path / "wrong_columns.csv"
    path.write_text("winter,season_start_year\n1991-1992,1991\n", encoding="utf-8")
    with pytest.raises(ValueError, match="CSV must contain columns"):
        load_winter_hdd_csv(path)


def test_requires_at_least_30_complete_winters():
    winter_data = [WinterHDD(f"{year}-{year + 1}", year, 3000) for year in range(2000, 2029)]
    with pytest.raises(ValueError, match="at least 30"):
        calculate_baselines(winter_data)


@pytest.mark.parametrize(
    ("strike", "mean", "sigma", "multiplier"),
    [
        (-1, 4000, 300, 20),
        (4000, -1, 300, 20),
        (4000, 4000, 0, 20),
        (4000, 4000, -1, 20),
        (4000, 4000, 300, 0),
        (4000, math.nan, 300, 20),
    ],
)
def test_expected_payout_rejects_invalid_inputs(strike, mean, sigma, multiplier):
    with pytest.raises(ValueError):
        expected_hdd_put_payout_per_contract(strike, mean, sigma, multiplier)


@pytest.mark.parametrize("exposure", [-1, math.inf])
def test_matched_contract_count_rejects_invalid_exposure(exposure):
    with pytest.raises(ValueError):
        matched_contract_count(exposure)


@pytest.mark.parametrize("contracts", [-1, 1.5, True])
def test_winter_pnl_rejects_invalid_contract_counts(contracts):
    with pytest.raises(ValueError, match="contracts"):
        calculate_winter_pnl(4000, 4000, 4000, contracts)


@pytest.mark.parametrize("profit_per_hdd", [-1, math.inf])
def test_winter_pnl_rejects_invalid_profit_exposure(profit_per_hdd):
    with pytest.raises(ValueError):
        calculate_winter_pnl(4000, 4000, profit_per_hdd, 200)
