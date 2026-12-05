# E-Commerce Funnel Diagnostics & Cart-Recovery Product Spec

A complete Product Management case study and interactive experimentation tool built around the **Retail Rocket clickstream dataset (2.76M+ events across 1.41M visitors)**. Combines BigQuery SQL funnel diagnostics, a **1-page PRD**, a **RICE-scored Jira backlog (3 epics, 9 user stories)**, and an interactive **Streamlit Opportunity-Sizing & A/B Test Calculator**.

---

## Problem Statement
Analysis of 2.76M+ user events revealed an **end-to-end visitor conversion rate of just 0.71%**, driven by two distinct drop-off bottlenecks:
- **Top-of-Funnel Discovery Gap (`2.35%` view-to-cart):** 97.65% of product viewers never add an item to their cart.
- **Checkout Friction (`30.22%` cart-to-purchase):** Nearly **70% of users who show high purchase intent by adding to cart abandon before transaction completion**.

## Product Artifacts Included
| Artifact | Path | Purpose |
| :--- | :--- | :--- |
| **1-Page PRD & A/B Test Spec** | [`docs/PRD_Cart_Recovery.md`](docs/PRD_Cart_Recovery.md) | Problem framing, target segments, opportunity sizing, wireframe flows, and experiment guardrails |
| **BigQuery Funnel SQL** | [`sql/retail_rocket_funnel.sql`](sql/retail_rocket_funnel.sql) | Stage-by-stage conversion queries (`view -> addtocart -> transaction`) and drop-off cohorts |
| **Jira Backlog (CSV)** | [`backlog/jira_epics_stories.csv`](backlog/jira_epics_stories.csv) | 3 Epics & 9 prioritized user stories with acceptance criteria and RICE scores |
| **Interactive Opportunity Simulator** | [`app.py`](app.py) | Streamlit tool to size conversion lift, incremental orders, and A/B test sample size |

## Opportunity Sizing Snapshot
- Baseline: `1.41M` visitors × `2.35%` view-to-cart = `~33,135` cart sessions × `30.22%` cart-to-purchase = `~10,013` orders (`0.71%` end-to-end).
- Recovering **+5.0 percentage points** of cart abandoners (`30.22% -> 35.22%`) yields **~1,657 incremental orders** and lifts end-to-end conversion from **`0.71%` to `0.83%`** (+16.5% relative lift).

## Run Locally
```bash
git clone https://github.com/sarthakbudgujar-sketch/ecommerce-funnel-cart-recovery.git
cd ecommerce-funnel-cart-recovery
pip install -r requirements.txt
streamlit run app.py
```
