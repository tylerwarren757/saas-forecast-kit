from pydantic import BaseModel, Field
from typing import Literal


class ForecastConfig(BaseModel):
    """Configuration for a forecast run."""

    model: Literal["ets", "prophet", "arima"] = "ets"
    horizon_months: int = Field(default=12, ge=1, le=36)
    confidence_interval: float = Field(default=0.80, ge=0.5, le=0.99)
    random_seed: int = 42
    date_col: str = "date"
    target_col: str = "mrr"
    output_path: str = "data/processed/forecast.csv"
