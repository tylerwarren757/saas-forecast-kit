"""Generates plan vs actual variance reports."""

import logging

import pandas as pd

from plan.compare import compare_plan_vs_actual
from plan.store import PlanStore

logger = logging.getLogger(__name__)


def generate_plan_report(
    store: PlanStore,
    actuals: pd.DataFrame,
    version: str,
    output_path: str | None = None,
) -> pd.DataFrame:
    """Generate a plan vs actual report for a given plan version.

    Args:
        store: Initialized PlanStore instance.
        actuals: DataFrame with target_date and mrr columns.
        version: Plan version label to compare against.
        output_path: If provided, writes the report CSV to this path.

    Returns:
        DataFrame with variance analysis columns.
    """
    plan = store.get_plan(version)

    if plan.empty:
        logger.warning("No plan found for version '%s'", version)
        return pd.DataFrame()

    report = compare_plan_vs_actual(plan, actuals)

    if output_path:
        report.to_csv(output_path, index=False)
        logger.info("Plan report written to %s", output_path)

    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate plan vs actual report")
    parser.add_argument("--db", required=True, help="Path to SQLite DB")
    parser.add_argument("--actuals", required=True, help="Path to actuals CSV")
    parser.add_argument("--version", required=True, help="Plan version label")
    parser.add_argument("--output", default="data/processed/plan_report.csv")
    args = parser.parse_args()

    store = PlanStore(args.db)
    actuals_df = pd.read_csv(args.actuals, parse_dates=["target_date"])
    generate_plan_report(store, actuals_df, args.version, output_path=args.output)
