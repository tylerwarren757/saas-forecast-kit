"""
Generates synthetic MRR waterfall data for Heady Partners (fictional Series B SaaS).

Scenario timeline:
  Jan 2022 – Jun 2023  (months 0–17):  SMB motion — smooth, high-volume, low-ACV churn
  Jul 2023 – Dec 2024  (months 18–35): Enterprise motion — fewer deals, bigger ACV, lumpier churn
  Aug–Sep 2024         (months 31–32): Q3 miss — two unexpected enterprise churns
"""

import numpy as np
import pandas as pd

np.random.seed(42)

START_DATE = "2022-01-01"
N_MONTHS = 36
STARTING_MRR = 667_000

# Q4 push, Q1 drag — applied to new bookings only
SEASONALITY = np.array([
    0.82, 0.88, 0.95, 1.00, 1.00, 1.02,
    0.98, 0.97, 1.03, 1.05, 1.10, 1.22,
])

dates = pd.date_range(START_DATE, periods=N_MONTHS, freq="MS")
records = []
mrr = STARTING_MRR

for i, date in enumerate(dates):
    season = SEASONALITY[date.month - 1]
    t = i / (N_MONTHS - 1)  # 0 → 1 over the full period
    enterprise_phase = i >= 18

    # New MRR: grows $30K → $50K baseline, seasonal, small noise
    new_base = 30_000 + t * 20_000
    new_mrr = max(0, new_base * season + np.random.normal(0, 2_000))

    # Expansion: grows with customer base
    expansion_base = 8_000 + t * 10_000
    expansion_mrr = max(0, expansion_base + np.random.normal(0, 1_500))

    # Contraction: small, stable
    contraction_mrr = min(0, -(4_000 + t * 2_000 + abs(np.random.normal(0, 800))))

    # Churn: rate-based, but lumpier in enterprise phase
    if not enterprise_phase:
        churn_rate = 0.033
        noise_std = 2_500
    else:
        churn_rate = 0.026  # lower rate but bigger individual hits
        noise_std = 7_000

    churn_mrr = min(0, -(mrr * churn_rate + abs(np.random.normal(0, noise_std))))

    # Q3 2024 miss: unexpected enterprise churn in Aug (month 31) and Sep (month 32)
    if i == 31:
        churn_mrr -= 44_000
    if i == 32:
        churn_mrr -= 37_000

    net_new_mrr = new_mrr + expansion_mrr + contraction_mrr + churn_mrr
    mrr_end = mrr + net_new_mrr

    records.append({
        "date": date.strftime("%Y-%m-%d"),
        "mrr": round(mrr_end),
        "new_mrr": round(new_mrr),
        "expansion_mrr": round(expansion_mrr),
        "contraction_mrr": round(contraction_mrr),
        "churn_mrr": round(churn_mrr),
        "net_new_mrr": round(net_new_mrr),
        "arr": round(mrr_end * 12),
    })

    mrr = mrr_end

df = pd.DataFrame(records)

out_path = "data/sample/heady_partners_mrr.csv"
df.to_csv(out_path, index=False)

# ── Summary ───────────────────────────────────────────────────────────────────
print(df[["date", "mrr", "net_new_mrr", "churn_mrr", "arr"]].to_string(index=False))
print()
print(f"Starting MRR : ${df['mrr'].iloc[0]:>12,.0f}   ARR: ${df['arr'].iloc[0]:>12,.0f}")
print(f"Ending MRR   : ${df['mrr'].iloc[-1]:>12,.0f}   ARR: ${df['arr'].iloc[-1]:>12,.0f}")
print(f"Peak MRR     : ${df['mrr'].max():>12,.0f}")
print(f"Q3 2024 miss : Aug {df.loc[df['date']=='2024-08-01','mrr'].values[0]:,.0f}  "
      f"Sep {df.loc[df['date']=='2024-09-01','mrr'].values[0]:,.0f}")
print(f"\nWritten to {out_path}")
