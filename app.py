"""Streamlit comparison of HDD put strikes and historical hedge outcomes."""
from statistics import stdev

import pandas as pd
import streamlit as st

from pricing import (
    calculate_baselines,
    calculate_winter_pnl,
    expected_hdd_put_payout_per_contract,
    hdd_put_payoff_per_contract,
    load_winter_hdd_csv,
    matched_contract_count,
    pnl_standard_deviations,
)


st.set_page_config(
    page_title="Philadelphia HDD Put Hedge", page_icon="🌡️", layout="wide"
)
st.title("Philadelphia HDD put: baseline and hedge comparison")
st.write(
    "For a Philadelphia heating-fuel business, how does the HDD baseline change "
    "the put strike, expected payout, and historical hedge results?"
)

winter_data = load_winter_hdd_csv()
baselines = calculate_baselines(winter_data)
sigma_default = stdev([row.hdd for row in winter_data])
baseline_labels = {
    "mean_30_year": "30-year mean",
    "mean_10_year": "10-year mean",
    "detrended_30_year": "Detrended 30-year",
}

with st.sidebar:
    st.header("Scenario assumptions (not observed data)")
    profit_per_hdd = st.number_input(
        "Profit per HDD (USD)",
        min_value=0.0,
        value=4000.0,
        step=100.0,
        key="profit_per_hdd",
    )
    sigma_hdd = st.number_input(
        "Sigma (seasonal HDD points)",
        min_value=0.01,
        value=float(sigma_default),
        step=10.0,
        key="sigma_hdd",
    )
    mu_hdd = st.number_input(
        "Assumed true expected winter HDD (mu)",
        min_value=0.0,
        value=float(baselines["detrended_30_year"]),
        step=10.0,
        key="mu_hdd",
    )
    matched_contracts = matched_contract_count(profit_per_hdd)
    contracts = st.number_input(
        "Number of contracts",
        min_value=0,
        value=int(round(matched_contracts)),
        step=1,
        key="contracts",
    )

st.header("Observed data")
st.caption(
    "Source: Pennsylvania State Climatologist (Penn State), monthly heating degree "
    "days for Philadelphia airport (KPHL). Retrieved 2026-11-25."
)
first_winter, last_winter = winter_data[0].winter, winter_data[-1].winter
data_cols = st.columns(3)
data_cols[0].metric("Complete winters", len(winter_data))
data_cols[1].metric("First winter", first_winter)
data_cols[2].metric("Last winter", last_winter)

st.caption(
    f"Sigma default: sample standard deviation of these {len(winter_data)} observed "
    f"winter totals ({sigma_default:,.1f} seasonal HDD points)."
)

comparison_rows = []
historical_by_baseline = {}
for baseline_key, baseline_label in baseline_labels.items():
    strike = baselines[baseline_key]
    expected_payout = expected_hdd_put_payout_per_contract(
        strike, mu_hdd, sigma_hdd
    )
    historical_payouts = [
        hdd_put_payoff_per_contract(strike, row.hdd)
        for row in winter_data
    ]
    winter_pnls = [
        calculate_winter_pnl(
            observed_hdd=row.hdd,
            baseline_hdd=strike,
            profit_per_hdd=profit_per_hdd,
            contracts=contracts,
        )
        for row in winter_data
    ]
    historical_by_baseline[baseline_key] = winter_pnls
    unhedged_sd, hedged_sd = pnl_standard_deviations(winter_pnls)
    comparison_rows.append(
        {
            "Baseline": baseline_label,
            "Strike (HDD)": strike,
            "Exp. payout/ct ($)": expected_payout,
            "Hist. payout/ct ($)": sum(historical_payouts)
            / len(historical_payouts),
            "Avg unhedged ($)": sum(pnl.unhedged for pnl in winter_pnls)
            / len(winter_pnls),
            "Avg hedged ($)": sum(pnl.hedged for pnl in winter_pnls)
            / len(winter_pnls),
            "SD unhedged ($)": unhedged_sd,
            "SD hedged ($)": hedged_sd,
        }
    )

st.subheader("Baseline and hedge comparison")
st.dataframe(
    pd.DataFrame(comparison_rows),
    width="stretch",
    hide_index=True,
    column_config={
        "Baseline": st.column_config.TextColumn(width="small"),
        "Strike (HDD)": st.column_config.NumberColumn(format="%.1f", width="small"),
        "Exp. payout/ct ($)": st.column_config.NumberColumn(
            format="$%.0f", width="small"
        ),
        "Hist. payout/ct ($)": st.column_config.NumberColumn(
            format="$%.0f", width="small"
        ),
        "Avg unhedged ($)": st.column_config.NumberColumn(
            format="$%.0f", width="small"
        ),
        "Avg hedged ($)": st.column_config.NumberColumn(
            format="$%.0f", width="small"
        ),
        "SD unhedged ($)": st.column_config.NumberColumn(
            format="$%.0f", width="small"
        ),
        "SD hedged ($)": st.column_config.NumberColumn(
            format="$%.0f", width="small"
        ),
    },
)
st.caption(
    "Payouts are gross of option premium. A higher average hedged P&L is not a free "
    "gain; the hedge's value here is lower variability. Strike above the assumed "
    "mean makes the put expensive in reality."
)

selected_baseline = st.selectbox(
    "Baseline for historical P&L chart",
    options=list(baseline_labels),
    format_func=baseline_labels.get,
)
st.metric("Theoretical matched contracts", f"{matched_contracts:,.1f}")
st.caption(f"Selected contracts: {contracts:,}.")
selected_pnls = historical_by_baseline[selected_baseline]
chart_data = pd.DataFrame(
    {
        "Unhedged P&L (USD)": [pnl.unhedged for pnl in selected_pnls],
        "Hedged P&L (USD)": [pnl.hedged for pnl in selected_pnls],
    },
    index=[row.winter for row in winter_data],
)
st.line_chart(
    chart_data,
    y_label="P&L (USD)",
    color=["#1f77b4", "#d62728"],
)

st.subheader("Limitations")
st.write(
    "P&L assumes profit changes linearly with HDD and treats profit per HDD, sigma, "
    "expected winter HDD, and contract count as scenario assumptions. Expected put "
    "payout uses a normal HDD model. Historical outcomes are not forecasts; hedged "
    "P&L is gross of option premium and transaction costs, and the model does not "
    "capture basis or liquidity risk."
)
