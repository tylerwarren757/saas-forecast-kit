import pandas as pd
import pytest

from accuracy.metrics import bias, mape, rmse


@pytest.fixture
def sample_pairs() -> tuple[pd.Series, pd.Series]:
    actuals = pd.Series([100.0, 200.0, 300.0, 400.0])
    forecasts = pd.Series([110.0, 190.0, 315.0, 380.0])
    return actuals, forecasts


def test_mape_perfect_forecast():
    a = pd.Series([100.0, 200.0])
    f = pd.Series([100.0, 200.0])
    assert mape(a, f) == pytest.approx(0.0)


def test_mape_known_value(sample_pairs):
    actuals, forecasts = sample_pairs
    result = mape(actuals, forecasts)
    assert 0.0 < result < 0.1


def test_rmse_perfect_forecast():
    a = pd.Series([100.0, 200.0])
    f = pd.Series([100.0, 200.0])
    assert rmse(a, f) == pytest.approx(0.0)


def test_bias_over_forecast():
    a = pd.Series([100.0, 100.0])
    f = pd.Series([110.0, 110.0])
    assert bias(a, f) == pytest.approx(10.0)


def test_bias_under_forecast():
    a = pd.Series([100.0, 100.0])
    f = pd.Series([90.0, 90.0])
    assert bias(a, f) == pytest.approx(-10.0)
