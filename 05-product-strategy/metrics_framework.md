# Marketplace Metrics Framework

## North-star metric

**Fulfillment rate = fulfilled orders / demand requests**, reported overall and by zone-hour. It reflects whether QuickCart converts customer intent into completed marketplace activity.

## Driver tree

Fulfillment rate is driven by demand volume, active supply, matching efficiency, acceptance, and customer cancellation. The leading diagnostic is the supply-demand gap; the economic translation is incremental contribution.

## Guardrails

| Metric | Definition | Decision threshold |
|---|---|---|
| Cost per fulfilled order | Incentive payout / fulfilled orders | Monitor; intervention-specific ceiling |
| Cost per incremental order | Payout / causal incremental orders | Below incremental contribution/order |
| Customer price index | Paid price / uns surged price | No recommendation above 1.8x |
| Projected demand loss | Counterfactual requests lost to higher price | No more than 8% in simulator |
| Complaint rate | Complaints / fulfilled orders | No statistically meaningful degradation |
| Driver churn | Drivers inactive 28 days / active drivers | No statistically meaningful degradation |
| Equity coverage | Reliability dispersion across zones | Do not improve averages by abandoning low-density zones |

## Cadence and ownership

Ops reviews zone-hour gaps daily; Product reviews experiment and complaint guardrails weekly; Finance reviews incremental contribution and budget burn monthly. Rollouts require an owner, stop-loss, and pre-defined evaluation window.

### So what?

A north star without cost, customer, driver, and equity guardrails can reward short-term fulfillment while damaging long-term marketplace health.
