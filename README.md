# RevenueLens – Enterprise Order-to-Cash & Working Capital Intelligence

## Power BI Dashboard Preview

![RevenueLens Power BI Dashboard](docs/images/RevenueLens.png)

An end-to-end Data Analytics portfolio project focused on Accounts Receivable (AR), payment reconciliation, invoice ageing, unapplied cash, dispute management, and collection effectiveness.

**Project Type:** End-to-End Data Analytics  
**Business Domain:** Finance & Revenue Operations  
**Snapshot Date:** 30 June 2026  
**Project Status:** Completed

---

## 1. Business Overview

RevenueLens simulates a Finance and Revenue Operations analytics engagement for a fictional distribution company, NorthStar Global Distribution Ltd.

The objective is to transform operational Accounts Receivable data into actionable business insights that help finance teams understand outstanding receivables, identify overdue invoices, investigate payment application exceptions, monitor disputes, and evaluate collection activity.

The project follows an end-to-end analytics workflow using Python, MySQL, Excel, and Power BI.

## 2. Business Objectives

- Analyze outstanding Accounts Receivable and overdue balances.
- Monitor invoice ageing and payment application status.
- Identify over-applied invoice exceptions.
- Analyze unapplied cash and remittance quality.
- Understand dispute trends and disputed amounts.
- Evaluate collection activity and recorded outcomes.
- Identify customer segments and regions with significant outstanding AR.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data profiling, cleaning and validation |
| Pandas | Data manipulation and transformation |
| MySQL | Relational database and SQL analysis |
| Excel | Financial analysis and PivotTables |
| Power BI | Interactive dashboard and reporting |
| DAX | Business KPIs and analytical measures |
| Git & GitHub | Version control and project delivery |

## 4. Dataset Overview

The project uses the VISTA Accounts Receivable Analytics dataset.

Source: [Vista AR Project – GitHub](https://github.com/mario-narvaez/Vista-AR-Project)

The dataset contains seven original CSV files and an additional invoice application exception audit file generated during validation.

| Dataset | Records |
|---|---:|
| Customers | 300 |
| Invoices | 30,965 |
| Payments | 19,314 |
| Payment Applications | 32,184 |
| Disputes | 1,723 |
| Collection Activity | 6,698 |
| Date Dimension | 636 |
| **Total Original Records** | **81,820** |

## 5. Project Workflow

### Phase 1 – Data Profiling and Quality Assessment

- Inspected all seven source datasets.
- Checked missing values and duplicate records.
- Validated primary and foreign keys.
- Checked date consistency and financial ranges.
- Investigated invoice-level payment application exceptions.

### Phase 2 – Data Cleaning and Validation

- Used Python and Pandas to clean the source datasets.
- Standardized date fields.
- Preserved legitimate missing values.
- Exported cleaned datasets.
- Created a separate invoice application exception audit file.
- Revalidated the cleaned datasets.

### Phase 3 – MySQL Database and SQL Analysis

- Created the `revenuelens_db` database.
- Designed relational tables and foreign-key relationships.
- Loaded 81,820 records using Python and SQLAlchemy.
- Performed financial reconciliation and business analysis using SQL.

### Phase 4 – Excel Analysis

- Imported cleaned datasets into Excel.
- Created calculated columns for applied amounts, validation status, open balances and ageing buckets.
- Built PivotTables and PivotCharts.
- Analyzed AR ageing, customer segments, regions, disputes, collection outcomes, payment methods and unapplied cash.
- Created an interactive Region slicer using the Excel Data Model.

### Phase 5 – Power BI Dashboard

- Imported the cleaned datasets into Power BI.
- Created the data model and DAX measures.
- Built an interactive, single-page executive dashboard.
- Implemented Region and Customer Segment slicers.
- Validated key financial KPIs against SQL results.

## 6. Key Business Findings

### Accounts Receivable

| KPI | Validated Result |
|---|---:|
| Total Invoices | 30,965 |
| Valid Invoices | 30,786 |
| Outstanding AR | $607.34M |
| Overdue AR | $217.17M |
| Overdue Invoices | 4,389 |
| 90+ Days Outstanding AR | $31.46M |

### Customer Segment Analysis

KEY_ACCOUNT customers account for **63.33% of outstanding AR**, representing approximately $384.62M across 35 customers.

### Regional Analysis

The Midwest region has the highest outstanding AR, representing **24.79%** of the total portfolio.

### Dispute Analysis

- Total disputes: 1,723
- Open disputes: 746
- Total disputed amount: $80.08M
- Open disputed amount: $31.30M

PRICING_VARIANCE has the highest total disputed value among the recorded dispute reasons.

### Collection Effectiveness

- Promise-to-pay rate: 30.50%
- Payment confirmation rate: 17.21%

These metrics represent recorded collection activity outcomes and should not be interpreted as proof of channel-level causation.

### Unapplied Cash

Total unapplied cash is **$13.92M**.

PO_ONLY remittance quality has the highest unapplied percentage among remittance quality categories at 0.59%.

## 7. Financial Validation and Exception Handling

The project identified 179 invoices where applied payments exceeded invoice amounts.

- Total excess applied amount: $464,743.41.
- Distinct payments involved: 178.
- Payment-level reconciliation: 19,314 payments checked.
- Payment reconciliation differences above $0.01: 0.

Over-applied invoices were treated as separate exceptions rather than silently adjusted or included in standard outstanding AR.

Unapplied cash was not deducted from individual invoice balances.

## 8. Key Analytical Decisions

- Standard outstanding AR excludes the 179 over-applied invoice exceptions.
- Invoice open balances are calculated using valid applied payments.
- The reporting snapshot is fixed at 30 June 2026.
- Due dates on the snapshot date are treated as current.
- Disputed amounts are analyzed separately and are not automatically treated as outstanding AR.
- DSO, DPO and DIO are not reported because the required supporting sales, accounts payable and inventory information is not available in the project dataset.

## 9. Project Structure

```text
RevenueLens/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── python/
│   ├── 01_data_profiling.py
│   ├── 02_data_cleaning.py
│   ├── 03_validate_cleaned_data.py
│   └── 04_load_data_to_mysql.py
│
├── sql/
│   └── 01_ar_analysis.sql
│
├── excel/
│   └── RevenueLens_Analysis.xlsx
│
├── powerbi/
│   └── RevenueLens.pbix
│
├── docs/
│   ├── BRD.md
│   ├── data_dictionary.md
│   └── business_insights.md
│
└── README.md
```

## 10. Business Value

RevenueLens demonstrates how a Data Analyst can:

- Assess financial data quality before reporting.
- Reconcile payment information and investigate exceptions.
- Translate business questions into SQL analysis.
- Build reusable financial KPIs using DAX.
- Develop interactive management dashboards.
- Communicate business findings with appropriate analytical limitations.

## 11. Project Limitations

This is a portfolio simulation based on synthetic data. Findings should not be interpreted as actual company financial performance.

The dataset does not provide all information needed for complete working-capital metrics such as DPO and DIO. Collection outcomes are descriptive and do not establish causality.

## 12. Author

**K Vasista Kumar Reddy**  
Aspiring Data Analyst

GitHub: https://github.com/KalamallaVasista

---

*RevenueLens – Turning Accounts Receivable Data into Financial Intelligence.*