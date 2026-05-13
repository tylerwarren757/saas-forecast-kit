"""Plan of record persistence — stores board-approved forecasts in SQLite."""

import logging
from datetime import date

import pandas as pd
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)

_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS plan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT NOT NULL,
    approved_at TEXT NOT NULL,
    target_date TEXT NOT NULL,
    planned_mrr REAL NOT NULL,
    notes TEXT
)
"""


class PlanStore:
    """Stores and retrieves versioned plan-of-record forecasts.

    Args:
        db_path: Path to SQLite database file.
    """

    def __init__(self, db_path: str) -> None:
        self._engine = create_engine(f"sqlite:///{db_path}")
        with self._engine.connect() as conn:
            conn.execute(text(_CREATE_TABLE))
            conn.commit()

    def save_plan(
        self,
        forecasts: pd.DataFrame,
        version: str,
        notes: str = "",
    ) -> None:
        """Save a versioned plan of record.

        Args:
            forecasts: DataFrame with columns: target_date, planned_mrr.
            version: Version label (e.g. "FY25Q3-board").
            notes: Optional annotation about this plan version.
        """
        rows = forecasts.copy()
        rows["version"] = version
        rows["approved_at"] = date.today().isoformat()
        rows["notes"] = notes
        rows["target_date"] = pd.to_datetime(rows["target_date"]).dt.strftime("%Y-%m-%d")
        rows.to_sql("plan", self._engine, if_exists="append", index=False)
        logger.info("Saved plan version '%s' (%d rows)", version, len(rows))

    def get_plan(self, version: str) -> pd.DataFrame:
        """Retrieve a specific plan version.

        Args:
            version: Version label to retrieve.

        Returns:
            DataFrame with columns: target_date, planned_mrr, notes.
        """
        return pd.read_sql(
            "SELECT * FROM plan WHERE version = :v ORDER BY target_date",
            self._engine,
            params={"v": version},
        )

    def list_versions(self) -> list[str]:
        """Return all saved plan version labels."""
        with self._engine.connect() as conn:
            result = conn.execute(text("SELECT DISTINCT version FROM plan ORDER BY approved_at"))
            return [row[0] for row in result]
