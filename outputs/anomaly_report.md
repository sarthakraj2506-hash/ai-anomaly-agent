# AI Anomaly Agent Report

## Business summary
ShopFlow D2C anomaly alert for 2026-08-16. Rising unusually: cac ($48.56, +82.5% vs baseline), marketing cost ($19,521.63, +100.6% vs baseline), refunds ($778.23, +46.3% vs baseline). Falling unusually: roas (1.03x, -45.0% vs baseline), conversion rate (2.42%, -22.8% vs baseline). Acquisition cost pressure is increasing, so paid campaigns may need an immediate review. Refunds are elevated, which can erase margin even if top-line revenue looks fine. Recommended next checks: campaign targeting quality, landing-page/checkout funnel, and refund reasons for the last 7 days.

## Detected anomalies
| Metric | Latest | Baseline | Change | Z-score | Direction | Severity |
|---|---:|---:|---:|---:|---|---|
| cac | $48.56 | $26.60 | +82.5% | +9.19 | up | high |
| marketing_cost | $19,521.63 | $9,733.56 | +100.6% | +9.10 | up | high |
| roas | 1.03x | 1.87x | -45.0% | -5.42 | down | high |
| conversion_rate | 2.42% | 3.14% | -22.8% | -3.31 | down | high |
| refunds | $778.23 | $532.05 | +46.3% | +3.16 | up | high |
| refund_rate | 3.85% | 2.94% | +31.0% | +2.35 | up | medium |

## Detection logic
- Baseline: 14-day window ending 7 days before the latest date (avoids recent-week pollution)
- Flag when |z-score| >= 2.0 **or** |% change| >= 20%
- Alert only on **concerning** business directions (e.g. conversion down, refunds up)

## Why this matters
This agent prevents spreadsheet surprises by watching daily KPIs and emailing the team when something moves abnormally.