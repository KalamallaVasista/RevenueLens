
-- =========================================================
-- REVENUELENS
-- Enterprise Order-to-Cash & Working Capital Intelligence
-- SQL Business Analysis
-- Analysis Snapshot Date: 2026-06-30
-- =========================================================

USE revenuelens_db;

-- ---------------------------------------------------------
-- QUERY 1: INVOICE PORTFOLIO OVERVIEW
-- Purpose: Understand the overall invoice portfolio.
-- ---------------------------------------------------------

SELECT
    COUNT(*) AS total_invoices,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(SUM(invoice_amount), 2) AS total_invoiced_value,
    MIN(invoice_date) AS first_invoice_date,
    MAX(invoice_date) AS latest_invoice_date
FROM invoices;


-- ---------------------------------------------------------
-- QUERY 2: PAYMENT PORTFOLIO OVERVIEW
-- Purpose: Understand total cash received.
-- ---------------------------------------------------------

SELECT
    COUNT(*) AS total_payments,
    COUNT(DISTINCT customer_id) AS customers_who_paid,
    ROUND(SUM(payment_amount), 2) AS total_cash_received,
    ROUND(SUM(unapplied_amount), 2) AS total_unapplied_cash,
    MIN(payment_date) AS first_payment_date,
    MAX(payment_date) AS latest_payment_date
FROM payments
WHERE payment_date <= '2026-06-30';


-- ---------------------------------------------------------
-- QUERY 3: INVOICE PAYMENT APPLICATION OVERVIEW
-- Purpose: Understand how payments are allocated to invoices.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        i.invoice_id,
        i.invoice_amount,
        COALESCE(SUM(pa.applied_amount), 0) AS total_applied
    FROM invoices i
    LEFT JOIN payment_applications pa
        ON i.invoice_id = pa.invoice_id
        AND pa.applied_date <= '2026-06-30'
    WHERE i.invoice_date <= '2026-06-30'
    GROUP BY
        i.invoice_id,
        i.invoice_amount
)

SELECT
    COUNT(*) AS total_invoices,

    SUM(
        CASE
            WHEN total_applied > 0 THEN 1
            ELSE 0
        END
    ) AS invoices_with_applications,

    SUM(
        CASE
            WHEN total_applied = 0 THEN 1
            ELSE 0
        END
    ) AS invoices_without_applications,

    ROUND(SUM(total_applied), 2) AS total_applied_value,

    SUM(
        CASE
            WHEN total_applied > invoice_amount + 0.01 THEN 1
            ELSE 0
        END
    ) AS over_applied_invoices

FROM invoice_applications;


-- ---------------------------------------------------------
-- QUERY 4: OUTSTANDING ACCOUNTS RECEIVABLE
-- Snapshot Date: 2026-06-30
-- Purpose: Calculate reliable invoice-level open balances.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        i.invoice_id,
        i.invoice_amount,
        COALESCE(SUM(pa.applied_amount), 0) AS total_applied
    FROM invoices i
    LEFT JOIN payment_applications pa
        ON i.invoice_id = pa.invoice_id
        AND pa.applied_date <= '2026-06-30'
    WHERE i.invoice_date <= '2026-06-30'
    GROUP BY
        i.invoice_id,
        i.invoice_amount
),

valid_invoices AS (
    SELECT
        invoice_id,
        invoice_amount,
        total_applied,
        GREATEST(invoice_amount - total_applied, 0) AS open_balance
    FROM invoice_applications
    WHERE total_applied <= invoice_amount + 0.01
)

SELECT
    COUNT(*) AS valid_invoice_count,

    ROUND(SUM(invoice_amount), 2) AS valid_invoice_value,

    ROUND(SUM(total_applied), 2) AS applied_payment_value,

    ROUND(SUM(open_balance), 2) AS outstanding_ar,

    SUM(
        CASE
            WHEN open_balance <= 0.01 THEN 1
            ELSE 0
        END
    ) AS fully_settled_invoices,

    SUM(
        CASE
            WHEN total_applied > 0
             AND open_balance > 0.01 THEN 1
            ELSE 0
        END
    ) AS partially_paid_invoices,

    SUM(
        CASE
            WHEN total_applied = 0 THEN 1
            ELSE 0
        END
    ) AS unpaid_invoices

FROM valid_invoices;



-- ---------------------------------------------------------
-- QUERY 5: OVERDUE ACCOUNTS RECEIVABLE
-- Snapshot Date: 2026-06-30
-- Purpose: Identify overdue and not-yet-due receivables.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        i.invoice_id,
        i.invoice_amount,
        i.due_date,
        COALESCE(SUM(pa.applied_amount), 0) AS total_applied
    FROM invoices i
    LEFT JOIN payment_applications pa
        ON i.invoice_id = pa.invoice_id
        AND pa.applied_date <= '2026-06-30'
    WHERE i.invoice_date <= '2026-06-30'
    GROUP BY
        i.invoice_id,
        i.invoice_amount,
        i.due_date
),

valid_invoices AS (
    SELECT
        invoice_id,
        due_date,
        GREATEST(invoice_amount - total_applied, 0) AS open_balance
    FROM invoice_applications
    WHERE total_applied <= invoice_amount + 0.01
)

SELECT
    CASE
        WHEN due_date < '2026-06-30' THEN 'Overdue'
        ELSE 'Not Yet Due'
    END AS invoice_status,

    COUNT(*) AS invoice_count,

    ROUND(SUM(open_balance), 2) AS outstanding_amount

FROM valid_invoices
WHERE open_balance > 0.01
GROUP BY
    CASE
        WHEN due_date < '2026-06-30' THEN 'Overdue'
        ELSE 'Not Yet Due'
    END;



-- ---------------------------------------------------------
-- QUERY 6: ACCOUNTS RECEIVABLE AGEING ANALYSIS
-- Snapshot Date: 2026-06-30
-- Purpose: Classify outstanding invoices by days past due.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        i.invoice_id,
        i.invoice_amount,
        i.due_date,
        COALESCE(SUM(pa.applied_amount), 0) AS total_applied
    FROM invoices i
    LEFT JOIN payment_applications pa
        ON i.invoice_id = pa.invoice_id
        AND pa.applied_date <= '2026-06-30'
    WHERE i.invoice_date <= '2026-06-30'
    GROUP BY
        i.invoice_id,
        i.invoice_amount,
        i.due_date
),

valid_invoices AS (
    SELECT
        invoice_id,
        due_date,
        GREATEST(invoice_amount - total_applied, 0) AS open_balance
    FROM invoice_applications
    WHERE total_applied <= invoice_amount + 0.01
),

aged_invoices AS (
    SELECT
        invoice_id,
        open_balance,
        CASE
            WHEN due_date >= '2026-06-30' THEN 'Current'
            WHEN DATEDIFF('2026-06-30', due_date) BETWEEN 1 AND 30
                THEN '1-30 Days'
            WHEN DATEDIFF('2026-06-30', due_date) BETWEEN 31 AND 60
                THEN '31-60 Days'
            WHEN DATEDIFF('2026-06-30', due_date) BETWEEN 61 AND 90
                THEN '61-90 Days'
            ELSE '90+ Days'
        END AS ageing_bucket
    FROM valid_invoices
    WHERE open_balance > 0.01
)

SELECT
    ageing_bucket,
    COUNT(*) AS invoice_count,
    ROUND(SUM(open_balance), 2) AS outstanding_amount
FROM aged_invoices
GROUP BY ageing_bucket
ORDER BY
    CASE ageing_bucket
        WHEN 'Current' THEN 1
        WHEN '1-30 Days' THEN 2
        WHEN '31-60 Days' THEN 3
        WHEN '61-90 Days' THEN 4
        WHEN '90+ Days' THEN 5
    END;



-- ---------------------------------------------------------
-- QUERY 7: TOP 10 CUSTOMERS BY OUTSTANDING AR
-- Snapshot Date: 2026-06-30
-- Purpose: Identify customers with the highest open balances.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        i.invoice_id,
        i.customer_id,
        i.invoice_amount,
        COALESCE(SUM(pa.applied_amount), 0) AS total_applied
    FROM invoices i
    LEFT JOIN payment_applications pa
        ON i.invoice_id = pa.invoice_id
        AND pa.applied_date <= '2026-06-30'
    WHERE i.invoice_date <= '2026-06-30'
    GROUP BY
        i.invoice_id,
        i.customer_id,
        i.invoice_amount
),

valid_invoices AS (
    SELECT
        invoice_id,
        customer_id,
        GREATEST(invoice_amount - total_applied, 0) AS open_balance
    FROM invoice_applications
    WHERE total_applied <= invoice_amount + 0.01
)

SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    c.region,
    COUNT(v.invoice_id) AS outstanding_invoice_count,
    ROUND(SUM(v.open_balance), 2) AS outstanding_ar

FROM valid_invoices v
INNER JOIN customers c
    ON v.customer_id = c.customer_id

WHERE v.open_balance > 0.01

GROUP BY
    c.customer_id,
    c.customer_name,
    c.segment,
    c.region

ORDER BY outstanding_ar DESC

LIMIT 10;



-- ---------------------------------------------------------
-- QUERY 8: OUTSTANDING AR BY CUSTOMER SEGMENT
-- Snapshot Date: 2026-06-30
-- Purpose: Identify which customer segment carries the
-- highest outstanding receivables.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        i.invoice_id,
        i.customer_id,
        i.invoice_amount,
        COALESCE(SUM(pa.applied_amount), 0) AS total_applied
    FROM invoices i
    LEFT JOIN payment_applications pa
        ON i.invoice_id = pa.invoice_id
        AND pa.applied_date <= '2026-06-30'
    WHERE i.invoice_date <= '2026-06-30'
    GROUP BY
        i.invoice_id,
        i.customer_id,
        i.invoice_amount
),

valid_invoices AS (
    SELECT
        invoice_id,
        customer_id,
        GREATEST(invoice_amount - total_applied, 0) AS open_balance
    FROM invoice_applications
    WHERE total_applied <= invoice_amount + 0.01
),

customer_ar AS (
    SELECT
        c.customer_id,
        c.segment,
        v.invoice_id,
        v.open_balance
    FROM valid_invoices v
    INNER JOIN customers c
        ON v.customer_id = c.customer_id
    WHERE v.open_balance > 0.01
)

SELECT
    segment,
    COUNT(DISTINCT customer_id) AS customer_count,
    COUNT(invoice_id) AS outstanding_invoice_count,
    ROUND(SUM(open_balance), 2) AS outstanding_ar,
    ROUND(
        SUM(open_balance) * 100 /
        SUM(SUM(open_balance)) OVER (),
        2
    ) AS ar_percentage

FROM customer_ar
GROUP BY segment
ORDER BY outstanding_ar DESC;



-- ---------------------------------------------------------
-- QUERY 9: OUTSTANDING AR BY REGION
-- Snapshot Date: 2026-06-30
-- Purpose: Identify geographical concentration of AR.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        i.invoice_id,
        i.customer_id,
        i.invoice_amount,
        COALESCE(SUM(pa.applied_amount), 0) AS total_applied
    FROM invoices i
    LEFT JOIN payment_applications pa
        ON i.invoice_id = pa.invoice_id
        AND pa.applied_date <= '2026-06-30'
    WHERE i.invoice_date <= '2026-06-30'
    GROUP BY
        i.invoice_id,
        i.customer_id,
        i.invoice_amount
),

valid_invoices AS (
    SELECT
        invoice_id,
        customer_id,
        GREATEST(invoice_amount - total_applied, 0) AS open_balance
    FROM invoice_applications
    WHERE total_applied <= invoice_amount + 0.01
)

SELECT
    c.region,
    COUNT(DISTINCT c.customer_id) AS customer_count,
    COUNT(v.invoice_id) AS outstanding_invoice_count,
    ROUND(SUM(v.open_balance), 2) AS outstanding_ar,
    ROUND(
        SUM(v.open_balance) * 100 /
        SUM(SUM(v.open_balance)) OVER (),
        2
    ) AS ar_percentage

FROM valid_invoices v
INNER JOIN customers c
    ON v.customer_id = c.customer_id

WHERE v.open_balance > 0.01

GROUP BY c.region
ORDER BY outstanding_ar DESC;


-- ---------------------------------------------------------
-- QUERY 10: DISPUTE ANALYSIS BY STATUS
-- Snapshot Date: 2026-06-30
-- Purpose: Understand disputed receivables.
-- ---------------------------------------------------------

SELECT
    status,
    COUNT(*) AS dispute_count,
    COUNT(DISTINCT customer_id) AS affected_customers,
    ROUND(SUM(amount_disputed), 2) AS total_disputed_amount,
    ROUND(AVG(amount_disputed), 2) AS average_disputed_amount

FROM disputes

WHERE dispute_date <= '2026-06-30'

GROUP BY status
ORDER BY total_disputed_amount DESC;




-- ---------------------------------------------------------
-- QUERY 11: DISPUTE ANALYSIS BY REASON
-- Snapshot Date: 2026-06-30
-- Purpose: Identify the most common dispute reasons.
-- ---------------------------------------------------------

SELECT
    reason_code,

    COUNT(*) AS total_disputes,

    SUM(
        CASE
            WHEN status = 'OPEN' THEN 1
            ELSE 0
        END
    ) AS open_disputes,

    SUM(
        CASE
            WHEN status = 'RESOLVED' THEN 1
            ELSE 0
        END
    ) AS resolved_disputes,

    ROUND(SUM(amount_disputed), 2) AS total_disputed_amount,

    ROUND(
        SUM(
            CASE
                WHEN status = 'OPEN' THEN amount_disputed
                ELSE 0
            END
        ), 2
    ) AS open_disputed_amount

FROM disputes

WHERE dispute_date <= '2026-06-30'

GROUP BY reason_code

ORDER BY total_disputed_amount DESC;


SELECT
    reason_code,
    COUNT(*) AS dispute_count
FROM disputes
WHERE dispute_date <= '2026-06-30'
GROUP BY reason_code
ORDER BY reason_code;



-- ---------------------------------------------------------
-- QUERY 12: COLLECTION EFFECTIVENESS BY ACTIVITY TYPE
-- Snapshot Date: 2026-06-30
-- Purpose: Analyze collection activity outcomes.
-- ---------------------------------------------------------

SELECT
    activity_type,

    COUNT(*) AS total_activities,

    COUNT(DISTINCT invoice_id) AS invoices_contacted,

    SUM(
        CASE
            WHEN outcome = 'PROMISE_TO_PAY' THEN 1
            ELSE 0
        END
    ) AS promises_to_pay,

    SUM(
        CASE
            WHEN outcome = 'PAYMENT_CONFIRMED' THEN 1
            ELSE 0
        END
    ) AS payment_confirmed,

    SUM(
        CASE
            WHEN outcome = 'NO_ANSWER' THEN 1
            ELSE 0
        END
    ) AS no_answer,

    SUM(
        CASE
            WHEN outcome = 'DISPUTE_RAISED' THEN 1
            ELSE 0
        END
    ) AS disputes_raised

FROM collection_activity

WHERE activity_date <= '2026-06-30'

GROUP BY activity_type

ORDER BY total_activities DESC;



-- ---------------------------------------------------------
-- QUERY 13: COLLECTION OUTCOME RATES
-- Snapshot Date: 2026-06-30
-- Purpose: Compare recorded collection outcomes by channel.
-- ---------------------------------------------------------

SELECT
    activity_type,

    COUNT(*) AS total_activities,

    ROUND(
        SUM(CASE WHEN outcome = 'PROMISE_TO_PAY'
            THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS promise_to_pay_rate,

    ROUND(
        SUM(CASE WHEN outcome = 'PAYMENT_CONFIRMED'
            THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS payment_confirmed_rate,

    ROUND(
        SUM(CASE WHEN outcome = 'NO_ANSWER'
            THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS no_answer_rate,

    ROUND(
        SUM(CASE WHEN outcome = 'DISPUTE_RAISED'
            THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS dispute_raised_rate

FROM collection_activity

WHERE activity_date <= '2026-06-30'

GROUP BY activity_type

ORDER BY payment_confirmed_rate DESC;


-- ---------------------------------------------------------
-- QUERY 14: UNAPPLIED CASH ANALYSIS
-- Snapshot Date: 2026-06-30
-- Purpose: Analyze unapplied cash by remittance quality.
-- ---------------------------------------------------------

SELECT
    remittance_quality,
    COUNT(*) AS payment_count,
    ROUND(SUM(payment_amount), 2) AS total_cash_received,
    ROUND(SUM(unapplied_amount), 2) AS total_unapplied_cash,
    ROUND(
        SUM(unapplied_amount) * 100.0 /
        NULLIF(SUM(payment_amount), 0),
        2
    ) AS unapplied_cash_percentage
FROM payments
WHERE payment_date <= '2026-06-30'
GROUP BY remittance_quality
ORDER BY total_unapplied_cash DESC;


-- ---------------------------------------------------------
-- QUERY 15: PAYMENT METHOD ANALYSIS
-- Snapshot Date: 2026-06-30
-- Purpose: Analyze cash received and unapplied cash by method.
-- ---------------------------------------------------------

SELECT
    payment_method,
    COUNT(*) AS payment_count,
    COUNT(DISTINCT customer_id) AS customers_using_method,
    ROUND(SUM(payment_amount), 2) AS total_cash_received,
    ROUND(SUM(unapplied_amount), 2) AS total_unapplied_cash,
    ROUND(
        SUM(unapplied_amount) * 100.0 /
        NULLIF(SUM(payment_amount), 0),
        2
    ) AS unapplied_cash_percentage
FROM payments
WHERE payment_date <= '2026-06-30'
GROUP BY payment_method
ORDER BY total_cash_received DESC;


-- ---------------------------------------------------------
-- QUERY 16: COLLECTION ANALYST PERFORMANCE
-- Snapshot Date: 2026-06-30
-- Purpose: Compare collection activity and recorded outcomes.
-- ---------------------------------------------------------

SELECT
    analyst,
    COUNT(*) AS total_activities,
    COUNT(DISTINCT invoice_id) AS invoices_contacted,
    SUM(CASE WHEN outcome = 'PROMISE_TO_PAY'
        THEN 1 ELSE 0 END) AS promises_to_pay,
    SUM(CASE WHEN outcome = 'PAYMENT_CONFIRMED'
        THEN 1 ELSE 0 END) AS payments_confirmed,
    SUM(CASE WHEN outcome = 'NO_ANSWER'
        THEN 1 ELSE 0 END) AS no_answer,
    SUM(CASE WHEN outcome = 'DISPUTE_RAISED'
        THEN 1 ELSE 0 END) AS disputes_raised
FROM collection_activity
WHERE activity_date <= '2026-06-30'
GROUP BY analyst
ORDER BY total_activities DESC;


-- ---------------------------------------------------------
-- QUERY 17: FINAL AR EXCEPTION SUMMARY
-- Snapshot Date: 2026-06-30
-- Purpose: Consolidate key AR balances and exceptions.
-- ---------------------------------------------------------

WITH invoice_applications AS (
    SELECT
        invoice_id,
        SUM(applied_amount) AS total_applied
    FROM payment_applications
    WHERE applied_date <= '2026-06-30'
    GROUP BY invoice_id
),
invoice_balances AS (
    SELECT
        i.invoice_id,
        i.invoice_amount,
        COALESCE(ia.total_applied, 0) AS total_applied,
        CASE
            WHEN COALESCE(ia.total_applied, 0) > i.invoice_amount + 0.01
                THEN 'OVER_APPLIED'
            ELSE 'VALID'
        END AS validation_status
    FROM invoices i
    LEFT JOIN invoice_applications ia
        ON i.invoice_id = ia.invoice_id
    WHERE i.invoice_date <= '2026-06-30'
),
summary AS (
    SELECT
        COUNT(*) AS total_invoices,
        SUM(CASE WHEN validation_status = 'VALID'
            THEN 1 ELSE 0 END) AS valid_invoices,
        SUM(CASE WHEN validation_status = 'OVER_APPLIED'
            THEN 1 ELSE 0 END) AS over_applied_invoices,
        SUM(CASE WHEN validation_status = 'VALID'
            THEN GREATEST(invoice_amount - total_applied, 0)
            ELSE 0 END) AS outstanding_ar,
        SUM(CASE WHEN validation_status = 'OVER_APPLIED'
            THEN total_applied - invoice_amount
            ELSE 0 END) AS excess_applied_amount
    FROM invoice_balances
)
SELECT
    total_invoices,
    valid_invoices,
    over_applied_invoices,
    ROUND(outstanding_ar, 2) AS outstanding_ar,
    ROUND(excess_applied_amount, 2) AS excess_applied_amount
FROM summary;