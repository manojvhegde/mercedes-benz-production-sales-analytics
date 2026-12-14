from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.analytics import (
    load_datasets, add_quarterly_metrics, add_annual_metrics, annual_reconciliation,
    detect_iqr_outliers, validate_datasets,
)

st.set_page_config(page_title="Mercedes-Benz Cars | Production & Sales Analytics", page_icon="🚘", layout="wide")

# Minimal styling that stays legible across desktop and mobile widths.
st.markdown("""
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1450px;}
.hero {padding: 1.2rem 1.4rem; border-radius: 14px; background: linear-gradient(110deg,#111827,#273449); color: white; margin-bottom: 1rem;}
.hero h1 {font-size: 1.8rem; margin: 0 0 .3rem 0; color: white;}
.hero p {color: #d7dee8; margin: 0; font-size: .95rem;}
.small-note {font-size: .82rem; color: #64748b;}
div[data-testid="stMetric"] {background: #f6f8fb; border: 1px solid #e4e8ef; padding: .8rem 1rem; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_all():
    frames = load_datasets(ROOT / "data")
    errors = validate_datasets(frames)
    if errors:
        raise ValueError("Dataset validation failed: " + " | ".join(errors))
    q = add_quarterly_metrics(frames["quarterly"])
    a = add_annual_metrics(frames["annual"])
    frames["annual_derived"] = a
    return frames, q

try:
    frames, q_all = load_all()
except Exception as exc:
    st.error(str(exc))
    st.stop()

a, regional, category = frames["annual_derived"], frames["regional"], frames["category"]

st.markdown("""
<div class="hero">
  <h1>Mercedes-Benz Cars | Production & Sales Analytics</h1>
  <p>Historical analysis of reported sales volume, vehicle production, regional mix and product categories · FY2022–FY2025</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Dashboard filters")
    all_years = sorted(q_all["year"].unique().tolist())
    selected_years = st.multiselect("Reporting years", all_years, default=all_years)
    if not selected_years:
        st.warning("Select at least one year to view the dashboard.")
        st.stop()
    selected_years = sorted(selected_years)
    st.divider()
    st.caption("Data scope")
    st.write("Mercedes-Benz Cars reported series")
    st.caption("Source: official Mercedes-Benz Group fact sheets.")
    st.divider()
    st.markdown("[Official Fact Sheets](https://group.mercedes-benz.com/investors/key-figures/fact-sheets/)")

q = q_all[q_all["year"].isin(selected_years)].copy()
a_view = a[a["year"].isin(selected_years)].copy()
latest_year = max(selected_years)
latest = a.loc[a["year"].eq(latest_year)].iloc[0]
previous = a.loc[a["year"].eq(latest_year - 1)]
sales_delta = float(latest["reported_sales_volume"] / previous.iloc[0]["reported_sales_volume"] * 100 - 100) if len(previous) else None
production_delta = float(latest["production"] / previous.iloc[0]["production"] * 100 - 100) if len(previous) else None

st.caption("Use the year filter to narrow every time-series view. Regional and category breakdowns are available for FY2024–FY2025 only.")

k1, k2, k3, k4 = st.columns(4)
k1.metric(f"Reported sales · {latest_year}", f"{latest['reported_sales_volume']/1e6:.3f}M", f"{sales_delta:+.1f}% YoY" if sales_delta is not None else "No prior year")
k2.metric(f"Production · {latest_year}", f"{latest['production']/1e6:.3f}M", f"{production_delta:+.1f}% YoY" if production_delta is not None else "No prior year")
k3.metric("Production − sales", f"{latest['production']-latest['reported_sales_volume']:+,}", "Units · not inventory change")
k4.metric("xEV share", f"{latest['xev_share_pct']:.1f}%" if pd.notna(latest.get("xev_share_pct")) else "N/A", f"{latest_year} annual share")

T1, T2, T3, T4 = st.tabs(["Overview", "Quarterly trends", "Markets & categories", "Data quality"])

with T1:
    st.subheader("Annual production and reported sales")
    annual_long = a_view.melt(id_vars="year", value_vars=["reported_sales_volume", "production"], var_name="series", value_name="vehicles")
    annual_long["series"] = annual_long["series"].map({"reported_sales_volume":"Reported sales", "production":"Production"})
    fig = px.bar(annual_long, x="year", y="vehicles", color="series", barmode="group", text_auto=".2s",
                 color_discrete_sequence=["#c8102e", "#334e68"], labels={"year":"Reporting year","vehicles":"Vehicles","series":"Measure"})
    fig.update_layout(legend_title_text="", height=390, margin=dict(l=10,r=15,t=20,b=10), yaxis_tickformat=",.0f")
    st.plotly_chart(fig, use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.markdown("**Annual growth**")
        growth = a_view[["year","sales_yoy_pct","production_yoy_pct"]].copy()
        growth = growth.melt(id_vars="year", var_name="series", value_name="growth_pct")
        growth["series"] = growth["series"].map({"sales_yoy_pct":"Reported sales", "production_yoy_pct":"Production"})
        fig2 = px.line(growth, x="year", y="growth_pct", color="series", markers=True,
                       color_discrete_sequence=["#c8102e", "#334e68"], labels={"growth_pct":"Change (%)","year":"Year","series":"Measure"})
        fig2.update_layout(height=310, legend_title_text="", margin=dict(l=5,r=5,t=15,b=5), yaxis_ticksuffix="%")
        st.plotly_chart(fig2, use_container_width=True)
    with right:
        st.markdown("**Annual data table**")
        display_a = a_view[["year","reported_sales_volume","production","sales_yoy_pct","production_yoy_pct","xev_share_pct"]].copy()
        display_a.columns = ["Year","Reported sales","Production","Sales YoY %","Production YoY %","xEV share %"]
        st.dataframe(display_a.style.format({"Reported sales":"{:,.0f}","Production":"{:,.0f}","Sales YoY %":"{:+.1f}","Production YoY %":"{:+.1f}","xEV share %":"{:.1f}"}), use_container_width=True, hide_index=True)

with T2:
    st.subheader("Quarterly production and reported sales")
    long_q = q.melt(id_vars=["period","year","quarter"], value_vars=["reported_sales_volume","production"], var_name="series", value_name="vehicles")
    long_q["series"] = long_q["series"].map({"reported_sales_volume":"Reported sales", "production":"Production"})
    fig = px.line(long_q, x="period", y="vehicles", color="series", markers=True,
                  color_discrete_sequence=["#c8102e", "#334e68"], labels={"period":"Quarter","vehicles":"Vehicles","series":"Measure"})
    fig.update_layout(height=420, legend_title_text="", margin=dict(l=10,r=10,t=20,b=10), yaxis_tickformat=",.0f")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Production minus reported sales**")
        fig = px.bar(q, x="period", y="production_sales_gap", color="production_sales_gap",
                     color_continuous_scale=["#c8102e","#e9edf2","#2b6a55"],
                     labels={"period":"Quarter","production_sales_gap":"Difference (vehicles)"})
        fig.add_hline(y=0, line_dash="dash", line_color="#444")
        fig.update_layout(height=330, coloraxis_showscale=False, margin=dict(l=5,r=5,t=10,b=5))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.markdown("**Year-on-year change by quarter**")
        yoy = q.melt(id_vars="period", value_vars=["sales_yoy_pct","production_yoy_pct"], var_name="series", value_name="growth")
        yoy["series"] = yoy["series"].map({"sales_yoy_pct":"Reported sales","production_yoy_pct":"Production"})
        fig = px.line(yoy, x="period", y="growth", color="series", markers=True,
                      color_discrete_sequence=["#c8102e","#334e68"], labels={"growth":"YoY change (%)","period":"Quarter","series":"Measure"})
        fig.update_layout(height=330, legend_title_text="", margin=dict(l=5,r=5,t=10,b=5), yaxis_ticksuffix="%")
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("View filtered quarterly records"):
        st.dataframe(q, use_container_width=True, hide_index=True)
    st.download_button("Download filtered quarterly data (CSV)", q.to_csv(index=False).encode("utf-8"), "quarterly_metrics_filtered.csv", "text/csv")

with T3:
    st.subheader("Regional performance · FY2024 vs FY2025")
    rlong = regional.melt(id_vars=["region"], value_vars=["sales_2024","sales_2025"], var_name="year", value_name="sales")
    rlong["year"] = rlong["year"].str.replace("sales_", "", regex=False)
    rlong["year"] = rlong["year"].astype(int)
    rlong = rlong[rlong["year"].isin([y for y in selected_years if y in (2024, 2025)])]
    if rlong.empty:
        st.info("Select FY2024 or FY2025 in the sidebar to view regional comparisons.")
    else:
        fig = px.bar(rlong, x="region", y="sales", color="year", barmode="group", text_auto=".3s",
                 color_discrete_sequence=["#8796a5","#c8102e"], labels={"region":"Region","sales":"Reported regional sales","year":"Year"})
        fig.update_layout(height=390, legend_title_text="", margin=dict(l=5,r=5,t=10,b=5), yaxis_tickformat=",.0f")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Vehicle category mix · FY2024 vs FY2025")
    clong = category.melt(id_vars=["category"], value_vars=["sales_2024","sales_2025"], var_name="year", value_name="sales")
    clong["year"] = clong["year"].str.replace("sales_", "", regex=False).astype(int)
    clong = clong[clong["year"].isin([y for y in selected_years if y in (2024, 2025)])]
    if clong.empty:
        st.info("Select FY2024 or FY2025 in the sidebar to view vehicle-category comparisons.")
    else:
        fig = px.bar(clong, x="year", y="sales", color="category", barmode="stack", text_auto=".2s",
                 color_discrete_sequence=["#b9c4d0","#334e68","#c8102e"], labels={"year":"Year","sales":"Reported category sales","category":"Category"})
        fig.update_layout(height=360, legend_title_text="", margin=dict(l=5,r=5,t=10,b=5), yaxis_tickformat=",.0f")
        st.plotly_chart(fig, use_container_width=True)
    st.caption("Regional and category tables are annual breakdowns, not additional volumes. FY2025 regional Asia includes BBAC unit sales per the official fact-sheet footnote.")
    st.dataframe(regional[["region","sales_2024","sales_2025","yoy_change_pct","share_2025_pct"]].style.format({"sales_2024":"{:,.0f}","sales_2025":"{:,.0f}","yoy_change_pct":"{:+.1f}%","share_2025_pct":"{:.1f}%"}), use_container_width=True, hide_index=True)

with T4:
    st.subheader("Validation and unusual observations")
    recon = annual_reconciliation(frames["quarterly"], frames["annual"])
    c1, c2 = st.columns(2)
    c1.metric("Annual sales reconciliation errors", f"{int((recon.sales_difference != 0).sum())}")
    c2.metric("Annual production reconciliation errors", f"{int((recon.production_difference != 0).sum())}")
    st.dataframe(recon, use_container_width=True, hide_index=True)

    flagged, fences = detect_iqr_outliers(q_all, multiplier=1.5)
    flagged_rows = flagged[flagged["iqr_flag"]][["period","production_sales_gap","iqr_lower_fence","iqr_upper_fence"]]
    st.markdown("**IQR screening of production minus reported sales**")
    st.write(f"1.5 × IQR fences: {fences['lower_fence']:,.0f} to {fences['upper_fence']:,.0f} vehicles.")
    if flagged_rows.empty:
        st.success("No quarterly observation was flagged by the selected IQR rule.")
    else:
        st.dataframe(flagged_rows, use_container_width=True, hide_index=True)
        st.info("IQR flags are review indicators, not errors. All source observations are retained. The production-sales difference is not inventory change.")

    st.markdown("**Automated data checks**")
    errors = validate_datasets(frames)
    if not errors:
        st.success("All structural, completeness, annual reconciliation, regional-total and category-total checks passed.")
    else:
        for error in errors:
            st.error(error)

    st.markdown("**Reporting and interpretation notes**")
    st.markdown("- The dashboard uses **reported sales volume** as a neutral label because source fact sheets vary in terminology (including ‘Unit sales’ and ‘Wholesales (including smart)’). It is not retail customer deliveries.")
    st.markdown("- Production minus reported sales is a comparison metric only; it must not be interpreted as inventory movement without inventory data.")
    st.markdown("- Regional and category breakdowns are only supplied for FY2024–FY2025 in this repository.")

with st.expander("Data sources and reporting notes"):
    st.dataframe(frames["sources"][["year","document_title","used_sections","printed_pages","source_url","data_note"]], use_container_width=True, hide_index=True)
    st.markdown("[Mercedes-Benz Fact Sheets – official index](https://group.mercedes-benz.com/investors/key-figures/fact-sheets/)")
    st.caption("Figures are transcribed from official reports. Always consult the linked report for context, footnotes and current definitions.")

st.divider()
st.caption("Academic case study · Team 100xDev · Data source: Mercedes-Benz Group official fact sheets · Descriptive analysis, no forecasting model")
