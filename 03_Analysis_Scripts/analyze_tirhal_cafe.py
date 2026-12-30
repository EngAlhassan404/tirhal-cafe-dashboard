"""
ترحال كافيه — End-to-End Data Cleaning & Analysis Pipeline (v2)
Normalization-first deduplication matching Alhassan's Power Query logic.
Generates:
  - 02_Cleaned_Data/tirhal_cafe_sales_clean.csv
  - 02_Cleaned_Data/cleaning_summary.json
  - 06_Web_Dashboard/dashboard_data.json
"""
import json
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW_PATH = BASE / "01_Raw_Data" / "tirhal_cafe_sales_raw.csv"
CLEAN_PATH = BASE / "02_Cleaned_Data" / "tirhal_cafe_sales_clean.csv"
SUMMARY_PATH = BASE / "02_Cleaned_Data" / "cleaning_summary.json"
WEB_DATA_PATH = BASE / "06_Web_Dashboard" / "dashboard_data.json"

df = pd.read_csv(RAW_PATH, encoding="utf-8-sig")
rows_raw = len(df)

# 1. Strip whitespace in all string columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype("string").str.strip()

# 2. Parse date & time FIRST (needed for shift imputation and Arabic weekdays)
df["التاريخ_dt"] = pd.to_datetime(df["التاريخ"], errors="coerce")
df["الساعة"] = pd.to_datetime(df["الوقت"], format="%H:%M", errors="coerce").dt.hour
df["الشهر"] = df["التاريخ_dt"].dt.to_period("M").astype(str)

# Arabic weekday mapping (matching Tableau CASE DATEPART('weekday', [التاريخ]))
# Python dt.dayofweek: Monday=0 .. Sunday=6
ar_days = {
    6: "الأحد",
    0: "الاثنين",
    1: "الثلاثاء",
    2: "الأربعاء",
    3: "الخميس",
    4: "الجمعة",
    5: "السبت",
}
day_order_ar = ["الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"]
df["اليوم_عربي"] = df["التاريخ_dt"].dt.dayofweek.map(ar_days)

# 3. Standardize shift from hour (before deduplication)
missing_shift_before = int(df["الوردية"].isna().sum())
df.loc[df["الوردية"].isna() & (df["الساعة"] < 14), "الوردية"] = "صباحي"
df.loc[df["الوردية"].isna(), "الوردية"] = "مسائي"

# 4. Standardize missing section & cashier (before deduplication)
missing_section_before = int(df["القسم"].isna().sum())
df["القسم"] = df["القسم"].fillna("غير محدد")
missing_cashier_before = int(df["اسم_الكاشير"].isna().sum())
df["اسم_الكاشير"] = df["اسم_الكاشير"].fillna("غير محدد")

# 5. Standardize payment method (before deduplication)
pay_map = {
    "نقدي (Cash)": "نقدي",
    "نقدي": "نقدي",
    "Cash": "نقدي",
    "كاش": "نقدي",
    "تحويل بنكي": "تحويل بنكي",
}
pay_fixed = int((~df["طريقة_الدفع"].isin(["نقدي", "تحويل بنكي"])).sum())
df["طريقة_الدفع"] = df["طريقة_الدفع"].map(lambda x: pay_map.get(x, x) if pd.notna(x) else "غير محدد")

# 6. Standardize product names (before deduplication)
item_map = {
    "Cortado": "كورتادو",
    "كورتادو (Cortado)": "كورتادو",
    "كورتادو": "كورتادو",
}
item_fixed = int(df["اسم_الصنف"].isin(["Cortado", "كورتادو (Cortado)"]).sum())
df["اسم_الصنف"] = df["اسم_الصنف"].map(lambda x: item_map.get(x, x) if pd.notna(x) else "غير محدد")

# 7. Recalculate الاجمالي_YER (before deduplication)
expected_total = df["الكمية"] * df["سعر_الوحدة_YER"]
mismatch_mask = df["الاجمالي_YER"] != expected_total
calc_mismatches = int(mismatch_mask.sum())
df["الاجمالي_الاصلي_YER"] = df["الاجمالي_YER"]
df.loc[mismatch_mask, "الاجمالي_YER"] = expected_total[mismatch_mask]

# 8. Standardize notes (keep 'مراجعة السعر' as audit trail, just trim/fill nulls)
df["ملاحظات"] = df["ملاحظات"].fillna("")

# 9. DEDUPLICATE LAST (matching Power Query Table.Distinct after normalization)
dedup_cols = [
    "رقم_الفاتورة", "التاريخ", "الوقت", "الوردية", "القسم",
    "اسم_الكاشير", "اسم_الصنف", "التصنيف", "الكمية",
    "سعر_الوحدة_YER", "الاجمالي_YER", "التكلفة_التقديرية_YER",
    "طريقة_الدفع", "حالة_الطلب", "ملاحظات"
]
exact_dups = int(df.duplicated(subset=dedup_cols).sum())
df = df.drop_duplicates(subset=dedup_cols).reset_index(drop=True)
rows_after_dedup = len(df)

# 10. Profit calculation
df["الربح_الجمالي_YER"] = df["الاجمالي_YER"] - df["التكلفة_التقديرية_YER"]

# Save cleaned dataset
df.to_csv(CLEAN_PATH, index=False, encoding="utf-8-sig")

# Split completed vs cancelled/returned
completed = df[df["حالة_الطلب"] == "مكتمل"].copy()
returns = df[df["حالة_الطلب"] != "مكتمل"].copy()

total_sales = float(completed["الاجمالي_YER"].sum())
total_orders = int(completed["رقم_الفاتورة"].nunique())
total_units = int(completed["الكمية"].sum())
total_profit = float(completed["الربح_الجمالي_YER"].sum())

kpis = {
    "rows_raw": rows_raw,
    "exact_dups_removed": exact_dups,
    "rows_clean": rows_after_dedup,
    "completed_rows": int(len(completed)),
    "return_rows": int(len(returns)),
    "pay_method_standardized": pay_fixed,
    "item_names_standardized": item_fixed,
    "calc_mismatches_fixed": calc_mismatches,
    "missing_shift_imputed": missing_shift_before,
    "missing_section_filled": missing_section_before,
    "missing_cashier_filled": missing_cashier_before,
    "gross_revenue_yer": int(round(total_sales)),
    "returns_value_yer": int(round(returns["الاجمالي_YER"].sum())),
    "net_revenue_yer": int(round(df["الاجمالي_YER"].sum())),
    "total_cogs_yer": int(round(completed["التكلفة_التقديرية_YER"].sum())),
    "gross_profit_yer": int(round(total_profit)),
    "gross_margin_pct": round(total_profit / total_sales * 100, 1),
    "total_orders": total_orders,
    "total_units": total_units,
    "aov_yer": int(round(total_sales / total_orders)),
    "items_per_order": round(total_units / total_orders, 2),
    "avg_unit_price_yer": int(round(total_sales / total_units)),
}

# Aggregations for dashboard (both Sales & Units for dynamic Tableau-style toggle)
monthly = (
    completed.groupby("الشهر", as_index=False)[["الاجمالي_YER", "الكمية", "الربح_الجمالي_YER"]]
    .sum()
    .sort_values("الشهر")
    .rename(columns={"الشهر": "label"})
)

by_category = (
    completed.groupby("التصنيف", as_index=False)[["الاجمالي_YER", "الكمية", "الربح_الجمالي_YER"]]
    .sum()
    .sort_values("الاجمالي_YER", ascending=False)
)

by_section = (
    completed.groupby("القسم", as_index=False)[["الاجمالي_YER", "الكمية"]]
    .sum()
    .sort_values("الاجمالي_YER", ascending=False)
)

by_hour = (
    completed.groupby("الساعة", as_index=False)
    .agg(
        الاجمالي_YER=("الاجمالي_YER", "sum"),
        الكمية=("الكمية", "sum"),
        الوردية=("الوردية", lambda s: s.mode().iloc[0] if not s.mode().empty else "غير محدد"),
    )
    .sort_values("الساعة")
)

by_shift = (
    completed.groupby("الوردية", as_index=False)[["الاجمالي_YER", "الكمية"]]
    .sum()
    .sort_values("الاجمالي_YER", ascending=False)
)

by_payment = (
    completed.groupby("طريقة_الدفع", as_index=False)[["الاجمالي_YER", "الكمية"]]
    .sum()
    .sort_values("الاجمالي_YER", ascending=False)
)

all_products = (
    completed.groupby("اسم_الصنف", as_index=False)[["الاجمالي_YER", "الكمية", "الربح_الجمالي_YER"]]
    .sum()
    .sort_values("الاجمالي_YER", ascending=False)
)

by_day = (
    completed.groupby("اليوم_عربي", as_index=False)[["الاجمالي_YER", "الكمية"]]
    .sum()
)
by_day["__ord"] = by_day["اليوم_عربي"].map({d: i for i, d in enumerate(day_order_ar)})
by_day = by_day.sort_values("__ord").drop(columns=["__ord"])

# Products by Day of Week matrix (top 10 products by sales)
top10_names = all_products["اسم_الصنف"].head(10).tolist()
prod_day_df = (
    completed[completed["اسم_الصنف"].isin(top10_names)]
    .groupby(["اسم_الصنف", "اليوم_عربي"], as_index=False)[["الاجمالي_YER", "الكمية"]]
    .sum()
)
products_by_day = []
for pname in top10_names:
    sub = prod_day_df[prod_day_df["اسم_الصنف"] == pname].set_index("اليوم_عربي")
    sales_row = [int(round(sub.loc[d, "الاجمالي_YER"])) if d in sub.index else 0 for d in day_order_ar]
    units_row = [int(sub.loc[d, "الكمية"]) if d in sub.index else 0 for d in day_order_ar]
    products_by_day.append({
        "product": pname,
        "sales": sales_row,
        "units": units_row,
    })

by_cashier = (
    completed.groupby("اسم_الكاشير", as_index=False)
    .agg(الاجمالي_YER=("الاجمالي_YER", "sum"), رقم_الفاتورة=("رقم_الفاتورة", "nunique"))
    .sort_values("الاجمالي_YER", ascending=False)
)

dashboard_data = {
    "kpis": kpis,
    "day_order_ar": day_order_ar,
    "monthly": monthly.to_dict(orient="records"),
    "by_category": by_category.to_dict(orient="records"),
    "by_section": by_section.to_dict(orient="records"),
    "by_hour": by_hour.to_dict(orient="records"),
    "by_shift": by_shift.to_dict(orient="records"),
    "by_payment": by_payment.to_dict(orient="records"),
    "by_day": by_day.to_dict(orient="records"),
    "top_products": all_products.to_dict(orient="records"),
    "products_by_day": products_by_day,
    "by_cashier": by_cashier.to_dict(orient="records"),
}

SUMMARY_PATH.write_text(json.dumps(kpis, ensure_ascii=False, indent=2), encoding="utf-8")
WEB_DATA_PATH.write_text(json.dumps(dashboard_data, ensure_ascii=False, indent=2), encoding="utf-8")

print(json.dumps(kpis, ensure_ascii=False, indent=2))
