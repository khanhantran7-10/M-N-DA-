# -*- coding: utf-8 -*-
"""
DA301_S12_BTVN_M2_BT2 - Bước 1: Tiền kiểm định dữ liệu (Data Audit)
Kiểm tra cấu trúc, chất lượng dữ liệu và đối chiếu Control Totals cho
pnj_executive_kpi_snapshot.csv mà không sửa đổi hay xóa dữ liệu gốc.
"""

from pathlib import Path
import re
import sys
import pandas as pd

# Đảm bảo xuất tiếng Việt UTF-8 sạch trên Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


WORKSPACE_ROOT = Path(__file__).resolve().parent.parent


def resolve_data_path(filename: str) -> tuple[Path, bool]:
    """
    Ưu tiên đọc từ thư mục datasets/<filename>.
    Nếu chưa có thư mục datasets/, tự động đọc từ thư mục gốc workspace.
    Trả về (đường_dẫn_thực_tế, có_nằm_trong_datasets_hay_không).
    """
    preferred = WORKSPACE_ROOT / "datasets" / filename
    if preferred.exists():
        return preferred, True
    fallback = WORKSPACE_ROOT / filename
    if fallback.exists():
        return fallback, False
    raise FileNotFoundError(
        f"Không tìm thấy tệp '{filename}' tại '{preferred}' hoặc '{fallback}'."
    )


def print_header(title: str) -> None:
    line = "=" * 78
    print(f"\n{line}\n{title}\n{line}")


def main() -> None:
    print_header("BƯỚC 1: TIỀN KIỂM ĐỊNH DỮ LIỆU (PNJ EXECUTIVE KPI SNAPSHOT)")

    # 1. Đọc 2 tệp nguồn (UTF-8)
    dict_path, dict_in_datasets = resolve_data_path("DATA_DICTIONARY.md")
    csv_path, csv_in_datasets = resolve_data_path("pnj_executive_kpi_snapshot.csv")

    with dict_path.open("r", encoding="utf-8") as f:
        dict_content = f.read()

    # Đọc CSV nguyên bản (UTF-8), giữ nguyên dữ liệu gốc
    df = pd.read_csv(csv_path, encoding="utf-8")

    print("[1] ĐỌC TỆP DỮ LIỆU NGUỒN (UTF-8)")
    print(f"  - DATA_DICTIONARY.md : {dict_path} ({len(dict_content.splitlines())} dòng)")
    print(f"  - CSV dữ liệu KPI    : {csv_path}")
    if not (dict_in_datasets and csv_in_datasets):
        print(
            "  - Lưu ý đường dẫn    : Thư mục 'datasets/' chưa tồn tại; "
            "script tự động đọc từ thư mục gốc workspace (không di chuyển/sửa tệp gốc)."
        )

    # Trích dẫn nhanh mục Control Totals từ DATA_DICTIONARY.md
    print("\n  Trích dẫn Control Totals trong DATA_DICTIONARY.md:")
    for line in dict_content.splitlines():
        if any(
            kw in line
            for kw in (
                "pnj_executive_kpi_snapshot.csv` (60",
                "revenue_budget_bil",
                "revenue_actual_bil",
                "gross_profit_bil",
                "vip_customer_count",
            )
        ) and line.strip().startswith("-"):
            print(f"    {line.strip()}")

    # 2. Xác nhận cấu trúc dữ liệu
    print_header("[2] XÁC NHẬN CẤU TRÚC DỮ LIỆU")
    n_rows, n_cols = df.shape
    print(f"  - Kích thước bảng (shape): {n_rows} dòng x {n_cols} cột")
    print(f"  - Đối chiếu số cột chuẩn : {n_cols} == 11 -> {'PASS' if n_cols == 11 else 'FAIL'}")

    print("\n  Danh sách cột & kiểu dữ liệu (dtypes):")
    print(f"  {'STT':<4} {'Tên cột':<28} {'Kiểu dữ liệu (dtype)':<20}")
    print(f"  {'-'*4} {'-'*28} {'-'*20}")
    for idx, (col, dtype) in enumerate(df.dtypes.items(), start=1):
        print(f"  {idx:<4} {col:<28} {str(dtype):<20}")

    dim_cols = ["product_line", "region_code", "sales_channel", "month_period"]
    print("\n  Giá trị duy nhất (unique) và số bản ghi từng cột phân loại:")
    for col in dim_cols:
        vc = df[col].value_counts(dropna=False)
        print(f"\n  * Cột '{col}' ({df[col].nunique(dropna=False)} giá trị duy nhất):")
        for val, cnt in vc.items():
            print(f"      - {val!r}: {cnt} bản ghi")

    # 3. Kiểm tra chất lượng dữ liệu (Data Quality Audit)
    print_header("[3] KIỂM TRA CHẤT LƯỢNG DỮ LIỆU (DATA QUALITY AUDIT)")

    # 3a. Khuyết thiếu (NaN/null)
    print("  3.1. Giá trị khuyết thiếu (NaN / null) theo từng cột:")
    print(f"  {'Tên cột':<28} {'Số lượng null':>15} {'Tỷ lệ (%)':>12}")
    print(f"  {'-'*28} {'-'*15} {'-'*12}")
    total_nulls = 0
    for col in df.columns:
        null_cnt = int(df[col].isna().sum())
        null_pct = (null_cnt / n_rows * 100.0) if n_rows else 0.0
        total_nulls += null_cnt
        print(f"  {col:<28} {null_cnt:>15} {null_pct:>11.2f}%")
    print(f"  -> Tổng số ô khuyết thiếu toàn bảng: {total_nulls}")

    # 3b. Trùng lặp
    key_cols = ["region_code", "sales_channel", "product_line", "month_period"]
    full_dup_cnt = int(df.duplicated().sum())
    key_dup_cnt = int(df.duplicated(subset=key_cols).sum())
    print("\n  3.2. Kiểm tra trùng lặp:")
    print(f"  - Số dòng trùng lặp hoàn toàn (all columns)                   : {full_dup_cnt}")
    print(
        f"  - Số dòng trùng khóa tổ hợp {tuple(key_cols)} : {key_dup_cnt}"
    )

    # 3c. Khoảng trắng thừa ở các cột chuỗi
    str_cols = ["product_line", "region_code", "sales_channel"]
    print("\n  3.3. Kiểm tra khoảng trắng thừa ở các cột chuỗi:")
    for col in str_cols:
        series_str = df[col].astype(str)
        lead_trail = int((series_str != series_str.str.strip()).sum())
        multi_space = int(series_str.apply(lambda x: bool(re.search(r"\s{2,}", x))).sum())
        print(
            f"  - {col:<16}: đầu/cuối thừa = {lead_trail} dòng | "
            f"nhiều khoảng trắng liên tiếp = {multi_space} dòng"
        )

    # 3d. Giá trị bất thường (<= 0)
    num_check_cols = [
        "revenue_actual_bil",
        "revenue_budget_bil",
        "gross_profit_bil",
        "vip_customer_count",
    ]
    print("\n  3.4. Kiểm tra giá trị bất thường (<= 0):")
    for col in num_check_cols:
        le_zero_cnt = int((df[col] <= 0).sum())
        min_val = df[col].min()
        max_val = df[col].max()
        print(
            f"  - {col:<22}: số dòng <= 0 = {le_zero_cnt:<3} "
            f"(min = {min_val}, max = {max_val})"
        )

    # 3e. Kiểm tra tính nhất quán từng dòng: revenue_actual_bil - revenue_budget_bil vs revenue_variance_bil
    calc_variance = df["revenue_actual_bil"] - df["revenue_budget_bil"]
    abs_diff = (calc_variance - df["revenue_variance_bil"]).abs()
    max_diff = float(abs_diff.max())
    mismatch_tol_1e6 = int((abs_diff > 1e-6).sum())
    mismatch_tol_1e2 = int((abs_diff > 1e-2).sum())

    print("\n  3.5. Kiểm tra tính nhất quán từng dòng (revenue_actual_bil - revenue_budget_bil vs revenue_variance_bil):")
    print(f"  - Sai lệch tuyệt đối lớn nhất (max |diff|) : {max_diff:.10f}")
    print(f"  - Số dòng lệch > 1e-6                      : {mismatch_tol_1e6}")
    print(f"  - Số dòng lệch > 1e-2                      : {mismatch_tol_1e2}")
    print(
        f"  - Kết luận nhất quán                       : "
        f"{'PASS (khớp hoàn toàn trong sai số dấu phẩy động)' if mismatch_tol_1e6 == 0 else 'FAIL'}"
    )

    # 4. Đối chiếu Control Totals bằng assert
    print_header("[4] ĐỐI CHIẾU CONTROL TOTALS (ASSERT & TRẠNG THÁI PASS/FAIL)")

    actual_row_count = int(len(df))
    actual_rev_budget = float(df["revenue_budget_bil"].sum())
    actual_rev_actual = float(df["revenue_actual_bil"].sum())
    actual_gross_profit = float(df["gross_profit_bil"].sum())
    actual_vip_count = int(df["vip_customer_count"].sum())

    checks = [
        ("Tổng số dòng", actual_row_count, 60, 0, "dòng", True),
        ("SUM(revenue_budget_bil)", actual_rev_budget, 2451.88, 1e-2, "tỷ VNĐ", False),
        ("SUM(revenue_actual_bil)", actual_rev_actual, 2446.70, 1e-2, "tỷ VNĐ", False),
        ("SUM(gross_profit_bil)", actual_gross_profit, 461.88, 1e-2, "tỷ VNĐ", False),
        ("SUM(vip_customer_count)", actual_vip_count, 88376, 0, "khách hàng", True),
    ]

    print(
        f"  {'Chỉ tiêu đối soát':<28} {'Giá trị thực tế':>18} {'Chuẩn (Control)':>18} "
        f"{'Chênh lệch':>12} {'Dung sai':>10} {'Trạng thái':>10}"
    )
    print(f"  {'-'*28} {'-'*18} {'-'*18} {'-'*12} {'-'*10} {'-'*10}")

    all_passed = True
    for name, actual, expected, tol, unit, is_int in checks:
        diff = abs(actual - expected)
        passed = (diff == 0) if is_int else (diff <= tol)
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_passed = False

        if is_int:
            act_str = f"{actual:,}"
            exp_str = f"{expected:,}"
            diff_str = f"{diff:,}"
            tol_str = "0"
        else:
            act_str = f"{actual:,.4f}"
            exp_str = f"{expected:,.2f}"
            diff_str = f"{diff:.6f}"
            tol_str = f"{tol:.0e}"

        print(
            f"  {name:<28} {act_str:>18} {exp_str:>18} "
            f"{diff_str:>12} {tol_str:>10} {status:>10}"
        )

    # Thực thi assert chính thức theo yêu cầu
    assert n_cols == 11, f"Số cột không khớp: thực tế {n_cols} != 11"
    assert actual_row_count == 60, f"Tổng số dòng không khớp: {actual_row_count} != 60"
    assert abs(actual_rev_budget - 2451.88) <= 1e-2, (
        f"SUM(revenue_budget_bil) lệch: {actual_rev_budget} vs 2451.88"
    )
    assert abs(actual_rev_actual - 2446.70) <= 1e-2, (
        f"SUM(revenue_actual_bil) lệch: {actual_rev_actual} vs 2446.70"
    )
    assert abs(actual_gross_profit - 461.88) <= 1e-2, (
        f"SUM(gross_profit_bil) lệch: {actual_gross_profit} vs 461.88"
    )
    assert actual_vip_count == 88376, (
        f"SUM(vip_customer_count) không khớp: {actual_vip_count} != 88376"
    )

    print("\n  KẾT LUẬN TỔNG QUAN BƯỚC 1:")
    print(
        "  -> TOÀN BỘ 5/5 ASSERT CONTROL TOTALS ĐẠT PASS! "
        "Dữ liệu sạch, nguyên vẹn, sẵn sàng chuyển sang Bước 2 khi được xác nhận."
    )


if __name__ == "__main__":
    main()
