# Architecture

Three loosely coupled modules with a shared SQLite database for persistence.

```
                    ┌─────────────────┐
                    │  Input CSV Data │
                    │  (data/sample/) │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ Forecast Engine │
                    │  /forecast      │
                    └────────┬────────┘
                             │ forecast values
              ┌──────────────┼──────────────┐
              │              │              │
    ┌─────────▼──────┐       │    ┌─────────▼──────┐
    │ Accuracy       │       │    │ Plan of Record │
    │ Tracker        │       │    │ /plan          │
    │ /accuracy      │       │    └────────────────┘
    └────────────────┘       │
                             │
                    ┌────────▼────────┐
                    │   SQLite DB     │
                    │  (local)        │
                    └─────────────────┘
```

## Module Responsibilities

### `forecast/`
- Wraps statsmodels and Prophet behind a common `BaseForecaster` interface
- Config-driven via `ForecastConfig` (Pydantic)
- Always reproducible: random seeds in config, parameters logged

### `accuracy/`
- Logs each forecast at the time it's made (not retroactively)
- When actuals close, they're written back via `log_actual()`
- Reports rolling MAPE, RMSE, and bias — designed to surface model drift

### `plan/`
- Stores versioned board-approved plans (e.g., "FY25Q3-board")
- `compare_plan_vs_actual` merges plan + actuals and classifies each month as ahead / on-track / at-risk / pending
- Reports are the primary deliverable in client-facing cadence meetings

## Data Flow

1. Input CSVs land in `data/raw/` (never modified)
2. `forecast/pipeline.py` reads raw → writes forecast to `data/processed/`
3. `accuracy/tracker.py` logs forecasts to SQLite as they're generated
4. Month closes → actuals logged → `accuracy/report.py` refreshes
5. `plan/store.py` holds the approved plan; `plan/report.py` generates variance report

## Design Decisions

- **SQLite over Postgres**: no external dependencies, fully portable, sufficient for the data volumes of a 200-person SaaS company
- **Pydantic config**: validates all inputs before any computation runs, catches bad data early
- **Separate accuracy log and plan store**: keeps the "what did we predict" history separate from "what did we commit to" — these serve different audiences
