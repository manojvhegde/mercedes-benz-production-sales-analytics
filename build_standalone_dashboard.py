"""Build a standalone HTML dashboard preview with interactive Plotly charts."""
from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analytics import load_datasets, add_quarterly_metrics, add_annual_metrics, validate_datasets

frames = load_datasets(ROOT / "data")
errors = validate_datasets(frames)
if errors:
    raise SystemExit("Validation failed: " + "; ".join(errors))
q = add_quarterly_metrics(frames["quarterly"])
a = add_annual_metrics(frames["annual"])
r = frames["regional"]
c = frames["category"]

# Quarterly trend chart
fig_q = go.Figure()
fig_q.add_trace(go.Scatter(x=q.period, y=q.reported_sales_volume, name="Reported sales", mode="lines+markers", line=dict(color="#c8102e", width=3)))
fig_q.add_trace(go.Scatter(x=q.period, y=q.production, name="Production", mode="lines+markers", line=dict(color="#334e68", width=3)))
fig_q.update_layout(title="Quarterly reported sales and production", yaxis_title="Vehicles", height=430, template="plotly_white", legend_title_text="", margin=dict(l=35,r=25,t=65,b=75))
fig_q.update_xaxes(tickangle=-40, showgrid=False)

# Annual KPI trend chart
fig_a = go.Figure()
fig_a.add_trace(go.Bar(x=a.year, y=a.reported_sales_volume, name="Reported sales", marker_color="#c8102e"))
fig_a.add_trace(go.Bar(x=a.year, y=a.production, name="Production", marker_color="#334e68"))
fig_a.update_layout(title="Annual production vs reported sales", barmode="group", yaxis_title="Vehicles", height=380, template="plotly_white", legend_title_text="", margin=dict(l=35,r=20,t=65,b=45))

# Region chart
r_long=r.melt(id_vars="region",value_vars=["sales_2024","sales_2025"],var_name="year",value_name="sales")
r_long["year"]=r_long.year.str.replace("sales_", "", regex=False)
fig_r=px.bar(r_long,x="region",y="sales",color="year",barmode="group",title="Regional reported sales · FY2024 vs FY2025",color_discrete_map={"2024":"#9aa8b7","2025":"#c8102e"},labels={"region":"Region","sales":"Reported regional sales","year":"Financial year"})
fig_r.update_layout(height=380,template="plotly_white",legend_title_text="",margin=dict(l=30,r=20,t=65,b=50))

# Category mix chart
c_long=c.melt(id_vars="category",value_vars=["sales_2024","sales_2025"],var_name="year",value_name="sales")
c_long["year"]=c_long.year.str.replace("sales_", "", regex=False)
fig_c=px.bar(c_long,x="year",y="sales",color="category",barmode="stack",title="Vehicle category mix · FY2024 vs FY2025",color_discrete_map={"Top-End":"#c8102e","Core":"#334e68","Entry":"#aeb9c6"},labels={"year":"Financial year","sales":"Reported category sales","category":"Category"})
fig_c.update_layout(height=380,template="plotly_white",legend_title_text="",margin=dict(l=30,r=20,t=65,b=45))

latest=a.iloc[-1]
prior=a.iloc[-2]
summary=f"""
<div class="kpis">
 <div class="kpi"><span>FY2025 reported sales</span><strong>{latest.reported_sales_volume:,.0f}</strong><small>{latest.sales_yoy_pct:+.1f}% year-on-year</small></div>
 <div class="kpi"><span>FY2025 production</span><strong>{latest.production:,.0f}</strong><small>{latest.production_yoy_pct:+.1f}% year-on-year</small></div>
 <div class="kpi"><span>Production − sales</span><strong>{latest.production-latest.reported_sales_volume:+,}</strong><small>Comparison only · not inventory change</small></div>
 <div class="kpi"><span>xEV share</span><strong>{latest.xev_share_pct:.1f}%</strong><small>FY2025 reported share</small></div>
</div>
"""

parts = [
    "<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>",
    "<title>Mercedes-Benz Cars Analytics Dashboard</title>",
    "<style>body{margin:0;background:#f4f6f9;color:#182433;font-family:Arial,sans-serif}.wrap{max-width:1280px;margin:auto;padding:26px}.hero{background:linear-gradient(110deg,#111827,#273449);color:white;border-radius:16px;padding:24px 28px;margin-bottom:18px}.hero h1{margin:0 0 8px;font-size:27px}.hero p{margin:0;color:#d5dce5}.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:16px 0}.kpi,.chart,.note{background:white;border:1px solid #e1e6ed;border-radius:13px;padding:16px;box-shadow:0 2px 10px rgba(20,30,50,.04)}.kpi span,.kpi small{display:block;color:#667085;font-size:13px}.kpi strong{display:block;font-size:25px;margin:10px 0 6px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}.chart{padding:8px 10px}.note{margin-top:16px;font-size:13px;line-height:1.55;color:#475467}.foot{color:#667085;font-size:12px;margin:18px 4px}@media(max-width:850px){.kpis{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}}@media(max-width:520px){.kpis{grid-template-columns:1fr}.wrap{padding:12px}.hero h1{font-size:21px}}</style></head><body><div class='wrap'>",
    "<div class='hero'><h1>Mercedes-Benz Cars · Production & Sales Analytics</h1><p>FY2022–FY2025 · Team 100xDev · Interactive charts · Official Mercedes-Benz Group fact sheets</p></div>",
    summary,
    "<div class='chart'>" + fig_q.to_html(full_html=False, include_plotlyjs=True) + "</div>",
    "<div class='grid'><div class='chart'>" + fig_a.to_html(full_html=False, include_plotlyjs=False) + "</div><div class='chart'>" + fig_r.to_html(full_html=False, include_plotlyjs=False) + "</div></div>",
    "<div class='chart' style='margin-top:16px'>" + fig_c.to_html(full_html=False, include_plotlyjs=False) + "</div>",
    "<div class='note'><b>Interpretation notes:</b> The project uses ‘reported sales volume’ as a neutral label because the fact sheets vary between ‘Unit sales’ and ‘Wholesales (including smart)’. This is not a retail customer-delivery series. The production-sales difference is not inventory change. FY2025 regional Asia includes BBAC unit sales per the official fact-sheet footnote. Regional and product-category breakdowns are annual sub-totals, not additional volume. See <code>docs/DATA_SOURCES_AND_NOTES.md</code> and <code>data/source_catalog.csv</code> for source links and page references.</div>",
    "<div class='foot'>Academic case study · descriptive analysis only · no predictive model fitted</div></div></body></html>"
]
output = ROOT / "outputs" / "standalone_dashboard.html"
output.parent.mkdir(exist_ok=True)
output.write_text("\n".join(parts), encoding="utf-8")
print(f"Created {output.relative_to(ROOT)}")
