import os
import re
import sys
import numpy as np
import pandas as pd

# ==============================================================================
# CẤU HÌNH ĐƯỜNG DẪN
# ==============================================================================
PRIMARY_CANDIDATES = [
    "datasets/vinamilk_monthly_kpi_summary.csv",
    "vinamilk_monthly_kpi_summary.csv",
]
FALLBACK_CANDIDATES = [
    "datasets/vinamilk_sales_pvm_q3.csv",
    "vinamilk_sales_pvm_q3.csv",
]
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def resolve_existing_path(candidates):
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def parse_month_sort_key(series: pd.Series) -> pd.Series:
    """
    Chuẩn hóa chuỗi thời gian về khóa sắp xếp số học tăng dần.
    Hỗ trợ linh hoạt các định dạng: '2024-07', '2024/07', 'Thang 07', 'Tháng 7', 'T07'...
    """
    parsed_dt = pd.to_datetime(series, format="%Y-%m", errors="coerce")
    if parsed_dt.notna().all():
        return parsed_dt.dt.year * 100 + parsed_dt.dt.month

    def extract_key(val):
        text = str(val).strip()
        m_ym = re.search(r"(\d{4})\D+(\d{1,2})", text)
        if m_ym:
            return int(m_ym.group(1)) * 100 + int(m_ym.group(2))
        m_my = re.search(r"(\d{1,2})\D+(\d{4})", text)
        if m_my:
            return int(m_my.group(2)) * 100 + int(m_my.group(1))
        m_m = re.search(r"(\d{1,2})", text)
        if m_m:
            return int(m_m.group(1))
        return 999999

    return series.apply(extract_key)


def print_audit_header(input_path: str, df: pd.DataFrame) -> None:
    print("=" * 72)
    print(f"1. BÁO CÁO TIỀN KIỂM ĐỊNH DỮ LIỆU (DATA AUDIT) - {input_path}")
    print("=" * 72)
    print(f"- Kích thước bảng : {df.shape[0]} dòng x {df.shape[1]} cột")
    print(f"- Danh sách cột   : {list(df.columns)}")
    print(f"- Số dòng trùng   : {df.duplicated().sum()}")
    print("\n- Kiểu dữ liệu & Giá trị thiếu (Missing):")
    audit_tbl = pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "missing_cnt": df.isna().sum(),
        "missing_pct": (df.isna().mean() * 100).round(2),
    })
    print(audit_tbl.to_string())


def main():
    # ==========================================================================
    # BƯỚC 1: TIỀN KIỂM ĐỊNH DỮ LIỆU (DATA AUDIT & CONTROL TOTALS)
    # ==========================================================================
    primary_path = resolve_existing_path(PRIMARY_CANDIDATES)
    fallback_path = resolve_existing_path(FALLBACK_CANDIDATES)

    if not primary_path and not fallback_path:
        print(f"[LỖI] Không tìm thấy file đầu vào trong: {PRIMARY_CANDIDATES + FALLBACK_CANDIDATES}")
        sys.exit(1)

    input_path = primary_path or fallback_path
    df = pd.read_csv(input_path, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]

    print_audit_header(input_path, df)

    required_monthly = [
        "month_period",
        "region",
        "product_line",
        "actual_revenue_bil",
        "volume_ton",
        "avg_unit_price_mil",
    ]
    missing_monthly = [c for c in required_monthly if c not in df.columns]

    if not missing_monthly:
        vol_col = "volume_ton"
        price_col = "avg_unit_price_mil"
        product_col = "product_line"
        vol_unit_label = "tấn"
        price_suffix = "mil"
    else:
        print(f"\n[CẢNH BÁO] {input_path} thiếu các cột bắt buộc: {missing_monthly}")
        if fallback_path and os.path.abspath(fallback_path) != os.path.abspath(input_path):
            print(f"-> Tự động chuyển sang tệp PVM chuẩn có đủ Sản lượng & Đơn giá: {fallback_path}\n")
            input_path = fallback_path
            df = pd.read_csv(input_path, encoding="utf-8-sig")
            df.columns = [c.strip() for c in df.columns]
            print_audit_header(input_path, df)

        required_pvm = [
            "month_period",
            "region",
            "product_name",
            "actual_revenue_bil",
            "actual_volume_units",
            "actual_price_vnd",
        ]
        missing_pvm = [c for c in required_pvm if c not in df.columns]
        if missing_pvm:
            print(f"[LỖI] Tệp {input_path} cũng thiếu cột bắt buộc: {missing_pvm}")
            sys.exit(1)

        vol_col = "actual_volume_units"
        price_col = "actual_price_vnd"
        product_col = "product_name"
        vol_unit_label = "thùng/lon"
        price_suffix = "vnd"
        df["product_line"] = df[product_col]

    # Ép kiểu số an toàn
    for col in ["actual_revenue_bil", vol_col, price_col]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Chuẩn hóa khóa thời gian
    df["month_sort"] = parse_month_sort_key(df["month_period"])
    months_ordered = (
        df[["month_period", "month_sort"]]
        .drop_duplicates()
        .sort_values("month_sort")
    )

    print("\n- Các giá trị định danh duy nhất:")
    print(f"  + Regions       : {sorted(df['region'].dropna().unique().tolist())}")
    print(f"  + Product Lines : {sorted(df['product_line'].dropna().unique().tolist())}")
    print(f"  + Month Periods : {months_ordered['month_period'].tolist()}")

    # Baseline Control Totals
    total_rev_baseline = df["actual_revenue_bil"].sum()
    print("\n- Baseline Control Totals (Toàn bộ bảng):")
    print(f"  + Tổng actual_revenue_bil : {total_rev_baseline:,.4f} tỷ VNĐ")
    if "target_revenue_bil" in df.columns:
        print(f"  + Tổng target_revenue_bil : {df['target_revenue_bil'].sum():,.4f} tỷ VNĐ")
    if "budget_revenue_bil" in df.columns:
        print(f"  + Tổng budget_revenue_bil : {df['budget_revenue_bil'].sum():,.4f} tỷ VNĐ")
    print(f"  + Tổng {vol_col:<18} : {df[vol_col].sum():,.2f} {vol_unit_label}")

    # Tự động kiểm tra hệ số quy đổi đơn vị giữa (Vol * Price) và actual_revenue_bil
    valid_mask = (df[vol_col] > 0) & (df[price_col] > 0)
    median_ratio = (
        df.loc[valid_mask, "actual_revenue_bil"]
        / (df.loc[valid_mask, vol_col] * df.loc[valid_mask, price_col])
    ).median()

    if np.isclose(median_ratio, 1e-9, rtol=0.05):
        UNIT_SCALE = 1e-9
        scale_note = "1/1e9 (thùng/lon * VNĐ/đơn vị -> tỷ VNĐ)"
    elif np.isclose(median_ratio, 1e-3, rtol=0.05):
        UNIT_SCALE = 1 / 1000.0
        scale_note = "1/1000 (tấn * triệu VNĐ/tấn -> tỷ VNĐ)"
    elif np.isclose(median_ratio, 1.0, rtol=0.05):
        UNIT_SCALE = 1.0
        scale_note = "1.0 (cùng đơn vị tỷ VNĐ)"
    else:
        UNIT_SCALE = 1 / 1000.0
        scale_note = f"Mặc định 1/1000 (tỷ lệ thực đo = {median_ratio:.6e} - CẦN RÀ SOÁT ĐƠN VỊ)"

    df["calc_revenue_bil"] = df[vol_col] * df[price_col] * UNIT_SCALE
    df["rounding_diff_bil"] = df["actual_revenue_bil"] - df["calc_revenue_bil"]
    max_round_diff = df["rounding_diff_bil"].abs().max()

    print(f"\n- Kiểm định đẳng thức đơn vị: {scale_note}")
    print(
        f"  + Chênh lệch lớn nhất giữa actual_revenue_bil và (Vol * Price * Scale): "
        f"{max_round_diff:.6e} tỷ VNĐ"
    )

    # ==========================================================================
    # BƯỚC 2: PHÂN RÃ PRICE - VOLUME TẠI CẤP (REGION, PRODUCT_LINE)
    # ==========================================================================
    agg_df = (
        df.groupby(["region", "product_line", "month_period", "month_sort"], as_index=False)
        .agg(
            actual_revenue_bil=("actual_revenue_bil", "sum"),
            calc_revenue_bil=("calc_revenue_bil", "sum"),
            volume=(vol_col, "sum"),
        )
    )
    # Đơn giá bình quân gia quyền thực thu để đảm bảo đẳng thức 0% sai số
    implied_price_col = f"implied_price_{price_suffix}"
    agg_df[implied_price_col] = np.where(
        agg_df["volume"] > 0,
        (agg_df["actual_revenue_bil"] / UNIT_SCALE) / agg_df["volume"],
        0.0,
    )

    t0_sort = months_ordered["month_sort"].iloc[0]
    t1_sort = months_ordered["month_sort"].iloc[-1]
    t0_label = months_ordered["month_period"].iloc[0]
    t1_label = months_ordered["month_period"].iloc[-1]

    df_t0 = agg_df[agg_df["month_sort"] == t0_sort].copy()
    df_t1 = agg_df[agg_df["month_sort"] == t1_sort].copy()

    pvm = pd.merge(
        df_t0[["region", "product_line", "actual_revenue_bil", "volume", implied_price_col]],
        df_t1[["region", "product_line", "actual_revenue_bil", "volume", implied_price_col]],
        on=["region", "product_line"],
        how="outer",
        suffixes=("_t0", "_t1"),
    ).fillna(0.0)

    # Áp dụng đúng cặp công thức chuẩn của đề bài:
    # Volume_Effect = (Vol_t1 - Vol_t0) * Price_t0 * UNIT_SCALE
    # Price_Effect  = (Price_t1 - Price_t0) * Vol_t1 * UNIT_SCALE
    pvm["Volume_Effect_bil"] = (
        (pvm["volume_t1"] - pvm["volume_t0"])
        * pvm[f"{implied_price_col}_t0"]
        * UNIT_SCALE
    )
    pvm["Price_Effect_bil"] = (
        (pvm[f"{implied_price_col}_t1"] - pvm[f"{implied_price_col}_t0"])
        * pvm["volume_t1"]
        * UNIT_SCALE
    )
    pvm["Total_Variance_bil"] = pvm["actual_revenue_bil_t1"] - pvm["actual_revenue_bil_t0"]
    pvm["Check_Error_bil"] = (
        pvm["Volume_Effect_bil"] + pvm["Price_Effect_bil"]
    ) - pvm["Total_Variance_bil"]

    # Kiểm chứng tuyệt đối sai số 0%
    max_error_detail = pvm["Check_Error_bil"].abs().max()
    assert max_error_detail < 1e-9, f"Sai số phân rã vượt ngưỡng: {max_error_detail}"

    # ==========================================================================
    # BƯỚC 3: TỔNG HỢP BOTTOM-UP THEO VÙNG & TOÀN CÔNG TY
    # ==========================================================================
    region_order = ["Mien Bac", "Mien Trung", "Mien Nam", "Mien Tay", "Tay Nguyen"]
    region_summary = (
        pvm.groupby("region", as_index=False)
        .agg(
            Rev_t0_bil=("actual_revenue_bil_t0", "sum"),
            Rev_t1_bil=("actual_revenue_bil_t1", "sum"),
            Total_Variance_bil=("Total_Variance_bil", "sum"),
            Volume_Effect_bil=("Volume_Effect_bil", "sum"),
            Price_Effect_bil=("Price_Effect_bil", "sum"),
            Check_Error_bil=("Check_Error_bil", "sum"),
        )
    )
    # Sắp xếp vùng theo thứ tự địa lý chuẩn nếu khớp
    if set(region_summary["region"]).issubset(set(region_order)):
        region_summary["region"] = pd.Categorical(
            region_summary["region"], categories=region_order, ordered=True
        )
        region_summary = region_summary.sort_values("region").reset_index(drop=True)
        region_summary["region"] = region_summary["region"].astype(str)

    # Thêm dòng tổng toàn công ty để đối soát Control Total cấp cao nhất
    total_row = pd.DataFrame([{
        "region": "TOAN_CONG_TY",
        "Rev_t0_bil": region_summary["Rev_t0_bil"].sum(),
        "Rev_t1_bil": region_summary["Rev_t1_bil"].sum(),
        "Total_Variance_bil": region_summary["Total_Variance_bil"].sum(),
        "Volume_Effect_bil": region_summary["Volume_Effect_bil"].sum(),
        "Price_Effect_bil": region_summary["Price_Effect_bil"].sum(),
        "Check_Error_bil": region_summary["Check_Error_bil"].sum(),
    }])
    region_summary = pd.concat([region_summary, total_row], ignore_index=True)

    # Tính % tăng trưởng doanh thu và tỷ trọng đóng góp trên tổng biến động
    region_summary["Rev_Growth_pct"] = np.where(
        region_summary["Rev_t0_bil"] != 0,
        (region_summary["Total_Variance_bil"] / region_summary["Rev_t0_bil"]) * 100,
        np.nan,
    )
    region_summary["Vol_Share_of_Var_pct"] = np.where(
        region_summary["Total_Variance_bil"] != 0,
        (region_summary["Volume_Effect_bil"] / region_summary["Total_Variance_bil"]) * 100,
        np.nan,
    )
    region_summary["Price_Share_of_Var_pct"] = np.where(
        region_summary["Total_Variance_bil"] != 0,
        (region_summary["Price_Effect_bil"] / region_summary["Total_Variance_bil"]) * 100,
        np.nan,
    )

    max_error_region = region_summary["Check_Error_bil"].abs().max()
    assert max_error_region < 1e-9, f"Sai số tổng hợp vùng vượt ngưỡng: {max_error_region}"

    # Đối soát Control Total với dữ liệu gốc t0 và t1
    raw_t0_total = df.loc[df["month_sort"] == t0_sort, "actual_revenue_bil"].sum()
    raw_t1_total = df.loc[df["month_sort"] == t1_sort, "actual_revenue_bil"].sum()
    agg_t0_total = total_row["Rev_t0_bil"].iloc[0]
    agg_t1_total = total_row["Rev_t1_bil"].iloc[0]

    assert np.isclose(raw_t0_total, agg_t0_total, atol=1e-9), "Lệch Control Total kỳ t0!"
    assert np.isclose(raw_t1_total, agg_t1_total, atol=1e-9), "Lệch Control Total kỳ t1!"

    # ==========================================================================
    # BƯỚC 4: XUẤT FILE KẾT QUẢ & IN MINH CHỨNG ĐỐI SOÁT
    # ==========================================================================
    detail_out = os.path.join(OUTPUT_DIR, "pvm_by_region_product.csv")
    region_out = os.path.join(OUTPUT_DIR, "pvm_summary_by_region.csv")

    pvm.to_csv(detail_out, index=False, encoding="utf-8-sig")
    region_summary.to_csv(region_out, index=False, encoding="utf-8-sig")

    print("\n" + "=" * 72)
    print(f"2. KẾT QUẢ PHÂN RÃ PRICE - VOLUME THEO VÙNG ({t0_label} -> {t1_label})")
    print("=" * 72)
    display_cols = [
        "region",
        "Rev_t0_bil",
        "Rev_t1_bil",
        "Total_Variance_bil",
        "Volume_Effect_bil",
        "Price_Effect_bil",
        "Rev_Growth_pct",
        "Vol_Share_of_Var_pct",
        "Price_Share_of_Var_pct",
        "Check_Error_bil",
    ]
    print(region_summary[display_cols].round(4).to_string(index=False))

    print("\n" + "=" * 72)
    print("3. CHI TIẾT TOP TÁC ĐỘNG THEO (REGION, PRODUCT_LINE)")
    print("=" * 72)
    pvm_sorted = pvm.sort_values(["region", "Total_Variance_bil"], ascending=[True, False])
    print(
        pvm_sorted[[
            "region",
            "product_line",
            "Total_Variance_bil",
            "Volume_Effect_bil",
            "Price_Effect_bil",
            "Check_Error_bil",
        ]].round(4).to_string(index=False)
    )

    print("\n" + "=" * 72)
    print("4. XÁC NHẬN CONTROL TOTALS & ĐẲNG THỨC TOÁN HỌC (EVIDENCE LOG)")
    print("=" * 72)
    print(f"- Nguồn dữ liệu : {input_path}")
    print(f"- Kỳ cơ sở (t0) : {t0_label} | Raw = {raw_t0_total:,.4f} | Agg = {agg_t0_total:,.4f} | Diff = {raw_t0_total - agg_t0_total:.2e}")
    print(f"- Kỳ báo cáo(t1): {t1_label} | Raw = {raw_t1_total:,.4f} | Agg = {agg_t1_total:,.4f} | Diff = {raw_t1_total - agg_t1_total:.2e}")
    print(f"- Sai số lớn nhất cấp (region, product_line) : {max_error_detail:.2e} (PASS - 0%)")
    print(f"- Sai số lớn nhất cấp Region (bottom-up)     : {max_error_region:.2e} (PASS - 0%)")
    print(f"- Đã xuất file : {detail_out}")
    print(f"- Đã xuất file : {region_out}")


if __name__ == "__main__":
    main()
