"""SQLite-backed accuracy tracker — logs actuals vs forecasts over time."""

import logging
from datetime import date

import pandas as pd
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)

_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS accuracy_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    logged_at TEXT NOT NULL,
    target_date TEXT NOT NULL,
    forecast REAL NOT NULL,
    actual REAL,
    model TEXT NOT NULL,
    notes TEXT
)
"""


class AccuracyTracker:
    """Logs and retrieves forecast vs actual pairs in SQLite.

    Args:
        db_path: Path to SQLite database file.
    """

    def __init__(self, db_path: str) -> None:
        self._engine = create_engine(f"sqlite:///{db_path}")
        with self._engine.connect() as conn:
            conn.execute(text(_CREATE_TABLE))
            conn.commit()

    def log_forecast(
        self,
        target_date: date,
        forecast: float,
        model: str,
        notes: str = "",
    ) -> None:
        """Record a forecast for a future target date.

        Args:
            target_date: The month being forecasted (first of month).
            forecast: Forecasted MRR value.
            model: Model identifier (e.g. "ets", "prophet").
            notes: Optional free-text annotation.
        """
        row = {
            "logged_at": date.today().isoformat(),
            "target_date": target_date.isoformat(),
            "forecast": forecast,
            "actual": None,
            "model": model,
            "notes": notes,
        }
        pd.DataFrame([row]).to_sql(
            "accuracy_log", self._engine, if_exists="append", index=False
        )
        logger.info("Logged forecast for %s: %.0f", target_date, forecast)

    def log_actual(self, target_date: date, actual: float) -> None:
        """Record the observed MRR for a month.

        Args:
            target_date: The month being closed (first of month).
            actual: Observed MRR value.
        """
        with self._engine.connect() as conn:
            conn.execute(
                text(
                    "UPDATE accuracy_log SET actual = :actual WHERE target_date = :td"
                ),
                {"actual": actual, "td": target_date.isoformat()},
            )
            conn.commit()
        logger.info("Logged actual for %s: %.0f", target_date, actual)

    def get_log(self) -> pd.DataFrame:
        """Return the full accuracy log as a DataFrame."""
        return pd.read_sql("SELECT * FROM accuracy_log ORDER BY target_date", self._engine)
