"""
Task 2: Multi-Dimensional Drill-Down Analysis (Region x Sales Channel)
Enterprise: TH True Milk
Input: cleaned_thtruemilk_sales.csv
Outputs:
  - task2_drilldown_matrix.csv (2D Pivot Matrix of Revenue Variance in Billion VND with Totals)
"""

import os
import pandas as pd
import numpy as np


def run_drilldown_analysis(input_path: str, pivot_out_path: str):
    df = pd.read_csv(input_path)

    # Convert million VND -> billion VND for reporting (1 Billion VND = 1,000 Million VND)
    df["Budget_Bil"] = df["Prior_Revenue"] / 1000.0
    df["Actual_Bil"] = df["Current_Revenue"] / 1000.0
    df["Delta_Bil"] = df["Revenue_Variance"] / 1000.0

    total_budget_bil = df["Budget_Bil"].sum()
    total_actual_bil = df["Actual_Bil"].sum()
    total_delta_bil = df["Delta_Bil"].sum()

    # ------------------------------------------------------------------
    # 1. Summary by Region
    # ------------------------------------------------------------------
    region_df = (
        df.groupby("Region", as_index=False)
        .agg(
            Revenue_Budget_Bil=("Budget_Bil", "sum"),
            Revenue_Actual_Bil=("Actual_Bil", "sum"),
            Delta_Revenue_Bil=("Delta_Bil", "sum"),
            Q_Budget=("Prior_Volume", "sum"),
            Q_Actual=("Current_Volume", "sum"),
            OOS_Mean_Pct=("OOS_Rate_Pct", "mean"),
            Promo_Mil=("Promo_Spend_Mil", "sum"),
        )
    )
    region_df["Target_Achieved_Pct"] = (
        region_df["Revenue_Actual_Bil"] / region_df["Revenue_Budget_Bil"] * 100
    )
    region_df["Variance_Pct"] = (
        region_df["Delta_Revenue_Bil"] / region_df["Revenue_Budget_Bil"] * 100
    )
    region_df["Deficit_Share_Pct"] = (
        region_df["Delta_Revenue_Bil"] / total_delta_bil * 100
    )
    region_df["Volume_Var_Pct"] = (
        (region_df["Q_Actual"] - region_df["Q_Budget"]) / region_df["Q_Budget"] * 100
    )
    region_df = region_df.sort_values("Delta_Revenue_Bil", ascending=True).reset_index(
        drop=True
    )

    # Identify worst Region by absolute drop and by % drop
    worst_abs_region = region_df.loc[region_df["Delta_Revenue_Bil"].idxmin()]
    worst_pct_region = region_df.loc[region_df["Variance_Pct"].idxmin()]

    # ------------------------------------------------------------------
    # 2. Summary by Sales Channel
    # ------------------------------------------------------------------
    channel_df = (
        df.groupby("Sales_Channel", as_index=False)
        .agg(
            Revenue_Budget_Bil=("Budget_Bil", "sum"),
            Revenue_Actual_Bil=("Actual_Bil", "sum"),
            Delta_Revenue_Bil=("Delta_Bil", "sum"),
            Q_Budget=("Prior_Volume", "sum"),
            Q_Actual=("Current_Volume", "sum"),
            OOS_Mean_Pct=("OOS_Rate_Pct", "mean"),
            Promo_Mil=("Promo_Spend_Mil", "sum"),
            GP_Var_Mil=("GP_Variance", "sum"),
        )
    )
    channel_df["Target_Achieved_Pct"] = (
        channel_df["Revenue_Actual_Bil"] / channel_df["Revenue_Budget_Bil"] * 100
    )
    channel_df["Variance_Pct"] = (
        channel_df["Delta_Revenue_Bil"] / channel_df["Revenue_Budget_Bil"] * 100
    )
    channel_df["Deficit_Share_Pct"] = (
        channel_df["Delta_Revenue_Bil"] / total_delta_bil * 100
    )
    channel_df["Volume_Var_Pct"] = (
        (channel_df["Q_Actual"] - channel_df["Q_Budget"])
        / channel_df["Q_Budget"]
        * 100
    )
    channel_df["Promo_Pct_of_Actual"] = (
        channel_df["Promo_Mil"] / (channel_df["Revenue_Actual_Bil"] * 1000.0) * 100
    )
    channel_df = channel_df.sort_values(
        "Delta_Revenue_Bil", ascending=True
    ).reset_index(drop=True)

    # ------------------------------------------------------------------
    # 3. 2D Pivot Matrix: Region x Sales Channel (Delta Revenue in Bil VND)
    # ------------------------------------------------------------------
    region_order = ["Mien Bac", "Mien Trung", "Mien Nam", "Tay Nguyen"]
    channel_order = ["General Trade (GT)", "Modern Trade (MT)", "TH True Mart"]

    pivot_bil = pd.pivot_table(
        df,
        values="Delta_Bil",
        index="Region",
        columns="Sales_Channel",
        aggfunc="sum",
        margins=True,
        margins_name="Total",
    )
    pivot_bil = pivot_bil.reindex(
        index=region_order + ["Total"], columns=channel_order + ["Total"]
    )

    # Also compute % Target Achieved Pivot for diagnostic context
    pivot_budget = pd.pivot_table(
        df,
        values="Budget_Bil",
        index="Region",
        columns="Sales_Channel",
        aggfunc="sum",
        margins=True,
        margins_name="Total",
    ).reindex(index=region_order + ["Total"], columns=channel_order + ["Total"])
    pivot_actual = pd.pivot_table(
        df,
        values="Actual_Bil",
        index="Region",
        columns="Sales_Channel",
        aggfunc="sum",
        margins=True,
        margins_name="Total",
    ).reindex(index=region_order + ["Total"], columns=channel_order + ["Total"])
    pivot_ach_pct = (pivot_actual / pivot_budget) * 100.0

    # Sanity checks
    assert np.isclose(region_df["Delta_Revenue_Bil"].sum(), -8.5, atol=1e-9)
    assert np.isclose(channel_df["Delta_Revenue_Bil"].sum(), -8.5, atol=1e-9)
    assert np.isclose(pivot_bil.loc["Total", "Total"], -8.5, atol=1e-9)

    # Export Pivot Matrix to CSV (rounded to 6 decimals for precision, in Billion VND)
    pivot_export = pivot_bil.round(6)
    pivot_export.to_csv(pivot_out_path, encoding="utf-8-sig")

    # ------------------------------------------------------------------
    # 4. All 12 Intersection Nodes & Top 3 Worst Nodes
    # ------------------------------------------------------------------
    nodes = (
        df.groupby(["Region", "Sales_Channel"], as_index=False)
        .agg(
            Revenue_Budget_Bil=("Budget_Bil", "sum"),
            Revenue_Actual_Bil=("Actual_Bil", "sum"),
            Delta_Revenue_Bil=("Delta_Bil", "sum"),
            Q_Budget=("Prior_Volume", "sum"),
            Q_Actual=("Current_Volume", "sum"),
            OOS_Mean_Pct=("OOS_Rate_Pct", "mean"),
            Promo_Mil=("Promo_Spend_Mil", "sum"),
            Dominant_Flag=(
                "Diagnostic_Flag",
                lambda s: ", ".join(
                    f"{k}({v})" for k, v in s.value_counts().items()
                ),
            ),
        )
    )
    nodes["Target_Achieved_Pct"] = (
        nodes["Revenue_Actual_Bil"] / nodes["Revenue_Budget_Bil"] * 100
    )
    nodes["Variance_Pct"] = (
        nodes["Delta_Revenue_Bil"] / nodes["Revenue_Budget_Bil"] * 100
    )
    nodes["Deficit_Share_Pct"] = (
        nodes["Delta_Revenue_Bil"] / total_delta_bil * 100
    )
    nodes["Volume_Var_Pct"] = (
        (nodes["Q_Actual"] - nodes["Q_Budget"]) / nodes["Q_Budget"] * 100
    )
    nodes = nodes.sort_values("Delta_Revenue_Bil", ascending=True).reset_index(
        drop=True
    )
    top3_nodes = nodes.head(3)

    # ------------------------------------------------------------------
    # 5. Console Output
    # ------------------------------------------------------------------
    print("=" * 110)
    print("1. PHÂN TÍCH THEO VÙNG ĐỊA LÝ (Đơn vị: Tỷ VNĐ)")
    print("=" * 110)
    print(
        region_df[
            [
                "Region",
                "Revenue_Budget_Bil",
                "Revenue_Actual_Bil",
                "Delta_Revenue_Bil",
                "Target_Achieved_Pct",
                "Variance_Pct",
                "Deficit_Share_Pct",
                "Volume_Var_Pct",
                "OOS_Mean_Pct",
            ]
        ].to_string(index=False, float_format=lambda x: f"{x:,.4f}")
    )
    print(
        f"\n  -> Vùng giảm TUYỆT ĐỐI lớn nhất: {worst_abs_region['Region']} "
        f"({worst_abs_region['Delta_Revenue_Bil']:,.4f} tỷ VNĐ | chiếm {worst_abs_region['Deficit_Share_Pct']:.2f}% tổng thâm hụt)"
    )
    print(
        f"  -> Vùng giảm TỶ LỆ % sâu nhất  : {worst_pct_region['Region']} "
        f"({worst_pct_region['Variance_Pct']:+.2f}% | Target Achieved: {worst_pct_region['Target_Achieved_Pct']:.2f}%)"
    )

    print("\n" + "=" * 110)
    print("2. PHÂN TÍCH THEO KÊNH PHÂN PHỐI (Đơn vị: Tỷ VNĐ)")
    print("=" * 110)
    print(
        channel_df[
            [
                "Sales_Channel",
                "Revenue_Budget_Bil",
                "Revenue_Actual_Bil",
                "Delta_Revenue_Bil",
                "Target_Achieved_Pct",
                "Variance_Pct",
                "Deficit_Share_Pct",
                "Volume_Var_Pct",
                "OOS_Mean_Pct",
                "Promo_Pct_of_Actual",
            ]
        ].to_string(index=False, float_format=lambda x: f"{x:,.4f}")
    )

    print("\n" + "=" * 110)
    print("3. MA TRẬN PIVOT 2 CHIỀU: VÙNG MIỀN x KÊNH PHÂN PHỐI - THÂM HỤT DOANH THU (Tỷ VNĐ)")
    print("=" * 110)
    print(pivot_bil.to_string(float_format=lambda x: f"{x:,.4f}"))

    print("\n--- MA TRẬN TỶ LỆ HOÀN THÀNH MỤC TIÊU (% Target Achieved) ---")
    print(pivot_ach_pct.to_string(float_format=lambda x: f"{x:,.2f}%"))

    print("\n" + "=" * 110)
    print("4. XẾP HẠNG TOÀN BỘ 12 ĐIỂM GIAO THOA (REGION x CHANNEL) & TOP 3 THÂM HỤT NẶNG NHẤT")
    print("=" * 110)
    print(
        nodes[
            [
                "Region",
                "Sales_Channel",
                "Revenue_Budget_Bil",
                "Revenue_Actual_Bil",
                "Delta_Revenue_Bil",
                "Target_Achieved_Pct",
                "Variance_Pct",
                "Deficit_Share_Pct",
                "Volume_Var_Pct",
                "OOS_Mean_Pct",
                "Dominant_Flag",
            ]
        ].to_string(index=False, float_format=lambda x: f"{x:,.4f}")
    )
    print(
        f"\nTop 3 Intersection Nodes chiếm tổng cộng: "
        f"{top3_nodes['Delta_Revenue_Bil'].sum():,.4f} tỷ VNĐ "
        f"({top3_nodes['Deficit_Share_Pct'].sum():.2f}% tổng thâm hụt toàn công ty)"
    )

    print(f"\nExported Pivot Matrix CSV -> {pivot_out_path} ({os.path.getsize(pivot_out_path)} bytes)")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    cleaned_csv = os.path.join(base_dir, "cleaned_thtruemilk_sales.csv")
    pivot_csv = os.path.join(base_dir, "task2_drilldown_matrix.csv")
    run_drilldown_analysis(cleaned_csv, pivot_csv)

