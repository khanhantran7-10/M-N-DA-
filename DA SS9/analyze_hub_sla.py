import sys
from pathlib import Path
import pandas as pd


def resolve_file(filename: str) -> Path:
    cwd = Path.cwd()
    for base in (cwd, cwd / "datasets"):
        candidate = base / filename
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"Could not find {filename} in {cwd} or {cwd / 'datasets'}")


def summarize_direction(
    df_joined: pd.DataFrame,
    hub_col: str,
    prefix: str,
) -> pd.DataFrame:
    """Aggregate volume, transit time, SLA breach, and tariff SLA comparison per Hub."""
    df_tmp = df_joined.copy()
    df_tmp["Is_Breached"] = (df_tmp["SLA_Compliance"] != "ON_TIME").astype(int)
    df_tmp["SLA_Diff_Hours"] = df_tmp["Transit_Time_Hours"] - df_tmp["Tariff_SLA_Hours"]
    df_tmp["Overrun_Hours"] = (df_tmp["Transit_Time_Hours"] - df_tmp["Tariff_SLA_Hours"]).where(
        df_tmp["Is_Breached"] == 1
    )

    agg = (
        df_tmp.groupby(hub_col, dropna=False)
        .agg(
            Volume=("Waybill_Number", "count"),
            Transit_Mean_Hours=("Transit_Time_Hours", "mean"),
            Transit_Median_Hours=("Transit_Time_Hours", "median"),
            SLA_Breach_Count=("Is_Breached", "sum"),
            Avg_Tariff_SLA_Hours=("Tariff_SLA_Hours", "mean"),
            Mean_Diff_vs_SLA_Hours=("SLA_Diff_Hours", "mean"),
            Mean_Overrun_Breached_Hours=("Overrun_Hours", "mean"),
        )
        .reset_index()
        .rename(columns={hub_col: "Hub_ID"})
    )

    agg["SLA_Breach_Rate_Pct"] = (agg["SLA_Breach_Count"] / agg["Volume"]) * 100.0

    rename_map = {
        col: f"{prefix}_{col}"
        for col in agg.columns
        if col != "Hub_ID"
    }
    return agg.rename(columns=rename_map)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    # 1. Load validated clean dataset & master tables
    clean_path = resolve_file("clean_waybills.csv")
    hubs_path = resolve_file("jtexpress_hubs_master.csv")
    tariffs_path = resolve_file("jtexpress_tariffs.csv")

    df_clean = pd.read_csv(clean_path, encoding="utf-8")
    df_hubs = pd.read_csv(hubs_path, encoding="utf-8")
    df_tariffs = pd.read_csv(tariffs_path, encoding="utf-8")

    input_waybills = len(df_clean)
    input_breaches = int((df_clean["SLA_Compliance"] != "ON_TIME").sum())
    input_on_time = int((df_clean["SLA_Compliance"] == "ON_TIME").sum())
    self_loops = int((df_clean["Origin_Hub"] == df_clean["Destination_Hub"]).sum())

    print("=" * 100)
    print("J&T EXPRESS NETWORK ANALYTICS - HUB SLA & BOTTLENECK ANALYSIS")
    print("=" * 100)
    print(f"Input Clean Waybills : {input_waybills} rows ({clean_path.name})")
    print(f"Input Hubs Master    : {len(df_hubs)} rows ({hubs_path.name})")
    print(f"Input Tariffs        : {len(df_tariffs)} rows ({tariffs_path.name})")
    print(f"Self-loop Waybills   : {self_loops} (Origin_Hub == Destination_Hub)")
    print()

    # 2. Enrich with Tariffs (LEFT JOIN Service_Type = Service_Code)
    df_tariffs_slim = df_tariffs[
        ["Service_Code", "Service_Name", "Zone_Type", "SLA_Hours"]
    ].rename(columns={"SLA_Hours": "Tariff_SLA_Hours"})

    df_base = df_clean.merge(
        df_tariffs_slim,
        left_on="Service_Type",
        right_on="Service_Code",
        how="left",
    )

    unmatched_tariffs = int(df_base["Service_Code"].isna().sum())
    sla_hours_mismatch = int((df_base["SLA_Hours"] != df_base["Tariff_SLA_Hours"]).sum())
    breach_flag_mismatch = int(
        ((df_base["Transit_Time_Hours"] > df_base["Tariff_SLA_Hours"]) != (df_base["SLA_Compliance"] != "ON_TIME")).sum()
    )

    print("TARIFF JOIN & SLA DEFINITION VERIFICATION")
    print("-" * 100)
    print(f"Unmatched Service_Type in tariffs               : {unmatched_tariffs}")
    print(f"SLA_Hours mismatch (Waybill vs Tariff)          : {sla_hours_mismatch}")
    print(f"Breach mismatch (Transit > Tariff_SLA vs Flag)  : {breach_flag_mismatch}")
    print()

    # 3. Independent LEFT JOINs with Hubs Master along Origin & Destination directions
    df_origin_joined = df_base.merge(
        df_hubs,
        left_on="Origin_Hub",
        right_on="Hub_ID",
        how="left",
    )
    df_dest_joined = df_base.merge(
        df_hubs,
        left_on="Destination_Hub",
        right_on="Hub_ID",
        how="left",
    )

    unmatched_origin_hubs = int(df_origin_joined["Hub_ID"].isna().sum())
    unmatched_dest_hubs = int(df_dest_joined["Hub_ID"].isna().sum())

    print("INDEPENDENT HUB LEFT JOIN VERIFICATION")
    print("-" * 100)
    print(f"Origin LEFT JOIN rows       : {len(df_origin_joined)} (Unmatched Hub_ID: {unmatched_origin_hubs})")
    print(f"Destination LEFT JOIN rows  : {len(df_dest_joined)} (Unmatched Hub_ID: {unmatched_dest_hubs})")
    print()

    # 4. Aggregate by Hub: Origin, Destination, and Combined (Origin + Destination)
    origin_stats = summarize_direction(df_origin_joined, "Origin_Hub", "Origin")
    dest_stats = summarize_direction(df_dest_joined, "Destination_Hub", "Dest")

    df_combined_long = pd.concat(
        [
            df_origin_joined.assign(Hub_Role="Origin", Active_Hub_ID=df_origin_joined["Origin_Hub"]),
            df_dest_joined.assign(Hub_Role="Destination", Active_Hub_ID=df_dest_joined["Destination_Hub"]),
        ],
        ignore_index=True,
    )
    total_stats = summarize_direction(df_combined_long, "Active_Hub_ID", "Total")

    # Merge onto hubs_master to guarantee all 20 master hubs are represented
    hub_summary = (
        df_hubs.merge(total_stats, on="Hub_ID", how="left")
        .merge(origin_stats, on="Hub_ID", how="left")
        .merge(dest_stats, on="Hub_ID", how="left")
    )

    # Compute sample load ratio vs Capacity_Parcels_Day (%)
    hub_summary["Origin_Load_Pct_of_Capacity"] = (
        hub_summary["Origin_Volume"] / hub_summary["Capacity_Parcels_Day"]
    ) * 100.0
    hub_summary["Dest_Load_Pct_of_Capacity"] = (
        hub_summary["Dest_Volume"] / hub_summary["Capacity_Parcels_Day"]
    ) * 100.0
    hub_summary["Total_Load_Pct_of_Capacity"] = (
        hub_summary["Total_Volume"] / hub_summary["Capacity_Parcels_Day"]
    ) * 100.0

    # Sort descending by Total SLA Breach Rate (%) then Total SLA Breach Count
    hub_summary = hub_summary.sort_values(
        by=["Total_SLA_Breach_Rate_Pct", "Total_SLA_Breach_Count", "Total_Transit_Mean_Hours"],
        ascending=[False, False, False],
    ).reset_index(drop=True)
    hub_summary.insert(0, "Rank", range(1, len(hub_summary) + 1))

    # Round float columns cleanly for CSV export (keep high precision for load pct since sample is small vs daily cap)
    float_2dp = [
        "Total_Transit_Mean_Hours",
        "Total_Transit_Median_Hours",
        "Total_SLA_Breach_Rate_Pct",
        "Total_Avg_Tariff_SLA_Hours",
        "Total_Mean_Diff_vs_SLA_Hours",
        "Total_Mean_Overrun_Breached_Hours",
        "Origin_Transit_Mean_Hours",
        "Origin_Transit_Median_Hours",
        "Origin_SLA_Breach_Rate_Pct",
        "Origin_Avg_Tariff_SLA_Hours",
        "Origin_Mean_Diff_vs_SLA_Hours",
        "Origin_Mean_Overrun_Breached_Hours",
        "Dest_Transit_Mean_Hours",
        "Dest_Transit_Median_Hours",
        "Dest_SLA_Breach_Rate_Pct",
        "Dest_Avg_Tariff_SLA_Hours",
        "Dest_Mean_Diff_vs_SLA_Hours",
        "Dest_Mean_Overrun_Breached_Hours",
    ]
    float_4dp = [
        "Total_Load_Pct_of_Capacity",
        "Origin_Load_Pct_of_Capacity",
        "Dest_Load_Pct_of_Capacity",
    ]

    export_df = hub_summary.copy()
    for col in float_2dp:
        export_df[col] = export_df[col].round(2)
    for col in float_4dp:
        export_df[col] = export_df[col].round(4)

    # Reorder columns logically for outputs/hub_sla_ranking.csv
    ordered_cols = [
        "Rank",
        "Hub_ID",
        "Hub_Name",
        "Province",
        "Region",
        "Hub_Type",
        "Capacity_Parcels_Day",
        "Total_Volume",
        "Total_Load_Pct_of_Capacity",
        "Total_Transit_Mean_Hours",
        "Total_Transit_Median_Hours",
        "Total_Avg_Tariff_SLA_Hours",
        "Total_Mean_Diff_vs_SLA_Hours",
        "Total_SLA_Breach_Count",
        "Total_SLA_Breach_Rate_Pct",
        "Total_Mean_Overrun_Breached_Hours",
        "Origin_Volume",
        "Origin_Load_Pct_of_Capacity",
        "Origin_Transit_Mean_Hours",
        "Origin_Transit_Median_Hours",
        "Origin_SLA_Breach_Count",
        "Origin_SLA_Breach_Rate_Pct",
        "Origin_Mean_Diff_vs_SLA_Hours",
        "Dest_Volume",
        "Dest_Load_Pct_of_Capacity",
        "Dest_Transit_Mean_Hours",
        "Dest_Transit_Median_Hours",
        "Dest_SLA_Breach_Count",
        "Dest_SLA_Breach_Rate_Pct",
        "Dest_Mean_Diff_vs_SLA_Hours",
    ]
    export_df = export_df[ordered_cols]

    # Export to outputs/hub_sla_ranking.csv
    outputs_dir = Path.cwd() / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)
    out_csv = outputs_dir / "hub_sla_ranking.csv"
    export_df.to_csv(out_csv, index=False, encoding="utf-8")

    # 5. Print Detailed Tables
    print("=" * 100)
    print("TABLE 1: COMBINED HUB SLA RANKING (ORIGIN + DESTINATION TOUCHES, SORTED BY BREACH RATE DESC)")
    print("=" * 100)
    t1_cols = [
        "Rank",
        "Hub_ID",
        "Hub_Name",
        "Region",
        "Capacity_Parcels_Day",
        "Total_Volume",
        "Total_Load_Pct_of_Capacity",
        "Total_Transit_Mean_Hours",
        "Total_Transit_Median_Hours",
        "Total_SLA_Breach_Count",
        "Total_SLA_Breach_Rate_Pct",
        "Total_Mean_Overrun_Breached_Hours",
    ]
    print(export_df[t1_cols].to_string(index=False))
    print()

    print("=" * 100)
    print("TABLE 2: ORIGIN DIRECTION (CHIEU GUI) RANKING BY SLA BREACH RATE DESC")
    print("=" * 100)
    origin_ranked = export_df.sort_values(
        by=["Origin_SLA_Breach_Rate_Pct", "Origin_SLA_Breach_Count"],
        ascending=[False, False],
    )[
        [
            "Hub_ID",
            "Hub_Name",
            "Region",
            "Capacity_Parcels_Day",
            "Origin_Volume",
            "Origin_Load_Pct_of_Capacity",
            "Origin_Transit_Mean_Hours",
            "Origin_Transit_Median_Hours",
            "Origin_SLA_Breach_Count",
            "Origin_SLA_Breach_Rate_Pct",
            "Origin_Mean_Diff_vs_SLA_Hours",
        ]
    ]
    print(origin_ranked.to_string(index=False))
    print()

    print("=" * 100)
    print("TABLE 3: DESTINATION DIRECTION (CHIEU NHAN) RANKING BY SLA BREACH RATE DESC")
    print("=" * 100)
    dest_ranked = export_df.sort_values(
        by=["Dest_SLA_Breach_Rate_Pct", "Dest_SLA_Breach_Count"],
        ascending=[False, False],
    )[
        [
            "Hub_ID",
            "Hub_Name",
            "Region",
            "Capacity_Parcels_Day",
            "Dest_Volume",
            "Dest_Load_Pct_of_Capacity",
            "Dest_Transit_Mean_Hours",
            "Dest_Transit_Median_Hours",
            "Dest_SLA_Breach_Count",
            "Dest_SLA_Breach_Rate_Pct",
            "Dest_Mean_Diff_vs_SLA_Hours",
        ]
    ]
    print(dest_ranked.to_string(index=False))
    print()

    # 6. Tariff Service_Type vs Actual Transit_Time_Hours Table
    print("=" * 100)
    print("TABLE 4: SERVICE TYPE SLA COMPARISON (jtexpress_tariffs.csv vs ACTUAL TRANSIT TIME)")
    print("=" * 100)
    df_base["Is_Breached"] = (df_base["SLA_Compliance"] != "ON_TIME").astype(int)
    df_base["Diff_vs_SLA"] = df_base["Transit_Time_Hours"] - df_base["Tariff_SLA_Hours"]
    df_base["Overrun_Hours"] = df_base["Diff_vs_SLA"].where(df_base["Is_Breached"] == 1)

    svc_summary = (
        df_base.groupby(["Service_Type", "Service_Name", "Zone_Type", "Tariff_SLA_Hours"], dropna=False)
        .agg(
            Volume=("Waybill_Number", "count"),
            Transit_Mean=("Transit_Time_Hours", "mean"),
            Transit_Median=("Transit_Time_Hours", "median"),
            Transit_Max=("Transit_Time_Hours", "max"),
            SLA_Breach_Count=("Is_Breached", "sum"),
            Mean_Diff_vs_SLA=("Diff_vs_SLA", "mean"),
            Mean_Overrun_Breached=("Overrun_Hours", "mean"),
        )
        .reset_index()
    )
    svc_summary["SLA_Breach_Rate_Pct"] = (svc_summary["SLA_Breach_Count"] / svc_summary["Volume"]) * 100.0
    svc_summary = svc_summary.sort_values(
        by=["SLA_Breach_Rate_Pct", "SLA_Breach_Count"],
        ascending=[False, False],
    )
    for col in ["Transit_Mean", "Transit_Median", "Transit_Max", "Mean_Diff_vs_SLA", "Mean_Overrun_Breached", "SLA_Breach_Rate_Pct"]:
        svc_summary[col] = svc_summary[col].round(2)
    print(svc_summary.to_string(index=False))
    print()

    # 7. Top 2 Bottleneck Hubs Identification
    print("=" * 100)
    print("TOP 2 PRIORITY BOTTLENECK HUBS")
    print("=" * 100)
    top2 = hub_summary.head(2)
    for _, row in top2.iterrows():
        print(
            f"#{int(row['Rank'])} {row['Hub_ID']} ({row['Hub_Name']} | {row['Region']} | Cap: {int(row['Capacity_Parcels_Day']):,}/day)\n"
            f"   - Combined : Volume={int(row['Total_Volume'])} (Load={row['Total_Load_Pct_of_Capacity']:.4f}%), "
            f"Breach={int(row['Total_SLA_Breach_Count'])} ({row['Total_SLA_Breach_Rate_Pct']:.2f}%), "
            f"Mean={row['Total_Transit_Mean_Hours']:.2f}h, Median={row['Total_Transit_Median_Hours']:.2f}h vs SLA {row['Total_Avg_Tariff_SLA_Hours']:.0f}h "
            f"(Avg Overrun on breached: +{row['Total_Mean_Overrun_Breached_Hours']:.2f}h)\n"
            f"   - Origin   : Volume={int(row['Origin_Volume'])} (Load={row['Origin_Load_Pct_of_Capacity']:.4f}%), "
            f"Breach={int(row['Origin_SLA_Breach_Count'])} ({row['Origin_SLA_Breach_Rate_Pct']:.2f}%), "
            f"Mean={row['Origin_Transit_Mean_Hours']:.2f}h, Median={row['Origin_Transit_Median_Hours']:.2f}h\n"
            f"   - Dest     : Volume={int(row['Dest_Volume'])} (Load={row['Dest_Load_Pct_of_Capacity']:.4f}%), "
            f"Breach={int(row['Dest_SLA_Breach_Count'])} ({row['Dest_SLA_Breach_Rate_Pct']:.2f}%), "
            f"Mean={row['Dest_Transit_Mean_Hours']:.2f}h, Median={row['Dest_Transit_Median_Hours']:.2f}h"
        )
    print()

    # 8. 100% Control Totals Reconciliation Table
    sum_origin_vol = int(hub_summary["Origin_Volume"].sum())
    sum_dest_vol = int(hub_summary["Dest_Volume"].sum())
    sum_total_vol = int(hub_summary["Total_Volume"].sum())
    sum_origin_breach = int(hub_summary["Origin_SLA_Breach_Count"].sum())
    sum_dest_breach = int(hub_summary["Dest_SLA_Breach_Count"].sum())
    sum_total_breach = int(hub_summary["Total_SLA_Breach_Count"].sum())
    sum_svc_vol = int(svc_summary["Volume"].sum())
    sum_svc_breach = int(svc_summary["SLA_Breach_Count"].sum())

    overall_mean_t = df_clean["Transit_Time_Hours"].mean()
    overall_med_t = df_clean["Transit_Time_Hours"].median()
    overall_breach_pct = (input_breaches / input_waybills) * 100.0
    total_network_cap = int(df_hubs["Capacity_Parcels_Day"].sum())

    print("=" * 100)
    print("CONTROL TOTALS RECONCILIATION (100% MATCH CHECK)")
    print("=" * 100)
    recon_rows = [
        ("Input Clean Waybills", input_waybills, input_waybills, input_waybills == input_waybills, "Baseline"),
        ("Origin Hub Aggregation (SUM Origin_Volume)", sum_origin_vol, input_waybills, sum_origin_vol == input_waybills, "100% match"),
        ("Destination Hub Aggregation (SUM Dest_Volume)", sum_dest_vol, input_waybills, sum_dest_vol == input_waybills, "100% match"),
        ("Combined Hub Touches (SUM Total_Volume)", sum_total_vol, input_waybills * 2, sum_total_vol == input_waybills * 2, "2 touches/waybill (Origin+Dest), 0 self-loops"),
        ("Service Tariff Aggregation (SUM Service Volume)", sum_svc_vol, input_waybills, sum_svc_vol == input_waybills, "100% match"),
        ("Origin SLA Breaches (SUM Origin_SLA_Breach)", sum_origin_breach, input_breaches, sum_origin_breach == input_breaches, "100% match"),
        ("Dest SLA Breaches (SUM Dest_SLA_Breach)", sum_dest_breach, input_breaches, sum_dest_breach == input_breaches, "100% match"),
        ("Combined SLA Breaches (SUM Total_SLA_Breach)", sum_total_breach, input_breaches * 2, sum_total_breach == input_breaches * 2, "2 touches/breached waybill"),
        ("Service Tariff Breaches (SUM Service Breach)", sum_svc_breach, input_breaches, sum_svc_breach == input_breaches, "100% match"),
    ]
    recon_df = pd.DataFrame(recon_rows, columns=["Check_Item", "Actual", "Expected", "Match", "Note"])
    print(recon_df.to_string(index=False))
    print()
    print(f"Network Overall Clean SLA Breach Rate : {input_breaches} / {input_waybills} ({overall_breach_pct:.2f}%) | ON_TIME: {input_on_time} ({100 - overall_breach_pct:.2f}%)")
    print(f"Network Overall Transit Time          : Mean = {overall_mean_t:.2f}h | Median = {overall_med_t:.2f}h | Tariff SLA = 72.00h")
    print(f"Total Network Design Capacity         : {total_network_cap:,} parcels/day (Sample 426 = {input_waybills / total_network_cap * 100:.4f}% of daily capacity)")
    print(f"Exported CSV                          : {out_csv} ({len(export_df)} hubs, {len(export_df.columns)} columns)")


if __name__ == "__main__":
    main()
