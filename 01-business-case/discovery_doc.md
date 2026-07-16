# Marketplace Discovery Document

## Decision statement

Leadership must decide where and when to invest in supply, and whether bounded surge, driver incentives, or geographic expansion produces the best incremental fulfillment per dollar.

## Stakeholder goals

| Stakeholder | Goal | Decision metric |
|---|---|---|
| Operations | Reduce no-driver failures in predictable hot spots | Fulfillment rate and supply-demand gap |
| Finance | Recover profitable bookings within budget | Incremental contribution and cost/incremental order |
| Product | Balance reliability, price, and marketplace health | Fulfillment lift with cancellation and price guardrails |

## Problem statement

Unfulfilled requests are latent lost revenue. The root cause may be insufficient active drivers, poorly timed supply, customer price sensitivity, or persistent geographic undercoverage. The unit of decision is a **zone-hour**.

## Constraints and assumptions

- 20 fictional zones over 90 days at hourly grain.
- Four zones have chronic supply deficits; all zones experience rush-hour pressure.
- Baseline fulfillment is designed around 82–85%, with heterogeneity by zone and hour.
- Incentive treatment is randomized across eligible zone-days and costs $4 per incremental active driver-hour.
- Price multiplier is capped at 1.8x; recommendations penalize demand loss above 8%.
- Expansion is a structural, slower intervention with higher fixed cost.
- Financial outputs are illustrative and exclude taxes, refunds, and long-run retention.

## Success criteria

1. Identify the most constrained zone-hours consistently.
2. Detect a 10–15% relative fulfillment improvement with adequate power.
3. Recommend an intervention only when projected incremental contribution exceeds direct cost.
4. Expose uncertainty and guardrails alongside every recommendation.

### So what?

Framing the decision at zone-hour grain prevents expensive citywide actions when the underlying constraint is concentrated and time-bound.
