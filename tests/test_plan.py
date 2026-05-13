import tempfile

import pandas as pd
import pytest

from plan.compare import compare_plan_vs_actual
from plan.store import PlanStore


@pytest.fixture
def plan_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "target_date": pd.date_range("2024-01-01", periods=6, freq="MS"),
            "planned_mrr": [800_000.0, 820_000.0, 840_000.0, 860_000.0, 880_000.0, 900_000.0],
        }
    )


@pytest.fixture
def actuals_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "target_date": pd.date_range("2024-01-01", periods=4, freq="MS"),
            "mrr": [810_000.0, 815_000.0, 830_000.0, 820_000.0],
        }
    )


def test_compare_output_columns(plan_df, actuals_df):
    result = compare_plan_vs_actual(plan_df, actuals_df)
    assert "variance" in result.columns
    assert "variance_pct" in result.columns
    assert "status" in result.columns


def test_compare_pending_for_future_months(plan_df, actuals_df):
    result = compare_plan_vs_actual(plan_df, actuals_df)
    pending = result[result["status"] == "pending"]
    assert len(pending) == 2  # last 2 months have no actuals


def test_plan_store_roundtrip(plan_df):
    with tempfile.NamedTemporaryFile(suffix=".db") as f:
        store = PlanStore(f.name)
        store.save_plan(plan_df, version="test-v1")
        retrieved = store.get_plan("test-v1")
        assert len(retrieved) == len(plan_df)
        assert "test-v1" in store.list_versions()
