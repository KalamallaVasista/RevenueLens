
# RevenueLens – Business Requirements Document (BRD)

## 1. Project Overview

**Project Name:** RevenueLens – Enterprise Order-to-Cash & Working Capital Intelligence

**Simulated Client:** NorthStar Global Distribution Ltd.

**Project Type:** Finance & Revenue Operations Analytics

**Role Simulation:** Junior Data Analyst

RevenueLens is an end-to-end data analytics project designed to analyze accounts receivable operations, payment behaviour, invoice ageing, collection effectiveness, and working capital indicators.

The project uses a publicly available synthetic Accounts Receivable dataset to simulate business analysis for a distribution company.

## 2. Business Problem

The finance team needs better visibility into customer receivables and payment operations.

Key challenges include:

- Identifying overdue and outstanding invoices.
- Monitoring customer payment behaviour.
- Understanding payment application discrepancies.
- Tracking unapplied cash.
- Monitoring customer disputes.
- Evaluating collection activities.
- Identifying customers requiring collection attention.

## 3. Project Objectives

1. Analyze invoice and payment activity.
2. Evaluate outstanding and overdue receivables.
3. Identify invoice-level payment application exceptions.
4. Analyze customer payment patterns.
5. Examine disputes and collection activities.
6. Develop actionable business insights for finance and collection teams.

## 4. Key Business Questions

- How much has been invoiced and collected?
- What is the outstanding accounts receivable balance?
- How much receivables value is overdue?
- Which customers have the highest outstanding balances?
- Which invoices have payment application exceptions?
- How much cash remains unapplied?
- Which dispute reasons occur most frequently?
- How effective are collection activities?
- How do payment patterns vary across customer segments and regions?

## 5. Key Performance Indicators (KPIs)

| KPI | Business Definition |
|---|---|
| Total Invoiced Amount | Sum of invoice amounts |
| Total Payments Received | Sum of recorded payment amounts |
| Total Applied Amount | Sum of payment amounts allocated to invoices |
| Unapplied Cash | Sum of unapplied payment amounts |
| Outstanding Receivables | Invoice amount less valid applied payments |
| Overdue Receivables | Outstanding receivables for invoices past their due date |
| Overdue Invoice Count | Number of invoices past due with an outstanding balance |
| Average Days Past Due | Average overdue days for applicable invoices |
| Disputed Amount | Sum of recorded disputed amounts |
| Payment Application Exceptions | Invoices where applied amounts exceed invoice amounts |

**Important calculation note:** Invoice-level application exceptions must be investigated before calculating final outstanding balances. Payment-level reconciliation passing does not automatically establish that every invoice allocation is valid.

DSO will only be calculated after establishing a defensible methodology and confirming that the available dataset supports the required calculation.

## 6. Dataset Scope

The project uses seven CSV datasets:

- Customers
- Invoices
- Payments
- Payment Applications
- Disputes
- Collection Activity
- Date Dimension

The dataset contains 81,820 records across seven tables.

## 7. Project Scope

### In Scope

- Data profiling and quality assessment.
- Data cleaning and transformation.
- Relational data modeling.
- SQL-based business analysis.
- Excel-based analysis.
- Power BI dashboard development.
- Business insights and recommendations.

### Out of Scope

- Predictive credit scoring.
- Automated payment collection.
- Real-time financial integrations.
- Actual company financial reporting.
- Accounts payable and inventory analysis, because the selected dataset does not provide the required data.

## 8. Expected Deliverables

1. Data profiling and validation report.
2. Cleaned and structured datasets.
3. Relational SQL database and analytical queries.
4. Excel analysis.
5. Power BI dashboard.
6. Business insights and recommendations.
7. Project documentation and GitHub repository.

## 9. Assumptions and Limitations

- The dataset is synthetic and used for portfolio simulation.
- It does not represent actual financial records of NorthStar Global Distribution Ltd.
- Missing values will be interpreted according to their business meaning rather than automatically replaced.
- Invoice-level over-application exceptions will be investigated and reported without arbitrary corrections.
- Business recommendations will be based only on validated findings.
- No financial savings or operational improvements will be claimed without supporting evidence.

## 10. Success Criteria

The project will be considered complete when:

- All seven datasets are profiled and validated.
- Data quality issues are documented and handled transparently.
- SQL analysis answers the defined business questions.
- Excel analysis presents relevant financial metrics.
- Power BI provides an interactive view of receivables and collection performance.
- Final insights are supported by validated data.
