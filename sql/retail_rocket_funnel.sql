-- BigQuery SQL: Retail Rocket E-Commerce Funnel Diagnostics
-- Dataset expectation: `project.ecommerce.events` with columns (timestamp, visitorid, event, itemid, transactionid)

WITH visitor_stage_flags AS (
  SELECT
    visitorid,
    MAX(CASE WHEN event = 'view' THEN 1 ELSE 0 END) AS has_view,
    MAX(CASE WHEN event = 'addtocart' THEN 1 ELSE 0 END) AS has_cart,
    MAX(CASE WHEN event = 'transaction' THEN 1 ELSE 0 END) AS has_purchase,
    MIN(CASE WHEN event = 'view' THEN timestamp END) AS first_view_ts,
    MIN(CASE WHEN event = 'addtocart' THEN timestamp END) AS first_cart_ts,
    MIN(CASE WHEN event = 'transaction' THEN timestamp END) AS first_purchase_ts
  FROM `ecommerce.events`
  GROUP BY visitorid
),

funnel_counts AS (
  SELECT
    COUNT(*) AS total_visitors,
    SUM(has_view) AS viewed_visitors,
    SUM(CASE WHEN has_view = 1 AND has_cart = 1 THEN 1 ELSE 0 END) AS cart_visitors,
    SUM(CASE WHEN has_view = 1 AND has_cart = 1 AND has_purchase = 1 THEN 1 ELSE 0 END) AS purchased_visitors
  FROM visitor_stage_flags
)

SELECT
  total_visitors,
  viewed_visitors,
  cart_visitors,
  purchased_visitors,
  ROUND(SAFE_DIVIDE(cart_visitors, viewed_visitors) * 100, 2) AS view_to_cart_pct,
  ROUND(SAFE_DIVIDE(purchased_visitors, cart_visitors) * 100, 2) AS cart_to_purchase_pct,
  ROUND(SAFE_DIVIDE(purchased_visitors, viewed_visitors) * 100, 2) AS end_to_end_conversion_pct
FROM funnel_counts;


-- Hourly / Session Time-to-Convert Diagnostic for Cart Abandonment Sizing
SELECT
  CASE
    WHEN TIMESTAMP_DIFF(TIMESTAMP_MILLIS(first_purchase_ts), TIMESTAMP_MILLIS(first_cart_ts), MINUTE) <= 15 THEN '0-15 min'
    WHEN TIMESTAMP_DIFF(TIMESTAMP_MILLIS(first_purchase_ts), TIMESTAMP_MILLIS(first_cart_ts), MINUTE) <= 60 THEN '16-60 min'
    WHEN TIMESTAMP_DIFF(TIMESTAMP_MILLIS(first_purchase_ts), TIMESTAMP_MILLIS(first_cart_ts), HOUR) <= 24 THEN '1-24 hrs'
    ELSE '24+ hrs'
  END AS cart_to_purchase_window,
  COUNT(*) AS converted_visitors
FROM (
  SELECT
    visitorid,
    MIN(CASE WHEN event = 'addtocart' THEN timestamp END) AS first_cart_ts,
    MIN(CASE WHEN event = 'transaction' THEN timestamp END) AS first_purchase_ts
  FROM `ecommerce.events`
  GROUP BY visitorid
)
WHERE first_cart_ts IS NOT NULL
  AND first_purchase_ts IS NOT NULL
  AND first_purchase_ts >= first_cart_ts
GROUP BY 1
ORDER BY converted_visitors DESC;
