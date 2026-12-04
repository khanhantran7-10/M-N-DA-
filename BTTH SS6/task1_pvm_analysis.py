"""
Task 1: Price - Volume - Mix (PVM) Revenue Variance Decomposition
Enterprise: TH True Milk (4 Core Product Lines)
Input: cleaned_thtruemilk_sales.csv
Unit: Revenue & PVM Effects in Million VND (triệu VNĐ); Price in VND/case; Volume in cases (thùng).
"""

import os
import pandas as pd
import numpy as np


def run_pvm_analysis(input_path: str) -> pd.DataFrame:
    df = pd.read_csv(input_path)

    # 1. Aggregate by 4 product lines (Category)
    cat = (
        df.groupby("Category", as_index=False)
        .agg(
            Q_Budget=("Prior_Volume", "sum"),
            Q_Actual=("Current_Volume", "sum"),
            Revenue_Budget=("Prior_Revenue", "sum"),
            Revenue_Actual=("Current_Revenue", "sum"),
            Delta_Revenue=("Revenue_Variance", "sum"),
        )
    )

    # Verify Delta_Revenue = Revenue_Actual - Revenue_Budget at category level
    assert np.allclose(
        cat["Delta_Revenue"], cat["Revenue_Actual"] - cat["Revenue_Budget"], atol=1e-6
    ), "Category Delta_Revenue mismatch!"

    # Effective weighted average price per case (Million VND / case)
    # Using P = Revenue / Volume ensures exact mathematical reconciliation
    # including the +1.68 / +1.309 control-total calibration plug on TH_REC_0001.
    cat["P_Budget_Mil"] = cat["Revenue_Budget"] / cat["Q_Budget"]
    cat["P_Actual_Mil"] = cat["Revenue_Actual"] / cat["Q_Actual"]
    cat["P_Budget_VND"] = cat["P_Budget_Mil"] * 1e6
    cat["P_Actual_VND"] = cat["P_Actual_Mil"] * 1e6

    # Portfolio totals
    Q_budget_total = cat["Q_Budget"].sum()
    Q_actual_total = cat["Q_Actual"].sum()
    rev_budget_total = cat["Revenue_Budget"].sum()
    rev_actual_total = cat["Revenue_Actual"].sum()
    delta_rev_total = cat["Delta_Revenue"].sum()
    P_budget_avg_mil = rev_budget_total / Q_budget_total

    # Volume shares (Mix weights)
    cat["Share_Budget"] = cat["Q_Budget"] / Q_budget_total
    cat["Share_Actual"] = cat["Q_Actual"] / Q_actual_total
    cat["Delta_Share_bps"] = (cat["Share_Actual"] - cat["Share_Budget"]) * 10000

    # 2. PVM Decomposition Formulas
    # Step A: Price Effect (PE) = (P_Actual - P_Budget) * Q_Actual
    cat["Price_Effect"] = (cat["P_Actual_Mil"] - cat["P_Budget_Mil"]) * cat["Q_Actual"]

    # Step B: Combined Quantity Effect = (Q_Actual - Q_Budget) * P_Budget
    # Algebraically: PE + (Q_Actual - Q_Budget)*P_Budget == Delta_Revenue
    # To avoid double-counting Mix, Combined Quantity Effect splits strictly into:
    #   - Pure Volume Effect (VE) = (Q_Actual_Total - Q_Budget_Total) * Share_Budget_i * P_Budget_i
    #   - Mix Effect (ME)         = (Share_Actual_i - Share_Budget_i) * Q_Actual_Total * P_Budget_i
    # Note: SUM(VE) = (Q_Actual_Total - Q_Budget_Total) * P_Budget_Avg
    #       SUM(ME) = Q_Actual_Total * SUM((Share_Actual_i - Share_Budget_i) * (P_Budget_i - P_Budget_Avg))
    cat["Combined_Qty_Effect"] = (cat["Q_Actual"] - cat["Q_Budget"]) * cat["P_Budget_Mil"]
    cat["Volume_Effect"] = (
        (Q_actual_total - Q_budget_total) * cat["Share_Budget"] * cat["P_Budget_Mil"]
    )
    cat["Mix_Effect"] = (
        (cat["Share_Actual"] - cat["Share_Budget"]) * Q_actual_total * cat["P_Budget_Mil"]
    )

    # Centered Mix Attribution (diagnostic reference: shows high-value vs low-value dilution)
    cat["Mix_Centered_Ref"] = (
        (cat["Share_Actual"] - cat["Share_Budget"])
        * Q_actual_total
        * (cat["P_Budget_Mil"] - P_budget_avg_mil)
    )

    # Row-level check: PE + VE + ME == Delta_Revenue
    cat["PVM_Sum"] = cat["Price_Effect"] + cat["Volume_Effect"] + cat["Mix_Effect"]
    cat["Check_Diff"] = cat["PVM_Sum"] - cat["Delta_Revenue"]

    # Contribution % to total revenue decline (-8,500.00 Mil VND)
    # Positive % means contributing to the decline (pulling revenue down).
    cat["Delta_Contrib_Pct"] = (cat["Delta_Revenue"] / delta_rev_total) * 100

    # Sort by absolute impact on revenue decline (most negative Delta_Revenue first)
    cat = cat.sort_values("Delta_Revenue", ascending=True).reset_index(drop=True)

    # 3. Sanity Checks (100% Exact Arithmetic Reconciliation)
    pe_total = cat["Price_Effect"].sum()
    ve_total = cat["Volume_Effect"].sum()
    me_total = cat["Mix_Effect"].sum()
    me_centered_total = cat["Mix_Centered_Ref"].sum()
    pvm_total = pe_total + ve_total + me_total
    combined_qty_total = cat["Combined_Qty_Effect"].sum()

    assert np.allclose(cat["VE_plus_ME"] if "VE_plus_ME" in cat else (cat["Volume_Effect"] + cat["Mix_Effect"]), cat["Combined_Qty_Effect"], atol=1e-9)
    assert np.allclose(cat["PVM_Sum"], cat["Delta_Revenue"], atol=1e-9), "Row-level PVM mismatch!"
    assert np.isclose(pvm_total, delta_rev_total, atol=1e-9), "Total PVM != Delta Revenue!"
    assert np.isclose(delta_rev_total, -8500.0, atol=1e-9), "Total Delta Revenue != -8,500.00!"
    assert np.isclose(me_total, me_centered_total, atol=1e-9), "Centered Mix total mismatch!"

    # 4. Also compute SKU-level PVM rollup to check intra-category mix (Sua tuoi tiet trung has 2 SKUs)
    sku = df.groupby(["Category", "Product_SKU"], as_index=False).agg(
        Q_Budget=("Prior_Volume", "sum"),
        Q_Actual=("Current_Volume", "sum"),
        Revenue_Budget=("Prior_Revenue", "sum"),
        Revenue_Actual=("Current_Revenue", "sum"),
        Delta_Revenue=("Revenue_Variance", "sum"),
    )
    sku["P0"] = sku["Revenue_Budget"] / sku["Q_Budget"]
    sku["P1"] = sku["Revenue_Actual"] / sku["Q_Actual"]
    sku["s0"] = sku["Q_Budget"] / Q_budget_total
    sku["s1"] = sku["Q_Actual"] / Q_actual_total
    sku["PE"] = (sku["P1"] - sku["P0"]) * sku["Q_Actual"]
    sku["VE"] = (Q_actual_total - Q_budget_total) * sku["s0"] * sku["P0"]
    sku["ME"] = (sku["s1"] - sku["s0"]) * Q_actual_total * sku["P0"]

    # 5. Print comprehensive console report
    print("=" * 105)
    print("TH TRUE MILK - PHÂN RÃ BIẾN ĐỘNG DOANH THU THEO MÔ HÌNH PRICE - VOLUME - MIX (PVM)")
    print("Đơn vị: Triệu VNĐ (Doanh thu & Hiệu ứng PVM) | VNĐ/thùng (Đơn giá) | Thùng (Sản lượng)")
    print("=" * 105)

    display_cols = [
        "Category",
        "Revenue_Budget",
        "Revenue_Actual",
        "Delta_Revenue",
        "Price_Effect",
        "Volume_Effect",
        "Mix_Effect",
        "Delta_Contrib_Pct",
    ]
    print(cat[display_cols].to_string(index=False, float_format=lambda x: f"{x:,.2f}"))

    print("-" * 105)
    print(f"TỔNG CỘNG (4 DÒNG SẢN PHẨM):")
    print(f"  Revenue_Budget        : {rev_budget_total:>12,.2f} triệu VNĐ")
    print(f"  Revenue_Actual        : {rev_actual_total:>12,.2f} triệu VNĐ")
    print(f"  Delta Revenue         : {delta_rev_total:>12,.2f} triệu VNĐ ({delta_rev_total/rev_budget_total*100:+.2f}%)")
    print(f"  ------------------------------------------------------------------")
    print(f"  Price Effect (PE)     : {pe_total:>12,.4f} triệu VNĐ  ({pe_total/delta_rev_total*100:>6.2f}% mức sụt giảm)")
    print(f"  Volume Effect (VE)    : {ve_total:>12,.4f} triệu VNĐ  ({ve_total/delta_rev_total*100:>6.2f}% mức sụt giảm)")
    print(f"  Mix Effect (ME)       : {me_total:>12,.4f} triệu VNĐ  ({me_total/delta_rev_total*100:>6.2f}% mức sụt giảm)")
    print(f"  Combined Qty (VE+ME)  : {combined_qty_total:>12,.4f} triệu VNĐ  ({combined_qty_total/delta_rev_total*100:>6.2f}% mức sụt giảm)")
    print(f"  ------------------------------------------------------------------")
    print(f"  SANITY CHECK (PE+VE+ME): {pvm_total:>11,.6f} triệu VNĐ")
    print(f"  SAI SỐ TUYỆT ĐỐI      : {abs(pvm_total - delta_rev_total):>11,.10f} triệu VNĐ  --> PASS (100% EXACT)")

    print("\n--- CHI TIẾT DỊCH CHUYỂN TỶ TRỌNG (MIX) & GIÁ BÁN BÌNH QUÂN ---")
    mix_cols = [
        "Category",
        "Q_Budget",
        "Q_Actual",
        "P_Budget_VND",
        "P_Actual_VND",
        "Share_Budget",
        "Share_Actual",
        "Delta_Share_bps",
        "Mix_Effect",
        "Mix_Centered_Ref",
    ]
    print(f"Giá bình quân kế hoạch toàn danh mục (P_Budget_Avg): {P_budget_avg_mil*1e6:,.2f} VNĐ/thùng")
    print(cat[mix_cols].to_string(index=False))

    print("\n--- ĐỐI CHIẾU PHÂN RÃ CẤP SKU (KIỂM TRA INTRA-CATEGORY MIX) ---")
    print(
        f"SKU-level Totals: PE = {sku['PE'].sum():,.4f} ({sku['PE'].sum()/delta_rev_total*100:.2f}%) | "
        f"VE = {sku['VE'].sum():,.4f} ({sku['VE'].sum()/delta_rev_total*100:.2f}%) | "
        f"ME = {sku['ME'].sum():,.4f} ({sku['ME'].sum()/delta_rev_total*100:.2f}%) | "
        f"Sum = {(sku['PE'].sum()+sku['VE'].sum()+sku['ME'].sum()):,.4f}"
    )
    print(
        f"Intra-category Mix trong 'Sua tuoi tiet trung' (TH_SKU_01 340k vs TH_SKU_05 250k): "
        f"{sku['ME'].sum() - me_total:,.4f} triệu VNĐ"
    )

    return cat


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    cleaned_csv = os.path.join(base_dir, "cleaned_thtruemilk_sales.csv")
    run_pvm_analysis(cleaned_csv)

