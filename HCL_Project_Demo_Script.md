# HCL Retail E-Commerce Sales Analytics — Complete Narration Script

**Target Duration:** ~6.5 – 7.5 minutes (automatically synchronized with neural voiceover, captions & transitions in `HCL_Project_Demo.mp4`)  
**Presentation Style:** Executive & Technical Panel Walkthrough (HCL Project Submission, Viva & Technical Interview Ready)  
**Audio Format:** Clear English voice narration (`en-US-AndrewNeural`) + subtle corporate ambient music (`-23 dB` bed) + burned-in & SRT subtitles

---

## Opening Title Slide (`00_opening`)

> Welcome to the technical walkthrough of the **HCL Retail E-Commerce Sales Analytics** project, transforming raw transactional data into an audited Business Intelligence solution.

---

## Scene 1 — Project Introduction (`01_intro`)

> Multi-channel retail exports rarely arrive ready for executive dashboards. Duplicate transactions, inconsistent dates, misspelled regions, missing demographics, and invalid discounts distort KPI reporting.
>
> This project solves that end-to-end inside a unified pipeline: Python data cleaning and validation, exploratory analysis, RFM customer segmentation, a star-schema Power BI semantic model with 29 DAX measures, and an Oracle SQL warehouse architecture.

---

## Scene 2 — Dataset Explanation (`02_dataset`)

> Let us inspect the active raw dataset, `retail_customer_sales_dataset.csv`, inside `data/raw`. It holds **7,084 raw rows** across **24 columns** spanning January 2023 through December 2024.
>
> These fields cover order timelines, customer demographics across **Consumer**, **Corporate**, and **Home Office** segments across **16 states** and **48 cities**, product pricing and profit metrics across **five categories**, plus payment methods, delivery modes, customer ratings, and returns. Earlier synthetic files remain preserved untouched in `data/backup_original`.

---

## Scene 3 — Python Data Cleaning (`03a_cleaning_code`, `03b_cleaning_audit`)

> Phase 1 automates cleaning inside `python/clean_and_eda.py`. Across all **7,084** rows, the script resolved **1,179 missing cells** spanning Delivery Date, Age, Income, Discount, Rating, and Satisfaction. Six invalid ages from negative twelve up to 999 were imputed by category median. Mixed non-ISO dates were standardized, and fifteen orders where delivery preceded order date were repaired using median delivery-mode lead times.
>
> Six corrupted discounts and seventy-one missing discounts were mathematically recovered from Sales, Unit Price, and Quantity. Twelve messy region strings collapsed into **East, North, South, and West**, while eight gender labels normalized to **Female** and **Male**. Deterministic deduplication removed **61 exact duplicates** and quarantined **23 format-variant duplicate Transaction IDs** into `quarantined_invalid_records.csv`. All **nine automated assertions** passed, exporting **7,000 clean rows** across **36 enriched columns** in `retail_ecommerce_sales_cleaned.csv`.

---

## Scene 4 — Exploratory Data Analysis (`04a_eda_cat_reg`, `04b_eda_trend_channels`)

> Exploratory Data Analysis reveals strong structural drivers. **Electronics** leads category sales at **$37.64 million**, or **49.05 percent** of revenue, followed by **Furniture** at **$26.06 million**, or **33.96 percent**. Together they account for **83.01 percent** of total sales. Regionally, revenue balances smoothly from **$20.02 million** in East to **$18.06 million** in North, with steady margins between **32.49 and 33.01 percent**.
>
> Across the 24-month timeline from January 2023 to December 2024, monthly revenue ranges between **$2.3 million and $3.86 million**. Meanwhile, payment adoption across Cash on Delivery, UPI, Debit Card, Credit Card, and Net Banking stays evenly distributed between **$14.51 and $16.28 million**.

---

## Scene 5 — Power BI Data Model (`05_data_model`)

> Instead of a flat CSV, Power BI uses a four-table **Star Schema** stored in TMDL format inside `Hcl_Sales_Dashboard.SemanticModel`. At the center sits **`Fact_Sales`** with all **7,000 rows** ingested via Power Query M.
>
> Three dimensions filter `Fact_Sales` via active one-to-many relationships: **`Dim_Date`** covering **731 days** as the official Date Table, **`Dim_Customers`** with **1,576 unique customers** using modal segment resolution, and **`Dim_Products`** covering **25 SKUs** with a Category-to-Product hierarchy. All **29 explicit DAX measures** reside in the **`_Measures`** table.

---

## Scene 6 — Power BI Dashboard Demonstration (`06a_pbi_page1`, `06b_pbi_page2_status`)

> The report layout defined in PBIR version four comprises **24 visuals** across two pages styled with `dashboard_theme.json`, illustrated here via project layout previews. **Page 1, Executive Overview**, pairs **13 visuals**: four synced slicers for Date, Region, Category, and Product, six KPI cards, Monthly Trend, Category Sales, Regional Performance, and Top 10 Products.
>
> **Page 2, Profit, Customer and Channel**, configures **11 visuals** carrying those synced slicers across Top 10 Customers, Product Profit and Margin, Payment Method Sales, and YoY Comparison. Transparency note: all **33 report JSONs and 7 TMDL files** inside `Hcl_Sales_Dashboard.pbip` pass Microsoft schema checks. Because desktop GUI automation is unavailable here, opening the PBIP in Power BI Desktop to refresh and save `Hcl_Sales_Dashboard.pbix` remains a manual GUI step.

---

## Scene 7 — Key Business Results (`07_key_kpis`)

> Every headline KPI reconciles identically across Python and DAX: Total Revenue is **$76,731,189.27**. Total Profit is **$25,127,882.66**, a **32.75 percent** profit margin. These metrics span **7,000 orders**, **1,576 active customers**, **21,068 units sold**, and an Average Order Value of **$10,961.60**.

---

## Scene 8 — Advanced Analytics and Business Insights (`08_advanced_insights`)

> In Phase 2, `python/advanced_analytics.py` exports seven analytical tables and computes RFM quartiles for all **1,576 customers**. Segmentation highlights strong Pareto concentration: **367 Platinum** customers generate **$37.95 million**, or **49.5 percent** of sales, and Platinum plus Gold accounts together drive **79.87 percent** of revenue.
>
> Top products include **LED Monitor** at **$7.86 million** and **Wireless Mouse** at **$7.74 million**, led geographically by **Mumbai, Durgapur, and Cuttack**. Key recommendations include expanding 2024's **78-basis-point** margin gain to **33.14 percent**, investigating the **12.57 percent return rate** worth **$9.04 million**, and fixing delivery SLA parity where Express averages **5.64 days** versus Standard at **5.65 days**.

---

## Scene 9 — Technologies and Project Workflow (`09_tech_workflow`)

> The project combines Python 3.13, Pandas, NumPy, Matplotlib, and Seaborn for ETL and analytics; Power Query M, TMDL, 29 DAX measures, and PBIR for Business Intelligence; and Git LFS for version control. Seven Oracle SQL scripts in the `sql` folder provide 3NF schemas, SQL*Loader control files, MERGE ETL, window queries, and six reporting views.
>
> Transparency note: those SQL scripts reflect the initial 30-column schema and await 36-column alignment and live Oracle execution, while recent dataset updates await push to GitHub.

---

## Scene 10 — Conclusion (`10_conclusion`)

> To summarize, **HCL Retail E-Commerce Sales Analytics** converts **7,084 raw rows** into **7,000 validated orders**, reconciles **$76.73 million** in revenue, segments **1,576 customers**, and validates **24 BI visuals**. Next steps are saving the interactive PBIX file, aligning Oracle SQL to 36 columns, adding a Returns analysis page, and pushing updates to GitHub. Thank you for watching.
