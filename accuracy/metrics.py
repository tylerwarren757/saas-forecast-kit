"""Forecast accuracy metrics."""

import numpy as np
import pandas as pd


def mape(actuals: pd.Series, forecasts: pd.Series) -> float:
    """Mean Absolute Percentage Error.

    Args:
        actuals: Observed values.
        forecasts: Forecasted values, aligned by index.

    Returns:
        MAPE as a float (e.g. 0.05 = 5%).
    """
    mask = actuals != 0
    return float(np.mean(np.abs((actuals[mask] - forecasts[mask]) / actuals[mask])))


def rmse(actuals: pd.Series, forecasts: pd.Series) -> float:
    """Root Mean Squared Error.

    Args:
        actuals: Observed values.
        forecasts: Forecasted values, aligned by index.

    Returns:
        RMSE in the same units as the input series.
    """
    return float(np.sqrt(np.mean((actuals - forecasts) ** 2)))


def bias(actuals: pd.Series, forecasts: pd.Series) -> float:
    """Mean forecast bias (positive = over-forecast, negative = under-forecast).

    Args:
        actuals: Observed values.
        forecasts: Forecasted values, aligned by index.

    Returns:
        Mean error as a float.
    """
    return float(np.mean(forecasts - actuals))


def stability(forecasts_over_time: pd.DataFrame, forecast_col: str = "forecast") -> float:
    """Average month-over-month revision magnitude across forecast vintages.

    Args:
        forecasts_over_time: DataFrame indexed by (vintage_date, target_date) with a forecast column.
        forecast_col: Name of the forecast column.

    Returns:
        Mean absolute revision as a float.
    """
    revisions = forecasts_over_time[forecast_col].diff().dropna()
    return float(np.mean(np.abs(revisions)))
