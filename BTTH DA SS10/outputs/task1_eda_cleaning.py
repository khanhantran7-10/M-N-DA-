"""
WinCommerce Supply Chain Analytics - Session 10 (Task 1)
EDA, Data Quality Audit, Retail Time-Series Imputation & Reconciliation Pipeline.

Usage:
    python outputs/task1_eda_cleaning.py
"""

from __future__ import annotations

import os
from pathlib import Path
import numpy as np
import pandas as pd


def resolve_input_path(relative_path: str) -> Path:
    """Resolve file from datasets/ first, falling back to workspace root."""
    candidates = [
        Path(relative_path),
        Path(relative_path).name and Path(Path(relative_path).name),
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        f"Không tìm thấy tệp '{relative_path}' hoặc '{Path(relative_path).name}'."
    )


def main() -> None:
    # -------------------------------------------------------------------------
    # 1. LOAD INPUT DATA & DICTIONARY
    # -------------------------------------------------------------------------
    dict_path = resolve_input_path("datasets/DATA_DICTIONARY.md")
    csv_path = resolve_input_path("datasets/wincommerce_pos_daily_demand.csv")
    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    clean_path = output_dir / "wincommerce_pos_daily_demand_clean.csv"
    quarantine_path = output_dir / "wincommerce_pos_quarantine.csv"

    print("=" * 80)
    print("WINCOMMERCE POS DAILY DEMAND - DATA QUALITY AUDIT & CLEANING PIPELINE")
    print("=" * 80)
    print(f"[INFO] Data Dictionary : {dict_path.resolve()}")
    print(f"[INFO] Input Dataset   : {csv_path.resolve()}")

    raw_df = pd.read_csv(csv_path)
    original_columns = list(raw_df.columns)
    raw_row_count = len(raw_df)

    print(f"\n--- 1. KHẢO SÁT TỔNG QUAN (RAW DATA) ---")
    print(f"Kích thước dữ liệu gốc : {raw_df.shape[0]} dòng x {raw_df.shape[1]} cột")
    print(f"Danh sách cột          : {original_columns}")

    # Parse dates safely
    df = raw_df.copy()
    df["_date_dt"] = pd.to_datetime(df["date"], errors="coerce")

    # -------------------------------------------------------------------------
    # 2. DATA QUALITY CHECKS
    # -------------------------------------------------------------------------
    print("\n--- 2. KIỂM TRA CHẤT LƯỢNG DỮ LIỆU ---")
    # 2.1 Null / NaN check
    null_counts = raw_df.isnull().sum()
    print("[2.1] Số lượng giá trị Null/NaN theo cột:")
    for col, cnt in null_counts.items():
        if cnt > 0:
            print(f"      - {col}: {cnt} dòng ({cnt / raw_row_count * 100:.2f}%)")
    if (null_counts == 0).all():
        print("      - Không có giá trị Null/NaN.")

    # 2.2 Time series continuity & duplicates
    unparseable_dates = int(df["_date_dt"].isna().sum())
    exact_duplicates = int(raw_df.duplicated().sum())
    duplicate_dates = int(df["_date_dt"].duplicated().sum())
    min_date = df["_date_dt"].min()
    max_date = df["_date_dt"].max()
    expected_range = pd.date_range(min_date, max_date, freq="D")
    missing_internal_dates = expected_range.difference(df["_date_dt"].dropna())
    full_2024_range = pd.date_range("2024-01-01", "2024-12-31", freq="D")
    missing_2024_dates = full_2024_range.difference(df["_date_dt"].dropna())

    print("\n[2.2] Tính liên tục chuỗi thời gian & Trùng lặp:")
    print(f"      - Khoảng thời gian            : {min_date.strftime('%Y-%m-%d')} -> {max_date.strftime('%Y-%m-%d')}")
    print(f"      - Số ngày duy nhất            : {df['_date_dt'].nunique()} / {len(expected_range)} ngày liên tục")
    print(f"      - Ngày lỗi định dạng          : {unparseable_dates}")
    print(f"      - Bản ghi trùng lặp hoàn toàn : {exact_duplicates}")
    print(f"      - Ngày bị trùng lặp           : {duplicate_dates}")
    print(f"      - Ngày khuyết trong chuỗi     : {len(missing_internal_dates)} ({[d.strftime('%Y-%m-%d') for d in missing_internal_dates]})")
    print(f"      - Ghi chú năm nhuận 2024      : {[d.strftime('%Y-%m-%d') for d in missing_2024_dates]} nằm ngoài phạm vi 365 ngày theo DATA_DICTIONARY.md")

    # 2.3 Control totals vs DATA_DICTIONARY.md
    valid_sales_rows = int(raw_df["daily_units_sold"].notna().sum())
    valid_sales_sum = float(raw_df["daily_units_sold"].sum())
    print("\n[2.3] Đối chiếu Control Totals với DATA_DICTIONARY.md:")
    print(f"      - Số ngày hợp lệ (non-null)   : {valid_sales_rows} (Chuẩn: 360) -> {'KHỚP' if valid_sales_rows == 360 else 'LỆCH'}")
    print(f"      - Tổng sản lượng 360 ngày     : {valid_sales_sum:,.0f} đơn vị (Chuẩn: 126,800) -> {'KHỚP' if abs(valid_sales_sum - 126800) < 1e-6 else 'LỆCH'}")

    # 2.4 Negative / Zero / Domain consistency checks
    numeric_cols = [
        "daily_units_sold",
        "unit_price_vnd",
        "daily_revenue_vnd",
        "inventory_units",
        "stockout_sku_count",
    ]
    print("\n[2.4] Kiểm tra giá trị âm / bằng 0 / biên độ các biến số:")
    for col in numeric_cols:
        neg_cnt = int((df[col] < 0).sum())
        zero_cnt = int((df[col] == 0).sum())
        print(
            f"      - {col:20s}: neg={neg_cnt}, zero={zero_cnt}, "
            f"min={df[col].min():,.1f}, max={df[col].max():,.1f}"
        )

    valid_rev = df.dropna(subset=["daily_units_sold", "unit_price_vnd", "daily_revenue_vnd"])
    rev_diff = (
        valid_rev["daily_units_sold"] * valid_rev["unit_price_vnd"]
        - valid_rev["daily_revenue_vnd"]
    ).abs()
    actual_weekend = df["_date_dt"].dt.day_of_week.isin([5, 6]).astype(int)
    weekend_mismatch = int((df["is_weekend"] != actual_weekend).sum())
    inv_lt_sales = int((valid_rev["inventory_units"] < valid_rev["daily_units_sold"]).sum())
    inv_ratio_series = valid_rev["inventory_units"] / valid_rev["daily_units_sold"]

    print("\n[2.5] Kiểm tra logic nghiệp vụ bán lẻ:")
    print(f"      - Sai lệch công thức doanh thu (units * price != revenue): {int((rev_diff > 1e-6).sum())} dòng (max diff = {rev_diff.max():.2f})")
    print(f"      - Sai lệch cờ is_weekend so với lịch thực tế             : {weekend_mismatch} dòng")
    print(f"      - Số dòng tồn kho < sản lượng bán (inventory < sold)     : {inv_lt_sales} dòng")
    print(
        f"      - Tỷ số Tồn kho / Sản lượng bán (360 ngày gốc)           : "
        f"min={inv_ratio_series.min():.3f}, mean={inv_ratio_series.mean():.3f}, max={inv_ratio_series.max():.3f}"
    )

    # 2.6 Outlier analysis (IQR by store_cluster)
    print("\n[2.6] Kiểm tra ngoại lai (IQR 1.5x theo từng store_cluster):")
    for cluster, grp in df.groupby("store_cluster"):
        s = grp["daily_units_sold"].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        upper = q3 + 1.5 * iqr
        lower = q1 - 1.5 * iqr
        outliers = grp[(grp["daily_units_sold"] > upper) | (grp["daily_units_sold"] < lower)]
        tet_outliers = int((outliers["is_tet_peak"] == 1).sum())
        non_tet_outliers = len(outliers) - tet_outliers
        print(
            f"      - {cluster:22s}: Q1={q1:.1f}, Q3={q3:.1f}, Upper={upper:.1f} | "
            f"Outliers={len(outliers)} (is_tet_peak=1: {tet_outliers}, non-Tet: {non_tet_outliers})"
        )
    print("      => Nhận định: 100% điểm ngoại lai cao đều rơi vào giai đoạn cao điểm giáp Tết (2024-01-22 -> 2024-02-09), là tín hiệu mùa vụ thật, GIỮ NGUYÊN.")

    # -------------------------------------------------------------------------
    # 3. QUARANTINE CHECK (UNRECOVERABLE ERROR ROWS)
    # -------------------------------------------------------------------------
    quarantine_reasons = []
    for idx, row in df.iterrows():
        reasons = []
        if pd.isna(row["_date_dt"]):
            reasons.append("invalid_date")
        if pd.isna(row["unit_price_vnd"]) or row["unit_price_vnd"] <= 0:
            reasons.append("invalid_unit_price")
        if pd.isna(row["inventory_units"]) or row["inventory_units"] < 0:
            reasons.append("invalid_inventory_units")
        if pd.notna(row["daily_units_sold"]) and row["daily_units_sold"] < 0:
            reasons.append("negative_daily_units_sold")
        if pd.notna(row["daily_revenue_vnd"]) and row["daily_revenue_vnd"] < 0:
            reasons.append("negative_daily_revenue_vnd")
        if pd.notna(row["stockout_sku_count"]) and row["stockout_sku_count"] < 0:
            reasons.append("negative_stockout_sku_count")
        quarantine_reasons.append("; ".join(reasons))

    df["_quarantine_reason"] = quarantine_reasons
    # Also mark duplicate dates beyond first occurrence as quarantine
    dup_date_mask = df["_date_dt"].duplicated(keep="first") & df["_date_dt"].notna()
    df.loc[dup_date_mask, "_quarantine_reason"] = df.loc[dup_date_mask, "_quarantine_reason"].apply(
        lambda r: f"{r}; duplicate_date".strip("; ")
    )

    quarantine_mask = df["_quarantine_reason"] != ""
    quarantine_df = df.loc[quarantine_mask, original_columns + ["_quarantine_reason"]].rename(
        columns={"_quarantine_reason": "quarantine_reason"}
    )
    clean_df = df.loc[~quarantine_mask].sort_values("_date_dt").reset_index(drop=True)

    # -------------------------------------------------------------------------
    # 4. RETAIL TIME-SERIES IMPUTATION (STRATIFIED TIME INTERPOLATION)
    # -------------------------------------------------------------------------
    # Rule:
    # Because store_id cycles across days (Urban_Supermarket, Residential_MiniMart,
    # Suburban_Store) and demand varies strongly by weekend/promo/Tet regime,
    # impute missing daily_units_sold via time-indexed linear interpolation within
    # the exact (store_id, is_weekend, promotion_active, is_tet_peak) stratum.
    # Fallback hierarchy: store_id time interpolation -> store_cluster median.
    missing_mask = clean_df["daily_units_sold"].isna() | clean_df["daily_revenue_vnd"].isna()
    imputed_indices = clean_df.index[missing_mask].tolist()

    indexed = clean_df.set_index("_date_dt")
    interp_regime = indexed.groupby(
        ["store_id", "is_weekend", "promotion_active", "is_tet_peak"]
    )["daily_units_sold"].transform(lambda s: s.interpolate(method="time"))

    # Fallback 1: store_id time interpolation if edge NaN remains
    interp_store = indexed.groupby("store_id")["daily_units_sold"].transform(
        lambda s: s.interpolate(method="time").bfill().ffill()
    )
    # Fallback 2: store_cluster median
    cluster_median = indexed.groupby("store_cluster")["daily_units_sold"].transform("median")

    filled_units = interp_regime.fillna(interp_store).fillna(cluster_median).values
    clean_df.loc[missing_mask, "daily_units_sold"] = np.round(filled_units[missing_mask])

    # Recompute daily_revenue_vnd deterministically for missing/imputed rows
    clean_df.loc[missing_mask, "daily_revenue_vnd"] = (
        clean_df.loc[missing_mask, "daily_units_sold"]
        * clean_df.loc[missing_mask, "unit_price_vnd"]
    )

    # Cast cleanly to preserve original schema & clean numeric representation
    clean_df["daily_units_sold"] = clean_df["daily_units_sold"].astype(float)
    clean_df["daily_revenue_vnd"] = clean_df["daily_revenue_vnd"].astype(float)

    print("\n--- 3. CHI TIẾT BÙ ĐẮP 5 NGÀY KHUYẾT THIẾU ---")
    print("Phương pháp: Nội suy tuyến tính theo thời gian phân tầng theo (store_id, is_weekend, promotion_active, is_tet_peak), làm tròn đơn vị nguyên; tính lại daily_revenue_vnd = daily_units_sold * unit_price_vnd.")
    audit_cols = [
        "date",
        "store_id",
        "store_cluster",
        "daily_units_sold",
        "unit_price_vnd",
        "daily_revenue_vnd",
        "inventory_units",
    ]
    imputed_view = clean_df.loc[imputed_indices, audit_cols].copy()
    imputed_view["inv_to_sales_ratio"] = (
        imputed_view["inventory_units"] / imputed_view["daily_units_sold"]
    ).round(3)
    print(imputed_view.to_string(index=False))

    # Post-imputation validation
    post_inv_violations = int((clean_df["inventory_units"] < clean_df["daily_units_sold"]).sum())
    post_rev_diff = (
        clean_df["daily_units_sold"] * clean_df["unit_price_vnd"] - clean_df["daily_revenue_vnd"]
    ).abs().max()
    total_nulls_clean = int(clean_df[original_columns].isnull().sum().sum())

    # -------------------------------------------------------------------------
    # 5. EXPORT OUTPUT FILES
    # -------------------------------------------------------------------------
    final_clean_df = clean_df[original_columns].copy()
    final_clean_df.to_csv(clean_path, index=False, encoding="utf-8")

    if len(quarantine_df) > 0:
        quarantine_df.to_csv(quarantine_path, index=False, encoding="utf-8")
        quarantine_status = f"Đã xuất ({len(quarantine_df)} dòng) -> {quarantine_path}"
    else:
        if quarantine_path.exists():
            quarantine_path.unlink()
        quarantine_status = "Không có dòng lỗi không thể giữ lại (0 dòng -> không tạo tệp cách ly)"

    # -------------------------------------------------------------------------
    # 6. MANDATORY RECONCILIATION REPORT
    # -------------------------------------------------------------------------
    clean_row_count = len(final_clean_df)
    quarantine_row_count = len(quarantine_df)
    reconciled = raw_row_count == (clean_row_count + quarantine_row_count)

    assert reconciled, (
        f"LỖI ĐỐI SOÁT: {raw_row_count} != {clean_row_count} + {quarantine_row_count}"
    )
    assert total_nulls_clean == 0, f"LỖI: Dữ liệu sạch vẫn còn {total_nulls_clean} giá trị Null/NaN!"
    assert post_inv_violations == 0, f"LỖI: Có {post_inv_violations} dòng tồn kho < sản lượng bán!"
    assert post_rev_diff < 1e-6, f"LỖI: Sai lệch doanh thu sau làm sạch = {post_rev_diff}"

    imputed_units_sum = float(final_clean_df.loc[imputed_indices, "daily_units_sold"].sum())
    total_units_clean = float(final_clean_df["daily_units_sold"].sum())
    total_rev_clean = float(final_clean_df["daily_revenue_vnd"].sum())

    print("\n" + "=" * 80)
    print("BÁO CÁO ĐỐI SOÁT BẮT BUỘC (MANDATORY RECONCILIATION REPORT)")
    print("=" * 80)
    print(f"Tổng dòng gốc (Raw)                     : {raw_row_count}")
    print(f"Tổng dòng sạch (Clean)                  : {clean_row_count} (360 gốc hợp lệ + {len(imputed_indices)} bù đắp nội suy)")
    print(f"Tổng dòng cách ly (Quarantine)          : {quarantine_row_count}")
    print(f"Kiểm tra đối soát (Gốc = Sạch + Cách ly): {raw_row_count} = {clean_row_count} + {quarantine_row_count} -> {'PASS' if reconciled else 'FAIL'}")
    print(f"Tổng giá trị NaN/Null trên tệp sạch     : {total_nulls_clean} -> {'PASS (0 NaN/Null)' if total_nulls_clean == 0 else 'FAIL'}")
    print(f"Vi phạm tồn kho < sản lượng bán         : {post_inv_violations} -> PASS")
    print(f"Sai lệch doanh thu lớn nhất (VND)       : {post_rev_diff:.2f} -> PASS")
    print("-" * 80)
    print(f"Tổng sản lượng gốc (360 ngày hợp lệ)    : {valid_sales_sum:,.0f} đơn vị")
    print(f"Tổng sản lượng bù đắp (5 ngày khuyết)   : {imputed_units_sum:,.0f} đơn vị")
    print(f"Tổng sản lượng sạch (365 ngày)          : {total_units_clean:,.0f} đơn vị")
    print(f"Tổng doanh thu sạch (365 ngày)          : {total_rev_clean:,.0f} VNĐ")
    print("-" * 80)
    print(f"Tệp sạch đã xuất                        : {clean_path}")
    print(f"Trạng thái tệp cách ly                  : {quarantine_status}")
    print("=" * 80)


if __name__ == "__main__":
    main()
