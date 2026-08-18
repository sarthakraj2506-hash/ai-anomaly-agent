# AI Anomaly Agent — Excel Business Metrics Watcher

Portfolio project for **Data Analyst / Business Analyst** roles.

This is not another static EDA notebook. It is a small **watcher** that:
1. Reads daily business metrics from Excel  
2. Detects unusual movement vs a recent baseline  
3. Explains the issue in plain English  
4. Writes an alert email (and can send it via SMTP)

> Business value: **prevent surprises**, not just draw charts.

---

## Problem

Managers should not have to open spreadsheets every morning to notice that conversion crashed while paid traffic spiked.

## What the agent does

| Layer | Behavior |
|---|---|
| Input | Excel file (`date`, revenue, orders, conversion, traffic, cost, refunds, …) |
| Processing | Clean missing values, compute CAC/ROAS if needed |
| Detection | Compare latest day vs prior **14-day** baseline (`z-score` + `% change`) |
| Intelligence | Business-friendly summary (what moved, why it matters, what to check) |
| Output | Markdown report + sample email + alert log + sparklines |

## Quick start

```powershell
cd ai-anomaly-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Create sample ShopFlow D2C data (includes intentional anomalies in last 7 days)
python data\generate_sample_data.py

# Run the watcher
python src\anomaly_agent\run.py --no-email
```

Outputs land in `outputs/`:
- `anomaly_report.md`
- `sample_alert_email.txt`
- `anomalies.csv`
- `alert_log.csv`
- `charts/*.png`

### Optional live email
Copy `config.example.env` → `.env`, fill SMTP settings, then run without `--no-email`.

## Detection logic (simple and explainable)

An anomaly is flagged when the latest day is compared with a **14-day baseline ending 7 days earlier** (so a bad recent week does not redefine “normal”):

- `|z-score| >= 2.0` **or**
- `|percent change| >= 20%`

Only **concerning** directions create alerts, for example:
- conversion / ROAS **down**
- refunds / CAC / marketing cost **up**

Favorable moves are logged in analysis but do not spam the inbox.

## Sample alert (excerpt)

```text
Subject: [Anomaly Alert] ShopFlow D2C — concerning metrics detected

Traffic is rising while conversion is falling — this often means lower-quality
traffic or a broken checkout experience, not healthy growth. Acquisition cost
pressure is increasing...
```

Full sample after a run: [`outputs/sample_alert_email.txt`](outputs/sample_alert_email.txt)

## Before vs after

See [`demos/before_after.md`](demos/before_after.md):
- **Before:** revenue looks “up”, easy to miss the quality problem  
- **After:** agent links traffic ↑ + conversion ↓ + CAC ↑ and asks for a same-day funnel/campaign review

## Project structure

```text
ai-anomaly-agent/
├── data/
│   ├── generate_sample_data.py
│   └── business_metrics.xlsx          # generated
├── src/anomaly_agent/
│   ├── load_data.py
│   ├── detect.py
│   ├── summarize.py
│   ├── alert.py
│   └── run.py
├── outputs/                           # reports, email, charts, log
├── demos/before_after.md
├── requirements.txt
└── README.md
```

## Skills demonstrated

- Python (Pandas / NumPy)
- Excel business data handling
- KPI thinking (conversion, CAC, ROAS, refunds)
- Lightweight anomaly detection
- Automation + alerting
- Clear stakeholder communication

## Interview talking points (30 seconds)

1. It automatically reads Excel-based business data  
2. It checks unusual movement in key metrics  
3. It explains the anomaly in plain English  
4. It alerts the team so they can react quickly  
5. I chose automation over a static EDA notebook because managers need a watcher, not more charts

## Limitations (honest)

- Baseline rules are intentionally simple (not a deep ML model)
- Email sending needs SMTP credentials
- Sample dataset is synthetic for demo reproducibility

## Author

Built as a portfolio-ready analytics automation project for fresher DA/BA applications.
