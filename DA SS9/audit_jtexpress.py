import os
import sys
from pathlib import Path
import pandas as pd


def resolve_data_dir() -> Path:
    """Resolve datasets/ directory if present, otherwise fall back to current directory."""
    cwd = Path.cwd()
    datasets_dir = cwd / "datasets"
    if datasets_dir.is_dir():
        return datasets_dir
    return cwd


def audit_table(df: pd.DataFrame, name: str, expected_cols: list[str], expected_rows: int) -> None:
    print("=" * 80)
    print(f"TABLE AUDIT: {name}")
    print("=" * 80)
    actual_rows, actual_cols = df.shape
    row_status = "MATCH" if actual_rows == expected_rows else f"MISMATCH (expected {expected_rows})"
    print(f"Row count       : {actual_rows} [{row_status}]")
    print(f"Column count    : {actual_cols}")

    actual_col_list = list(df.columns)
    missing_from_file = [c for c in expected_cols if c not in actual_col_list]
    extra_in_file = [c for c in actual_col_list if c not in expected_cols]

    print(f"Expected cols   : {len(expected_cols)} -> {expected_cols}")
    print(f"Missing cols    : {missing_from_file if missing_from_file else 'None'}")
    print(f"Extra cols      : {extra_in_file if extra_in_file else 'None'}")
    if not missing_from_file and not extra_in_file:
        order_match = actual_col_list == expected_cols
        print(f"Column order    : {'EXACT MATCH' if order_match else 'REORDERED (all expected columns present)'}")

    total_cells = actual_rows * actual_cols
    total_missing = int(df.isna().sum().sum())
    overall_missing_pct = (total_missing / total_cells * 100.0) if total_cells > 0 else 0.0
    print(f"Overall missing : {total_missing} / {total_cells} cells ({overall_missing_pct:.4f}%)")
    print("\nColumn Details (dtype, non-null, missing count, missing %):")
    print(f"{'Column':<34} {'Dtype':<12} {'Non-Null':>8} {'Missing':>8} {'Missing%':>10}")
    print("-" * 76)
    for col in df.columns:
        miss_cnt = int(df[col].isna().sum())
        non_null = actual_rows - miss_cnt
        miss_pct = (miss_cnt / actual_rows * 100.0) if actual_rows > 0 else 0.0
        print(f"{col:<34} {str(df[col].dtype):<12} {non_null:>8} {miss_cnt:>8} {miss_pct:>9.2f}%")
    print()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    data_dir = resolve_data_dir()
    print(f"Data directory resolved to: {data_dir}")
    if data_dir.name != "datasets":
        print("NOTE: 'datasets/' subdirectory was not found; reading CSV files from workspace root.")
    print()

    waybills_path = data_dir / "jtexpress_waybills_day1.csv"
    hubs_path = data_dir / "jtexpress_hubs_master.csv"
    tariffs_path = data_dir / "jtexpress_tariffs.csv"

    df_waybills = pd.read_csv(waybills_path, encoding="utf-8")
    df_hubs = pd.read_csv(hubs_path, encoding="utf-8")
    df_tariffs = pd.read_csv(tariffs_path, encoding="utf-8")

    # 1. Schema & Basic Quality Audit against DATA_DICTIONARY.md
    expected_schemas = {
        "jtexpress_waybills_day1.csv": (
            df_waybills,
            [
                "Origin_Hub",
                "Destination_Hub",
                "Service_Type",
                "Weight_Kg",
                "COD_Amount",
                "Shipping_Fee",
                "Transit_Time_Hours",
                "SLA_Hours",
                "SLA_Compliance",
                "Anomaly_Flag",
            ],
            450,
        ),
        "jtexpress_hubs_master.csv": (
            df_hubs,
            [
                "Hub_ID",
                "Hub_Name",
                "Province",
                "Region",
                "Hub_Type",
                "Capacity_Parcels_Day",
            ],
            20,
        ),
        "jtexpress_tariffs.csv": (
            df_tariffs,
            [
                "Service_Code",
                "Service_Name",
                "Zone_Type",
                "Base_Weight_Kg",
                "Base_Price",
                "Next_500g_Price",
                "SLA_Hours",
            ],
            15,
        ),
    }

    for fname, (df, exp_cols, exp_rows) in expected_schemas.items():
        audit_table(df, fname, exp_cols, exp_rows)

    # 2. Primary Key & Referential Integrity Checks
    print("=" * 80)
    print("KEY UNIQUENESS & REFERENTIAL INTEGRITY CHECKS")
    print("=" * 80)
    print(f"Duplicate Waybill_Number in waybills : {int(df_waybills['Waybill_Number'].duplicated().sum())}")
    print(f"Duplicate Hub_ID in hubs_master      : {int(df_hubs['Hub_ID'].duplicated().sum())}")
    print(f"Duplicate Service_Code in tariffs    : {int(df_tariffs['Service_Code'].duplicated().sum())}")

    valid_hub_ids = set(df_hubs["Hub_ID"].dropna().astype(str))
    valid_service_codes = set(df_tariffs["Service_Code"].dropna().astype(str))

    invalid_origin_mask = ~df_waybills["Origin_Hub"].astype(str).isin(valid_hub_ids)
    invalid_dest_mask = ~df_waybills["Destination_Hub"].astype(str).isin(valid_hub_ids)
    invalid_service_mask = ~df_waybills["Service_Type"].astype(str).isin(valid_service_codes)
    invalid_weight_mask = df_waybills["Weight_Kg"] <= 0

    print(f"Invalid Origin_Hub (not in Hub_ID)        : {int(invalid_origin_mask.sum())}")
    print(f"Invalid Destination_Hub (not in Hub_ID)   : {int(invalid_dest_mask.sum())}")
    print(f"Invalid Service_Type (not in Service_Code): {int(invalid_service_mask.sum())}")
    print(f"Invalid Weight_Kg (Weight_Kg <= 0)        : {int(invalid_weight_mask.sum())}")
    print(f"Overlap (Weight_Kg <= 0 AND Invalid Dest) : {int((invalid_weight_mask & invalid_dest_mask).sum())}")

    # Check duplicate/alias columns equality
    print("\nExtra/Alias Columns Consistency Checks:")
    print(f"  COD_Amount == COD_Amount_VND            : {bool((df_waybills['COD_Amount'] == df_waybills['COD_Amount_VND']).all())}")
    print(f"  Shipping_Fee == Quoted_Freight_VND      : {bool((df_waybills['Shipping_Fee'] == df_waybills['Quoted_Freight_VND']).all())}")
    print(f"  Transit_Time_Hours == Processing_Hours  : {bool((df_waybills['Transit_Time_Hours'] == df_waybills['Processing_Hours']).all())}")
    print(f"  Tariffs Base_Price == Base_Price_VND    : {bool((df_tariffs['Base_Price'] == df_tariffs['Base_Price_VND']).all())}")
    print(f"  Tariffs Next_500g == Next_500g_Price_VND: {bool((df_tariffs['Next_500g_Price'] == df_tariffs['Next_500g_Price_VND']).all())}")
    print()

    # 3. Critical Violation Detection & Circuit Breaker
    print("=" * 80)
    print("CRITICAL VIOLATIONS & CIRCUIT BREAKER EVALUATION")
    print("=" * 80)
    critical_violation_mask = invalid_weight_mask | invalid_dest_mask

    total_waybills = len(df_waybills)
    quarantine_df = df_waybills[critical_violation_mask].copy()
    clean_df = df_waybills[~critical_violation_mask].copy()

    n_violations = len(quarantine_df)
    n_clean = len(clean_df)
    violation_rate = (n_violations / total_waybills) * 100.0
    threshold = 4.0

    print(f"Total Waybills (Raw)                      : {total_waybills}")
    print(f"  - Weight_Kg <= 0                        : {int(invalid_weight_mask.sum())}")
    print(f"  - Destination_Hub not in Hub_ID         : {int(invalid_dest_mask.sum())}")
    print(f"  - Both conditions                       : {int((invalid_weight_mask & invalid_dest_mask).sum())}")
    print(f"Total Critical Violations (Quarantine)    : {n_violations}")
    print(f"Total Clean Waybills                      : {n_clean}")
    print(f"Violation Rate                            : {violation_rate:.6f}% (rounded 2dp: {violation_rate:.2f}%)")
    print(f"Circuit Breaker Threshold                 : > {threshold:.1f}%")

    print("\nBreakdown by Anomaly_Flag (Raw dataset):")
    print(df_waybills["Anomaly_Flag"].value_counts(dropna=False).to_string())

    print("\nBreakdown of invalid Destination_Hub values:")
    if int(invalid_dest_mask.sum()) > 0:
        print(df_waybills.loc[invalid_dest_mask, "Destination_Hub"].value_counts(dropna=False).to_string())
    else:
        print("None")

    print("\nBreakdown of invalid Weight_Kg values (<= 0):")
    if int(invalid_weight_mask.sum()) > 0:
        print(df_waybills.loc[invalid_weight_mask, "Weight_Kg"].value_counts(dropna=False).sort_index().to_string())
    else:
        print("None")

    print()
    if violation_rate > threshold:
        print("!" * 80)
        print(f"CANH BAO: KICH HOAT CIRCUIT BREAKER (Ty le vi pham {violation_rate:.2f}% > {threshold:.1f}%)")
        print(f"CẢNH BÁO: KÍCH HOẠT CIRCUIT BREAKER (Tỷ lệ vi phạm {violation_rate:.2f}% > {threshold:.1f}%)")
        print("!" * 80)

        out_dir = Path.cwd()
        quarantine_path = out_dir / "quarantine_waybills.csv"
        clean_path = out_dir / "clean_waybills.csv"
        quarantine_df.to_csv(quarantine_path, index=False, encoding="utf-8")
        clean_df.to_csv(clean_path, index=False, encoding="utf-8")
        print(f"Exported Quarantine File : {quarantine_path} ({len(quarantine_df)} rows)")
        print(f"Exported Clean File      : {clean_path} ({len(clean_df)} rows)")
    else:
        print(f"CIRCUIT BREAKER STATUS: PASSED ({violation_rate:.2f}% <= {threshold:.1f}%)")

    # 4. Control Totals: Shipping_Fee & SLA_Compliance
    print()
    print("=" * 80)
    print("CONTROL TOTALS & RECONCILIATION SUMMARY")
    print("=" * 80)

    raw_shipping_fee = df_waybills["Shipping_Fee"].sum()
    clean_shipping_fee = clean_df["Shipping_Fee"].sum()
    quarantine_shipping_fee = quarantine_df["Shipping_Fee"].sum()

    raw_on_time_cnt = int((df_waybills["SLA_Compliance"] == "ON_TIME").sum())
    raw_on_time_pct = (raw_on_time_cnt / len(df_waybills)) * 100.0

    clean_on_time_cnt = int((clean_df["SLA_Compliance"] == "ON_TIME").sum())
    clean_on_time_pct = (clean_on_time_cnt / len(clean_df)) * 100.0

    quarantine_on_time_cnt = int((quarantine_df["SLA_Compliance"] == "ON_TIME").sum())
    quarantine_on_time_pct = (quarantine_on_time_cnt / len(quarantine_df)) * 100.0 if len(quarantine_df) > 0 else 0.0

    print(f"Raw Dataset ({len(df_waybills)} rows):")
    print(f"  - Total Shipping_Fee                    : {raw_shipping_fee:,.0f} VND")
    print(f"  - SLA_Compliance == 'ON_TIME'           : {raw_on_time_cnt} / {len(df_waybills)} ({raw_on_time_pct:.6f}% | 2dp: {raw_on_time_pct:.2f}%)")
    print(f"  - SLA_Compliance breakdown              : {df_waybills['SLA_Compliance'].value_counts(dropna=False).to_dict()}")

    print(f"\nClean Dataset ({len(clean_df)} rows):")
    print(f"  - Total Shipping_Fee                    : {clean_shipping_fee:,.0f} VND")
    print(f"  - SLA_Compliance == 'ON_TIME'           : {clean_on_time_cnt} / {len(clean_df)} ({clean_on_time_pct:.6f}% | 2dp: {clean_on_time_pct:.2f}%)")
    print(f"  - SLA_Compliance breakdown              : {clean_df['SLA_Compliance'].value_counts(dropna=False).to_dict()}")

    print(f"\nQuarantine Dataset ({len(quarantine_df)} rows):")
    print(f"  - Total Shipping_Fee                    : {quarantine_shipping_fee:,.0f} VND")
    print(f"  - SLA_Compliance == 'ON_TIME'           : {quarantine_on_time_cnt} / {len(quarantine_df)} ({quarantine_on_time_pct:.6f}% | 2dp: {quarantine_on_time_pct:.2f}%)")
    print(f"  - SLA_Compliance breakdown              : {quarantine_df['SLA_Compliance'].value_counts(dropna=False).to_dict()}")

    print("\nReconciliation against DATA_DICTIONARY.md benchmarks:")
    print(f"  - Raw rows == 450                       : {len(df_waybills) == 450} (actual: {len(df_waybills)})")
    print(f"  - Violations == 24 (5.33%)              : {n_violations == 24} (actual: {n_violations}, {violation_rate:.2f}%)")
    print(f"  - Clean rows == 426                     : {len(clean_df) == 426} (actual: {len(clean_df)})")
    print(f"  - Clean Shipping_Fee == 25,991,500 VND  : {clean_shipping_fee == 25991500} (actual: {clean_shipping_fee:,.0f})")
    print(f"  - Benchmark SLA ON_TIME == 67.33%       : Raw={raw_on_time_pct:.2f}%, Clean={clean_on_time_pct:.2f}%")


if __name__ == "__main__":
    main()
