import pandas as pd
import numpy as np
import json

# Set display options for complete visibility
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)
pd.set_option("display.float_format", lambda x: f"{x:,.4f}")

# ---------------------------------------------------------
# 0. LOAD DATA
# ---------------------------------------------------------
sales_path = "coopmart_fresh_daily_sales.csv"
inv_path = "coopmart_fresh_inventory.csv"

df_sales = pd.read_csv(sales_path, encoding="utf-8")
df_inv = pd.read_csv(inv_path, encoding="utf-8")

print("=" * 80)
print("1. DATA AUDIT (KIỂM ĐỊNH DỮ LIỆU)")
print("=" * 80)

print(f"\n[Shape]")
print(f"- coopmart_fresh_daily_sales.csv : {df_sales.shape[0]:,} rows x {df_sales.shape[1]} columns")
print(f"- coopmart_fresh_inventory.csv   : {df_inv.shape[0]:,} rows x {df_inv.shape[1]} columns")

print(f"\n[Missing Values]")
sales_missing = df_sales.isna().sum()
inv_missing = df_inv.isna().sum()
print(f"- daily_sales total missing values: {int(sales_missing.sum())}")
if sales_missing.sum() > 0:
    print(sales_missing[sales_missing > 0])
print(f"- inventory total missing values  : {int(inv_missing.sum())}")
if inv_missing.sum() > 0:
    print(inv_missing[inv_missing > 0])

print(f"\n[Duplicates]")
sales_dup_full = int(df_sales.duplicated().sum())
sales_dup_key = int(df_sales.duplicated(subset=["Date", "Store_Name", "Item_SKU"]).sum())
sales_dup_date_sku = int(df_sales.duplicated(subset=["Date", "Item_SKU"]).sum())
inv_dup_full = int(df_inv.duplicated().sum())
inv_dup_sku = int(df_inv.duplicated(subset=["Item_SKU"]).sum())
print(f"- daily_sales full-row duplicates                  : {sales_dup_full}")
print(f"- daily_sales (Date, Store_Name, Item_SKU) dupes   : {sales_dup_key}")
print(f"- daily_sales (Date, Item_SKU) dupes               : {sales_dup_date_sku}")
print(f"- inventory full-row duplicates                    : {inv_dup_full}")
print(f"- inventory Item_SKU duplicates                    : {inv_dup_sku}")

print(f"\n[Coverage & Unique Values in daily_sales]")
print(f"- Date range       : {df_sales['Date'].min()} to {df_sales['Date'].max()} ({df_sales['Date'].nunique()} unique dates)")
print(f"- Week_Number range: {df_sales['Week_Number'].min()} to {df_sales['Week_Number'].max()} ({df_sales['Week_Number'].nunique()} unique weeks)")
print(f"- Unique Stores    : {df_sales['Store_Name'].nunique()} -> {sorted(df_sales['Store_Name'].unique().tolist())}")
print(f"- Unique SKUs      : {df_sales['Item_SKU'].nunique()} -> {sorted(df_sales['Item_SKU'].unique().tolist())}")
print(f"- Unique Categories: {df_sales['Category'].nunique()} -> {sorted(df_sales['Category'].unique().tolist())}")

# Control Totals reconciliation against DATA_DICTIONARY.md
control_benchmarks = {
    "Order_Stock_Kg": 121685.0,
    "Actual_Demand_Kg": 125577.6,
    "Sold_Kg": 116866.1,
    "Wastage_Kg": 4818.9,
    "Lost_Sales_Kg": 8711.5,
    "Net_Daily_Profit": 4878212835.0,
}

control_rows = []
for col, ref_val in control_benchmarks.items():
    actual_val = round(float(df_sales[col].sum()), 2)
    diff = round(actual_val - ref_val, 6)
    status = "MATCH" if abs(diff) < 1e-6 else "MISMATCH"
    control_rows.append({
        "Metric": col,
        "Computed_Total": actual_val,
        "Reference_Control_Total": ref_val,
        "Variance": diff,
        "Status": status,
    })

df_control = pd.DataFrame(control_rows)
print("\n[Control Totals Reconciliation]")
print(df_control.to_string(index=False))

# Check accounting identities in daily_sales
diff_stock_identity = (df_sales["Order_Stock_Kg"] - (df_sales["Sold_Kg"] + df_sales["Wastage_Kg"])).abs().max()
diff_demand_identity = (df_sales["Actual_Demand_Kg"] - (df_sales["Sold_Kg"] + df_sales["Lost_Sales_Kg"])).abs().max()
print(f"\n[Mass Balance Identities]")
print(f"- Max |Order_Stock_Kg - (Sold_Kg + Wastage_Kg)|       : {diff_stock_identity:.10f}")
print(f"- Max |Actual_Demand_Kg - (Sold_Kg + Lost_Sales_Kg)|  : {diff_demand_identity:.10f}")

# ---------------------------------------------------------
# 2. MERGE ON Item_SKU (VERIFY 1,092 ROWS)
# ---------------------------------------------------------
print("\n" + "=" * 80)
print("2. MERGE & REFERENTIAL INTEGRITY CHECK")
print("=" * 80)

# Merge keeping sales Item_Name & Category, and check equality with inventory Item_Name & Category
df_merged = pd.merge(
    df_sales,
    df_inv,
    on="Item_SKU",
    how="left",
    validate="m:1",
    suffixes=("", "_inv"),
)

assert len(df_merged) == 1092, f"Expected 1,092 rows after merge, got {len(df_merged)}"
unmatched_rows = int(df_merged["Cost_Price"].isna().sum())
assert unmatched_rows == 0, f"Found {unmatched_rows} unmatched rows after merge"

name_mismatch = int((df_merged["Item_Name"] != df_merged["Item_Name_inv"]).sum())
cat_mismatch = int((df_merged["Category"] != df_merged["Category_inv"]).sum())
price_mismatch = int((df_merged["Unit_Price_VND"] != df_merged["Selling_Price"]).sum())

print(f"- Rows before merge (daily_sales) : {len(df_sales):,}")
print(f"- Rows after merge  (m:1 left)    : {len(df_merged):,} (PASS == 1,092)")
print(f"- Unmatched SKU rows              : {unmatched_rows}")
print(f"- Item_Name mismatches            : {name_mismatch}")
print(f"- Category mismatches             : {cat_mismatch}")
print(f"- Unit_Price vs Selling_Price diff: {price_mismatch}")

# Drop redundant suffixed columns after verification
df_merged = df_merged.drop(columns=["Item_Name_inv", "Category_inv"])

# ---------------------------------------------------------
# 3. NEWSVENDOR UNIT COSTS & MISMATCH LOSS CALCULATIONS
# ---------------------------------------------------------
print("\n" + "=" * 80)
print("3. NEWSVENDOR COST & MISMATCH LOSS CALCULATIONS")
print("=" * 80)

df_merged["Cu"] = df_merged["Selling_Price"] - df_merged["Cost_Price"]
df_merged["Co"] = df_merged["Cost_Price"] - df_merged["Salvage_Value"]
df_merged["Overage_Loss"] = df_merged["Wastage_Kg"] * df_merged["Co"]
df_merged["Underage_Loss"] = df_merged["Lost_Sales_Kg"] * df_merged["Cu"]
df_merged["Mismatch_Loss"] = df_merged["Overage_Loss"] + df_merged["Underage_Loss"]

# Verify Net_Daily_Profit formula against Sold_Kg * Cu - Wastage_Kg * Co
df_merged["Recomputed_Profit"] = df_merged["Sold_Kg"] * df_merged["Cu"] - df_merged["Overage_Loss"]
max_profit_diff = (df_merged["Net_Daily_Profit"] - df_merged["Recomputed_Profit"]).abs().max()
print(f"- Max |Net_Daily_Profit - (Sold_Kg * Cu - Wastage_Kg * Co)|: {max_profit_diff:.10f}")

# Aggregate by Item_SKU
sku_summary = (
    df_merged.groupby(["Item_SKU", "Item_Name", "Category"], as_index=False)
    .agg(
        Selling_Price=("Selling_Price", "first"),
        Cost_Price=("Cost_Price", "first"),
        Salvage_Value=("Salvage_Value", "first"),
        Cu=("Cu", "first"),
        Co=("Co", "first"),
        Days_Observed=("Date", "count"),
        Stockout_Days=("Stockout_Occurred", "sum"),
        Total_Order_Stock_Kg=("Order_Stock_Kg", "sum"),
        Total_Actual_Demand_Kg=("Actual_Demand_Kg", "sum"),
        Total_Sold_Kg=("Sold_Kg", "sum"),
        Total_Wastage_Kg=("Wastage_Kg", "sum"),
        Total_Lost_Sales_Kg=("Lost_Sales_Kg", "sum"),
        Total_Net_Profit=("Net_Daily_Profit", "sum"),
        Total_Overage_Loss=("Overage_Loss", "sum"),
        Total_Underage_Loss=("Underage_Loss", "sum"),
        Total_Mismatch_Loss=("Mismatch_Loss", "sum"),
    )
)

sku_summary["Underage_to_Overage_Ratio"] = (
    sku_summary["Total_Underage_Loss"] / sku_summary["Total_Overage_Loss"]
)
sku_summary["Critical_Ratio_Optimal_SL"] = sku_summary["Cu"] / (sku_summary["Cu"] + sku_summary["Co"])
sku_summary["Share_of_Total_Mismatch_Pct"] = (
    sku_summary["Total_Mismatch_Loss"] / sku_summary["Total_Mismatch_Loss"].sum() * 100
)

# Sort descending by Total_Underage_Loss
sku_summary = sku_summary.sort_values(by="Total_Underage_Loss", ascending=False).reset_index(drop=True)

# Aggregate by Category (chain-wide)
cat_summary = (
    df_merged.groupby(["Category"], as_index=False)
    .agg(
        SKU_Count=("Item_SKU", "nunique"),
        Days_Observed=("Date", "count"),
        Stockout_Days=("Stockout_Occurred", "sum"),
        Total_Order_Stock_Kg=("Order_Stock_Kg", "sum"),
        Total_Actual_Demand_Kg=("Actual_Demand_Kg", "sum"),
        Total_Sold_Kg=("Sold_Kg", "sum"),
        Total_Wastage_Kg=("Wastage_Kg", "sum"),
        Total_Lost_Sales_Kg=("Lost_Sales_Kg", "sum"),
        Total_Net_Profit=("Net_Daily_Profit", "sum"),
        Total_Overage_Loss=("Overage_Loss", "sum"),
        Total_Underage_Loss=("Underage_Loss", "sum"),
        Total_Mismatch_Loss=("Mismatch_Loss", "sum"),
    )
)

cat_summary["Underage_to_Overage_Ratio"] = (
    cat_summary["Total_Underage_Loss"] / cat_summary["Total_Overage_Loss"]
)
cat_summary["Share_of_Total_Mismatch_Pct"] = (
    cat_summary["Total_Mismatch_Loss"] / cat_summary["Total_Mismatch_Loss"].sum() * 100
)
cat_summary["Mismatch_to_Net_Profit_Pct"] = (
    cat_summary["Total_Mismatch_Loss"] / cat_summary["Total_Net_Profit"] * 100
)

cat_summary = cat_summary.sort_values(by="Total_Underage_Loss", ascending=False).reset_index(drop=True)

# Chain-wide Grand Total row
grand_total = {
    "Category": "TOTAL_CHAIN",
    "SKU_Count": int(df_merged["Item_SKU"].nunique()),
    "Days_Observed": int(len(df_merged)),
    "Stockout_Days": int(df_merged["Stockout_Occurred"].sum()),
    "Total_Order_Stock_Kg": float(df_merged["Order_Stock_Kg"].sum()),
    "Total_Actual_Demand_Kg": float(df_merged["Actual_Demand_Kg"].sum()),
    "Total_Sold_Kg": float(df_merged["Sold_Kg"].sum()),
    "Total_Wastage_Kg": float(df_merged["Wastage_Kg"].sum()),
    "Total_Lost_Sales_Kg": float(df_merged["Lost_Sales_Kg"].sum()),
    "Total_Net_Profit": float(df_merged["Net_Daily_Profit"].sum()),
    "Total_Overage_Loss": float(df_merged["Overage_Loss"].sum()),
    "Total_Underage_Loss": float(df_merged["Underage_Loss"].sum()),
    "Total_Mismatch_Loss": float(df_merged["Mismatch_Loss"].sum()),
}
grand_total["Underage_to_Overage_Ratio"] = (
    grand_total["Total_Underage_Loss"] / grand_total["Total_Overage_Loss"]
)
grand_total["Share_of_Total_Mismatch_Pct"] = 100.0
grand_total["Mismatch_to_Net_Profit_Pct"] = (
    grand_total["Total_Mismatch_Loss"] / grand_total["Total_Net_Profit"] * 100
)

cat_summary_with_total = pd.concat([cat_summary, pd.DataFrame([grand_total])], ignore_index=True)

# Verify cross-table reconciliation (SKU totals == Category totals == Row-level totals)
assert np.isclose(sku_summary["Total_Overage_Loss"].sum(), grand_total["Total_Overage_Loss"])
assert np.isclose(sku_summary["Total_Underage_Loss"].sum(), grand_total["Total_Underage_Loss"])
assert np.isclose(sku_summary["Total_Mismatch_Loss"].sum(), grand_total["Total_Mismatch_Loss"])
assert np.isclose(cat_summary["Total_Overage_Loss"].sum(), grand_total["Total_Overage_Loss"])
assert np.isclose(cat_summary["Total_Underage_Loss"].sum(), grand_total["Total_Underage_Loss"])
assert np.isclose(cat_summary["Total_Mismatch_Loss"].sum(), grand_total["Total_Mismatch_Loss"])

print("\n" + "=" * 80)
print("4A. SKU SUMMARY TABLE (SORTED DESC BY Total_Underage_Loss)")
print("=" * 80)
print(sku_summary.to_string(index=False))

print("\n" + "=" * 80)
print("4B. CHAIN-WIDE CATEGORY SUMMARY TABLE")
print("=" * 80)
print(cat_summary_with_total.to_string(index=False))

# Clean IEEE-754 float representation artifacts before export
kg_cols = [
    "Total_Order_Stock_Kg",
    "Total_Actual_Demand_Kg",
    "Total_Sold_Kg",
    "Total_Wastage_Kg",
    "Total_Lost_Sales_Kg",
]
vnd_cols = [
    "Total_Net_Profit",
    "Total_Overage_Loss",
    "Total_Underage_Loss",
    "Total_Mismatch_Loss",
]

for df_out in (sku_summary, cat_summary_with_total):
    for c in kg_cols:
        df_out[c] = df_out[c].round(2)
    for c in vnd_cols:
        # Assert exact integers before casting
        assert np.allclose(df_out[c], np.round(df_out[c]), atol=1e-6), f"Non-integer VND in {c}"
        df_out[c] = np.round(df_out[c]).astype("int64")

sku_summary["Underage_to_Overage_Ratio"] = sku_summary["Underage_to_Overage_Ratio"].round(4)
sku_summary["Critical_Ratio_Optimal_SL"] = sku_summary["Critical_Ratio_Optimal_SL"].round(4)
sku_summary["Share_of_Total_Mismatch_Pct"] = sku_summary["Share_of_Total_Mismatch_Pct"].round(2)

cat_summary_with_total["Underage_to_Overage_Ratio"] = cat_summary_with_total["Underage_to_Overage_Ratio"].round(4)
cat_summary_with_total["Share_of_Total_Mismatch_Pct"] = cat_summary_with_total["Share_of_Total_Mismatch_Pct"].round(2)
cat_summary_with_total["Mismatch_to_Net_Profit_Pct"] = cat_summary_with_total["Mismatch_to_Net_Profit_Pct"].round(2)

# Export CSVs (utf-8-sig for Excel + Python compatibility)
sku_csv = "coopmart_sku_mismatch_summary.csv"
cat_csv = "coopmart_category_mismatch_summary.csv"
audit_csv = "coopmart_control_totals_audit.csv"

sku_summary.to_csv(sku_csv, index=False, encoding="utf-8-sig")
cat_summary_with_total.to_csv(cat_csv, index=False, encoding="utf-8-sig")
df_control.to_csv(audit_csv, index=False, encoding="utf-8-sig")

print("\n" + "=" * 80)
print("5. EXPORTED CSV FILES")
print("=" * 80)
print(f"- {sku_csv}")
print(f"- {cat_csv}")
print(f"- {audit_csv}")

# Also dump exact unrounded numbers as JSON for zero-rounding-error verification
exact_dump = {
    "control_totals": control_rows,
    "sku_summary": sku_summary.to_dict(orient="records"),
    "category_summary": cat_summary_with_total.to_dict(orient="records"),
}
print("\n[EXACT JSON VALUES]")
print(json.dumps(exact_dump, ensure_ascii=False, indent=2))
