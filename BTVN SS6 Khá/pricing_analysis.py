# -*- coding: utf-8 -*-
"""
TH True Milk - Pricing & Channel Policy Diagnostic Analysis
Role: Senior Pricing Data Analyst (TH Group)
100% Python-computed data audit, control totals verification,
channel pricing analysis, and deep-dive discount diagnostics.
"""

import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def resolve_data_dir() -> Path:
    """Resolve datasets/ directory if present; fallback to workspace root."""
    base_dir = Path(__file__).resolve().parent
    datasets_dir = base_dir / "datasets"
    if (datasets_dir / "thtruemilk_regional_sales.csv").exists():
        return datasets_dir
    if (base_dir / "thtruemilk_regional_sales.csv").exists():
        return base_dir
    raise FileNotFoundError(
        "Không tìm thấy tệp dữ liệu trong thư mục 'datasets/' hoặc thư mục gốc."
    )


def df_to_markdown(df: pd.DataFrame, alignments: list[str] | None = None) -> str:
    """Render a DataFrame as a clean GitHub-Flavored Markdown table without external dependencies."""
    headers = [str(col) for col in df.columns]
    if alignments is None:
        alignments = ["---"] * len(headers)

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(alignments) + " |",
    ]
    for _, row in df.iterrows():
        cells = [str(val) for val in row.tolist()]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def detect_outliers_iqr(series: pd.Series) -> dict:
    """Detect outliers using 1.5*IQR and Z-score (|z| > 3), plus non-positive checks."""
    s = series.dropna()
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    iqr_outliers = int(((s < lower) | (s > upper)).sum())

    std = s.std(ddof=1)
    if std > 0:
        z_outliers = int((((s - s.mean()).abs() / std) > 3).sum())
    else:
        z_outliers = 0

    non_pos = int((s <= 0).sum())
    return {
        "Min": s.min(),
        "Q1": q1,
        "Median": s.median(),
        "Q3": q3,
        "Max": s.max(),
        "IQR_Lower": lower,
        "IQR_Upper": upper,
        "IQR_Outliers": iqr_outliers,
        "Z3_Outliers": z_outliers,
        "NonPositive_Count": non_pos,
    }


def main():
    base_dir = Path(__file__).resolve().parent
    data_dir = resolve_data_dir()
    output_dir = base_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    sales_path = data_dir / "thtruemilk_regional_sales.csv"
    master_path = data_dir / "thtruemilk_product_master.csv"
    dict_path = data_dir / "DATA_DICTIONARY.md"

    print("=" * 90)
    print("TH TRUE MILK - PHÂN TÍCH CHÍNH SÁCH GIÁ & BIÊN LỢI NHUẬN THEO KÊNH PHÂN PHỐI")
    print("=" * 90)
    print(f"Nguồn dữ liệu thực tế: {data_dir}")
    print(f"Thư mục đầu ra       : {output_dir}\n")

    # =========================================================================
    # BƯỚC 1 - TIỀN KIỂM ĐỊNH DỮ LIỆU (DATA AUDIT)
    # =========================================================================
    print("## BƯỚC 1 - TIỀN KIỂM ĐỊNH DỮ LIỆU (DATA AUDIT)\n")

    # 1.1 Đọc DATA_DICTIONARY.md và 2 tệp CSV
    dict_exists = dict_path.exists()
    dict_text = dict_path.read_text(encoding="utf-8") if dict_exists else ""
    print(f"Đã đọc `DATA_DICTIONARY.md`: {'Thành công' if dict_exists else 'Không tìm thấy'} "
          f"({len(dict_text.splitlines())} dòng).\n")

    sales_df = pd.read_csv(sales_path)
    master_df = pd.read_csv(master_path)

    # 1.2 Tổng quan Schema & Đối chiếu DATA_DICTIONARY
    overview_rows = [
        {
            "Tệp dữ liệu": "thtruemilk_regional_sales.csv",
            "Số dòng thực tế": f"{len(sales_df):,}",
            "Số dòng chuẩn (Dictionary)": "360",
            "Số cột": str(sales_df.shape[1]),
            "Tổng ô NULL/NaN": f"{int(sales_df.isna().sum().sum())} ({sales_df.isna().mean().mean() * 100:.2f}%)",
            "Trùng toàn dòng": str(int(sales_df.duplicated().sum())),
            "Trùng khóa chính": f"Record_ID: {int(sales_df['Record_ID'].duplicated().sum())}",
            "Trạng thái": "PASS" if (len(sales_df) == 360 and sales_df.isna().sum().sum() == 0 and sales_df.duplicated().sum() == 0) else "CHECK",
        },
        {
            "Tệp dữ liệu": "thtruemilk_product_master.csv",
            "Số dòng thực tế": f"{len(master_df):,}",
            "Số dòng chuẩn (Dictionary)": "25",
            "Số cột": str(master_df.shape[1]),
            "Tổng ô NULL/NaN": f"{int(master_df.isna().sum().sum())} ({master_df.isna().mean().mean() * 100:.2f}%)",
            "Trùng toàn dòng": str(int(master_df.duplicated().sum())),
            "Trùng khóa chính": f"SKU: {int(master_df['SKU'].duplicated().sum())}",
            "Trạng thái": "PASS" if (len(master_df) == 25 and master_df.isna().sum().sum() == 0 and master_df.duplicated().sum() == 0) else "CHECK",
        },
    ]
    overview_df = pd.DataFrame(overview_rows)
    print("### 1.1 Tổng quan đối chiếu Schema & Toàn vẹn dữ liệu\n")
    print(df_to_markdown(overview_df, [":---", "---:", "---:", "---:", "---:", "---:", ":---", ":---:"]))
    print()

    # Chi tiết kiểu dữ liệu & tỷ lệ khuyết thiếu cho từng bảng
    def build_schema_table(df: pd.DataFrame) -> pd.DataFrame:
        rows = []
        for col in df.columns:
            null_cnt = int(df[col].isna().sum())
            null_pct = df[col].isna().mean() * 100
            rows.append({
                "Cột": col,
                "Kiểu dữ liệu": str(df[col].dtype),
                "Giá trị duy nhất": str(int(df[col].nunique(dropna=True))),
                "NULL/NaN": str(null_cnt),
                "Tỷ lệ NULL (%)": f"{null_pct:.2f}%",
            })
        return pd.DataFrame(rows)

    print("### 1.2 Chi tiết Schema - `thtruemilk_regional_sales.csv`\n")
    print(df_to_markdown(build_schema_table(sales_df), [":---", ":---", "---:", "---:", "---:"]))
    print()

    print("### 1.3 Chi tiết Schema - `thtruemilk_product_master.csv`\n")
    print(df_to_markdown(build_schema_table(master_df), [":---", ":---", "---:", "---:", "---:"]))
    print()

    # Kiểm tra trùng tổ hợp nghiệp vụ & phân bố chiều dữ liệu
    combo_dups = int(sales_df.duplicated(subset=["Region", "Sales_Channel", "Product_SKU"]).sum())
    print("### 1.4 Kiểm tra phân bố chiều dữ liệu & trùng lặp tổ hợp\n")
    print(f"- Số vùng (`Region`): {sales_df['Region'].nunique()} -> {sorted(sales_df['Region'].unique().tolist())}")
    print(f"- Số kênh (`Sales_Channel`): {sales_df['Sales_Channel'].nunique()} -> {sorted(sales_df['Sales_Channel'].unique().tolist())}")
    print(f"- Số SKU trong bảng bán hàng (`Product_SKU`): {sales_df['Product_SKU'].nunique()} / {master_df['SKU'].nunique()} SKU trong bảng master")
    missing_skus_in_sales = sorted(set(master_df["SKU"]) - set(sales_df["Product_SKU"]))
    unmatched_skus_in_sales = sorted(set(sales_df["Product_SKU"]) - set(master_df["SKU"]))
    print(f"- SKU trong sales không có trong master: {len(unmatched_skus_in_sales)} ({unmatched_skus_in_sales})")
    print(f"- SKU trong master chưa phát sinh trong sales: {len(missing_skus_in_sales)} ({missing_skus_in_sales})")
    print(f"- Số bản ghi trùng tổ hợp `(Region, Sales_Channel, Product_SKU)`: {combo_dups}")
    print(f"- Ghi chú số bản ghi trên mỗi tổ hợp `(Region, Sales_Channel, Product_SKU)`: "
          f"min={sales_df.groupby(['Region', 'Sales_Channel', 'Product_SKU']).size().min()}, "
          f"max={sales_df.groupby(['Region', 'Sales_Channel', 'Product_SKU']).size().max()}\n")

    # 1.5 Kiểm tra ngoại lai / bất thường ở các cột giá và sản lượng
    outlier_specs = [
        ("regional_sales", sales_df, "Prior_Volume"),
        ("regional_sales", sales_df, "Current_Volume"),
        ("regional_sales", sales_df, "Volume_Cases"),
        ("regional_sales", sales_df, "Prior_Price"),
        ("regional_sales", sales_df, "Current_Price"),
        ("product_master", master_df, "Std_Cost"),
        ("product_master", master_df, "Base_Price"),
        ("product_master", master_df, "Actual_Avg_Price"),
    ]
    outlier_rows = []
    for tbl_name, df_ref, col in outlier_specs:
        stats = detect_outliers_iqr(df_ref[col])
        outlier_rows.append({
            "Bảng": tbl_name,
            "Cột": col,
            "Min": f"{stats['Min']:,.0f}",
            "Median": f"{stats['Median']:,.0f}",
            "Max": f"{stats['Max']:,.0f}",
            "Giá trị <= 0": str(stats["NonPositive_Count"]),
            "Ngoại lai IQR (1.5x)": str(stats["IQR_Outliers"]),
            "Ngoại lai Z-score (|z|>3)": str(stats["Z3_Outliers"]),
        })
    outlier_df = pd.DataFrame(outlier_rows)
    print("### 1.5 Kiểm tra giá trị ngoại lai & bất thường (Giá và Sản lượng)\n")
    print(df_to_markdown(outlier_df, [":---", ":---", "---:", "---:", "---:", "---:", "---:", "---:"]))
    print()

    # Kiểm tra logic nghiệp vụ bổ sung trên sales_df
    vol_mismatch = int((sales_df["Current_Volume"] != sales_df["Volume_Cases"]).sum())
    rev_prior_calc = sales_df["Prior_Volume"] * sales_df["Prior_Price"] / 1_000_000.0
    rev_curr_calc = sales_df["Current_Volume"] * sales_df["Current_Price"] / 1_000_000.0
    prior_rev_diff_cnt = int(((sales_df["Prior_Revenue"] - rev_prior_calc).abs() > 0.01).sum())
    curr_rev_diff_cnt = int(((sales_df["Current_Revenue"] - rev_curr_calc).abs() > 0.01).sum())
    var_diff_cnt = int(((sales_df["Revenue_Variance"] - (sales_df["Current_Revenue"] - sales_df["Prior_Revenue"])).abs() > 0.01).sum())
    price_above_prior = int((sales_df["Current_Price"] > sales_df["Prior_Price"]).sum())

    print("### 1.6 Kiểm tra tính nhất quán nghiệp vụ (Business Logic Checks)\n")
    print(f"- Số dòng `Current_Volume != Volume_Cases`: {vol_mismatch}")
    print(f"- Số dòng `|Prior_Revenue - Prior_Volume * Prior_Price / 1e6| > 0.01`: {prior_rev_diff_cnt} "
          f"(chênh lệch tuyệt đối lớn nhất: {(sales_df['Prior_Revenue'] - rev_prior_calc).abs().max():.4f} triệu VNĐ)")
    print(f"- Số dòng `|Current_Revenue - Current_Volume * Current_Price / 1e6| > 0.01`: {curr_rev_diff_cnt} "
          f"(chênh lệch tuyệt đối lớn nhất: {(sales_df['Current_Revenue'] - rev_curr_calc).abs().max():.4f} triệu VNĐ)")
    print(f"- Số dòng `|Revenue_Variance - (Current_Revenue - Prior_Revenue)| > 0.01`: {var_diff_cnt}")
    print(f"- Số dòng có `Current_Price > Prior_Price` (giá bán thực tế cao hơn kỳ trước): {price_above_prior} / {len(sales_df)}\n")

    # 1.7 Xác nhận 5 chỉ số đối soát chuẩn (Control Totals)
    ct_prior_rev = float(sales_df["Prior_Revenue"].sum())
    ct_curr_rev = float(sales_df["Current_Revenue"].sum())
    ct_rev_var = float(sales_df["Revenue_Variance"].sum())
    ct_curr_vol = int(sales_df["Current_Volume"].sum())
    ct_oos_mean = float(sales_df["OOS_Rate_Pct"].mean())

    control_specs = [
        ("SUM(Prior_Revenue)", ct_prior_rev, 100000.00, "triệu VNĐ", 2),
        ("SUM(Current_Revenue)", ct_curr_rev, 91500.00, "triệu VNĐ", 2),
        ("SUM(Revenue_Variance)", ct_rev_var, -8500.00, "triệu VNĐ", 2),
        ("SUM(Current_Volume)", float(ct_curr_vol), 255741.0, "thùng", 0),
        ("MEAN(OOS_Rate_Pct)", ct_oos_mean, 6.83, "%", 2),
    ]

    ct_csv_rows = []
    ct_md_rows = []
    for metric, actual, target, unit, decimals in control_specs:
        rounded_actual = round(actual, decimals)
        diff = actual - target
        passed = abs(rounded_actual - target) < 1e-9
        status = "PASS" if passed else "FAIL"

        ct_csv_rows.append({
            "Metric": metric,
            "Calculated_Value": round(actual, 6),
            "Target_Value": target,
            "Difference": round(diff, 6),
            "Unit": unit,
            "Status": status,
        })

        if decimals == 0:
            actual_str = f"{int(round(actual)):,} {unit}"
            target_str = f"{int(target):,} {unit}"
            diff_str = f"{diff:+,.0f}"
        else:
            actual_str = f"{actual:,.{decimals}f} {unit}"
            target_str = f"{target:,.{decimals}f} {unit}"
            diff_str = f"{diff:+,.4f}"

        ct_md_rows.append({
            "Chỉ số": metric,
            "Giá trị tính được": actual_str,
            "Chuẩn đề bài": target_str,
            "Chênh lệch": diff_str,
            "Trạng thái": status,
        })

    ct_csv_df = pd.DataFrame(ct_csv_rows)
    ct_csv_path = output_dir / "control_totals_check.csv"
    ct_csv_df.to_csv(ct_csv_path, index=False, encoding="utf-8-sig")

    print("### 1.7 Bảng đối soát 5 chỉ số chuẩn (Control Totals)\n")
    print(df_to_markdown(pd.DataFrame(ct_md_rows), [":---", "---:", "---:", "---:", ":---:"]))
    print(f"\n-> Đã lưu bảng kiểm tra Control Totals tại: `{ct_csv_path}`\n")

    # =========================================================================
    # BƯỚC 2 - NỐI BẢNG & TÍNH TOÁN CHÍNH SÁCH GIÁ THEO KÊNH
    # =========================================================================
    print("## BƯỚC 2 - NỐI BẢNG & TÍNH TOÁN CHÍNH SÁCH GIÁ THEO KÊNH\n")

    # 2.1 LEFT JOIN sales với master (chỉ giữ Std_Cost, Base_Price, Margin, Target_Margin_Pct)
    master_cols = ["SKU", "Std_Cost", "Base_Price", "Margin", "Target_Margin_Pct"]
    merged_df = sales_df.merge(
        master_df[master_cols],
        how="left",
        left_on="Product_SKU",
        right_on="SKU",
        validate="many_to_one",
    )

    row_count_ok = len(merged_df) == len(sales_df) == 360
    join_nulls = int(merged_df[["Std_Cost", "Base_Price", "Margin", "Target_Margin_Pct"]].isna().sum().sum())
    price_below_cost = int((merged_df["Current_Price"] < merged_df["Std_Cost"]).sum())
    price_above_base = int((merged_df["Current_Price"] > merged_df["Base_Price"]).sum())
    prior_ne_base = int((merged_df["Prior_Price"] != merged_df["Base_Price"]).sum())

    print("### 2.1 Kiểm tra kết quả LEFT JOIN\n")
    print(f"- Số dòng trước khi join: {len(sales_df)}")
    print(f"- Số dòng sau khi join : {len(merged_df)} -> Trạng thái không nhân bản dòng: {'PASS' if row_count_ok else 'FAIL'}")
    print(f"- Số giá trị NULL trên các cột master sau join: {join_nulls} -> {'PASS' if join_nulls == 0 else 'FAIL'}")
    print(f"- Kiểm tra `Prior_Price != Base_Price`: {prior_ne_base} dòng")
    print(f"- Kiểm tra `Current_Price < Std_Cost` (bán dưới giá vốn): {price_below_cost} dòng")
    print(f"- Kiểm tra `Current_Price > Base_Price` (bán cao hơn giá niêm yết): {price_above_base} dòng\n")

    # 2.2 Tính các chỉ số ở cấp dòng
    merged_df["Price_Discount_Pct"] = (
        (merged_df["Base_Price"] - merged_df["Current_Price"]) / merged_df["Base_Price"]
    ) * 100.0
    merged_df["Price_Change_VND"] = merged_df["Current_Price"] - merged_df["Prior_Price"]
    merged_df["Price_Change_Pct"] = (
        (merged_df["Current_Price"] - merged_df["Prior_Price"]) / merged_df["Prior_Price"]
    ) * 100.0
    merged_df["Actual_Margin_Pct"] = (
        (merged_df["Current_Price"] - merged_df["Std_Cost"]) / merged_df["Current_Price"]
    ) * 100.0
    merged_df["Margin_Gap_Pct"] = merged_df["Actual_Margin_Pct"] - merged_df["Target_Margin_Pct"]

    # Đối chiếu thêm với cột Actual_Margin_% sẵn có trong file nguồn (nếu có chênh lệch)
    margin_col_diff = (merged_df["Actual_Margin_Pct"] - merged_df["Actual_Margin_%"]).abs()
    print("### 2.2 Kiểm tra nhất quán chỉ số cấp dòng (Row-level Metrics)\n")
    print(f"- `Price_Discount_Pct`: min={merged_df['Price_Discount_Pct'].min():.2f}%, "
          f"mean={merged_df['Price_Discount_Pct'].mean():.2f}%, max={merged_df['Price_Discount_Pct'].max():.2f}%")
    print(f"- `Price_Change_VND`: min={merged_df['Price_Change_VND'].min():,.0f}, "
          f"mean={merged_df['Price_Change_VND'].mean():,.2f}, max={merged_df['Price_Change_VND'].max():,.0f}")
    print(f"- `Actual_Margin_Pct`: min={merged_df['Actual_Margin_Pct'].min():.2f}%, "
          f"mean={merged_df['Actual_Margin_Pct'].mean():.2f}%, max={merged_df['Actual_Margin_Pct'].max():.2f}%")
    print(f"- `Margin_Gap_Pct`: min={merged_df['Margin_Gap_Pct'].min():.2f} pp, "
          f"mean={merged_df['Margin_Gap_Pct'].mean():.2f} pp, max={merged_df['Margin_Gap_Pct'].max():.2f} pp")
    print(f"- So sánh `Actual_Margin_Pct` (tính từ `(Current_Price - Std_Cost)/Current_Price`) với cột có sẵn `Actual_Margin_%`: "
          f"chênh lệch bình quân = {margin_col_diff.mean():.2f} điểm % (lớn nhất = {margin_col_diff.max():.2f} điểm %)\n")

    # 2.3 Tổng hợp bảng phân tích theo Sales_Channel
    channel_order = ["TH True Mart", "Modern Trade (MT)", "General Trade (GT)"]
    channel_rows = []
    for ch in channel_order:
        grp = merged_df[merged_df["Sales_Channel"] == ch]
        if grp.empty:
            continue
        vol = grp["Current_Volume"]
        vol_sum = int(vol.sum())
        prior_rev = float(grp["Prior_Revenue"].sum())
        curr_rev = float(grp["Current_Revenue"].sum())
        rev_var = float(grp["Revenue_Variance"].sum())
        rev_var_pct = (rev_var / prior_rev) * 100.0 if prior_rev != 0 else np.nan

        mean_disc = float(grp["Price_Discount_Pct"].mean())
        w_disc = float(np.average(grp["Price_Discount_Pct"], weights=vol))

        mean_chg_vnd = float(grp["Price_Change_VND"].mean())
        mean_chg_pct = float(grp["Price_Change_Pct"].mean())
        w_chg_vnd = float(np.average(grp["Price_Change_VND"], weights=vol))
        w_chg_pct = float(np.average(grp["Price_Change_Pct"], weights=vol))

        mean_act_margin = float(grp["Actual_Margin_Pct"].mean())
        mean_tgt_margin = float(grp["Target_Margin_Pct"].mean())
        mean_margin_gap = float(grp["Margin_Gap_Pct"].mean())
        w_act_margin = float(np.average(grp["Actual_Margin_Pct"], weights=vol))
        mean_oos = float(grp["OOS_Rate_Pct"].mean())

        channel_rows.append({
            "Sales_Channel": ch,
            "Record_Count": int(len(grp)),
            "Current_Volume": vol_sum,
            "Prior_Revenue": round(prior_rev, 4),
            "Current_Revenue": round(curr_rev, 4),
            "Revenue_Variance": round(rev_var, 4),
            "Revenue_Variance_Pct": round(rev_var_pct, 4),
            "Mean_Price_Discount_Pct": round(mean_disc, 4),
            "Weighted_Price_Discount_Pct": round(w_disc, 4),
            "Mean_Price_Change_VND": round(mean_chg_vnd, 2),
            "Mean_Price_Change_Pct": round(mean_chg_pct, 4),
            "Weighted_Price_Change_VND": round(w_chg_vnd, 2),
            "Weighted_Price_Change_Pct": round(w_chg_pct, 4),
            "Mean_Actual_Margin_Pct": round(mean_act_margin, 4),
            "Mean_Target_Margin_Pct": round(mean_tgt_margin, 4),
            "Mean_Margin_Gap_Pct": round(mean_margin_gap, 4),
            "Weighted_Actual_Margin_Pct": round(w_act_margin, 4),
            "Mean_OOS_Rate_Pct": round(mean_oos, 4),
        })

    # Thêm bất kỳ kênh phát sinh ngoài danh sách chuẩn (phòng ngừa)
    for ch in merged_df["Sales_Channel"].unique():
        if ch not in channel_order:
            raise ValueError(f"Phát hiện kênh bán hàng ngoài danh mục dự kiến: {ch}")

    channel_summary_df = pd.DataFrame(channel_rows)

    # Lưu output/channel_pricing_summary.csv (3 dòng kênh thuần để dễ tái sử dụng và tổng hợp)
    channel_csv_path = output_dir / "channel_pricing_summary.csv"
    channel_summary_df.to_csv(channel_csv_path, index=False, encoding="utf-8-sig")

    # Tạo dòng Tổng toàn mạng lưới cho hiển thị Markdown
    total_vol = int(merged_df["Current_Volume"].sum())
    total_prior_rev = float(merged_df["Prior_Revenue"].sum())
    total_curr_rev = float(merged_df["Current_Revenue"].sum())
    total_rev_var = float(merged_df["Revenue_Variance"].sum())
    total_rev_var_pct = (total_rev_var / total_prior_rev) * 100.0
    total_mean_disc = float(merged_df["Price_Discount_Pct"].mean())
    total_w_disc = float(np.average(merged_df["Price_Discount_Pct"], weights=merged_df["Current_Volume"]))
    total_mean_chg_vnd = float(merged_df["Price_Change_VND"].mean())
    total_mean_chg_pct = float(merged_df["Price_Change_Pct"].mean())
    total_mean_act_margin = float(merged_df["Actual_Margin_Pct"].mean())
    total_mean_tgt_margin = float(merged_df["Target_Margin_Pct"].mean())
    total_mean_margin_gap = float(merged_df["Margin_Gap_Pct"].mean())

    md_channel_rows = []
    for _, r in channel_summary_df.iterrows():
        md_channel_rows.append({
            "Sales_Channel": r["Sales_Channel"],
            "Bản ghi": f"{int(r['Record_Count']):,}",
            "Sản lượng (thùng)": f"{int(r['Current_Volume']):,}",
            "DT Kỳ trước (tr.VNĐ)": f"{r['Prior_Revenue']:,.2f}",
            "DT Kỳ này (tr.VNĐ)": f"{r['Current_Revenue']:,.2f}",
            "Chênh lệch DT (tr.VNĐ)": f"{r['Revenue_Variance']:+,.2f} ({r['Revenue_Variance_Pct']:+.2f}%)",
            "Mean Discount (%)": f"{r['Mean_Price_Discount_Pct']:.2f}%",
            "Weighted Discount (%)": f"{r['Weighted_Price_Discount_Pct']:.2f}%",
            "Mean ΔGiá (VNĐ)": f"{r['Mean_Price_Change_VND']:+,.0f}",
            "Mean ΔGiá (%)": f"{r['Mean_Price_Change_Pct']:+.2f}%",
            "Actual Margin (%)": f"{r['Mean_Actual_Margin_Pct']:.2f}%",
            "Target Margin (%)": f"{r['Mean_Target_Margin_Pct']:.2f}%",
            "Margin Gap (pp)": f"{r['Mean_Margin_Gap_Pct']:+.2f}",
        })
    md_channel_rows.append({
        "Sales_Channel": "**TỔNG / BÌNH QUÂN TOÀN MẠNG**",
        "Bản ghi": f"**{len(merged_df):,}**",
        "Sản lượng (thùng)": f"**{total_vol:,}**",
        "DT Kỳ trước (tr.VNĐ)": f"**{total_prior_rev:,.2f}**",
        "DT Kỳ này (tr.VNĐ)": f"**{total_curr_rev:,.2f}**",
        "Chênh lệch DT (tr.VNĐ)": f"**{total_rev_var:+,.2f} ({total_rev_var_pct:+.2f}%)**",
        "Mean Discount (%)": f"**{total_mean_disc:.2f}%**",
        "Weighted Discount (%)": f"**{total_w_disc:.2f}%**",
        "Mean ΔGiá (VNĐ)": f"**{total_mean_chg_vnd:+,.0f}**",
        "Mean ΔGiá (%)": f"**{total_mean_chg_pct:+.2f}%**",
        "Actual Margin (%)": f"**{total_mean_act_margin:.2f}%**",
        "Target Margin (%)": f"**{total_mean_tgt_margin:.2f}%**",
        "Margin Gap (pp)": f"**{total_mean_margin_gap:+.2f}**",
    })

    print("### 2.3 Bảng tổng hợp chính sách giá & biên lợi nhuận theo Kênh bán hàng\n")
    print(df_to_markdown(
        pd.DataFrame(md_channel_rows),
        [":---"] + ["---:"] * 12,
    ))
    print(f"\n-> Đã lưu bảng tổng hợp theo kênh tại: `{channel_csv_path}`\n")

    # 2.4 Đối soát lại tổng bảng theo kênh với Control Totals toàn mạng lưới
    sum_ch_vol = int(channel_summary_df["Current_Volume"].sum())
    sum_ch_prior = float(channel_summary_df["Prior_Revenue"].sum())
    sum_ch_curr = float(channel_summary_df["Current_Revenue"].sum())
    sum_ch_var = float(channel_summary_df["Revenue_Variance"].sum())

    recon_specs = [
        ("SUM(Prior_Revenue)", sum_ch_prior, ct_prior_rev, "triệu VNĐ", 2),
        ("SUM(Current_Revenue)", sum_ch_curr, ct_curr_rev, "triệu VNĐ", 2),
        ("SUM(Revenue_Variance)", sum_ch_var, ct_rev_var, "triệu VNĐ", 2),
        ("SUM(Current_Volume)", float(sum_ch_vol), float(ct_curr_vol), "thùng", 0),
    ]
    recon_rows = []
    for metric, ch_val, ct_val, unit, dec in recon_specs:
        diff = ch_val - ct_val
        passed = abs(round(ch_val, dec) - round(ct_val, dec)) < 1e-9
        recon_rows.append({
            "Chỉ số đối soát": metric,
            "Tổng từ bảng Kênh": f"{int(round(ch_val)):,} {unit}" if dec == 0 else f"{ch_val:,.{dec}f} {unit}",
            "Control Total toàn mạng": f"{int(round(ct_val)):,} {unit}" if dec == 0 else f"{ct_val:,.{dec}f} {unit}",
            "Chênh lệch": f"{diff:+,.0f}" if dec == 0 else f"{diff:+,.6f}",
            "Trạng thái": "PASS" if passed else "FAIL",
        })
    print("### 2.4 Kiểm tra khớp nối bảng tổng hợp Kênh với Control Totals toàn mạng lưới\n")
    print(df_to_markdown(pd.DataFrame(recon_rows), [":---", "---:", "---:", "---:", ":---:"]))
    print()

    # 2.5 Phân tích sâu: Kênh chịu áp lực giảm giá lớn nhất -> Top 3 SKU & Top 3 Khu vực (Region)
    pressure_row = channel_summary_df.sort_values(
        by="Weighted_Price_Discount_Pct", ascending=False
    ).iloc[0]
    pressure_channel = pressure_row["Sales_Channel"]
    ch_df = merged_df[merged_df["Sales_Channel"] == pressure_channel].copy()

    print("### 2.5 Phân tích sâu - Kênh chịu áp lực giảm giá lớn nhất\n")
    print(f"- **Kênh chịu áp lực giảm giá lớn nhất**: `{pressure_channel}`")
    print(f"  - `Mean_Price_Discount_Pct`: **{pressure_row['Mean_Price_Discount_Pct']:.2f}%**")
    print(f"  - `Weighted_Price_Discount_Pct`: **{pressure_row['Weighted_Price_Discount_Pct']:.2f}%**")
    print(f"  - `Mean_Price_Change_VND`: **{pressure_row['Mean_Price_Change_VND']:+,.2f} VNĐ** ({pressure_row['Mean_Price_Change_Pct']:+.2f}%)")
    print(f"  - `Revenue_Variance`: **{pressure_row['Revenue_Variance']:+,.2f} triệu VNĐ** ({pressure_row['Revenue_Variance_Pct']:+.2f}%)")
    print(f"  - `Mean_Margin_Gap_Pct`: **{pressure_row['Mean_Margin_Gap_Pct']:+.2f} điểm %**\n")

    # (a) Top 3 SKU có mức chiết khấu sâu nhất trong kênh chịu áp lực lớn nhất (tổng hợp theo SKU)
    sku_agg_rows = []
    for (sku, prod_name, cat), g in ch_df.groupby(["Product_SKU", "Product_Name", "Category"]):
        sku_agg_rows.append({
            "Product_SKU": sku,
            "Product_Name": prod_name,
            "Category": cat,
            "Records": len(g),
            "Current_Volume": int(g["Current_Volume"].sum()),
            "Revenue_Variance": float(g["Revenue_Variance"].sum()),
            "Base_Price": float(g["Base_Price"].iloc[0]),
            "Mean_Current_Price": float(g["Current_Price"].mean()),
            "Mean_Price_Discount_Pct": float(g["Price_Discount_Pct"].mean()),
            "Weighted_Price_Discount_Pct": float(np.average(g["Price_Discount_Pct"], weights=g["Current_Volume"])),
            "Mean_Margin_Gap_Pct": float(g["Margin_Gap_Pct"].mean()),
        })
    sku_agg_df = pd.DataFrame(sku_agg_rows).sort_values(
        by="Weighted_Price_Discount_Pct", ascending=False
    )

    top3_sku_w = sku_agg_df.head(3).copy()
    top3_sku_md = pd.DataFrame([
        {
            "Hạng": str(i + 1),
            "SKU": r["Product_SKU"],
            "Tên sản phẩm": r["Product_Name"],
            "Ngành hàng": r["Category"],
            "Sản lượng (thùng)": f"{int(r['Current_Volume']):,}",
            "Giá gốc (VNĐ)": f"{r['Base_Price']:,.0f}",
            "Giá thực tế TB (VNĐ)": f"{r['Mean_Current_Price']:,.0f}",
            "Mean Discount (%)": f"{r['Mean_Price_Discount_Pct']:.2f}%",
            "Weighted Discount (%)": f"{r['Weighted_Price_Discount_Pct']:.2f}%",
            "Margin Gap (pp)": f"{r['Mean_Margin_Gap_Pct']:+.2f}",
            "Chênh lệch DT (tr.VNĐ)": f"{r['Revenue_Variance']:+,.2f}",
        }
        for i, (_, r) in enumerate(top3_sku_w.iterrows())
    ])
    print(f"#### A. Top 3 SKU có mức chiết khấu sâu nhất trong kênh `{pressure_channel}` (xếp theo Weighted Discount %)\n")
    print(df_to_markdown(top3_sku_md, [":---:", ":---", ":---", ":---", "---:", "---:", "---:", "---:", "---:", "---:", "---:"]))
    print()

    # Cũng hiển thị Top 3 bản ghi chi tiết (Region x SKU) có Price_Discount_Pct sâu nhất trong kênh
    top3_rec = ch_df.sort_values(by=["Price_Discount_Pct", "Revenue_Variance"], ascending=[False, True]).head(3)
    top3_rec_md = pd.DataFrame([
        {
            "Hạng": str(i + 1),
            "Record_ID": r["Record_ID"],
            "Khu vực": r["Region"],
            "SKU": r["Product_SKU"],
            "Tên sản phẩm": r["Product_Name"],
            "Sản lượng (thùng)": f"{int(r['Current_Volume']):,}",
            "Giá gốc (VNĐ)": f"{r['Base_Price']:,.0f}",
            "Giá thực tế (VNĐ)": f"{r['Current_Price']:,.0f}",
            "Price_Discount_Pct": f"{r['Price_Discount_Pct']:.2f}%",
            "Margin Gap (pp)": f"{r['Margin_Gap_Pct']:+.2f}",
            "Diagnostic_Flag": r["Diagnostic_Flag"],
        }
        for i, (_, r) in enumerate(top3_rec.iterrows())
    ])
    print(f"#### B. Top 3 bản ghi chi tiết (Khu vực × SKU) có mức chiết khấu sâu nhất trong kênh `{pressure_channel}`\n")
    print(df_to_markdown(top3_rec_md, [":---:", ":---", ":---", ":---", ":---", "---:", "---:", "---:", "---:", "---:", ":---"]))
    print()

    # (b) Xếp hạng Khu vực (Region) theo mức chiết khấu trong kênh chịu áp lực lớn nhất (Top 3 trên tổng 4 vùng)
    reg_agg_rows = []
    for reg, g in ch_df.groupby("Region"):
        reg_agg_rows.append({
            "Region": reg,
            "Records": len(g),
            "Current_Volume": int(g["Current_Volume"].sum()),
            "Prior_Revenue": float(g["Prior_Revenue"].sum()),
            "Current_Revenue": float(g["Current_Revenue"].sum()),
            "Revenue_Variance": float(g["Revenue_Variance"].sum()),
            "Revenue_Variance_Pct": (float(g["Revenue_Variance"].sum()) / float(g["Prior_Revenue"].sum())) * 100.0,
            "Mean_Price_Discount_Pct": float(g["Price_Discount_Pct"].mean()),
            "Weighted_Price_Discount_Pct": float(np.average(g["Price_Discount_Pct"], weights=g["Current_Volume"])),
            "Mean_Price_Change_VND": float(g["Price_Change_VND"].mean()),
            "Mean_Actual_Margin_Pct": float(g["Actual_Margin_Pct"].mean()),
            "Mean_Margin_Gap_Pct": float(g["Margin_Gap_Pct"].mean()),
        })
    reg_agg_df = pd.DataFrame(reg_agg_rows).sort_values(
        by="Weighted_Price_Discount_Pct", ascending=False
    )

    top3_reg_md = pd.DataFrame([
        {
            "Hạng": str(i + 1),
            "Khu vực (Region)": r["Region"],
            "Bản ghi": str(int(r["Records"])),
            "Sản lượng (thùng)": f"{int(r['Current_Volume']):,}",
            "DT Kỳ trước (tr.VNĐ)": f"{r['Prior_Revenue']:,.2f}",
            "DT Kỳ này (tr.VNĐ)": f"{r['Current_Revenue']:,.2f}",
            "Chênh lệch DT (tr.VNĐ)": f"{r['Revenue_Variance']:+,.2f} ({r['Revenue_Variance_Pct']:+.2f}%)",
            "Mean Discount (%)": f"{r['Mean_Price_Discount_Pct']:.2f}%",
            "Weighted Discount (%)": f"{r['Weighted_Price_Discount_Pct']:.2f}%",
            "Mean ΔGiá (VNĐ)": f"{r['Mean_Price_Change_VND']:+,.0f}",
            "Margin Gap (pp)": f"{r['Mean_Margin_Gap_Pct']:+.2f}",
        }
        for i, (_, r) in enumerate(reg_agg_df.head(3).iterrows())
    ])
    print(f"#### C. Top 3 Khu vực (`Region`) có mức chiết khấu sâu nhất trong kênh `{pressure_channel}`\n")
    print(df_to_markdown(top3_reg_md, [":---:", ":---", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:", "---:"]))
    print()

    # In thêm toàn bộ 4 khu vực trong kênh chịu áp lực để tiện đối chiếu
    all_reg_note = ", ".join(
        f"{r['Region']} (Weighted={r['Weighted_Price_Discount_Pct']:.2f}%, Mean={r['Mean_Price_Discount_Pct']:.2f}%)"
        for _, r in reg_agg_df.iterrows()
    )
    print(f"*Ghi chú đối chiếu đủ 4 khu vực trong kênh `{pressure_channel}`*: {all_reg_note}\n")

    print("=" * 90)
    print("HOÀN TẤT PHÂN TÍCH - TẤT CẢ TỆP ĐẦU RA ĐÃ ĐƯỢC TẠO THÀNH CÔNG.")
    print("=" * 90)


if __name__ == "__main__":
    main()
