"""
Viettel Post Logistics Analytics - Data Audit, Cleaning & ETL Pipeline
Author: Data Analyst (Viettel Post)
Inputs:
  - viettelpost_network_volume.csv
  - viettelpost_route_costs.csv
  - vtp_enterprise_analytics_mvp_data.csv (optional audit check)
Outputs:
  - vtp_cleaned_integrated_data.csv
  - vtp_route_kpi_summary.csv
"""

from pathlib import Path
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
VOLUME_FILE = BASE_DIR / "viettelpost_network_volume.csv"
COSTS_FILE = BASE_DIR / "viettelpost_route_costs.csv"
MVP_FILE = BASE_DIR / "vtp_enterprise_analytics_mvp_data.csv"

OUT_CLEANED_FILE = BASE_DIR / "vtp_cleaned_integrated_data.csv"
OUT_KPI_SUMMARY_FILE = BASE_DIR / "vtp_route_kpi_summary.csv"

# Benchmark Control Totals (per DATA_DICTIONARY.md & audit brief)
EXPECTED_CONTROL_TOTALS = {
    "parcel_count": 3_764_022,
    "parcels_delivered": 3_576_406,
    "on_time_rate_pct": 96.64,
    "total_trip_cost_vnd": 1_315_002_100,
}


def audit_dataframe(df: pd.DataFrame, name: str) -> None:
    print(f"\n{'=' * 80}")
    print(f"DATA AUDIT: {name}")
    print(f"{'=' * 80}")
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"Total Nulls: {int(df.isnull().sum().sum())}")
    print(f"Exact Duplicate Rows: {int(df.duplicated().sum())}")


def run_etl_pipeline() -> None:
    # -------------------------------------------------------------------------
    # STEP 1: LOAD & DATA AUDIT
    # -------------------------------------------------------------------------
    df_vol = pd.read_csv(VOLUME_FILE)
    df_costs = pd.read_csv(COSTS_FILE)

    audit_dataframe(df_vol, VOLUME_FILE.name)
    audit_dataframe(df_costs, COSTS_FILE.name)

    if MVP_FILE.exists():
        df_mvp = pd.read_csv(MVP_FILE)
        audit_dataframe(df_mvp, MVP_FILE.name)
        mvp_rev = int(df_mvp["revenue_vnd"].sum())
        mvp_cost = int(df_mvp["operating_cost_vnd"].sum())
        mvp_ot = float(df_mvp["on_time_flag"].mean() * 100)
        mvp_neg = df_mvp[(df_mvp["revenue_vnd"] < 0) | (df_mvp["operating_cost_vnd"] < 0)]
        print(f"MVP Control Totals -> SUM(revenue_vnd)={mvp_rev:,} | "
              f"SUM(operating_cost_vnd)={mvp_cost:,} | MEAN(on_time_flag)={mvp_ot:.2f}%")
        print(f"MVP Negative Value Anomalies: {len(mvp_neg)} row(s) "
              f"({mvp_neg['tracking_no'].tolist()})")

    # -------------------------------------------------------------------------
    # STEP 2: CLEANING & STANDARDIZATION
    # -------------------------------------------------------------------------
    # Strip whitespace across all string columns
    for df_tmp in (df_vol, df_costs):
        str_cols = df_tmp.select_dtypes(include=["object", "string"]).columns
        for col in str_cols:
            df_tmp[col] = df_tmp[col].astype(str).str.strip()

    # Standardize trip_date to ISO YYYY-MM-DD
    parsed_dates = pd.to_datetime(df_vol["trip_date"], format="%Y-%m-%d", errors="raise")
    df_vol["trip_date"] = parsed_dates.dt.strftime("%Y-%m-%d")

    # Standardize join keys and hub_id (uppercase + strip)
    df_vol["route_id"] = df_vol["route_id"].str.strip().str.upper()
    df_vol["hub_id"] = df_vol["hub_id"].str.strip().str.upper()
    df_costs["Route_ID"] = df_costs["Route_ID"].str.strip().str.upper()

    # Check primary key uniqueness
    assert df_vol["trip_id"].is_unique, "trip_id must be unique!"
    assert not df_vol.duplicated(subset=["trip_date", "hub_id", "route_id"]).any(), \
        "Duplicate (trip_date, hub_id, route_id) detected!"
    assert df_costs["Route_ID"].is_unique, "Route_ID must be unique in route_costs!"

    # Verify internal arithmetic integrity
    assert (df_vol["parcel_count"] == df_vol["parcels_delivered"] + df_vol["parcels_backlog"]).all()
    assert (df_vol["parcels_delivered"] == df_vol["on_time_parcels"] + df_vol["late_parcels"]).all()
    assert (df_vol["total_trip_cost_vnd"] == (
        df_vol["fuel_cost_vnd"] + df_vol["toll_fee_vnd"] + df_vol["driver_allowance_vnd"]
    )).all()

    # Verify 100% Control Totals match
    actual_parcel_count = int(df_vol["parcel_count"].sum())
    actual_parcels_delivered = int(df_vol["parcels_delivered"].sum())
    actual_on_time_parcels = int(df_vol["on_time_parcels"].sum())
    actual_on_time_rate = actual_on_time_parcels / actual_parcels_delivered * 100
    actual_total_trip_cost = int(df_vol["total_trip_cost_vnd"].sum())

    print(f"\n{'=' * 80}")
    print("CONTROL TOTALS VERIFICATION (100% RECONCILIATION)")
    print(f"{'=' * 80}")
    print(f"SUM(parcel_count)        : {actual_parcel_count:>15,} (Expected: {EXPECTED_CONTROL_TOTALS['parcel_count']:>15,})")
    print(f"SUM(parcels_delivered)   : {actual_parcels_delivered:>15,} (Expected: {EXPECTED_CONTROL_TOTALS['parcels_delivered']:>15,})")
    print(f"SLA On-Time Rate (%)     : {actual_on_time_rate:>14.2f}% (Exact: {actual_on_time_rate:.6f}%, Expected: {EXPECTED_CONTROL_TOTALS['on_time_rate_pct']:.2f}%)")
    print(f"SUM(total_trip_cost_vnd) : {actual_total_trip_cost:>15,} (Expected: {EXPECTED_CONTROL_TOTALS['total_trip_cost_vnd']:>15,})")

    assert actual_parcel_count == EXPECTED_CONTROL_TOTALS["parcel_count"]
    assert actual_parcels_delivered == EXPECTED_CONTROL_TOTALS["parcels_delivered"]
    assert round(actual_on_time_rate, 2) == EXPECTED_CONTROL_TOTALS["on_time_rate_pct"]
    assert actual_total_trip_cost == EXPECTED_CONTROL_TOTALS["total_trip_cost_vnd"]

    # -------------------------------------------------------------------------
    # STEP 3: ETL INTEGRATION (LEFT JOIN & KPI ENGINEERING)
    # -------------------------------------------------------------------------
    # Prepare right table with clean snake_case names (keeping Route_ID for explicit join verification)
    df_costs_clean = df_costs.rename(columns={
        "Route_Name": "route_name_cost_master",
        "Route_Type": "route_type",
        "Distance_Km": "distance_km",
        "Standard_SLA_Hours": "route_standard_sla_hours",
        "Toll_Fee_VND": "route_toll_fee_vnd",
        "Base_Transport_Cost_VND": "base_transport_cost_vnd",
    })

    df_integrated = df_vol.merge(
        df_costs_clean,
        left_on="route_id",
        right_on="Route_ID",
        how="left",
        validate="many_to_one",
        indicator="_merge_status",
    )

    matched_rows = int((df_integrated["_merge_status"] == "both").sum())
    total_rows = len(df_integrated)
    match_rate_pct = matched_rows / total_rows * 100
    print(f"\nLEFT JOIN MATCH RATE: {matched_rows}/{total_rows} ({match_rate_pct:.2f}%)")
    assert matched_rows == total_rows == len(df_vol), "Left Join match rate must be 100%!"

    # Drop redundant join helper columns (route_name and toll_fee_vnd verified 100% identical)
    assert (df_integrated["route_name"] == df_integrated["route_name_cost_master"]).all()
    assert (df_integrated["toll_fee_vnd"] == df_integrated["route_toll_fee_vnd"]).all()
    df_integrated = df_integrated.drop(
        columns=["Route_ID", "route_name_cost_master", "route_toll_fee_vnd", "_merge_status"]
    )

    # Row-level Business KPIs (per trip / route_id / hub_id)
    df_integrated["delivery_success_rate_pct"] = (
        df_integrated["parcels_delivered"] / df_integrated["parcel_count"] * 100
    ).round(2)
    df_integrated["sla_on_time_rate_pct"] = (
        df_integrated["on_time_parcels"] / df_integrated["parcels_delivered"] * 100
    ).round(2)
    df_integrated["cost_per_parcel_vnd"] = (
        df_integrated["total_trip_cost_vnd"] / df_integrated["parcel_count"]
    ).round(2)
    df_integrated["courier_productivity"] = (
        df_integrated["parcels_delivered"] / df_integrated["active_couriers_count"]
    ).round(2)

    # Re-verify Control Totals after join (guard against row duplication/loss)
    assert int(df_integrated["parcel_count"].sum()) == EXPECTED_CONTROL_TOTALS["parcel_count"]
    assert int(df_integrated["parcels_delivered"].sum()) == EXPECTED_CONTROL_TOTALS["parcels_delivered"]
    assert int(df_integrated["total_trip_cost_vnd"].sum()) == EXPECTED_CONTROL_TOTALS["total_trip_cost_vnd"]
    assert round(
        df_integrated["on_time_parcels"].sum() / df_integrated["parcels_delivered"].sum() * 100, 2
    ) == EXPECTED_CONTROL_TOTALS["on_time_rate_pct"]

    # Sort cleanly by trip_date, hub_id, route_id
    df_integrated = df_integrated.sort_values(
        by=["trip_date", "hub_id", "route_id"]
    ).reset_index(drop=True)

    # Export cleaned integrated dataset
    df_integrated.to_csv(OUT_CLEANED_FILE, index=False, encoding="utf-8-sig")
    print(f"Saved integrated dataset: {OUT_CLEANED_FILE} ({df_integrated.shape[0]} rows x {df_integrated.shape[1]} cols)")

    # -------------------------------------------------------------------------
    # STEP 4: ROUTE & HUB KPI SUMMARY TABLE (AGGREGATE-FIRST / WEIGHTED RATIOS)
    # -------------------------------------------------------------------------
    route_kpi = (
        df_integrated.groupby(
            ["route_id", "hub_id", "route_name", "route_type", "distance_km"],
            as_index=False,
        )
        .agg(
            total_trips=("trip_id", "count"),
            active_couriers_count=("active_couriers_count", "first"),
            total_courier_days=("active_couriers_count", "sum"),
            total_parcel_count=("parcel_count", "sum"),
            total_parcels_delivered=("parcels_delivered", "sum"),
            total_parcels_backlog=("parcels_backlog", "sum"),
            total_on_time_parcels=("on_time_parcels", "sum"),
            total_late_parcels=("late_parcels", "sum"),
            total_trip_cost_vnd=("total_trip_cost_vnd", "sum"),
            base_transport_cost_vnd=("base_transport_cost_vnd", "first"),
            avg_capacity_utilization_pct=("capacity_utilization_pct", "mean"),
            avg_actual_transit_hours=("actual_transit_hours", "mean"),
            route_standard_sla_hours=("route_standard_sla_hours", "first"),
            trip_sla_pass_rate_pct=("is_on_time_sla", lambda s: s.mean() * 100),
        )
    )

    # Weighted KPIs
    route_kpi["delivery_success_rate_pct"] = (
        route_kpi["total_parcels_delivered"] / route_kpi["total_parcel_count"] * 100
    ).round(2)
    route_kpi["sla_on_time_rate_pct"] = (
        route_kpi["total_on_time_parcels"] / route_kpi["total_parcels_delivered"] * 100
    ).round(2)
    route_kpi["cost_per_parcel_vnd"] = (
        route_kpi["total_trip_cost_vnd"] / route_kpi["total_parcel_count"]
    ).round(2)
    route_kpi["courier_productivity_per_day"] = (
        route_kpi["total_parcels_delivered"] / route_kpi["total_courier_days"]
    ).round(2)

    # Round auxiliary averages
    route_kpi["avg_capacity_utilization_pct"] = route_kpi["avg_capacity_utilization_pct"].round(2)
    route_kpi["avg_actual_transit_hours"] = route_kpi["avg_actual_transit_hours"].round(2)
    route_kpi["trip_sla_pass_rate_pct"] = route_kpi["trip_sla_pass_rate_pct"].round(2)

    # Composite Efficiency Index (0-100 scale, equal weight 25% each across the 4 core KPIs)
    # Using exact unrounded ratios for scoring transparency
    exact_deliv = route_kpi["total_parcels_delivered"] / route_kpi["total_parcel_count"] * 100
    exact_sla = route_kpi["total_on_time_parcels"] / route_kpi["total_parcels_delivered"] * 100
    exact_cpp = route_kpi["total_trip_cost_vnd"] / route_kpi["total_parcel_count"]
    exact_prod = route_kpi["total_parcels_delivered"] / route_kpi["total_courier_days"]

    def minmax(s: pd.Series, higher_is_better: bool = True) -> pd.Series:
        norm = (s - s.min()) / (s.max() - s.min())
        return norm if higher_is_better else (1.0 - norm)

    route_kpi["efficiency_score_100"] = (
        (
            minmax(exact_deliv, True)
            + minmax(exact_sla, True)
            + minmax(exact_cpp, False)
            + minmax(exact_prod, True)
        )
        / 4.0
        * 100.0
    ).round(2)

    # Sort by efficiency_score_100 descending
    route_kpi = route_kpi.sort_values(
        by=["efficiency_score_100", "cost_per_parcel_vnd"],
        ascending=[False, True],
    ).reset_index(drop=True)

    # Drop internal helper total_courier_days from final summary CSV to keep schema clean
    # (Wait: keep total_courier_days? Keeping it makes courier_productivity_per_day 100% auditable!)
    route_kpi.to_csv(OUT_KPI_SUMMARY_FILE, index=False, encoding="utf-8-sig")
    print(f"Saved route KPI summary : {OUT_KPI_SUMMARY_FILE} ({route_kpi.shape[0]} rows x {route_kpi.shape[1]} cols)")

    # Reconcile route_kpi totals back to Control Totals
    assert int(route_kpi["total_parcel_count"].sum()) == EXPECTED_CONTROL_TOTALS["parcel_count"]
    assert int(route_kpi["total_parcels_delivered"].sum()) == EXPECTED_CONTROL_TOTALS["parcels_delivered"]
    assert int(route_kpi["total_trip_cost_vnd"].sum()) == EXPECTED_CONTROL_TOTALS["total_trip_cost_vnd"]
    assert round(
        route_kpi["total_on_time_parcels"].sum() / route_kpi["total_parcels_delivered"].sum() * 100, 2
    ) == EXPECTED_CONTROL_TOTALS["on_time_rate_pct"]

    # Print full route summary table and ranking views
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 240)
    print(f"\n{'=' * 80}")
    print("FULL ROUTE KPI SUMMARY (SORTED BY COMPOSITE EFFICIENCY SCORE DESC)")
    print(f"{'=' * 80}")
    cols_show = [
        "route_id", "hub_id", "route_name", "distance_km",
        "total_parcel_count", "total_parcels_delivered", "total_trip_cost_vnd",
        "delivery_success_rate_pct", "sla_on_time_rate_pct",
        "cost_per_parcel_vnd", "courier_productivity_per_day",
        "trip_sla_pass_rate_pct", "efficiency_score_100",
    ]
    print(route_kpi[cols_show].to_string(index=False))

    print(f"\n{'=' * 80}")
    print("SORTED BY COST PER PARCEL ASC (COST EFFICIENCY)")
    print(f"{'=' * 80}")
    print(route_kpi.sort_values("cost_per_parcel_vnd", ascending=True)[cols_show].to_string(index=False))

    print(f"\n{'=' * 80}")
    print("SORTED BY SLA ON-TIME RATE ASC (SLA RISK)")
    print(f"{'=' * 80}")
    print(route_kpi.sort_values("sla_on_time_rate_pct", ascending=True)[cols_show].to_string(index=False))


if __name__ == "__main__":
    run_etl_pipeline()
