# -*- coding: utf-8 -*-
"""
DA301_S12_BTVN_M2_BT2 - Bước 2: Phân tích KPI theo Dòng sản phẩm (product_line)
Tính toàn bộ chỉ tiêu gia quyền bằng Python Sandbox, đối soát 100% Control Totals,
phân tích drill-down nguyên nhân gốc rễ và xuất bảng pnj_product_line_kpi.csv.
"""

from pathlib import Path
import sys
import pandas as pd

# Đảm bảo hiển thị tiếng Việt UTF-8 sạch trên Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


WORKSPACE_ROOT = Path(__file__).resolve().parent.parent


def resolve_data_path(filename: str) -> Path:
    preferred = WORKSPACE_ROOT / "datasets" / filename
    if preferred.exists():
        return preferred
    fallback = WORKSPACE_ROOT / filename
    if fallback.exists():
        return fallback
    raise FileNotFoundError(f"Không tìm thấy tệp '{filename}'.")


def print_section(title: str) -> None:
    line = "=" * 90
    print(f"\n{line}\n{title}\n{line}")


def format_markdown_table(headers: list[str], rows: list[list[str]], alignments: list[str]) -> str:
    align_map = {"l": ":---", "r": "---:", "c": ":---:"}
    sep = [align_map[a] for a in alignments]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(sep) + " |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def main() -> None:
    print_section("BƯỚC 2: PHÂN TÍCH KPI CỐT LÕI THEO DÒNG SẢN PHẨM (PRODUCT LINE)")

    csv_path = resolve_data_path("pnj_executive_kpi_snapshot.csv")
    df = pd.read_csv(csv_path, encoding="utf-8")

    # 1. Chuẩn hóa khoảng trắng thừa nếu có, giữ nguyên 60 bản ghi
    cat_cols = ["region_code", "sales_channel", "product_line", "month_period"]
    stripped_changes = 0
    for col in cat_cols:
        before = df[col].astype(str)
        after = before.str.strip()
        stripped_changes += int((before != after).sum())
        df[col] = after

    assert len(df) == 60, f"Số bản ghi bị thay đổi: {len(df)} != 60"
    print(f"[1] Đọc & chuẩn hóa dữ liệu: {len(df)} bản ghi nguyên vẹn (số ô strip thay đổi: {stripped_changes}).")

    # Control Totals gốc trên toàn bảng
    total_rev_budget = float(df["revenue_budget_bil"].sum())
    total_rev_actual = float(df["revenue_actual_bil"].sum())
    total_gross_profit = float(df["gross_profit_bil"].sum())
    total_vip_count = int(df["vip_customer_count"].sum())

    # 2. Nhóm theo product_line và tính toàn bộ KPI gia quyền từ tổng nhóm
    grp = (
        df.groupby("product_line", as_index=False)
        .agg(
            Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
            Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
            Gross_Profit_Bil=("gross_profit_bil", "sum"),
            VIP_Customer_Count=("vip_customer_count", "sum"),
        )
    )

    grp["Revenue_Variance_Bil"] = grp["Revenue_Actual_Bil"] - grp["Revenue_Budget_Bil"]
    grp["Budget_Achievement_%"] = (grp["Revenue_Actual_Bil"] / grp["Revenue_Budget_Bil"]) * 100.0
    grp["Revenue_Share_%"] = (grp["Revenue_Actual_Bil"] / total_rev_actual) * 100.0
    grp["Gross_Profit_Share_%"] = (grp["Gross_Profit_Bil"] / total_gross_profit) * 100.0
    grp["Share_Gap_pp"] = grp["Gross_Profit_Share_%"] - grp["Revenue_Share_%"]
    grp["Gross_Margin_%"] = (grp["Gross_Profit_Bil"] / grp["Revenue_Actual_Bil"]) * 100.0
    grp["Gross_Profit_per_VIP_Mil"] = (grp["Gross_Profit_Bil"] * 1_000.0) / grp["VIP_Customer_Count"]

    # 3. Sắp xếp giảm dần theo Revenue_Actual_Bil & thêm cột xếp hạng
    grp = grp.sort_values("Revenue_Actual_Bil", ascending=False).reset_index(drop=True)
    grp["Rank_Revenue"] = grp["Revenue_Actual_Bil"].rank(ascending=False, method="min").astype("Int64")
    grp["Rank_Gross_Profit"] = grp["Gross_Profit_Bil"].rank(ascending=False, method="min").astype("Int64")

    ordered_cols = [
        "product_line",
        "Rank_Revenue",
        "Rank_Gross_Profit",
        "Revenue_Budget_Bil",
        "Revenue_Actual_Bil",
        "Revenue_Variance_Bil",
        "Budget_Achievement_%",
        "Revenue_Share_%",
        "Gross_Profit_Bil",
        "Gross_Profit_Share_%",
        "Share_Gap_pp",
        "Gross_Margin_%",
        "VIP_Customer_Count",
        "Gross_Profit_per_VIP_Mil",
    ]
    grp = grp[ordered_cols]

    # 4. Đối soát chéo 100% bằng assert trước khi ghép GRAND TOTAL
    sum_budget = float(grp["Revenue_Budget_Bil"].sum())
    sum_actual = float(grp["Revenue_Actual_Bil"].sum())
    sum_variance = float(grp["Revenue_Variance_Bil"].sum())
    sum_gp = float(grp["Gross_Profit_Bil"].sum())
    sum_vip = int(grp["VIP_Customer_Count"].sum())
    sum_rev_share = float(grp["Revenue_Share_%"].sum())
    sum_gp_share = float(grp["Gross_Profit_Share_%"].sum())

    assert abs(sum_budget - 2451.88) <= 1e-2, f"Revenue_Budget_Bil lệch: {sum_budget}"
    assert abs(sum_actual - 2446.70) <= 1e-2, f"Revenue_Actual_Bil lệch: {sum_actual}"
    assert abs(sum_gp - 461.88) <= 1e-2, f"Gross_Profit_Bil lệch: {sum_gp}"
    assert sum_vip == 88376, f"VIP_Customer_Count lệch: {sum_vip}"
    assert abs(sum_rev_share - 100.0) <= 1e-6, f"SUM(Revenue_Share_%) != 100: {sum_rev_share}"
    assert abs(sum_gp_share - 100.0) <= 1e-6, f"SUM(Gross_Profit_Share_%) != 100: {sum_gp_share}"
    expected_var = 2446.70 - 2451.88
    assert abs(sum_variance - expected_var) <= 1e-2, (
        f"SUM(Revenue_Variance_Bil) lệch: {sum_variance} vs {expected_var}"
    )

    # Tạo dòng GRAND TOTAL (tất cả tỷ lệ đều tính gia quyền từ tổng cộng)
    grand_total = pd.DataFrame(
        [
            {
                "product_line": "GRAND TOTAL",
                "Rank_Revenue": pd.NA,
                "Rank_Gross_Profit": pd.NA,
                "Revenue_Budget_Bil": sum_budget,
                "Revenue_Actual_Bil": sum_actual,
                "Revenue_Variance_Bil": sum_actual - sum_budget,
                "Budget_Achievement_%": (sum_actual / sum_budget) * 100.0,
                "Revenue_Share_%": sum_rev_share,
                "Gross_Profit_Bil": sum_gp,
                "Gross_Profit_Share_%": sum_gp_share,
                "Share_Gap_pp": sum_gp_share - sum_rev_share,
                "Gross_Margin_%": (sum_gp / sum_actual) * 100.0,
                "VIP_Customer_Count": sum_vip,
                "Gross_Profit_per_VIP_Mil": (sum_gp * 1_000.0) / sum_vip,
            }
        ]
    )

    final_kpi = pd.concat([grp, grand_total], ignore_index=True)

    # Xuất CSV với độ chính xác rõ ràng, nhất quán
    export_df = final_kpi.copy()
    round_spec = {
        "Revenue_Budget_Bil": 2,
        "Revenue_Actual_Bil": 2,
        "Revenue_Variance_Bil": 2,
        "Budget_Achievement_%": 2,
        "Revenue_Share_%": 2,
        "Gross_Profit_Bil": 4,
        "Gross_Profit_Share_%": 2,
        "Share_Gap_pp": 2,
        "Gross_Margin_%": 2,
        "Gross_Profit_per_VIP_Mil": 2,
    }
    for col, digits in round_spec.items():
        export_df[col] = export_df[col].round(digits)

    out_csv_path = WORKSPACE_ROOT / "pnj_product_line_kpi.csv"
    export_df.to_csv(out_csv_path, index=False, encoding="utf-8")

    # Kiểm chứng lại từ chính tệp CSV vừa xuất
    recheck = pd.read_csv(out_csv_path, encoding="utf-8")
    recheck_lines = recheck[recheck["product_line"] != "GRAND TOTAL"]
    assert abs(recheck_lines["Revenue_Budget_Bil"].sum() - 2451.88) <= 1e-2
    assert abs(recheck_lines["Revenue_Actual_Bil"].sum() - 2446.70) <= 1e-2
    assert abs(recheck_lines["Gross_Profit_Bil"].sum() - 461.88) <= 1e-2
    assert int(recheck_lines["VIP_Customer_Count"].sum()) == 88376
    assert abs(recheck_lines["Revenue_Share_%"].sum() - 100.0) <= 0.05  # sai số làm tròn 2 chữ số
    assert abs(recheck_lines["Gross_Profit_Share_%"].sum() - 100.0) <= 0.05

    print_section("[2] BẢNG KPI CỐT LÕI THEO DÒNG SẢN PHẨM (MARKDOWN)")
    headers_full = [
        "Product Line",
        "Rank Rev",
        "Rank GP",
        "Rev Budget (tỷ)",
        "Rev Actual (tỷ)",
        "Rev Variance (tỷ)",
        "Budget Achv (%)",
        "Rev Share (%)",
        "Gross Profit (tỷ)",
        "GP Share (%)",
        "Share Gap (pp)",
        "Gross Margin (%)",
        "VIP Count",
        "GP / VIP (tr VNĐ)",
    ]
    rows_full = []
    for _, r in final_kpi.iterrows():
        is_total = r["product_line"] == "GRAND TOTAL"
        pl = f"**{r['product_line']}**" if is_total else str(r["product_line"])
        rk_rev = "-" if pd.isna(r["Rank_Revenue"]) else f"#{int(r['Rank_Revenue'])}"
        rk_gp = "-" if pd.isna(r["Rank_Gross_Profit"]) else f"#{int(r['Rank_Gross_Profit'])}"
        rows_full.append(
            [
                pl,
                rk_rev,
                rk_gp,
                f"{r['Revenue_Budget_Bil']:,.2f}",
                f"{r['Revenue_Actual_Bil']:,.2f}",
                f"{r['Revenue_Variance_Bil']:+,.2f}",
                f"{r['Budget_Achievement_%']:.2f}%",
                f"{r['Revenue_Share_%']:.2f}%",
                f"{r['Gross_Profit_Bil']:,.2f}",
                f"{r['Gross_Profit_Share_%']:.2f}%",
                f"{r['Share_Gap_pp']:+.2f}",
                f"{r['Gross_Margin_%']:.2f}%",
                f"{int(r['VIP_Customer_Count']):,}",
                f"{r['Gross_Profit_per_VIP_Mil']:.2f}",
            ]
        )
    print(
        format_markdown_table(
            headers_full,
            rows_full,
            ["l", "c", "c", "r", "r", "r", "r", "r", "r", "r", "r", "r", "r", "r"],
        )
    )

    print_section("[3] ĐỐI SOÁT CHÉO 100% CONTROL TOTALS (ASSERT PASS)")
    assert_rows = [
        ["SUM(Revenue_Budget_Bil)", f"{sum_budget:,.2f} tỷ", "2,451.88 tỷ", f"{abs(sum_budget - 2451.88):.6f}", "PASS"],
        ["SUM(Revenue_Actual_Bil)", f"{sum_actual:,.2f} tỷ", "2,446.70 tỷ", f"{abs(sum_actual - 2446.70):.6f}", "PASS"],
        ["SUM(Revenue_Variance_Bil)", f"{sum_variance:+,.2f} tỷ", f"{expected_var:+,.2f} tỷ", f"{abs(sum_variance - expected_var):.6f}", "PASS"],
        ["SUM(Gross_Profit_Bil)", f"{sum_gp:,.4f} tỷ", "461.88 tỷ", f"{abs(sum_gp - 461.88):.6f}", "PASS"],
        ["SUM(VIP_Customer_Count)", f"{sum_vip:,} KH", "88,376 KH", f"{abs(sum_vip - 88376)}", "PASS"],
        ["SUM(Revenue_Share_%)", f"{sum_rev_share:.6f}%", "100.00%", f"{abs(sum_rev_share - 100.0):.8f}", "PASS"],
        ["SUM(Gross_Profit_Share_%)", f"{sum_gp_share:.6f}%", "100.00%", f"{abs(sum_gp_share - 100.0):.8f}", "PASS"],
    ]
    print(
        format_markdown_table(
            ["Chỉ tiêu đối soát", "Tổng cộng dồn từ bảng KPI", "Chuẩn Control Total", "Chênh lệch tuyệt đối", "Trạng thái"],
            assert_rows,
            ["l", "r", "r", "r", "c"],
        )
    )

    # 5. Phân tích nguyên nhân gốc rễ (Drill-down phụ trợ)
    print_section("[4] DRILL-DOWN PHỤ TRỢ: SO SÁNH BIÊN LỢI NHUẬN THỰC TẾ VS MỤC TIÊU (GIA QUYỀN)")
    df["gross_profit_budget_bil"] = df["revenue_budget_bil"] * (df["gross_margin_budget_pct"] / 100.0)
    margin_dd = (
        df.groupby("product_line", as_index=False)
        .agg(
            Revenue_Budget_Bil=("revenue_budget_bil", "sum"),
            Revenue_Actual_Bil=("revenue_actual_bil", "sum"),
            GP_Budget_Bil=("gross_profit_budget_bil", "sum"),
            GP_Actual_Bil=("gross_profit_bil", "sum"),
        )
    )
    margin_dd["Margin_Budget_%"] = (margin_dd["GP_Budget_Bil"] / margin_dd["Revenue_Budget_Bil"]) * 100.0
    margin_dd["Margin_Actual_%"] = (margin_dd["GP_Actual_Bil"] / margin_dd["Revenue_Actual_Bil"]) * 100.0
    margin_dd["Margin_Gap_pp"] = margin_dd["Margin_Actual_%"] - margin_dd["Margin_Budget_%"]
    margin_dd["GP_Variance_Bil"] = margin_dd["GP_Actual_Bil"] - margin_dd["GP_Budget_Bil"]
    margin_dd = margin_dd.sort_values("Revenue_Actual_Bil", ascending=False)

    tot_gp_budget = float(margin_dd["GP_Budget_Bil"].sum())
    tot_margin_budget = (tot_gp_budget / total_rev_budget) * 100.0
    tot_margin_actual = (total_gross_profit / total_rev_actual) * 100.0

    m_rows = []
    for _, r in margin_dd.iterrows():
        m_rows.append(
            [
                str(r["product_line"]),
                f"{r['Margin_Budget_%']:.2f}%",
                f"{r['Margin_Actual_%']:.2f}%",
                f"{r['Margin_Gap_pp']:+.2f} pp",
                f"{r['GP_Budget_Bil']:,.2f}",
                f"{r['GP_Actual_Bil']:,.2f}",
                f"{r['GP_Variance_Bil']:+,.2f}",
            ]
        )
    m_rows.append(
        [
            "**GRAND TOTAL (Gia quyền)**",
            f"{tot_margin_budget:.2f}%",
            f"{tot_margin_actual:.2f}%",
            f"{tot_margin_actual - tot_margin_budget:+.2f} pp",
            f"{tot_gp_budget:,.2f}",
            f"{total_gross_profit:,.2f}",
            f"{total_gross_profit - tot_gp_budget:+,.2f}",
        ]
    )
    print(
        format_markdown_table(
            ["Product Line", "Biên mục tiêu (%)", "Biên thực tế (%)", "Chênh lệch biên", "LN gộp KH (tỷ)", "LN gộp TT (tỷ)", "Chênh lệch LN gộp (tỷ)"],
            m_rows,
            ["l", "r", "r", "r", "r", "r", "r"],
        )
    )

    # 5b. Drill-down vùng & kênh ở các dòng sản phẩm âm kế hoạch
    print_section("[5] DRILL-DOWN NGUYÊN NHÂN HỤT KẾ HOẠCH Ở CÁC DÒNG SẢN PHẨM ÂM VARIANCE")
    neg_lines = grp[grp["Revenue_Variance_Bil"] < 0]["product_line"].tolist()
    print(f"Các dòng sản phẩm âm kế hoạch doanh thu: {neg_lines}\n")

    for pl in neg_lines:
        sub = df[df["product_line"] == pl].copy()
        pl_var = float(sub["revenue_variance_bil"].sum())
        print(f"### Dòng sản phẩm: {pl} (Tổng Revenue_Variance_Bil = {pl_var:+,.2f} tỷ VNĐ)")

        by_reg = (
            sub.groupby("region_code", as_index=False)
            .agg(
                Rev_Budget=("revenue_budget_bil", "sum"),
                Rev_Actual=("revenue_actual_bil", "sum"),
                Rev_Var=("revenue_variance_bil", "sum"),
                GP_Actual=("gross_profit_bil", "sum"),
            )
            .sort_values("Rev_Var", ascending=True)
        )
        by_reg["Gross_Margin_%"] = (by_reg["GP_Actual"] / by_reg["Rev_Actual"]) * 100.0
        print("\n- Theo Vùng (Region) - sắp xếp kéo hụt mạnh nhất lên đầu:")
        print(
            format_markdown_table(
                ["Region", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "Gross Margin (%)"],
                [
                    [r["region_code"], f"{r['Rev_Budget']:.2f}", f"{r['Rev_Actual']:.2f}", f"{r['Rev_Var']:+.2f}", f"{r['Gross_Margin_%']:.2f}%"]
                    for _, r in by_reg.iterrows()
                ],
                ["l", "r", "r", "r", "r"],
            )
        )

        by_ch = (
            sub.groupby("sales_channel", as_index=False)
            .agg(
                Rev_Budget=("revenue_budget_bil", "sum"),
                Rev_Actual=("revenue_actual_bil", "sum"),
                Rev_Var=("revenue_variance_bil", "sum"),
                GP_Actual=("gross_profit_bil", "sum"),
            )
            .sort_values("Rev_Var", ascending=True)
        )
        by_ch["Gross_Margin_%"] = (by_ch["GP_Actual"] / by_ch["Rev_Actual"]) * 100.0
        print("\n- Theo Kênh bán (Channel) - sắp xếp kéo hụt mạnh nhất lên đầu:")
        print(
            format_markdown_table(
                ["Sales Channel", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "Gross Margin (%)"],
                [
                    [r["sales_channel"], f"{r['Rev_Budget']:.2f}", f"{r['Rev_Actual']:.2f}", f"{r['Rev_Var']:+.2f}", f"{r['Gross_Margin_%']:.2f}%"]
                    for _, r in by_ch.iterrows()
                ],
                ["l", "r", "r", "r", "r"],
            )
        )

        top_drag_cells = sub.sort_values("revenue_variance_bil", ascending=True).head(5)
        print("\n- Top 5 tổ hợp (Vùng x Kênh) kéo hụt mạnh nhất:")
        print(
            format_markdown_table(
                ["Region", "Sales Channel", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "Gross Margin (%)"],
                [
                    [
                        r["region_code"],
                        r["sales_channel"],
                        f"{r['revenue_budget_bil']:.2f}",
                        f"{r['revenue_actual_bil']:.2f}",
                        f"{r['revenue_variance_bil']:+.2f}",
                        f"{(r['gross_profit_bil']/r['revenue_actual_bil'])*100:.2f}%",
                    ]
                    for _, r in top_drag_cells.iterrows()
                ],
                ["l", "l", "r", "r", "r", "r"],
            )
        )
        print()

    # 5c. Drill-down vùng & kênh vượt kế hoạch tốt nhất ở dòng biên lợi nhuận cao
    print_section("[6] DRILL-DOWN ĐIỂM SÁNG VƯỢT KẾ HOẠCH Ở DÒNG BIÊN LỢI NHUẬN CAO")
    # Dòng biên cao nhất: Trang Suc Vang (~29.69%) và nhóm trang sức biên cao (>20%)
    high_margin_lines = grp[grp["Gross_Margin_%"] >= 20.0]["product_line"].tolist()
    print(f"Các dòng biên lợi nhuận cao (>= 20%): {high_margin_lines}\n")

    # Chi tiết riêng dòng biên cao nhất: Trang Suc Vang
    tsv = df[df["product_line"] == "Trang Suc Vang"].copy()
    tsv_margin = (tsv["gross_profit_bil"].sum() / tsv["revenue_actual_bil"].sum()) * 100.0
    tsv_var = float(tsv["revenue_variance_bil"].sum())
    print(f"### A. Dòng biên cao nhất: Trang Suc Vang (Biên thực tế {tsv_margin:.2f}%, Tổng Variance = {tsv_var:+,.2f} tỷ)")
    tsv_reg = (
        tsv.groupby("region_code", as_index=False)
        .agg(Rev_Budget=("revenue_budget_bil", "sum"), Rev_Actual=("revenue_actual_bil", "sum"), Rev_Var=("revenue_variance_bil", "sum"), GP_Actual=("gross_profit_bil", "sum"))
        .sort_values("Rev_Var", ascending=False)
    )
    tsv_reg["Gross_Margin_%"] = (tsv_reg["GP_Actual"] / tsv_reg["Rev_Actual"]) * 100.0
    print("\n- Theo Vùng (Region):")
    print(
        format_markdown_table(
            ["Region", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "Gross Margin (%)"],
            [
                [r["region_code"], f"{r['Rev_Budget']:.2f}", f"{r['Rev_Actual']:.2f}", f"{r['Rev_Var']:+.2f}", f"{r['Gross_Margin_%']:.2f}%"]
                for _, r in tsv_reg.iterrows()
            ],
            ["l", "r", "r", "r", "r"],
        )
    )

    tsv_ch = (
        tsv.groupby("sales_channel", as_index=False)
        .agg(Rev_Budget=("revenue_budget_bil", "sum"), Rev_Actual=("revenue_actual_bil", "sum"), Rev_Var=("revenue_variance_bil", "sum"), GP_Actual=("gross_profit_bil", "sum"))
        .sort_values("Rev_Var", ascending=False)
    )
    tsv_ch["Gross_Margin_%"] = (tsv_ch["GP_Actual"] / tsv_ch["Rev_Actual"]) * 100.0
    print("\n- Theo Kênh bán (Channel):")
    print(
        format_markdown_table(
            ["Sales Channel", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "Gross Margin (%)"],
            [
                [r["sales_channel"], f"{r['Rev_Budget']:.2f}", f"{r['Rev_Actual']:.2f}", f"{r['Rev_Var']:+.2f}", f"{r['Gross_Margin_%']:.2f}%"]
                for _, r in tsv_ch.iterrows()
            ],
            ["l", "r", "r", "r", "r"],
        )
    )

    tsv_top = tsv.sort_values("revenue_variance_bil", ascending=False).head(5)
    print("\n- Top 5 tổ hợp (Vùng x Kênh) vượt kế hoạch tốt nhất ở Trang Suc Vang:")
    print(
        format_markdown_table(
            ["Region", "Sales Channel", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "Gross Margin (%)"],
            [
                [
                    r["region_code"],
                    r["sales_channel"],
                    f"{r['revenue_budget_bil']:.2f}",
                    f"{r['revenue_actual_bil']:.2f}",
                    f"{r['revenue_variance_bil']:+.2f}",
                    f"{(r['gross_profit_bil']/r['revenue_actual_bil'])*100:.2f}%",
                ]
                for _, r in tsv_top.iterrows()
            ],
            ["l", "l", "r", "r", "r", "r"],
        )
    )

    # Top vượt kế hoạch trên toàn nhóm 3 dòng biên cao (>= 20%)
    hm_df = df[df["product_line"].isin(high_margin_lines)].copy()
    hm_top = hm_df.sort_values("revenue_variance_bil", ascending=False).head(8)
    print("\n### B. Top 8 tổ hợp (Dòng SP x Vùng x Kênh) vượt kế hoạch tốt nhất trên toàn nhóm biên cao (>= 20%):")
    print(
        format_markdown_table(
            ["Product Line", "Region", "Sales Channel", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "Gross Margin (%)"],
            [
                [
                    r["product_line"],
                    r["region_code"],
                    r["sales_channel"],
                    f"{r['revenue_budget_bil']:.2f}",
                    f"{r['revenue_actual_bil']:.2f}",
                    f"{r['revenue_variance_bil']:+.2f}",
                    f"{(r['gross_profit_bil']/r['revenue_actual_bil'])*100:.2f}%",
                ]
                for _, r in hm_top.iterrows()
            ],
            ["l", "l", "l", "r", "r", "r", "r"],
        )
    )

    # Ngoài ra, kiểm tra nhanh biên thấp nhất/bất thường ở Vang Tai Chinh theo vùng/kênh
    vtc = df[df["product_line"] == "Vang Tai Chinh"].copy()
    vtc_reg = (
        vtc.groupby("region_code", as_index=False)
        .agg(Rev_Budget=("revenue_budget_bil", "sum"), Rev_Actual=("revenue_actual_bil", "sum"), Rev_Var=("revenue_variance_bil", "sum"), GP_Actual=("gross_profit_bil", "sum"))
        .sort_values("Rev_Var", ascending=False)
    )
    vtc_reg["Gross_Margin_%"] = (vtc_reg["GP_Actual"] / vtc_reg["Rev_Actual"]) * 100.0
    print("\n### C. Phụ trợ kiểm tra Vang Tai Chinh theo Vùng (nhận diện 'Ảo giác Doanh thu'):")
    print(
        format_markdown_table(
            ["Region", "Rev Budget (tỷ)", "Rev Actual (tỷ)", "Rev Variance (tỷ)", "GP Actual (tỷ)", "Gross Margin (%)"],
            [
                [r["region_code"], f"{r['Rev_Budget']:.2f}", f"{r['Rev_Actual']:.2f}", f"{r['Rev_Var']:+.2f}", f"{r['GP_Actual']:.2f}", f"{r['Gross_Margin_%']:.2f}%"]
                for _, r in vtc_reg.iterrows()
            ],
            ["l", "r", "r", "r", "r", "r"],
        )
    )

    print_section("[7] XUẤT TỆP KẾT QUẢ")
    print(f"Đã xuất thành công bảng KPI chính ra: {out_csv_path}")
    print("Hoàn tất Bước 2 — dừng lại chờ xác nhận trước khi sang Bước 3.")


if __name__ == "__main__":
    main()
