# PLAN.md

The team's working plan. Agents read and update this file, so a new session can pick up where
the last one stopped. Keep it short; replace old content instead of adding to it.

## Current goal
Describe and verify the winter HDD put hedge calculations and their assumptions.

## Decisions so far
- Strike equals the historical baseline; the assumed true mean is a separate input.
- Sigma is measured in HDD points.
- P&L is gross of option premium.

## Test approach
Check the payoff against CME's 310 HDD example and $20 index-point multiplier, test expected payout against separate standard-normal calculations and numerical integration, and verify identities and boundary cases.

## Open assumptions
- Confirm whether the Penn State data may be redistributed publicly.
- Model mean and sigma are assumptions, not forecasts or observed market data.
