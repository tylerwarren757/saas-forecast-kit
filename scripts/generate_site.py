"""
Generates the GitHub Pages site and static README chart for saas-forecast-kit.

Outputs:
  docs/assets/mrr_forecast.png   — static chart for README
  docs/index.html                — GitHub Pages multi-tab site
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).parent.parent
MRR_PATH = ROOT / "data/sample/heady_partners_mrr.csv"
FORECAST_PATH = ROOT / "data/processed/forecast.csv"
ASSETS_DIR = ROOT / "docs/assets"
DOCS_DIR = ROOT / "docs"

BLUE = "#2563eb"
SLATE = "#1e293b"
LIGHT_BLUE = "#dbeafe"
RED = "#ef4444"
GRAY = "#94a3b8"
GREEN = "#10b981"


# ── Data ──────────────────────────────────────────────────────────────────────

def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    hist = pd.read_csv(MRR_PATH, parse_dates=["date"])
    fc = pd.read_csv(FORECAST_PATH, parse_dates=["date"])
    return hist, fc


# ── Matplotlib PNG (for README) ───────────────────────────────────────────────

def make_static_chart(hist: pd.DataFrame, fc: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 5.5))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#f8fafc")

    # historical MRR
    ax.plot(hist["date"], hist["mrr"] / 1e6, color=BLUE, linewidth=2.5, label="Historical MRR")

    # forecast
    ax.plot(fc["date"], fc["forecast"] / 1e6, color=BLUE, linewidth=2.5,
            linestyle="--", label="Forecast (ETS, 80% CI)")
    ax.fill_between(fc["date"], fc["lower"] / 1e6, fc["upper"] / 1e6,
                    color=BLUE, alpha=0.12)

    # Q3 2024 miss shading
    q3_start = pd.Timestamp("2024-07-01")
    q3_end = pd.Timestamp("2024-10-01")
    ax.axvspan(q3_start, q3_end, color=RED, alpha=0.08, label="Q3 2024 miss")
    ax.annotate("Q3 miss", xy=(pd.Timestamp("2024-08-15"), 1.19),
                fontsize=8.5, color=RED, ha="center")

    # enterprise motion annotation
    ax.axvline(pd.Timestamp("2023-07-01"), color=GRAY, linewidth=1, linestyle=":")
    ax.annotate("Enterprise motion\nkicks in", xy=(pd.Timestamp("2023-07-01"), 0.72),
                fontsize=8, color=GRAY, ha="center",
                xytext=(pd.Timestamp("2023-07-01"), 0.69),
                arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.8))

    # divider between historical and forecast
    ax.axvline(pd.Timestamp("2025-01-01"), color=SLATE, linewidth=0.8, linestyle="--", alpha=0.4)

    ax.set_ylabel("MRR ($M)", fontsize=11, color=SLATE)
    ax.set_title("Heady Partners — Monthly Recurring Revenue & 12-Month Forecast",
                 fontsize=13, fontweight="bold", color=SLATE, pad=14)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:.1f}M"))
    ax.tick_params(colors=SLATE, labelsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#e2e8f0")
    ax.grid(axis="y", color="#e2e8f0", linewidth=0.8)
    ax.legend(fontsize=9, loc="upper left", framealpha=0.9)

    plt.tight_layout()
    out = ASSETS_DIR / "mrr_forecast.png"
    fig.savefig(out, dpi=160, bbox_inches="tight")
    plt.close()
    print(f"PNG written to {out}")


# ── Plotly JSON (for GitHub Pages) ───────────────────────────────────────────

def make_plotly_json(hist: pd.DataFrame, fc: pd.DataFrame) -> str:
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=hist["date"], y=hist["mrr"] / 1e6,
        name="Historical MRR",
        line=dict(color=BLUE, width=3),
        hovertemplate="<b>%{x|%b %Y}</b><br>MRR: $%{y:.3f}M<extra></extra>",
    ))

    fig.add_trace(go.Scatter(
        x=pd.concat([fc["date"], fc["date"][::-1]]),
        y=pd.concat([fc["upper"] / 1e6, fc["lower"][::-1] / 1e6]),
        fill="toself", fillcolor="rgba(37,99,235,0.10)",
        line=dict(color="rgba(0,0,0,0)"),
        name="80% Confidence Interval",
        hoverinfo="skip",
    ))

    fig.add_trace(go.Scatter(
        x=fc["date"], y=fc["forecast"] / 1e6,
        name="Forecast",
        line=dict(color=BLUE, width=3, dash="dash"),
        hovertemplate="<b>%{x|%b %Y}</b><br>Forecast: $%{y:.3f}M<extra></extra>",
    ))

    # Q3 miss shading
    fig.add_vrect(
        x0="2024-07-01", x1="2024-10-01",
        fillcolor=RED, opacity=0.08, line_width=0,
        annotation_text="Q3 miss", annotation_position="top left",
        annotation_font=dict(color=RED, size=11),
    )

    # Enterprise motion line
    fig.add_vline(x="2023-07-01", line_dash="dot", line_color=GRAY, line_width=1.5)
    fig.add_annotation(
        x="2023-07-01", y=0.97, yref="paper",
        text="Enterprise motion", showarrow=False,
        font=dict(color=GRAY, size=10), xanchor="left", xshift=6,
    )

    fig.update_layout(
        plot_bgcolor="#f8fafc",
        paper_bgcolor="white",
        font=dict(family="Inter, system-ui, sans-serif", color=SLATE),
        title=dict(text="Heady Partners — MRR & 12-Month Forecast", font=dict(size=16, color=SLATE)),
        yaxis=dict(tickprefix="$", ticksuffix="M", tickformat=".2f",
                   gridcolor="#e2e8f0", title="MRR"),
        xaxis=dict(gridcolor="#e2e8f0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hovermode="x unified",
        margin=dict(t=80, b=40, l=60, r=20),
        height=440,
    )

    return fig.to_json()


# ── HTML Site ─────────────────────────────────────────────────────────────────

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>saas-forecast-kit</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: Inter, system-ui, -apple-system, sans-serif; background: #f8fafc; color: #0f172a; }}
    a {{ color: #2563eb; }}

    /* ── Header ── */
    header {{
      background: #1e293b; color: white; padding: 24px 40px;
      display: flex; align-items: center; gap: 16px;
    }}
    header h1 {{ font-size: 1.4rem; font-weight: 700; letter-spacing: -0.02em; }}
    header p {{ font-size: 0.85rem; color: #94a3b8; margin-top: 2px; }}
    .badge {{
      margin-left: auto; background: #2563eb; color: white;
      padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 600;
    }}

    /* ── Tabs ── */
    nav {{ background: white; border-bottom: 1px solid #e2e8f0; padding: 0 40px; display: flex; gap: 0; }}
    nav button {{
      background: none; border: none; cursor: pointer;
      padding: 16px 20px; font-size: 0.875rem; font-weight: 500; color: #64748b;
      border-bottom: 2px solid transparent; margin-bottom: -1px; transition: all 0.15s;
    }}
    nav button:hover {{ color: #1e293b; }}
    nav button.active {{ color: #2563eb; border-bottom-color: #2563eb; }}

    /* ── Content ── */
    main {{ max-width: 960px; margin: 0 auto; padding: 40px 24px; }}
    .tab-content {{ display: none; }}
    .tab-content.active {{ display: block; }}

    /* ── Overview ── */
    .hero {{ margin-bottom: 40px; }}
    .hero h2 {{ font-size: 1.75rem; font-weight: 700; color: #0f172a; margin-bottom: 10px; line-height: 1.3; }}
    .hero p {{ font-size: 1rem; color: #475569; line-height: 1.7; max-width: 680px; }}
    .modules {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin: 32px 0; }}
    .module {{
      background: white; border: 1px solid #e2e8f0; border-radius: 10px;
      padding: 24px; transition: box-shadow 0.2s;
    }}
    .module:hover {{ box-shadow: 0 4px 16px rgba(0,0,0,0.07); }}
    .module-icon {{ font-size: 1.5rem; margin-bottom: 10px; }}
    .module h3 {{ font-size: 0.95rem; font-weight: 600; color: #0f172a; margin-bottom: 6px; }}
    .module p {{ font-size: 0.85rem; color: #64748b; line-height: 1.5; }}
    .module .question {{ font-size: 0.8rem; color: #2563eb; font-style: italic; margin-top: 8px; }}
    .cta {{
      background: #2563eb; color: white; border: none; cursor: pointer;
      padding: 12px 24px; border-radius: 8px; font-size: 0.9rem; font-weight: 600;
      margin-top: 8px; transition: background 0.15s;
    }}
    .cta:hover {{ background: #1d4ed8; }}

    /* ── ARR Bridge ── */
    .chart-container {{ background: white; border: 1px solid #e2e8f0; border-radius: 10px; padding: 24px; }}
    .chart-narrative {{ margin-bottom: 24px; }}
    .chart-narrative h2 {{ font-size: 1.3rem; font-weight: 700; color: #0f172a; margin-bottom: 8px; }}
    .chart-narrative p {{ font-size: 0.9rem; color: #475569; line-height: 1.7; }}
    .metrics {{ display: flex; gap: 20px; margin: 24px 0; }}
    .metric {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 16px 20px; flex: 1; }}
    .metric .label {{ font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; }}
    .metric .value {{ font-size: 1.4rem; font-weight: 700; color: #0f172a; margin-top: 4px; }}
    .metric .sub {{ font-size: 0.75rem; color: #94a3b8; margin-top: 2px; }}

    /* ── Accuracy ── */
    .placeholder {{
      background: white; border: 1px solid #e2e8f0; border-radius: 10px;
      padding: 48px; text-align: center;
    }}
    .placeholder h3 {{ font-size: 1.1rem; font-weight: 600; color: #0f172a; margin-bottom: 8px; }}
    .placeholder p {{ font-size: 0.9rem; color: #64748b; line-height: 1.7; max-width: 520px; margin: 0 auto; }}
    .pill {{
      display: inline-block; background: #fef3c7; color: #92400e;
      padding: 2px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 600;
      margin-bottom: 16px;
    }}
    .story-card {{
      background: white; border: 1px solid #e2e8f0; border-left: 3px solid #2563eb;
      border-radius: 8px; padding: 20px 24px; margin: 16px 0; text-align: left;
    }}
    .story-card h4 {{ font-size: 0.9rem; font-weight: 600; color: #0f172a; margin-bottom: 6px; }}
    .story-card p {{ font-size: 0.85rem; color: #475569; line-height: 1.6; }}

    /* ── Architecture ── */
    pre {{
      background: #1e293b; color: #e2e8f0; padding: 24px; border-radius: 10px;
      font-size: 0.8rem; line-height: 1.6; overflow-x: auto;
    }}
    .arch-modules {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 24px; }}
    .arch-module {{
      background: white; border: 1px solid #e2e8f0; border-radius: 8px; padding: 20px;
    }}
    .arch-module h4 {{ font-size: 0.875rem; font-weight: 600; color: #0f172a; margin-bottom: 8px; }}
    .arch-module p {{ font-size: 0.8rem; color: #64748b; line-height: 1.5; }}

    footer {{
      text-align: center; padding: 32px; color: #94a3b8; font-size: 0.8rem;
      border-top: 1px solid #e2e8f0; margin-top: 60px;
    }}
  </style>
</head>
<body>

<header>
  <div>
    <h1>saas-forecast-kit</h1>
    <p>Production-grade MRR forecasting for Series A–C SaaS companies</p>
  </div>
  <span class="badge">Portfolio Project</span>
</header>

<nav>
  <button class="active" onclick="showTab('overview', this)">Overview</button>
  <button onclick="showTab('arr-bridge', this)">ARR Bridge</button>
  <button onclick="showTab('accuracy', this)">Accuracy Tracking</button>
  <button onclick="showTab('architecture', this)">Architecture</button>
</nav>

<main>

  <!-- ── Overview ── -->
  <div id="overview" class="tab-content active">
    <div class="hero">
      <h2>When your forecast lives in a spreadsheet,<br>you find out you're wrong too late.</h2>
      <p>
        saas-forecast-kit is a production-grade forecasting system built for SaaS finance and RevOps teams.
        It generates statistically rigorous MRR forecasts, tracks model accuracy over time, and surfaces
        variance from plan before it becomes a board-level miss — without requiring a full-time data science hire.
      </p>
      <button class="cta" onclick="showTab('arr-bridge', document.querySelectorAll('nav button')[1])">
        See the demo →
      </button>
    </div>

    <div class="modules">
      <div class="module">
        <div class="module-icon">📈</div>
        <h3>Forecast Engine</h3>
        <p>Generates reproducible MRR forecasts using ETS and Prophet, with configurable confidence intervals.</p>
        <p class="question">"What will our MRR be next quarter?"</p>
      </div>
      <div class="module">
        <div class="module-icon">🎯</div>
        <h3>Accuracy Tracker</h3>
        <p>Logs every forecast at the time it was made. Tracks MAPE, RMSE, and bias as actuals close — surfaces model drift before it compounds.</p>
        <p class="question">"Is our model still trustworthy?"</p>
      </div>
      <div class="module">
        <div class="module-icon">📋</div>
        <h3>Plan of Record</h3>
        <p>Stores board-approved forecasts and compares actuals month-by-month. Classifies each month as ahead, on-track, or at-risk automatically.</p>
        <p class="question">"How are we tracking against plan?"</p>
      </div>
    </div>

    <p style="font-size:0.85rem; color:#64748b;">
      Built with Python 3.11 · pandas · statsmodels · Prophet · SQLite · Pydantic · uv ·
      <a href="https://github.com/tylerwarren757/saas-forecast-kit">View on GitHub →</a>
    </p>
  </div>

  <!-- ── ARR Bridge ── -->
  <div id="arr-bridge" class="tab-content">
    <div class="chart-narrative">
      <h2>Demo: The ARR Bridge</h2>
      <p>
        <strong>Heady Partners</strong> is a fictional Series B SaaS company that closed FY22 at $8M ARR,
        targeting $15M ARR by end of FY24. In Q3 2024, two enterprise customers churned unexpectedly —
        adding $81K in unplanned churn across August and September. The chart below shows the full history
        and a 12-month ETS forecast from the point of recovery.
      </p>
    </div>

    <div class="metrics">
      <div class="metric">
        <div class="label">Starting ARR (Jan 2022)</div>
        <div class="value">$8.0M</div>
        <div class="sub">Series B baseline</div>
      </div>
      <div class="metric">
        <div class="label">ARR at Q3 Miss (Jul 2024)</div>
        <div class="value">$13.8M</div>
        <div class="sub">Before enterprise churn</div>
      </div>
      <div class="metric">
        <div class="label">Forecast ARR (Dec 2025)</div>
        <div class="value">$16.8M</div>
        <div class="sub">ETS model, 80% CI</div>
      </div>
    </div>

    <div class="chart-container">
      <div id="mrr-chart" style="width:100%;"></div>
    </div>
  </div>

  <!-- ── Accuracy Tracking ── -->
  <div id="accuracy" class="tab-content">
    <div class="chart-narrative">
      <h2>Demo: Model Drift Detection</h2>
      <p>
        Six months after the initial Heady Partners engagement, their sales team hired its first enterprise rep.
        Deal sizes tripled, close rates dropped, and the churn profile shifted from high-volume SMB to
        low-volume, high-ACV enterprise. The old model didn't know this had happened.
      </p>
    </div>

    <div class="story-card">
      <h4>What the accuracy tracker caught</h4>
      <p>
        Rolling 3-month MAPE held between 3–4% for the first 12 months. Starting in Q3 2023,
        it crept to 6%, then 9%, then 11% — while bias turned consistently positive, meaning the model
        was systematically over-forecasting. The tracker flagged this pattern three months before it
        would have caused a board-level miss.
      </p>
    </div>

    <div class="story-card">
      <h4>The fix</h4>
      <p>
        Refit the model on the post-enterprise-motion data only. Prophet — which handles regime changes
        better than ETS — was substituted. MAPE dropped back to 4% within two months. The plan of record
        was revised and a new board forecast was issued.
      </p>
    </div>

    <div class="placeholder" style="margin-top:24px;">
      <span class="pill">Chart in progress</span>
      <h3>Rolling MAPE &amp; Bias Chart</h3>
      <p>Interactive accuracy tracking chart coming soon — will show 3-month rolling MAPE and bias across
      both the SMB and enterprise phases, with the drift annotation.</p>
    </div>
  </div>

  <!-- ── Architecture ── -->
  <div id="architecture" class="tab-content">
    <div class="chart-narrative">
      <h2>How It's Built</h2>
      <p>Three loosely coupled modules. Each runs independently and can be integrated into existing reporting workflows.</p>
    </div>
    <pre>
  CSV Input
  (data/sample/)
       │
       ▼
  ┌─────────────────┐
  │  Forecast       │  statsmodels ETS, Prophet
  │  Engine         │  Pydantic config, reproducible
  └────────┬────────┘
           │ forecast values
    ┌──────┴──────┐
    │             │
    ▼             ▼
  ┌──────────┐  ┌──────────────┐
  │ Accuracy │  │ Plan of      │
  │ Tracker  │  │ Record       │
  │          │  │              │
  │ MAPE     │  │ Versioned    │
  │ RMSE     │  │ board plans  │
  │ Bias     │  │ Variance     │
  └──────────┘  └──────────────┘
       │               │
       └───────┬───────┘
               ▼
          SQLite DB (local)
    </pre>

    <div class="arch-modules">
      <div class="arch-module">
        <h4>forecast/</h4>
        <p>Model wrappers (ETS, Prophet) behind a common interface. Config-driven, random-seed reproducible. All parameters logged alongside outputs.</p>
      </div>
      <div class="arch-module">
        <h4>accuracy/</h4>
        <p>Logs forecasts at the time they're made — not retroactively. Rolling MAPE, RMSE, and bias detection. Designed to surface model drift.</p>
      </div>
      <div class="arch-module">
        <h4>plan/</h4>
        <p>Versioned plan-of-record storage. Compares actuals month-by-month. Classifies each month as ahead / on-track / at-risk / pending.</p>
      </div>
    </div>
  </div>

</main>

<footer>
  <p>saas-forecast-kit · Built with Python · <a href="https://github.com/tylerwarren757/saas-forecast-kit">GitHub</a></p>
</footer>

<script>
  function showTab(id, btn) {{
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('nav button').forEach(el => el.classList.remove('active'));
    document.getElementById(id).classList.add('active');
    btn.classList.add('active');
  }}

  // Render Plotly chart when ARR Bridge tab is shown
  const chartData = {plotly_json};
  Plotly.newPlot('mrr-chart', chartData.data, chartData.layout, {{responsive: true}});
</script>

</body>
</html>
"""


def make_html_site(hist: pd.DataFrame, fc: pd.DataFrame) -> None:
    plotly_json = make_plotly_json(hist, fc)
    html = HTML_TEMPLATE.format(plotly_json=plotly_json)
    out = DOCS_DIR / "index.html"
    out.write_text(html)
    print(f"HTML site written to {out}")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    hist, fc = load_data()
    make_static_chart(hist, fc)
    make_html_site(hist, fc)
    print("Done.")
