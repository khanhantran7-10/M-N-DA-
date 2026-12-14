# -*- coding: utf-8 -*-
"""
DA301_S12_BTVN_M2_BT2 - Bước 4: Kiểm toán BI Độc lập (Zero-Trust QA Audit)
Kiểm tra chéo toàn bộ hồ sơ bài tập độc lập từ dữ liệu gốc:
1. Cấu trúc tệp & thư mục evidence/
2. Kiểm toán số học độc lập từng ô pnj_product_line_kpi.csv + bảng Markdown trong báo cáo
3. Trích xuất Regex toàn bộ con số & kiểm tra đơn vị trong Phần 2 và Phần 3 báo cáo
4. Kiểm tra dung lượng từ (500-650 từ) & Rubric đề bài
5. Xuất QA Scorecard & điểm dự kiến thang 10
"""

from pathlib import Path
import re
import sys
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent


def resolve_raw_csv() -> tuple[Path, bool]:
    p_datasets = ROOT / "datasets" / "pnj_executive_kpi_snapshot.csv"
    if p_datasets.exists():
        return p_datasets, True
    p_root = ROOT / "pnj_executive_kpi_snapshot.csv"
    if p_root.exists():
        return p_root, False
    raise FileNotFoundError("Không tìm thấy tệp gốc pnj_executive_kpi_snapshot.csv")


def count_prose_words(md_text: str) -> tuple[int, int, int]:
    """Trả về (văn bản thuần loại trừ bảng, văn bản thuần bỏ tiêu đề #, tổng toàn tệp)."""
    lines = md_text.splitlines()
    prose_lines = []
    prose_no_heading = []
    for line in lines:
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            continue
        if re.match(r"^-{3,}$", s):
            continue
        prose_lines.append(line)
        if not s.startswith("#"):
            prose_no_heading.append(line)

    def _cnt(txt: str) -> int:
        cleaned = re.sub(r"[`*#|]", " ", txt)
        return len([t for t in cleaned.split() if re.search(r"[A-Za-zÀ-ỹ0-9]", t)])

    return _cnt("\n".join(prose_lines)), _cnt("\n".join(prose_no_heading)), _cnt(md_text)


def compute_independent_kpi(df: pd.DataFrame) -> pd.DataFrame:
    """Tính toán độc lập bảng KPI theo product_line hoàn toàn từ dữ liệu gốc."""
    tot_budget = float(df["revenue_budget_bil"].sum())
    tot_actual = float(df["revenue_actual_bil"].sum())
    tot_gp = float(df["gross_profit_bil"].sum())
    tot_vip = int(df["vip_customer_count"].sum())

    g = (
        df.groupby("product_line", as_index=False)
        .agg(
            Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
            Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
            Gross_Profit_Bil=("gross_profit_bil", "sum"),
            VIP_Customer_Count=("vip_customer_count", "sum"),
        )
    )
    g["Revenue_Variance_Bil"] = g["Revenue_Actual_Bil"] - g["Revenue_Budget_Bil"]
    g["Budget_Achievement_%"] = (g["Revenue_Actual_Bil"] / g["Revenue_Budget_Bil"]) * 100.0
    g["Revenue_Share_%"] = (g["Revenue_Actual_Bil"] / tot_actual) * 100.0
    g["Gross_Profit_Share_%"] = (g["Gross_Profit_Bil"] / tot_gp) * 100.0
    g["Share_Gap_pp"] = g["Gross_Profit_Share_%"] - g["Revenue_Share_%"]
    g["Gross_Margin_%"] = (g["Gross_Profit_Bil"] / g["Revenue_Actual_Bil"]) * 100.0
    g["Gross_Profit_per_VIP_Mil"] = (g["Gross_Profit_Bil"] * 1000.0) / g["VIP_Customer_Count"]

    g = g.sort_values("Revenue_Actual_Bil", ascending=False).reset_index(drop=True)
    g["Rank_Revenue"] = g["Revenue_Actual_Bil"].rank(ascending=False, method="min").astype("Int64")
    g["Rank_Gross_Profit"] = g["Gross_Profit_Bil"].rank(ascending=False, method="min").astype("Int64")

    gt = pd.DataFrame(
        [
            {
                "product_line": "GRAND TOTAL",
                "Rank_Revenue": pd.NA,
                "Rank_Gross_Profit": pd.NA,
                "Revenue_Budget_Bil": tot_budget,
                "Revenue_Actual_Bil": tot_actual,
                "Revenue_Variance_Bil": tot_actual - tot_budget,
                "Budget_Achievement_%": (tot_actual / tot_budget) * 100.0,
                "Revenue_Share_%": 100.0,
                "Gross_Profit_Bil": tot_gp,
                "Gross_Profit_Share_%": 100.0,
                "Share_Gap_pp": 0.0,
                "Gross_Margin_%": (tot_gp / tot_actual) * 100.0,
                "VIP_Customer_Count": tot_vip,
                "Gross_Profit_per_VIP_Mil": (tot_gp * 1000.0) / tot_vip,
            }
        ]
    )
    return pd.concat([g, gt], ignore_index=True)


def build_sandbox_fact_registry(df: pd.DataFrame, kpi: pd.DataFrame) -> dict[str, set[float]]:
    """
    Xây dựng kho giá trị chuẩn độc lập theo từng loại đơn vị từ dữ liệu gốc
    để đối chiếu Regex toàn bộ con số xuất hiện trong Phần 2 và Phần 3.
    """
    facts: dict[str, set[float]] = {
        "bil": set(),      # tỷ VNĐ (doanh thu, variance, lợi nhuận gộp)
        "mil": set(),      # triệu VNĐ (GP / VIP)
        "pct": set(),      # % (tỷ trọng, đạt kế hoạch, biên gộp)
        "pp": set(),       # điểm phần trăm (Share_Gap_pp, Margin_Gap_pp)
        "vip": set(),      # số lượng khách VIP
        "ratio": set(),    # tỷ số (ví dụ gấp bao nhiêu lần)
        "count": {1, 2, 3, 4, 5, 11, 60},  # số đếm cấu trúc (5 vùng, 3 kênh, 4 dòng, hạng 1..4)
    }

    # 1. Từ bảng KPI theo dòng sản phẩm & GRAND TOTAL
    for _, r in kpi.iterrows():
        for c in ("Revenue_Budget_Bil", "Revenue_Actual_Bil", "Revenue_Variance_Bil", "Gross_Profit_Bil"):
            facts["bil"].add(round(float(r[c]), 2))
        for c in ("Budget_Achievement_%", "Revenue_Share_%", "Gross_Profit_Share_%", "Gross_Margin_%"):
            facts["pct"].add(round(float(r[c]), 2))
        facts["pp"].add(round(float(r["Share_Gap_pp"]), 2))
        facts["vip"].add(int(r["VIP_Customer_Count"]))
        facts["mil"].add(round(float(r["Gross_Profit_per_VIP_Mil"]), 2))

    # 2. Biên mục tiêu & chênh lệch biên theo product_line
    df_tmp = df.copy()
    df_tmp["gp_budget_bil"] = df_tmp["revenue_budget_bil"] * df_tmp["gross_margin_budget_pct"] / 100.0
    m_grp = df_tmp.groupby("product_line").agg(
        rb=("revenue_budget_bil", "sum"),
        ra=("revenue_actual_bil", "sum"),
        gpb=("gp_budget_bil", "sum"),
        gpa=("gross_profit_bil", "sum"),
    )
    for _, r in m_grp.iterrows():
        mb = (r["gpb"] / r["rb"]) * 100.0
        ma = (r["gpa"] / r["ra"]) * 100.0
        facts["pct"].add(round(float(mb), 2))
        facts["pct"].add(round(float(ma), 2))
        facts["pp"].add(round(float(ma - mb), 2))
        facts["bil"].add(round(float(r["gpa"] - r["gpb"]), 2))

    # 3. Drill-down theo (product_line, region_code), (product_line, sales_channel), và từng dòng chi tiết
    for dim in ("region_code", "sales_channel"):
        sub = df.groupby(["product_line", dim]).agg(
            rb=("revenue_budget_bil", "sum"),
            ra=("revenue_actual_bil", "sum"),
            rv=("revenue_variance_bil", "sum"),
            gp=("gross_profit_bil", "sum"),
            vip=("vip_customer_count", "sum"),
        )
        for _, r in sub.iterrows():
            facts["bil"].add(round(float(r["rb"]), 2))
            facts["bil"].add(round(float(r["ra"]), 2))
            facts["bil"].add(round(float(r["rv"]), 2))
            facts["bil"].add(round(float(r["gp"]), 2))
            facts["pct"].add(round(float((r["gp"] / r["ra"]) * 100.0), 2))
            facts["vip"].add(int(r["vip"]))

    for _, r in df.iterrows():
        facts["bil"].add(round(float(r["revenue_budget_bil"]), 2))
        facts["bil"].add(round(float(r["revenue_actual_bil"]), 2))
        facts["bil"].add(round(float(r["revenue_variance_bil"]), 2))
        facts["bil"].add(round(float(r["gross_profit_bil"]), 2))
        facts["pct"].add(round(float(r["gross_margin_budget_pct"]), 2))
        facts["pct"].add(round(float(r["gross_margin_actual_pct"]), 2))
        facts["vip"].add(int(r["vip_customer_count"]))

    # 4. Tỷ số GP/VIP lớn nhất so với nhỏ nhất (Trang Suc Vang vs Vang Tai Chinh)
    tsv_gp_vip = float(kpi.loc[kpi["product_line"] == "Trang Suc Vang", "Gross_Profit_per_VIP_Mil"].iloc[0])
    vtc_gp_vip = float(kpi.loc[kpi["product_line"] == "Vang Tai Chinh", "Gross_Profit_per_VIP_Mil"].iloc[0])
    exact_ratio = tsv_gp_vip / vtc_gp_vip
    facts["ratio"].update({round(exact_ratio, 1), round(exact_ratio, 2), float(int(exact_ratio))})

    return facts


def parse_markdown_table(md_text: str) -> pd.DataFrame:
    table_lines = [ln.strip() for ln in md_text.splitlines() if ln.strip().startswith("|") and ln.strip().endswith("|")]
    if len(table_lines) < 3:
        return pd.DataFrame()
    headers = [c.strip().strip("`").strip("*") for c in table_lines[0].strip("|").split("|")]
    rows = []
    for ln in table_lines[2:]:
        cells = [c.strip().strip("`").strip("*") for c in ln.strip("|").split("|")]
        if len(cells) == len(headers):
            rows.append(cells)
    return pd.DataFrame(rows, columns=headers)


def main() -> None:
    scorecard: list[tuple[str, str, str]] = []
    raw_csv_path, in_datasets = resolve_raw_csv()
    df_raw = pd.read_csv(raw_csv_path, encoding="utf-8")

    # =========================================================================
    # 1. KIỂM TRA CẤU TRÚC TỆP & THƯ MỤC EVIDENCE/
    # =========================================================================
    required_files = [
        "Bao_cao_phan_tich_PNJ_M2.md",
        "pnj_product_line_kpi.csv",
        "prompts_and_audit_log.md",
        "scripts/analyze_pnj_product_line.py",
    ]
    missing = []
    unreadable = []
    for rel in required_files:
        p = ROOT / rel
        if not p.exists():
            missing.append(rel)
        else:
            try:
                content = p.read_text(encoding="utf-8")
                if len(content.strip()) == 0:
                    unreadable.append(f"{rel} (rỗng)")
            except Exception as e:
                unreadable.append(f"{rel} ({e})")

    if not missing and not unreadable:
        scorecard.append(("1A. Cấu trúc 4 tệp nộp bài bắt buộc", "PASS", f"Đầy đủ 4/4 tệp, đọc tốt UTF-8 (nguồn CSV gốc: {'datasets/' if in_datasets else 'thư mục gốc workspace'})."))
    else:
        scorecard.append(("1A. Cấu trúc 4 tệp nộp bài bắt buộc", "FAIL", f"Thiếu: {missing}; Lỗi đọc: {unreadable}"))

    evidence_dir = ROOT / "evidence"
    img_exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".pdf"}
    if evidence_dir.exists() and evidence_dir.is_dir():
        imgs = [f.name for f in evidence_dir.iterdir() if f.is_file() and f.suffix.lower() in img_exts]
        if imgs:
            scorecard.append(("1B. Thư mục minh chứng evidence/", "PASS", f"Tìm thấy {len(imgs)} tệp minh chứng: {imgs}"))
        else:
            scorecard.append(("1B. Thư mục minh chứng evidence/", "WARN", "Thư mục evidence/ tồn tại nhưng chưa có ảnh chụp màn hình minh chứng."))
    else:
        scorecard.append(("1B. Thư mục minh chứng evidence/", "WARN", "Chưa có thư mục evidence/ chứa ảnh chụp màn hình chạy Sandbox (học viên cần tự chụp/đính kèm khi nộp)."))

    # =========================================================================
    # 2. KIỂM TOÁN SỐ HỌC ĐỘC LẬP
    # =========================================================================
    kpi_expected = compute_independent_kpi(df_raw)
    kpi_actual = pd.read_csv(ROOT / "pnj_product_line_kpi.csv", encoding="utf-8")

    # Kiểm tra Control Totals độc lập trên dữ liệu gốc & CSV
    lines_csv = kpi_actual[kpi_actual["product_line"] != "GRAND TOTAL"]
    gt_csv = kpi_actual[kpi_actual["product_line"] == "GRAND TOTAL"]

    ct_errors = []
    if len(df_raw) != 60:
        ct_errors.append(f"Số dòng gốc = {len(df_raw)} != 60")
    if len(gt_csv) != 1:
        ct_errors.append(f"Thiếu hoặc trùng dòng GRAND TOTAL (count={len(gt_csv)})")

    checks_ct = [
        ("SUM(Revenue_Budget_Bil)", float(lines_csv["Revenue_Budget_Bil"].sum()), 2451.88, 0.01),
        ("SUM(Revenue_Actual_Bil)", float(lines_csv["Revenue_Actual_Bil"].sum()), 2446.70, 0.01),
        ("SUM(Gross_Profit_Bil)", float(lines_csv["Gross_Profit_Bil"].sum()), 461.88, 0.01),
        ("SUM(VIP_Customer_Count)", int(lines_csv["VIP_Customer_Count"].sum()), 88376, 0),
        ("SUM(Revenue_Share_%)", float(lines_csv["Revenue_Share_%"].sum()), 100.00, 0.02),
        ("SUM(Gross_Profit_Share_%)", float(lines_csv["Gross_Profit_Share_%"].sum()), 100.00, 0.02),
        ("SUM(Revenue_Variance_Bil)", float(lines_csv["Revenue_Variance_Bil"].sum()), -5.18, 0.01),
    ]
    for label, val, exp, tol in checks_ct:
        if abs(val - exp) > tol:
            ct_errors.append(f"{label}: {val} vs {exp} (tol {tol})")

    if not ct_errors:
        scorecard.append(("2A. Đối soát 4 Control Totals & tổng tỷ trọng", "PASS", "Khớp 100% (2,451.88 | 2,446.70 | 461.88 | 88,376 | Share=100.00% | Var=-5.18)."))
    else:
        scorecard.append(("2A. Đối soát 4 Control Totals & tổng tỷ trọng", "FAIL", "; ".join(ct_errors)))

    # Đối chiếu từng ô (cell-by-cell) giữa tính toán độc lập và pnj_product_line_kpi.csv
    cell_mismatches = []
    numeric_cols = [
        "Revenue_Budget_Bil", "Revenue_Actual_Bil", "Revenue_Variance_Bil",
        "Budget_Achievement_%", "Revenue_Share_%", "Gross_Profit_Bil",
        "Gross_Profit_Share_%", "Share_Gap_pp", "Gross_Margin_%",
        "VIP_Customer_Count", "Gross_Profit_per_VIP_Mil",
    ]
    merged = pd.merge(kpi_expected, kpi_actual, on="product_line", suffixes=("_exp", "_act"), how="outer")
    if len(merged) != 5:
        cell_mismatches.append(f"Số dòng sau merge không khớp: {len(merged)} != 5")
    else:
        for _, r in merged.iterrows():
            pl = r["product_line"]
            for col in numeric_cols:
                v_exp = float(r[f"{col}_exp"])
                v_act = float(r[f"{col}_act"])
                tol = 0.0 if col == "VIP_Customer_Count" else 0.01
                if abs(v_exp - v_act) > tol:
                    cell_mismatches.append(f"{pl}.{col}: CSV={v_act} vs Độc lập={v_exp:.4f}")
            if pl != "GRAND TOTAL":
                for rk in ("Rank_Revenue", "Rank_Gross_Profit"):
                    if int(r[f"{rk}_exp"]) != int(r[f"{rk}_act"]):
                        cell_mismatches.append(f"{pl}.{rk}: CSV={r[f'{rk}_act']} vs Độc lập={r[f'{rk}_exp']}")

    if not cell_mismatches:
        scorecard.append(("2B. Kiểm toán cell-by-cell pnj_product_line_kpi.csv", "PASS", "100% (63/63 ô dữ liệu & xếp hạng) khớp tính toán độc lập (sai số <= 0.01)."))
    else:
        scorecard.append(("2B. Kiểm toán cell-by-cell pnj_product_line_kpi.csv", "FAIL", "; ".join(cell_mismatches)))

    # Đối chiếu từng ô của bảng Markdown trong Bao_cao_phan_tich_PNJ_M2.md
    report_text = (ROOT / "Bao_cao_phan_tich_PNJ_M2.md").read_text(encoding="utf-8")
    md_tbl = parse_markdown_table(report_text)
    md_tbl_errors = []
    if md_tbl.empty or len(md_tbl) != 5:
        md_tbl_errors.append(f"Bảng Markdown thiếu hoặc không đủ 5 dòng (4 dòng SP + GRAND TOTAL), hiện có {len(md_tbl)} dòng.")
    else:
        col_check_map = [
            "Revenue_Actual_Bil", "Revenue_Budget_Bil", "Revenue_Variance_Bil",
            "Revenue_Share_%", "Gross_Profit_Bil", "Gross_Profit_Share_%",
            "Gross_Margin_%", "VIP_Customer_Count",
        ]
        for _, mr in md_tbl.iterrows():
            pl = mr["product_line"]
            exp_match = kpi_expected[kpi_expected["product_line"] == pl]
            if exp_match.empty:
                md_tbl_errors.append(f"Tên dòng SP không khớp: {pl}")
                continue
            er = exp_match.iloc[0]
            for c in col_check_map:
                if c not in md_tbl.columns:
                    md_tbl_errors.append(f"Thiếu cột {c} trong bảng Markdown")
                    continue
                raw_val = mr[c].replace(",", "").replace("%", "").replace("+", "").strip()
                num_val = float(raw_val)
                exp_val = float(er[c])
                tol = 0.0 if c == "VIP_Customer_Count" else 0.01
                if abs(num_val - exp_val) > tol:
                    md_tbl_errors.append(f"Bảng MD {pl}.{c}: {num_val} vs {exp_val:.4f}")

    if not md_tbl_errors:
        scorecard.append(("2C. Đối chiếu bảng Markdown trong báo cáo vs Sandbox", "PASS", "Khớp 100% toàn bộ 40/40 ô số liệu (5 dòng × 8 cột KPI) với sai số <= 0.01."))
    else:
        scorecard.append(("2C. Đối chiếu bảng Markdown trong báo cáo vs Sandbox", "FAIL", "; ".join(md_tbl_errors)))

    # =========================================================================
    # 3. REGEX AUDIT TOÀN BỘ CON SỐ & ĐƠN VỊ TRONG PHẦN 2 VÀ PHẦN 3
    # =========================================================================
    m_p2 = re.search(r"##\s*Phần\s*2.*?(?=##\s*Phần\s*3)", report_text, flags=re.DOTALL | re.IGNORECASE)
    m_p3 = re.search(r"##\s*Phần\s*3.*", report_text, flags=re.DOTALL | re.IGNORECASE)
    p2_p3_text = (m_p2.group(0) if m_p2 else "") + "\n" + (m_p3.group(0) if m_p3 else "")

    facts = build_sandbox_fact_registry(df_raw, kpi_expected)

    # Tìm tất cả token số kèm ngữ cảnh trước/sau để xác định đơn vị
    # Bắt cả số có dấu +/-, dấu phẩy nghìn, thập phân, ký hiệu % và #rank
    pattern = re.compile(r"(?P<prefix>#?)(?P<num>[+-]?\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)(?P<pct>%)?")
    extracted_audit = []
    regex_errors = []

    for m in pattern.finditer(p2_p3_text):
        start, end = m.span()
        prefix = m.group("prefix")
        raw_num = m.group("num")
        has_pct = bool(m.group("pct"))
        val = float(raw_num.replace(",", ""))

        ctx_before = p2_p3_text[max(0, start - 28):start]
        ctx_after = p2_p3_text[end:min(len(p2_p3_text), end + 28)]
        ctx_line_start = p2_p3_text.rfind("\n", 0, start) + 1
        line_prefix = p2_p3_text[ctx_line_start:start]

        # Phân loại đơn vị theo ngữ cảnh
        unit = "unknown"
        ok = False

        # Bỏ qua số thứ tự tiêu đề ("Phần 2", "Phần 3") và số thứ tự đầu mục ("1. ", "2. ", "3. ")
        if re.search(r"Phần\s*$", ctx_before):
            unit = "section_num"
            ok = val in {2, 3}
        elif line_prefix.strip() == "" and ctx_after.startswith("."):
            unit = "list_index"
            ok = val in {1, 2, 3}
        elif prefix == "#":
            unit = "rank"
            ok = val in {1, 2, 3, 4}
        elif has_pct:
            unit = "%"
            ok = any(abs(val - ref) <= 0.01 for ref in facts["pct"])
        elif re.match(r"[\s`]*pp\b", ctx_after) or re.match(r"[\s`]*điểm phần trăm", ctx_after):
            unit = "pp"
            ok = any(abs(val - ref) <= 0.01 for ref in facts["pp"])
        elif re.match(r"[\s`]*tỷ", ctx_after):
            unit = "tỷ VNĐ"
            ok = any(abs(val - ref) <= 0.01 for ref in facts["bil"])
        elif re.match(r"[\s`]*triệu", ctx_after) or ("và" in ctx_before[-6:] and "triệu" in ctx_after):
            unit = "triệu VNĐ"
            ok = any(abs(val - ref) <= 0.01 for ref in facts["mil"])
        elif re.match(r"[\s`]*khách", ctx_after) or re.match(r"[\s`]*KH\b", ctx_after):
            unit = "khách VIP"
            ok = int(val) in facts["vip"]
        elif re.match(r"[\s`]*lần", ctx_after):
            unit = "tỷ số (lần)"
            ok = any(abs(val - ref) <= 0.2 for ref in facts["ratio"])
        elif re.match(r"[\s`]*(vùng|kênh|dòng)", ctx_after):
            unit = "số lượng phân loại"
            ok = val in facts["count"]
        else:
            # Kiểm tra trường hợp số nằm trong cặp liệt kê cùng đơn vị phía sau (ví dụ: `6.14` và `6.02` triệu VNĐ)
            if "triệu" in ctx_after:
                unit = "triệu VNĐ"
                ok = any(abs(val - ref) <= 0.01 for ref in facts["mil"])
            elif "tỷ" in ctx_after:
                unit = "tỷ VNĐ"
                ok = any(abs(val - ref) <= 0.01 for ref in facts["bil"])
            else:
                unit = "không rõ đơn vị"
                ok = False

        token_display = f"{prefix}{raw_num}{'%' if has_pct else ''}"
        extracted_audit.append((token_display, unit, ok, ctx_before.strip()[-18:] + " [" + token_display + "] " + ctx_after.strip()[:18]))
        if not ok:
            regex_errors.append(f"{token_display} (đơn vị nhận diện: {unit}) — ngữ cảnh: '...{ctx_before[-15:]}{token_display}{ctx_after[:18]}...'")

    if not regex_errors:
        scorecard.append(
            (
                "3. Regex kiểm toán mọi con số & đơn vị (Phần 2 & 3)",
                "PASS",
                f"Trích xuất & xác thực {len(extracted_audit)}/{len(extracted_audit)} con số khớp 100% dữ liệu Sandbox và đúng đơn vị.",
            )
        )
    else:
        scorecard.append(
            (
                "3. Regex kiểm toán mọi con số & đơn vị (Phần 2 & 3)",
                "FAIL",
                f"Phát hiện {len(regex_errors)} số không khớp/sai đơn vị: " + " | ".join(regex_errors),
            )
        )

    # =========================================================================
    # 4. KIỂM TRA DUNG LƯỢNG TỪ & RUBRIC ĐỀ BÀI
    # =========================================================================
    prose_words, prose_no_h, total_words = count_prose_words(report_text)
    if 500 <= prose_words <= 650:
        scorecard.append(
            (
                "4A. Dung lượng văn bản thuần (500–650 từ)",
                "PASS",
                f"Văn bản thuần = {prose_words} từ (bỏ tiêu đề: {prose_no_h} từ; tổng toàn tệp gồm bảng: {total_words} từ).",
            )
        )
    else:
        scorecard.append(
            (
                "4A. Dung lượng văn bản thuần (500–650 từ)",
                "FAIL",
                f"Văn bản thuần = {prose_words} từ — ngoài ngưỡng 500–650 từ!",
            )
        )

    # Kiểm tra Rubric cấu trúc & nội dung
    has_p1 = bool(re.search(r"##\s*Phần\s*1", report_text, re.IGNORECASE))
    has_p2 = bool(m_p2)
    has_p3 = bool(m_p3)
    has_table = (not md_tbl.empty) and ("GRAND TOTAL" in md_tbl["product_line"].values)
    has_paradox = all(
        kw in (m_p2.group(0) if m_p2 else "")
        for kw in ("PNJSilver", "Trang Suc Vang", "Vang Tai Chinh", "Share_Gap_pp", "18.88%")
    )
    findings_cnt = len(re.findall(r"(?m)^\s*\d+\.\s+\*\*", m_p2.group(0))) if m_p2 else 0
    recs_cnt = len(re.findall(r"(?m)^\s*\d+\.\s+\*\*", m_p3.group(0))) if m_p3 else 0

    rubric_issues = []
    if not (has_p1 and has_p2 and has_p3):
        rubric_issues.append("Thiếu 1 trong 3 phần bắt buộc")
    if not has_table:
        rubric_issues.append("Thiếu bảng tỷ trọng hoặc dòng GRAND TOTAL")
    if not has_paradox:
        rubric_issues.append("Chưa giải thích đủ nghịch lý doanh thu vs lợi nhuận gộp")
    if findings_cnt < 2:
        rubric_issues.append(f"Số phát hiện định lượng < 2 (hiện có {findings_cnt})")
    if recs_cnt < 2:
        rubric_issues.append(f"Số khuyến nghị khả thi < 2 (hiện có {recs_cnt})")

    if not rubric_issues:
        scorecard.append(
            (
                "4B. Kiểm tra Rubric cấu trúc & nội dung DA301",
                "PASS",
                f"Đủ 3/3 phần, có bảng + GRAND TOTAL, giải thích rõ nghịch lý DT vs LNG, {findings_cnt} phát hiện định lượng (>=2) & {recs_cnt} khuyến nghị (>=2).",
            )
        )
    else:
        scorecard.append(("4B. Kiểm tra Rubric cấu trúc & nội dung DA301", "FAIL", "; ".join(rubric_issues)))

    # =========================================================================
    # 5. IN BẢNG QA SCORECARD & TÍNH ĐIỂM DỰ KIẾN THANG 10
    # =========================================================================
    print("=" * 95)
    print("BÁO CÁO KIỂM TOÁN BI ĐỘC LẬP (ZERO-TRUST QA AUDIT) — DA301_S12_BTVN_M2_BT2")
    print("=" * 95)

    print("\n| Hạng mục kiểm toán | Trạng thái | Chi tiết kiểm chứng độc lập |")
    print("| :--- | :---: | :--- |")
    fail_cnt = 0
    warn_cnt = 0
    pass_cnt = 0
    for item, status, detail in scorecard:
        if status == "FAIL":
            fail_cnt += 1
        elif status == "WARN":
            warn_cnt += 1
        else:
            pass_cnt += 1
        print(f"| {item} | **{status}** | {detail} |")

    # Tính điểm dự kiến thang 10
    # - Kỹ thuật dữ liệu, Control Totals, Cell-by-cell, Bảng MD, Regex, Wordcount, Rubric: 9.5 điểm kỹ thuật + 0.5 điểm evidence screenshots
    tech_score = 10.0 - (fail_cnt * 1.5)
    evidence_deduction = 0.5 if warn_cnt > 0 else 0.0
    final_score = max(0.0, tech_score - evidence_deduction)

    print("\n" + "-" * 95)
    print(f"TỔNG HỢP: {pass_cnt} PASS | {warn_cnt} WARN | {fail_cnt} FAIL")
    print(f"ĐIỂM KỸ THUẬT (Báo cáo + CSV + Audit Log + Code): {tech_score:.1f} / 10.0")
    if warn_cnt > 0:
        print(
            f"ĐIỂM DỰ KIẾN HIỆN TẠI (chưa đính kèm ảnh chụp trong evidence/): {final_score:.1f} / 10.0 "
            f"(đạt 10.0 / 10.0 ngay sau khi học viên bổ sung ảnh chụp màn hình vào evidence/)."
        )
    else:
        print(f"ĐIỂM DỰ KIẾN: {final_score:.1f} / 10.0")
    print("-" * 95)

    print("\n[PHỤ LỤC] DANH SÁCH CON SỐ TRÍCH XUẤT REGEX TỪ PHẦN 2 & PHẦN 3:")
    print(f"{'STT':<4} {'Số trích xuất':<14} {'Đơn vị':<20} {'KQ':<6} {'Ngữ cảnh'}")
    print(f"{'-'*4} {'-'*14} {'-'*20} {'-'*6} {'-'*45}")
    for idx, (tok, unit, ok, ctx) in enumerate(extracted_audit, start=1):
        print(f"{idx:<4} {tok:<14} {unit:<20} {'PASS' if ok else 'FAIL':<6} {ctx}")

    if fail_cnt > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
