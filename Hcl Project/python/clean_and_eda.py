"""
Phase 1: Retail & E-Commerce Sales Data Cleaning, Validation, and EDA
---------------------------------------------------------------------
Loads the raw sample dataset, profiles data quality issues before cleaning,
applies deterministic cleaning and standardization rules, calculates financial
metrics (Total Sales, Total Cost, Profit, Profit Margin %), validates all
post-cleaning invariants, and generates EDA summaries, charts, and reports.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = ROOT_DIR / "data" / "raw" / "retail_ecommerce_sales_sample_raw.csv"
CLEANED_DATA_PATH = ROOT_DIR / "data" / "processed" / "retail_ecommerce_sales_cleaned.csv"
QUARANTINE_DATA_PATH = ROOT_DIR / "data" / "processed" / "quarantined_invalid_records.csv"
REPORTS_DIR = ROOT_DIR / "reports"

DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d", "%d-%b-%Y", "%b %d, %Y")

REGION_MAPPING = {
    "east": "East",
    "east coast": "East",
    "e": "East",
    "west": "West",
    "west coast": "West",
    "w": "West",
    "central": "Central",
    "centrl": "Central",
    "south": "South",
    "s.": "South",
    "s": "South",
    "north": "North",
    "n.": "North",
    "n": "North",
}

PRODUCT_TYPO_FIXES = {
    "ergnomic": "ergonomic",
    "wireles": "wireless",
}

CANONICAL_COLUMNS = {
    "Order ID": "order_id",
    "Order Date": "order_date",
    "Ship Date": "ship_date",
    "Sales Channel": "sales_channel",
    "Customer ID": "customer_id",
    "Customer Name": "customer_name",
    "Segment": "segment",
    "City": "city",
    "Region": "region",
    "Product ID": "product_id",
    "Category": "category",
    "Sub-Category": "sub_category",
    "Product Name": "product_name",
    "Unit Price": "unit_price",
    "Quantity": "quantity",
    "Discount": "discount",
    "Unit Cost": "unit_cost",
    "Total Sales": "total_sales",
    "Profit": "profit",
    "Ship Mode": "ship_mode",
    "Data Source": "data_source",
}


def parse_mixed_date(value: Any) -> pd.Timestamp:
    """Parse a date value across known mixed formats; return NaT if invalid."""
    if pd.isna(value):
        return pd.NaT
    text = str(value).strip()
    if not text or text.upper() in {"TBD", "N/A", "NA", "NONE", "INVALID_DATE"}:
        return pd.NaT
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(text, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.NaT


def normalize_whitespace_and_title(value: Any, fix_product_typos: bool = False) -> Any:
    """Collapse internal spaces, trim edges, and apply consistent title casing."""
    if pd.isna(value):
        return np.nan
    text = re.sub(r"\s+", " ", str(value).strip())
    if fix_product_typos:
        words = []
        for token in text.split(" "):
            low = token.lower()
            fixed = PRODUCT_TYPO_FIXES.get(low, token)
            words.append(fixed)
        text = " ".join(words)
    # Preserve hyphenated / uppercase tokens like USB-C, 4K, HD, LED, A4, L-Shaped
    preserve_upper = {"usb-c", "hd", "led", "4k", "a4", "l-shaped"}
    formatted_tokens = []
    for token in text.split(" "):
        low = token.lower()
        if low in preserve_upper:
            if low == "usb-c":
                formatted_tokens.append("USB-C")
            elif low == "l-shaped":
                formatted_tokens.append("L-Shaped")
            else:
                formatted_tokens.append(low.upper())
        elif "-" in token and not token.lower().startswith("27-") and not token.lower().startswith("15-"):
            formatted_tokens.append("-".join(part.capitalize() for part in token.split("-")))
        elif token.lower() in {"27-inch", "15-inch", "4-tier", "24-pack"}:
            num, word = token.split("-", 1)
            formatted_tokens.append(f"{num}-{word.capitalize()}")
        else:
            formatted_tokens.append(token.capitalize())
    return " ".join(formatted_tokens)


def normalize_region(value: Any) -> Any:
    """Map messy region variants to canonical North/South/East/West/Central."""
    if pd.isna(value):
        return np.nan
    cleaned = re.sub(r"\s+", " ", str(value).strip()).lower()
    return REGION_MAPPING.get(cleaned, cleaned.title())


def profile_dataset(df: pd.DataFrame, stage_name: str, is_raw: bool = True) -> dict[str, Any]:
    """Collect structured data quality metrics for before/after comparison."""
    order_id_col = "Order ID" if is_raw else "order_id"
    prod_id_col = "Product ID" if is_raw else "product_id"
    sales_col = "Total Sales" if is_raw else "total_sales"
    qty_col = "Quantity" if is_raw else "quantity"
    disc_col = "Discount" if is_raw else "discount"
    date_col = "Order Date" if is_raw else "order_date"
    region_col = "Region" if is_raw else "region"
    prod_name_col = "Product Name" if is_raw else "product_name"

    parsed_dates = df[date_col].apply(parse_mixed_date) if is_raw else pd.to_datetime(df[date_col], errors="coerce")
    sales_num = pd.to_numeric(df[sales_col], errors="coerce")
    qty_num = pd.to_numeric(df[qty_col], errors="coerce")
    disc_num = pd.to_numeric(df[disc_col], errors="coerce")

    return {
        "stage": stage_name,
        "row_count": int(len(df)),
        "column_count": int(df.shape[1]),
        "total_missing_cells": int(df.isna().sum().sum()),
        "columns_with_missing": int((df.isna().sum() > 0).sum()),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "duplicate_order_product_keys": int(df.duplicated(subset=[order_id_col, prod_id_col]).sum()),
        "negative_sales_rows": int((sales_num < 0).sum()),
        "zero_sales_rows": int((sales_num == 0).sum()),
        "invalid_quantity_rows": int((qty_num <= 0).sum()),
        "invalid_discount_rows": int(((disc_num < 0) | (disc_num >= 1.0)).sum()),
        "invalid_order_date_rows": int(parsed_dates.isna().sum()),
        "unique_regions": int(df[region_col].dropna().nunique()),
        "unique_product_names": int(df[prod_name_col].dropna().nunique()),
        "unique_product_ids": int(df[prod_id_col].dropna().nunique()),
        "total_sales_sum": round(float(sales_num.fillna(0).sum()), 2),
        "total_profit_sum": round(float(pd.to_numeric(df["Profit" if is_raw else "profit"], errors="coerce").fillna(0).sum()), 2),
    }


def clean_dataset(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Clean raw sales DataFrame and return (cleaned_df, quarantined_df, audit_stats)."""
    audit: dict[str, Any] = {}

    df = df_raw.rename(columns=CANONICAL_COLUMNS).copy()

    # Trim whitespace on key identifier columns before deduplication
    for col in ("order_id", "customer_id", "product_id", "city", "sales_channel", "segment"):
        df[col] = df[col].astype("string").str.strip()

    # 1. Remove exact duplicate rows
    exact_dup_mask = df.duplicated(keep="first")
    audit["exact_duplicates_removed"] = int(exact_dup_mask.sum())
    df = df.loc[~exact_dup_mask].copy()

    # 2. Remove near-duplicate (order_id, product_id) rows
    near_dup_mask = df.duplicated(subset=["order_id", "product_id"], keep="first")
    audit["near_duplicates_removed"] = int(near_dup_mask.sum())
    df = df.loc[~near_dup_mask].copy()

    # 3. Standardize text fields: region, category, sub_category, product_name, ship_mode
    df["region"] = df["region"].apply(normalize_region)
    df["category"] = df["category"].apply(lambda x: normalize_whitespace_and_title(x))
    df["sub_category"] = df["sub_category"].apply(lambda x: normalize_whitespace_and_title(x))
    df["product_name"] = df["product_name"].apply(
        lambda x: normalize_whitespace_and_title(x, fix_product_typos=True)
    )
    df["ship_mode"] = df["ship_mode"].apply(lambda x: normalize_whitespace_and_title(x))
    df["customer_name"] = df["customer_name"].apply(
        lambda x: re.sub(r"\s+", " ", str(x).strip()) if pd.notna(x) else np.nan
    )

    # Canonical product catalog lookup built from valid product_id mappings
    catalog_ref = (
        df.dropna(subset=["product_id", "product_name", "unit_price", "unit_cost"])
        .groupby("product_id", as_index=False)
        .agg(
            canonical_product_name=("product_name", lambda s: s.mode().iat[0]),
            canonical_unit_price=("unit_price", "median"),
            canonical_unit_cost=("unit_cost", "median"),
        )
    )
    prod_name_map = dict(zip(catalog_ref["product_id"], catalog_ref["canonical_product_name"]))
    prod_price_map = dict(zip(catalog_ref["product_id"], catalog_ref["canonical_unit_price"]))
    prod_cost_map = dict(zip(catalog_ref["product_id"], catalog_ref["canonical_unit_cost"]))

    df["product_name"] = df["product_id"].map(prod_name_map).fillna(df["product_name"])

    # Canonical city -> region lookup built from non-null regions
    city_region_ref = (
        df.dropna(subset=["city", "region"])
        .groupby("city")["region"]
        .agg(lambda s: s.mode().iat[0])
        .to_dict()
    )

    # 4. Parse mixed date formats
    df["order_date_parsed"] = df["order_date"].apply(parse_mixed_date)
    df["ship_date_parsed"] = df["ship_date"].apply(parse_mixed_date)

    # 5. Identify invalid / negative records to quarantine
    invalid_reasons = pd.Series("", index=df.index, dtype="object")

    bad_order_date = df["order_date_parsed"].isna()
    bad_ship_date = df["ship_date_parsed"].isna()
    bad_ship_before_order = (~bad_order_date) & (~bad_ship_date) & (df["ship_date_parsed"] < df["order_date_parsed"])
    neg_or_zero_sales = df["total_sales"].notna() & (df["total_sales"] <= 0)
    invalid_qty = df["quantity"].isna() | (df["quantity"] <= 0)
    invalid_disc = df["discount"].notna() & ((df["discount"] < 0) | (df["discount"] >= 1.0))

    def _append_reason(mask: pd.Series, label: str) -> None:
        nonlocal invalid_reasons
        invalid_reasons = np.where(
            mask,
            np.where(invalid_reasons == "", label, invalid_reasons + "; " + label),
            invalid_reasons,
        )

    _append_reason(bad_order_date, "Invalid/Unparseable Order Date")
    _append_reason(bad_ship_date, "Invalid/Unparseable Ship Date")
    _append_reason(bad_ship_before_order, "Ship Date Before Order Date")
    _append_reason(neg_or_zero_sales, "Negative or Zero Total Sales")
    _append_reason(invalid_qty, "Non-Positive or Missing Quantity")
    _append_reason(invalid_disc, "Out-of-Range Discount (<0 or >=1)")

    quarantine_mask = invalid_reasons != ""
    quarantined_df = df.loc[quarantine_mask].copy()
    quarantined_df["quarantine_reason"] = invalid_reasons[quarantine_mask]
    audit["quarantined_rows"] = int(quarantine_mask.sum())
    audit["quarantine_breakdown"] = {
        "invalid_order_date": int(bad_order_date.sum()),
        "invalid_ship_date": int(bad_ship_date.sum()),
        "ship_before_order": int(bad_ship_before_order.sum()),
        "negative_or_zero_sales": int(neg_or_zero_sales.sum()),
        "invalid_quantity": int(invalid_qty.sum()),
        "invalid_discount": int(invalid_disc.sum()),
    }

    df = df.loc[~quarantine_mask].copy()

    # 6. Impute recoverable missing values
    missing_imputed = {}
    missing_imputed["customer_name"] = int(df["customer_name"].isna().sum())
    df["customer_name"] = df["customer_name"].fillna("Unknown Customer")

    missing_imputed["region"] = int(df["region"].isna().sum())
    df["region"] = df["region"].fillna(df["city"].map(city_region_ref))

    missing_imputed["ship_mode"] = int(df["ship_mode"].isna().sum())
    ship_mode_mode = df["ship_mode"].mode().iat[0]
    df["ship_mode"] = df["ship_mode"].fillna(ship_mode_mode)

    missing_imputed["discount"] = int(df["discount"].isna().sum())
    df["discount"] = df["discount"].fillna(0.0).astype(float)

    missing_imputed["unit_price"] = int(df["unit_price"].isna().sum())
    df["unit_price"] = df["unit_price"].fillna(df["product_id"].map(prod_price_map)).astype(float)

    missing_imputed["unit_cost"] = int(df["unit_cost"].isna().sum())
    df["unit_cost"] = df["unit_cost"].fillna(df["product_id"].map(prod_cost_map)).astype(float)

    missing_imputed["total_sales_recalculated_from_missing"] = int(df["total_sales"].isna().sum())
    audit["missing_imputed"] = missing_imputed

    # 7. Calculate / reconcile Total Sales, Cost, Profit, Profit Margin %
    df["quantity"] = df["quantity"].astype(int)
    df["gross_sales"] = (df["unit_price"] * df["quantity"]).round(2)
    df["discount_amount"] = (df["gross_sales"] * df["discount"]).round(2)
    df["total_sales"] = (df["gross_sales"] * (1.0 - df["discount"])).round(2)
    df["total_cost"] = (df["unit_cost"] * df["quantity"]).round(2)
    df["profit"] = (df["total_sales"] - df["total_cost"]).round(2)
    df["profit_margin_pct"] = np.where(
        df["total_sales"] > 0, ((df["profit"] / df["total_sales"]) * 100.0).round(2), 0.0
    )

    # 8. Finalize date formatting & analytical calendar columns
    df["order_date"] = df["order_date_parsed"].dt.strftime("%Y-%m-%d")
    df["ship_date"] = df["ship_date_parsed"].dt.strftime("%Y-%m-%d")
    df["order_year"] = df["order_date_parsed"].dt.year.astype(int)
    df["order_quarter"] = "Q" + df["order_date_parsed"].dt.quarter.astype(str)
    df["order_month"] = df["order_date_parsed"].dt.strftime("%Y-%m")
    df["order_month_name"] = df["order_date_parsed"].dt.strftime("%b")
    df["ship_days"] = (df["ship_date_parsed"] - df["order_date_parsed"]).dt.days.astype(int)

    df = df.drop(columns=["order_date_parsed", "ship_date_parsed"])

    ordered_cols = [
        "order_id",
        "order_date",
        "ship_date",
        "order_year",
        "order_quarter",
        "order_month",
        "order_month_name",
        "ship_days",
        "sales_channel",
        "ship_mode",
        "customer_id",
        "customer_name",
        "segment",
        "city",
        "region",
        "product_id",
        "category",
        "sub_category",
        "product_name",
        "unit_price",
        "quantity",
        "discount",
        "gross_sales",
        "discount_amount",
        "total_sales",
        "unit_cost",
        "total_cost",
        "profit",
        "profit_margin_pct",
        "data_source",
    ]
    df = df[ordered_cols].sort_values(["order_date", "order_id", "product_id"]).reset_index(drop=True)

    return df, quarantined_df, audit


def validate_cleaned_dataset(df_clean: pd.DataFrame, before_profile: dict[str, Any], audit: dict[str, Any]) -> list[dict[str, Any]]:
    """Run strict validation checks and return a structured results list."""
    expected_rows = (
        before_profile["row_count"]
        - audit["exact_duplicates_removed"]
        - audit["near_duplicates_removed"]
        - audit["quarantined_rows"]
    )

    order_dt = pd.to_datetime(df_clean["order_date"], format="%Y-%m-%d", errors="raise")
    ship_dt = pd.to_datetime(df_clean["ship_date"], format="%Y-%m-%d", errors="raise")

    calc_sales = (df_clean["unit_price"] * df_clean["quantity"] * (1.0 - df_clean["discount"])).round(2)
    calc_profit = (df_clean["total_sales"] - (df_clean["unit_cost"] * df_clean["quantity"])).round(2)

    checks = [
        {
            "check": "Row Count Reconciliation",
            "expected": f"{expected_rows:,}",
            "actual": f"{len(df_clean):,}",
            "passed": len(df_clean) == expected_rows,
        },
        {
            "check": "Zero Missing Values",
            "expected": "0 nulls",
            "actual": f"{int(df_clean.isna().sum().sum())} nulls",
            "passed": int(df_clean.isna().sum().sum()) == 0,
        },
        {
            "check": "Zero Exact Duplicate Rows",
            "expected": "0",
            "actual": str(int(df_clean.duplicated().sum())),
            "passed": int(df_clean.duplicated().sum()) == 0,
        },
        {
            "check": "Unique (order_id, product_id) Line Keys",
            "expected": "0 duplicates",
            "actual": f"{int(df_clean.duplicated(subset=['order_id', 'product_id']).sum())} duplicates",
            "passed": int(df_clean.duplicated(subset=["order_id", "product_id"]).sum()) == 0,
        },
        {
            "check": "All Dates Valid ISO YYYY-MM-DD & Ship >= Order",
            "expected": "100% valid",
            "actual": f"{int((ship_dt >= order_dt).sum()):,} / {len(df_clean):,}",
            "passed": bool((ship_dt >= order_dt).all()),
        },
        {
            "check": "Positive Total Sales & Quantity",
            "expected": "Min Sales > 0, Min Qty > 0",
            "actual": f"Min Sales=${df_clean['total_sales'].min():.2f}, Min Qty={df_clean['quantity'].min()}",
            "passed": bool((df_clean["total_sales"] > 0).all() and (df_clean["quantity"] > 0).all()),
        },
        {
            "check": "Standardized Regions (5 Canonical Values)",
            "expected": "5 regions",
            "actual": f"{df_clean['region'].nunique()} ({', '.join(sorted(df_clean['region'].unique()))})",
            "passed": set(df_clean["region"].unique()) == {"Central", "East", "North", "South", "West"},
        },
        {
            "check": "1-to-1 Product ID to Product Name Consistency",
            "expected": "23 IDs == 23 Names",
            "actual": f"{df_clean['product_id'].nunique()} IDs, {df_clean['product_name'].nunique()} Names",
            "passed": df_clean["product_id"].nunique() == df_clean["product_name"].nunique() == 23,
        },
        {
            "check": "Total Sales Formula Reconciliation",
            "expected": "Max diff < $0.02",
            "actual": f"Max diff=${float((df_clean['total_sales'] - calc_sales).abs().max()):.4f}",
            "passed": bool(((df_clean["total_sales"] - calc_sales).abs() < 0.02).all()),
        },
        {
            "check": "Profit Formula Reconciliation",
            "expected": "Max diff < $0.02",
            "actual": f"Max diff=${float((df_clean['profit'] - calc_profit).abs().max()):.4f}",
            "passed": bool(((df_clean["profit"] - calc_profit).abs() < 0.02).all()),
        },
    ]

    for item in checks:
        assert item["passed"], f"Validation failed: {item}"
    return checks


def generate_charts(df_clean: pd.DataFrame, before_profile: dict[str, Any], after_profile: dict[str, Any]) -> None:
    """Create high-resolution data cleaning and EDA visualizations in reports/."""
    sns.set_theme(style="whitegrid", palette="deep")
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Before vs After Cleaning Comparison
    metrics = [
        ("Missing Cells", before_profile["total_missing_cells"], after_profile["total_missing_cells"]),
        ("Exact Duplicates", before_profile["exact_duplicate_rows"], after_profile["exact_duplicate_rows"]),
        ("Key Duplicates", before_profile["duplicate_order_product_keys"], after_profile["duplicate_order_product_keys"]),
        ("Neg/Zero Sales", before_profile["negative_sales_rows"] + before_profile["zero_sales_rows"], after_profile["negative_sales_rows"] + after_profile["zero_sales_rows"]),
        ("Invalid Qty", before_profile["invalid_quantity_rows"], after_profile["invalid_quantity_rows"]),
        ("Invalid Dates", before_profile["invalid_order_date_rows"], after_profile["invalid_order_date_rows"]),
    ]
    labels = [m[0] for m in metrics]
    before_vals = [m[1] for m in metrics]
    after_vals = [m[2] for m in metrics]

    fig, ax = plt.subplots(figsize=(10, 5.2))
    x = np.arange(len(labels))
    width = 0.36
    bars_b = ax.bar(x - width / 2, before_vals, width, label="Before Cleaning", color="#d95f02")
    bars_a = ax.bar(x + width / 2, after_vals, width, label="After Cleaning", color="#1b9e77")
    ax.set_title("Data Quality Issues: Before vs After Cleaning (Sample Dataset)", fontsize=13, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=15, ha="right")
    ax.set_ylabel("Record / Cell Count")
    ax.legend()
    for bar in bars_b:
        ax.annotate(f"{int(bar.get_height())}", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    ha="center", va="bottom", fontsize=9)
    for bar in bars_a:
        ax.annotate(f"{int(bar.get_height())}", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "01_data_cleaning_comparison.png", dpi=160)
    plt.close(fig)

    # 2. Revenue & Profit by Category and Region
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))

    cat_summary = (
        df_clean.groupby("category", as_index=False)[["total_sales", "profit"]]
        .sum()
        .sort_values("total_sales", ascending=True)
    )
    y_pos = np.arange(len(cat_summary))
    axes[0].barh(y_pos - 0.18, cat_summary["total_sales"] / 1000, height=0.35, label="Total Sales ($K)", color="#2b5c8f")
    axes[0].barh(y_pos + 0.18, cat_summary["profit"] / 1000, height=0.35, label="Profit ($K)", color="#2ca02c")
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(cat_summary["category"])
    axes[0].set_xlabel("Amount ($ Thousands)")
    axes[0].set_title("Sales & Profit by Category", fontsize=12, fontweight="bold")
    axes[0].legend()

    reg_summary = (
        df_clean.groupby("region", as_index=False)[["total_sales", "profit"]]
        .sum()
        .sort_values("total_sales", ascending=False)
    )
    rx = np.arange(len(reg_summary))
    axes[1].bar(rx - 0.18, reg_summary["total_sales"] / 1000, width=0.35, label="Total Sales ($K)", color="#2b5c8f")
    axes[1].bar(rx + 0.18, reg_summary["profit"] / 1000, width=0.35, label="Profit ($K)", color="#2ca02c")
    axes[1].set_xticks(rx)
    axes[1].set_xticklabels(reg_summary["region"])
    axes[1].set_ylabel("Amount ($ Thousands)")
    axes[1].set_title("Sales & Profit by Region", fontsize=12, fontweight="bold")
    axes[1].legend()

    fig.suptitle("Category & Regional Performance (2023-2025 Sample Data)", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "02_eda_revenue_profit_by_category_region.png", dpi=160)
    plt.close(fig)

    # 3. Monthly Sales & Profit Trend
    monthly = (
        df_clean.groupby("order_month", as_index=False)[["total_sales", "profit"]]
        .sum()
        .sort_values("order_month")
    )
    fig, ax = plt.subplots(figsize=(13, 5.0))
    ax.plot(monthly["order_month"], monthly["total_sales"] / 1000, marker="o", linewidth=2, label="Total Sales ($K)", color="#1f77b4")
    ax.plot(monthly["order_month"], monthly["profit"] / 1000, marker="s", linewidth=2, label="Total Profit ($K)", color="#2ca02c")
    ax.set_title("Monthly Sales & Profit Trend (Jan 2023 - Dec 2025)", fontsize=13, fontweight="bold")
    ax.set_ylabel("Amount ($ Thousands)")
    ax.set_xlabel("Order Month")
    tick_indices = list(range(0, len(monthly), 3))
    ax.set_xticks(tick_indices)
    ax.set_xticklabels(monthly["order_month"].iloc[tick_indices], rotation=35, ha="right")
    ax.legend()
    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "03_eda_monthly_sales_profit_trend.png", dpi=160)
    plt.close(fig)

    # 4. Sales Channel, Segment & Top 10 Products
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))

    chan_seg = df_clean.groupby(["sales_channel", "segment"], as_index=False)["total_sales"].sum()
    sns.barplot(data=chan_seg, x="sales_channel", y="total_sales", hue="segment", ax=axes[0])
    axes[0].set_title("Revenue by Sales Channel & Segment", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Sales Channel")
    axes[0].set_ylabel("Total Sales ($)")

    top10 = (
        df_clean.groupby("product_name", as_index=False)["total_sales"]
        .sum()
        .sort_values("total_sales", ascending=True)
        .tail(10)
    )
    axes[1].barh(top10["product_name"], top10["total_sales"] / 1000, color="#4c72b0")
    axes[1].set_title("Top 10 Products by Total Sales ($K)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Total Sales ($ Thousands)")

    fig.tight_layout()
    fig.savefig(REPORTS_DIR / "04_eda_channel_segment_top_products.png", dpi=160)
    plt.close(fig)


def write_reports(
    df_raw: pd.DataFrame,
    df_clean: pd.DataFrame,
    quarantined_df: pd.DataFrame,
    before_profile: dict[str, Any],
    after_profile: dict[str, Any],
    audit: dict[str, Any],
    validation_checks: list[dict[str, Any]],
) -> None:
    """Write Data Quality Report, Before/After Summary, and EDA Summary."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Before-and-After Cleaning Summary CSV + Markdown
    comparison_rows = [
        ("Row Count", before_profile["row_count"], after_profile["row_count"]),
        ("Column Count", before_profile["column_count"], after_profile["column_count"]),
        ("Total Missing Cells", before_profile["total_missing_cells"], after_profile["total_missing_cells"]),
        ("Exact Duplicate Rows", before_profile["exact_duplicate_rows"], after_profile["exact_duplicate_rows"]),
        ("Duplicate (Order ID, Product ID) Keys", before_profile["duplicate_order_product_keys"], after_profile["duplicate_order_product_keys"]),
        ("Negative Sales Rows", before_profile["negative_sales_rows"], after_profile["negative_sales_rows"]),
        ("Zero Sales Rows", before_profile["zero_sales_rows"], after_profile["zero_sales_rows"]),
        ("Invalid Quantity Rows (<= 0)", before_profile["invalid_quantity_rows"], after_profile["invalid_quantity_rows"]),
        ("Invalid Discount Rows (<0 or >=1)", before_profile["invalid_discount_rows"], after_profile["invalid_discount_rows"]),
        ("Invalid/Unparseable Order Dates", before_profile["invalid_order_date_rows"], after_profile["invalid_order_date_rows"]),
        ("Distinct Region Labels", before_profile["unique_regions"], after_profile["unique_regions"]),
        ("Distinct Product Names", before_profile["unique_product_names"], after_profile["unique_product_names"]),
        ("Total Sales ($)", before_profile["total_sales_sum"], after_profile["total_sales_sum"]),
        ("Total Profit ($)", before_profile["total_profit_sum"], after_profile["total_profit_sum"]),
    ]
    comp_df = pd.DataFrame(comparison_rows, columns=["Metric", "Before_Cleaning", "After_Cleaning"])
    comp_df["Delta"] = (comp_df["After_Cleaning"] - comp_df["Before_Cleaning"]).round(2)
    comp_df.to_csv(REPORTS_DIR / "before_after_cleaning_summary.csv", index=False)

    ba_lines = [
        "# Before-and-After Data Cleaning Summary",
        "",
        "> **Dataset Notice:** Generated from synthetic sample data (`data/raw/retail_ecommerce_sales_sample_raw.csv`, clearly identified as `SAMPLE_DATA_SYNTHETIC`) because Kaggle API credentials were unavailable.",
        "",
        "## Key Metrics Comparison",
        "",
        "| Metric | Before Cleaning | After Cleaning | Delta |",
        "|---|---:|---:|---:|",
    ]
    for metric, b_val, a_val in comparison_rows:
        delta = round(a_val - b_val, 2)
        if "($)" in metric:
            ba_lines.append(f"| {metric} | ${b_val:,.2f} | ${a_val:,.2f} | ${delta:+,.2f} |")
        else:
            ba_lines.append(f"| {metric} | {b_val:,} | {a_val:,} | {delta:+,} |")

    ba_lines.extend(
        [
            "",
            "## Row Reconciliation",
            f"- **Raw input rows:** {before_profile['row_count']:,}",
            f"- **Exact duplicates removed:** -{audit['exact_duplicates_removed']:,}",
            f"- **Near-duplicate (Order ID, Product ID) rows removed:** -{audit['near_duplicates_removed']:,}",
            f"- **Invalid/negative/unparseable rows quarantined:** -{audit['quarantined_rows']:,}",
            f"- **Final cleaned rows:** **{after_profile['row_count']:,}**",
            "",
            "![Before vs After Cleaning Comparison](01_data_cleaning_comparison.png)",
        ]
    )
    (REPORTS_DIR / "before_after_cleaning_summary.md").write_text("\n".join(ba_lines), encoding="utf-8")

    # 2. Data Quality Report
    missing_raw = df_raw.isna().sum()
    missing_raw = missing_raw[missing_raw > 0]

    dq_lines = [
        "# Data Quality Report (Phase 1)",
        "",
        "**Source Dataset:** `data/raw/retail_ecommerce_sales_sample_raw.csv` (**Sample Data — Synthetic Retail & E-Commerce Transactions**)",
        f"**Raw Shape:** {df_raw.shape[0]:,} rows x {df_raw.shape[1]} columns",
        f"**Cleaned Shape:** {df_clean.shape[0]:,} rows x {df_clean.shape[1]} columns",
        "",
        "## 1. Missing Values Detected & Resolution",
        "",
        "| Raw Column | Missing Count | Resolution Strategy |",
        "|---|---:|---|",
    ]
    resolution_notes = {
        "Order Date": "Quarantined (unparseable/missing date strings such as 'N/A', 'TBD', '2024-02-30')",
        "Customer Name": "Imputed with `'Unknown Customer'`",
        "Region": "Imputed deterministically from `City -> Region` lookup",
        "Discount": "Imputed with `0.0` (no discount)",
        "Ship Mode": "Imputed with modal shipping mode (`Standard Class`)",
        "Unit Price": "Imputed from canonical `Product ID -> Unit Price` catalog",
        "Total Sales": "Recalculated from `Unit Price * Quantity * (1 - Discount)` when inputs valid",
    }
    for col_name, cnt in missing_raw.items():
        dq_lines.append(f"| `{col_name}` | {int(cnt):,} | {resolution_notes.get(col_name, 'Handled / Recalculated')} |")

    qb = audit["quarantine_breakdown"]
    dq_lines.extend(
        [
            "",
            "## 2. Duplicates & Invalid Records Quarantined",
            "",
            f"- **Exact duplicate rows removed:** {audit['exact_duplicates_removed']:,}",
            f"- **Near-duplicate `(order_id, product_id)` rows removed:** {audit['near_duplicates_removed']:,}",
            f"- **Total invalid rows quarantined to `data/processed/quarantined_invalid_records.csv`:** {len(quarantined_df):,}",
            f"  - Negative or zero `Total Sales`: {qb['negative_or_zero_sales']:,}",
            f"  - Non-positive or missing `Quantity`: {qb['invalid_quantity']:,}",
            f"  - Out-of-range `Discount` (`< 0` or `>= 1`): {qb['invalid_discount']:,}",
            f"  - Invalid / unparseable `Order Date`: {qb['invalid_order_date']:,}",
            f"  - Invalid / unparseable `Ship Date`: {qb['invalid_ship_date']:,}",
            f"  - `Ship Date < Order Date`: {qb['ship_before_order']:,}",
            "",
            "## 3. Standardization & Enrichment Applied",
            "- Parsed 5 mixed raw date formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `YYYY/MM/DD`, `DD-Mon-YYYY`, `Mon DD, YYYY`) into ISO `YYYY-MM-DD`.",
            f"- Normalized `Region` from **{before_profile['unique_regions']}** messy variants into **5** canonical regions (`Central`, `East`, `North`, `South`, `West`).",
            f"- Normalized `Product Name` from **{before_profile['unique_product_names']}** messy/typo variants into **23** canonical SKU names matching the 23 `Product ID` values 1-to-1.",
            "- Reconciled `gross_sales`, `discount_amount`, `total_sales`, `total_cost`, `profit`, and `profit_margin_pct`.",
            "- Added analytical calendar & SLA fields (`order_year`, `order_quarter`, `order_month`, `order_month_name`, `ship_days`).",
            "",
            "## 4. Automated Post-Cleaning Validation Results",
            "",
            "| Validation Check | Expected | Actual | Status |",
            "|---|---|---|---|",
        ]
    )
    for chk in validation_checks:
        status = "PASS" if chk["passed"] else "FAIL"
        dq_lines.append(f"| {chk['check']} | {chk['expected']} | {chk['actual']} | **{status}** |")

    (REPORTS_DIR / "data_quality_report.md").write_text("\n".join(dq_lines), encoding="utf-8")

    # 3. EDA Summary Report
    total_rev = float(df_clean["total_sales"].sum())
    total_cost = float(df_clean["total_cost"].sum())
    total_profit = float(df_clean["profit"].sum())
    margin = (total_profit / total_rev) * 100.0
    unique_orders = int(df_clean["order_id"].nunique())
    total_units = int(df_clean["quantity"].sum())
    aov = total_rev / unique_orders

    cat_tbl = (
        df_clean.groupby("category", as_index=False)
        .agg(orders=("order_id", "nunique"), units=("quantity", "sum"), sales=("total_sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
    )
    cat_tbl["margin_pct"] = (cat_tbl["profit"] / cat_tbl["sales"] * 100).round(2)

    reg_tbl = (
        df_clean.groupby("region", as_index=False)
        .agg(orders=("order_id", "nunique"), sales=("total_sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
    )
    reg_tbl["margin_pct"] = (reg_tbl["profit"] / reg_tbl["sales"] * 100).round(2)

    chan_tbl = (
        df_clean.groupby("sales_channel", as_index=False)
        .agg(orders=("order_id", "nunique"), sales=("total_sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
    )

    top_prods = (
        df_clean.groupby(["product_id", "product_name", "category"], as_index=False)
        .agg(units=("quantity", "sum"), sales=("total_sales", "sum"), profit=("profit", "sum"))
        .sort_values("sales", ascending=False)
        .head(5)
    )

    eda_lines = [
        "# Exploratory Data Analysis (EDA) Summary",
        "",
        f"- **Date Coverage:** {df_clean['order_date'].min()} to {df_clean['order_date'].max()}",
        f"- **Cleaned Line Items:** {len(df_clean):,}",
        f"- **Unique Orders:** {unique_orders:,}",
        f"- **Total Units Sold:** {total_units:,}",
        f"- **Total Revenue (Net Sales):** ${total_rev:,.2f}",
        f"- **Total Cost:** ${total_cost:,.2f}",
        f"- **Total Profit:** ${total_profit:,.2f}",
        f"- **Overall Profit Margin:** {margin:.2f}%",
        f"- **Average Order Value (AOV):** ${aov:,.2f}",
        "",
        "## Performance by Category",
        "",
        "| Category | Orders | Units | Total Sales ($) | Total Profit ($) | Margin % |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for _, r in cat_tbl.iterrows():
        eda_lines.append(
            f"| {r['category']} | {int(r['orders']):,} | {int(r['units']):,} | ${r['sales']:,.2f} | ${r['profit']:,.2f} | {r['margin_pct']:.2f}% |"
        )

    eda_lines.extend(
        [
            "",
            "## Performance by Region",
            "",
            "| Region | Orders | Total Sales ($) | Total Profit ($) | Margin % |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for _, r in reg_tbl.iterrows():
        eda_lines.append(
            f"| {r['region']} | {int(r['orders']):,} | ${r['sales']:,.2f} | ${r['profit']:,.2f} | {r['margin_pct']:.2f}% |"
        )

    eda_lines.extend(
        [
            "",
            "## Performance by Sales Channel",
            "",
            "| Sales Channel | Orders | Total Sales ($) | Total Profit ($) |",
            "|---|---:|---:|---:|",
        ]
    )
    for _, r in chan_tbl.iterrows():
        eda_lines.append(f"| {r['sales_channel']} | {int(r['orders']):,} | ${r['sales']:,.2f} | ${r['profit']:,.2f} |")

    eda_lines.extend(
        [
            "",
            "## Top 5 Products by Total Sales",
            "",
            "| Product ID | Product Name | Category | Units | Total Sales ($) | Total Profit ($) |",
            "|---|---|---|---:|---:|---:|",
        ]
    )
    for _, r in top_prods.iterrows():
        eda_lines.append(
            f"| {r['product_id']} | {r['product_name']} | {r['category']} | {int(r['units']):,} | ${r['sales']:,.2f} | ${r['profit']:,.2f} |"
        )

    eda_lines.extend(
        [
            "",
            "## Visualizations",
            "- `reports/01_data_cleaning_comparison.png`",
            "- `reports/02_eda_revenue_profit_by_category_region.png`",
            "- `reports/03_eda_monthly_sales_profit_trend.png`",
            "- `reports/04_eda_channel_segment_top_products.png`",
        ]
    )
    (REPORTS_DIR / "eda_summary.md").write_text("\n".join(eda_lines), encoding="utf-8")


def main() -> None:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_DATA_PATH}. Run python/generate_sample_data.py first.")

    df_raw = pd.read_csv(RAW_DATA_PATH, encoding="utf-8")
    before_profile = profile_dataset(df_raw, "Before Cleaning", is_raw=True)

    df_clean, quarantined_df, audit = clean_dataset(df_raw)
    after_profile = profile_dataset(df_clean, "After Cleaning", is_raw=False)

    validation_checks = validate_cleaned_dataset(df_clean, before_profile, audit)

    CLEANED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(CLEANED_DATA_PATH, index=False, encoding="utf-8")
    quarantined_df.to_csv(QUARANTINE_DATA_PATH, index=False, encoding="utf-8")

    generate_charts(df_clean, before_profile, after_profile)
    write_reports(df_raw, df_clean, quarantined_df, before_profile, after_profile, audit, validation_checks)

    print("=== PHASE 1 CLEANING & VALIDATION COMPLETE ===")
    print(f"Raw rows:          {before_profile['row_count']:,}")
    print(f"Exact dups drop:   {audit['exact_duplicates_removed']:,}")
    print(f"Near dups drop:    {audit['near_duplicates_removed']:,}")
    print(f"Quarantined rows:  {audit['quarantined_rows']:,}")
    print(f"Cleaned rows:      {after_profile['row_count']:,}")
    print(f"Cleaned Total Sales:  ${after_profile['total_sales_sum']:,.2f}")
    print(f"Cleaned Total Profit: ${after_profile['total_profit_sum']:,.2f}")
    print("All 10 validation checks PASSED.")


if __name__ == "__main__":
    main()
