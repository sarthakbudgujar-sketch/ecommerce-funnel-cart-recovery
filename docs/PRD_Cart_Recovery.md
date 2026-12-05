# PRD: Cart Recovery & Frictionless Checkout Flow

**Owner:** Sarthak Budgujar | **Status:** Proposed (v1.0) | **Target Release:** Q1

---

## 1. Context & Problem Statement
Funnel instrumentation over **2.76M+ Retail Rocket events (`1.41M` unique visitors)** shows:
- **View → Add-to-Cart:** `2.35%`
- **Add-to-Cart → Transaction:** `30.22%` (`69.78%` cart abandonment)
- **End-to-End Visitor Conversion:** `0.71%`

While top-of-funnel merchandising affects initial add-to-cart intent, **cart abandoners represent our highest-intent, lowest-CAC recovery lever**. Users drop off at checkout due to surprise shipping/fee costs, forced account creation, and lack of cross-session cart persistence.

## 2. Goals & Non-Goals
- **Primary Goal:** Lift `Cart-to-Transaction` rate from `30.22%` to `>= 34.50%` (+4.3 pp) without eroding gross margin.
- **Secondary Goal:** Increase guest checkout completion speed and repeat-session cart recovery.
- **Non-Goals (v1):** Full loyalty program overhaul, catalog pricing changes, or payment gateway re-platforming.

## 3. Proposed Solution & User Flows (Figma Wireframe Scope)
1. **Upfront Delivery & Fee Estimator on Cart Drawer (Epic 1):** Show estimated delivery date and total landed cost before checkout step 1 to eliminate surprise drop-offs.
2. **1-Click Guest Checkout + Persistent Cart Link (Epic 2):** Allow email/phone OTP checkout without mandatory password creation and persist cart state across sessions.
3. **Timed Exit-Intent & Cart Reminder Nudge (Epic 3):** Trigger a 2-hour post-abandonment reminder (with free-shipping threshold progress before offering any discount).

## 4. RICE Prioritization Summary
| Initiative | Reach / qtr | Impact | Confidence | Effort (wks) | RICE Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Upfront Fee & ETA Estimator | 33,000 | 2.0 | 85% | 2.0 | **28,050** |
| 1-Click Guest Checkout | 33,000 | 3.0 | 80% | 4.0 | **19,800** |
| Persistent Cart + 2h Reminder Nudge | 23,000 | 2.0 | 75% | 3.0 | **11,500** |

## 5. Experiment Design (A/B Test)
- **Hypothesis:** Displaying landed shipping/fee transparency inside the cart drawer before checkout entry reduces checkout shock and increases `Cart-to-Transaction` conversion by `>= 3.0 pp`.
- **Randomization Unit:** `visitor_id` (50% Control / 50% Treatment at first `addtocart` event).
- **Primary Metric:** `Cart-to-Transaction Conversion Rate` (`transactions / cart_sessions`).
- **Secondary Metrics:** Checkout Start Rate, Time-to-Purchase (median minutes).
- **Guardrail Metrics:** Gross Margin per Order (must not drop `> 1.5%`), Order Cancellation/Return Rate (`<= baseline + 0.5 pp`), Page Load Latency (`p95 < 2.0s`).
