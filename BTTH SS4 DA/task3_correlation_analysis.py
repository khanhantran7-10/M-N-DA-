import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    orders_path = base_dir / "phuclong_pos_orders_cleaned.csv"
    menu_path = base_dir / "phuclong_menu_items.csv"
    heatmap_path = base_dir / "task3_correlation_heatmap.png"

    df = pd.read_csv(orders_path)
    menu = pd.read_csv(menu_path)

    merged = df.merge(
        menu[["SKU", "Item_Name", "Category", "Base_Cost", "Selling_Price", "Margin_Pct"]],
        on="SKU",
        how="left",
    )

    # Derive exact Discount_Percent and Profit/Margin metrics
    merged["Gross_Amount"] = merged["Unit_Price"] * merged["Quantity"]
    merged["Total_Amount"] = merged["Net_Amount"]
    merged["Discount_Percent"] = (merged["Discount_Amount"] / merged["Gross_Amount"]) * 100.0
    merged["Has_Discount"] = merged["Discount_Amount"] > 0
    merged["Total_Cost"] = merged["Base_Cost"] * merged["Quantity"]
    merged["Gross_Profit"] = merged["Total_Amount"] - merged["Total_Cost"]
    merged["Actual_Margin_Pct"] = (merged["Gross_Profit"] / merged["Total_Amount"]) * 100.0

    # Explicitly preserve CSAT_Rating as missing (NaN) — NEVER fabricate data
    has_csat = "CSAT_Rating" in merged.columns
    if not has_csat:
        merged["CSAT_Rating"] = np.nan

    print("=" * 90)
    print("DATA AVAILABILITY CHECK FOR TASK 3")
    print("=" * 90)
    print(f"Total orders (n)       : {len(merged)}")
    print(f"Unit_Price available   : True")
    print(f"Discount_Percent       : Derived = (Discount_Amount / (Unit_Price * Quantity)) * 100")
    print(f"Total_Amount available : True (= Net_Amount)")
    print(f"CSAT_Rating available  : {has_csat} (MISSING across all CSV/XLSX files — NOT fabricated)")

    # 1. Requested 4-variable Pearson correlation matrix using pandas.corr()
    req_cols = ["Unit_Price", "Discount_Percent", "Total_Amount", "CSAT_Rating"]
    corr_req = merged[req_cols].corr(method="pearson")

    print("\n" + "=" * 90)
    print("1. PEARSON CORRELATION MATRIX (REQUESTED 4 VARIABLES)")
    print("=" * 90)
    print(corr_req.round(4).to_string())

    # Extended correlation matrix (available numeric variables including Quantity & Margin)
    ext_cols = ["Unit_Price", "Quantity", "Discount_Amount", "Discount_Percent", "Total_Amount", "Actual_Margin_Pct"]
    corr_ext = merged[ext_cols].corr(method="pearson")

    print("\n" + "=" * 90)
    print("EXTENDED PEARSON CORRELATION MATRIX (AVAILABLE POS + MARGIN VARIABLES)")
    print("=" * 90)
    print(corr_ext.round(4).to_string())

    # Exact Pearson & Spearman significance tests for available pairs
    print("\n" + "=" * 90)
    print("2. PAIRWISE CORRELATION SIGNIFICANCE TESTS (PEARSON & SPEARMAN)")
    print("=" * 90)
    pairs = [
        ("Discount_Percent", "Total_Amount"),
        ("Discount_Percent", "Quantity"),
        ("Discount_Percent", "Unit_Price"),
        ("Discount_Percent", "Actual_Margin_Pct"),
        ("Discount_Percent", "Gross_Profit"),
        ("Discount_Amount", "Total_Amount"),
        ("Unit_Price", "Total_Amount"),
        ("Quantity", "Total_Amount"),
    ]
    for c1, c2 in pairs:
        pr, pp = stats.pearsonr(merged[c1], merged[c2])
        sr, sp = stats.spearmanr(merged[c1], merged[c2])
        print(
            f"{c1:18s} vs {c2:18s} | Pearson r = {pr:+.4f} (p={pp:.3e}) | "
            f"Spearman rho = {sr:+.4f} (p={sp:.3e})"
        )

    # Deep-dive for Hypothesis 1: Check discount structure, buckets, and confounding by Quantity
    print("\n" + "=" * 90)
    print("3. HYPOTHESIS 1 DEEP-DIVE: PROMOTION MECHANICS, BUCKETS & CONFOUNDING CHECK")
    print("=" * 90)
    print("Discount_Amount value counts:")
    print(merged["Discount_Amount"].value_counts().sort_index().to_string())

    print("\nDiscount eligibility by Quantity (Has_Discount vs Quantity):")
    print(pd.crosstab(merged["Quantity"], merged["Has_Discount"], margins=True).to_string())

    # Discount_Percent buckets
    bins = [-0.001, 0.0, 10.0, 20.0, 30.0, 100.0]
    bucket_labels = ["0% (Nguyên giá)", "(0% - 10%]", "(10% - 20%]", "(20% - 30%]", "> 30%"]
    merged["Discount_Bucket"] = pd.cut(merged["Discount_Percent"], bins=bins, labels=bucket_labels)

    bucket_summary = merged.groupby("Discount_Bucket", observed=False).agg(
        order_count=("Order_Code", "count"),
        avg_qty=("Quantity", "mean"),
        avg_unit_price=("Unit_Price", "mean"),
        avg_gross=("Gross_Amount", "mean"),
        avg_total_amount=("Total_Amount", "mean"),
        median_total_amount=("Total_Amount", "median"),
        avg_gross_profit=("Gross_Profit", "mean"),
        avg_margin_pct=("Actual_Margin_Pct", "mean"),
    )
    print("\nPerformance by Discount_Percent Bucket:")
    with pd.option_context("display.max_columns", None, "display.width", 180):
        print(bucket_summary.round(2).to_string())

    # Discounted vs Non-Discounted overall
    disc_df = merged[merged["Has_Discount"]]
    nodisc_df = merged[~merged["Has_Discount"]]
    u_tot, p_tot = stats.mannwhitneyu(disc_df["Total_Amount"], nodisc_df["Total_Amount"], alternative="two-sided")
    u_mar, p_mar = stats.mannwhitneyu(disc_df["Actual_Margin_Pct"], nodisc_df["Actual_Margin_Pct"], alternative="two-sided")
    print(
        f"\nOverall Has_Discount=True (n={len(disc_df)}) vs False (n={len(nodisc_df)}):\n"
        f"  - Total_Amount Mean: {disc_df['Total_Amount'].mean():,.0f} vs {nodisc_df['Total_Amount'].mean():,.0f} VND "
        f"(Median: {disc_df['Total_Amount'].median():,.0f} vs {nodisc_df['Total_Amount'].median():,.0f}, MWU p={p_tot:.3e})\n"
        f"  - Quantity Mean    : {disc_df['Quantity'].mean():.2f} vs {nodisc_df['Quantity'].mean():.2f}\n"
        f"  - Actual Margin %  : {disc_df['Actual_Margin_Pct'].mean():.2f}% vs {nodisc_df['Actual_Margin_Pct'].mean():.2f}% "
        f"(MWU p={p_mar:.3e})"
    )

    # CRITICAL: Within Quantity >= 2 (controlling for eligibility threshold!)
    q2plus = merged[merged["Quantity"] >= 2]
    q2_disc = q2plus[q2plus["Has_Discount"]]
    q2_nodisc = q2plus[~q2plus["Has_Discount"]]
    pr_q2, pp_q2 = stats.pearsonr(q2plus["Discount_Percent"], q2plus["Total_Amount"])
    pr_q2_qty, pp_q2_qty = stats.pearsonr(q2plus["Discount_Percent"], q2plus["Quantity"])
    pr_q2_mar, pp_q2_mar = stats.pearsonr(q2plus["Discount_Percent"], q2plus["Actual_Margin_Pct"])

    print(
        f"\nCONTROLLING FOR ELIGIBILITY (Quantity >= 2 ONLY, n={len(q2plus)}):\n"
        f"  - Pearson(Discount_Percent, Total_Amount)      = {pr_q2:+.4f} (p={pp_q2:.3e})\n"
        f"  - Pearson(Discount_Percent, Quantity)          = {pr_q2_qty:+.4f} (p={pp_q2_qty:.3e})\n"
        f"  - Pearson(Discount_Percent, Actual_Margin_Pct) = {pr_q2_mar:+.4f} (p={pp_q2_mar:.3e})\n"
        f"  - Discounted (n={len(q2_disc)}) vs Non-Discounted (n={len(q2_nodisc)}) within Qty>=2:\n"
        f"    * Mean Qty          : {q2_disc['Quantity'].mean():.2f} vs {q2_nodisc['Quantity'].mean():.2f}\n"
        f"    * Mean Total_Amount : {q2_disc['Total_Amount'].mean():,.0f} vs {q2_nodisc['Total_Amount'].mean():,.0f} VND\n"
        f"    * Mean Gross_Profit : {q2_disc['Gross_Profit'].mean():,.0f} vs {q2_nodisc['Gross_Profit'].mean():,.0f} VND\n"
        f"    * Mean Margin %     : {q2_disc['Actual_Margin_Pct'].mean():.2f}% vs {q2_nodisc['Actual_Margin_Pct'].mean():.2f}%"
    )

    # Within discounted orders only
    pr_d_tot, pp_d_tot = stats.pearsonr(disc_df["Discount_Percent"], disc_df["Total_Amount"])
    pr_d_qty, pp_d_qty = stats.pearsonr(disc_df["Discount_Percent"], disc_df["Quantity"])
    pr_d_mar, pp_d_mar = stats.pearsonr(disc_df["Discount_Percent"], disc_df["Actual_Margin_Pct"])
    print(
        f"\nWITHIN DISCOUNTED ORDERS ONLY (n={len(disc_df)}):\n"
        f"  - Discount_Percent range : min={disc_df['Discount_Percent'].min():.2f}%, "
        f"median={disc_df['Discount_Percent'].median():.2f}%, max={disc_df['Discount_Percent'].max():.2f}%\n"
        f"  - Pearson(Discount_Percent, Total_Amount)      = {pr_d_tot:+.4f} (p={pp_d_tot:.3e})\n"
        f"  - Pearson(Discount_Percent, Quantity)          = {pr_d_qty:+.4f} (p={pp_d_qty:.3e})\n"
        f"  - Pearson(Discount_Percent, Actual_Margin_Pct) = {pr_d_mar:+.4f} (p={pp_d_mar:.3e})"
    )

    # Within each Quantity level (2, 3, 4)
    print("\nBreakdown by Quantity x Has_Discount:")
    q_disc_tbl = (
        merged[merged["Quantity"] >= 2]
        .groupby(["Quantity", "Has_Discount"])
        .agg(
            n=("Order_Code", "count"),
            avg_disc_pct=("Discount_Percent", "mean"),
            avg_total_amt=("Total_Amount", "mean"),
            avg_profit=("Gross_Profit", "mean"),
            avg_margin_pct=("Actual_Margin_Pct", "mean"),
        )
    )
    print(q_disc_tbl.round(2).to_string())

    # 4. Visualization: Clean 2-panel Heatmap (Left: 4x4 Requested Matrix with CSAT marked N/A; Right: 6x6 Extended POS + Margin Matrix)
    sns.set_theme(style="white", context="notebook")
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, axes = plt.subplots(1, 2, figsize=(15.5, 6.4), dpi=180, gridspec_kw={"width_ratios": [1.0, 1.25]})

    # --- Panel A: Requested 4x4 Correlation Matrix ---
    ax1 = axes[0]
    mask_na = corr_req.isna()
    ax1.set_facecolor("#ECEFF1")

    sns.heatmap(
        corr_req,
        annot=True,
        fmt=".3f",
        cmap="RdBu_r",
        vmin=-1.0,
        vmax=1.0,
        center=0.0,
        square=True,
        linewidths=1.2,
        linecolor="white",
        cbar_kws={"shrink": 0.78, "label": "Hệ số tương quan Pearson (r)"},
        annot_kws={"size": 11, "weight": "bold"},
        ax=ax1,
    )

    # Explicitly label missing CSAT_Rating cells as N/A (Thiếu dữ liệu)
    for i in range(len(req_cols)):
        for j in range(len(req_cols)):
            if mask_na.iloc[i, j]:
                ax1.text(
                    j + 0.5,
                    i + 0.5,
                    "N/A\n(Thiếu\ndữ liệu)",
                    ha="center",
                    va="center",
                    fontsize=9,
                    fontweight="bold",
                    color="#546E7A",
                )

    ax1.set_title(
        "A. Ma trận tương quan yêu cầu (4 biến)\n[CSAT_Rating không có trong dữ liệu POS]",
        fontsize=11.5,
        fontweight="bold",
        pad=12,
        color="#0E3B2C",
    )
    ax1.set_xticklabels(ax1.get_xticklabels(), rotation=25, ha="right", fontsize=10)
    ax1.set_yticklabels(ax1.get_yticklabels(), rotation=0, fontsize=10)

    # --- Panel B: Extended 6x6 Available POS + Profit Margin Matrix ---
    ax2 = axes[1]
    sns.heatmap(
        corr_ext,
        annot=True,
        fmt=".3f",
        cmap="RdBu_r",
        vmin=-1.0,
        vmax=1.0,
        center=0.0,
        square=True,
        linewidths=1.0,
        linecolor="white",
        cbar_kws={"shrink": 0.78, "label": "Hệ số tương quan Pearson (r)"},
        annot_kws={"size": 9.8, "weight": "bold"},
        ax=ax2,
    )
    ax2.set_title(
        "B. Ma trận tương quan mở rộng (POS + Biên lợi nhuận thực)\n[Làm rõ cơ chế Số lượng & Xói mòn biên lợi nhuận]",
        fontsize=11.5,
        fontweight="bold",
        pad=12,
        color="#0E3B2C",
    )
    ax2.set_xticklabels(ax2.get_xticklabels(), rotation=28, ha="right", fontsize=9.5)
    ax2.set_yticklabels(ax2.get_yticklabels(), rotation=0, fontsize=9.5)

    fig.suptitle(
        "Phân tích Tương quan Đa biến (Pearson) — Phúc Long Coffee & Tea (n = 460 đơn hàng)",
        fontsize=14,
        fontweight="bold",
        y=1.01,
        color="#0E3B2C",
    )
    plt.tight_layout()
    plt.savefig(heatmap_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

    print("\n" + "=" * 90)
    print(f"SAVED HEATMAP: {heatmap_path}")
    print("=" * 90)


if __name__ == "__main__":
    main()

