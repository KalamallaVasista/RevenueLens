
# RevenueLens – Data Dictionary

## 1. Project Information

**Project:** RevenueLens – Enterprise Order-to-Cash & Working Capital Analytics

**Dataset:** VISTA Accounts Receivable Analytics Dataset

**Source:** https://github.com/mario-narvaez/Vista-AR-Project

This document describes the seven source datasets, their columns, business meanings, and relationships.

The data types below describe the expected business meaning of each field. Actual source-file storage types may differ, particularly for dates, which are initially loaded as strings.

---

# 2. Dataset: Customers

**Table Name:** customers

**Records:** 300

**Columns:** 8

| Column | Business Description | Expected Data Type | Key |
|---|---|---|---|
| customer_id | Unique identifier for each customer | String | Primary Key |
| customer_name | Customer or organization name | String | |
| segment | Customer business segment | String | |
| region | Geographic region associated with the customer | String | |
| payment_terms_days | Number of days allowed for payment | Integer | |
| credit_limit | Maximum credit amount assigned to the customer | Decimal | |
| onboard_date | Date the customer was onboarded | Date | |
| assigned_analyst | Analyst responsible for the customer account | String | |

**Business Purpose:**

Supports customer-level analysis, credit exposure, regional performance, segmentation, and payment behavior.

---

# 3. Dataset: Invoices

**Table Name:** invoices

**Records:** 30,965

**Columns:** 7

| Column | Business Description | Expected Data Type | Key |
|---|---|---|---|
| invoice_id | Unique identifier for each invoice | String | Primary Key |
| customer_id | Customer associated with the invoice | String | Foreign Key |
| invoice_date | Date the invoice was issued | Date | |
| due_date | Contractual payment due date | Date | |
| invoice_amount | Original invoice amount | Decimal | |
| po_number | Purchase order reference, when available | String | |
| currency | Currency code associated with the invoice | String | |

**Business Purpose:**

Supports invoice tracking, receivables analysis, overdue calculations, invoice ageing, and customer-level billing analysis.

---

# 4. Dataset: Payments

**Table Name:** payments

**Records:** 19,314

**Columns:** 8

| Column | Business Description | Expected Data Type | Key |
|---|---|---|---|
| payment_id | Unique identifier for each payment | String | Primary Key |
| customer_id | Customer associated with the payment | String | Foreign Key |
| payment_date | Date the payment was recorded | Date | |
| payment_amount | Total recorded payment amount | Decimal | |
| payment_method | Method used to make the payment | String | |
| remittance_reference | Reference supplied with payment remittance | String | |
| remittance_quality | Classification of remittance information quality | String | |
| unapplied_amount | Payment amount not allocated to invoices | Decimal | |

**Business Purpose:**

Supports payment trend analysis, payment method analysis, remittance quality analysis, and unapplied cash monitoring.

---

# 5. Dataset: Payment Applications

**Table Name:** payment_applications

**Records:** 32,184

**Columns:** 5

| Column | Business Description | Expected Data Type | Key |
|---|---|---|---|
| application_id | Unique identifier for each payment application record | String | Primary Key |
| payment_id | Payment associated with the application | String | Foreign Key |
| invoice_id | Invoice receiving the payment application | String | Foreign Key |
| applied_amount | Amount allocated from a payment to an invoice | Decimal | |
| applied_date | Date the payment application was recorded | Date | |

**Business Purpose:**

Connects payments to invoices and supports payment allocation, invoice settlement, and reconciliation analysis.

**Important Data Quality Note:**

Initial validation identified 179 invoices where total applied amounts exceed original invoice amounts.

These exceptions must be investigated before calculating reliable invoice-level outstanding balances.

---

# 6. Dataset: Disputes

**Table Name:** disputes

**Records:** 1,723

**Columns:** 8

| Column | Business Description | Expected Data Type | Key |
|---|---|---|---|
| dispute_id | Unique identifier for each dispute | String | Primary Key |
| invoice_id | Invoice associated with the dispute | String | Foreign Key |
| customer_id | Customer associated with the dispute | String | Foreign Key |
| dispute_date | Date the dispute was recorded | Date | |
| reason_code | Classification of the dispute reason | String | |
| amount_disputed | Amount associated with the dispute | Decimal | |
| resolved_date | Date the dispute was resolved, when available | Date | |
| status | Current recorded dispute status | String | |

**Business Purpose:**

Supports dispute volume analysis, disputed amount tracking, resolution analysis, and identification of common dispute reasons.

---

# 7. Dataset: Collection Activity

**Table Name:** collection_activity

**Records:** 6,698

**Columns:** 8

| Column | Business Description | Expected Data Type | Key |
|---|---|---|---|
| activity_id | Unique identifier for each collection activity | String | Primary Key |
| invoice_id | Invoice associated with the collection activity | String | Foreign Key |
| customer_id | Customer associated with the collection activity | String | Foreign Key |
| activity_date | Date the collection activity occurred | Date | |
| activity_type | Type of collection action performed | String | |
| analyst | Analyst who performed the collection activity | String | |
| outcome | Recorded result of the collection activity | String | |
| promise_to_pay_date | Expected payment date promised by the customer, when available | Date | |

**Business Purpose:**

Supports collection effectiveness analysis, analyst activity monitoring, promise-to-pay tracking, and collection outcome analysis.

---

# 8. Dataset: Date Dimension

**Table Name:** dim_date

**Records:** 636

**Columns:** 11

| Column | Business Description | Expected Data Type | Key |
|---|---|---|---|
| date_key | Unique calendar date identifier | Date | Primary Key |
| year | Calendar year | Integer | |
| quarter | Calendar quarter | String or Integer | |
| month_num | Numeric month identifier | Integer | |
| month_name | Calendar month name | String | |
| year_month | Year and month combination | String | |
| day_of_month | Day number within the month | Integer | |
| day_name | Name of the weekday | String | |
| is_weekend | Indicates whether the date falls on a weekend | Boolean | |
| is_month_end | Indicates whether the date is the final day of a month | Boolean | |
| is_quarter_end | Indicates whether the date is the final day of a quarter | Boolean | |

**Business Purpose:**

Supports time-based analysis, monthly and quarterly reporting, date filtering, and trend analysis.

---

# 9. Table Relationships

The following relationships were validated against the source data.

| Child Table | Child Column | Parent Table | Parent Column |
|---|---|---|---|
| invoices | customer_id | customers | customer_id |
| payments | customer_id | customers | customer_id |
| payment_applications | payment_id | payments | payment_id |
| payment_applications | invoice_id | invoices | invoice_id |
| disputes | invoice_id | invoices | invoice_id |
| disputes | customer_id | customers | customer_id |
| collection_activity | invoice_id | invoices | invoice_id |
| collection_activity | customer_id | customers | customer_id |

All eight tested relationships returned zero orphan records.

---

# 10. Data Quality Notes

## Missing Values

| Table | Column | Missing Records |
|---|---|---:|
| collection_activity | promise_to_pay_date | 4,655 |
| disputes | resolved_date | 746 |
| invoices | po_number | 11,830 |

These missing values require business-context interpretation before any treatment is applied.

## Financial Exceptions

- 179 invoices have total applied amounts exceeding invoice amounts.
- The total excess applied amount is $464,743.41.
- These invoices are linked to 178 distinct payments.
- Payment-level reconciliation returned zero differences above $0.01.

## Validation Status

- Primary key checks: Passed.
- Foreign key checks: Passed.
- Duplicate row checks: Passed.
- Date validation: Passed.
- Financial range checks: Passed.
- Customer consistency checks: Passed.
- Invoice over-application: Investigation required.

---

# 11. Data Modeling Considerations

The datasets can support a relational analytical model.

Potential analytical dimensions:

- Customers
- Invoices
- Date

Potential transactional datasets:

- Payments
- Payment Applications
- Disputes
- Collection Activity

The final SQL and Power BI relationships will be designed after the cleaning and transformation stage.

The payment application table is particularly important because it connects payments with invoices and supports reconciliation.

---

# 12. Important Definitions and Limitations

1. Invoice amount represents the original invoice value.
2. Applied amount represents the payment amount allocated to an invoice.
3. Unapplied amount represents payment value not allocated to invoices.
4. Payment-level reconciliation does not guarantee correct invoice-level allocation.
5. Missing values are not automatically considered data errors.
6. The dataset is used for an independent portfolio simulation, not as verified financial information from a real company.
7. Final outstanding receivables and DSO calculations must use clearly documented definitions and validated data.
