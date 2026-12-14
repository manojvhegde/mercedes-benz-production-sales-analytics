# Mercedes-Benz Cars: Global Vehicle Production & Sales Analytics

**Data Analytics case study | Team 100xDev**  
**Student:** Manoj V Hegde  
**Mentor:** Shaista Tarannum

This project analyses Mercedes-Benz Cars' global reported unit-sales and vehicle-production series for FY2022–FY2025. It includes a Python/Streamlit dashboard, the source datasets, reusable analytical functions, validation tests, generated charts, the academic book chapter, and the university presentation.

> **Scope and terminology:** The main quarterly/annual series is taken from the Mercedes-Benz Cars – Overview table in the official fact sheets, where the measure is labelled **Unit sales**. The project uses the neutral field name `reported_sales_volume` to distinguish company-reported unit sales from retail customer deliveries. Regional and product-category tables have their own source labels and footnotes; see `docs/DATA_SOURCES_AND_NOTES.md`. Production minus reported sales is a comparison measure, **not inventory change**.

## At a glance

- **Coverage:** 16 quarterly observations, 2022-Q1 to 2025-Q4.
- **Scope:** Global Mercedes-Benz Cars reporting series; not Mercedes-Benz India only.
- **Breakdowns:** Regional and vehicle-category comparisons for FY2024–FY2025.
- **Methods:** Descriptive statistics, chronological trend comparisons, YoY/QoQ calculations, production-sales gap and IQR anomaly screening.
- **No predictive model or causal claim is made.**

## Dashboard

### Streamlit dashboard
Run the interactive dashboard locally:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The app contains four sections: Overview, Quarterly Trends, Markets & Categories, and Data Quality. It provides year filters and filtered-data downloads.

### Standalone HTML dashboard
Open `outputs/standalone_dashboard.html` in a modern browser. Plotly JavaScript is embedded in the file, so the charts do not require a separate Plotly CDN download.

### Publish a live dashboard
The app can be deployed using [Streamlit Community Cloud](https://share.streamlit.io/). Sign in with GitHub, create an app, select this repository, branch `main`, and entrypoint `app.py`. The project dependencies are in `requirements.txt`. Once deployed, add the public `streamlit.app` URL to this README and share it with the faculty reviewer. See `docs/GITHUB_SETUP.md` for steps.

## Repository contents

```text
.
├── app.py                         # Interactive Streamlit dashboard
├── data/                          # Source-derived CSV datasets
├── src/analytics.py               # Reusable calculations and validation
├── scripts/                       # Rebuild analysis outputs and HTML dashboard
├── tests/                         # Automated checks for data integrity
├── outputs/                       # Charts, derived CSVs, validation report, HTML dashboard
├── docs/                          # Data dictionary, methodology, source notes, GitHub guide
├── book_chapter/                  # Editable chapter and PDF
├── deliverables/
│   ├── Mercedes_Benz_Cars_Analysis.xlsx
│   └── presentation/              # Final PPTX and PDF
├── requirements.txt
├── requirements-dev.txt
├── DATA_LICENSE.md
└── LICENSE                        # MIT license for original project code
```

## Datasets

| File | Contents |
|---|---|
| `data/quarterly_production_sales.csv` | 16 quarterly production and reported-sales observations |
| `data/annual_summary.csv` | Annual production, reported sales and available xEV share |
| `data/regional_sales.csv` | FY2024–FY2025 regional breakdown |
| `data/category_sales.csv` | FY2024–FY2025 Top-End, Core and Entry breakdown |
| `data/source_catalog.csv` | Official source documents, URLs, printed page references and notes |

Read `docs/DATA_DICTIONARY.md` before using the columns. Read `docs/DATA_SOURCES_AND_NOTES.md` for scope, reporting labels, BBAC footnote and data limitations.

## Reproduce the analysis

Python 3.10 or newer is recommended.

```bash
python -m pip install -r requirements.txt
python scripts/run_analysis.py
python scripts/build_standalone_dashboard.py
```

The scripts regenerate derived metrics, validation outputs and charts under `outputs/`.

Run automated tests with:

```bash
python -m pip install -r requirements-dev.txt
pytest -q
```

GitHub Actions also runs the validation tests on pushes and pull requests using the workflow in `.github/workflows/tests.yml`.

## Key data-integrity notes

- Quarterly production and reported-sales values reconcile exactly to the published annual totals for FY2022–FY2025.
- Regional and category tables reconcile separately to annual totals for FY2024 and FY2025.
- FY2025 Asia regional sales include BBAC as specified in the official fact-sheet footnote.
- Regional/category reporting labels differ from the main Cars Overview series; these are documented and should not be silently treated as identical retail-delivery measures.
- The Q4 2024 production-sales gap is flagged by the IQR rule and retained because the reported figures were verified.
- The production-sales gap is not an inventory estimate.

## Data sources and attribution

The numerical data are transcribed from official Mercedes-Benz Group fact sheets. Exact source URLs and printed page references are listed in `data/source_catalog.csv` and `docs/DATA_SOURCES_AND_NOTES.md`. The repository does not claim ownership of Mercedes-Benz Group publications, trademarks or protected material. See `DATA_LICENSE.md` before redistribution or reuse.

## Team and academic submission

Team: **100xDev**  
Student: **Manoj V Hegde**  
Mentor: **Shaista Tarannum**

The final university presentation and book chapter are included under `deliverables/` and `book_chapter/` respectively. The publisher's final formatting rules, when issued, take precedence over the included chapter styling.
