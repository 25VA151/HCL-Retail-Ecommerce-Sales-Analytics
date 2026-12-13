"""
Phase 3: Portfolio Dashboard Mockup Generator
---------------------------------------------
Generates two high-resolution Power BI-styled dashboard mockup screenshots in
screenshots/ using the verified cleaned dataset (data/processed/retail_ecommerce_sales_cleaned.csv).
Clearly notes that these are Python-rendered design previews matching the
Power BI blueprint (powerbi/powerbi_dashboard_blueprint.md), as Power BI Desktop
is not installed in this environment to compile a binary .pbix file.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
CLEANED_CSV_PATH = ROOT_DIR / "data" / "processed" / "retail_ecommerce_sales_cleaned.csv"
SCREENSHOTS_DIR = ROOT_DIR / "screenshots"

BG_CANVAS = "#F4F6FA"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#DCE3EE"
NAVY = "#1E4E79"
GREEN = "#1B9E77"
AMBER = "#D95F02"
BLUE = "#4C72B0"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#64748B"


def _style_card_ax(ax: plt.Axes, title: str, subtitle: str = "") -> None:
    """Apply clean Power BI card styling to a matplotlib Axes."""
    ax.set_facecolor(CARD_BG)
    for spine in ax.spines.values():
        spine.set_edgecolor(CARD_BORDER)
        spine.set_linewidth(1.0)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.set_axisbelow(True)
    ax.tick_params(colors=TEXT_MUTED, labelsize=8.5)
    if subtitle:
        ax.set_title(f"{title}\n{subtitle}", loc="left", fontsize=10.5, fontweight="bold", color=TEXT_DARK, pad=10)
    else:
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold", color=TEXT_DARK, pad=10)


def render_page_1(df: pd.DataFrame) -> None:
    """Render Page 1: Executive Overview (6 KPI cards + 4 core visuals)."""
    fig = plt.figure(figsize=(17, 10), facecolor=BG_CANVAS)

    # Top header & KPI grid (clean non-overlapping positioning)
    gs_top = fig.add_gridspec(
        nrows=2,
        ncols=6,
        height_ratios=[0.48, 0.72],
        hspace=0.28,
        wspace=0.22,
        left=0.04,
        right=0.97,
        top=0.96,
        bottom=0.73,
    )

    # Bottom 2x2 visual grid with generous horizontal wspace for y-tick labels
    gs_vis = fig.add_gridspec(
        nrows=2,
        ncols=2,
        width_ratios=[1.25, 1.0],
        hspace=0.42,
        wspace=0.34,
        left=0.055,
        right=0.97,
        top=0.67,
        bottom=0.06,
    )

    # Header & Slicer Strip
    ax_hdr = fig.add_subplot(gs_top[0, :])
    ax_hdr.set_facecolor(NAVY)
    ax_hdr.set_xticks([])
    ax_hdr.set_yticks([])
    for sp in ax_hdr.spines.values():
        sp.set_visible(False)
    ax_hdr.text(
        0.015, 0.64,
        "Sales Performance Dashboard — Retail & E-Commerce (2023–2025)",
        color="#FFFFFF", fontsize=16, fontweight="bold", va="center", transform=ax_hdr.transAxes
    )
    ax_hdr.text(
        0.015, 0.22,
        "Slicers:  [Date: 2023-01-01 to 2025-12-31]   [Region: All]   [Category: All]   [Product: All]     |     Power BI Layout Mockup (Source: Cleaned Dataset)",
        color="#DBEAFE", fontsize=9.5, va="center", transform=ax_hdr.transAxes
    )

    # 6 KPI Cards
    total_rev = float(df["total_sales"].sum())
    total_profit = float(df["profit"].sum())
    total_orders = int(df["order_id"].nunique())
    total_customers = int(df["customer_id"].nunique())
    total_qty = int(df["quantity"].sum())
    profit_margin = (total_profit / total_rev) * 100.0

    kpi_cards = [
        ("TOTAL REVENUE", f"${total_rev / 1e6:.2f}M", f"${total_rev:,.2f}", NAVY),
        ("TOTAL PROFIT", f"${total_profit / 1e6:.2f}M", f"${total_profit:,.2f}", GREEN),
        ("TOTAL ORDERS", f"{total_orders:,}", "Unique Orders", BLUE),
        ("TOTAL CUSTOMERS", f"{total_customers:,}", "Active Accounts", "#6D28D9"),
        ("QUANTITY SOLD", f"{total_qty:,}", "Total Units", "#0F766E"),
        ("PROFIT MARGIN", f"{profit_margin:.2f}%", "Net Margin %", AMBER),
    ]

    for idx, (label, big_val, sub, accent) in enumerate(kpi_cards):
        ax_k = fig.add_subplot(gs_top[1, idx])
        ax_k.set_facecolor(CARD_BG)
        ax_k.set_xticks([])
        ax_k.set_yticks([])
        for sp in ax_k.spines.values():
            sp.set_edgecolor(CARD_BORDER)
            sp.set_linewidth(1.0)
        ax_k.add_patch(patches.Rectangle((0, 0), 0.035, 1.0, transform=ax_k.transAxes, color=accent, clip_on=False))
        ax_k.text(0.10, 0.76, label, fontsize=8.5, fontweight="bold", color=TEXT_MUTED, transform=ax_k.transAxes)
        ax_k.text(0.10, 0.36, big_val, fontsize=19, fontweight="bold", color=accent, transform=ax_k.transAxes)
        ax_k.text(0.10, 0.12, sub, fontsize=8.0, color=TEXT_MUTED, transform=ax_k.transAxes)

    # Visual 1: Monthly Sales & Profit Trend (top-left)
    ax_m = fig.add_subplot(gs_vis[0, 0])
    monthly = df.groupby("order_month", as_index=False)[["total_sales", "profit"]].sum().sort_values("order_month")
    x_m = np.arange(len(monthly))
    ax_m.fill_between(x_m, monthly["total_sales"] / 1000, color=NAVY, alpha=0.12)
    ax_m.plot(x_m, monthly["total_sales"] / 1000, color=NAVY, marker="o", markersize=4, linewidth=2, label="Total Revenue ($K)")
    ax_m.plot(x_m, monthly["profit"] / 1000, color=GREEN, marker="s", markersize=3.5, linewidth=1.8, label="Total Profit ($K)")
    ticks = list(range(0, len(monthly), 3))
    ax_m.set_xticks(ticks)
    ax_m.set_xticklabels(monthly["order_month"].iloc[ticks], rotation=22, ha="right")
    ax_m.set_ylabel("USD ($ Thousands)", fontsize=9, color=TEXT_MUTED)
    ax_m.set_ylim(0, (monthly["total_sales"].max() / 1000) * 1.18)
    ax_m.legend(frameon=False, loc="upper left", fontsize=8.5, ncol=2)
    _style_card_ax(ax_m, "Monthly Sales & Profit Trend (Drill-Down: Year -> Quarter -> Month)")

    # Visual 2: Category-wise Sales & Profit (top-right)
    ax_c = fig.add_subplot(gs_vis[0, 1])
    cat_agg = df.groupby("category", as_index=False)[["total_sales", "profit"]].sum().sort_values("total_sales", ascending=True)
    y_c = np.arange(len(cat_agg))
    ax_c.barh(y_c + 0.18, cat_agg["total_sales"] / 1000, height=0.34, color=NAVY, label="Revenue ($K)")
    ax_c.barh(y_c - 0.18, cat_agg["profit"] / 1000, height=0.34, color=GREEN, label="Profit ($K)")
    ax_c.set_yticks(y_c)
    ax_c.set_yticklabels(cat_agg["category"], fontsize=8.8)
    ax_c.set_xlabel("USD ($ Thousands)", fontsize=8.5, color=TEXT_MUTED)
    ax_c.set_xlim(0, (cat_agg["total_sales"].max() / 1000) * 1.18)
    ax_c.legend(frameon=False, loc="lower right", fontsize=8.5)
    _style_card_ax(ax_c, "Category-wise Sales & Profit")

    # Visual 3: Region-wise Sales (bottom-left)
    ax_r = fig.add_subplot(gs_vis[1, 0])
    reg_agg = df.groupby("region", as_index=False)[["total_sales", "profit"]].sum().sort_values("total_sales", ascending=False)
    rx = np.arange(len(reg_agg))
    bars = ax_r.bar(rx, reg_agg["total_sales"] / 1000, width=0.52, color=BLUE)
    ax_r.set_xticks(rx)
    ax_r.set_xticklabels(reg_agg["region"], fontsize=9)
    ax_r.set_ylabel("Total Revenue ($K)", fontsize=9, color=TEXT_MUTED)
    ax_r.set_ylim(0, (reg_agg["total_sales"].max() / 1000) * 1.20)
    for idx, bar in enumerate(bars):
        margin = (reg_agg.iloc[idx]["profit"] / reg_agg.iloc[idx]["total_sales"]) * 100
        ax_r.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 14,
            f"${bar.get_height():.0f}K\n({margin:.1f}%)",
            ha="center", va="bottom", fontsize=8, color=TEXT_DARK
        )
    _style_card_ax(ax_r, "Region-wise Sales & Profit Margin (Drill-Down: Region -> City)")

    # Visual 4: Top 10 Products by Revenue (bottom-right)
    ax_p = fig.add_subplot(gs_vis[1, 1])
    top10 = (
        df.groupby("product_name", as_index=False)["total_sales"]
        .sum()
        .sort_values("total_sales", ascending=True)
        .tail(10)
    )
    py = np.arange(len(top10))
    p_bars = ax_p.barh(py, top10["total_sales"] / 1000, height=0.62, color=NAVY)
    ax_p.set_yticks(py)
    ax_p.set_yticklabels(top10["product_name"], fontsize=8.3)
    ax_p.set_xlabel("Total Revenue ($ Thousands)", fontsize=8.5, color=TEXT_MUTED)
    ax_p.set_xlim(0, (top10["total_sales"].max() / 1000) * 1.18)
    for bar in p_bars:
        ax_p.text(bar.get_width() + 8, bar.get_y() + bar.get_height() / 2, f"${bar.get_width():.1f}K", va="center", fontsize=8, color=TEXT_DARK)
    _style_card_ax(ax_p, "Top 10 Products by Revenue")

    fig.savefig(SCREENSHOTS_DIR / "01_executive_dashboard_mockup.png", dpi=160)
    plt.close(fig)


def render_page_2(df: pd.DataFrame) -> None:
    """Render Page 2: Top 10 Customers, Profit Analysis, YoY Growth & Channel/Ship Mode."""
    fig = plt.figure(figsize=(17, 9.8), facecolor=BG_CANVAS)

    gs_hdr = fig.add_gridspec(
        nrows=1, ncols=1, left=0.04, right=0.97, top=0.96, bottom=0.87
    )
    gs_body = fig.add_gridspec(
        nrows=2,
        ncols=2,
        hspace=0.44,
        wspace=0.35,
        left=0.135,
        right=0.97,
        top=0.82,
        bottom=0.07,
    )

    ax_hdr = fig.add_subplot(gs_hdr[0, 0])
    ax_hdr.set_facecolor(NAVY)
    ax_hdr.set_xticks([])
    ax_hdr.set_yticks([])
    for sp in ax_hdr.spines.values():
        sp.set_visible(False)
    ax_hdr.text(
        0.015, 0.64,
        "Profitability, Customer & Channel Deep-Dive (Page 2 Mockup)",
        color="#FFFFFF", fontsize=15.5, fontweight="bold", va="center", transform=ax_hdr.transAxes
    )
    ax_hdr.text(
        0.015, 0.22,
        "Power BI Blueprint Preview — Top Customers, Sub-Category Profit Analysis, Channel/Ship Mode & YoY Growth",
        color="#DBEAFE", fontsize=9.5, va="center", transform=ax_hdr.transAxes
    )

    # Visual 5: Top 10 Customers (resolve canonical name per customer_id matching Phase 2 SQL)
    ax_cu = fig.add_subplot(gs_body[0, 0])
    cust_map = (
        df[df["customer_name"] != "Unknown Customer"]
        .groupby("customer_id")["customer_name"]
        .first()
        .to_dict()
    )
    df_cu = df.copy()
    df_cu["canonical_customer_name"] = df_cu["customer_id"].map(cust_map).fillna(df_cu["customer_name"])
    top_cust = (
        df_cu.groupby(["customer_id", "canonical_customer_name", "segment"], as_index=False)["total_sales"]
        .sum()
        .sort_values("total_sales", ascending=True)
        .tail(10)
    )
    labels_cu = [f"{r['canonical_customer_name']} ({r['segment'][:4]})" for _, r in top_cust.iterrows()]
    cy = np.arange(len(top_cust))
    c_bars = ax_cu.barh(cy, top_cust["total_sales"] / 1000, height=0.62, color=BLUE)
    ax_cu.set_yticks(cy)
    ax_cu.set_yticklabels(labels_cu, fontsize=8.5)
    ax_cu.set_xlabel("Lifetime Revenue ($ Thousands)", fontsize=9, color=TEXT_MUTED)
    ax_cu.set_xlim(0, (top_cust["total_sales"].max() / 1000) * 1.18)
    for bar in c_bars:
        ax_cu.text(bar.get_width() + 0.25, bar.get_y() + bar.get_height() / 2, f"${bar.get_width():.1f}K", va="center", fontsize=8, color=TEXT_DARK)
    _style_card_ax(ax_cu, "Top 10 Customers by Revenue")

    # Visual 6: Profit Analysis (Sub-Category Profit & Margin % ranked cleanly)
    ax_pa = fig.add_subplot(gs_body[0, 1])
    sub_agg = (
        df.groupby(["category", "sub_category"], as_index=False)
        .agg(total_sales=("total_sales", "sum"), profit=("profit", "sum"))
        .sort_values("profit", ascending=True)
        .tail(12)
    )
    sub_agg["margin_pct"] = (sub_agg["profit"] / sub_agg["total_sales"]) * 100
    cat_colors = {
        "Technology": NAVY,
        "Furniture": GREEN,
        "Apparel & Lifestyle": AMBER,
        "Office Supplies": "#6D28D9",
    }
    sy_p = np.arange(len(sub_agg))
    bar_colors = [cat_colors.get(c, BLUE) for c in sub_agg["category"]]
    p_bars = ax_pa.barh(sy_p, sub_agg["profit"] / 1000, height=0.64, color=bar_colors)
    ax_pa.set_yticks(sy_p)
    ax_pa.set_yticklabels(sub_agg["sub_category"], fontsize=8.3)
    ax_pa.set_xlabel("Total Profit ($ Thousands)", fontsize=9, color=TEXT_MUTED)
    ax_pa.set_xlim(0, (sub_agg["profit"].max() / 1000) * 1.30)
    for idx, bar in enumerate(p_bars):
        margin = sub_agg.iloc[idx]["margin_pct"]
        ax_pa.text(
            bar.get_width() + 4,
            bar.get_y() + bar.get_height() / 2,
            f"${bar.get_width():.1f}K ({margin:.1f}%)",
            va="center", fontsize=7.8, color=TEXT_DARK
        )
    legend_handles = [patches.Patch(color=col, label=cat) for cat, col in cat_colors.items()]
    ax_pa.legend(handles=legend_handles, frameon=False, loc="lower right", fontsize=8)
    _style_card_ax(ax_pa, "Profit Analysis: Top 12 Sub-Categories (Profit & Margin %)")

    # Visual 7: Sales by Channel & Ship Mode (Schema gap note for Payment Mode)
    ax_sm = fig.add_subplot(gs_body[1, 0])
    ch_ship = df.groupby(["ship_mode", "sales_channel"], as_index=False)["total_sales"].sum()
    pivot_cs = ch_ship.pivot(index="ship_mode", columns="sales_channel", values="total_sales").fillna(0)
    pivot_cs = pivot_cs.loc[pivot_cs.sum(axis=1).sort_values(ascending=True).index]
    sy = np.arange(len(pivot_cs))
    ecom_vals = pivot_cs["E-Commerce"] / 1000
    ret_vals = pivot_cs["Retail Store"] / 1000
    ax_sm.barh(sy, ecom_vals, height=0.55, color=NAVY, label="E-Commerce")
    ax_sm.barh(sy, ret_vals, left=ecom_vals, height=0.55, color=GREEN, label="Retail Store")
    ax_sm.set_yticks(sy)
    ax_sm.set_yticklabels(pivot_cs.index, fontsize=9)
    ax_sm.set_xlabel("Total Revenue ($ Thousands)", fontsize=9, color=TEXT_MUTED)
    ax_sm.set_xlim(0, (ecom_vals + ret_vals).max() * 1.20)
    for i, total in enumerate(ecom_vals + ret_vals):
        ax_sm.text(total + 25, i, f"${total:,.0f}K", va="center", fontsize=8.5, color=TEXT_DARK)
    ax_sm.legend(frameon=False, loc="lower right", fontsize=8.5)
    _style_card_ax(
        ax_sm,
        "Sales by Channel & Shipping Mode",
        "Note: Payment Mode not in schema; showing Channel & Ship Mode"
    )

    # Visual 8: Annual YoY Revenue & Profit Growth (2023-2025)
    ax_yoy = fig.add_subplot(gs_body[1, 1])
    yr_agg = df.groupby("order_year", as_index=False)[["total_sales", "profit"]].sum().sort_values("order_year")
    yx = np.arange(len(yr_agg))
    b1 = ax_yoy.bar(yx - 0.18, yr_agg["total_sales"] / 1000, width=0.35, color=NAVY, label="Total Revenue ($K)")
    b2 = ax_yoy.bar(yx + 0.18, yr_agg["profit"] / 1000, width=0.35, color=GREEN, label="Total Profit ($K)")
    ax_yoy.set_xticks(yx)
    ax_yoy.set_xticklabels([str(int(y)) for y in yr_agg["order_year"]], fontsize=10)
    ax_yoy.set_ylabel("USD ($ Thousands)", fontsize=9, color=TEXT_MUTED)
    ax_yoy.set_ylim(0, (yr_agg["total_sales"].max() / 1000) * 1.32)
    for i, bar in enumerate(b1):
        yoy_txt = ""
        if i > 0:
            prev = yr_agg.iloc[i - 1]["total_sales"]
            curr = yr_agg.iloc[i]["total_sales"]
            pct = (curr - prev) / prev * 100
            yoy_txt = f"\n({pct:+.2f}% YoY)"
        ax_yoy.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 18, f"${bar.get_height():,.0f}K{yoy_txt}", ha="center", va="bottom", fontsize=8, color=TEXT_DARK)
    for bar in b2:
        ax_yoy.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 18, f"${bar.get_height():,.0f}K", ha="center", va="bottom", fontsize=8, color=GREEN)
    ax_yoy.legend(frameon=False, loc="upper center", ncol=2, fontsize=8.5)
    _style_card_ax(ax_yoy, "Annual Performance & Year-over-Year (YoY) Growth")

    fig.savefig(SCREENSHOTS_DIR / "02_profit_and_channel_analysis_mockup.png", dpi=160)
    plt.close(fig)


def main() -> None:
    if not CLEANED_CSV_PATH.exists():
        raise FileNotFoundError(f"Cleaned CSV not found at {CLEANED_CSV_PATH}")
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEANED_CSV_PATH, encoding="utf-8")
    render_page_1(df)
    render_page_2(df)
    print("Generated Power BI dashboard mockup previews in screenshots/.")


if __name__ == "__main__":
    main()
