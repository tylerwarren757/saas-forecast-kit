import pandas as pd
import pytest

from forecast.config import ForecastConfig
from forecast.models import ETSForecaster


@pytest.fixture
def monthly_series() -> pd.Series:
    dates = pd.date_range("2022-01-01", periods=36, freq="MS")
    values = [500_000 + i * 10_000 + (i % 12) * 5_000 for i in range(36)]
    return pd.Series(values, index=dates, dtype=float)


def test_ets_forecaster_output_shape(monthly_series):
    forecaster = ETSForecaster(random_seed=42)
    forecaster.fit(monthly_series)
    result = forecaster.predict(12)
    assert result.shape == (12, 4)
    assert list(result.columns) == ["date", "forecast", "lower", "upper"]


def test_ets_forecaster_bounds(monthly_series):
    forecaster = ETSForecaster(random_seed=42)
    forecaster.fit(monthly_series)
    result = forecaster.predict(12)
    assert (result["lower"] <= result["forecast"]).all()
    assert (result["forecast"] <= result["upper"]).all()


def test_forecast_config_defaults():
    config = ForecastConfig()
    assert config.model == "ets"
    assert config.horizon_months == 12
    assert config.random_seed == 42


def test_predict_requires_fit():
    forecaster = ETSForecaster()
    with pytest.raises(RuntimeError):
        forecaster.predict(3)
