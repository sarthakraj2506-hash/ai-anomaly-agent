from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from anomaly_agent.alert import create_alert
from anomaly_agent.detect import anomalies_to_frame, detect_anomalies
from anomaly_agent.load_data import load_business_excel
from anomaly_agent.summarize import build_business_summary, build_markdown_report


def _save_chart(df: pd.DataFrame, metric: str, out_dir: Path) -> Path | None:
    if metric not in df.columns:
        return None
    out_dir.mkdir(parents=True, exist_ok=True)
    tail = df.tail(30)
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot(tail["date"], tail[metric], marker="o", linewidth=2)
    ax.set_title(f"{metric.replace('_', ' ').title()} — last 30 days")
    ax.set_xlabel("Date")
    ax.set_ylabel(metric)
    fig.autofmt_xdate()
    fig.tight_layout()
    path = out_dir / f"{metric}_last30.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def run(
    excel_path: Path,
    *,
    outputs_dir: Path,
    business_name: str = "ShopFlow D2C",
    send_email: bool = True,
) -> dict:
    outputs_dir.mkdir(parents=True, exist_ok=True)
    charts_dir = outputs_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    df = load_business_excel(excel_path)
    anomalies = detect_anomalies(df)
    summary = build_business_summary(anomalies, business_name=business_name)
    report = build_markdown_report(anomalies, summary)

    report_path = outputs_dir / "anomaly_report.md"
    report_path.write_text(report, encoding="utf-8")

    table = anomalies_to_frame(anomalies)
    table_path = outputs_dir / "anomalies.csv"
    table.to_csv(table_path, index=False)

    alert = create_alert(
        anomalies,
        out_path=outputs_dir / "sample_alert_email.txt",
        business_name=business_name,
        send=send_email,
    )

    # Append alert log
    log_path = outputs_dir / "alert_log.csv"
    log_row = pd.DataFrame(
        [
            {
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "date_checked": df["date"].iloc[-1].strftime("%Y-%m-%d"),
                "anomaly_count": len(anomalies),
                "emailed": alert.emailed,
                "subject": alert.subject,
                "detail": alert.detail,
            }
        ]
    )
    if log_path.exists():
        log_row.to_csv(log_path, mode="a", header=False, index=False)
    else:
        log_row.to_csv(log_path, index=False)

    chart_paths = []
    for metric in [a.metric for a in anomalies[:4]] or ["revenue", "conversion_rate"]:
        p = _save_chart(df, metric, charts_dir)
        if p:
            chart_paths.append(str(p))

    print("=== AI Anomaly Agent ===")
    print(f"Rows loaded: {len(df)}")
    print(f"Anomalies: {len(anomalies)}")
    print(summary)
    print(f"Report: {report_path}")
    print(f"Alert file: {alert.saved_path}")
    print(f"Email: {alert.detail}")
    return {
        "anomaly_count": len(anomalies),
        "summary": summary,
        "report_path": str(report_path),
        "alert_path": str(alert.saved_path),
        "charts": chart_paths,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Anomaly Agent for Excel business metrics")
    parser.add_argument(
        "--excel",
        type=Path,
        default=ROOT / "data" / "business_metrics.xlsx",
        help="Path to business metrics Excel file",
    )
    parser.add_argument(
        "--outputs",
        type=Path,
        default=ROOT / "outputs",
        help="Output folder for report/alert/log",
    )
    parser.add_argument("--business-name", default="ShopFlow D2C")
    parser.add_argument(
        "--no-email",
        action="store_true",
        help="Do not attempt SMTP send (still writes sample alert file)",
    )
    args = parser.parse_args()
    run(
        args.excel,
        outputs_dir=args.outputs,
        business_name=args.business_name,
        send_email=not args.no_email,
    )


if __name__ == "__main__":
    main()
