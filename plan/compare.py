"""Actuals vs plan variance analysis."""

import pandas as pd


def compare_plan_vs_actual(
    plan: pd.DataFrame,
    actuals: pd.DataFrame,
    plan_col: str = "planned_mrr",
    actual_col: str = "mrr",
    date_col: str = "target_date",
) -> pd.DataFrame:
    """Merge plan and actuals and compute variance metrics.

    Args:
        plan: DataFrame with target_date and planned_mrr columns.
        actuals: DataFrame with target_date and mrr columns.
        plan_col: Name of the plan value column.
        actual_col: Name of the actual value column.
        date_col: Name of the date column in both DataFrames.

    Returns:
        DataFrame with columns: date, plan, actual, variance, variance_pct, status.
    """
    plan = plan.copy()
    actuals = actuals.copy()

    plan[date_col] = pd.to_datetime(plan[date_col])
    actuals[date_col] = pd.to_datetime(actuals[date_col])

    merged = plan[[date_col, plan_col]].merge(
        actuals[[date_col, actual_col]],
        on=date_col,
        how="left",
    )

    merged["variance"] = merged[actual_col] - merged[plan_col]
    merged["variance_pct"] = merged["variance"] / merged[plan_col]
    merged["status"] = merged["variance_pct"].apply(_classify_variance)

    return merged.rename(columns={date_col: "date", plan_col: "plan", actual_col: "actual"})


def _classify_variance(variance_pct: float) -> str:
    if pd.isna(variance_pct):
        return "pending"
    if variance_pct >= 0.02:
        return "ahead"
    if variance_pct >= -0.05:
        return "on-track"
    return "at-risk"
