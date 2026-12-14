"""Reusable analytics and validation functions for the project."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple
import numpy as np
import pandas as pd

DATA_FILES = {
    "quarterly": "quarterly_production_sales.csv",
    "annual": "annual_summary.csv",
    "regional": "regional_sales.csv",
    "category": "category_sales.csv",
    "sources": "source_catalog.csv",
}


def load_datasets(data_dir: str | Path) -> Dict[str, pd.DataFrame]:
    """Load the five project CSVs from a data directory."""
    data_dir = Path(data_dir)
    frames = {name: pd.read_csv(data_dir / filename) for name, filename in DATA_FILES.items()}
    frames["quarterly"]["year"] = frames["quarterly"]["year"].astype(int)
    frames["quarterly"]["quarter"] = frames["quarterly"]["quarter"].astype(int)
    frames["annual"]["year"] = frames["annual"]["year"].astype(int)
    return frames


def add_quarterly_metrics(quarterly: pd.DataFrame) -> pd.DataFrame:
    """Add derived metrics. The production-sales gap is not an inventory measure."""
    q = quarterly.copy().sort_values(["year", "quarter"]).reset_index(drop=True)
    q["production_sales_gap"] = q["production"] - q["reported_sales_volume"]
    q["production_to_sales_ratio"] = q["production"] / q["reported_sales_volume"]
    q["sales_yoy_pct"] = q["reported_sales_volume"].pct_change(4) * 100
    q["production_yoy_pct"] = q["production"].pct_change(4) * 100
    q["sales_qoq_pct"] = q["reported_sales_volume"].pct_change() * 100
    q["production_qoq_pct"] = q["production"].pct_change() * 100
    return q



def add_annual_metrics(annual: pd.DataFrame) -> pd.DataFrame:
    """Add year-on-year growth columns from official annual totals."""
    a = annual.copy().sort_values("year").reset_index(drop=True)
    a["sales_yoy_pct"] = a["reported_sales_volume"].pct_change() * 100
    a["production_yoy_pct"] = a["production"].pct_change() * 100
    return a


def annual_reconciliation(quarterly: pd.DataFrame, annual: pd.DataFrame) -> pd.DataFrame:
    """Compare sums of quarterly observations with official annual totals."""
    sums = quarterly.groupby("year", as_index=False).agg(
        quarter_sales_sum=("reported_sales_volume", "sum"),
        quarter_production_sum=("production", "sum"),
    )
    out = sums.merge(
        annual[["year", "reported_sales_volume", "production"]],
        on="year", how="outer", validate="one_to_one"
    )
    out["sales_difference"] = out["quarter_sales_sum"] - out["reported_sales_volume"]
    out["production_difference"] = out["quarter_production_sum"] - out["production"]
    out["sales_match"] = out["sales_difference"].eq(0)
    out["production_match"] = out["production_difference"].eq(0)
    return out.sort_values("year").reset_index(drop=True)


def descriptive_statistics(quarterly: pd.DataFrame) -> pd.DataFrame:
    """Return transparent descriptive statistics for the main quarterly series."""
    fields = {
        "Reported sales volume": quarterly["reported_sales_volume"],
        "Production": quarterly["production"],
        "Production - reported sales": quarterly["production_sales_gap"],
    }
    rows = []
    for label, s in fields.items():
        mode_values = s.mode().tolist()
        rows.append({
            "metric": label,
            "count": int(s.count()),
            "mean": float(s.mean()),
            "median": float(s.median()),
            "mode": ", ".join(map(str, mode_values)) if len(mode_values) else "No repeated value",
            "std_dev_sample": float(s.std(ddof=1)),
            "min": float(s.min()),
            "q1": float(s.quantile(0.25)),
            "q3": float(s.quantile(0.75)),
            "max": float(s.max()),
            "iqr": float(s.quantile(0.75) - s.quantile(0.25)),
        })
    return pd.DataFrame(rows)


def detect_iqr_outliers(quarterly: pd.DataFrame, multiplier: float = 1.5) -> Tuple[pd.DataFrame, dict]:
    """Flag potential IQR outliers in production minus reported sales; retain all rows."""
    q = quarterly.copy()
    s = q["production_sales_gap"]
    q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
    iqr = q3 - q1
    lower, upper = q1 - multiplier * iqr, q3 + multiplier * iqr
    q["iqr_lower_fence"] = lower
    q["iqr_upper_fence"] = upper
    q["iqr_flag"] = (s < lower) | (s > upper)
    metadata = {"q1": q1, "q3": q3, "iqr": iqr, "lower_fence": lower, "upper_fence": upper, "multiplier": multiplier}
    return q, metadata


def validate_datasets(frames: Dict[str, pd.DataFrame]) -> list[str]:
    """Return a list of validation errors. Empty list means checks passed."""
    errors: list[str] = []
    q, a, r, c = frames["quarterly"], frames["annual"], frames["regional"], frames["category"]
    required_q = {"period", "year", "quarter", "reported_sales_volume", "production", "source_url"}
    missing = required_q - set(q.columns)
    if missing:
        errors.append(f"Quarterly dataset missing columns: {sorted(missing)}")
        return errors
    if len(q) != 16:
        errors.append(f"Expected 16 quarterly observations; found {len(q)}")
    if q["period"].duplicated().any():
        errors.append("Duplicate period values found in quarterly dataset")
    expected = [(year, quarter) for year in range(2022, 2026) for quarter in range(1, 5)]
    actual = list(q.sort_values(["year", "quarter"])[["year", "quarter"]].itertuples(index=False, name=None))
    if actual != expected:
        errors.append("Quarterly periods do not form a complete 2022-Q1 to 2025-Q4 sequence")
    if q[["reported_sales_volume", "production"]].isna().any().any():
        errors.append("Missing reported sales or production values found")
    if (q[["reported_sales_volume", "production"]] <= 0).any().any():
        errors.append("Non-positive reported sales or production value found")

    try:
        recon = annual_reconciliation(q, a)
        if not recon["sales_match"].all():
            errors.append("Quarterly reported-sales sums do not match official annual totals")
        if not recon["production_match"].all():
            errors.append("Quarterly production sums do not match official annual totals")
    except Exception as exc:  # pragma: no cover - defensive validation message
        errors.append(f"Annual reconciliation could not be completed: {exc}")

    for year in (2024, 2025):
        expected_total = a.loc[a["year"].eq(year), "reported_sales_volume"]
        if len(expected_total) != 1:
            errors.append(f"Expected one annual total for {year}")
            continue
        if int(r[f"sales_{year}"].sum()) != int(expected_total.iloc[0]):
            errors.append(f"Regional {year} total does not match annual reported-sales total")
        if int(c[f"sales_{year}"].sum()) != int(expected_total.iloc[0]):
            errors.append(f"Category {year} total does not match annual reported-sales total")
    return errors
