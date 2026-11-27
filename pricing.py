"""HDD option and hedge calculations.

HDD values and volatility are in seasonal HDD points. Profit is in dollars per
HDD, and the default contract multiplier is $20 per HDD per contract.
"""
import csv
from dataclasses import dataclass
from math import erf, exp, isfinite, pi, sqrt
from pathlib import Path
from typing import Sequence


CONTRACT_MULTIPLIER = 20.0
DATA_PATH = (
    Path(__file__).parent
    / "data"
    / "penn_state_philadelphia_winter_hdd_2026-11-25.csv"
)


@dataclass(frozen=True)
class WinterHDD:
    """Observed November-March HDD total for one winter season."""

    winter: str
    season_start_year: int
    hdd: float


@dataclass(frozen=True)
class WinterPnL:
    """Unhedged and hedged dollar P&L for one winter."""

    unhedged: float
    put_payout: float
    hedged: float


def _require_finite(name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be finite")


def _require_nonnegative(name: str, value: float) -> None:
    _require_finite(name, value)
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")


def _validate_winter_series(winter_data: Sequence[WinterHDD]) -> None:
    if not winter_data:
        raise ValueError("winter data must not be empty")
    previous_year = None
    for row in winter_data:
        _require_nonnegative("HDD total", row.hdd)
        if previous_year is not None and row.season_start_year != previous_year + 1:
            raise ValueError("winter data must be ordered with no duplicate or missing seasons")
        if row.winter != f"{row.season_start_year}-{row.season_start_year + 1}":
            raise ValueError("winter label must match season_start_year")
        previous_year = row.season_start_year


def load_winter_hdd_csv(path: str | Path = DATA_PATH) -> list[WinterHDD]:
    """Load and validate complete November-March HDD totals from a CSV file."""
    required_columns = {"winter", "season_start_year", "winter_hdd_nov_mar"}
    winter_data = []

    with Path(path).open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None or not required_columns.issubset(reader.fieldnames):
            raise ValueError(f"CSV must contain columns: {', '.join(sorted(required_columns))}")

        for line_number, row in enumerate(reader, start=2):
            try:
                winter = row["winter"].strip()
                season_start_year = int(row["season_start_year"])
                hdd = float(row["winter_hdd_nov_mar"])
            except (AttributeError, TypeError, ValueError) as error:
                raise ValueError(f"invalid or missing value on CSV line {line_number}") from error
            winter_data.append(WinterHDD(winter, season_start_year, hdd))

    _validate_winter_series(winter_data)
    return winter_data


def calculate_baselines(winter_data: Sequence[WinterHDD]) -> dict[str, float]:
    """Return latest 30-year mean, 10-year mean, and detrended 30-year HDD baselines."""
    _validate_winter_series(winter_data)
    if len(winter_data) < 30:
        raise ValueError("at least 30 complete winters are required")

    recent_30 = winter_data[-30:]
    recent_10 = winter_data[-10:]
    mean_30 = sum(row.hdd for row in recent_30) / 30
    mean_10 = sum(row.hdd for row in recent_10) / 10

    # Fit HDD = intercept + slope * season index, then evaluate at the last season.
    values = [row.hdd for row in recent_30]
    x_mean = (len(values) - 1) / 2
    y_mean = mean_30
    slope = sum(
        (index - x_mean) * (value - y_mean)
        for index, value in enumerate(values)
    ) / sum((index - x_mean) ** 2 for index in range(len(values)))
    detrended_30 = y_mean + slope * (len(values) - 1 - x_mean)

    return {
        "mean_30_year": mean_30,
        "mean_10_year": mean_10,
        "detrended_30_year": detrended_30,
    }


def _validate_contract_multiplier(contract_multiplier: float) -> None:
    _require_finite("contract multiplier", contract_multiplier)
    if contract_multiplier <= 0:
        raise ValueError("contract multiplier must be positive")


def hdd_put_payoff_per_contract(
    strike_hdd: float,
    observed_hdd: float,
    contract_multiplier: float = CONTRACT_MULTIPLIER,
) -> float:
    """Return expiry payout in dollars for a long HDD put on one contract."""
    _require_nonnegative("strike HDD", strike_hdd)
    _require_nonnegative("observed HDD", observed_hdd)
    _validate_contract_multiplier(contract_multiplier)
    return contract_multiplier * max(strike_hdd - observed_hdd, 0.0)


def expected_hdd_put_payout_per_contract(
    strike_hdd: float,
    expected_hdd: float,
    sigma_hdd: float,
    contract_multiplier: float = CONTRACT_MULTIPLIER,
) -> float:
    """Return model expected expiry payout in dollars per contract.

    Strike and expected HDD are seasonal HDD points; sigma is the standard
    deviation of seasonal HDD points, not annualized percentage volatility.
    """
    _require_nonnegative("strike HDD", strike_hdd)
    _require_nonnegative("expected HDD", expected_hdd)
    _require_finite("sigma HDD", sigma_hdd)
    if sigma_hdd <= 0:
        raise ValueError("sigma HDD must be positive")
    _validate_contract_multiplier(contract_multiplier)

    d = (strike_hdd - expected_hdd) / sigma_hdd
    normal_cdf = 0.5 * (1.0 + erf(d / sqrt(2.0)))
    normal_pdf = exp(-0.5 * d * d) / sqrt(2.0 * pi)
    expected_hdd_shortfall = (
        (strike_hdd - expected_hdd) * normal_cdf + sigma_hdd * normal_pdf
    )
    return contract_multiplier * max(expected_hdd_shortfall, 0.0)


def matched_contract_count(
    exposure_per_hdd: float,
    contract_multiplier: float = CONTRACT_MULTIPLIER,
) -> float:
    """Return contracts matching dollar profit exposure per seasonal HDD point."""
    _require_nonnegative("exposure per HDD", exposure_per_hdd)
    _validate_contract_multiplier(contract_multiplier)
    return exposure_per_hdd / contract_multiplier


def calculate_winter_pnl(
    observed_hdd: float,
    baseline_hdd: float,
    profit_per_hdd: float,
    contracts: int,
    strike_hdd: float | None = None,
    contract_multiplier: float = CONTRACT_MULTIPLIER,
) -> WinterPnL:
    """Return gross unhedged and long-put-hedged dollar P&L for one winter.

    Business profit changes by profit_per_hdd dollars for each seasonal HDD
    point above the baseline. The hedge excludes option premium and costs.
    """
    _require_nonnegative("observed HDD", observed_hdd)
    _require_nonnegative("baseline HDD", baseline_hdd)
    _require_finite("profit per HDD", profit_per_hdd)
    if profit_per_hdd < 0:
        raise ValueError("profit per HDD must be nonnegative")
    if isinstance(contracts, bool) or not isinstance(contracts, int) or contracts < 0:
        raise ValueError("contracts must be a nonnegative integer")
    _validate_contract_multiplier(contract_multiplier)

    effective_strike = baseline_hdd if strike_hdd is None else strike_hdd
    payout = hdd_put_payoff_per_contract(
        effective_strike, observed_hdd, contract_multiplier
    ) * contracts
    unhedged = profit_per_hdd * (observed_hdd - baseline_hdd)
    return WinterPnL(unhedged=unhedged, put_payout=payout, hedged=unhedged + payout)


def pnl_standard_deviations(winter_pnls: Sequence[WinterPnL]) -> tuple[float, float]:
    """Return sample standard deviations of unhedged and hedged dollar P&L."""
    if len(winter_pnls) < 2:
        raise ValueError("at least two winter P&L values are required")

    unhedged_values = [pnl.unhedged for pnl in winter_pnls]
    hedged_values = [pnl.hedged for pnl in winter_pnls]
    for value in unhedged_values:
        _require_finite("unhedged P&L", value)
    for value in hedged_values:
        _require_finite("hedged P&L", value)

    def sample_standard_deviation(values: list[float]) -> float:
        mean = sum(values) / len(values)
        variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
        return sqrt(variance)

    return (
        sample_standard_deviation(unhedged_values),
        sample_standard_deviation(hedged_values),
    )
