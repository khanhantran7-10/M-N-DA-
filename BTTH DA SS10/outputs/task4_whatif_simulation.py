"""
WinCommerce Supply Chain Analytics - Session 10 (Task 3 Benchmarks & Task 4 What-If Simulation)
Computes full forecasting error benchmarks (MAE, RMSE, MAPE, Bias) and runs the 3-scenario
Tet Peak What-If Simulation (Base +8%, Bull +20%, Bear +2%) with Safety Stock, PO, and
asymmetric financial risk quantification.

Usage:
    python outputs/task4_whatif_simulation.py
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def eval_metrics(actual: np.ndarray, pred: np.ndarray, mask: np.ndarray) -> dict[str, float]:
    """Compute MAE, RMSE, MAPE (%), Mean Bias, and Error Std on valid masked pairs."""
    a = actual[mask]
    p = pred[mask]
    err = a - p
    return {
        "n_eval": int(mask.sum()),
        "MAE": float(np.mean(np.abs(err))),
        "RMSE": float(np.sqrt(np.mean(err ** 2))),
        "MAPE_pct": float(np.mean(np.abs(err / a)) * 100.0),
        "Bias": float(np.mean(err)),
        "Error_Std": float(np.std(err, ddof=1)),
    }


def main() -> None:
    clean_path = Path("outputs/wincommerce_pos_daily_demand_clean.csv")
    task2_path = Path("outputs/task2_seasonal_wma_results.csv")
    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    bench_csv = output_dir / "task3_model_benchmarks.csv"
    whatif_csv = output_dir / "task4_whatif_scenarios.csv"
    cluster_po_csv = output_dir / "task4_cluster_po_allocation.csv"
    risk_matrix_csv = output_dir / "task4_financial_risk_matrix.csv"

    if not clean_path.exists() or not task2_path.exists():
        raise FileNotFoundError(
            "Thiếu tệp đầu vào từ Nhiệm vụ 1 hoặc 2. Hãy chạy task1_eda_cleaning.py và task2_seasonality_wma.py trước."
        )

    df = pd.read_csv(clean_path)
    df["date_dt"] = pd.to_datetime(df["date"])
    df = df.sort_values("date_dt").reset_index(drop=True)
    res2 = pd.read_csv(task2_path)

    print("=" * 92)
    print("WINCOMMERCE TASK 3 & 4: MODEL BENCHMARKS & TET PEAK WHAT-IF SIMULATION")
    print("=" * 92)

    # -------------------------------------------------------------------------
    # PART A: TASK 3 STANDARD FORECASTING ERROR BENCHMARKS (COMMON WINDOW n=356)
    # -------------------------------------------------------------------------
    y = df["daily_units_sold"].to_numpy(dtype=float)
    sf_all = res2["seasonal_dow_index"].to_numpy(dtype=float)
    common_mask = res2["wma_seasonal_store_k3"].notna().to_numpy()

    naive_global = df["daily_units_sold"].shift(1).to_numpy(dtype=float)
    snaive_7 = df["daily_units_sold"].shift(7).to_numpy(dtype=float)
    naive_store = df.groupby("store_id")["daily_units_sold"].shift(1).to_numpy(dtype=float)
    sma_store_3 = (
        df.groupby("store_id")["daily_units_sold"]
        .transform(lambda s: s.shift(1).rolling(3).mean())
        .to_numpy(dtype=float)
    )

    ses_store = np.full(len(df), np.nan, dtype=float)
    ses_seasonal_store = np.full(len(df), np.nan, dtype=float)
    for _, grp in df.groupby("store_id", sort=False):
        idxs = grp.index.to_numpy()
        vals = grp["daily_units_sold"].to_numpy(dtype=float)
        sf = sf_all[idxs]
        deseas = vals / sf

        lvl_raw = vals[0]
        lvl_sea = deseas[0]
        for i in range(1, len(vals)):
            ses_store[idxs[i]] = lvl_raw
            lvl_raw = 0.50 * vals[i] + 0.50 * lvl_raw

            ses_seasonal_store[idxs[i]] = lvl_sea * sf[i]
            lvl_sea = 0.55 * deseas[i] + 0.45 * lvl_sea

    candidate_models = [
        ("Naive Global (Y_{t-1})", naive_global),
        ("Seasonal Naive (Y_{t-7})", snaive_7),
        ("Global Daily WMA (k=4, [0.10,0.20,0.30,0.40])", res2["wma_global_k4"].to_numpy(dtype=float)),
        ("Store Naive (Y_{s,t-1})", naive_store),
        ("Store SMA (k=3)", sma_store_3),
        ("Store SES (alpha=0.50)", ses_store),
        ("Store WMA (k=3, [0.05,0.45,0.50])", res2["wma_store_k3"].to_numpy(dtype=float)),
        ("Seasonal-Adjusted Store SES (alpha=0.55)", ses_seasonal_store),
        ("Seasonal-Adjusted Store WMA (k=3, [0.10,0.35,0.55])", res2["wma_seasonal_store_k3"].to_numpy(dtype=float)),
    ]

    bench_rows = []
    for name, pred in candidate_models:
        m = eval_metrics(y, pred, common_mask)
        bench_rows.append({"model": name, **m})
    bench_df = pd.DataFrame(bench_rows).sort_values("MAE").reset_index(drop=True)
    bench_df.insert(0, "rank", np.arange(1, len(bench_df) + 1))

    print("\n--- PHẦN A. CHUẨN SAI SỐ MÔ HÌNH DỰ BÁO (CỬA SỔ ĐỐI CHỨNG CHUNG n = 356 NGÀY) ---")
    print(bench_df.round(2).to_string(index=False))

    # Also report Champion performance specifically on Tet vs Non-Tet
    tet_mask = (df["is_tet_peak"] == 1).to_numpy() & common_mask
    nontet_mask = (df["is_tet_peak"] == 0).to_numpy() & common_mask
    champ_pred = res2["wma_seasonal_store_k3"].to_numpy(dtype=float)
    m_champ_nontet = eval_metrics(y, champ_pred, nontet_mask)
    m_champ_tet = eval_metrics(y, champ_pred, tet_mask)
    print(
        f"\n[Champion Breakdown] Ngoài Tết (n={m_champ_nontet['n_eval']}): "
        f"MAE={m_champ_nontet['MAE']:.2f}, RMSE={m_champ_nontet['RMSE']:.2f}, MAPE={m_champ_nontet['MAPE_pct']:.2f}%, Bias={m_champ_nontet['Bias']:+.2f}"
    )
    print(
        f"[Champion Breakdown] Cao điểm Tết (n={m_champ_tet['n_eval']}): "
        f"MAE={m_champ_tet['MAE']:.2f}, RMSE={m_champ_tet['RMSE']:.2f}, MAPE={m_champ_tet['MAPE_pct']:.2f}%, Bias={m_champ_tet['Bias']:+.2f}"
    )

    # -------------------------------------------------------------------------
    # PART B: TASK 4 — TET PEAK WHAT-IF SIMULATION (3 SCENARIOS)
    # -------------------------------------------------------------------------
    tet_df = df[df["is_tet_peak"] == 1].copy()
    tet_days = len(tet_df)  # 19 peak days (2024-01-22 -> 2024-02-09)
    baseline_tet_units = float(tet_df["daily_units_sold"].sum())  # 10,922 units
    baseline_tet_daily_mean = float(tet_df["daily_units_sold"].mean())  # 574.84 units/day
    baseline_tet_daily_std = float(tet_df["daily_units_sold"].std(ddof=1))  # 177.51 units/day
    unit_price_tet = float(tet_df["unit_price_vnd"].mean())  # 38,000 VND (exact across all 19 days)
    baseline_tet_rev = float(tet_df["daily_revenue_vnd"].sum())  # 415,036,000 VND

    # Empirical pre-Tet opening on-hand stock right before Tet starts (2024-01-19 -> 2024-01-21)
    # Ending stock of each store before entering 2024-01-22 = inventory_units - daily_units_sold
    pre_tet_df = df[(df["date"] >= "2024-01-19") & (df["date"] <= "2024-01-21")].copy()
    pre_tet_df["ending_stock"] = pre_tet_df["inventory_units"] - pre_tet_df["daily_units_sold"]
    opening_inventory_total = float(pre_tet_df["ending_stock"].sum())  # 455 units across 3 stores

    # Supply Chain & Financial Parameters (Vietnam Modern Trade / WinCommerce Benchmarks)
    lead_time_days = 3          # L = 3 days (DC-to-store replenishment under Tet traffic congestion)
    gross_margin_rate = 0.22    # 22% retail gross margin -> COGS = 78% of selling price
    unit_cogs = unit_price_tet * (1.0 - gross_margin_rate)     # 29,640 VND/unit
    unit_gross_profit = unit_price_tet * gross_margin_rate     # 8,360 VND/unit
    excess_cost_rate = 0.15     # 15% of COGS on post-Tet excess stock (5% holding/finance + 10% markdown/shrinkage)
    unit_overage_cost = unit_cogs * excess_cost_rate           # 4,446 VND/unit
    unit_underage_cost = unit_gross_profit                     # 8,360 VND/unit (direct gross profit lost per unit)
    critical_fractile = unit_underage_cost / (unit_underage_cost + unit_overage_cost)

    print("\n--- PHẦN B. THAM SỐ THỰC CHỨNG MÔ PHỎNG CAO ĐIỂM TẾT (19 NGÀY) ---")
    print(f"Sản lượng Baseline (19 ngày giáp Tết 2024) : {baseline_tet_units:,.0f} đơn vị (TB {baseline_tet_daily_mean:.2f} đv/ngày)")
    print(f"Độ lệch chuẩn nhu cầu ngày (sigma_D0)      : {baseline_tet_daily_std:.2f} đv/ngày (CV = {baseline_tet_daily_std/baseline_tet_daily_mean:.2%})")
    print(f"Đơn giá bán dịp Tết (Unit Price)           : {unit_price_tet:,.0f} VNĐ/đơn vị (Doanh thu Baseline = {baseline_tet_rev:,.0f} VNĐ)")
    print(f"Tồn kho đầu kỳ trước Tết (3 điểm bán)      : {opening_inventory_total:,.0f} đơn vị (từ tồn cuối 19-21/01/2024)")
    print(f"Lead Time vận chuyển DC dịp Tết (L)        : {lead_time_days} ngày")
    print(f"Biên lợi nhuận gộp giả định (GM)           : {gross_margin_rate:.0%} -> Giá vốn (COGS) = {unit_cogs:,.0f} VNĐ | Lãi gộp (Cu) = {unit_gross_profit:,.0f} VNĐ/đv")
    print(f"Chi phí tồn dư/xả hàng sau Tết (Co = 15% COGS): {unit_overage_cost:,.0f} VNĐ/đv | Critical Fractile (Cu/(Cu+Co)) = {critical_fractile:.1%}")

    scenarios_spec = [
        {
            "scenario_code": "Bear_Case",
            "scenario_name": "Kịch bản Thận trọng (Bear Case)",
            "growth_pct": 0.02,
            "service_level_csl": 0.90,
            "z_score": 1.2816,
            "strategy_note": "Ưu tiên bảo toàn vốn lưu động, hạn chế tồn đọng/giảm giá sau Tết",
        },
        {
            "scenario_code": "Base_Case",
            "scenario_name": "Kịch bản Cơ sở (Base Case)",
            "growth_pct": 0.08,
            "service_level_csl": 0.95,
            "z_score": 1.6449,
            "strategy_note": "Cân bằng mức phục vụ 95% và chi phí lưu kho tiêu chuẩn WinCommerce",
        },
        {
            "scenario_code": "Bull_Case",
            "scenario_name": "Kịch bản Tích cực (Bull Case)",
            "growth_pct": 0.20,
            "service_level_csl": 0.98,
            "z_score": 2.0537,
            "strategy_note": "Bảo vệ tối đa doanh thu cao điểm, chặn cháy hàng cuối tuần Tết",
        },
    ]

    sim_rows = []
    for sc in scenarios_spec:
        g = 1.0 + sc["growth_pct"]
        proj_units = round(baseline_tet_units * g)
        proj_daily_mean = proj_units / tet_days
        proj_daily_std = baseline_tet_daily_std * g  # Multiplicative scaling preserves empirical CV
        proj_revenue = proj_units * unit_price_tet
        proj_gross_profit = proj_units * unit_gross_profit

        # Safety Stock formula: SS = Z * sigma_D * sqrt(L)
        safety_stock = round(sc["z_score"] * proj_daily_std * np.sqrt(lead_time_days))
        # Reorder Point (during L-day replenishment cycle): ROP = D_bar * L + SS
        rop_units = round(proj_daily_mean * lead_time_days + safety_stock)
        # Total Tet Purchase Order: PO = max(0, Projected_19d_Demand + SS - Opening_Inventory)
        po_units = max(0, round(proj_units + safety_stock - opening_inventory_total))
        total_supply_avail = po_units + opening_inventory_total
        po_procurement_cost = po_units * unit_cogs
        ss_capital_tied = safety_stock * unit_cogs

        sim_rows.append(
            {
                "scenario_code": sc["scenario_code"],
                "scenario_name": sc["scenario_name"],
                "growth_pct": sc["growth_pct"] * 100.0,
                "service_level_pct": sc["service_level_csl"] * 100.0,
                "z_score": sc["z_score"],
                "lead_time_days": lead_time_days,
                "forecast_units_19d": proj_units,
                "forecast_daily_mean": round(proj_daily_mean, 2),
                "demand_std_daily": round(proj_daily_std, 2),
                "estimated_revenue_vnd": proj_revenue,
                "estimated_gross_profit_vnd": proj_gross_profit,
                "safety_stock_units": safety_stock,
                "rop_units": rop_units,
                "opening_inventory_units": int(opening_inventory_total),
                "recommended_po_units": po_units,
                "total_supply_available": int(total_supply_avail),
                "po_procurement_cost_vnd": po_procurement_cost,
                "safety_stock_capital_vnd": ss_capital_tied,
            }
        )

    sim_df = pd.DataFrame(sim_rows)
    print("\n--- BẢNG MÔ PHỎNG 3 KỊCH BẢN WHAT-IF DỊP CAO ĐIỂM TẾT (19 NGÀY) ---")
    disp_cols = [
        "scenario_code",
        "growth_pct",
        "service_level_pct",
        "z_score",
        "forecast_units_19d",
        "demand_std_daily",
        "safety_stock_units",
        "rop_units",
        "recommended_po_units",
        "estimated_revenue_vnd",
        "po_procurement_cost_vnd",
    ]
    print(sim_df[disp_cols].to_string(index=False))

    # -------------------------------------------------------------------------
    # PART C: CROSS-SCENARIO FINANCIAL RISK MATRIX (DECISION vs REALIZED DEMAND)
    # -------------------------------------------------------------------------
    risk_rows = []
    for _, plan in sim_df.iterrows():
        avail = plan["total_supply_available"]
        for _, actual in sim_df.iterrows():
            real_dem = actual["forecast_units_19d"]
            sold = min(avail, real_dem)
            excess = max(0, avail - real_dem)
            shortage = max(0, real_dem - avail)

            realized_rev = sold * unit_price_tet
            working_cap_tied = excess * unit_cogs
            holding_markdown_loss = excess * unit_overage_cost
            lost_revenue = shortage * unit_price_tet
            lost_gross_profit = shortage * unit_underage_cost
            total_mismatch_loss = holding_markdown_loss + lost_gross_profit
            net_contribution = sold * unit_gross_profit - holding_markdown_loss

            risk_rows.append(
                {
                    "ordered_plan": plan["scenario_code"],
                    "ordered_po_units": int(plan["recommended_po_units"]),
                    "total_available_units": int(avail),
                    "realized_demand_case": actual["scenario_code"],
                    "realized_demand_units": int(real_dem),
                    "units_sold": int(sold),
                    "excess_units": int(excess),
                    "shortage_units": int(shortage),
                    "working_capital_tied_vnd": round(working_cap_tied),
                    "holding_markdown_loss_vnd": round(holding_markdown_loss),
                    "lost_revenue_vnd": round(lost_revenue),
                    "lost_gross_profit_vnd": round(lost_gross_profit),
                    "total_financial_penalty_vnd": round(total_mismatch_loss),
                    "net_gross_contribution_vnd": round(net_contribution),
                }
            )
    risk_df = pd.DataFrame(risk_rows)

    print("\n--- MA TRẬN RỦI RO TÀI CHÍNH CHÉO (QUYẾT ĐỊNH PO vs NHU CẦU THỰC TẾ) ---")
    print(
        risk_df[
            [
                "ordered_plan",
                "realized_demand_case",
                "excess_units",
                "shortage_units",
                "working_capital_tied_vnd",
                "holding_markdown_loss_vnd",
                "lost_revenue_vnd",
                "lost_gross_profit_vnd",
                "total_financial_penalty_vnd",
            ]
        ].to_string(index=False)
    )

    # Highlight Base Plan deviations explicitly
    base_to_bear = risk_df[
        (risk_df["ordered_plan"] == "Base_Case") & (risk_df["realized_demand_case"] == "Bear_Case")
    ].iloc[0]
    base_to_bull = risk_df[
        (risk_df["ordered_plan"] == "Base_Case") & (risk_df["realized_demand_case"] == "Bull_Case")
    ].iloc[0]
    print("\n[TÓM TẮT RỦI RO KHI ĐẶT HÀNG THEO BASE CASE PO = 11,887 ĐƠN VỊ]:")
    print(
        f"  - Nếu thị trường lệch sang Bear Case (+2%): Dư {base_to_bear['excess_units']:,} đv -> "
        f"Ứ đọng vốn lưu động {base_to_bear['working_capital_tied_vnd']:,.0f} VNĐ | "
        f"Chi phí lưu kho & xả hàng ước tính {base_to_bear['holding_markdown_loss_vnd']:,.0f} VNĐ."
    )
    print(
        f"  - Nếu thị trường lệch sang Bull Case (+20%): Thiếu {base_to_bull['shortage_units']:,} đv -> "
        f"Mất doanh thu {base_to_bull['lost_revenue_vnd']:,.0f} VNĐ | "
        f"Mất lợi nhuận gộp trực tiếp {base_to_bull['lost_gross_profit_vnd']:,.0f} VNĐ."
    )

    # -------------------------------------------------------------------------
    # PART D: CLUSTER-LEVEL PO & SAFETY STOCK ALLOCATION (BASE / BULL / BEAR)
    # -------------------------------------------------------------------------
    cluster_rows = []
    pre_open_map = pre_tet_df.set_index("store_id")["ending_stock"].to_dict()
    for (sid, cl), grp in tet_df.groupby(["store_id", "store_cluster"]):
        d0_sum = float(grp["daily_units_sold"].sum())
        d0_std = float(grp["daily_units_sold"].std(ddof=1))
        d0_open = float(pre_open_map[sid])
        for sc in scenarios_spec:
            g = 1.0 + sc["growth_pct"]
            d_proj = round(d0_sum * g)
            ss_cl = round(sc["z_score"] * (d0_std * g) * np.sqrt(lead_time_days))
            po_cl = max(0, round(d_proj + ss_cl - d0_open))
            cluster_rows.append(
                {
                    "scenario_code": sc["scenario_code"],
                    "store_id": sid,
                    "store_cluster": cl,
                    "baseline_tet_units": int(d0_sum),
                    "forecast_units": d_proj,
                    "store_std_daily": round(d0_std * g, 2),
                    "safety_stock_units": ss_cl,
                    "opening_stock_units": int(d0_open),
                    "recommended_po_units": po_cl,
                    "estimated_revenue_vnd": d_proj * unit_price_tet,
                }
            )
    cluster_po_df = pd.DataFrame(cluster_rows)
    print("\n--- PHÂN BỔ PO & SAFETY STOCK THEO CỤM CỬA HÀNG ---")
    print(cluster_po_df.to_string(index=False))

    # -------------------------------------------------------------------------
    # EXPORT CSV OUTPUTS
    # -------------------------------------------------------------------------
    bench_df.round(4).to_csv(bench_csv, index=False, encoding="utf-8")
    sim_df.to_csv(whatif_csv, index=False, encoding="utf-8")
    risk_df.to_csv(risk_matrix_csv, index=False, encoding="utf-8")
    cluster_po_df.to_csv(cluster_po_csv, index=False, encoding="utf-8")

    print("\n" + "=" * 92)
    print(f"[SUCCESS] Benchmarks CSV      -> {bench_csv}")
    print(f"[SUCCESS] What-If CSV         -> {whatif_csv}")
    print(f"[SUCCESS] Financial Risk CSV  -> {risk_matrix_csv}")
    print(f"[SUCCESS] Cluster PO CSV      -> {cluster_po_csv}")
    print("=" * 92)


if __name__ == "__main__":
    main()
