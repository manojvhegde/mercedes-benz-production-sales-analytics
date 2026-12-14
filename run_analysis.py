"""Build reproducible derived datasets, validation reports and static charts."""
from pathlib import Path
import sys
import json
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analytics import load_datasets, add_quarterly_metrics, add_annual_metrics, annual_reconciliation, descriptive_statistics, detect_iqr_outliers, validate_datasets

OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
frames = load_datasets(ROOT / "data")
errors = validate_datasets(frames)
if errors:
    raise SystemExit("Validation failed:\n- " + "\n- ".join(errors))
q = add_quarterly_metrics(frames["quarterly"])
a = add_annual_metrics(frames["annual"])
a.to_csv(OUT / "annual_derived_metrics.csv", index=False)
recon = annual_reconciliation(frames["quarterly"], frames["annual"])
stats = descriptive_statistics(q)
flagged, fences = detect_iqr_outliers(q)

q.to_csv(OUT / "quarterly_derived_metrics.csv", index=False)
recon.to_csv(OUT / "annual_reconciliation.csv", index=False)
stats.to_csv(OUT / "quarterly_descriptive_statistics.csv", index=False)
flagged.loc[flagged["iqr_flag"]].to_csv(OUT / "iqr_flagged_quarters.csv", index=False)
with open(OUT / "validation_summary.json", "w", encoding="utf-8") as f:
    json.dump({"status":"passed", "quarterly_observations":len(q), "years":sorted(q.year.unique().tolist()), "sales_reconciliation_errors":int((recon.sales_difference != 0).sum()), "production_reconciliation_errors":int((recon.production_difference != 0).sum()), "iqr_fences":fences, "flagged_periods":flagged.loc[flagged.iqr_flag,"period"].tolist()}, f, indent=2)

plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":9, "axes.titleweight":"bold"})
# Quarterly trend
fig, ax = plt.subplots(figsize=(11, 4.8), dpi=180)
x = range(len(q))
ax.plot(x, q.reported_sales_volume/1000, marker="o", linewidth=2.3, color="#c8102e", label="Reported sales")
ax.plot(x, q.production/1000, marker="s", linewidth=2.3, color="#334e68", label="Production")
ax.set_title("Mercedes-Benz Cars · quarterly reported sales and production")
ax.set_ylabel("Vehicles (thousands)")
ax.set_xticks(list(x), q.period, rotation=45, ha="right")
ax.grid(axis="y", alpha=.25)
ax.spines[["top","right"]].set_visible(False)
ax.legend(frameon=False, ncol=2)
fig.tight_layout()
fig.savefig(OUT/"quarterly_production_sales.png", facecolor="white", bbox_inches="tight")
plt.close(fig)
# Regional comparison
fig, ax = plt.subplots(figsize=(8.5, 4.6), dpi=180)
regions = frames["regional"].sort_values("sales_2025")
y = range(len(regions))
h=.34
ax.barh([v-h/2 for v in y], regions.sales_2024/1000, height=h, color="#aeb9c6", label="FY2024")
ax.barh([v+h/2 for v in y], regions.sales_2025/1000, height=h, color="#c8102e", label="FY2025")
ax.set_yticks(list(y), regions.region)
ax.set_xlabel("Reported regional sales (thousands)")
ax.set_title("Regional reported sales · FY2024 vs FY2025")
ax.grid(axis="x", alpha=.2)
ax.spines[["top","right","left"]].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(OUT/"regional_sales_comparison.png", facecolor="white", bbox_inches="tight")
plt.close(fig)
# Category mix 2025
fig, ax = plt.subplots(figsize=(7.8, 4.2), dpi=180)
cats=frames["category"].sort_values("sales_2025", ascending=True)
ax.barh(cats.category, cats.sales_2025/1000, color=["#c8102e","#334e68","#aeb9c6"])
ax.set_xlabel("Reported category sales (thousands)")
ax.set_title("Vehicle category mix · FY2025")
ax.grid(axis="x",alpha=.2)
ax.spines[["top","right","left"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT/"category_mix_2025.png", facecolor="white", bbox_inches="tight")
plt.close(fig)
print("Validation passed. Generated:")
for p in sorted(OUT.iterdir()):
    print(f" - {p.relative_to(ROOT)}")
