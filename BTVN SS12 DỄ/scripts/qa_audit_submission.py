import os
import re
import sys
import pandas as pd
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

print("=" * 95)
print("ZERO-TRUST QA AUDIT — HỒ SƠ BÀI TẬP DA301_S12_BTVN_M1_BT2 (PNJ)")
print("=" * 95)

# ==============================================================================
# 1. KIỂM TRA CẤU TRÚC THƯ MỤC & TÍNH TOÀN VẸN TỆP TIN
# ==============================================================================
print("\n[HẠNG MỤC 1] KIỂM TRA CẤU TRÚC THƯ MỤC & TÍNH TOÀN VẸN TỆP TIN")

# Resolve source CSV (check datasets/ first, then root)
src_in_datasets = os.path.join(BASE_DIR, "datasets", "pnj_executive_kpi_snapshot.csv")
src_in_root = os.path.join(BASE_DIR, "pnj_executive_kpi_snapshot.csv")
if os.path.exists(src_in_datasets):
    RAW_CSV = src_in_datasets
    src_note = "datasets/pnj_executive_kpi_snapshot.csv"
elif os.path.exists(src_in_root):
    RAW_CSV = src_in_root
    src_note = "pnj_executive_kpi_snapshot.csv (nằm tại thư mục gốc, không có thư mục con datasets/)"
else:
    RAW_CSV = None
    src_note = "KHÔNG TÌM THẤY"

print(f"- Tệp dữ liệu gốc: {src_note}")

required_files = [
    ("Bao_cao_phan_tich_PNJ.md", True),
    ("Bao_cao_phan_tich_PNJ.pdf", False),  # optional unless exported
    ("pnj_kpi_by_region_channel.csv", True),
    ("prompts_and_audit_log.md", True),
    (os.path.join("scripts", "analyze_pnj_kpi.py"), True),
]

file_audit = {}
for rel_path, is_required in required_files:
    full_path = os.path.join(BASE_DIR, rel_path)
    exists = os.path.isfile(full_path)
    size = os.path.getsize(full_path) if exists else 0
    readable = False
    if exists and size > 0:
        try:
            if rel_path.endswith(".pdf"):
                with open(full_path, "rb") as f:
                    readable = f.read(4) == b"%PDF"
            else:
                with open(full_path, "r", encoding="utf-8") as f:
                    _ = f.read()
                readable = True
        except Exception as e:
            readable = False
    status = "PASS" if (exists and size > 0 and readable) else ("FAIL" if is_required else "WARN")
    file_audit[rel_path] = (status, exists, size, readable)
    print(f"  - {rel_path:<36}: [{status}] | exists={exists} | size={size:,} bytes | readable={readable}")

evidence_dir = os.path.join(BASE_DIR, "evidence")
ev_exists = os.path.isdir(evidence_dir)
ev_files = [f for f in os.listdir(evidence_dir) if os.path.isfile(os.path.join(evidence_dir, f))] if ev_exists else []
ev_status = "PASS" if (ev_exists and len(ev_files) > 0) else "WARN"
print(f"  - {'evidence/':<36}: [{ev_status}] | exists={ev_exists} | files={len(ev_files)}")

# ==============================================================================
# 2. KIỂM TOÁN SỐ HỌC 100% (CROSS-CHECK CSV GỐC VS BẢNG KPI VS BÁO CÁO)
# ==============================================================================
print("\n[HẠNG MỤC 2] KIỂM TOÁN SỐ HỌC ĐỘC LẬP 100%")

raw_df = pd.read_csv(RAW_CSV, encoding="utf-8")

# Independent computation from scratch
indep = (
    raw_df.groupby(["region_code", "sales_channel"], as_index=False, sort=True)
    .agg(
        Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
        Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
        Gross_Profit_Bil=("gross_profit_bil", "sum"),
        VIP_Customer_Count=("vip_customer_count", "sum"),
    )
)
indep["Revenue_Variance_Bil"] = indep["Revenue_Actual_Bil"] - indep["Revenue_Budget_Bil"]
indep["Budget_Achievement_%"] = (indep["Revenue_Actual_Bil"] / indep["Revenue_Budget_Bil"]) * 100.0
indep["Gross_Margin_%"] = (indep["Gross_Profit_Bil"] / indep["Revenue_Actual_Bil"]) * 100.0
indep["Rev_per_VIP_Mil"] = (indep["Revenue_Actual_Bil"] * 1000.0) / indep["VIP_Customer_Count"]

gt = pd.DataFrame([{
    "region_code": "GRAND TOTAL",
    "sales_channel": "ALL CHANNELS",
    "Revenue_Actual_Bil": raw_df["revenue_actual_bil"].sum(),
    "Revenue_Budget_Bil": raw_df["revenue_budget_bil"].sum(),
    "Revenue_Variance_Bil": raw_df["revenue_actual_bil"].sum() - raw_df["revenue_budget_bil"].sum(),
    "Budget_Achievement_%": (raw_df["revenue_actual_bil"].sum() / raw_df["revenue_budget_bil"].sum()) * 100.0,
    "Gross_Profit_Bil": raw_df["gross_profit_bil"].sum(),
    "Gross_Margin_%": (raw_df["gross_profit_bil"].sum() / raw_df["revenue_actual_bil"].sum()) * 100.0,
    "VIP_Customer_Count": int(raw_df["vip_customer_count"].sum()),
    "Rev_per_VIP_Mil": (raw_df["revenue_actual_bil"].sum() * 1000.0) / raw_df["vip_customer_count"].sum(),
}])
indep_full = pd.concat([indep, gt], ignore_index=True)

# 2A. Check Control Totals
ct_expected = {
    "revenue_budget_bil": 2451.88,
    "revenue_actual_bil": 2446.70,
    "gross_profit_bil": 461.88,
    "vip_customer_count": 88376,
}
ct_mismatches = []
if abs(gt["Revenue_Budget_Bil"].iloc[0] - ct_expected["revenue_budget_bil"]) > 1e-2:
    ct_mismatches.append("revenue_budget_bil")
if abs(gt["Revenue_Actual_Bil"].iloc[0] - ct_expected["revenue_actual_bil"]) > 1e-2:
    ct_mismatches.append("revenue_actual_bil")
if abs(gt["Gross_Profit_Bil"].iloc[0] - ct_expected["gross_profit_bil"]) > 1e-2:
    ct_mismatches.append("gross_profit_bil")
if int(gt["VIP_Customer_Count"].iloc[0]) != ct_expected["vip_customer_count"]:
    ct_mismatches.append("vip_customer_count")

print(f"2.1. Control Totals trên GRAND TOTAL tính độc lập: [{'PASS' if not ct_mismatches else 'FAIL'}] (mismatches={ct_mismatches})")

# 2B. Cell-by-cell comparison against pnj_kpi_by_region_channel.csv
out_csv = pd.read_csv(os.path.join(BASE_DIR, "pnj_kpi_by_region_channel.csv"), encoding="utf-8-sig")
check_cols = [
    "Revenue_Actual_Bil",
    "Revenue_Budget_Bil",
    "Revenue_Variance_Bil",
    "Budget_Achievement_%",
    "Gross_Profit_Bil",
    "Gross_Margin_%",
    "VIP_Customer_Count",
    "Rev_per_VIP_Mil",
]

merged = pd.merge(
    indep_full,
    out_csv,
    on=["region_code", "sales_channel"],
    how="outer",
    suffixes=("_indep", "_csv"),
    indicator=True,
)
unmatched_rows = merged[merged["_merge"] != "both"]
cell_errors = []
max_abs_err = 0.0
for _, row in merged[merged["_merge"] == "both"].iterrows():
    for col in check_cols:
        v_indep = float(row[f"{col}_indep"])
        v_csv = float(row[f"{col}_csv"])
        err = abs(v_indep - v_csv)
        if col != "VIP_Customer_Count":
            max_abs_err = max(max_abs_err, err)
            if err > 0.01:
                cell_errors.append((row["region_code"], row["sales_channel"], col, v_indep, v_csv, err))
        else:
            if int(round(v_indep)) != int(round(v_csv)):
                cell_errors.append((row["region_code"], row["sales_channel"], col, v_indep, v_csv, err))

csv_match_status = "PASS" if (len(unmatched_rows) == 0 and len(cell_errors) == 0 and len(out_csv) == 16) else "FAIL"
print(f"2.2. Đối chiếu từng ô pnj_kpi_by_region_channel.csv ({len(out_csv)} dòng × {len(check_cols)} cột = {len(out_csv)*len(check_cols)} ô):")
print(f"     -> [{csv_match_status}] | Unmatched rows={len(unmatched_rows)} | Cell errors (>0.01)={len(cell_errors)} | Max rounding diff={max_abs_err:.6f}")

# 2C. Cross-check Markdown table inside Bao_cao_phan_tich_PNJ.md
with open(os.path.join(BASE_DIR, "Bao_cao_phan_tich_PNJ.md"), "r", encoding="utf-8") as f:
    report_text = f.read()

md_table_lines = [ln.strip() for ln in report_text.splitlines() if ln.strip().startswith("|")]
md_data_rows = md_table_lines[2:]  # skip header + separator
md_table_errors = []
for ln in md_data_rows:
    cells = [c.strip().replace("**", "") for c in ln.strip("|").split("|")]
    reg, ch = cells[0], cells[1]
    nums = [float(c.replace(",", "").replace("%", "").replace("+", "")) for c in cells[2:]]
    ref_row = indep_full[(indep_full["region_code"] == reg) & (indep_full["sales_channel"] == ch)]
    if len(ref_row) != 1:
        md_table_errors.append(f"Row not found: ({reg}, {ch})")
        continue
    ref_vals = [float(ref_row[c].iloc[0]) for c in check_cols]
    for col, v_md, v_ref in zip(check_cols, nums, ref_vals):
        tol = 0 if col == "VIP_Customer_Count" else 0.01
        if abs(v_md - v_ref) > tol:
            md_table_errors.append(f"({reg}, {ch}) {col}: MD={v_md} vs Ref={v_ref:.4f}")

md_tbl_status = "PASS" if (len(md_data_rows) == 16 and len(md_table_errors) == 0) else "FAIL"
print(f"2.3. Đối chiếu bảng Markdown trong Bao_cao_phan_tich_PNJ.md ({len(md_data_rows)} dòng):")
print(f"     -> [{md_tbl_status}] | Errors={len(md_table_errors)}")
if md_table_errors:
    for e in md_table_errors:
        print("        ERROR:", e)

# 2D. Build complete whitelist of independently computed numbers (KPI table + region/channel/product summaries + gaps + corr)
valid_numbers = set()
def add_num(val):
    valid_numbers.add(round(float(val), 2))
    valid_numbers.add(round(float(val), 4))
    valid_numbers.add(round(abs(float(val)), 2))

# From 15 pairs + grand total
for col in check_cols:
    for v in indep_full[col]:
        add_num(v)

# Gaps across 15 pairs
add_num(indep["Budget_Achievement_%"].max() - indep["Budget_Achievement_%"].min())
add_num(indep["Gross_Margin_%"].max() - indep["Gross_Margin_%"].min())
add_num(indep["Rev_per_VIP_Mil"].max() - indep["Rev_per_VIP_Mil"].min())

# Channel summary
ch_sum = raw_df.groupby("sales_channel").agg(
    rev=("revenue_actual_bil", "sum"),
    bud=("revenue_budget_bil", "sum"),
    gp=("gross_profit_bil", "sum"),
    vip=("vip_customer_count", "sum"),
)
ch_sum["var"] = ch_sum["rev"] - ch_sum["bud"]
ch_sum["ach"] = ch_sum["rev"] / ch_sum["bud"] * 100
ch_sum["gm"] = ch_sum["gp"] / ch_sum["rev"] * 100
for col in ["rev", "bud", "gp", "vip", "var", "ach", "gm"]:
    for v in ch_sum[col]:
        add_num(v)

# Product line summary (overall)
pl_sum = raw_df.groupby("product_line").agg(
    rev=("revenue_actual_bil", "sum"),
    bud=("revenue_budget_bil", "sum"),
    gp=("gross_profit_bil", "sum"),
    vip=("vip_customer_count", "sum"),
)
tot_rev_all = raw_df["revenue_actual_bil"].sum()
tot_gp_all = raw_df["gross_profit_bil"].sum()
pl_sum["rev_share"] = pl_sum["rev"] / tot_rev_all * 100
pl_sum["gp_share"] = pl_sum["gp"] / tot_gp_all * 100
pl_sum["gm"] = pl_sum["gp"] / pl_sum["rev"] * 100
pl_sum["ach"] = pl_sum["rev"] / pl_sum["bud"] * 100
for col in ["rev", "bud", "gp", "vip", "rev_share", "gp_share", "gm", "ach"]:
    for v in pl_sum[col]:
        add_num(v)
# Combined jewelry share (3 non-VTC lines)
jew_gp_share = pl_sum.drop("Vang Tai Chinh")["gp_share"].sum()
jew_rev_share = pl_sum.drop("Vang Tai Chinh")["rev_share"].sum()
add_num(jew_gp_share)
add_num(jew_rev_share)

# Per-pair product-line shares & achievement & correlation
vtc_shares = []
for _, r in indep.iterrows():
    sub = raw_df[(raw_df["region_code"] == r["region_code"]) & (raw_df["sales_channel"] == r["sales_channel"])]
    s_tot = sub["revenue_actual_bil"].sum()
    vtc_sh = sub.loc[sub["product_line"] == "Vang Tai Chinh", "revenue_actual_bil"].sum() / s_tot * 100
    vtc_shares.append(vtc_sh)
    add_num(vtc_sh)
    add_num(100.0 - vtc_sh)
    for _, sr in sub.iterrows():
        add_num(sr["revenue_actual_bil"] / s_tot * 100)
        add_num(sr["revenue_actual_bil"] / sr["revenue_budget_bil"] * 100)
        add_num(sr["revenue_variance_bil"])
        add_num(sr["gross_margin_actual_pct"])
corr_val = pd.Series(vtc_shares).corr(indep["Gross_Margin_%"].reset_index(drop=True))
add_num(corr_val)

# Extract Section 2 and Section 3 prose
m_sec2 = re.search(r"##\s*Phần 2.*?(?=##\s*Phần 3)", report_text, flags=re.DOTALL)
m_sec3 = re.search(r"##\s*Phần 3.*", report_text, flags=re.DOTALL)
sec2_text = m_sec2.group(0) if m_sec2 else ""
sec3_text = m_sec3.group(0) if m_sec3 else ""

def extract_numbers_with_context(text):
    # Skip section heading numbers like "Phần 2" and list item prefixes like "1. "
    results = []
    for ln in text.splitlines():
        if ln.strip().startswith("##"):
            continue
        # Remove leading list numbering "1. ", "2. ", "3. "
        ln_body = re.sub(r"^\s*\d+\.\s+", "", ln)
        for m in re.finditer(r"[-+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?%?|[-+]?\d+(?:\.\d+)?%?", ln_body):
            tok = m.group(0)
            start = max(0, m.start() - 20)
            end = min(len(ln_body), m.end() + 25)
            ctx = ln_body[start:end].strip()
            num_val = float(tok.replace(",", "").replace("%", ""))
            results.append((tok, num_val, ctx))
    return results

sec2_nums = extract_numbers_with_context(sec2_text)
sec3_nums = extract_numbers_with_context(sec3_text)

# Benchmarks/thresholds mentioned qualitatively or as action KPIs
action_thresholds = {14.0, 86.0, 25.0, 98.0, 97.0}

print(f"\n2.4. Trích xuất & kiểm toán toàn bộ con số trong Phần 2 ({len(sec2_nums)} số) và Phần 3 ({len(sec3_nums)} số):")
unverified_nums = []
for sec_label, num_list in [("Phần 2", sec2_nums), ("Phần 3", sec3_nums)]:
    print(f"  --- {sec_label} ---")
    for tok, val, ctx in num_list:
        r2 = round(val, 2)
        r4 = round(val, 4)
        if (r2 in valid_numbers) or (r4 in valid_numbers) or (round(abs(val), 2) in valid_numbers):
            tag = "VERIFIED (Khớp Python)"
        elif r2 in action_thresholds:
            tag = "THRESHOLD/TARGET (Ngưỡng quản trị/làm tròn ngữ cảnh)"
        else:
            tag = "UNVERIFIED [!]"
            unverified_nums.append((sec_label, tok, ctx))
        print(f"    * {tok:<10} | {tag:<52} | ...{ctx}...")

num_audit_status = "PASS" if len(unverified_nums) == 0 else "FAIL"
print(f"  => Tổng kết kiểm toán số liệu văn bản: [{num_audit_status}] (số không khớp = {len(unverified_nums)})")

# ==============================================================================
# 3. KIỂM TRA DUNG LƯỢNG & CẤU TRÚC BÁO CÁO (RUBRIC ĐỀ BÀI)
# ==============================================================================
print("\n[HẠNG MỤC 3] KIỂM TRA DUNG LƯỢNG & CẤU TRÚC BÁO CÁO")

has_p1 = bool(re.search(r"##\s*Phần 1", report_text))
has_p2 = bool(re.search(r"##\s*Phần 2", report_text))
has_p3 = bool(re.search(r"##\s*Phần 3", report_text))
sec2_items = len(re.findall(r"^\s*\d+\.\s+", sec2_text, flags=re.MULTILINE))
sec3_items = len(re.findall(r"^\s*\d+\.\s+", sec3_text, flags=re.MULTILINE))
print(f"- Đủ 3 phần bắt buộc: Phần 1={has_p1}, Phần 2={has_p2} ({sec2_items} phát hiện), Phần 3={has_p3} ({sec3_items} khuyến nghị)")

lines = report_text.splitlines()
# Pure prose = exclude markdown table lines AND technical headers (# title, **Kính gửi:** line, ## section headers)
pure_prose_lines = [
    ln for ln in lines
    if not ln.lstrip().startswith("|")
    and not ln.lstrip().startswith("#")
    and not ln.lstrip().startswith("**Kính gửi:**")
    and not ln.lstrip().startswith("**Người nhận:**")
    and not ln.lstrip().startswith("**Người lập:**")
    and ln.strip() != "---"
]
all_prose_lines = [ln for ln in lines if not ln.lstrip().startswith("|") and ln.strip() != "---"]

def count_clean(text):
    cleaned = re.sub(r"[#*_`>|]", " ", text)
    cleaned = re.sub(r"\s-\s|---|–", " ", cleaned)
    return len([t for t in cleaned.split() if re.search(r"[0-9A-Za-zÀ-ỹ]", t)])

wc_pure_prose = count_clean("\n".join(pure_prose_lines))
wc_all_prose = count_clean("\n".join(all_prose_lines))
wc_all_prose_ws = len("\n".join(all_prose_lines).split())
wc_total_clean = count_clean(report_text)
wc_total_ws = len(report_text.split())

print(f"- Số từ văn bản THUẦN (loại bảng MD & tiêu đề kỹ thuật): {wc_pure_prose} từ -> [{'PASS' if 450 <= wc_pure_prose <= 600 else 'FAIL'}]")
print(f"- Số từ phần văn bản (gồm tiêu đề, loại bảng MD)        : {wc_all_prose} từ (split thô: {wc_all_prose_ws}) -> [{'PASS' if 450 <= wc_all_prose <= 600 else 'FAIL'}]")
print(f"- Tổng số từ TOÀN TỆP (gồm cả bảng MD)                  : {wc_total_clean} từ (split thô: {wc_total_ws})")

# ==============================================================================
# 4. KIỂM TRA MINH CHỨNG PHỐI HỢP AI AGENT (prompts_and_audit_log.md)
# ==============================================================================
print("\n[HẠNG MỤC 4] KIỂM TRA MINH CHỨNG AI AGENT (prompts_and_audit_log.md)")
with open(os.path.join(BASE_DIR, "prompts_and_audit_log.md"), "r", encoding="utf-8") as f:
    audit_log_text = f.read()

has_prompt1 = "Bước 1" in audit_log_text
has_prompt2 = "Bước 2" in audit_log_text
has_prompt3 = "Bước 3" in audit_log_text
has_pass_ct = all(x in audit_log_text for x in ["2,451.88", "2,446.70", "461.88", "88,376", "PASS"])
print(f"- Ghi nhận đủ Prompt Bước 1/2/3: {has_prompt1}/{has_prompt2}/{has_prompt3}")
print(f"- Có bảng đối soát Control Totals PASS đầy đủ 4 chỉ tiêu: {has_pass_ct}")
