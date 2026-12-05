import math
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="E-Commerce Funnel & Cart-Recovery Simulator",
    page_icon="🛒",
    layout="wide",
)

BASELINE_VISITORS = 1_410_000
BASELINE_VIEW_TO_CART = 2.35
BASELINE_CART_TO_BUY = 30.22


def compute_funnel_projection(
    visitors: int,
    view_to_cart_pct: float,
    cart_to_buy_pct: float,
    cart_lift_pp: float,
    aov: float,
    gross_margin_pct: float,
    discount_cost_pct: float,
) -> dict:
    """Compute baseline vs. post-intervention funnel conversion and revenue impact."""
    cart_users = visitors * (view_to_cart_pct / 100.0)
    base_orders = cart_users * (cart_to_buy_pct / 100.0)
    base_e2e_pct = (base_orders / visitors) * 100.0 if visitors else 0.0

    new_cart_to_buy = min(100.0, cart_to_buy_pct + cart_lift_pp)
    new_orders = cart_users * (new_cart_to_buy / 100.0)
    new_e2e_pct = (new_orders / visitors) * 100.0 if visitors else 0.0

    inc_orders = max(0.0, new_orders - base_orders)
    inc_gmv = inc_orders * aov
    effective_margin = max(0.0, (gross_margin_pct - discount_cost_pct) / 100.0)
    inc_gross_profit = inc_gmv * effective_margin

    return {
        "cart_users": int(round(cart_users)),
        "base_orders": int(round(base_orders)),
        "new_orders": int(round(new_orders)),
        "inc_orders": int(round(inc_orders)),
        "base_e2e_pct": base_e2e_pct,
        "new_e2e_pct": new_e2e_pct,
        "new_cart_to_buy": new_cart_to_buy,
        "inc_gmv": inc_gmv,
        "inc_gross_profit": inc_gross_profit,
    }


def estimate_ab_sample_size(baseline_rate: float, mde_pp: float) -> int:
    """Approximate per-variant sample size for 80% power and 5% two-sided alpha."""
    p1 = baseline_rate
    p2 = min(0.99, baseline_rate + (mde_pp / 100.0))
    if p2 <= p1:
        return 0
    z_alpha = 1.96
    z_beta = 0.84
    p_bar = (p1 + p2) / 2.0
    num = (
        z_alpha * math.sqrt(2 * p_bar * (1 - p_bar))
        + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    ) ** 2
    return int(math.ceil(num / ((p2 - p1) ** 2)))


def load_backlog() -> pd.DataFrame:
    """Load the Jira backlog CSV bundled with the repository."""
    csv_path = Path(__file__).parent / "backlog" / "jira_epics_stories.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)
    return pd.DataFrame()


def main() -> None:
    st.title("🛒 E-Commerce Funnel Diagnostics & Cart-Recovery Simulator")
    st.markdown(
        "Product case study grounded in **2.76M+ Retail Rocket events (`1.41M` visitors)** — "
        "sizing checkout recovery opportunities, RICE-prioritized user stories, and A/B test power."
    )

    st.sidebar.header("Funnel & Margin Assumptions")
    visitors = st.sidebar.number_input(
        "Monthly / Cohort Visitors", min_value=10_000, max_value=5_000_000, value=BASELINE_VISITORS, step=50_000
    )
    view_to_cart = st.sidebar.slider("View -> Add-to-Cart (%)", 1.0, 10.0, BASELINE_VIEW_TO_CART, 0.05)
    cart_to_buy = st.sidebar.slider("Baseline Cart -> Purchase (%)", 10.0, 60.0, BASELINE_CART_TO_BUY, 0.1)
    cart_lift = st.sidebar.slider("Expected Cart-Recovery Lift (+pp)", 0.5, 15.0, 4.5, 0.5)
    aov = st.sidebar.number_input("Average Order Value ($)", min_value=10, max_value=500, value=48, step=2)
    margin = st.sidebar.slider("Gross Margin (%)", 10, 70, 32)
    discount_cost = st.sidebar.slider("Avg Recovery Incentive Cost (% of AOV)", 0.0, 15.0, 2.0, 0.5)

    proj = compute_funnel_projection(
        visitors, view_to_cart, cart_to_buy, cart_lift, aov, margin, discount_cost
    )

    tab1, tab2, tab3 = st.tabs(
        ["1. Funnel & Opportunity Sizing", "2. Prioritized Jira Backlog", "3. A/B Test Calculator"]
    )

    with tab1:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Cart Sessions", f"{proj['cart_users']:,}")
        c2.metric(
            "End-to-End Conversion",
            f"{proj['new_e2e_pct']:.2f}%",
            delta=f"+{proj['new_e2e_pct'] - proj['base_e2e_pct']:.2f} pp",
        )
        c3.metric("Incremental Orders", f"+{proj['inc_orders']:,}")
        c4.metric("Incremental Gross Profit", f"${proj['inc_gross_profit']:,.0f}")

        funnel_df = pd.DataFrame(
            {
                "Stage": ["Product View", "Add to Cart", "Purchase (Baseline)", "Purchase (With Recovery)"],
                "Users": [visitors, proj["cart_users"], proj["base_orders"], proj["new_orders"]],
                "Scenario": ["Baseline", "Baseline", "Baseline", "Projected"],
            }
        )
        fig = px.bar(
            funnel_df,
            x="Stage",
            y="Users",
            color="Scenario",
            text_auto=",",
            color_discrete_map={"Baseline": "#1f77b4", "Projected": "#2ca02c"},
        )
        fig.update_layout(yaxis_type="log", yaxis_title="Visitors (Log Scale)")
        st.plotly_chart(fig, width="stretch")

    with tab2:
        st.subheader("3 Epics & 9 Prioritized User Stories")
        backlog_df = load_backlog()
        if not backlog_df.empty:
            epics = ["All"] + sorted(backlog_df["Epic"].unique().tolist())
            chosen_epic = st.selectbox("Filter by Epic", epics)
            view_df = (
                backlog_df
                if chosen_epic == "All"
                else backlog_df[backlog_df["Epic"] == chosen_epic]
            )
            st.dataframe(
                view_df.sort_values("RICE_Score", ascending=False),
                width="stretch",
                hide_index=True,
            )

    with tab3:
        st.subheader("A/B Test Sample Size & Runtime Estimator")
        mde = st.slider("Minimum Detectable Effect on Cart-to-Purchase (+pp)", 1.0, 10.0, 3.0, 0.5)
        daily_cart_traffic = st.number_input(
            "Daily Add-to-Cart Visitors", min_value=100, max_value=100_000, value=1_100, step=100
        )
        sample_per_arm = estimate_ab_sample_size(cart_to_buy / 100.0, mde)
        total_needed = sample_per_arm * 2
        est_days = math.ceil(total_needed / daily_cart_traffic) if daily_cart_traffic else 0

        a1, a2, a3 = st.columns(3)
        a1.metric("Required per Variant (50/50)", f"{sample_per_arm:,}")
        a2.metric("Total Cart Sessions Needed", f"{total_needed:,}")
        a3.metric("Estimated Test Duration", f"{est_days} days")

        st.info(
            "**Guardrails:** Monitor Gross Margin per Order (`<= 1.5%` drop), Cancellation Rate (`<= +0.5 pp`), and Checkout Latency (`p95 < 2.0s`)."
        )


if __name__ == "__main__":
    main()
