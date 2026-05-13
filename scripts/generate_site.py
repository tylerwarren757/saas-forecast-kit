"""
Generates the GitHub Pages site and static README chart for saas-forecast-kit.

Outputs:
  docs/assets/mrr_forecast.png   — static chart for README
  docs/index.html                — GitHub Pages multi-tab site
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from accuracy.backtest import run_backtest, summarize_backtest
from accuracy.metrics import bias, mape
from forecast.config import ForecastConfig

ROOT = Path(__file__).parent.parent
MRR_PATH = ROOT / "data/sample/heady_partners_mrr.csv"
FORECAST_PATH = ROOT / "data/processed/forecast.csv"
ASSETS_DIR = ROOT / "docs/assets"
DOCS_DIR = ROOT / "docs"

BLUE = "#2563eb"
SLATE = "#1e293b"
RED = "#ef4444"
GREEN = "#10b981"
GRAY = "#94a3b8"
AMBER = "#f59e0b"


# ── Data ──────────────────────────────────────────────────────────────────────

def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    hist = pd.read_csv(MRR_PATH, parse_dates=["date"])
    fc = pd.read_csv(FORECAST_PATH, parse_dates=["date"])
    return hist, fc


def load_backtest(hist: pd.DataFrame) -> pd.DataFrame:
    series = hist.set_index("date")["mrr"].astype(float)
    config = ForecastConfig(model="ets", random_seed=42)
    results = run_backtest(series, config, min_train_months=24)
    return summarize_backtest(results, rolling_window=3)


# ── Matplotlib PNG (for README) ───────────────────────────────────────────────

def make_static_chart(hist: pd.DataFrame, fc: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 5.5))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#f8fafc")

    ax.plot(hist["date"], hist["mrr"] / 1e6, color=BLUE, linewidth=2.5, label="Historical MRR")
    ax.plot(fc["date"], fc["forecast"] / 1e6, color=BLUE, linewidth=2.5,
            linestyle="--", label="Forecast (ETS, 80% CI)")
    ax.fill_between(fc["date"], fc["lower"] / 1e6, fc["upper"] / 1e6, color=BLUE, alpha=0.12)

    ax.axvspan(pd.Timestamp("2024-07-01"), pd.Timestamp("2024-10-01"),
               color=RED, alpha=0.08, label="Q3 2024 miss")
    ax.annotate("Q3 miss", xy=(pd.Timestamp("2024-08-15"), 1.19),
                fontsize=8.5, color=RED, ha="center")

    ax.axvline(pd.Timestamp("2023-07-01"), color=GRAY, linewidth=1, linestyle=":")
    ax.annotate("Enterprise motion\nkicks in", xy=(pd.Timestamp("2023-07-01"), 0.72),
                fontsize=8, color=GRAY, ha="center",
                xytext=(pd.Timestamp("2023-07-01"), 0.69),
                arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.8))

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


# ── Plotly: MRR Forecast Chart ─────────────────────────────────────────────────

def make_forecast_plotly_json(hist: pd.DataFrame, fc: pd.DataFrame) -> str:
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=hist["date"], y=hist["mrr"] / 1e6,
        name="Historical MRR", line=dict(color=BLUE, width=3),
        hovertemplate="<b>%{x|%b %Y}</b><br>MRR: $%{y:.3f}M<extra></extra>",
    ))

    fig.add_trace(go.Scatter(
        x=pd.concat([fc["date"], fc["date"][::-1]]),
        y=pd.concat([fc["upper"] / 1e6, fc["lower"][::-1] / 1e6]),
        fill="toself", fillcolor="rgba(37,99,235,0.10)",
        line=dict(color="rgba(0,0,0,0)"),
        name="80% Confidence Interval", hoverinfo="skip",
    ))

    fig.add_trace(go.Scatter(
        x=fc["date"], y=fc["forecast"] / 1e6,
        name="Forecast", line=dict(color=BLUE, width=3, dash="dash"),
        hovertemplate="<b>%{x|%b %Y}</b><br>Forecast: $%{y:.3f}M<extra></extra>",
    ))

    fig.add_vrect(x0="2024-07-01", x1="2024-10-01", fillcolor=RED, opacity=0.08,
                  line_width=0, annotation_text="Q3 miss",
                  annotation_position="top left",
                  annotation_font=dict(color=RED, size=11))

    fig.add_vline(x="2023-07-01", line_dash="dot", line_color=GRAY, line_width=1.5)
    fig.add_annotation(x="2023-07-01", y=0.97, yref="paper",
                       text="Enterprise motion", showarrow=False,
                       font=dict(color=GRAY, size=10), xanchor="left", xshift=6)

    fig.update_layout(
        plot_bgcolor="#f8fafc", paper_bgcolor="white",
        font=dict(family="Inter, system-ui, sans-serif", color=SLATE),
        title=dict(text="Heady Partners — MRR & 12-Month Forecast",
                   font=dict(size=16, color=SLATE)),
        yaxis=dict(tickprefix="$", ticksuffix="M", tickformat=".2f",
                   gridcolor="#e2e8f0", title="MRR"),
        xaxis=dict(gridcolor="#e2e8f0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hovermode="x unified",
        margin=dict(t=80, b=40, l=60, r=20),
        height=440,
    )
    return fig.to_json()


# ── Plotly: Model Drift Chart ─────────────────────────────────────────────────

def make_drift_plotly_json(bt: pd.DataFrame) -> str:
    valid = bt.dropna(subset=["mape_rolling"])

    bar_colors = [RED if v > 0 else GREEN for v in valid["error_pct"]]

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True,
        row_heights=[0.65, 0.35],
        vertical_spacing=0.08,
    )

    # ── Row 1: Rolling MAPE ──
    fig.add_trace(go.Scatter(
        x=valid["date"], y=valid["mape_rolling"] * 100,
        name="3-Month Rolling MAPE",
        line=dict(color=BLUE, width=3),
        hovertemplate="<b>%{x|%b %Y}</b><br>MAPE: %{y:.1f}%<extra></extra>",
    ), row=1, col=1)

    # threshold line at 5%
    fig.add_hline(y=5, line_dash="dot", line_color=AMBER, line_width=1.5,
                  annotation_text="5% threshold", annotation_position="right",
                  annotation_font=dict(color=AMBER, size=10), row=1, col=1)

    # ── Row 2: Monthly Bias bars ──
    fig.add_trace(go.Bar(
        x=valid["date"], y=valid["error_pct"] * 100,
        name="Monthly Bias (%)",
        marker_color=bar_colors,
        hovertemplate="<b>%{x|%b %Y}</b><br>Bias: %{y:.1f}%<extra></extra>",
        opacity=0.75,
    ), row=2, col=1)

    fig.add_hline(y=0, line_color=SLATE, line_width=0.8, row=2, col=1)

    # Q3 miss shading across both rows
    for row in [1, 2]:
        fig.add_vrect(x0="2024-07-01", x1="2024-10-01", fillcolor=RED,
                      opacity=0.07, line_width=0, row=row, col=1)

    # Enterprise motion annotation
    fig.add_vline(x="2023-07-01", line_dash="dot", line_color=GRAY,
                  line_width=1.5, row=1, col=1)
    fig.add_annotation(x="2023-07-01", y=0.97, yref="paper",
                       text="Enterprise motion", showarrow=False,
                       font=dict(color=GRAY, size=10), xanchor="left", xshift=6)

    fig.update_layout(
        plot_bgcolor="#f8fafc", paper_bgcolor="white",
        font=dict(family="Inter, system-ui, sans-serif", color=SLATE),
        title=dict(text="Heady Partners — Backtest Accuracy & Drift Detection",
                   font=dict(size=16, color=SLATE)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hovermode="x unified",
        margin=dict(t=80, b=40, l=60, r=20),
        height=500,
        barmode="relative",
    )
    fig.update_yaxes(title_text="MAPE (%)", ticksuffix="%",
                     gridcolor="#e2e8f0", row=1, col=1)
    fig.update_yaxes(title_text="Bias (%)", ticksuffix="%",
                     gridcolor="#e2e8f0", row=2, col=1)
    fig.update_xaxes(gridcolor="#e2e8f0")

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

    nav {{ background: white; border-bottom: 1px solid #e2e8f0; padding: 0 40px; display: flex; }}
    nav button {{
      background: none; border: none; cursor: pointer;
      padding: 16px 20px; font-size: 0.875rem; font-weight: 500; color: #64748b;
      border-bottom: 2px solid transparent; margin-bottom: -1px; transition: all 0.15s;
    }}
    nav button:hover {{ color: #1e293b; }}
    nav button.active {{ color: #2563eb; border-bottom-color: #2563eb; }}

    main {{ max-width: 960px; margin: 0 auto; padding: 40px 24px; }}
    .tab-content {{ display: none; }}
    .tab-content.active {{ display: block; }}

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

    .chart-container {{ background: white; border: 1px solid #e2e8f0; border-radius: 10px; padding: 24px; }}
    .chart-narrative {{ margin-bottom: 24px; }}
    .chart-narrative h2 {{ font-size: 1.3rem; font-weight: 700; color: #0f172a; margin-bottom: 8px; }}
    .chart-narrative p {{ font-size: 0.9rem; color: #475569; line-height: 1.7; }}
    .metrics {{ display: flex; gap: 20px; margin: 24px 0; }}
    .metric {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 16px 20px; flex: 1; }}
    .metric .label {{ font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; }}
    .metric .value {{ font-size: 1.4rem; font-weight: 700; color: #0f172a; margin-top: 4px; }}
    .metric .value.warn {{ color: #ef4444; }}
    .metric .sub {{ font-size: 0.75rem; color: #94a3b8; margin-top: 2px; }}
    .story-card {{
      background: white; border: 1px solid #e2e8f0; border-left: 3px solid #2563eb;
      border-radius: 8px; padding: 20px 24px; margin: 16px 0;
    }}
    .story-card h4 {{ font-size: 0.9rem; font-weight: 600; color: #0f172a; margin-bottom: 6px; }}
    .story-card p {{ font-size: 0.85rem; color: #475569; line-height: 1.6; }}

    pre {{
      background: #1e293b; color: #e2e8f0; padding: 24px; border-radius: 10px;
      font-size: 0.8rem; line-height: 1.6; overflow-x: auto;
    }}
    .arch-modules {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 24px; }}
    .arch-module {{ background: white; border: 1px solid #e2e8f0; border-radius: 8px; padding: 20px; }}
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
        Six months after the initial engagement, Heady Partners hired their first enterprise sales rep.
        Deal sizes tripled, close rates dropped, and the churn profile shifted from high-volume SMB to
        low-volume, high-ACV enterprise. The chart below shows what the backtesting engine caught —
        in real time, before it became a board-level miss.
      </p>
    </div>
    <div class="metrics">
      <div class="metric">
        <div class="label">Overall Backtest MAPE</div>
        <div class="value">{overall_mape}%</div>
        <div class="sub">18-month walk-forward</div>
      </div>
      <div class="metric">
        <div class="label">Peak Rolling MAPE</div>
        <div class="value warn">{peak_mape}%</div>
        <div class="sub">Q3 2024 — threshold breach</div>
      </div>
      <div class="metric">
        <div class="label">Post-Q3 MAPE</div>
        <div class="value">{post_mape}%</div>
        <div class="sub">Oct–Dec 2024 recovery</div>
      </div>
    </div>
    <div class="chart-container">
      <div id="drift-chart" style="width:100%;"></div>
    </div>
    <div class="story-card" style="margin-top:24px;">
      <h4>How to read this chart</h4>
      <p>
        The top panel shows 3-month rolling MAPE — the model's average forecast error over a trailing
        quarter. When MAPE crosses the 5% threshold (amber line), the model needs attention.
        The bottom panel shows monthly bias: red bars mean the model over-forecast (optimistic),
        green means it under-forecast (conservative). Sustained red bias is the clearest signal
        that the model's assumptions have gone stale.
      </p>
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
        <p>Walk-forward backtesting engine, live accuracy tracker, rolling MAPE/bias reporting. Designed to surface model drift before it compounds.</p>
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

  const forecastData = {forecast_json};
  Plotly.newPlot('mrr-chart', forecastData.data, forecastData.layout, {{responsive: true}});

  const driftData = {drift_json};
  Plotly.newPlot('drift-chart', driftData.data, driftData.layout, {{responsive: true}});
</script>

</body>
</html>
"""


def make_html_site(hist: pd.DataFrame, fc: pd.DataFrame, bt: pd.DataFrame) -> None:
    forecast_json = make_forecast_plotly_json(hist, fc)
    drift_json = make_drift_plotly_json(bt)

    valid = bt.dropna(subset=["mape_rolling"])
    overall = mape(bt.dropna(subset=["forecast"])["actual"],
                   bt.dropna(subset=["forecast"])["forecast"]) * 100
    peak = valid["mape_rolling"].max() * 100
    post_q3 = valid[valid["date"] >= "2024-10-01"]["mape_rolling"].mean() * 100

    html = HTML_TEMPLATE.format(
        forecast_json=forecast_json,
        drift_json=drift_json,
        overall_mape=f"{overall:.1f}",
        peak_mape=f"{peak:.1f}",
        post_mape=f"{post_q3:.1f}",
    )
    out = DOCS_DIR / "index.html"
    out.write_text(html)
    print(f"HTML site written to {out}")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    hist, fc = load_data()
    print("Running backtest...")
    bt = load_backtest(hist)
    bt.to_csv(ROOT / "data/processed/backtest_results.csv", index=False)
    print(f"Backtest complete — {len(bt)} windows")
    make_static_chart(hist, fc)
    make_html_site(hist, fc, bt)
    print("Done.")
