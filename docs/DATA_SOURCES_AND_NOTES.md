# Data sources and reporting notes

## Official sources

The project transcribes the Mercedes-Benz Cars overview and its separately labelled annual regional/category breakdown tables from the official Mercedes-Benz Group fact sheets:

| Year | Fact sheet | Main pages used |
|---|---|---:|
| 2022 | [Q4 and FY2022 Fact Sheet](https://group.mercedes-benz.com/dokumente/investoren/berichte/geschaeftsberichte/mercedes-benz/mercedes-benz-factsheet-q4-2022-final.pdf) | 18 |
| 2023 | [Q4 and FY2023 Fact Sheet](https://group.mercedes-benz.com/dokumente/investoren/berichte/geschaeftsberichte/mercedes-benz/mercedes-benz-factsheet-q4-2023-final.pdf) | 19–21 |
| 2024 | [Q4 and FY2024 Fact Sheet](https://group.mercedes-benz.com/dokumente/investoren/berichte/geschaeftsberichte/mercedes-benz/mercedes-benz-factsheet-q4-2024.pdf) | 19–21 |
| 2025 | [Q4 and FY2025 Fact Sheet](https://group.mercedes-benz.com/dokumente/investoren/berichte/geschaeftsberichte/mercedes-benz/mercedes-benz-factsheet-q4-2025.pdf) | 19–21 |

Official index: [Mercedes-Benz Fact Sheets](https://group.mercedes-benz.com/investors/key-figures/fact-sheets/).

## Scope and terminology

1. The core quarterly and annual series is taken from the **Mercedes-Benz Cars – Overview** table. The source table labels the measure **“Unit sales”** in all four years covered (2022–2025). The neutral field name `reported_sales_volume` is used in the analysis to emphasise that the values are company-reported unit-sales figures, not retail customer deliveries.
2. The separate annual regional and product-category tables use table labels that differ by reporting year. The FY2023 breakdown tables use “Wholesales (including smart)”; FY2024 regional sales are labelled “Group sales (including smart)”; FY2025 regional/category totals are labelled “Group sales” (with a footnote for BBAC). These are recorded separately in the regional and category CSVs and must not be conflated with the core overview label.
3. The FY2025 fact-sheet footnote states that the Asia regional figure includes sales of Beijing Benz Automotive Co., Ltd. (BBAC), an equity-method investment.
4. Regional and category breakdowns in this repository cover FY2024 and FY2025 only. Category labels and totals are transcribed from the annual product-category tables.
5. `production - reported_sales_volume` is a comparison measure only. It is **not inventory change**. Inventory movements require opening/closing stock, timing and other stock-movement information not contained in these public aggregate tables.
6. Regional and product-category totals are separate breakdowns. Do not add them to one another or to the annual totals.
7. The project intentionally analyses FY2022–FY2025, the four-year series originally selected for the assignment. FY2026 interim releases are not mixed into the completed-year comparison.

## Reconciliation results

The 16 quarterly observations sum exactly to the source annual totals for reported unit sales and production in every year from 2022 through 2025. Regional and category datasets separately reconcile to the annual sales totals for 2024 and 2025. The checks are automated in `src/analytics.py` and `tests/test_analytics.py`.
