from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analytics import load_datasets, add_quarterly_metrics, annual_reconciliation, detect_iqr_outliers, validate_datasets


def frames():
    return load_datasets(ROOT / "data")


def test_all_dataset_checks_pass():
    assert validate_datasets(frames()) == []


def test_quarterly_reconciliation_is_exact():
    d = frames()
    result = annual_reconciliation(d["quarterly"], d["annual"])
    assert result["sales_difference"].eq(0).all()
    assert result["production_difference"].eq(0).all()


def test_quarterly_derived_metrics_and_outlier():
    d = frames()
    q = add_quarterly_metrics(d["quarterly"])
    assert len(q) == 16
    assert q.loc[q.period.eq("2024-Q4"), "production_sales_gap"].iloc[0] == -91684
    flagged, _ = detect_iqr_outliers(q)
    assert flagged.loc[flagged.iqr_flag, "period"].tolist() == ["2024-Q4"]


def test_region_and_category_totals_match_annual():
    d = frames()
    for year in (2024, 2025):
        total = int(d["annual"].loc[d["annual"].year.eq(year), "reported_sales_volume"].iloc[0])
        assert int(d["regional"][f"sales_{year}"].sum()) == total
        assert int(d["category"][f"sales_{year}"].sum()) == total
