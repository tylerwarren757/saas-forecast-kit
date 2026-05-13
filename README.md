# saas-forecast-kit

Production-grade MRR forecasting for Series A–C SaaS companies.

Built for finance and RevOps teams that have outgrown spreadsheet forecasting but don't need a full-time data science hire.

---

**[Live Demo →](https://tylerwarren757.github.io/saas-forecast-kit/)**

![Heady Partners MRR & Forecast](docs/assets/mrr_forecast.png)

## What It Does

Three loosely coupled modules:

| Module | What it answers |
|---|---|
| **Forecast Engine** | What will our MRR be next quarter? |
| **Accuracy Tracker** | How good have our forecasts been, and is the model drifting? |
| **Plan of Record** | How are we tracking against the board-approved plan? |

Each module runs independently and can be integrated into existing reporting workflows.

---

## Demo: Heady Partners

All examples use **Heady Partners**, a fictional Series B SaaS company ($8M → $15M ARR). Two scenarios are included:

- **The ARR Bridge** — VP Finance needs to explain a Q3 miss and produce a revised Q4 forecast
- **Model Drift** — a new enterprise motion silently breaks the old forecast model; the accuracy tracker catches it

Synthetic data is in `data/sample/`. No real company data is ever used.

---

## Quickstart

```bash
# install dependencies
uv sync

# generate a forecast
uv run python -m forecast.pipeline

# generate accuracy report
uv run python -m accuracy.report

# generate plan vs actual report
uv run plan.report
```

---

## Stack

Python 3.11+ · pandas · statsmodels · Prophet · SQLite · Pydantic · uv

---

## Project Structure

```
├── forecast/       # forecast generation
├── accuracy/       # model performance tracking
├── plan/           # plan of record and variance analysis
├── data/sample/    # synthetic demo data (Heady Partners)
├── tests/
└── docs/
```

See `docs/architecture.md` for module interaction design and `docs/demo-walkthrough.md` for a guided tour.

---

## Who This Is For

This repo is a portfolio project demonstrating production-grade forecasting systems. If your team is running forecasts in Excel and you're ready for something more reliable, [get in touch](https://github.com/tylerwarren757).
