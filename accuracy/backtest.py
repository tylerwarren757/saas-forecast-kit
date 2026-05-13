"""Walk-forward backtesting engine for forecast model evaluation."""

import logging

import pandas as pd

from accuracy.metrics import bias, mape, rmse
from forecast.config import ForecastConfig
from forecast.models import BaseForecaster, ETSForecaster, ProphetForecaster

logger = logging.getLogger(__name__)

_MODEL_REGISTRY: dict[str, type[BaseForecaster]] = {
    "ets": ETSForecaster,
    "prophet": ProphetForecaster,
}


def run_backtest(
    series: pd.Series,
    config: ForecastConfig,
    min_train_months: int = 18,
) -> pd.DataFrame:
    """Run a walk-forward backtest on a monthly time series.

    Trains on an expanding window starting at min_train_months, generates a
    1-step-ahead forecast for each subsequent month, and records forecast vs.
    actual. All forecasts are strictly out-of-sample.

    Args:
        series: Monthly time series indexed by pd.Timestamp.
        config: ForecastConfig specifying the model to evaluate.
        min_train_months: Minimum months of history before forecasting begins.

    Returns:
        DataFrame with columns: date, actual, forecast, lower, upper,
        error, abs_error, error_pct, abs_error_pct.
    """
    if len(series) <= min_train_months:
        raise ValueError(
            f"Series length ({len(series)}) must exceed "
            f"min_train_months ({min_train_months})."
        )

    forecaster_cls = _MODEL_REGISTRY[config.model]
    records = []

    for i in range(min_train_months, len(series)):
        train = series.iloc[:i]
        actual_date = series.index[i]
        actual = series.iloc[i]

        try:
            forecaster = forecaster_cls(random_seed=config.random_seed)
            forecaster.fit(train)
            pred = forecaster.predict(1)
            forecast = pred["forecast"].iloc[0]
            lower = pred["lower"].iloc[0]
            upper = pred["upper"].iloc[0]
        except Exception as exc:
            logger.warning("Backtest window failed at %s: %s", actual_date, exc)
            forecast = lower = upper = float("nan")

        error = forecast - actual
        error_pct = error / actual if actual != 0 else float("nan")

        records.append({
            "date": actual_date,
            "actual": actual,
            "forecast": forecast,
            "lower": lower,
            "upper": upper,
            "error": error,
            "abs_error": abs(error),
            "error_pct": error_pct,
            "abs_error_pct": abs(error_pct) if error_pct == error_pct else float("nan"),
        })

    results = pd.DataFrame(records)
    valid = results.dropna(subset=["forecast"])
    logger.info(
        "Backtest complete — %d windows, MAPE=%.3f, Bias=%.0f",
        len(valid),
        mape(valid["actual"], valid["forecast"]),
        bias(valid["actual"], valid["forecast"]),
    )
    return results


def summarize_backtest(results: pd.DataFrame, rolling_window: int = 3) -> pd.DataFrame:
    """Add rolling accuracy metrics to a backtest results DataFrame.

    Args:
        results: Output from run_backtest().
        rolling_window: Number of months for rolling MAPE and bias columns.

    Returns:
        Copy of results with additional columns: mape_rolling, bias_rolling.
    """
    out = results.copy()
    out["mape_rolling"] = out["abs_error_pct"].rolling(rolling_window).mean()
    out["bias_rolling"] = out["error_pct"].rolling(rolling_window).mean()
    return out


def benchmark_models(
    series: pd.Series,
    models: list[str],
    min_train_months: int = 18,
    random_seed: int = 42,
) -> pd.DataFrame:
    """Run backtest across multiple models and return a comparative summary.

    Args:
        series: Monthly time series indexed by pd.Timestamp.
        models: Model names to benchmark (e.g. ["ets", "prophet"]).
        min_train_months: Minimum training window size.
        random_seed: Random seed passed to each model for reproducibility.

    Returns:
        DataFrame sorted by MAPE with columns: model, mape, rmse, bias, n_windows.
    """
    rows = []
    for model_name in models:
        logger.info("Benchmarking model: %s", model_name)
        config = ForecastConfig(model=model_name, random_seed=random_seed)
        results = run_backtest(series, config, min_train_months=min_train_months)
        valid = results.dropna(subset=["forecast"])
        rows.append({
            "model": model_name,
            "mape": mape(valid["actual"], valid["forecast"]),
            "rmse": rmse(valid["actual"], valid["forecast"]),
            "bias": bias(valid["actual"], valid["forecast"]),
            "n_windows": len(valid),
        })

    return pd.DataFrame(rows).sort_values("mape").reset_index(drop=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run forecast backtest")
    parser.add_argument("--data", required=True, help="Path to input CSV")
    parser.add_argument("--date-col", default="date")
    parser.add_argument("--target-col", default="mrr")
    parser.add_argument("--model", default="ets", choices=["ets", "prophet"])
    parser.add_argument("--min-train", type=int, default=18)
    parser.add_argument("--output", default="data/processed/backtest_results.csv")
    args = parser.parse_args()

    df = pd.read_csv(args.data, parse_dates=[args.date_col])
    series = df.set_index(args.date_col)[args.target_col].astype(float)

    config = ForecastConfig(model=args.model, date_col=args.date_col, target_col=args.target_col)
    results = run_backtest(series, config, min_train_months=args.min_train)
    results = summarize_backtest(results)
    results.to_csv(args.output, index=False)
    print(results[["date", "actual", "forecast", "error_pct", "mape_rolling"]].to_string(index=False))
