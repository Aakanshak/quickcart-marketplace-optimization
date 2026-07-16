# Experiment Results Summary

## Incentive experiment

- Control fulfillment: **58.77%**.
- Treatment fulfillment: **65.24%**.
- Absolute lift: **6.47 percentage points**; relative lift: **11.00%**.
- Welch test: **p < 0.001**.
- Zone-cluster bootstrap 95% CI for absolute lift: **5.07 to 7.51 percentage points**.
- Pre-analysis requirement: **740 requests per arm** for 80% power to detect a 12% relative lift; observed samples exceeded 44,000 requests per arm.
- Estimated incremental orders: **3,184**; payout: **$16,232**; cost per incremental order: **$5.10**.

## Surge elasticity model

The controlled observational coefficient is negative (**-0.364 fulfillment-rate units per 1.0x multiplier**, HC3 95% CI **-0.377 to -0.350**). This does not mean surge causes lower fulfillment: surge is activated when marketplace pressure is already severe, and residual endogeneity remains. The pricing simulator therefore exposes conservative supply (+0.18) and demand (-0.12) response assumptions instead of presenting this association as causal.

## Statistical interpretation

The incentive experiment supports a causal claim within the eligible constrained evening zone-hours because assignment was randomized. The bootstrap resamples zones to reflect geographic dependence. Generalization beyond the four eligible zones requires a broader test.

### So what?

Targeted incentives have a credible positive reliability effect at a measurable unit cost; surge should remain governed and experimentally validated before causal claims or broad rollout.
