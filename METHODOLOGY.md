# Methodology

## Research objective

Describe how Mercedes-Benz Cars production and reported sales volume changed across FY2022–FY2025, compare the two measures, and explore the published FY2024–FY2025 regional and vehicle-category mix.

## Analytical steps

1. **Load and profile:** read the four fact-sheet datasets; check fields, types, missing values, duplicates and plausible positive volume values.
2. **Prepare:** order the quarterly dataset chronologically and retain the official source labels and URLs.
3. **Calculate:** derive production-sales gap, production-to-sales ratio, year-on-year change and quarter-on-quarter change.
4. **Describe:** calculate count, mean, median, mode (where any values repeat), sample standard deviation, quartiles, IQR, minimum and maximum.
5. **Screen anomalies:** use the 1.5 × IQR rule on the production-sales gap. The rule flags a potential observation for review; it does not authorize automatic deletion.
6. **Validate:** reconcile quarterly sums with published annual totals and test regional/category annual totals.
7. **Communicate:** provide annual and quarterly trend charts, regional and category comparisons, and data-quality notes in the dashboard.

## Analytical boundaries

- No forecast or causal model is fitted.
- Quarterly observations are a short time series (16 observations); no predictive performance metric is claimed.
- Regional/category breakdowns are available only for 2024–2025 in this repository.
- Published reporting labels vary. The interface therefore uses “reported sales volume” and exposes source notes.
- The production-sales gap is not treated as inventory change.
