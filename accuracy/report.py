"""Generates accuracy summary reports from the accuracy log."""

import logging

import pandas as pd

from accuracy.metrics import bias, mape, rmse
from accuracy.tracker import AccuracyTracker

logger = logging.getLogger(__name__)


def generate_report(tracker: AccuracyTracker, output_path: str | None = None) -> pd.DataFrame:
    """Generate a monthly accuracy summary from the tracker log.

    Args:
        tracker: Initialized AccuracyTracker instance.
        output_path: If provided, writes the report CSV to this path.

    Returns:
        DataFrame with columns: target_date, forecast, actual, mape, rmse, bias.
    """
    log = tracker.get_log().dropna(subset=["actual"])

    if log.empty:
        logger.warning("No actuals logged yet — report will be empty.")
        return pd.DataFrame()

    log["target_date"] = pd.to_datetime(log["target_date"])
    log = log.sort_values("target_date")

    summary = log[["target_date", "forecast", "actual", "model"]].copy()
    summary["error_pct"] = (summary["forecast"] - summary["actual"]) / summary["actual"]
    summary["abs_error_pct"] = summary["error_pct"].abs()

    rolling = summary.set_index("target_date")[["abs_error_pct", "error_pct"]].rolling(3)
    summary["mape_3m"] = rolling["abs_error_pct"].mean().values
    summary["bias_3m"] = rolling["error_pct"].mean().values

    if output_path:
        summary.to_csv(output_path, index=False)
        logger.info("Accuracy report written to %s", output_path)

    return summary


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate accuracy report")
    parser.add_argument("--db", required=True, help="Path to SQLite DB")
    parser.add_argument("--output", default="data/processed/accuracy_report.csv")
    args = parser.parse_args()

    tracker = AccuracyTracker(args.db)
    generate_report(tracker, output_path=args.output)
