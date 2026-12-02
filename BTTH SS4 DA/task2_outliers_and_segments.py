import sys
from pathlib import Path

import numpy as np
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def map_time_slot(hour: int) -> str:
    if 6 <= hour < 11:
        return "Sáng (06:00-10:59)"
    if 11 <= hour < 14:
        return "Trưa (11:00-13:59)"
    if 14 <= hour < 18:
        return "Chiều (14:00-17:59)"
    return "Tối (18:00-23:59)"


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    orders_path = base_dir / "phuclong_pos_orders_cleaned.csv"
    menu_path = base_dir / "phuclong_menu_items.csv"
    outliers_out_path = base_dir / "phuclong_pos_outliers.csv"

    df = pd.read_csv(orders_path)
    menu = pd.read_csv(menu_path)

    # Merge menu metadata on SKU
    merged = df.merge(
        menu[["SKU", "Item_Name", "Category", "Base_Cost", "Selling_Price", "Margin_Pct"]],
        on="SKU",
        how="left",
    )
    merged["Time_Slot"] = merged["Hour_Of_Day"].astype(int).map(map_time_slot)
    merged["Price_Matches_Menu"] = merged["Unit_Price"] == merged["Selling_Price"]
    merged["Formula_Valid"] = (
        merged["Unit_Price"] * merged["Quantity"] - merged["Discount_Amount"]
    ) == merged["Net_Amount"]

    col = "Total_Amount" if "Total_Amount" in merged.columns else "Net_Amount"
    s = merged[col].astype(float)

    # 1. Tukey IQR Thresholds
    q1 = float(s.quantile(0.25))
    q2 = float(s.quantile(0.50))
    q3 = float(s.quantile(0.75))
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    print("=" * 90)
    print("1. TUKEY IQR THRESHOLDS ON Total_Amount")
    print("=" * 90)
    print(f"Total orders (n)     : {len(merged)}")
    print(f"Total revenue        : {s.sum():,.0f} VND")
    print(f"Q1 (P25)             : {q1:,.2f} VND")
    print(f"Q2 (Median / P50)    : {q2:,.2f} VND")
    print(f"Q3 (P75)             : {q3:,.2f} VND")
    print(f"IQR (Q3 - Q1)        : {iqr:,.2f} VND")
    print(f"Lower Bound (Q1-1.5*IQR) : {lower_bound:,.2f} VND (Min observed = {s.min():,.0f} VND)")
    print(f"Upper Bound (Q3+1.5*IQR) : {upper_bound:,.2f} VND (Max observed = {s.max():,.0f} VND)")

    # 2. Extract Outliers (> Upper Bound, and check < Lower Bound)
    lower_outliers = merged[merged[col] < lower_bound].copy()
    upper_outliers = merged[merged[col] > upper_bound].sort_values(
        by=[col, "Order_Code"], ascending=[False, True]
    ).copy()

    print("\n" + "=" * 90)
    print("2. OUTLIER DETECTION SUMMARY")
    print("=" * 90)
    print(f"Lower-tail outliers (< {lower_bound:,.0f} VND) : {len(lower_outliers)}")
    print(
        f"Upper-tail outliers (> {upper_bound:,.0f} VND) : {len(upper_outliers)} "
        f"({len(upper_outliers) / len(merged) * 100:.2f}% of orders)"
    )
    print(
        f"Upper outliers total revenue : {upper_outliers[col].sum():,.0f} VND "
        f"({upper_outliers[col].sum() / s.sum() * 100:.2f}% of total revenue)"
    )
    print(
        f"Data integrity on outliers   : Price_Matches_Menu = {int(upper_outliers['Price_Matches_Menu'].sum())}/{len(upper_outliers)}, "
        f"Formula_Valid = {int(upper_outliers['Formula_Valid'].sum())}/{len(upper_outliers)}"
    )

    # Note: Customer_Group does not exist in dataset; provide Order_Channel + Store_Format proxy
    has_cust_group = "Customer_Group" in merged.columns
    print(f"Has Customer_Group column    : {has_cust_group} (using Order_Channel & Store_Format as proxy)")

    outlier_cols = [
        "Order_Code",
        "Store_Code",
        "Store_Format",
        "Order_Channel",
        "Order_Date",
        "Hour_Of_Day",
        "Time_Slot",
        "SKU",
        "Item_Name",
        "Category",
        "Quantity",
        "Unit_Price",
        "Discount_Amount",
        "Total_Amount",
        "Payment_Type",
    ]
    outliers_export = upper_outliers[outlier_cols].reset_index(drop=True)
    outliers_export.to_csv(outliers_out_path, index=False, encoding="utf-8-sig")

    print("\nFull Upper Outliers List:")
    with pd.option_context("display.max_rows", None, "display.max_columns", None, "display.width", 180):
        print(outliers_export.to_string(index=False))

    print("\nOutlier Breakdown by Channel, Format, Time_Slot, Quantity, Discount:")
    print("- By Order_Channel:\n", upper_outliers["Order_Channel"].value_counts().to_string())
    print("- By Store_Format:\n", upper_outliers["Store_Format"].value_counts().to_string())
    print("- By Time_Slot:\n", upper_outliers["Time_Slot"].value_counts().to_string())
    print("- By Quantity:\n", upper_outliers["Quantity"].value_counts().sort_index().to_string())
    print("- By Discount_Amount:\n", upper_outliers["Discount_Amount"].value_counts().sort_index().to_string())
    print("- By Category:\n", upper_outliers["Category"].value_counts().to_string())
    print(
        f"- Discount penetration: {(upper_outliers['Discount_Amount'] > 0).sum()}/{len(upper_outliers)} "
        f"({(upper_outliers['Discount_Amount'] > 0).mean() * 100:.2f}%) vs overall "
        f"{(merged['Discount_Amount'] > 0).sum()}/{len(merged)} ({(merged['Discount_Amount'] > 0).mean() * 100:.2f}%)"
    )

    # 3. Order Size Segmentation (< Q1, Q1..Q3, > Q3)
    conditions = [
        merged[col] < q1,
        (merged[col] >= q1) & (merged[col] <= q3),
        merged[col] > q3,
    ]
    labels = [
        f"Đơn nhỏ (< {q1:,.0f} VNĐ)",
        f"Đơn trung bình ({q1:,.0f} - {q3:,.0f} VNĐ)",
        f"Đơn lớn (> {q3:,.0f} VNĐ)",
    ]
    merged["Order_Size_Segment"] = np.select(conditions, labels, default="Unknown")

    seg_order = labels
    seg_df = (
        merged.groupby("Order_Size_Segment")
        .agg(
            order_count=("Order_Code", "count"),
            total_revenue=(col, "sum"),
            avg_aov=(col, "mean"),
            median_aov=(col, "median"),
            avg_qty=("Quantity", "mean"),
            total_qty=("Quantity", "sum"),
            discounted_orders=("Discount_Amount", lambda x: int((x > 0).sum())),
            total_discount=("Discount_Amount", "sum"),
        )
        .reindex(seg_order)
    )
    seg_df["order_share_pct"] = seg_df["order_count"] / len(merged) * 100
    seg_df["revenue_share_pct"] = seg_df["total_revenue"] / s.sum() * 100
    seg_df["discount_rate_orders_pct"] = seg_df["discounted_orders"] / seg_df["order_count"] * 100

    print("\n" + "=" * 90)
    print("3. ORDER SIZE SEGMENTATION (< Q1 | Q1 to Q3 | > Q3)")
    print("=" * 90)
    with pd.option_context("display.max_columns", None, "display.width", 180):
        print(seg_df.round(2).to_string())

    print(
        f"\nVerification sums -> Orders: {int(seg_df['order_count'].sum())} ({seg_df['order_share_pct'].sum():.2f}%), "
        f"Revenue: {seg_df['total_revenue'].sum():,.0f} VND ({seg_df['revenue_share_pct'].sum():.2f}%)"
    )

    # Also inspect the small-order segment composition for richer business context
    small_cats = merged.loc[merged[col] < q1, "Category"].value_counts()
    print("\nSmall orders (< Q1) breakdown by Category:")
    print(small_cats.to_string())

    print("\n" + "=" * 90)
    print(f"SAVED OUTLIERS CSV: {outliers_out_path} ({len(outliers_export)} rows)")
    print("=" * 90)


if __name__ == "__main__":
    main()

