// ============================================================================
// File:        power_query_m_scripts.pq
// Project:     Sales Performance Dashboard - Retail & E-Commerce (Phase 3)
// Purpose:     Power Query (M) connection scripts for Power BI Desktop:
//                - Option A: Connect directly to Phase 1 cleaned CSV
//                - Option B: Connect directly to Phase 2 Oracle SQL views
//                - Calendar Dimension: Dim_Date (2023-01-01 to 2025-12-31)
// ============================================================================

// ----------------------------------------------------------------------------
// OPTION A: Fact_Sales from Cleaned CSV (Refreshable Local File Connection)
// Source File: C:\Users\HP\Desktop\Hcl Project\data\processed\retail_ecommerce_sales_cleaned.csv
// ----------------------------------------------------------------------------
let
    Source = Csv.Document(
        File.Contents("C:\Users\HP\Desktop\Hcl Project\data\processed\retail_ecommerce_sales_cleaned.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"order_id", type text},
            {"order_date", type date},
            {"ship_date", type date},
            {"order_year", Int64.Type},
            {"order_quarter", type text},
            {"order_month", type text},
            {"order_month_name", type text},
            {"ship_days", Int64.Type},
            {"sales_channel", type text},
            {"ship_mode", type text},
            {"customer_id", type text},
            {"customer_name", type text},
            {"segment", type text},
            {"city", type text},
            {"region", type text},
            {"product_id", type text},
            {"category", type text},
            {"sub_category", type text},
            {"product_name", type text},
            {"unit_price", Currency.Type},
            {"quantity", Int64.Type},
            {"discount", type number},
            {"gross_sales", Currency.Type},
            {"discount_amount", Currency.Type},
            {"total_sales", Currency.Type},
            {"unit_cost", Currency.Type},
            {"total_cost", Currency.Type},
            {"profit", Currency.Type},
            {"profit_margin_pct", type number},
            {"data_source", type text}
        }
    )
in
    TypedColumns


// ----------------------------------------------------------------------------
// OPTION B: Connect to Oracle Database Views (Phase 2 Integration)
// Requires Oracle Client / ODP.NET or Oracle Database connector in Power BI.
// ----------------------------------------------------------------------------
let
    OracleSource = Oracle.Database("localhost:1521/XEPDB1", [HierarchicalNavigation=true]),
    RetailSchema = OracleSource{[Schema="RETAIL_BI"]}[Data],
    FactView = RetailSchema{[Name="VW_PBI_SALES_FACT_DETAIL"]}[Data],
    LowercaseCols = Table.TransformColumnNames(FactView, Text.Lower),
    TypedView = Table.TransformColumnTypes(
        LowercaseCols,
        {
            {"order_date", type date},
            {"ship_date", type date},
            {"order_year", Int64.Type},
            {"ship_days", Int64.Type},
            {"unit_price", Currency.Type},
            {"quantity", Int64.Type},
            {"discount", type number},
            {"gross_sales", Currency.Type},
            {"discount_amount", Currency.Type},
            {"total_sales", Currency.Type},
            {"unit_cost", Currency.Type},
            {"total_cost", Currency.Type},
            {"profit", Currency.Type},
            {"profit_margin_pct", type number}
        }
    )
in
    TypedView


// ----------------------------------------------------------------------------
// STAR SCHEMA DIMENSIONS (Derived cleanly from Fact_Sales or Oracle Tables)
// ----------------------------------------------------------------------------

// Dim_Customers (resolves canonical non-unknown name per customer_id)
let
    Source = Fact_Sales,
    SelectedCols = Table.SelectColumns(Source, {"customer_id", "customer_name", "segment"}),
    NullUnknowns = Table.ReplaceValue(SelectedCols, "Unknown Customer", null, Replacer.ReplaceValue, {"customer_name"}),
    Sorted = Table.Sort(NullUnknowns, {{"customer_id", Order.Ascending}, {"customer_name", Order.Descending}}),
    Deduped = Table.Distinct(Sorted, {"customer_id"}),
    RestoredFallback = Table.ReplaceValue(Deduped, null, "Unknown Customer", Replacer.ReplaceValue, {"customer_name"})
in
    RestoredFallback

// Dim_Products
let
    Source = Fact_Sales,
    SelectedCols = Table.SelectColumns(Source, {"product_id", "product_name", "category", "sub_category", "unit_price", "unit_cost"}),
    Deduped = Table.Distinct(SelectedCols, {"product_id"})
in
    Deduped

// Dim_Date (Dynamic Continuous Calendar Table — expands automatically on Refresh)
let
    StartDate = Date.StartOfYear(List.Min(Fact_Sales[order_date])),
    EndDate   = Date.EndOfYear(List.Max(Fact_Sales[order_date])),
    DayCount  = Duration.Days(EndDate - StartDate) + 1,
    DateList  = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    DateTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    ChangedType = Table.TransformColumnTypes(DateTable, {{"Date", type date}}),
    AddYear       = Table.AddColumn(ChangedType, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarterNum = Table.AddColumn(AddYear, "Quarter Number", each Date.QuarterOfYear([Date]), Int64.Type),
    AddQuarter    = Table.AddColumn(AddQuarterNum, "Quarter", each "Q" & Number.ToText([Quarter Number]), type text),
    AddMonthNum   = Table.AddColumn(AddQuarter, "Month Number", each Date.Month([Date]), Int64.Type),
    AddMonthName  = Table.AddColumn(AddMonthNum, "Month Name", each Date.ToText([Date], "MMM"), type text),
    AddYearMonth  = Table.AddColumn(AddMonthName, "Year-Month", each Date.ToText([Date], "yyyy-MM"), type text),
    AddDayOfWeek  = Table.AddColumn(AddYearMonth, "Day Name", each Date.ToText([Date], "ddd"), type text)
in
    AddDayOfWeek
