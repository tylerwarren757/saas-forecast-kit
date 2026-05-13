# Forecasting Portfolio — Claude Code Instructions

## Background & Context

### Who I Am
I'm a data professional currently employed at Salesforce (~$230K W-2 salary) building this as a backup plan in case of layoff. My core expertise is in time series and ML-based forecasting, and I'm experienced with AI-native workflows — Claude Code, Cursor, MCP/RAG, skills — to deliver business outcomes efficiently (automated reports, updated forecasts, accuracy/stability calculations, etc.).

### Why This Project Exists
This portfolio is the foundation of a planned solo AI forecasting consultancy targeting SaaS companies. It serves two purposes:
1. Demonstrate credibility to prospective clients (the public GitHub repo is the artifact)
2. Become the actual delivery infrastructure when I take on engagements

The business is being built quietly while employed, within the bounds of my employment agreement. All code here is built from general domain knowledge and open-source tooling — no proprietary employer IP.

### Target Market
Series A–C SaaS companies (20–200 employees) with finance or RevOps teams that have outgrown spreadsheet forecasting but can't justify a full-time data science hire. The buyer persona is VP of Finance, Head of RevOps, or CFO.

### Business Model (for context when building features)
- **Audit engagements** — $2,000–$5,000 one-time, entry point
- **Build engagements** — $10,000–$30,000, end-to-end pipeline delivery
- **Retainer / fractional DS** — $3,000–$8,000/month, ongoing model maintenance, weekly cadence meetings, async support (~15–25 hrs/month per client)

### Revenue & Expense Targets
To replace $230K W-2 salary, gross revenue needed is ~$280–300K/year due to self-employment costs:
- Self-employment tax: ~$20–25K/year
- Health insurance (out of pocket): ~$15–25K/year
- Tools, legal, insurance (E&O), marketing: ~$8–14K/year
- **Total overhead: ~$45–65K/year**

Realistic scenarios once established:
- Conservative: 2 build projects + 1 retainer client → ~$50K (side income phase)
- Moderate: 3 projects + 2 retainers → ~$100K
- Salary replacement: 2–3 projects + 3–4 retainers at $5K/month → ~$280–300K

The retainer model is the goal — 3–4 retainer clients at $5K/month + 2 project engagements/year gets to salary replacement. Each retainer client is essentially "fractional data scientist" embedded in their planning cadence.

### Timeline
6–12 months of steady prep before the business is ready to launch. Currently in early build phase.

---

## Project Purpose
Personal portfolio project demonstrating production-grade ML forecasting skills for consulting prospects.
Target audience: SaaS finance, RevOps, and FP&A teams at Series A–C companies.
Goal: Showcase clean, maintainable, well-documented systems — not just models.

## System Overview
Three loosely coupled modules:

1. **Forecast Engine** (`/forecast`) — generates forecasts from time series data
2. **Accuracy Tracker** (`/accuracy`) — tracks model performance over time (MAPE, RMSE, bias)
3. **Plan of Record** (`/plan`) — stores approved forecasts, tracks actuals vs plan, flags variance

Each module should be independently runnable and importable by the others.

## Stack
- Python 3.11+
- pandas, numpy, scipy for data manipulation
- statsmodels (ETS, ARIMA/SARIMA), prophet, and/or sktime for modeling
- scikit-learn for preprocessing and evaluation utilities
- SQLite (via sqlite3 or SQLAlchemy) for local persistence — no external DB required
- plotly or matplotlib for visualizations
- pytest for testing
- pydantic for config/schema validation
- uv for package management (preferred over pip)

## Project Structure
```
/
├── CLAUDE.md
├── README.md
├── pyproject.toml
├── data/
│   ├── raw/          # input CSVs — never modified by code
│   ├── processed/    # cleaned, transformed data
│   └── sample/       # synthetic demo data for portfolio showcasing
├── forecast/
│   ├── __init__.py
│   ├── models.py     # model wrappers (Prophet, ETS, etc.)
│   ├── pipeline.py   # end-to-end forecast generation
│   └── config.py     # pydantic config schemas
├── accuracy/
│   ├── __init__.py
│   ├── metrics.py    # MAPE, RMSE, bias, stability calcs
│   ├── tracker.py    # logs actuals vs forecast to SQLite
│   └── report.py     # generates accuracy summary reports
├── plan/
│   ├── __init__.py
│   ├── store.py      # plan of record persistence
│   ├── compare.py    # actuals vs plan variance analysis
│   └── report.py     # generates plan vs actual reports
├── notebooks/        # exploratory work only, not production code
├── tests/
│   ├── test_forecast.py
│   ├── test_accuracy.py
│   └── test_plan.py
└── docs/
    ├── architecture.md
    └── demo-walkthrough.md
```

## Commands
```bash
uv run python -m forecast.pipeline        # run forecast generation
uv run python -m accuracy.report          # generate accuracy report
uv run python -m plan.report              # generate plan vs actual report
uv run pytest                             # run all tests
uv run pytest tests/test_forecast.py -v   # run specific test file
```

## Core Principles

**Design for the client, not the model.** Every output — forecast, report, chart — should be readable by a non-technical FP&A user. Avoid jargon in outputs.

**Maintainability over cleverness.** The point is that a client's team can understand and maintain what we build. Prefer explicit, readable code over terse one-liners.

**Schema-first.** Define pydantic models for all inputs and outputs before writing transformation logic. Catch bad data early.

**Reproducibility.** All forecasts must be reproducible given the same input data and config. Set random seeds. Log model parameters alongside outputs.

**Separation of concerns.** Forecast generation, accuracy tracking, and plan-of-record are separate concerns. Don't couple them tightly.

## Coding Conventions
- Type hints on all function signatures
- Docstrings on all public functions (Google style)
- No hardcoded file paths — use config or CLI args
- All dataframes should have explicit dtypes set on load
- Date columns always parsed as `pd.Timestamp`, stored as ISO 8601 strings in SQLite
- Use `logging` not `print` for runtime messages
- Tests should use synthetic data, never real data

## What This Is NOT
- Not a production SaaS system — keep dependencies minimal and local
- Not a research notebook — code should be clean enough to hand to a client
- Not a black box — every model decision should be logged and inspectable

## Reference Docs
For deeper context, load these when relevant:
- `@docs/architecture.md` — module interaction design
- `@docs/demo-walkthrough.md` — how to demo this to a prospect

## Portfolio Intent
When building features, ask: "Would a VP of Finance at a 100-person SaaS company understand what this does and trust it?" If not, simplify the output layer even if the internals are complex.
