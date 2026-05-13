import logging
from abc import ABC, abstractmethod

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


class BaseForecaster(ABC):
    """Abstract base for all forecast model wrappers."""

    def __init__(self, random_seed: int = 42) -> None:
        self.random_seed = random_seed
        self._fitted = False

    @abstractmethod
    def fit(self, series: pd.Series) -> "BaseForecaster":
        """Fit the model to a time series.

        Args:
            series: Monthly time series indexed by pd.Timestamp.

        Returns:
            Self, for method chaining.
        """

    @abstractmethod
    def predict(self, horizon: int) -> pd.DataFrame:
        """Generate a forward forecast.

        Args:
            horizon: Number of months to forecast.

        Returns:
            DataFrame with columns: date, forecast, lower, upper.
        """

    def _require_fitted(self) -> None:
        if not self._fitted:
            raise RuntimeError("Model must be fit before calling predict.")


class ETSForecaster(BaseForecaster):
    """Wrapper around statsmodels ExponentialSmoothing."""

    def fit(self, series: pd.Series) -> "ETSForecaster":
        from statsmodels.tsa.holtwinters import ExponentialSmoothing

        logger.info("Fitting ETS model on %d observations", len(series))
        self._model = ExponentialSmoothing(
            series,
            trend="add",
            seasonal="add",
            seasonal_periods=12,
        ).fit(optimized=True)
        self._fitted = True
        return self

    def predict(self, horizon: int) -> pd.DataFrame:
        self._require_fitted()
        forecast = self._model.forecast(horizon)
        # statsmodels ETS doesn't expose CIs natively — approximate via residual std
        resid_std = np.std(self._model.resid)
        z = 1.28  # ~80% CI
        dates = pd.date_range(
            start=forecast.index[0], periods=horizon, freq="MS"
        )
        return pd.DataFrame(
            {
                "date": dates,
                "forecast": forecast.values,
                "lower": forecast.values - z * resid_std,
                "upper": forecast.values + z * resid_std,
            }
        )


class ProphetForecaster(BaseForecaster):
    """Wrapper around Meta Prophet."""

    def fit(self, series: pd.Series) -> "ProphetForecaster":
        from prophet import Prophet

        logger.info("Fitting Prophet model on %d observations", len(series))
        df = series.reset_index()
        df.columns = ["ds", "y"]
        self._model = Prophet(interval_width=0.80)
        self._model.fit(df)
        self._series = series
        self._fitted = True
        return self

    def predict(self, horizon: int) -> pd.DataFrame:
        self._require_fitted()
        future = self._model.make_future_dataframe(periods=horizon, freq="MS")
        raw = self._model.predict(future).tail(horizon)
        return pd.DataFrame(
            {
                "date": pd.to_datetime(raw["ds"].values),
                "forecast": raw["yhat"].values,
                "lower": raw["yhat_lower"].values,
                "upper": raw["yhat_upper"].values,
            }
        )
