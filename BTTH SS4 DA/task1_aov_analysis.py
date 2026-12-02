import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    raw_path = base_dir / "phuclong_pos_orders.csv"
    cleaned_path = base_dir / "phuclong_pos_orders_cleaned.csv"
    chart_path = base_dir / "task1_aov_distribution.png"

    # 1. Load or create cleaned file transparently
    if cleaned_path.exists():
        df = pd.read_csv(cleaned_path)
        source_note = f"Loaded existing {cleaned_path.name}"
    else:
        df = pd.read_csv(raw_path)
        # Standard cleaning checks
        df["Order_Date"] = pd.to_datetime(df["Order_Date"])
        # Strip whitespace on string columns
        for col in df.select_dtypes(include=["object", "string"]).columns:
            df[col] = df[col].astype(str).str.strip()
        # Add explicit Total_Amount mapped from Net_Amount (actual paid order value)
        df["Gross_Amount"] = df["Unit_Price"] * df["Quantity"]
        df["Total_Amount"] = df["Net_Amount"]
        df.to_csv(cleaned_path, index=False)
        source_note = f"Created {cleaned_path.name} from {raw_path.name} (Total_Amount = Net_Amount)"

    print("=" * 80)
    print("DATA QUALITY & CONTROL TOTALS VERIFICATION")
    print("=" * 80)
    print(f"Source           : {source_note}")
    print(f"Shape            : {df.shape}")
    print(f"Missing values   : {int(df.isna().sum().sum())}")
    print(f"Duplicate orders : {int(df['Order_Code'].duplicated().sum())}")
    formula_ok = int(((df["Unit_Price"] * df["Quantity"] - df["Discount_Amount"]) == df["Net_Amount"]).sum())
    print(f"Formula check    : {formula_ok}/{len(df)} rows satisfy Unit_Price*Quantity - Discount_Amount == Net_Amount")
    print(f"Total Revenue    : {df['Net_Amount'].sum():,.0f} VND (Control Total: 31,823,000 VND)")
    print(f"Total Quantity   : {df['Quantity'].sum():,.0f} items (Control Total: 683 items)")

    col = "Total_Amount" if "Total_Amount" in df.columns else "Net_Amount"
    s = df[col].astype(float)

    # 2. Descriptive statistics
    mean_val = float(s.mean())
    median_val = float(s.median())
    mode_series = s.mode()
    mode_vals = [float(v) for v in mode_series.tolist()]
    mode_count = int((s == mode_vals[0]).sum())
    mode_pct = mode_count / len(s) * 100

    var_sample = float(s.var(ddof=1))
    std_sample = float(s.std(ddof=1))
    var_pop = float(s.var(ddof=0))
    std_pop = float(s.std(ddof=0))
    min_val = float(s.min())
    max_val = float(s.max())
    range_val = max_val - min_val

    q1 = float(s.quantile(0.25))
    q2 = float(s.quantile(0.50))
    q3 = float(s.quantile(0.75))
    p90 = float(s.quantile(0.90))
    p99 = float(s.quantile(0.99))
    iqr = q3 - q1

    skew_val = float(s.skew())
    kurt_excess = float(s.kurt())  # Fisher (excess kurtosis, normal = 0)
    kurt_pearson = kurt_excess + 3.0  # Pearson (normal = 3)
    cv_pct = (std_sample / mean_val) * 100

    print("\n" + "=" * 80)
    print(f"TASK 1: MULTIDIMENSIONAL DESCRIPTIVE STATISTICS FOR {col} (AOV)")
    print("=" * 80)
    print(f"Count (n)              : {len(s)}")
    print("\n[1. Central Tendency]")
    print(f"Mean                   : {mean_val:,.2f} VND")
    print(f"Median (Q2)            : {median_val:,.2f} VND")
    print(f"Mode                   : {', '.join(f'{v:,.0f} VND' for v in mode_vals)} (freq={mode_count}/{len(s)}, {mode_pct:.2f}%)")
    print(f"Mean - Median Gap      : {mean_val - median_val:+,.2f} VND ({(mean_val / median_val - 1) * 100:+.2f}%)")

    print("\n[2. Dispersion]")
    print(f"Variance (sample, n-1) : {var_sample:,.2f} (VND^2)")
    print(f"Std Dev  (sample, n-1) : {std_sample:,.2f} VND")
    print(f"Variance (pop, n)      : {var_pop:,.2f} (VND^2)")
    print(f"Std Dev  (pop, n)      : {std_pop:,.2f} VND")
    print(f"Min                    : {min_val:,.0f} VND")
    print(f"Max                    : {max_val:,.0f} VND")
    print(f"Range (Max - Min)      : {range_val:,.0f} VND")
    print(f"IQR (Q3 - Q1)          : {iqr:,.0f} VND")
    print(f"Coeff. of Variation    : {cv_pct:.2f}%")

    print("\n[3. Percentiles]")
    print(f"P25 (Q1)               : {q1:,.2f} VND")
    print(f"P50 (Q2 / Median)      : {q2:,.2f} VND")
    print(f"P75 (Q3)               : {q3:,.2f} VND")
    print(f"P90                    : {p90:,.2f} VND")
    print(f"P99                    : {p99:,.2f} VND")

    print("\n[4. Distribution Shape]")
    print(f"Skewness (Fisher)      : {skew_val:.4f}")
    print(f"Kurtosis (Excess)      : {kurt_excess:.4f} (Pearson = {kurt_pearson:.4f})")

    # Additional business context checks (quantity distribution & high-value orders)
    print("\n[5. Quantity & High-Value Order Context]")
    qty_summary = df.groupby("Quantity").agg(
        order_count=("Order_Code", "count"),
        order_pct=("Order_Code", lambda x: len(x) / len(df) * 100),
        revenue_sum=(col, "sum"),
        revenue_pct=(col, lambda x: x.sum() / df[col].sum() * 100),
        avg_order_val=(col, "mean"),
    )
    print(qty_summary.round(2).to_string())

    pct_below_mean = (s < mean_val).mean() * 100
    pct_above_p90_rev = df.loc[s >= p90, col].sum() / df[col].sum() * 100
    n_above_p90 = int((s >= p90).sum())
    print(f"\nOrders strictly below Mean ({mean_val:,.0f} VND) : {(s < mean_val).sum()}/{len(s)} ({pct_below_mean:.2f}%)")
    print(f"Orders >= P90 ({p90:,.0f} VND)               : {n_above_p90}/{len(s)} ({n_above_p90/len(s)*100:.2f}%), contributing {pct_above_p90_rev:.2f}% of total revenue")

    # 3. Visualization: Histogram + KDE with Q1, Q2 (Median), Q3, Mean vertical markers
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=180)

    sns.histplot(
        s,
        bins=22,
        kde=True,
        stat="density",
        color="#1B6B4F",
        alpha=0.35,
        edgecolor="#0E4431",
        linewidth=0.9,
        line_kws={"color": "#0A3626", "linewidth": 2.4},
        ax=ax,
    )

    # Shade IQR region lightly
    ax.axvspan(q1, q3, color="#E9F5EE", alpha=0.55, zorder=0, label=f"IQR (Q1–Q3): {iqr:,.0f} VNĐ")

    # Vertical lines for Q1, Q2 (Median), Mean, Q3
    # Note: Check if Q1 == Q2 so annotations do not overlap
    markers = [
        ("Q1 (P25)", q1, "#2B7BBA", ":", 2.2),
        ("Q2 / Median (P50)", q2, "#008000", "-", 2.6),
        ("Mean (AOV)", mean_val, "#D62728", "--", 2.6),
        ("Q3 (P75)", q3, "#FF7F0E", "-.", 2.2),
    ]

    for label, val, color, ls, lw in markers:
        ax.axvline(val, color=color, linestyle=ls, linewidth=lw, label=f"{label}: {val:,.0f} VNĐ")

    ymax = ax.get_ylim()[1]

    # Smart non-overlapping annotations
    if abs(q1 - q2) < 1e-6:
        # Q1 and Median coincide! Annotate both clearly with offset arrows
        ax.annotate(
            f"Q1 = Q2 (Median)\n{q2:,.0f} VNĐ",
            xy=(q2, ymax * 0.88),
            xytext=(q2 - 33000, ymax * 0.84),
            ha="center",
            fontsize=9.5,
            fontweight="bold",
            color="#006400",
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#008000", alpha=0.92),
            arrowprops=dict(arrowstyle="->", color="#008000", lw=1.4),
        )
    else:
        ax.annotate(
            f"Q1 (P25)\n{q1:,.0f} VNĐ",
            xy=(q1, ymax * 0.78),
            xytext=(q1 - 24000, ymax * 0.76),
            ha="center",
            fontsize=9.5,
            fontweight="bold",
            color="#2B7BBA",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#2B7BBA", alpha=0.92),
            arrowprops=dict(arrowstyle="->", color="#2B7BBA", lw=1.3),
        )
        ax.annotate(
            f"Q2 (Median)\n{q2:,.0f} VNĐ",
            xy=(q2, ymax * 0.90),
            xytext=(q2 - 22000, ymax * 0.90),
            ha="center",
            fontsize=9.5,
            fontweight="bold",
            color="#008000",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#008000", alpha=0.92),
            arrowprops=dict(arrowstyle="->", color="#008000", lw=1.3),
        )

    ax.annotate(
        f"Mean (AOV)\n{mean_val:,.0f} VNĐ",
        xy=(mean_val, ymax * 0.74),
        xytext=(mean_val + 26000, ymax * 0.76),
        ha="center",
        fontsize=9.5,
        fontweight="bold",
        color="#D62728",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#D62728", alpha=0.92),
        arrowprops=dict(arrowstyle="->", color="#D62728", lw=1.4),
    )

    ax.annotate(
        f"Q3 (P75)\n{q3:,.0f} VNĐ",
        xy=(q3, ymax * 0.56),
        xytext=(q3 + 28000, ymax * 0.58),
        ha="center",
        fontsize=9.5,
        fontweight="bold",
        color="#D95F02",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#FF7F0E", alpha=0.92),
        arrowprops=dict(arrowstyle="->", color="#FF7F0E", lw=1.4),
    )

    # Summary stats box in top-right corner
    stats_text = (
        f"n = {len(s):,} đơn hàng\n"
        f"Mode = {mode_vals[0]:,.0f} VNĐ ({mode_pct:.1f}%)\n"
        f"Std Dev = {std_sample:,.0f} VNĐ\n"
        f"P90 = {p90:,.0f} VNĐ | P99 = {p99:,.0f} VNĐ\n"
        f"Skewness = {skew_val:.3f} (Lệch phải)\n"
        f"Excess Kurtosis = {kurt_excess:.3f}"
    )
    ax.text(
        0.985,
        0.58,
        stats_text,
        transform=ax.transAxes,
        fontsize=9.2,
        va="top",
        ha="right",
        bbox=dict(boxstyle="round,pad=0.5", fc="#F8F9FA", ec="#B0BEC5", alpha=0.95),
    )

    ax.set_title(
        "Phân phối Giá trị Đơn hàng (AOV - Total_Amount) — Phúc Long Coffee & Tea",
        fontsize=14,
        fontweight="bold",
        pad=14,
        color="#0E3B2C",
    )
    ax.set_xlabel("Giá trị đơn hàng — Total_Amount (VNĐ)", fontsize=11.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("Mật độ xác suất (Density)", fontsize=11.5, fontweight="bold", labelpad=8)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set_xlim(0, max_val + 18000)

    ax.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=9.3)
    plt.tight_layout()
    plt.savefig(chart_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

    print("\n" + "=" * 80)
    print(f"SAVED CHART: {chart_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()

