# HCL Retail E-Commerce Sales Analytics — Scene-by-Scene Production & Recording Plan

**Output Video:** `HCL_Project_Demo.mp4` (`1920x1080`, 30 fps, H.264 video + AAC narration & soft ambient music + synchronized `.srt` & burned-in subtitles)  
**Target Duration:** ~6.5 – 7.5 minutes  
**Thumbnail:** `HCL_Project_Demo_Thumbnail.png` (`1280x720`)  
**Scope Honesty Note:** Because this agent operates inside a non-interactive Windows session where Power BI Desktop GUI windows (`MainWindowHandle = 0`) and live Oracle Database (`sqlplus`) are unavailable, `HCL_Project_Demo.mp4` combines **genuine captured CSV previews, genuine Python script source & live terminal execution logs, genuine matplotlib/seaborn project charts (`reports/01..05_*.png`), genuine TMDL/DAX definitions, and the existing project Power BI layout previews (`screenshots/01..02_*.png`)**, while explicitly disclosing pending interactive Power BI Desktop `.pbix` save and live Oracle DB execution.

---

## Scene Matrix & Recording Blueprint

| Scene | Title | Est. Window | Visual Assets Shown | Transition & Subtitles |
|---|---|---|---|---|
| **00** | **Opening Title Slide** | `0:00 – 0:11` | Branded corporate navy/teal opening slide with project title, subtitle, and KPI preview badges | Fade-in from black + subtle intro pad + crisp white-on-navy lower-third subtitles |
| **01** | **Project Introduction** | `0:11 – 0:39` | End-to-end architecture diagram (`Raw CSV -> Python -> Star Schema / SQL -> Power BI`) + folder tree | Cross-dissolve (`0.4s`); highlight 4 core project pillars sequentially |
| **02** | **Dataset Explanation** | `0:39 – 1:17` | Real excerpt of `data/raw/retail_customer_sales_dataset.csv` (`7,084 x 24`) + `quarantined_invalid_records.csv` + 4-domain breakdown | Cross-dissolve; highlight `Transaction_ID`, lowercase `north`, `Order_Date`, `Returned` |
| **03** | **Python Data Cleaning** | `1:17 – 2:22` | Verbatim code from `python/clean_and_eda.py` (`DATE_FORMATS`, `REGION_MAPPING`, `GENDER_MAPPING`) + `9/9 PASS` audit + `reports/01_data_cleaning_comparison.png` | Two-beat transition: Code/Audit rules (`1:17–1:47`) -> Chart 01 comparison (`1:47–2:22`) |
| **04** | **Exploratory Data Analysis** | `2:22 – 3:18` | Genuine project charts: `02_eda_revenue_profit_by_category_region.png`, `03_eda_monthly_sales_profit_trend.png`, `04_eda_channel_segment_top_products.png` | Two-beat transition: Category & Region (`2:22–2:55`) -> Monthly Trend & Channels (`2:55–3:18`) |
| **05** | **Power BI Data Model** | `3:18 – 3:58` | Verified Star Schema visual (`Fact_Sales`, `Dim_Customers`, `Dim_Products`, `Dim_Date`, `_Measures`), M query notes & verbatim DAX formulas | Diagram slide highlighting `1:*` single-direction keys & `_Measures` table |
| **06** | **Power BI Dashboard Demo** | `3:58 – 4:56` | Actual project dashboard layouts `screenshots/01_executive_dashboard_mockup.png` (13 visuals) & `screenshots/02_profit_and_channel_analysis_mockup.png` (11 visuals) + `.pbip` status callout | Two-beat transition: Page 1 (`3:58–4:23`) -> Page 2 + pending `.pbix` disclosure (`4:23–4:56`) |
| **07** | **Key Business Results** | `4:56 – 5:30` | Full-screen KPI Scorecard displaying all 7 verified totals (`$76,731,189.27`, `$25,127,882.66`, `32.75%`, `7,000`, `1,576`, `21,068`, `$10,961.60`) | Clean scorecard layout synced to KPI narration |
| **08** | **Advanced Analytics & Insights** | `5:30 – 6:27` | Genuine `reports/05_customer_segmentation_and_geography.png` + Top 5 SKU table + 3 executive insights (YoY margin, `12.57%` returns, SLA parity) | Split view: Chart 05 & SKUs on left, RFM & operational takeaway cards on right |
| **09** | **Technologies & Workflow** | `6:27 – 7:04` | Tech stack grid (`Python 3.13`, `Power BI PBIP/TMDL/PBIR`, `DAX`, `Oracle SQL`, `Git LFS`) + honest SQL/Git status disclosures | Structured stack cards + amber transparency notice cards |
| **10** | **Conclusion & Closing Slide** | `7:04 – 7:34` | Validation summary (`9/9 Python PASS`, `24/24 PBIR PASS`), 4 future-scope roadmap items & closing thank-you slide | Smooth fade-out (`1.0s` visual / `2.8s` audio tail) |

---

## Optional Manual Screen-Capture Supplement (If Presenter Wants Live GUI B-Roll)

While `HCL_Project_Demo.mp4` is complete and presentation-ready out of the box, if you wish to splice live mouse clicks inside Power BI Desktop or Oracle SQL Developer on your desktop:
1. Open `C:\Users\HP\Desktop\Hcl Project\powerbi\Hcl_Sales_Dashboard.pbip` in **Microsoft Power BI Desktop**.
2. Click **Home -> Refresh**, then **File -> Save As -> `powerbi\Hcl_Sales_Dashboard.pbix`**.
3. Record a 30–45 second OBS Studio / Windows Snipping Tool (`Win + Shift + R`) clip clicking slicers (`Region`, `Category`, `Date`) and switching between **Executive Overview** and **Profit, Customer & Channel**.
4. *(Optional)* Run `sql/run_all_oracle.sql` after updating column mappings from 30 to 36 columns in Oracle SQL Developer and capture `SELECT * FROM VW_PBI_EXECUTIVE_KPIS;`.
