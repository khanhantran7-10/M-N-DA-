import os
import sys
import pandas as pd
import numpy as np

# Ensure UTF-8 output on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICT_PATH = os.path.join(BASE_DIR, "DATA_DICTIONARY.md")
CSV_PATH = os.path.join(BASE_DIR, "pnj_executive_kpi_snapshot.csv")

print("=" * 80)
print("BƯỚC 1: KHẢO SÁT CẤU TRÚC & TIỀN KIỂM ĐỊNH DỮ LIỆU ĐẦU VÀO (PNJ)")
print("=" * 80)

# 1. Đọc 2 tệp (UTF-8)
print("\n[1] ĐỌC TỆP ĐẦU VÀO (UTF-8)")
with open(DICT_PATH, "r", encoding="utf-8") as f:
    dict_content = f.read()
print(f"- Đã đọc DATA_DICTIONARY.md: {len(dict_content.splitlines())} dòng, {len(dict_content)} ký tự.")

df = pd.read_csv(CSV_PATH, encoding="utf-8")
print(f"- Đã đọc pnj_executive_kpi_snapshot.csv: shape = {df.shape}")

# 2. Cấu trúc bảng, dtypes, unique values
print("\n[2] CẤU TRÚC BẢNG, KIỂU DỮ LIỆU & GIÁ TRỊ DUY NHẤT")
print(f"- Số dòng: {df.shape[0]} | Số cột: {df.shape[1]}")
print("- Danh sách cột và kiểu dữ liệu (dtypes):")
for idx, (col, dtype) in enumerate(df.dtypes.items(), start=1):
    print(f"  {idx:2d}. {col:<26} : {dtype}")

key_dims = ["region_code", "sales_channel", "product_line", "month_period"]
print("\n- Giá trị duy nhất (unique) của các cột phân loại / thời gian:")
for col in key_dims:
    uniques = df[col].unique().tolist()
    print(f"  * {col} ({len(uniques)} giá trị): {uniques}")

# 3. Kiểm tra chất lượng dữ liệu
print("\n[3] KIỂM TRA CHẤT LƯỢNG DỮ LIỆU")

# 3a. Khuyết thiếu (NaN/null)
print("\n3.1. Giá trị khuyết thiếu (NaN/null) theo từng cột:")
null_counts = df.isna().sum()
null_pcts = (null_counts / len(df)) * 100
for col in df.columns:
    print(f"  - {col:<26}: {null_counts[col]} ({null_pcts[col]:.2f}%)")
print(f"  => Tổng số ô khuyết thiếu toàn bảng: {int(null_counts.sum())}")

# 3b. Trùng lặp
exact_dup = int(df.duplicated().sum())
key_dup = int(df.duplicated(subset=key_dims).sum())
print("\n3.2. Kiểm tra bản ghi trùng lặp:")
print(f"  - Trùng lặp hoàn toàn (toàn bộ 11 cột): {exact_dup} dòng")
print(f"  - Trùng theo khóa tổ hợp {tuple(key_dims)}: {key_dup} dòng")

# 3c. Giá trị <= 0 ở các cột số bắt buộc dương & khoảng trắng thừa ở các cột chữ
print("\n3.3. Kiểm tra giá trị <= 0 ở các cột số chính:")
positive_cols = [
    "revenue_budget_bil",
    "revenue_actual_bil",
    "gross_profit_bil",
    "vip_customer_count",
]
for col in positive_cols:
    lte_zero = int((df[col] <= 0).sum())
    min_val = df[col].min()
    max_val = df[col].max()
    print(f"  - {col:<22}: số dòng <= 0 là {lte_zero} (min = {min_val}, max = {max_val})")

print("\n3.4. Kiểm tra khoảng trắng thừa ở các cột văn bản (object/string):")
str_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
for col in str_cols:
    has_leading_trailing = int((df[col] != df[col].str.strip()).sum())
    has_double_space = int(df[col].str.contains(r"\s{2,}", regex=True, na=False).sum())
    print(
        f"  - {col:<20}: khoảng trắng đầu/cuối = {has_leading_trailing} dòng | khoảng trắng kép bên trong = {has_double_space} dòng"
    )

# 3d. Logic nội bộ từng dòng
print("\n3.5. Kiểm tra logic nội bộ từng dòng:")
calc_var = df["revenue_actual_bil"] - df["revenue_budget_bil"]
var_diff = (calc_var - df["revenue_variance_bil"]).abs()
max_var_diff = float(var_diff.max())
var_mismatch_gt_1e2 = int((var_diff > 1e-2).sum())
var_mismatch_gt_1e6 = int((var_diff > 1e-6).sum())
print(f"  - So sánh (revenue_actual_bil - revenue_budget_bil) vs revenue_variance_bil:")
print(f"    + Sai số tuyệt đối lớn nhất (max |diff|): {max_var_diff:.10f}")
print(f"    + Số dòng lệch > 1e-6: {var_mismatch_gt_1e6} | Số dòng lệch > 1e-2: {var_mismatch_gt_1e2}")

calc_gm = (df["gross_profit_bil"] / df["revenue_actual_bil"]) * 100
gm_diff = (calc_gm - df["gross_margin_actual_pct"]).abs()
max_gm_diff = float(gm_diff.max())
gm_mismatch_gt_1e2 = int((gm_diff > 1e-2).sum())
print(f"  - So sánh (gross_profit_bil / revenue_actual_bil * 100) vs gross_margin_actual_pct:")
print(f"    + Sai số tuyệt đối lớn nhất (max |diff|): {max_gm_diff:.10f} điểm %")
print(f"    + Số dòng lệch > 0.01 điểm %: {gm_mismatch_gt_1e2}")

# 4. Đối chiếu Control Totals bằng assert
print("\n[4] ĐỐI CHIẾU CONTROL TOTALS TRÊN DỮ LIỆU GỐC")
expected = {
    "row_count": 60,
    "col_count": 11,
    "revenue_budget_bil": 2451.88,
    "revenue_actual_bil": 2446.70,
    "gross_profit_bil": 461.88,
    "vip_customer_count": 88376,
}

actual = {
    "row_count": int(df.shape[0]),
    "col_count": int(df.shape[1]),
    "revenue_budget_bil": float(df["revenue_budget_bil"].sum()),
    "revenue_actual_bil": float(df["revenue_actual_bil"].sum()),
    "gross_profit_bil": float(df["gross_profit_bil"].sum()),
    "vip_customer_count": int(df["vip_customer_count"].sum()),
}

checks = [
    ("Tổng số dòng (Row Count)", expected["row_count"], actual["row_count"], 0, "dòng"),
    ("Tổng số cột (Column Count)", expected["col_count"], actual["col_count"], 0, "cột"),
    ("SUM(revenue_budget_bil)", expected["revenue_budget_bil"], actual["revenue_budget_bil"], 1e-2, "tỷ VNĐ"),
    ("SUM(revenue_actual_bil)", expected["revenue_actual_bil"], actual["revenue_actual_bil"], 1e-2, "tỷ VNĐ"),
    ("SUM(gross_profit_bil)", expected["gross_profit_bil"], actual["gross_profit_bil"], 1e-2, "tỷ VNĐ"),
    ("SUM(vip_customer_count)", expected["vip_customer_count"], actual["vip_customer_count"], 0, "khách hàng"),
]

print(f"\n| {'Chỉ tiêu đối soát':<28} | {'Chuẩn (Control Total)':>22} | {'Thực tế (Python)':>22} | {'Chênh lệch':>14} | {'Trạng thái':^10} |")
print(f"|{'-'*30}|{'-'*24}|{'-'*24}|{'-'*16}|{'-'*12}|")

all_passed = True
for name, exp_val, act_val, tol, unit in checks:
    diff = act_val - exp_val
    passed = abs(diff) <= tol
    status = "PASS" if passed else "FAIL"
    if not passed:
        all_passed = False
    if tol == 0:
        exp_str = f"{exp_val:,} {unit}"
        act_str = f"{act_val:,} {unit}"
        diff_str = f"{diff:+d}"
    else:
        exp_str = f"{exp_val:,.2f} {unit}"
        act_str = f"{act_val:,.4f} {unit}"
        diff_str = f"{diff:+.6f}"
    print(f"| {name:<28} | {exp_str:>22} | {act_str:>22} | {diff_str:>14} | {status:^10} |")

# Assert formal verification
assert actual["row_count"] == expected["row_count"], f"FAIL row_count: {actual['row_count']}"
assert actual["col_count"] == expected["col_count"], f"FAIL col_count: {actual['col_count']}"
assert abs(actual["revenue_budget_bil"] - expected["revenue_budget_bil"]) <= 1e-2, f"FAIL revenue_budget_bil: {actual['revenue_budget_bil']}"
assert abs(actual["revenue_actual_bil"] - expected["revenue_actual_bil"]) <= 1e-2, f"FAIL revenue_actual_bil: {actual['revenue_actual_bil']}"
assert abs(actual["gross_profit_bil"] - expected["gross_profit_bil"]) <= 1e-2, f"FAIL gross_profit_bil: {actual['gross_profit_bil']}"
assert actual["vip_customer_count"] == expected["vip_customer_count"], f"FAIL vip_customer_count: {actual['vip_customer_count']}"

print("\n=> KẾT LUẬN ASSERT: TẤT CẢ 6 CHỈ TIÊU CONTROL TOTALS ĐỀU ĐẠT [PASS]!")
print("=> Dữ liệu gốc được giữ nguyên vẹn 100%, không xóa hoặc chỉnh sửa bất kỳ bản ghi nào.")
