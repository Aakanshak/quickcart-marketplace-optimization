"""QuickCart decision cockpit: cloud-safe Streamlit app backed by cached CSVs."""
from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "03-etl-and-analysis" / "outputs"
EXP_RESULTS = ROOT / "04-experiment" / "incentive_results.json"

st.set_page_config(page_title="QuickCart Marketplace Control Tower", page_icon="⚡", layout="wide")
st.markdown("""<style>
.block-container{padding-top:1.4rem;max-width:1450px}.kpi{background:#111827;border:1px solid #263449;border-radius:14px;padding:16px}
h1,h2,h3{letter-spacing:-.02em}[data-testid='stMetricValue']{color:#22d3ee}
</style>""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    hourly = pd.read_csv(DATA / "zone_hour_metrics.csv", parse_dates=["hour"])
    daily = pd.read_csv(DATA / "daily_zone_metrics.csv", parse_dates=["date"])
    results = json.loads(EXP_RESULTS.read_text())
    return hourly, daily, results


def simulate(requests, drivers, current_rate, multiplier, avg_price, demand_elasticity, supply_elasticity):
    delta = multiplier - 1
    projected_requests = requests * max(.70, 1 + demand_elasticity * delta)
    projected_drivers = drivers * (1 + supply_elasticity * delta)
    projected_rate = min(.97, max(current_rate, .96 * projected_drivers / max(projected_requests, 1)))
    fulfilled = projected_requests * projected_rate
    baseline = requests * current_rate
    return projected_rate, fulfilled - baseline, fulfilled * avg_price * multiplier - baseline * avg_price, 1 - projected_requests / requests


hourly, daily, exp = load_data()
st.title("QuickCart Marketplace Control Tower")
st.caption("Diagnose constraint → quantify causal lift → simulate a governed response")

with st.sidebar:
    st.header("Decision filters")
    zone_options = sorted(hourly.zone.unique())
    zones = st.multiselect("Zones", zone_options, default=zone_options)
    date_range = st.date_input("Date range", (hourly.hour.min().date(), hourly.hour.max().date()))
    st.markdown("---")
    st.caption("Synthetic data • Reproducible seed • No external database")

filtered = hourly[hourly.zone.isin(zones)]
if len(date_range) == 2:
    filtered = filtered[filtered.hour.dt.date.between(date_range[0], date_range[1])]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Fulfillment", f"{filtered.fulfilled.sum()/filtered.requests.sum():.1%}")
c2.metric("Unfulfilled requests", f"{(filtered.requests-filtered.fulfilled).sum():,.0f}")
c3.metric("Avg supply gap", f"{filtered.supply_demand_gap.mean():.1f}")
c4.metric("Experiment lift", f"+{exp['absolute_lift']:.1%}", f"95% CI {exp['cluster_bootstrap_ci_low']:.1%}–{exp['cluster_bootstrap_ci_high']:.1%}")

st.subheader("Constraint heatmap — average excess requests per zone-hour")
heat = filtered.groupby(["zone", "hour_of_day"])["supply_demand_gap"].mean().unstack().reindex(columns=range(24))
fig = px.imshow(heat, aspect="auto", color_continuous_scale=[(0,"#0b132b"),(.35,"#2563eb"),(.55,"#f8fafc"),(.75,"#f59e0b"),(1,"#dc2626")],
                color_continuous_midpoint=0, labels={"x":"Hour of day","y":"Zone","color":"Avg gap"})
fig.update_layout(height=520, margin=dict(l=10,r=10,t=10,b=10), paper_bgcolor="#0e1117", plot_bgcolor="#0e1117")
st.plotly_chart(fig, width="stretch")

left, right = st.columns([1.15, 1])
with left:
    st.subheader("Fulfillment trend")
    trend = filtered.assign(date=filtered.hour.dt.date).groupby("date").agg(fulfilled=("fulfilled","sum"), requests=("requests","sum")).reset_index()
    trend["fulfillment_rate"] = trend.fulfilled / trend.requests
    line = px.line(trend, x="date", y="fulfillment_rate", markers=False, color_discrete_sequence=["#22d3ee"])
    line.update_yaxes(tickformat=".0%", range=[max(0, trend.fulfillment_rate.min()-.05), min(1, trend.fulfillment_rate.max()+.05)])
    st.plotly_chart(line, width="stretch")
with right:
    st.subheader("Incentive experiment")
    ci = go.Figure()
    ci.add_trace(go.Bar(x=[exp["control_rate"], exp["treatment_rate"]], y=["Control","Treatment"], orientation="h", marker_color=["#64748b","#22d3ee"]))
    ci.update_xaxes(tickformat=".0%", range=[0, .8])
    ci.update_layout(height=300, margin=dict(l=10,r=10,t=10,b=10), showlegend=False)
    st.plotly_chart(ci, width="stretch")
    st.caption(f"Welch p-value: {exp['p_value']:.2e} • Cost/incremental order: ${exp['cost_per_incremental_order']:.2f}")

st.subheader("What-if surge simulator")
st.caption("Elasticities are transparent scenario assumptions—not causal estimates. Change them to stress-test the decision.")
a,b,c,d = st.columns(4)
sim_zone = a.selectbox("Zone-hour profile", sorted(filtered.zone.unique()))
sim_hour = b.slider("Hour", 0, 23, 19)
multiplier = c.slider("Proposed multiplier", 1.0, 1.8, 1.2, .05)
avg_price = d.number_input("Base order value ($)", 10., 75., 25., 1.)
with st.expander("Advanced response assumptions"):
    e1,e2 = st.columns(2)
    demand_e = e1.slider("Demand elasticity", -.40, 0., -.12, .01)
    supply_e = e2.slider("Supply elasticity", 0., .50, .18, .01)
profile = filtered[(filtered.zone == sim_zone) & (filtered.hour_of_day == sim_hour)]
requests, drivers, current = profile.requests.mean(), profile.active_drivers.mean(), profile.fulfillment_rate.mean()
rate, inc_orders, revenue, demand_loss = simulate(requests, drivers, current, multiplier, avg_price, demand_e, supply_e)
s1,s2,s3,s4 = st.columns(4)
s1.metric("Projected fulfillment", f"{rate:.1%}", f"{rate-current:+.1%}")
s2.metric("Incremental orders/hour", f"{inc_orders:+.1f}")
s3.metric("Gross booking impact/hour", f"${revenue:+,.0f}")
s4.metric("Projected demand loss", f"{demand_loss:.1%}")
if demand_loss > .08:
    st.error("Guardrail breached: projected demand loss exceeds 8%.")
elif multiplier > 1.5:
    st.warning("High customer price exposure: require Product approval and a randomized pricing test.")
else:
    st.success("Scenario is within configured price and demand-loss guardrails.")

st.markdown("#### So what?")
st.write("Use the heatmap to find the constraint, the experiment to price the causal lever, and the simulator to stress-test a transparent response before rollout.")
