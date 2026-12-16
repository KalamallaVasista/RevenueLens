
# RevenueLens – Business Insights & Data Quality Findings

## 1. Project Overview

RevenueLens is an Enterprise Order-to-Cash and Working Capital Analytics project.

The project simulates the work of a Finance and Revenue Operations Data Analyst for a fictional distribution company.

The objective is to analyze accounts receivable operations, payment behavior, invoice ageing, collection effectiveness, and financial exceptions.

The project uses the VISTA Accounts Receivable Analytics Dataset.

**Dataset source:** https://github.com/mario-narvaez/Vista-AR-Project

The dataset is used as a starting point for an independent analytics implementation. The data is not presented as actual company financial data.

---

## 2. Dataset Overview

The source dataset contains seven CSV files.

| Dataset | Records | Columns |
|---|---:|---:|
| customers | 300 | 8 |
| invoices | 30,965 | 7 |
| payments | 19,314 | 8 |
| payment_applications | 32,184 | 5 |
| disputes | 1,723 | 8 |
| collection_activity | 6,698 | 8 |
| dim_date | 636 | 11 |
| **Total** | **81,820** | **55** |

---

## 3. Data Profiling Findings

### 3.1 Missing Values

The following fields contain missing values:

| Dataset | Column | Missing Records | Missing % |
|---|---|---:|---:|
| collection_activity | promise_to_pay_date | 4,655 | 69.5% |
| disputes | resolved_date | 746 | 43.3% |
| invoices | po_number | 11,830 | 38.2% |

All other columns were reported with zero missing values during initial profiling.

These missing values require business-context investigation.

Possible interpretations:

- promise_to_pay_date: A payment promise may not have been recorded for every collection activity.
- resolved_date: Some disputes may remain unresolved.
- po_number: A purchase order number may not be applicable or recorded for every invoice.

These are potential explanations, not confirmed conclusions.

### 3.2 Duplicate Records

No duplicate full rows were identified in any of the seven datasets.

### 3.3 Primary Key Validation

The following primary key checks returned zero duplicate values and zero null values:

| Dataset | Primary Key |
|---|---|
| customers | customer_id |
| invoices | invoice_id |
| payments | payment_id |
| payment_applications | application_id |
| disputes | dispute_id |
| collection_activity | activity_id |
| dim_date | date_key |

### 3.4 Foreign Key Validation

All eight tested relationships returned zero orphan records.

| Child Dataset | Child Column | Parent Dataset | Parent Column |
|---|---|---|---|
| invoices | customer_id | customers | customer_id |
| payments | customer_id | customers | customer_id |
| payment_applications | payment_id | payments | payment_id |
| payment_applications | invoice_id | invoices | invoice_id |
| disputes | invoice_id | invoices | invoice_id |
| disputes | customer_id | customers | customer_id |
| collection_activity | invoice_id | invoices | invoice_id |
| collection_activity | customer_id | customers | customer_id |

---

## 4. Financial Consistency Findings

### 4.1 Payment Reconciliation

Payment-level reconciliation was performed by comparing:

Total Applied Amount = Payment Amount - Unapplied Amount

Results:

- Payments checked: 19,314
- Payments with differences above $0.01: 0

**Finding:** All payment records passed the tested payment-level reconciliation rule.

### 4.2 Invoice Application Exceptions

Invoice-level applied amounts were compared with their original invoice amounts.

Results:

- Invoices checked: 30,965
- Invoices with applied amounts exceeding invoice amounts: 179
- Distinct payments linked to these invoices: 178
- Total excess applied amount: $464,743.41

**Finding:** Invoice-level over-application exceptions exist even though payment-level reconciliation passed.

These exceptions require further investigation before calculating reliable invoice-level outstanding balances.

No original financial values have been modified.

### 4.3 Customer Consistency

The following customer relationships were checked:

- Payment customer against invoice customer.
- Dispute customer against invoice customer.
- Collection activity customer against invoice customer.

All tested customer mismatches returned zero.

---

## 5. Date Validation Findings

All ten tested date columns returned zero invalid date values.

Chronological checks:

| Validation | Exceptions |
|---|---:|
| Due date before invoice date | 0 |
| Application before payment date | 0 |
| Dispute before invoice date | 0 |
| Resolution before dispute date | 0 |
| Collection activity before invoice date | 0 |
| Promise date before activity date | 0 |

**Finding:** No exceptions were identified in the tested date sequences.

---

## 6. Financial Range Validation

| Validation | Exceptions |
|---|---:|
| Zero or negative invoice amounts | 0 |
| Zero or negative payment amounts | 0 |
| Negative unapplied amounts | 0 |
| Zero or negative applied amounts | 0 |
| Negative customer credit limits | 0 |
| Zero customer credit limits | 0 |
| Missing invoice currencies | 0 |

All 30,965 invoices use USD.

**Finding:** No exceptions were identified in the tested financial range and currency checks.

---

## 7. Business Implications

The initial validation provides a useful foundation for Accounts Receivable analytics.

Areas to investigate in subsequent analysis include:

1. Invoice ageing and overdue receivables.
2. Customer payment behavior.
3. Payment application exceptions.
4. Dispute volumes and resolution patterns.
5. Collection activity and promise-to-pay tracking.
6. Days Sales Outstanding (DSO), using a clearly documented methodology.

The 179 over-applied invoice records require special attention because blindly subtracting all applied amounts from invoice amounts could produce misleading outstanding receivable balances.

---

## 8. Current Data Quality Assessment

| Area | Result |
|---|---|
| Dataset profiling | Completed |
| Missing-value identification | Completed |
| Duplicate validation | Passed |
| Primary key validation | Passed |
| Foreign key validation | Passed |
| Payment reconciliation | Passed |
| Customer consistency | Passed |
| Date validation | Passed |
| Financial range validation | Passed |
| Invoice over-application investigation | Further investigation required |

---

## 9. Limitations and Assumptions

- The dataset is used for a portfolio simulation and does not represent verified financial records of an actual company.
- Missing values are not automatically treated as errors.
- Payment-level reconciliation does not guarantee correct invoice-level allocations.
- Invoice over-application exceptions have not yet been corrected.
- No business savings, revenue improvements, or collection improvements have been claimed.
- Outstanding receivables and DSO calculations will require documented financial definitions and validated inputs.

---

## 10. Next Steps

1. Complete the data dictionary.
2. Finalize data-quality documentation.
3. Investigate unresolved financial exceptions.
4. Create a separate data-cleaning and transformation script.
5. Preserve original source files.
6. Prepare validated datasets for SQL analysis and Power BI reporting.
