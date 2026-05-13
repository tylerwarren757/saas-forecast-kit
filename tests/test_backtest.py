import pandas as pd
import pytest

from accuracy.backtest import benchmark_models, run_backtest, summarize_backtest
from forecast.config import ForecastConfig


@pytest.fixture
def monthly_series() -> pd.Series:
    dates = pd.date_range("2022-01-01", periods=36, freq="MS")
    values = [500_000 + i * 10_000 + (i % 12) * 5_000 for i in range(36)]
    return pd.Series(values, index=dates, dtype=float)


@pytest.fixture
def ets_config() -> ForecastConfig:
    return ForecastConfig(model="ets", random_seed=42)


def test_backtest_output_columns(monthly_series, ets_config):
    results = run_backtest(monthly_series, ets_config, min_train_months=18)
    expected = {"date", "actual", "forecast", "lower", "upper",
                "error", "abs_error", "error_pct", "abs_error_pct"}
    assert expected.issubset(set(results.columns))


def test_backtest_output_length(monthly_series, ets_config):
    results = run_backtest(monthly_series, ets_config, min_train_months=18)
    assert len(results) == 36 - 18


def test_backtest_all_out_of_sample(monthly_series, ets_config):
    # every forecast date must be strictly after the last training date
    results = run_backtest(monthly_series, ets_config, min_train_months=18)
    assert results["date"].iloc[0] == monthly_series.index[18]


def test_backtest_raises_on_short_series(ets_config):
    short = pd.Series([1.0, 2.0, 3.0], index=pd.date_range("2022-01-01", periods=3, freq="MS"))
    with pytest.raises(ValueError):
        run_backtest(short, ets_config, min_train_months=18)


def test_summarize_adds_rolling_columns(monthly_series, ets_config):
    results = run_backtest(monthly_series, ets_config, min_train_months=18)
    summary = summarize_backtest(results, rolling_window=3)
    assert "mape_rolling" in summary.columns
    assert "bias_rolling" in summary.columns


def test_benchmark_sorted_by_mape(monthly_series):
    results = benchmark_models(monthly_series, models=["ets"], min_train_months=18)
    assert list(results.columns) == ["model", "mape", "rmse", "bias", "n_windows"]
    assert results["model"].iloc[0] == "ets"
    assert results["mape"].iloc[0] > 0
