"""
Sample Retail & E-Commerce Sales Dataset Generator (Phase 1)
----------------------------------------------------------
Note: Kaggle API credentials are unavailable in this environment, so this script
generates a realistic synthetic sample dataset clearly labeled as SAMPLE DATA.
The schema and distributions are modeled on real-world Retail & E-Commerce
(Superstore-style) transactions across 2023-2025, with intentional data quality
anomalies injected to exercise and validate the Phase 1 cleaning pipeline.
"""

from pathlib import Path
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_OUTPUT_PATH = ROOT_DIR / "data" / "raw" / "retail_ecommerce_sales_sample_raw.csv"

SEED = 42
BASE_ROWS = 5000


PRODUCT_CATALOG = [
    # Technology
    ("PRD-1001", "Technology", "Accessories", "Wireless Ergonomic Mouse", 34.99, 14.50),
    ("PRD-1002", "Technology", "Accessories", "Mechanical Gaming Keyboard", 89.99, 41.00),
    ("PRD-1003", "Technology", "Accessories", "USB-C Multiport Hub", 49.99, 19.50),
    ("PRD-1004", "Technology", "Audio", "Noise Cancelling Headphones", 199.99, 98.00),
    ("PRD-1005", "Technology", "Audio", "Bluetooth Portable Speaker", 74.50, 32.00),
    ("PRD-1006", "Technology", "Computing", "27-Inch 4K Monitor", 349.00, 215.00),
    ("PRD-1007", "Technology", "Computing", "15-Inch Business Laptop", 899.00, 620.00),
    ("PRD-1008", "Technology", "Peripherals", "HD Webcam 1080p", 59.99, 24.00),
    # Furniture
    ("PRD-2001", "Furniture", "Chairs", "Mesh Ergonomic Office Chair", 259.00, 142.00),
    ("PRD-2002", "Furniture", "Chairs", "Executive Leather Chair", 389.00, 225.00),
    ("PRD-2003", "Furniture", "Tables", "Standing Desk Converter", 179.00, 92.00),
    ("PRD-2004", "Furniture", "Tables", "L-Shaped Study Desk", 319.00, 185.00),
    ("PRD-2005", "Furniture", "Storage", "4-Tier Steel Bookshelf", 129.00, 64.00),
    ("PRD-2006", "Furniture", "Lighting", "LED Architect Desk Lamp", 44.00, 17.50),
    # Office Supplies
    ("PRD-3001", "Office Supplies", "Paper", "Premium A4 Copy Paper Box", 42.00, 21.00),
    ("PRD-3002", "Office Supplies", "Binders", "Heavy-Duty Ring Binder Pack", 18.50, 7.20),
    ("PRD-3003", "Office Supplies", "Writing", "Gel Ink Pen Set 24-Pack", 14.99, 5.10),
    ("PRD-3004", "Office Supplies", "Appliances", "Cross-Cut Paper Shredder", 115.00, 62.00),
    ("PRD-3005", "Office Supplies", "Storage", "Modular Desk Organizer", 26.00, 9.80),
    # Apparel & Lifestyle (E-commerce / Retail mix)
    ("PRD-4001", "Apparel & Lifestyle", "Bags", "Waterproof Laptop Backpack", 64.99, 26.50),
    ("PRD-4002", "Apparel & Lifestyle", "Drinkware", "Insulated Stainless Tumbler", 28.00, 9.50),
    ("PRD-4003", "Apparel & Lifestyle", "Apparel", "Cotton Polo Uniform Shirt", 32.00, 12.80),
    ("PRD-4004", "Apparel & Lifestyle", "Travel", "Carry-On Hardside Spinner", 149.00, 74.00),
]

CITY_REGION_MAP = {
    "New York": "East",
    "Boston": "East",
    "Philadelphia": "East",
    "Chicago": "Central",
    "Dallas": "Central",
    "Minneapolis": "Central",
    "Seattle": "West",
    "San Francisco": "West",
    "Los Angeles": "West",
    "Denver": "West",
    "Atlanta": "South",
    "Miami": "South",
    "Austin": "South",
    "Charlotte": "South",
    "Detroit": "North",
    "Cleveland": "North",
}

CHANNELS = ["E-Commerce", "Retail Store"]
CHANNEL_WEIGHTS = [0.58, 0.42]

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEGMENT_WEIGHTS = [0.52, 0.30, 0.18]

SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_WEIGHTS = [0.56, 0.22, 0.15, 0.07]

DISCOUNT_CHOICES = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30]
DISCOUNT_WEIGHTS = [0.46, 0.16, 0.18, 0.10, 0.07, 0.03]

CUSTOMER_FIRST = [
    "Aarav", "Sophia", "Liam", "Olivia", "Noah", "Emma", "Ethan", "Mia",
    "Lucas", "Ava", "Mason", "Isabella", "Rohan", "Ananya", "Daniel", "Chloe",
    "Benjamin", "Grace", "Vikram", "Elena",
]
CUSTOMER_LAST = [
    "Sharma", "Patel", "Johnson", "Williams", "Brown", "Jones", "Garcia",
    "Miller", "Davis", "Martinez", "Wilson", "Anderson", "Taylor", "Thomas",
    "Mehta", "Nair", "Kapoor", "Clark", "Lewis", "Walker",
]


def _format_mixed_date(dt: pd.Timestamp, rng: np.random.Generator) -> str:
    """Return a date string in one of several mixed but unambiguous formats."""
    p = rng.random()
    if p < 0.58:
        return dt.strftime("%Y-%m-%d")
    if p < 0.74:
        return dt.strftime("%m/%d/%Y")
    if p < 0.86:
        return dt.strftime("%d-%b-%Y")
    if p < 0.95:
        return dt.strftime("%Y/%m/%d")
    return f" {dt.strftime('%b %d, %Y')} "


def generate_raw_dataset() -> pd.DataFrame:
    """Generate a realistic raw retail & e-commerce dataset with injected anomalies."""
    rng = np.random.default_rng(SEED)

    # Generate customer pool (650 customers)
    num_customers = 650
    customer_ids = [f"CUST-{1000 + i}" for i in range(num_customers)]
    customer_names = [
        f"{rng.choice(CUSTOMER_FIRST)} {rng.choice(CUSTOMER_LAST)}"
        for _ in range(num_customers)
    ]
    customer_segments = rng.choice(SEGMENTS, size=num_customers, p=SEGMENT_WEIGHTS)

    # Order dates across 2023-01-01 to 2025-12-31 with Q4 holiday uplift
    all_dates = pd.date_range("2023-01-01", "2025-12-31", freq="D")
    month_weights = np.array(
        [1.0 + (0.45 if d.month in (11, 12) else 0.15 if d.month in (6, 7) else 0.0) for d in all_dates]
    )
    month_weights /= month_weights.sum()

    cities = list(CITY_REGION_MAP.keys())

    rows = []
    used_pairs = set()

    for idx in range(BASE_ROWS):
        order_num = 100001 + idx // 1  # unique order lines; occasional multi-line orders
        if idx > 0 and rng.random() < 0.18:
            order_id = rows[-1]["Order ID"]
            order_dt = pd.Timestamp(rows[-1]["_base_order_dt"])
            ship_dt = pd.Timestamp(rows[-1]["_base_ship_dt"])
            cust_idx = rows[-1]["_cust_idx"]
            city = rows[-1]["City"]
            region = rows[-1]["_base_region"]
            channel = rows[-1]["Sales Channel"]
            ship_mode = rows[-1]["Ship Mode"]
        else:
            order_id = f"ORD-{2023 + (idx % 3)}-{order_num}"
            order_dt = pd.Timestamp(rng.choice(all_dates, p=month_weights))
            ship_lag = int(rng.integers(1, 7))
            ship_dt = order_dt + pd.Timedelta(days=ship_lag)
            cust_idx = int(rng.integers(0, num_customers))
            city = str(rng.choice(cities))
            region = CITY_REGION_MAP[city]
            channel = str(rng.choice(CHANNELS, p=CHANNEL_WEIGHTS))
            ship_mode = str(rng.choice(SHIP_MODES, p=SHIP_WEIGHTS))

        # Pick a product not already on the same order_id
        prod = PRODUCT_CATALOG[int(rng.integers(0, len(PRODUCT_CATALOG)))]
        while (order_id, prod[0]) in used_pairs:
            prod = PRODUCT_CATALOG[int(rng.integers(0, len(PRODUCT_CATALOG)))]
        used_pairs.add((order_id, prod[0]))

        prod_id, category, sub_category, prod_name, unit_price, unit_cost = prod
        qty = int(rng.integers(1, 9))
        discount = float(rng.choice(DISCOUNT_CHOICES, p=DISCOUNT_WEIGHTS))

        gross = unit_price * qty
        sales = round(gross * (1.0 - discount), 2)
        profit = round(sales - (unit_cost * qty), 2)

        rows.append(
            {
                "Order ID": order_id,
                "Order Date": _format_mixed_date(order_dt, rng),
                "Ship Date": _format_mixed_date(ship_dt, rng),
                "Sales Channel": channel,
                "Customer ID": customer_ids[cust_idx],
                "Customer Name": customer_names[cust_idx],
                "Segment": customer_segments[cust_idx],
                "City": city,
                "Region": region,
                "Product ID": prod_id,
                "Category": category,
                "Sub-Category": sub_category,
                "Product Name": prod_name,
                "Unit Price": unit_price,
                "Quantity": qty,
                "Discount": discount,
                "Unit Cost": unit_cost,
                "Total Sales": sales,
                "Profit": profit,
                "Ship Mode": ship_mode,
                "Data Source": "SAMPLE_DATA_SYNTHETIC",
                "_base_order_dt": order_dt,
                "_base_ship_dt": ship_dt,
                "_cust_idx": cust_idx,
                "_base_region": region,
            }
        )

    df = pd.DataFrame(rows).drop(
        columns=["_base_order_dt", "_base_ship_dt", "_cust_idx", "_base_region"]
    )

    # ------------------------------------------------------------------
    # Inject realistic raw data quality anomalies
    # ------------------------------------------------------------------
    n = len(df)

    # 1. Missing values across multiple columns
    df.loc[rng.choice(n, size=85, replace=False), "Customer Name"] = np.nan
    df.loc[rng.choice(n, size=65, replace=False), "Region"] = np.nan
    df.loc[rng.choice(n, size=90, replace=False), "Discount"] = np.nan
    df.loc[rng.choice(n, size=50, replace=False), "Ship Mode"] = np.nan
    df.loc[rng.choice(n, size=40, replace=False), "Unit Price"] = np.nan
    df.loc[rng.choice(n, size=35, replace=False), "Total Sales"] = np.nan

    # 2. Unstandardized Region names (case, whitespace, aliases, typos)
    region_messy_map = {
        "East": ["east", "EAST", " East ", "East Coast", "E"],
        "West": ["west", "WEST", " West ", "West Coast", "W"],
        "Central": ["central", "CENTRAL", " Central ", "centrl"],
        "South": ["south", "SOUTH", " South ", "S."],
        "North": ["north", "NORTH", " North ", "N."],
    }
    messy_region_idx = rng.choice(n, size=420, replace=False)
    for i in messy_region_idx:
        val = df.at[i, "Region"]
        if pd.notna(val) and val in region_messy_map:
            df.at[i, "Region"] = str(rng.choice(region_messy_map[val]))

    # 3. Unstandardized Product Names & Categories (case, extra spaces, typos)
    messy_prod_idx = rng.choice(n, size=380, replace=False)
    for i in messy_prod_idx:
        pname = str(df.at[i, "Product Name"])
        choice = rng.random()
        if choice < 0.35:
            df.at[i, "Product Name"] = pname.lower()
        elif choice < 0.65:
            df.at[i, "Product Name"] = pname.upper()
        elif choice < 0.85:
            df.at[i, "Product Name"] = f"  {pname.replace(' ', '  ')}  "
        else:
            df.at[i, "Product Name"] = pname.replace("Ergonomic", "Ergnomic").replace("Wireless", "Wireles")

    messy_cat_idx = rng.choice(n, size=140, replace=False)
    for i in messy_cat_idx:
        cat = str(df.at[i, "Category"])
        df.at[i, "Category"] = f" {cat.lower()} " if rng.random() < 0.5 else cat.upper()

    # 4. Negative or invalid Sales / Quantity / Discount values
    neg_sales_idx = rng.choice(n, size=45, replace=False)
    for i in neg_sales_idx:
        df.at[i, "Total Sales"] = -abs(float(df.at[i, "Total Sales"])) if pd.notna(df.at[i, "Total Sales"]) else -99.99

    zero_invalid_idx = rng.choice(n, size=25, replace=False)
    for i in zero_invalid_idx:
        if rng.random() < 0.5:
            df.at[i, "Quantity"] = 0
            df.at[i, "Total Sales"] = 0.0
        else:
            df.at[i, "Quantity"] = -2

    invalid_disc_idx = rng.choice(n, size=20, replace=False)
    for i in invalid_disc_idx:
        df.at[i, "Discount"] = 1.5 if rng.random() < 0.5 else -0.10

    # 5. Corrupted / invalid date strings
    bad_date_idx = rng.choice(n, size=18, replace=False)
    for i in bad_date_idx:
        df.at[i, "Order Date"] = str(rng.choice(["2024-02-30", "TBD", "N/A", "invalid_date"]))

    # 6. Exact duplicate rows (120) + near-duplicate Order ID & Product ID rows (30)
    exact_dups = df.sample(n=120, random_state=SEED)
    near_dups = df.sample(n=30, random_state=SEED + 1).copy()
    near_dups["Customer Name"] = near_dups["Customer Name"].fillna("Unknown") + " "

    df_raw = pd.concat([df, exact_dups, near_dups], ignore_index=True)
    df_raw = df_raw.sample(frac=1.0, random_state=SEED).reset_index(drop=True)
    return df_raw


def main() -> None:
    RAW_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_raw = generate_raw_dataset()
    df_raw.to_csv(RAW_OUTPUT_PATH, index=False, encoding="utf-8")
    print(f"Generated SAMPLE raw dataset: {RAW_OUTPUT_PATH}")
    print(f"Shape: {df_raw.shape[0]:,} rows x {df_raw.shape[1]} columns")


if __name__ == "__main__":
    main()
