"""
WinCommerce Digital Supply Chain Analytics - Module 1, Step 1: Data Audit & Control Totals Verification
Script: outputs/m1_step1_audit.py

Thực hiện 100% kiểm định cấu trúc, chất lượng dữ liệu, đối soát Control Totals
và đánh giá khả năng liên kết giữa các bảng dữ liệu của WinCommerce.
"""

from pathlib import Path
import sys
import numpy as np
import pandas as pd

# Đảm bảo hiển thị UTF-8 chuẩn trên Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", 100)
pd.set_option("display.width", 180)
pd.set_option("display.float_format", lambda x: f"{x:,.4f}")


def resolve_base_dir() -> Path:
    """Tìm thư mục gốc chứa DATA_DICTIONARY.md và 3 file CSV."""
    script_dir = Path(__file__).resolve().parent
    candidates = [script_dir.parent, Path.cwd(), script_dir]
    for path in candidates:
        if (path / "DATA_DICTIONARY.md").exists():
            return path
    raise FileNotFoundError("Không tìm thấy DATA_DICTIONARY.md trong thư mục làm việc.")


def audit_dataframe(df: pd.DataFrame, name: str, key_cols: list[str] | None = None) -> pd.DataFrame:
    """In bảng kiểm định cấu trúc chi tiết cho một DataFrame."""
    print("\n" + "=" * 100)
    print(f"KIỂM ĐỊNH CẤU TRÚC TỆP: {name}")
    print("=" * 100)

    n_rows, n_cols = df.shape
    exact_dups = int(df.duplicated().sum())
    print(f"- Số dòng (rows)          : {n_rows:,}")
    print(f"- Số cột (columns)        : {n_cols}")
    print(f"- Bản ghi trùng lặp 100%  : {exact_dups}")

    if key_cols:
        key_dups = int(df.duplicated(subset=key_cols).sum())
        print(f"- Trùng lặp khóa {key_cols}: {key_dups}")

    records = []
    outlier_details = []

    for col in df.columns:
        s = df[col]
        dtype_str = str(s.dtype)
        non_null = int(s.notna().sum())
        null_cnt = int(s.isna().sum())
        null_pct = (null_cnt / n_rows * 100.0) if n_rows > 0 else 0.0
        nunique = int(s.nunique(dropna=True))

        is_num = pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
        if is_num:
            valid = s.dropna()
            neg_cnt = int((valid < 0).sum())
            min_v = float(valid.min()) if len(valid) else np.nan
            q1 = float(valid.quantile(0.25)) if len(valid) else np.nan
            med = float(valid.median()) if len(valid) else np.nan
            q3 = float(valid.quantile(0.75)) if len(valid) else np.nan
            max_v = float(valid.max()) if len(valid) else np.nan
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            out_mask = (valid < lower) | (valid > upper)
            out_cnt = int(out_mask.sum())

            # Ghi nhận chi tiết ngoại lai nếu có
            if out_cnt > 0:
                is_binary = set(valid.unique()).issubset({0, 1, 0.0, 1.0})
                out_vals = valid[out_mask]
                outlier_details.append(
                    {
                        "column": col,
                        "is_binary_flag": is_binary,
                        "outlier_count": out_cnt,
                        "lower_fence": lower,
                        "upper_fence": upper,
                        "outlier_min": float(out_vals.min()),
                        "outlier_max": float(out_vals.max()),
                    }
                )
        else:
            neg_cnt = np.nan
            min_v = np.nan
            q1 = np.nan
            med = np.nan
            q3 = np.nan
            max_v = np.nan
            iqr = np.nan
            lower = np.nan
            upper = np.nan
            out_cnt = np.nan

        records.append(
            {
                "column": col,
                "dtype": dtype_str,
                "non_null": non_null,
                "null_count": null_cnt,
                "null_pct": round(null_pct, 2),
                "nunique": nunique,
                "neg_count": "-" if pd.isna(neg_cnt) else int(neg_cnt),
                "min": "-" if pd.isna(min_v) else round(min_v, 2),
                "Q1": "-" if pd.isna(q1) else round(q1, 2),
                "median": "-" if pd.isna(med) else round(med, 2),
                "Q3": "-" if pd.isna(q3) else round(q3, 2),
                "max": "-" if pd.isna(max_v) else round(max_v, 2),
                "IQR": "-" if pd.isna(iqr) else round(iqr, 2),
                "IQR_outliers": "-" if pd.isna(out_cnt) else int(out_cnt),
            }
        )

    audit_df = pd.DataFrame(records)
    print("\n[Bảng kiểm định chi tiết từng cột]")
    print(audit_df.to_string(index=False))

    if outlier_details:
        print("\n[Chi tiết các cột có giá trị ngoài ngưỡng IQR (Q1 - 1.5*IQR, Q3 + 1.5*IQR)]")
        out_df = pd.DataFrame(outlier_details)
        print(out_df.to_string(index=False))
    else:
        print("\n[Chi tiết ngoại lai IQR]: Không phát hiện giá trị ngoại lai ở bất kỳ cột số nào.")

    return audit_df


def inspect_outliers_context(pos_df: pd.DataFrame, seasonal_df: pd.DataFrame) -> None:
    """Kiểm tra ngữ cảnh nghiệp vụ của các điểm ngoại lai trên các biến vận hành chính."""
    print("\n" + "-" * 100)
    print("PHÂN TÍCH NGỮ CẢNH NGHIỆP VỤ CÁC ĐIỂM NGOẠI LAI (IQR) TRÊN BIẾN VẬN HÀNH CHÍNH")
    print("-" * 100)

    # 1. POS Daily Demand
    for col in ["daily_units_sold", "daily_revenue_vnd", "inventory_units", "stockout_sku_count"]:
        s = pos_df[col].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = pos_df[col].notna() & ((pos_df[col] < lo) | (pos_df[col] > hi))
        sub = pos_df.loc[mask, ["date", "store_id", "store_cluster", col, "promotion_active", "is_weekend", "is_tet_peak"]]
        print(f"\n-> POS `{col}` (Ngưỡng IQR: [{lo:,.2f}, {hi:,.2f}]) -> Số dòng ngoài ngưỡng: {len(sub)}")
        if len(sub) > 0:
            tet_cnt = int((sub["is_tet_peak"] == 1).sum())
            promo_cnt = int((sub["promotion_active"] == 1).sum())
            wknd_cnt = int((sub["is_weekend"] == 1).sum())
            print(f"   Phân rã ngữ cảnh: is_tet_peak==1: {tet_cnt}/{len(sub)}, promotion_active==1: {promo_cnt}/{len(sub)}, is_weekend==1: {wknd_cnt}/{len(sub)}")
            print(sub.head(15).to_string(index=False))
            if len(sub) > 15:
                print(f"   ... (còn {len(sub) - 15} dòng khác)")

    # 2. Seasonal Sales Series
    print("\n-> POS `unit_price_vnd` vs `promotion_active` (xác minh 53 giá trị 38,000 VND):")
    print(pd.crosstab(pos_df["unit_price_vnd"], pos_df["promotion_active"]).to_string())

    for col in ["actual_sales_volume", "price_index", "promotional_discount_pct", "seasonal_index"]:
        s = seasonal_df[col].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = seasonal_df[col].notna() & ((seasonal_df[col] < lo) | (seasonal_df[col] > hi))
        sub = seasonal_df.loc[mask, ["week_id", "start_date", "category_name", "store_cluster", col, "is_holiday_week", "promotion_active"]]
        print(f"\n-> Seasonal `{col}` (Ngưỡng IQR: [{lo:,.2f}, {hi:,.2f}]) -> Số dòng ngoài ngưỡng: {len(sub)}")
        if col == "seasonal_index":
            print("   Phân bố giá trị `seasonal_index`:\n" + seasonal_df["seasonal_index"].value_counts().sort_index().to_string())
        if len(sub) > 0:
            hol_cnt = int((sub["is_holiday_week"] == 1).sum())
            promo_cnt = int((sub["promotion_active"] == 1).sum())
            print(f"   Phân rã ngữ cảnh: is_holiday_week==1: {hol_cnt}/{len(sub)}, promotion_active==1: {promo_cnt}/{len(sub)}")
            print(sub.head(10).to_string(index=False))
            if len(sub) > 10:
                print(f"   ... (còn {len(sub) - 10} dòng khác)")


def verify_control_totals(
    pos_df: pd.DataFrame,
    cluster_df: pd.DataFrame,
    seasonal_df: pd.DataFrame,
) -> None:
    """Đối chiếu bắt buộc với Control Totals từ DATA_DICTIONARY.md và xác nhận KHỚP 100%."""
    print("\n" + "=" * 100)
    print("PHẦN 3: ĐỐI SOÁT BẮT BUỘC VỚI CHỈ SỐ ĐỐI SOÁT CHUẨN (CONTROL TOTALS)")
    print("=" * 100)

    checks = []

    # --- 3.1. wincommerce_pos_daily_demand.csv ---
    pos_total_rows = len(pos_df)
    pos_valid_days = int(pos_df["daily_units_sold"].notna().sum())
    pos_missing_days = int(pos_df["daily_units_sold"].isna().sum())
    pos_total_units = float(pos_df["daily_units_sold"].sum())

    # Kiểm tra dải ngày và tính liên tục thời gian
    pos_dates = pd.to_datetime(pos_df["date"])
    min_date, max_date = pos_dates.min(), pos_dates.max()
    full_range = pd.date_range(min_date, max_date, freq="D")
    skipped_dates = full_range.difference(pos_dates)

    # Kiểm tra tính nhất quán doanh thu = sản lượng * đơn giá trên các dòng hợp lệ
    valid_pos = pos_df.dropna(subset=["daily_units_sold", "daily_revenue_vnd"])
    rev_diff = (valid_pos["daily_units_sold"] * valid_pos["unit_price_vnd"] - valid_pos["daily_revenue_vnd"]).abs().max()

    checks.append(("POS - Tổng số dòng", pos_total_rows, 365, pos_total_rows == 365))
    checks.append(("POS - Số ngày hợp lệ (daily_units_sold non-null)", pos_valid_days, 360, pos_valid_days == 360))
    checks.append(("POS - Số ngày khuyết daily_units_sold", pos_missing_days, 5, pos_missing_days == 5))
    checks.append(("POS - Tổng sản lượng 360 ngày hợp lệ", int(round(pos_total_units)), 126800, np.isclose(pos_total_units, 126800.0)))

    print("\n[3.1. Kiểm định tệp wincommerce_pos_daily_demand.csv]")
    print(f"- Dải thời gian (date): {min_date.strftime('%Y-%m-%d')} đến {max_date.strftime('%Y-%m-%d')} ({pos_total_rows} dòng)")
    print(f"- Ngày bị thiếu khỏi chuỗi lịch liên tục (nếu có): {[d.strftime('%Y-%m-%d') for d in skipped_dates]}")
    print(f"- Sai lệch tối đa |daily_units_sold * unit_price_vnd - daily_revenue_vnd| trên 360 dòng hợp lệ: {rev_diff:,.4f}")
    print("\n[Danh sách 5 ngày khuyết `daily_units_sold`]:")
    missing_rows = pos_df[pos_df["daily_units_sold"].isna()][
        ["date", "store_id", "store_cluster", "daily_units_sold", "unit_price_vnd", "daily_revenue_vnd", "inventory_units", "promotion_active", "stockout_sku_count", "is_weekend", "is_tet_peak"]
    ]
    print(missing_rows.to_string(index=False))

    # --- 3.2. wincommerce_seasonal_sales_series.csv ---
    seas_total_rows = len(seasonal_df)
    seas_n_weeks = int(seasonal_df["week_id"].nunique())
    seas_n_cats = int(seasonal_df["category_name"].nunique())
    seas_n_clusters = int(seasonal_df["store_cluster"].nunique())
    seas_total_vol = int(seasonal_df["actual_sales_volume"].sum())

    hol_df = seasonal_df[seasonal_df["is_holiday_week"] == 1]
    norm_df = seasonal_df[seasonal_df["is_holiday_week"] == 0]
    hol_mean = float(hol_df["actual_sales_volume"].mean())
    norm_mean = float(norm_df["actual_sales_volume"].mean())
    uplift_pct = (hol_mean - norm_mean) / norm_mean * 100.0

    checks.append(("Seasonal - Tổng số dòng", seas_total_rows, 416, seas_total_rows == 416))
    checks.append(("Seasonal - Số tuần duy nhất (week_id)", seas_n_weeks, 52, seas_n_weeks == 52))
    checks.append(("Seasonal - Tổng SUM(actual_sales_volume)", seas_total_vol, 1524294, seas_total_vol == 1524294))
    checks.append(("Seasonal - TB tuần lễ/Tết (is_holiday_week==1)", round(hol_mean, 1), 3781.8, round(hol_mean, 1) == 3781.8))
    checks.append(("Seasonal - TB tuần thường (is_holiday_week==0)", round(norm_mean, 1), 3645.9, round(norm_mean, 1) == 3645.9))

    print("\n[3.2. Kiểm định tệp wincommerce_seasonal_sales_series.csv]")
    print(f"- Cấu trúc panel: {seas_n_weeks} tuần x {seas_n_cats} ngành hàng x {seas_n_clusters} cụm = {seas_n_weeks * seas_n_cats * seas_n_clusters} dòng (Thực tế: {seas_total_rows})")
    print(f"- Dải thời gian (start_date): {seasonal_df['start_date'].min()} đến {seasonal_df['start_date'].max()}")
    print(f"- Danh mục ngành hàng ({seas_n_cats}): {sorted(seasonal_df['category_name'].unique().tolist())}")
    print(f"- Tuần lễ/Tết (is_holiday_week == 1): {len(hol_df)} dòng ({hol_df['week_id'].nunique()} tuần), mean chính xác = {hol_mean:,.6f} (làm tròn 1 chữ số: {hol_mean:,.1f})")
    print(f"- Tuần thường (is_holiday_week == 0): {len(norm_df)} dòng ({norm_df['week_id'].nunique()} tuần), mean chính xác = {norm_mean:,.6f} (làm tròn 1 chữ số: {norm_mean:,.1f})")
    print(f"- Chênh lệch tuần lễ/Tết vs tuần thường: +{hol_mean - norm_mean:,.2f} đơn vị/dòng (+{uplift_pct:.2f}%)")

    # --- 3.3. wincommerce_store_cluster.csv ---
    checks.append(("Store Cluster - Tổng số dòng", len(cluster_df), 40, len(cluster_df) == 40))

    # --- Tổng hợp bảng đối soát ---
    check_df = pd.DataFrame(checks, columns=["Chi_tieu_doi_soat", "Gia_tri_thuc_te", "Gia_tri_chuan", "Khop_100pct"])
    check_df["Trang_thai"] = check_df["Khop_100pct"].map({True: "PASS (KHỚP 100%)", False: "FAIL (LỆCH)"})
    print("\n[BẢNG TỔNG HỢP ĐỐI SOÁT CONTROL TOTALS]")
    print(check_df[["Chi_tieu_doi_soat", "Gia_tri_thuc_te", "Gia_tri_chuan", "Trang_thai"]].to_string(index=False))

    all_passed = bool(check_df["Khop_100pct"].all())
    print(f"\n==> KẾT LUẬN ĐỐI SOÁT CONTROL TOTALS: {'KHỚP 100% TẤT CẢ CHỈ TIÊU' if all_passed else 'CÓ CHỈ TIÊU KHÔNG KHỚP!'}")
    assert all_passed, "Cảnh báo: Có chỉ tiêu Control Totals không khớp!"


def audit_table_linkage(
    pos_df: pd.DataFrame,
    cluster_df: pd.DataFrame,
    seasonal_df: pd.DataFrame,
) -> None:
    """Kiểm tra khả năng liên kết giữa POS Daily Demand, Store Cluster và Seasonal Sales Series."""
    print("\n" + "=" * 100)
    print("PHẦN 4: KIỂM ĐỊNH KHẢ NĂNG LIÊN KẾT (JOINABILITY) GIỮA CÁC BẢNG DỮ LIỆU")
    print("=" * 100)

    # 4.1. Đối chiếu store_id giữa POS và Store Cluster
    pos_stores = sorted(pos_df["store_id"].dropna().unique().tolist())
    cl_stores = sorted(cluster_df["store_id"].dropna().unique().tolist())
    store_inter = sorted(set(pos_stores).intersection(set(cl_stores)))

    print("\n[4.1. Đối chiếu khóa `store_id`: POS vs Store Cluster]")
    print(f"- POS `store_id` ({len(pos_stores)} mã duy nhất):")
    print(pos_df["store_id"].value_counts().rename_axis("store_id").reset_index(name="row_count").to_string(index=False))
    print(f"- Store Cluster `store_id` ({len(cl_stores)} mã duy nhất): từ `{cl_stores[0]}` đến `{cl_stores[-1]}`")
    print(f"- Giao nhau (Intersection) `store_id`: {len(store_inter)} mã -> {store_inter}")
    join_on_store_id = pos_df.merge(cluster_df, on="store_id", how="inner")
    print(f"- Kết quả thử INNER JOIN trên `store_id`: {len(join_on_store_id)} dòng (Tỷ lệ khớp: {len(join_on_store_id) / len(pos_df) * 100:.2f}%)")

    # 4.2. Đối chiếu store_cluster giữa POS và Store Cluster
    pos_clusters = sorted(pos_df["store_cluster"].dropna().unique().tolist())
    cl_clusters = sorted(cluster_df["store_cluster"].dropna().unique().tolist())
    seas_clusters = sorted(seasonal_df["store_cluster"].dropna().unique().tolist())

    pos_cl_inter = sorted(set(pos_clusters).intersection(set(cl_clusters)))
    seas_cl_inter = sorted(set(seas_clusters).intersection(set(cl_clusters)))
    pos_seas_inter = sorted(set(pos_clusters).intersection(set(seas_clusters)))

    print("\n[4.2. Đối chiếu khóa `store_cluster`: POS vs Store Cluster (và tham chiếu Seasonal)]")
    print("\n  a) Phân bố `store_cluster` trong `wincommerce_pos_daily_demand.csv`:")
    print(pos_df.groupby(["store_id", "store_cluster"], as_index=False).size().rename(columns={"size": "row_count"}).to_string(index=False))

    print("\n  b) Phân bố `store_cluster` trong `wincommerce_store_cluster.csv`:")
    print(
        cluster_df.groupby("store_cluster", as_index=False)
        .agg(
            store_count=("store_id", "count"),
            avg_floor_area_m2=("floor_area_m2", "mean"),
            avg_skus_count=("skus_count", "mean"),
            avg_daily_footfall=("avg_daily_footfall", "mean"),
        )
        .to_string(index=False)
    )

    print("\n  c) Phân bố `store_cluster` trong `wincommerce_seasonal_sales_series.csv`:")
    print(
        seasonal_df.groupby("store_cluster", as_index=False)
        .agg(row_count=("actual_sales_volume", "count"), total_volume=("actual_sales_volume", "sum"))
        .to_string(index=False)
    )

    join_on_cluster_pos_cl = pos_df.merge(cluster_df, on="store_cluster", how="inner")
    join_on_cluster_seas_cl = seasonal_df.merge(cluster_df, on="store_cluster", how="inner")

    print("\n[4.3. Tổng kết kết quả kiểm định liên kết]")
    linkage_summary = pd.DataFrame(
        [
            {
                "Cap_bang": "POS <-> Store Cluster",
                "Khoa_lien_ket": "store_id",
                "Gia_tri_trung_khop": len(store_inter),
                "So_dong_Inner_Join": len(join_on_store_id),
                "Ket_luan": "KHÔNG THỂ JOIN TRỰC TIẾP (khác quy ước mã cửa hàng: WMT_HN_01/WMP_HCM_02/WMT_DN_03 vs WCM_STR_001..040)",
            },
            {
                "Cap_bang": "POS <-> Store Cluster",
                "Khoa_lien_ket": "store_cluster",
                "Gia_tri_trung_khop": len(pos_cl_inter),
                "So_dong_Inner_Join": len(join_on_cluster_pos_cl),
                "Ket_luan": "KHÔNG THỂ JOIN TRỰC TIẾP (khác hệ thống đặt tên cụm: Urban_Supermarket/Residential_MiniMart/Suburban_Store vs Urban_High_Density/Suburban_Residential/Office_Express_CBD/Rural_Township)",
            },
            {
                "Cap_bang": "Seasonal <-> Store Cluster",
                "Khoa_lien_ket": "store_cluster",
                "Gia_tri_trung_khop": len(seas_cl_inter),
                "So_dong_Inner_Join": len(join_on_cluster_seas_cl),
                "Ket_luan": f"KHỚP {len(seas_cl_inter)}/4 CỤM ({seas_cl_inter}) - Liên kết được 100% 416 dòng của Seasonal với 20/40 điểm bán trong Store Cluster (cảnh báo Many-to-Many nếu không gom nhóm Store Cluster trước khi join)",
            },
            {
                "Cap_bang": "POS <-> Seasonal",
                "Khoa_lien_ket": "store_cluster",
                "Gia_tri_trung_khop": len(pos_seas_inter),
                "So_dong_Inner_Join": 0,
                "Ket_luan": "KHÔNG THỂ JOIN TRỰC TIẾP (khác quy ước đặt tên cụm)",
            },
        ]
    )
    print(linkage_summary.to_string(index=False))


def main() -> None:
    base_dir = resolve_base_dir()
    print("=" * 100)
    print("WINCOMMERCE DIGITAL SUPPLY CHAIN ANALYTICS - MODULE 1, STEP 1: DATA AUDIT")
    print("=" * 100)
    print(f"Thư mục dữ liệu gốc: {base_dir}")

    # 1. Đọc DATA_DICTIONARY.md
    dict_path = base_dir / "DATA_DICTIONARY.md"
    print("\n" + "=" * 100)
    print("PHẦN 1: ĐỌC TỆP DATA_DICTIONARY.md & NẠP 3 TỆP DỮ LIỆU CSV")
    print("=" * 100)
    dict_text = dict_path.read_text(encoding="utf-8")
    print(dict_text)

    pos_path = base_dir / "wincommerce_pos_daily_demand.csv"
    cluster_path = base_dir / "wincommerce_store_cluster.csv"
    seasonal_path = base_dir / "wincommerce_seasonal_sales_series.csv"

    pos_df = pd.read_csv(pos_path)
    cluster_df = pd.read_csv(cluster_path)
    seasonal_df = pd.read_csv(seasonal_path)

    print("-> Đã nạp thành công 3 tệp CSV:")
    print(f"   1) {pos_path.name}: {pos_df.shape[0]:,} dòng x {pos_df.shape[1]} cột")
    print(f"   2) {cluster_path.name}: {cluster_df.shape[0]:,} dòng x {cluster_df.shape[1]} cột")
    print(f"   3) {seasonal_path.name}: {seasonal_df.shape[0]:,} dòng x {seasonal_df.shape[1]} cột")

    # 2. Kiểm định cấu trúc từng tệp
    audit_dataframe(pos_df, "wincommerce_pos_daily_demand.csv", key_cols=["date"])
    audit_dataframe(cluster_df, "wincommerce_store_cluster.csv", key_cols=["store_id"])
    audit_dataframe(
        seasonal_df,
        "wincommerce_seasonal_sales_series.csv",
        key_cols=["week_id", "category_name", "store_cluster"],
    )

    inspect_outliers_context(pos_df, seasonal_df)

    # 3. Đối soát Control Totals
    verify_control_totals(pos_df, cluster_df, seasonal_df)

    # 4. Kiểm tra khả năng liên kết
    audit_table_linkage(pos_df, cluster_df, seasonal_df)


if __name__ == "__main__":
    main()
