"""
Task 3: Out-of-Stock (OOS) Lost Sales Quantification & Executive Revenue Waterfall Chart
Enterprise: TH True Milk
Inputs:
  - cleaned_thtruemilk_sales.csv
  - thtruemilk_product_master.csv
Outputs:
  - task3_oos_lost_sales.csv
  - task3_revenue_waterfall.png
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


def run_oos_and_waterfall(base_dir: str):
    sales_path = os.path.join(base_dir, "cleaned_thtruemilk_sales.csv")
    master_path = os.path.join(base_dir, "thtruemilk_product_master.csv")
    oos_out_path = os.path.join(base_dir, "task3_oos_lost_sales.csv")
    chart_out_path = os.path.join(base_dir, "task3_revenue_waterfall.png")

    df_sales = pd.read_csv(sales_path)
    df_master = pd.read_csv(master_path)

    # ------------------------------------------------------------------
    # 1. Join Sales with Product Master (OOS_Rate & Shelf_Life_Months)
    # ------------------------------------------------------------------
    df = df_sales.merge(
        df_master[["SKU", "OOS_Rate", "Shelf_Life_Months", "Std_Cost"]],
        left_on="Product_SKU",
        right_on="SKU",
        how="left",
    )
    assert df["OOS_Rate"].isnull().sum() == 0, "Unmatched SKU in OOS join!"

    # Convert percentage points -> decimal proportion
    oos_master_dec = df["OOS_Rate"] / 100.0
    oos_actual_dec = df["OOS_Rate_Pct"] / 100.0

    # Lost_Sales = Revenue_Actual * (OOS_Rate / (1 - OOS_Rate))
    # Computed using Master OOS_Rate (primary requirement) AND Actual OOS_Rate_Pct (diagnostic reference)
    df["Lost_Sales_Master_Mil"] = df["Current_Revenue"] * (
        oos_master_dec / (1.0 - oos_master_dec)
    )
    df["Lost_Sales_Actual_Mil"] = df["Current_Revenue"] * (
        oos_actual_dec / (1.0 - oos_actual_dec)
    )
    df["OOS_Alert_GT8Pct"] = np.where(df["OOS_Rate"] > 8.0, "ALERT (>8%)", "NORMAL (<=8%)")

    # ------------------------------------------------------------------
    # 2. Export Detailed OOS Quantification Table (Category x Region x Channel)
    # ------------------------------------------------------------------
    oos_table = (
        df.groupby(["Category", "Region", "Sales_Channel"], as_index=False)
        .agg(
            Master_OOS_Rate_Pct=("OOS_Rate", "mean"),
            Actual_OOS_Rate_Pct=("OOS_Rate_Pct", "mean"),
            Shelf_Life_Months=("Shelf_Life_Months", "mean"),
            Revenue_Budget_Mil=("Prior_Revenue", "sum"),
            Revenue_Actual_Mil=("Current_Revenue", "sum"),
            Delta_Revenue_Mil=("Revenue_Variance", "sum"),
            Lost_Sales_Master_Mil=("Lost_Sales_Master_Mil", "sum"),
            Lost_Sales_Actual_Mil=("Lost_Sales_Actual_Mil", "sum"),
        )
    )
    oos_table["OOS_Alert_Flag"] = np.where(
        oos_table["Master_OOS_Rate_Pct"] > 8.0,
        "CRITICAL_MASTER_OOS (>8%)",
        np.where(
            oos_table["Actual_OOS_Rate_Pct"] > 8.0,
            "LOCAL_ACTUAL_OOS (>8%)",
            "NORMAL (<=8%)",
        ),
    )
    oos_table["Lost_Sales_Master_Bil"] = oos_table["Lost_Sales_Master_Mil"] / 1000.0
    oos_table["Lost_Sales_Actual_Bil"] = oos_table["Lost_Sales_Actual_Mil"] / 1000.0
    oos_table["OOS_Share_of_Deficit_Pct"] = (
        oos_table["Lost_Sales_Master_Mil"] / oos_table["Delta_Revenue_Mil"].abs() * 100.0
    )

    oos_table = oos_table.sort_values(
        ["Master_OOS_Rate_Pct", "Actual_OOS_Rate_Pct", "Lost_Sales_Master_Mil"],
        ascending=[False, False, False],
    ).reset_index(drop=True)

    oos_table.round(4).to_csv(oos_out_path, index=False, encoding="utf-8-sig")

    # ------------------------------------------------------------------
    # 3. Recompute Exact PVM Components from Task 1 for Waterfall Integration
    # ------------------------------------------------------------------
    cat = df.groupby("Category", as_index=False).agg(
        Q0=("Prior_Volume", "sum"),
        Q1=("Current_Volume", "sum"),
        R0=("Prior_Revenue", "sum"),
        R1=("Current_Revenue", "sum"),
        Delta_R=("Revenue_Variance", "sum"),
        Lost_Master=("Lost_Sales_Master_Mil", "sum"),
        Lost_Actual=("Lost_Sales_Actual_Mil", "sum"),
        Master_OOS=("OOS_Rate", "mean"),
        Actual_OOS=("OOS_Rate_Pct", "mean"),
    )
    Q0_tot = cat["Q0"].sum()
    Q1_tot = cat["Q1"].sum()
    R0_tot = cat["R0"].sum()  # 100,000.00 Mil VND = 100.00 Bil VND
    R1_tot = cat["R1"].sum()  #  91,500.00 Mil VND =  91.50 Bil VND
    Delta_tot = cat["Delta_R"].sum()  # -8,500.00 Mil VND = -8.50 Bil VND

    cat["P0"] = cat["R0"] / cat["Q0"]
    cat["P1"] = cat["R1"] / cat["Q1"]
    cat["s0"] = cat["Q0"] / Q0_tot
    cat["s1"] = cat["Q1"] / Q1_tot
    cat["PE"] = (cat["P1"] - cat["P0"]) * cat["Q1"]
    cat["VE"] = (Q1_tot - Q0_tot) * cat["s0"] * cat["P0"]
    cat["ME"] = (cat["s1"] - cat["s0"]) * Q1_tot * cat["P0"]

    pe_bil = cat["PE"].sum() / 1000.0             # -1.382940 Bil VND
    ve_bil = cat["VE"].sum() / 1000.0             # -7.089089 Bil VND
    me_bil = cat["ME"].sum() / 1000.0             # -0.027972 Bil VND
    oos_lost_bil = -cat["Lost_Master"].sum() / 1000.0  # -6.687099 Bil VND
    non_oos_vol_bil = ve_bil - oos_lost_bil       # -0.401990 Bil VND
    oos_actual_lost_bil = -cat["Lost_Actual"].sum() / 1000.0  # -7.009441 Bil VND

    # Exact bridge check
    budget_bil = R0_tot / 1000.0
    actual_bil = R1_tot / 1000.0
    bridge_end = budget_bil + oos_lost_bil + non_oos_vol_bil + pe_bil + me_bil
    assert np.isclose(bridge_end, actual_bil, atol=1e-9), "Waterfall bridge mismatch!"

    # ------------------------------------------------------------------
    # 4. Print Diagnostic Summary
    # ------------------------------------------------------------------
    print("=== 1. CẢNH BÁO OOS_Rate > 8% TRONG PRODUCT MASTER ===")
    alert_master_skus = df_master[df_master["OOS_Rate"] > 8.0]
    print(alert_master_skus[["SKU", "Product_Name", "Category", "OOS_Rate", "Shelf_Life_Months"]].to_string(index=False))

    print("\n=== 2. TỔNG HỢP OOS LOST SALES THEO DÒNG SẢN PHẨM (Triệu VNĐ) ===")
    cat["Lost_Share_Pct"] = cat["Lost_Master"] / cat["Lost_Master"].sum() * 100
    print(
        cat[["Category", "Master_OOS", "Actual_OOS", "R1", "Delta_R", "VE", "Lost_Master", "Lost_Actual", "Lost_Share_Pct"]]
        .sort_values("Lost_Master", ascending=False)
        .to_string(index=False, float_format=lambda x: f"{x:,.2f}")
    )

    print("\n=== 3. KIỂM CHỨNG GIẢ THUYẾT: OOS LOST SALES vs VOLUME EFFECT ===")
    print(f"  Tổng Pure Volume Effect (Task 1)          : {ve_bil:,.4f} tỷ VNĐ ({ve_bil*1000:,.2f} trđ)")
    print(f"  Tổng OOS Lost Sales (Master OOS_Rate)     : {oos_lost_bil:,.4f} tỷ VNĐ ({oos_lost_bil*1000:,.2f} trđ) -> chiếm {abs(oos_lost_bil/ve_bil)*100:.2f}% Volume Effect")
    print(f"  Phần Non-OOS Volume (Cạnh tranh & Cầu)    : {non_oos_vol_bil:,.4f} tỷ VNĐ ({non_oos_vol_bil*1000:,.2f} trđ) -> chiếm {abs(non_oos_vol_bil/ve_bil)*100:.2f}% Volume Effect")
    print(f"  Đối chiếu OOS Lost Sales (Actual OOS_Pct) : {oos_actual_lost_bil:,.4f} tỷ VNĐ ({oos_actual_lost_bil*1000:,.2f} trđ) -> chiếm {abs(oos_actual_lost_bil/ve_bil)*100:.2f}% Volume Effect")

    # Spotlight: Sua tuoi thanh trung x Mien Nam x MT
    spot = oos_table[
        (oos_table["Category"] == "Sua tuoi thanh trung")
        & (oos_table["Region"] == "Mien Nam")
        & (oos_table["Sales_Channel"] == "Modern Trade (MT)")
    ].iloc[0]
    print("\n=== 4. ĐIỂM NÓNG: SỮA TƯƠI THANH TRÙNG × MIỀN NAM × MODERN TRADE (MT) ===")
    print(
        f"  Budget: {spot['Revenue_Budget_Mil']:,.2f} trđ | Actual: {spot['Revenue_Actual_Mil']:,.2f} trđ | "
        f"Delta: {spot['Delta_Revenue_Mil']:,.2f} trđ ({spot['Delta_Revenue_Mil']/spot['Revenue_Budget_Mil']*100:.2f}%)"
    )
    print(
        f"  Master OOS_Rate: {spot['Master_OOS_Rate_Pct']:.2f}% -> Lost_Sales: {spot['Lost_Sales_Master_Mil']:,.2f} trđ | "
        f"Actual OOS_Rate_Pct: {spot['Actual_OOS_Rate_Pct']:.2f}% -> Lost_Sales: {spot['Lost_Sales_Actual_Mil']:,.2f} trđ"
    )

    # ------------------------------------------------------------------
    # 5. Executive Revenue Waterfall Chart (Matplotlib)
    # ------------------------------------------------------------------
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    labels = [
        "Doanh thu\nKế hoạch\n(Budget)",
        "Thiệt hại Đứt hàng\nOOS Lost Sales\n(Master OOS)",
        "Sụt sản lượng\nCạnh tranh / Cầu\n(Non-OOS Vol)",
        "Hiệu ứng\nGiá bán\n(Price Effect)",
        "Hiệu ứng\nCơ cấu SP\n(Mix Effect)",
        "Doanh thu\nThực tế\n(Actual)",
    ]

    values = [budget_bil, oos_lost_bil, non_oos_vol_bil, pe_bil, me_bil, actual_bil]
    total_drop = abs(Delta_tot / 1000.0)  # 8.50 Bil VND

    # Running cumulative tops/bottoms for waterfall bars
    bottoms = [0.0]
    heights = [budget_bil]
    running = budget_bil
    for v in values[1:-1]:
        new_running = running + v
        bottoms.append(new_running)
        heights.append(abs(v))
        running = new_running
    bottoms.append(0.0)
    heights.append(actual_bil)

    # Colors: Executive palette
    colors = [
        "#1B365D",  # Deep Navy - Budget
        "#C0392B",  # Crimson Red - OOS Lost Sales (primary villain)
        "#E67E22",  # Burnt Orange - Non-OOS Volume
        "#D4AC0D",  # Amber Gold - Price Effect
        "#7D3C98",  # Muted Purple - Mix Effect
        "#0072BC",  # TH True Milk Signature Blue - Actual
    ]

    fig, ax = plt.subplots(figsize=(13.5, 7.6), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FAFBFC")

    x = np.arange(len(labels))
    bar_width = 0.56

    bars = ax.bar(
        x,
        heights,
        bottom=bottoms,
        width=bar_width,
        color=colors,
        edgecolor="#2C3E50",
        linewidth=0.7,
        zorder=3,
    )

    # Connector lines between bars
    running_levels = [budget_bil]
    cur = budget_bil
    for v in values[1:-1]:
        cur += v
        running_levels.append(cur)

    for i in range(len(labels) - 1):
        lvl = running_levels[i]
        ax.plot(
            [x[i] + bar_width / 2.0, x[i + 1] - bar_width / 2.0],
            [lvl, lvl],
            color="#7F8C8D",
            linestyle="--",
            linewidth=1.0,
            zorder=2,
        )

    # Zoomed y-axis to make every waterfall step unmistakably legible for executives
    # Show clear y-axis break indicator at bottom
    y_min = 86.0
    y_max = 104.2
    ax.set_ylim(y_min, y_max)

    # Value & % contribution annotations
    for i, (b, h, v) in enumerate(zip(bottoms, heights, values)):
        if i == 0:
            ax.text(
                x[i],
                budget_bil + 0.45,
                f"{budget_bil:.2f} tỷ VNĐ\n(100.0%)",
                ha="center",
                va="bottom",
                fontsize=11,
                fontweight="bold",
                color="#1B365D",
            )
        elif i == len(labels) - 1:
            ax.text(
                x[i],
                actual_bil + 0.45,
                f"{actual_bil:.2f} tỷ VNĐ\n(91.5% KH | -8.50 tỷ)",
                ha="center",
                va="bottom",
                fontsize=11,
                fontweight="bold",
                color="#0072BC",
            )
        else:
            pct_of_drop = abs(v) / total_drop * 100.0
            top_y = b + h
            # Place label cleanly above the bar (for small bars) or nicely above top_y
            offset = 0.32 if h >= 1.0 else 0.40
            ax.text(
                x[i],
                top_y + offset,
                f"{v:+.2f} tỷ\n({pct_of_drop:.1f}%)",
                ha="center",
                va="bottom",
                fontsize=10.5,
                fontweight="bold",
                color=colors[i],
                bbox=dict(
                    boxstyle="round,pad=0.22",
                    facecolor="#FFFFFF",
                    edgecolor=colors[i],
                    alpha=0.92,
                    linewidth=0.8,
                ),
            )

    # Bracket highlighting Combined Pure Volume Effect (-7.09 tỷ = 83.4%)
    bracket_y = 102.0
    ax.plot(
        [x[1] - 0.22, x[1] - 0.22, x[2] + 0.22, x[2] + 0.22],
        [bracket_y - 0.4, bracket_y, bracket_y, bracket_y - 0.4],
        color="#922B21",
        linewidth=1.6,
        zorder=4,
    )
    ax.text(
        (x[1] + x[2]) / 2.0,
        bracket_y + 0.30,
        f"Pure Volume Effect = {ve_bil:.2f} tỷ VNĐ (83.4% sụt giảm)\n"
        f"Trong đó OOS giải thích 94.3% cú rơi sản lượng",
        ha="center",
        va="bottom",
        fontsize=9.8,
        fontweight="bold",
        color="#922B21",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FDEDEC", edgecolor="#C0392B", linewidth=0.9),
    )

    # Executive callout box in the open whitespace beneath middle bars (no overlap with Budget/Actual bars)
    callout_text = (
        "ĐIỂM NÓNG CẦN HÀNH ĐỘNG NGAY:\n"
        "• Sữa tươi thanh trùng (HSD 1 tháng): OOS chuẩn 11.5% (>8%), mất 2.74 tỷ (41.0% tổng OOS).\n"
        "• Miền Nam × MT (Sữa thanh trùng): OOS thực tế vọt 12.81%, doanh thu rơi -24.6% (-404.6 trđ).\n"
        "• Lưu ý: Trục tung thu gọn từ 86 tỷ VNĐ để hiển thị rõ tỷ lệ từng cấu phần suy giảm."
    )
    ax.text(
        0.50,
        0.04,
        callout_text,
        transform=ax.transAxes,
        fontsize=9.1,
        va="bottom",
        ha="center",
        color="#2C3E50",
        bbox=dict(boxstyle="round,pad=0.55", facecolor="#FEF9E7", edgecolor="#D4AC0D", linewidth=1.0, alpha=0.97),
        zorder=5,
    )

    # Titles & Axes Formatting
    ax.set_title(
        "TH TRUE MILK: HÀNH TRÌNH BIẾN ĐỘNG DOANH THU TỪ KẾ HOẠCH ĐẾN THỰC TẾ (WATERFALL)\n"
        "Phân rã -8.50 tỷ VNĐ (-8.50%): OOS Chuỗi cung ứng (78.7%) vs Cạnh tranh (4.7%) vs Giá (16.3%) vs Cơ cấu (0.3%)",
        fontsize=13.5,
        fontweight="bold",
        color="#1B2631",
        pad=18,
    )
    ax.set_ylabel("Doanh thu (Tỷ VNĐ)", fontsize=11.5, fontweight="bold", color="#2C3E50")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10.2, fontweight="bold", color="#2C3E50")
    ax.yaxis.grid(True, linestyle=":", alpha=0.65, color="#BDC3C7", zorder=0)
    ax.set_axisbelow(True)

    # Clean spines
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#7F8C8D")
    ax.spines["bottom"].set_color("#7F8C8D")

    # Subtle axis-break mark near bottom of y-axis
    ax.text(-0.52, y_min + 0.15, "//", fontsize=12, fontweight="bold", color="#7F8C8D", rotation=90, va="bottom")

    plt.tight_layout()
    plt.savefig(chart_out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print(f"\nExported OOS Lost Sales CSV -> {oos_out_path} ({os.path.getsize(oos_out_path)} bytes)")
    print(f"Exported Waterfall PNG      -> {chart_out_path} ({os.path.getsize(chart_out_path)} bytes)")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    run_oos_and_waterfall(base_dir)
