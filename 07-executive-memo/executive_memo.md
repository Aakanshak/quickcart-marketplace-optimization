# Decision Memo: Recovering QuickCart's Constrained Demand

**To:** VP, Marketplace  
**From:** Marketplace Analytics  
**Decision requested:** approve a targeted incentive rollout in chronically constrained evening zone-hours and authorize a randomized bounded-surge pilot.

## Executive recommendation

QuickCart should deploy targeted driver incentives in the four chronically constrained zones during 17:00–21:00, where a randomized synthetic experiment produced an **11.0% relative fulfillment lift**. The absolute improvement was **6.47 percentage points** (zone-cluster bootstrap 95% CI: **5.07–7.51 points**, Welch **p < 0.001**). Estimated direct cost was **$5.10 per incremental fulfilled order**. Bounded surge should remain a secondary response for acute gaps and must be causally tested; geographic expansion should be considered only when persistent demand supports its fixed cost.

## Problem and root cause

Across 20 zones and 43,200 zone-hours, marketplace demand rises sharply during commuting and dinner peaks: rush-hour demand is **1.60×** overnight off-peak demand. The four intentionally under-supplied zones—03, 07, 14, and 18—appear at the top of the observed average gap ranking. This concentration matters: a blanket citywide subsidy would spend in healthy zone-hours and weaken ROI.

Unfulfilled requests represent both lost gross bookings and degraded trust. The centerpiece zone-hour heatmap makes the operational pattern visible: persistent red bands support scheduled supply actions, while isolated spikes support short-lived price or dispatch actions.

## Experiment and economics

Eligible constrained evening zone-days were randomized to incentive or control. Control fulfillment was **58.77%** versus **65.24%** under treatment. The pre-analysis requirement was **740 requests per arm** for 80% power to detect a 12% relative lift; both observed arms exceeded 44,000 requests, giving effectively full power for that target effect.

The estimated lift implies roughly **3,184 incremental orders** across treated observations, **$16,232** in payout, and **$79,608** in illustrative recovered gross bookings at a $25 average order value. Gross bookings are not profit: at a 22% take rate, contribution before other variable costs is approximately $17,514, leaving a narrow positive direct margin over payout. This makes targeting and stop-loss monitoring essential.

## Product and operating plan

1. Roll out incentives only in repeated high-gap zone-hours, with weekly holdouts and a cost/incremental-order ceiling.
2. Pilot surge randomly within matched high-pressure cells. The observational surge coefficient is negative because surge is triggered by severity; it must not be interpreted causally.
3. Use the dashboard simulator with explicit demand (-0.12) and supply (+0.18) response assumptions; block scenarios above 1.8x or 8% projected demand loss.
4. Evaluate expansion for zones with persistent multi-week positive contribution after incentives, using a fixed-cost hurdle and driver retention cohort.

## Risks, limitations, and what I would do with more data

This synthetic study encodes simplified matching and does not model network spillovers, customer repeat behavior, or driver movement between zones. A production study would add GPS and traffic data, weather/events, acceptance and dispatch logs, driver earnings and churn, customer complaints, and true contribution margin. I would use interference-aware geo experiments, heterogeneous treatment effects, sequential monitoring, and a causal driver response model. I would also audit service equity, long-run price trust, and whether incentives merely shift supply from neighboring zones.

## Decision and next step

Approve a four-week targeted-incentive pilot with holdouts, a $6 cost-per-incremental-order stop-loss, and complaint/churn guardrails. In parallel, design the randomized surge pilot. Defer expansion capital until persistent demand and retention data demonstrate a positive fixed-cost case.

### So what?

The evidence supports buying supply precisely where reliability is structurally weak, while treating surge and expansion as separately governed decisions rather than assumptions.
