# Demo Walkthrough

How to walk a prospect through this system in a 30-minute call.

---

## Setup (before the call)

```bash
uv sync
uv run python -m forecast.pipeline --data data/sample/heady_partners_mrr.csv --model ets --horizon 12
```

This pre-generates the Heady Partners forecast so there's no lag during the demo.

---

## Scenario 1: The ARR Bridge

**Setup the narrative first:**
> "Heady Partners is a B2B SaaS company that closed FY24 at $8M ARR. The CFO committed to $15M ARR by end of FY26. In Q3, they missed their monthly target by 8%. This is what we did."

**Walk through:**

1. Show `data/sample/heady_partners_mrr.csv` — monthly MRR with components (new, expansion, contraction, churn)
2. Run the forecast and show the output chart — point out the confidence interval
3. Show the plan vs actual report — highlight the Q3 miss flagged as "at-risk"
4. Show the revised Q4 forecast — this is what goes to the board

**Key talking points:**
- The model logged every forecast at the time it was made — no retroactive adjustment
- The board sees the same numbers the model produced, not polished after the fact
- The variance report classifies months automatically — no manual RAG status in a spreadsheet

---

## Scenario 2: Model Drift

**Setup the narrative:**
> "Six months after the initial engagement, Heady Partners hired their first enterprise sales rep. Deal sizes tripled but close rates dropped. The churn profile changed. Here's what happened to the forecast."

**Walk through:**

1. Show the accuracy report — rolling MAPE was 3–4% for 12 months, then crept to 9–11%
2. Show the bias metric turning consistently positive — the model was systematically over-forecasting
3. Walk through how we detected this *before* it caused a board-level miss
4. Show the refit — Prophet captures the new pattern, MAPE drops back to 4%

**Key talking point:**
> "Excel doesn't tell you when your assumptions have gone stale. This system does."

---

## Closing the Call

Leave the prospect with two questions:
1. "What does your current forecasting process look like today?"
2. "When was the last time your forecast was off by more than 10%, and how long before you knew?"

The answers almost always reveal the pain point this system solves.
