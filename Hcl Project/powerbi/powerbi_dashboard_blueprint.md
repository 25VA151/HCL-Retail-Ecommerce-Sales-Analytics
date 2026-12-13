# Power BI Dashboard Blueprint & Build Specification (Phase 3)

> **Environment Status Notice:** Microsoft Power BI Desktop (`Microsoft.MicrosoftPowerBIDesktop_2.160.1233.0_x64__8wekyb3d8bbwe`) is installed via the Microsoft Store, but direct GUI/UI automation is unavailable from this non-interactive agent shell (`MainWindowHandle = 0` and zero UIAutomation windows exposed). Because `.pbix` is a proprietary binary format and no fake `.pbix` should ever be generated, this folder provides the complete verified Power Query M, DAX, JSON theme, model relationships, and step-by-step instructions to save `powerbi/Hcl_Sales_Dashboard.pbix` in Power BI Desktop.

---

## 1. Data Connection & Star Schema Model

Connect Power BI Desktop to either:
- **Oracle SQL Database (Recommended Enterprise Path):** Use `VW_PBI_SALES_FACT_DETAIL` (or tables `CUSTOMERS`, `PRODUCTS`, `ORDERS`, `SALES`) from Phase 2 (`sql/06_powerbi_views.sql`).
- **Cleaned CSV (Portable Local Path):** Use `data/processed/retail_ecommerce_sales_cleaned.csv` via `powerbi/power_query_m_scripts.pq`.

### Model Relationships
- `Dim_Date[Date]` (`1`) $\rightarrow$ `Fact_Sales[order_date]` (`*`) *(Single cross-filter direction)*
- `Dim_Customers[customer_id]` (`1`) $\rightarrow$ `Fact_Sales[customer_id]` (`*`)
- `Dim_Products[product_id]` (`1`) $\rightarrow$ `Fact_Sales[product_id]` (`*`)

### Required Hierarchies (for Drill-Down)
1. **Calendar Hierarchy (`Dim_Date`):** `Year` $\rightarrow$ `Quarter` $\rightarrow$ `Year-Month` $\rightarrow$ `Date`
2. **Product Hierarchy (`Dim_Products`):** `category` $\rightarrow$ `sub_category` $\rightarrow$ `product_name`
3. **Geography Hierarchy (`Fact_Sales`):** `region` $\rightarrow$ `city`

---

## 2. Dashboard Page Architecture (16:9 Canvas — `1280 x 720`)

Apply `powerbi/dashboard_theme.json` via **View $\rightarrow$ Themes $\rightarrow$ Browse for themes**.

### Top Header & Interactive Slicer Bar
- **Title Banner:** `Sales Performance Dashboard — Retail & E-Commerce (2023–2025)` + dynamic subtitle `[Selected Filters Subtitle]`
- **4 Interactive Slicers (Horizontal / Dropdown with Sync Slicers enabled across pages):**
  1. **Date:** `Dim_Date[Date]` (Between / Relative Date slider) + `Dim_Date[Year]` buttons
  2. **Region:** `Fact_Sales[region]` (`Central`, `East`, `North`, `South`, `West`)
  3. **Category:** `Dim_Products[category]` (`Technology`, `Furniture`, `Apparel & Lifestyle`, `Office Supplies`)
  4. **Product:** `Dim_Products[product_name]` (Searchable dropdown)

### Row 1: 6 Executive KPI Cards (`dax_measures.dax`)
| KPI Card | DAX Measure | Expected Unfiltered Value |
|---|---|---:|
| **Total Revenue** | `[Total Revenue]` | `$3,182,082.67` (`$3.18M`) |
| **Total Profit** | `[Total Profit]` | `$1,270,842.27` (`$1.27M`) |
| **Total Orders** | `[Total Orders]` | `4,049` |
| **Total Customers** | `[Total Customers]` | `650` |
| **Total Quantity** | `[Total Quantity]` | `22,035` |
| **Profit Margin** | `[Profit Margin]` | `39.94%` |

### Page 1: Executive Overview Visuals
1. **Monthly Sales Trend (Line & Clustered Column / Area Chart):**
   - X-Axis: Calendar Hierarchy (`Year` $\rightarrow$ `Quarter` $\rightarrow$ `Year-Month`) with drill-down enabled
   - Y-Axis: `[Total Revenue]` and `[Total Profit]`
2. **Category-wise Sales (Clustered Bar Chart with Drill-Down):**
   - Y-Axis: Product Hierarchy (`category` $\rightarrow$ `sub_category` $\rightarrow$ `product_name`)
   - X-Axis: `[Total Revenue]` & `[Total Profit]`
3. **Region-wise Sales (Clustered Column / Filled Map with Drill-Down):**
   - X-Axis: Geography Hierarchy (`region` $\rightarrow$ `city`)
   - Y-Axis: `[Total Revenue]` | Tooltip: `[Profit Margin]`, `[Total Orders]`
4. **Top 10 Products by Revenue (Horizontal Bar Chart):**
   - Y-Axis: `Dim_Products[product_name]` | X-Axis: `[Total Revenue]`
   - Visual-level Top N filter: Top `10` by `[Total Revenue]`

### Page 2: Customer, Profit & Channel Analysis
5. **Top 10 Customers (Table / Horizontal Bar Chart):**
   - Rows: `Dim_Customers[customer_name]`, `Dim_Customers[segment]`
   - Values: `[Total Revenue]`, `[Total Profit]`, `[Total Orders]`, `[Average Order Value (AOV)]`
   - Visual-level Top N filter: Top `10` by `[Total Revenue]`
6. **Profit Analysis (Scatter Chart + Waterfall / Matrix):**
   - Scatter: X = `[Total Revenue]`, Y = `[Profit Margin]`, Details = `Dim_Products[sub_category]`, Legend = `Dim_Products[category]`, Size = `[Total Quantity]`
   - Conditional color formatting driven by `[Profit Margin Status Color]`
7. **Sales by Payment Mode — Schema Gap Note & Channel/Ship Mode Equivalent:**
   - **Important Schema Note:** The Phase 1/2 dataset contains `sales_channel` (`E-Commerce`, `Retail Store`) and `ship_mode` (`Standard Class`, `Second Class`, `First Class`, `Same Day`), and does **not** include a `payment_mode` column.
   - **Current Visual:** Donut / Stacked Bar showing `[Total Revenue]` by `sales_channel` & `ship_mode`.
   - **If `payment_mode` is added later:** Add `payment_mode VARCHAR2(30)` to `ORDERS` (Oracle) / CSV, refresh Power Query, and swap `ship_mode` for `payment_mode` in this visual.

---

## 3. Interactive Filtering & Drill-Down Configuration

- Set **Edit Interactions** (`Format -> Edit interactions`) to **Filter** (not Highlight) across bar/column charts so clicking a Region or Category cleanly filters KPI cards, trends, and Top 10 rankings.
- Configure **Drillthrough Page** (`Order & Product Detail`) triggered on `category`, `region`, or `customer_id`.

---

## 4. Exact Steps to Finish & Save `Hcl_Sales_Dashboard.pbix` in Power BI Desktop

1. **Open Power BI Desktop** from Windows Start Menu (`Power BI Desktop`).
2. **Import Cleaned Dataset (`Fact_Sales`) with Refreshable Connection:**
   - Go to **Home $\rightarrow$ Transform data $\rightarrow$ New Source $\rightarrow$ Blank Query $\rightarrow$ Advanced Editor**.
   - Paste **Option A** from `powerbi/power_query_m_scripts.pq` (pointing directly to `C:\Users\HP\Desktop\Hcl Project\data\processed\retail_ecommerce_sales_cleaned.csv`) and rename the query to `Fact_Sales`.
   - Verify all 30 columns and their data types (`order_date`/`ship_date` = Date, `unit_price`/`gross_sales`/`discount_amount`/`total_sales`/`unit_cost`/`total_cost`/`profit` = Currency, `quantity`/`order_year`/`ship_days` = Whole Number, `discount`/`profit_margin_pct` = Decimal Number).
3. **Create Dimension & Dynamic Date Tables:**
   - Create 3 more **Blank Queries** in Power Query Editor using the `Dim_Customers`, `Dim_Products`, and `Dim_Date` M scripts in `powerbi/power_query_m_scripts.pq`.
   - Click **Home $\rightarrow$ Close & Apply**. (Clicking **Home $\rightarrow$ Refresh** anytime in Power BI Desktop re-reads `retail_ecommerce_sales_cleaned.csv` and dynamically extends `Dim_Date`.)
4. **Mark Date Table & Configure Relationships (Model View):**
   - Right-click `Dim_Date` $\rightarrow$ **Mark as date table** $\rightarrow$ select `[Date]`.
   - Verify the 3 one-to-many (`1:*`) relationships in **Model View**:
     - `Dim_Date[Date]` $\rightarrow$ `Fact_Sales[order_date]`
     - `Dim_Customers[customer_id]` $\rightarrow$ `Fact_Sales[customer_id]`
     - `Dim_Products[product_id]` $\rightarrow$ `Fact_Sales[product_id]`
5. **Create `_Measures` Table & Add DAX Measures:**
   - Click **Home $\rightarrow$ Enter Data** $\rightarrow$ name the table `_Measures` $\rightarrow$ **Load**.
   - Add each measure from `powerbi/dax_measures.dax` (`Total Revenue`, `Total Profit`, `Total Orders`, `Total Customers`, `Total Quantity`, `Profit Margin`, plus Time Intelligence & Ranking measures), and format Currency measures as `$#,##0.00` and `%` measures as `0.00%`.
   - Right-click `Column1` in `_Measures` and **Hide** it so `_Measures` becomes a dedicated Measures group.
6. **Apply Theme & Build Visuals:**
   - Click **View $\rightarrow$ Themes $\rightarrow$ Browse for themes** $\rightarrow$ select `powerbi/dashboard_theme.json`.
   - Build Page 1 & Page 2 visuals and slicers per Section 2 above.
7. **Save the Report:**
   - Click **File $\rightarrow$ Save As** and save to: `C:\Users\HP\Desktop\Hcl Project\powerbi\Hcl_Sales_Dashboard.pbix`.
