from __future__ import annotations

from .detect import Anomaly


def _fmt(metric: str, value: float) -> str:
    if metric in {"conversion_rate", "refund_rate"}:
        return f"{value:.2%}" if value <= 1 else f"{value:.2f}"
    if metric in {"revenue", "marketing_cost", "refunds", "aov", "cac"}:
        return f"${value:,.2f}"
    if metric == "roas":
        return f"{value:.2f}x"
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:,.2f}"


def build_business_summary(anomalies: list[Anomaly], business_name: str = "ShopFlow D2C") -> str:
    if not anomalies:
        return (
            f"{business_name} daily check: no concerning anomalies detected versus the recent "
            f"14-day baseline. Key metrics appear within normal operating range."
        )

    up = [a for a in anomalies if a.direction == "up"]
    down = [a for a in anomalies if a.direction == "down"]

    parts: list[str] = []
    if up:
        bits = ", ".join(
            f"{a.metric.replace('_', ' ')} ({_fmt(a.metric, a.latest_value)}, "
            f"{a.pct_change_vs_baseline:+.1f}% vs baseline)"
            for a in up[:3]
        )
        parts.append(f"Rising unusually: {bits}.")
    if down:
        bits = ", ".join(
            f"{a.metric.replace('_', ' ')} ({_fmt(a.metric, a.latest_value)}, "
            f"{a.pct_change_vs_baseline:+.1f}% vs baseline)"
            for a in down[:3]
        )
        parts.append(f"Falling unusually: {bits}.")

    # Business interpretation heuristics
    metrics = {a.metric for a in anomalies}
    interpretation = []
    if "traffic" in metrics and "conversion_rate" in metrics:
        interpretation.append(
            "Traffic is rising while conversion is falling — this often means lower-quality "
            "traffic or a broken checkout/landing-page experience, not healthy growth."
        )
    if "marketing_cost" in metrics or "cac" in metrics:
        interpretation.append(
            "Acquisition cost pressure is increasing, so paid campaigns may need an immediate review."
        )
    if "refunds" in metrics or "refund_rate" in metrics:
        interpretation.append(
            "Refunds are elevated, which can erase margin even if top-line revenue looks fine."
        )
    if "revenue" in metrics and "conversion_rate" in metrics:
        interpretation.append(
            "Revenue movement should be interpreted together with conversion quality before celebrating volume."
        )

    if not interpretation:
        interpretation.append(
            "These movements are outside the recent normal range and deserve a same-day review."
        )

    action = (
        "Recommended next checks: campaign targeting quality, landing-page/checkout funnel, "
        "and refund reasons for the last 7 days."
    )

    return (
        f"{business_name} anomaly alert for {anomalies[0].latest_date}. "
        + " ".join(parts)
        + " "
        + " ".join(interpretation)
        + " "
        + action
    )


def build_markdown_report(anomalies: list[Anomaly], summary: str) -> str:
    lines = [
        "# AI Anomaly Agent Report",
        "",
        "## Business summary",
        summary,
        "",
        "## Detected anomalies",
    ]
    if not anomalies:
        lines.append("- None")
    else:
        lines.append("| Metric | Latest | Baseline | Change | Z-score | Direction | Severity |")
        lines.append("|---|---:|---:|---:|---:|---|---|")
        for a in anomalies:
            lines.append(
                f"| {a.metric} | {_fmt(a.metric, a.latest_value)} | "
                f"{_fmt(a.metric, a.baseline_mean)} | {a.pct_change_vs_baseline:+.1f}% | "
                f"{a.z_score:+.2f} | {a.direction} | {a.severity} |"
            )
    lines.extend(
        [
            "",
            "## Detection logic",
            "- Baseline: 14-day window ending 7 days before the latest date (avoids recent-week pollution)",
            "- Flag when |z-score| >= 2.0 **or** |% change| >= 20%",
            "- Alert only on **concerning** business directions (e.g. conversion down, refunds up)",
            "",
            "## Why this matters",
            "This agent prevents spreadsheet surprises by watching daily KPIs and emailing the team when something moves abnormally.",
        ]
    )
    return "\n".join(lines)
