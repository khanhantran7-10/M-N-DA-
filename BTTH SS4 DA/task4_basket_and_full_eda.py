import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    orders_path = base_dir / "phuclong_pos_orders_cleaned.csv"
    menu_path = base_dir / "phuclong_menu_items.csv"

    df = pd.read_csv(orders_path)
    menu = pd.read_csv(menu_path)

    m = df.merge(menu, on="SKU", how="left")
    m["Gross_Amount"] = m["Unit_Price"] * m["Quantity"]
    m["Total_Amount"] = m["Net_Amount"]
    m["Discount_Percent"] = (m["Discount_Amount"] / m["Gross_Amount"]) * 100.0
    m["Has_Discount"] = m["Discount_Amount"] > 0
    m["Total_Cost"] = m["Base_Cost"] * m["Quantity"]
    m["Gross_Profit"] = m["Total_Amount"] - m["Total_Cost"]
    m["Actual_Margin_Pct"] = (m["Gross_Profit"] / m["Total_Amount"]) * 100.0

    # Classify product groups
    beverage_cats = {"Tra Sua", "Tra Trai Cay", "Tra Nguyen Ban", "Ca Phe", "Da Xay & Latte", "Specialty"}
    m["Product_Group"] = np.where(
        m["Category"].isin(beverage_cats),
        "Beverage",
        np.where(m["Category"] == "Bakery", "Bakery", "Topping"),
    )

    print("=" * 90)
    print("A. GRANULARITY & PRODUCT GROUP CHECK")
    print("=" * 90)
    skus_per_order = m.groupby("Order_Code")["SKU"].nunique()
    print(f"Total rows                 : {len(m)}")
    print(f"Unique Order_Code          : {m['Order_Code'].nunique()}")
    print(f"Max unique SKUs per order  : {int(skus_per_order.max())}")
    print(f"Orders with >= 2 SKUs      : {int((skus_per_order >= 2).sum())}")
    print("\nOrder counts by Product_Group:")
    pg = m.groupby("Product_Group").agg(
        orders=("Order_Code", "count"),
        order_pct=("Order_Code", lambda x: len(x) / len(m) * 100),
        qty=("Quantity", "sum"),
        revenue=("Total_Amount", "sum"),
        rev_pct=("Total_Amount", lambda x: x.sum() / m["Total_Amount"].sum() * 100),
        avg_aov=("Total_Amount", "mean"),
        median_aov=("Total_Amount", "median"),
        avg_margin_pct=("Actual_Margin_Pct", "mean"),
    )
    print(pg.round(2).to_string())

    # Strict same-order attach rate vs proxy standalone ratio
    n_bev = int((m["Product_Group"] == "Beverage").sum())
    n_bak = int((m["Product_Group"] == "Bakery").sum())
    n_top = int((m["Product_Group"] == "Topping").sum())
    order_groups = m.groupby("Order_Code")["Product_Group"].apply(set)
    n_both_same_order = int(sum(("Beverage" in s and "Bakery" in s) for s in order_groups))
    strict_attach = (n_both_same_order / n_bev * 100.0) if n_bev else 0.0
    proxy_ratio = (n_bak / n_bev * 100.0) if n_bev else 0.0

    print(f"\nStrict Same-Order Pastry Attach Rate : {n_both_same_order}/{n_bev} = {strict_attach:.2f}% (1-SKU/order schema)")
    print(f"Proxy Bakery-to-Beverage Order Ratio : {n_bak}/{n_bev} = {proxy_ratio:.2f}% (standalone Bakery orders / Beverage orders)")

    # Check exact Hour_Of_Day values
    print("\nHour_Of_Day distribution:")
    print(m["Hour_Of_Day"].value_counts().sort_index().to_string())

    # 3 requested time windows (note: Hour_Of_Day is integer, no minute column!)
    # Morning: 07:00-09:00 -> hours [7, 8, 9] (and check [7, 8])
    # Lunch:   11:30-13:30 -> hours [11, 12, 13] (closest integer hours covering 11:30-13:30; also show 12-13)
    # Evening: 18:00-21:00 -> hours [18, 19, 20, 21]
    windows = [
        ("Ca sáng (07:00–09:00 | Hour 7–9)", [7, 8, 9]),
        ("Ca trưa (11:30–13:30 | Hour 11–13)", [11, 12, 13]),
        ("Ca tối (18:00–21:00 | Hour 18–21)", [18, 19, 20, 21]),
        ("Khung giờ khác (Hour 10, 14–17)", [10, 14, 15, 16, 17]),
    ]

    print("\n" + "=" * 90)
    print("B. TIME WINDOW COMPARISON (STRICT ATTACH RATE vs PROXY BAKERY RATIO & AOV)")
    print("=" * 90)
    win_rows = []
    for label, hrs in windows:
        sub = m[m["Hour_Of_Day"].isin(hrs)]
        sub_bev = sub[sub["Product_Group"] == "Beverage"]
        sub_bak = sub[sub["Product_Group"] == "Bakery"]
        sub_top = sub[sub["Product_Group"] == "Topping"]
        sub_og = sub.groupby("Order_Code")["Product_Group"].apply(set)
        sub_both = int(sum(("Beverage" in s and "Bakery" in s) for s in sub_og))
        strict_ar = (sub_both / len(sub_bev) * 100.0) if len(sub_bev) else 0.0
        proxy_ar = (len(sub_bak) / len(sub_bev) * 100.0) if len(sub_bev) else 0.0
        win_rows.append(
            {
                "Time_Window": label,
                "Total_Orders": len(sub),
                "Bev_Orders": len(sub_bev),
                "Bakery_Orders": len(sub_bak),
                "Topping_Orders": len(sub_top),
                "Same_Order_Pairs": sub_both,
                "Strict_Attach_Rate_%": round(strict_ar, 2),
                "Proxy_Bakery_vs_Bev_%": round(proxy_ar, 2),
                "Mean_AOV_VND": round(float(sub["Total_Amount"].mean()), 2) if len(sub) else 0.0,
                "Median_AOV_VND": round(float(sub["Total_Amount"].median()), 2) if len(sub) else 0.0,
                "Revenue_VND": int(sub["Total_Amount"].sum()),
                "Avg_Margin_%": round(float(sub["Actual_Margin_Pct"].mean()), 2) if len(sub) else 0.0,
            }
        )
    win_df = pd.DataFrame(win_rows)
    with pd.option_context("display.max_columns", None, "display.width", 200):
        print(win_df.to_string(index=False))

    # Check Same-Store + Same-Date + Same-Hour co-occurrence (proxy session)
    print("\n" + "=" * 90)
    print("C. PROXY CO-OCCURRENCE CHECK (SAME STORE + SAME DATE + SAME HOUR) & TOP SKUs")
    print("=" * 90)
    session_pairs = {}
    for (st, dt, hr), grp in m.groupby(["Store_Code", "Order_Date", "Hour_Of_Day"]):
        bevs = grp[grp["Product_Group"] == "Beverage"]["Item_Name"].tolist()
        baks = grp[grp["Product_Group"] == "Bakery"]["Item_Name"].tolist()
        if bevs and baks:
            for b1, b2 in product(bevs, baks):
                session_pairs[(b1, b2)] = session_pairs.get((b1, b2), 0) + 1
    print(f"Same-(Store, Date, Hour) Beverage x Bakery co-occurrences found: {sum(session_pairs.values())}")
    if session_pairs:
        for (b1, b2), cnt in sorted(session_pairs.items(), key=lambda x: -x[1])[:10]:
            print(f"  {b1} + {b2}: {cnt}")

    # Check Same-Store + Same-Date co-occurrence
    day_pairs = {}
    for (st, dt), grp in m.groupby(["Store_Code", "Order_Date"]):
        bevs = grp[grp["Product_Group"] == "Beverage"]["Item_Name"].tolist()
        baks = grp[grp["Product_Group"] == "Bakery"]["Item_Name"].tolist()
        if bevs and baks:
            for b1, b2 in product(set(bevs), set(baks)):
                day_pairs[(b1, b2)] = day_pairs.get((b1, b2), 0) + 1
    print(f"\nSame-(Store, Date) unique pairs count (proxy): {len(day_pairs)}")
    for (b1, b2), cnt in sorted(day_pairs.items(), key=lambda x: -x[1])[:10]:
        print(f"  {b1} + {b2}: {cnt} store-days")

    # Top Beverages & All Bakery items (overall and lunch)
    print("\nTop 10 Beverage SKUs (Overall):")
    top_bev = (
        m[m["Product_Group"] == "Beverage"]
        .groupby(["SKU", "Item_Name", "Category", "Base_Cost", "Selling_Price", "Margin_Pct"])
        .agg(orders=("Order_Code", "count"), qty=("Quantity", "sum"), rev=("Total_Amount", "sum"))
        .sort_values("rev", ascending=False)
        .reset_index()
    )
    print(top_bev.head(10).to_string(index=False))

    print("\nAll Bakery SKUs (Overall):")
    top_bak = (
        m[m["Product_Group"] == "Bakery"]
        .groupby(["SKU", "Item_Name", "Category", "Base_Cost", "Selling_Price", "Margin_Pct"])
        .agg(orders=("Order_Code", "count"), qty=("Quantity", "sum"), rev=("Total_Amount", "sum"))
        .sort_values("rev", ascending=False)
        .reset_index()
    )
    print(top_bak.to_string(index=False))

    print("\nCategory Summary (Overall):")
    cat_sum = (
        m.groupby("Category")
        .agg(
            orders=("Order_Code", "count"),
            qty=("Quantity", "sum"),
            rev=("Total_Amount", "sum"),
            avg_aov=("Total_Amount", "mean"),
            avg_margin=("Actual_Margin_Pct", "mean"),
        )
        .sort_values("rev", ascending=False)
    )
    print(cat_sum.round(2).to_string())

    # Channel & Format summary
    print("\nOrder_Channel Summary:")
    ch_sum = m.groupby("Order_Channel").agg(
        orders=("Order_Code", "count"),
        order_pct=("Order_Code", lambda x: len(x) / len(m) * 100),
        rev=("Total_Amount", "sum"),
        rev_pct=("Total_Amount", lambda x: x.sum() / m["Total_Amount"].sum() * 100),
        mean_aov=("Total_Amount", "mean"),
        median_aov=("Total_Amount", "median"),
    )
    print(ch_sum.round(2).to_string())

    # Overall margin benchmark
    overall_gross_profit = float(m["Gross_Profit"].sum())
    overall_rev = float(m["Total_Amount"].sum())
    overall_weighted_margin = overall_gross_profit / overall_rev * 100.0
    bev_weighted_margin = (
        m.loc[m["Product_Group"] == "Beverage", "Gross_Profit"].sum()
        / m.loc[m["Product_Group"] == "Beverage", "Total_Amount"].sum()
        * 100.0
    )
    bak_weighted_margin = (
        m.loc[m["Product_Group"] == "Bakery", "Gross_Profit"].sum()
        / m.loc[m["Product_Group"] == "Bakery", "Total_Amount"].sum()
        * 100.0
    )
    print("\n" + "=" * 90)
    print("D. WEIGHTED GROSS MARGIN BENCHMARKS & COMBO ECONOMICS SIMULATION")
    print("=" * 90)
    print(f"Overall Weighted Gross Margin  : {overall_weighted_margin:.2f}% (Profit={overall_gross_profit:,.0f} / Rev={overall_rev:,.0f})")
    print(f"Beverage Weighted Gross Margin : {bev_weighted_margin:.2f}%")
    print(f"Bakery Weighted Gross Margin   : {bak_weighted_margin:.2f}%")

    # Combo 1 & Combo 2 exact unit economics (cannibalization-safe pricing)
    combos = [
        (
            "Combo 1: Trưa Thanh Mát (Trà Đào Cam Sả + Bánh Croissant Bơ)",
            ("SKU_PL_02", 11000, 50000),
            ("SKU_PL_12", 12000, 28000),
            73000,
        ),
        (
            "Combo 2: Trưa Năng Lượng (Đồ uống Đặc biệt Specialty + Bánh Trứng Muối Chảy)",
            ("SKU_PL_16-35", 14000, 52000),
            ("SKU_PL_11", 18000, 38000),
            84000,
        ),
    ]
    print("\nLunch (Hour 11-13) Breakdown by Category:")
    lunch = m[m["Hour_Of_Day"].isin([11, 12, 13])]
    print(
        lunch.groupby("Category")
        .agg(orders=("Order_Code", "count"), qty=("Quantity", "sum"), rev=("Total_Amount", "sum"))
        .sort_values("rev", ascending=False)
        .to_string()
    )
    print("\nLunch Bakery Breakdown:")
    print(
        lunch[lunch["Category"] == "Bakery"]
        .groupby(["SKU", "Item_Name"])
        .agg(orders=("Order_Code", "count"), qty=("Quantity", "sum"), rev=("Total_Amount", "sum"))
        .to_string()
    )

    print("\nCombo Unit Economics & 1,000-Order Lunch Simulation (Attach Rate 18% -> 30%):")
    for name, (d_sku, d_cost, d_price), (b_sku, b_cost, b_price), combo_price in combos:
        list_total = d_price + b_price
        disc_vnd = list_total - combo_price
        disc_pct = disc_vnd / list_total * 100.0
        total_cost = d_cost + b_cost
        combo_profit = combo_price - total_cost
        combo_margin = combo_profit / combo_price * 100.0
        drink_only_profit = d_price - d_cost
        bakery_only_profit = b_price - b_cost
        inc_profit = combo_profit - drink_only_profit
        inc_profit_pct = inc_profit / drink_only_profit * 100.0
        breakeven_disc = 0.40 * bakery_only_profit

        rev18 = 820 * d_price + 180 * list_total
        prof18 = 820 * drink_only_profit + 180 * (list_total - total_cost)
        rev30 = 700 * d_price + 300 * combo_price
        prof30 = 700 * drink_only_profit + 300 * combo_profit
        print(
            f"- {name}\n"
            f"  List={list_total:,} | Combo={combo_price:,} | Disc={disc_vnd:,} ({disc_pct:.2f}% vs max safe {breakeven_disc:,.0f})\n"
            f"  COGS={total_cost:,} | Combo Profit={combo_profit:,} ({combo_margin:.2f}% margin) | "
            f"vs Drink-only Profit={drink_only_profit:,} -> +{inc_profit:,} ({inc_profit_pct:+.2f}%)\n"
            f"  1,000-ord (18%->30%): Rev {rev18:,.0f} -> {rev30:,.0f} ({rev30-rev18:+,.0f}, {(rev30/rev18-1)*100:+.2f}%) | "
            f"Profit {prof18:,.0f} -> {prof30:,.0f} ({prof30-prof18:+,.0f}, {(prof30/prof18-1)*100:+.2f}%) | "
            f"Portfolio Margin {prof18/rev18*100:.2f}% -> {prof30/rev30*100:.2f}%"
        )

    # Also print exact Task 2 & Task 3 summaries for 100% consistent reporting
    print("\n" + "=" * 90)
    print("E. EXACT RECAP OF TASK 2 & TASK 3 METRICS FOR FINAL REPORT")
    print("=" * 90)
    q1, q2, q3 = m["Total_Amount"].quantile([0.25, 0.50, 0.75])
    iqr = q3 - q1
    ub = q3 + 1.5 * iqr
    lb = q1 - 1.5 * iqr
    outliers = m[m["Total_Amount"] > ub]
    print(f"Tukey IQR: Q1={q1:,.0f}, Q2={q2:,.0f}, Q3={q3:,.0f}, IQR={iqr:,.0f}, LB={lb:,.0f}, UB={ub:,.0f}")
    print(f"Outliers (> {ub:,.0f}): n={len(outliers)} ({len(outliers)/len(m)*100:.2f}%), Rev={outliers['Total_Amount'].sum():,.0f} ({outliers['Total_Amount'].sum()/m['Total_Amount'].sum()*100:.2f}%)")

    # Segments
    for seg_name, cond in [
        ("Đơn nhỏ (< 52k)", m["Total_Amount"] < q1),
        ("Đơn trung bình (52k - 96k)", (m["Total_Amount"] >= q1) & (m["Total_Amount"] <= q3)),
        ("Đơn lớn (> 96k)", m["Total_Amount"] > q3),
    ]:
        sub = m[cond]
        print(
            f"  {seg_name:28s}: n={len(sub):3d} ({len(sub)/len(m)*100:5.2f}%), "
            f"Rev={sub['Total_Amount'].sum():10,.0f} ({sub['Total_Amount'].sum()/m['Total_Amount'].sum()*100:5.2f}%), "
            f"Mean={sub['Total_Amount'].mean():8,.0f}, AvgQty={sub['Quantity'].mean():.2f}"
        )

    # Correlations (Task 3)
    print("\nTask 3 Key Correlations (Pearson & Spearman):")
    for c1, c2 in [
        ("Discount_Percent", "Total_Amount"),
        ("Discount_Percent", "Quantity"),
        ("Discount_Percent", "Unit_Price"),
        ("Discount_Percent", "Actual_Margin_Pct"),
        ("Unit_Price", "Total_Amount"),
        ("Quantity", "Total_Amount"),
        ("Discount_Amount", "Total_Amount"),
    ]:
        pr, pp = stats.pearsonr(m[c1], m[c2])
        sr, sp = stats.spearmanr(m[c1], m[c2])
        print(f"  {c1:18s} vs {c2:18s}: r={pr:+.4f} (p={pp:.3e}) | rho={sr:+.4f} (p={sp:.3e})")

    disc = m[m["Has_Discount"]]
    nodisc = m[~m["Has_Discount"]]
    print(
        f"\nDiscounted (n={len(disc)}, {len(disc)/len(m)*100:.2f}%) vs Non-Discounted (n={len(nodisc)}):\n"
        f"  Mean Total_Amount : {disc['Total_Amount'].mean():,.0f} vs {nodisc['Total_Amount'].mean():,.0f} VND\n"
        f"  Mean Quantity     : {disc['Quantity'].mean():.2f} vs {nodisc['Quantity'].mean():.2f}\n"
        f"  Mean Margin %     : {disc['Actual_Margin_Pct'].mean():.2f}% vs {nodisc['Actual_Margin_Pct'].mean():.2f}%"
    )
    q2p = m[m["Quantity"] >= 2]
    q2d = q2p[q2p["Has_Discount"]]
    q2n = q2p[~q2p["Has_Discount"]]
    pr_q2, pp_q2 = stats.pearsonr(q2p["Discount_Percent"], q2p["Total_Amount"])
    pr_q2m, pp_q2m = stats.pearsonr(q2p["Discount_Percent"], q2p["Actual_Margin_Pct"])
    print(
        f"\nWithin Qty >= 2 ONLY (n={len(q2p)}, Disc={len(q2d)}, NoDisc={len(q2n)}):\n"
        f"  Pearson(Disc%, Total_Amount) = {pr_q2:+.4f} (p={pp_q2:.3e})\n"
        f"  Pearson(Disc%, Margin%)      = {pr_q2m:+.4f} (p={pp_q2m:.3e})\n"
        f"  Mean Qty          : {q2d['Quantity'].mean():.2f} vs {q2n['Quantity'].mean():.2f}\n"
        f"  Mean Total_Amount : {q2d['Total_Amount'].mean():,.0f} vs {q2n['Total_Amount'].mean():,.0f} VND\n"
        f"  Mean Gross_Profit : {q2d['Gross_Profit'].mean():,.0f} vs {q2n['Gross_Profit'].mean():,.0f} VND\n"
        f"  Mean Margin %     : {q2d['Actual_Margin_Pct'].mean():.2f}% vs {q2n['Actual_Margin_Pct'].mean():.2f}%"
    )


if __name__ == "__main__":
    main()
