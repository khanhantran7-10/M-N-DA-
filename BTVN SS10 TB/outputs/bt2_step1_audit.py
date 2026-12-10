# -*- coding: utf-8 -*-
"""
BT2 - Step 1: Data Audit & Control Totals Reconciliation
Role: Forecasting Analyst - WinCommerce
Dataset: wincommerce_seasonal_sales_series.csv & DATA_DICTIONARY.md
"""

import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Ensure UTF-8 console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


BASE_DIR = Path(__file__).resolve().parent.parent
DICT_PATH = BASE_DIR / "DATA_DICTIONARY.md"
DATA_PATH = BASE_DIR / "wincommerce_seasonal_sales_series.csv"
OUT_DIR = BASE_DIR / "outputs"
CONTROL_TOTALS_OUT = OUT_DIR / "bt2_control_totals.csv"


def parse_dictionary_benchmarks(dict_text: str) -> dict:
    """Extract reference benchmarks from DATA_DICTIONARY.md for traceability."""
    benchmarks = {
        "expected_rows": 416,
        "expected_cols": 11,
        "expected_weeks": 52,
        "expected_sum_sales": 1524294,
        "expected_holiday_mean": 3781.8,
        "expected_regular_mean": 3645.9,
    }

    m_sum = re.search(r"SUM\(actual_sales_volume\)\)?:\s*\*\*([\d,]+)", dict_text)
    if m_sum:
        benchmarks["expected_sum_sales"] = int(m_sum.group(1).replace(",", ""))

    m_hol = re.search(r"is_holiday_week\s*==\s*1\):\s*\*\*([\d,]+\.\d+)", dict_text)
    if m_hol:
        benchmarks["expected_holiday_mean"] = float(m_hol.group(1).replace(",", ""))

    m_reg = re.search(r"is_holiday_week\s*==\s*0\):\s*\*\*([\d,]+\.\d+)", dict_text)
    if m_reg:
        benchmarks["expected_regular_mean"] = float(m_reg.group(1).replace(",", ""))

    return benchmarks


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 85)
    print("WINCOMMERCE FORECASTING ANALYTICS - STEP 1: DATA AUDIT & CONTROL TOTALS")
    print("=" * 85)

    # ------------------------------------------------------------------
    # 1. Read DATA_DICTIONARY.md and wincommerce_seasonal_sales_series.csv
    # ------------------------------------------------------------------
    if not DICT_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp: {DICT_PATH}")
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp: {DATA_PATH}")

    dict_text = DICT_PATH.read_text(encoding="utf-8")
    benchmarks = parse_dictionary_benchmarks(dict_text)

    df = pd.read_csv(DATA_PATH, encoding="utf-8")

    print("\n[1] ĐỌC TỆP DỮ LIỆU & TỪ ĐIỂN DỮ LIỆU")
    print(f"  - Tệp từ điển : {DICT_PATH.name} ({len(dict_text)} ký tự, {len(dict_text.splitlines())} dòng)")
    print(f"  - Tệp dữ liệu : {DATA_PATH.name}")
    print(f"  - Chỉ số trích xuất từ DATA_DICTIONARY.md: {benchmarks}")

    # ------------------------------------------------------------------
    # 2. Structural Audit Report
    # ------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("[2] BÁO CÁO KIỂM ĐỊNH CẤU TRÚC DỮ LIỆU (STRUCTURAL AUDIT)")
    print("=" * 85)

    n_rows, n_cols = df.shape
    print(f"  - Số dòng (Rows) : {n_rows} (Kỳ vọng: {benchmarks['expected_rows']}) -> {'PASS' if n_rows == benchmarks['expected_rows'] else 'FAIL'}")
    print(f"  - Số cột (Cols)  : {n_cols} (Kỳ vọng: {benchmarks['expected_cols']}) -> {'PASS' if n_cols == benchmarks['expected_cols'] else 'FAIL'}")

    # Column list, dtype, Null/NaN count & rate, unique values
    print("\n  [2.1] Danh sách cột, kiểu dữ liệu (dtype) và tỷ lệ khuyết thiếu (Null/NaN):")
    schema_rows = []
    for idx, col in enumerate(df.columns, start=1):
        null_cnt = int(df[col].isna().sum())
        null_pct = (null_cnt / n_rows) * 100.0
        n_unique = int(df[col].nunique(dropna=True))
        schema_rows.append(
            {
                "STT": idx,
                "column_name": col,
                "dtype": str(df[col].dtype),
                "non_null_count": int(df[col].notna().sum()),
                "null_count": null_cnt,
                "null_rate_pct": round(null_pct, 4),
                "n_unique": n_unique,
            }
        )
    schema_df = pd.DataFrame(schema_rows)
    print(schema_df.to_string(index=False))

    total_cells = n_rows * n_cols
    total_nulls = int(df.isna().sum().sum())
    print(f"\n  - Tổng ô khuyết thiếu toàn bảng: {total_nulls}/{total_cells} ({(total_nulls / total_cells) * 100:.4f}%)")

    # Duplicates
    full_dup_cnt = int(df.duplicated().sum())
    key_cols = ["week_id", "category_name", "store_cluster"]
    key_dup_cnt = int(df.duplicated(subset=key_cols).sum())
    print("\n  [2.2] Kiểm tra bản ghi trùng lặp (Duplicates):")
    print(f"  - Số bản ghi trùng lặp hoàn toàn (all columns)            : {full_dup_cnt}")
    print(f"  - Số bản ghi trùng khóa chính {key_cols}: {key_dup_cnt}")

    # Negative values & IQR Outliers
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    print("\n  [2.3] Kiểm tra giá trị âm & giá trị bất thường (Outliers theo quy tắc 1.5*IQR):")
    iqr_rows = []
    outlier_details = {}

    for col in numeric_cols:
        s = df[col].dropna()
        neg_cnt = int((s < 0).sum())
        zero_cnt = int((s == 0).sum())
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outlier_mask = (s < lower) | (s > upper)
        out_cnt = int(outlier_mask.sum())
        out_pct = (out_cnt / len(s)) * 100.0

        iqr_rows.append(
            {
                "column": col,
                "min": round(float(s.min()), 4),
                "Q1": round(q1, 4),
                "median": round(float(s.median()), 4),
                "Q3": round(q3, 4),
                "max": round(float(s.max()), 4),
                "IQR": round(iqr, 4),
                "lower_bound": round(lower, 4),
                "upper_bound": round(upper, 4),
                "negative_cnt": neg_cnt,
                "zero_cnt": zero_cnt,
                "iqr_outlier_cnt": out_cnt,
                "iqr_outlier_pct": round(out_pct, 2),
            }
        )
        if out_cnt > 0:
            detail_cols = list(
                dict.fromkeys(
                    ["week_id", "week_seq", "start_date", "category_name", "store_cluster", col, "is_holiday_week", "seasonal_index"]
                )
            )
            outlier_details[col] = df.loc[
                df[col].notna() & ((df[col] < lower) | (df[col] > upper)),
                detail_cols,
            ]

    iqr_df = pd.DataFrame(iqr_rows)
    print(iqr_df.to_string(index=False))

    if outlier_details:
        print("\n  [2.4] Chi tiết các cột có phát hiện Outliers theo 1.5*IQR (toàn cục):")
        for col, sub_df in outlier_details.items():
            print(f"\n    * Cột '{col}': {len(sub_df)} bản ghi nằm ngoài khoảng [lower_bound, upper_bound]")
            print(f"      - Giá trị duy nhất / min..max: {sub_df[col].min()} .. {sub_df[col].max()} (unique={sorted(sub_df[col].unique().tolist())[:10]})")
            print(f"      - Phân bố theo tuần lễ (is_holiday_week): {sub_df['is_holiday_week'].value_counts().to_dict()}")
            print("      - Top 10 bản ghi nổi bật:")
            print(sub_df.sort_values(by=[col, "week_seq"], ascending=[False, True]).head(10).to_string(index=False))
    else:
        print("\n  [2.4] Không phát hiện giá trị ngoại lai (Outliers) theo 1.5*IQR ở bất kỳ cột số nào.")

    # Extra domain & cross-column anomaly check
    print("\n  [2.4b] Kiểm tra logic nghiệp vụ & miền giá trị (Domain & Cross-column Checks):")
    promo_mismatch_1 = df[(df["promotion_active"] == 0) & (df["promotional_discount_pct"] > 0)]
    promo_mismatch_2 = df[(df["promotion_active"] == 1) & (df["promotional_discount_pct"] == 0)]
    print(f"  - Giá trị duy nhất is_holiday_week  : {sorted(df['is_holiday_week'].unique().tolist())}")
    print(f"  - Giá trị duy nhất promotion_active : {sorted(df['promotion_active'].unique().tolist())}")
    print(f"  - Giá trị duy nhất seasonal_index   : {df['seasonal_index'].value_counts().sort_index().to_dict()}")
    print(f"  - Dòng có promotion_active == 0 nhưng promotional_discount_pct > 0 : {len(promo_mismatch_1)} dòng")
    if len(promo_mismatch_1) > 0:
        print(f"    (Min..Max discount ở nhóm lệch cờ này: {promo_mismatch_1['promotional_discount_pct'].min()}% .. {promo_mismatch_1['promotional_discount_pct'].max()}%)")
    print(f"  - Dòng có promotion_active == 1 nhưng promotional_discount_pct == 0: {len(promo_mismatch_2)} dòng")

    # Group-level IQR check for actual_sales_volume (by category_name x store_cluster)
    print("\n  [2.5] Kiểm tra bổ sung Outliers cho 'actual_sales_volume' theo từng chuỗi (category_name x store_cluster):")
    grp_iqr_rows = []
    for (cat, clu), g in df.groupby(["category_name", "store_cluster"], sort=True):
        s = g["actual_sales_volume"]
        q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
        iqr = q3 - q1
        lb, ub = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outs = g[(s < lb) | (s > ub)]
        grp_iqr_rows.append(
            {
                "category_name": cat,
                "store_cluster": clu,
                "n": len(g),
                "min": int(s.min()),
                "Q1": round(q1, 1),
                "Q3": round(q3, 1),
                "max": int(s.max()),
                "lower": round(lb, 1),
                "upper": round(ub, 1),
                "outlier_cnt": len(outs),
                "outlier_weeks": ", ".join(outs["week_id"].tolist()) if len(outs) > 0 else "None",
            }
        )
    grp_iqr_df = pd.DataFrame(grp_iqr_rows)
    print(grp_iqr_df.to_string(index=False))

    # ------------------------------------------------------------------
    # 3. Time-Key & Panel Structure Audit
    # ------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("[3] KIỂM TRA CẤU TRÚC KHÓA THỜI GIAN & PANEL (52 TUẦN x 8 DÒNG/TUẦN)")
    print("=" * 85)

    week_ids = sorted(df["week_id"].unique().tolist())
    week_seqs = sorted(df["week_seq"].unique().tolist())
    expected_seqs = list(range(1, 53))
    seq_contiguous = week_seqs == expected_seqs

    start_dates = pd.to_datetime(df["start_date"])
    unique_dates = sorted(start_dates.unique())
    date_diffs = pd.Series(unique_dates).diff().dropna().dt.days.unique().tolist()

    # Check 1-to-1 mapping between week_id, week_seq, start_date
    week_map = df[["week_id", "week_seq", "start_date"]].drop_duplicates().sort_values("week_seq")
    mapping_1to1 = len(week_map) == 52 and week_map["week_id"].nunique() == 52 and week_map["start_date"].nunique() == 52

    print(f"  - Số week_id duy nhất       : {len(week_ids)} ({week_ids[0]} -> {week_ids[-1]})")
    print(f"  - Số week_seq duy nhất      : {len(week_seqs)} (min={min(week_seqs)}, max={max(week_seqs)}, liên tục 1..52: {seq_contiguous})")
    print(f"  - Khoảng thời gian start_date: {str(unique_dates[0])[:10]} -> {str(unique_dates[-1])[:10]} (bước nhảy ngày: {date_diffs})")
    print(f"  - Ánh xạ 1-1 (week_id <-> week_seq <-> start_date): {'PASS' if mapping_1to1 else 'FAIL'}")

    rows_per_week = df.groupby(["week_seq", "week_id"]).size()
    min_rpw, max_rpw = int(rows_per_week.min()), int(rows_per_week.max())
    all_8_rows = (min_rpw == 8) and (max_rpw == 8) and (len(rows_per_week) == 52)
    print(f"  - Số dòng mỗi tuần          : min={min_rpw}, max={max_rpw} (đủ 8 dòng cho cả 52 tuần: {'PASS' if all_8_rows else 'FAIL'})")

    categories = sorted(df["category_name"].unique().tolist())
    clusters = sorted(df["store_cluster"].unique().tolist())
    print(f"\n  - Danh sách ngành hàng (category_name - {len(categories)} nhóm):")
    for i, c in enumerate(categories, 1):
        print(f"      {i}. {c}")

    print(f"\n  - Danh sách cụm cửa hàng (store_cluster - {len(clusters)} cụm):")
    for i, cl in enumerate(clusters, 1):
        print(f"      {i}. {cl}")

    combo_counts = (
        df.groupby(["category_name", "store_cluster"])
        .agg(
            weeks_present=("week_seq", "nunique"),
            row_count=("week_seq", "size"),
            total_sales=("actual_sales_volume", "sum"),
            mean_sales=("actual_sales_volume", "mean"),
        )
        .reset_index()
    )
    combo_counts["mean_sales"] = combo_counts["mean_sales"].round(2)
    print(f"\n  - Bảng tổ hợp 8 dòng/tuần ({len(categories)} ngành hàng x {len(clusters)} cụm cửa hàng = {len(combo_counts)} tổ hợp):")
    print(combo_counts.to_string(index=False))

    # Verify every week has the exact same set of 8 (category_name, store_cluster) pairs
    expected_pairs = set(zip(combo_counts["category_name"], combo_counts["store_cluster"]))
    mismatched_weeks = []
    for w_seq, g in df.groupby("week_seq"):
        pairs = set(zip(g["category_name"], g["store_cluster"]))
        if pairs != expected_pairs or len(g) != 8:
            mismatched_weeks.append(w_seq)
    print(
        f"  - Xác nhận cấu trúc cân bằng 100% (mọi tuần 1..52 có đúng cùng 8 tổ hợp, không thiếu/thừa): "
        f"{'PASS' if len(mismatched_weeks) == 0 else f'FAIL ({mismatched_weeks})'}"
    )

    # Holiday week summary
    holiday_weeks = df.loc[df["is_holiday_week"] == 1, ["week_seq", "week_id", "start_date"]].drop_duplicates().sort_values("week_seq")
    regular_weeks = df.loc[df["is_holiday_week"] == 0, ["week_seq", "week_id", "start_date"]].drop_duplicates().sort_values("week_seq")
    print(f"\n  - Phân bổ tuần lễ/Tết (is_holiday_week == 1): {len(holiday_weeks)} tuần ({len(df[df['is_holiday_week'] == 1])} dòng)")
    print(f"    Các tuần lễ/Tết: {', '.join(holiday_weeks['week_id'].tolist())}")
    print(f"  - Phân bổ tuần thường (is_holiday_week == 0): {len(regular_weeks)} tuần ({len(df[df['is_holiday_week'] == 0])} dòng)")

    # ------------------------------------------------------------------
    # 4. Mandatory Reconciliation against Control Totals
    # ------------------------------------------------------------------
    print("\n" + "=" * 85)
    print("[4] ĐỐI CHIẾU CHỈ SỐ ĐỐI SOÁT CHUẨN (CONTROL TOTALS RECONCILIATION)")
    print("=" * 85)

    actual_sum_sales = int(df["actual_sales_volume"].sum())
    holiday_df = df[df["is_holiday_week"] == 1]
    regular_df = df[df["is_holiday_week"] == 0]

    actual_holiday_mean_exact = float(holiday_df["actual_sales_volume"].mean())
    actual_regular_mean_exact = float(regular_df["actual_sales_volume"].mean())

    actual_holiday_mean_1dp = round(actual_holiday_mean_exact, 1)
    actual_regular_mean_1dp = round(actual_regular_mean_exact, 1)

    checks = [
        {
            "check_id": "CT_01",
            "metric_name": "Row count (Số dòng dữ liệu)",
            "formula_or_filter": "COUNT(*)",
            "expected_value": benchmarks["expected_rows"],
            "actual_value_exact": n_rows,
            "actual_value_rounded": n_rows,
            "difference": n_rows - benchmarks["expected_rows"],
            "unit": "dòng",
            "status": "PASS" if n_rows == benchmarks["expected_rows"] else "FAIL",
        },
        {
            "check_id": "CT_02",
            "metric_name": "Column count (Số cột dữ liệu)",
            "formula_or_filter": "COUNT(columns)",
            "expected_value": benchmarks["expected_cols"],
            "actual_value_exact": n_cols,
            "actual_value_rounded": n_cols,
            "difference": n_cols - benchmarks["expected_cols"],
            "unit": "cột",
            "status": "PASS" if n_cols == benchmarks["expected_cols"] else "FAIL",
        },
        {
            "check_id": "CT_03",
            "metric_name": "Unique weeks (Số tuần chuẩn 1..52)",
            "formula_or_filter": "COUNT(DISTINCT week_seq)",
            "expected_value": benchmarks["expected_weeks"],
            "actual_value_exact": len(week_seqs),
            "actual_value_rounded": len(week_seqs),
            "difference": len(week_seqs) - benchmarks["expected_weeks"],
            "unit": "tuần",
            "status": "PASS" if (len(week_seqs) == benchmarks["expected_weeks"] and seq_contiguous and all_8_rows) else "FAIL",
        },
        {
            "check_id": "CT_04",
            "metric_name": "Tổng sản lượng toàn chuỗi",
            "formula_or_filter": "SUM(actual_sales_volume)",
            "expected_value": benchmarks["expected_sum_sales"],
            "actual_value_exact": actual_sum_sales,
            "actual_value_rounded": actual_sum_sales,
            "difference": actual_sum_sales - benchmarks["expected_sum_sales"],
            "unit": "đơn vị",
            "status": "PASS" if actual_sum_sales == benchmarks["expected_sum_sales"] else "FAIL",
        },
        {
            "check_id": "CT_05",
            "metric_name": "Trung bình tuần lễ/Tết",
            "formula_or_filter": "MEAN(actual_sales_volume) WHERE is_holiday_week == 1",
            "expected_value": benchmarks["expected_holiday_mean"],
            "actual_value_exact": round(actual_holiday_mean_exact, 6),
            "actual_value_rounded": actual_holiday_mean_1dp,
            "difference": round(actual_holiday_mean_1dp - benchmarks["expected_holiday_mean"], 4),
            "unit": "đơn vị/dòng",
            "status": "PASS" if actual_holiday_mean_1dp == benchmarks["expected_holiday_mean"] else "FAIL",
        },
        {
            "check_id": "CT_06",
            "metric_name": "Trung bình tuần thường",
            "formula_or_filter": "MEAN(actual_sales_volume) WHERE is_holiday_week == 0",
            "expected_value": benchmarks["expected_regular_mean"],
            "actual_value_exact": round(actual_regular_mean_exact, 6),
            "actual_value_rounded": actual_regular_mean_1dp,
            "difference": round(actual_regular_mean_1dp - benchmarks["expected_regular_mean"], 4),
            "unit": "đơn vị/dòng",
            "status": "PASS" if actual_regular_mean_1dp == benchmarks["expected_regular_mean"] else "FAIL",
        },
    ]

    control_df = pd.DataFrame(checks)
    print(control_df.to_string(index=False))

    overall_pass = all(c["status"] == "PASS" for c in checks)
    print(f"\n  >>> KẾT LUẬN ĐỐI SOÁT TỔNG THỂ: {'PASS (100% KHỚP CHUẨN)' if overall_pass else 'FAIL (CÓ SAI LỆCH)'}")

    # ------------------------------------------------------------------
    # 5. Export control totals CSV
    # ------------------------------------------------------------------
    control_df.to_csv(CONTROL_TOTALS_OUT, index=False, encoding="utf-8")
    print(f"\n[5] ĐÃ XUẤT BẢNG ĐỐI SOÁT RA TỆP: {CONTROL_TOTALS_OUT}")


if __name__ == "__main__":
    main()
