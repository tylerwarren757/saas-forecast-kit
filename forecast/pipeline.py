"""End-to-end forecast generation pipeline."""

import logging

import pandas as pd

from forecast.config import ForecastConfig
from forecast.models import BaseForecaster, ETSForecaster, ProphetForecaster

logger = logging.getLogger(__name__)

_MODEL_REGISTRY: dict[str, type[BaseForecaster]] = {
    "ets": ETSForecaster,
    "prophet": ProphetForecaster,
}


def run_forecast(data_path: str, config: ForecastConfig) -> pd.DataFrame:
    """Run end-to-end forecast generation from a CSV file.

    Args:
        data_path: Path to CSV with date and MRR columns.
        config: ForecastConfig controlling model, horizon, and output path.

    Returns:
        DataFrame with columns: date, forecast, lower, upper.
    """
    df = pd.read_csv(data_path, parse_dates=[config.date_col])
    df[config.date_col] = pd.to_datetime(df[config.date_col])
    df = df.sort_values(config.date_col)

    series = df.set_index(config.date_col)[config.target_col].astype(float)

    forecaster_cls = _MODEL_REGISTRY[config.model]
    forecaster = forecaster_cls(random_seed=config.random_seed)
    forecaster.fit(series)
    result = forecaster.predict(config.horizon_months)

    result.to_csv(config.output_path, index=False)
    logger.info("Forecast written to %s", config.output_path)
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run MRR forecast")
    parser.add_argument("--data", required=True, help="Path to input CSV")
    parser.add_argument("--model", default="ets", choices=["ets", "prophet"])
    parser.add_argument("--horizon", type=int, default=12)
    parser.add_argument("--output", default="data/processed/forecast.csv")
    args = parser.parse_args()

    cfg = ForecastConfig(
        model=args.model,
        horizon_months=args.horizon,
        output_path=args.output,
    )
    run_forecast(args.data, cfg)
