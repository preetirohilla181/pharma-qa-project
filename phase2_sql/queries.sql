-- ============================================================
-- Pharma Batch Quality & Deviation Analysis
-- Phase 2: Analytical SQL queries
-- Run these in MySQL Workbench (or any MySQL client) after
-- loading the data with load_data.py
-- ============================================================

USE pharma_qa;


-- ── Q1: Overall batch pass/fail/review rate ──────────────────
-- How many batches were approved, rejected, or under review?

SELECT
    batch_status,
    COUNT(*)                                        AS batch_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1) AS pct
FROM batches
GROUP BY batch_status
ORDER BY batch_count DESC;


-- ── Q2: Batch approval rate by product ──────────────────────
-- Which products have the highest rejection / OOS rate?

SELECT
    product_code,
    product_name,
    COUNT(*)                                                    AS total_batches,
    SUM(batch_status = 'Approved')                              AS approved,
    SUM(batch_status = 'Rejected')                              AS rejected,
    SUM(batch_status = 'Under Review')                          AS under_review,
    ROUND(SUM(batch_status = 'Approved') * 100.0 / COUNT(*), 1) AS approval_rate_pct
FROM batches
GROUP BY product_code, product_name
ORDER BY approval_rate_pct;


-- ── Q3: Batch approval rate by manufacturing site ────────────
-- Are certain sites producing more failures?

SELECT
    manufacturing_site,
    COUNT(*)                                                    AS total_batches,
    SUM(batch_status = 'Approved')                              AS approved,
    SUM(batch_status = 'Rejected')                              AS rejected,
    ROUND(SUM(batch_status = 'Approved') * 100.0 / COUNT(*), 1) AS approval_rate_pct,
    ROUND(AVG(yield_pct), 2)                                    AS avg_yield_pct
FROM batches
GROUP BY manufacturing_site
ORDER BY approval_rate_pct;


-- ── Q4: Monthly batch volume and yield trend ─────────────────
-- Track production volume and average yield over time.

SELECT
    DATE_FORMAT(manufacturing_date, '%Y-%m')        AS month,
    COUNT(*)                                        AS batches_produced,
    ROUND(AVG(yield_pct), 2)                        AS avg_yield_pct,
    ROUND(MIN(yield_pct), 2)                        AS min_yield_pct,
    SUM(batch_status = 'Rejected')                  AS rejections
FROM batches
GROUP BY month
ORDER BY month;


-- ── Q5: OOS (Out-of-Spec) rate by test name ──────────────────
-- Which quality tests fail most often?

SELECT
    test_name,
    COUNT(*)                                                AS total_tests,
    SUM(result_status = 'OOS')                              AS oos_count,
    ROUND(SUM(result_status = 'OOS') * 100.0 / COUNT(*), 2) AS oos_rate_pct
FROM quality_tests
GROUP BY test_name
ORDER BY oos_rate_pct DESC;


-- ── Q6: OOS rate by product ──────────────────────────────────
-- Combine batches + quality_tests to spot product-level issues.

SELECT
    b.product_code,
    b.product_name,
    COUNT(t.test_id)                                        AS total_tests,
    SUM(t.result_status = 'OOS')                            AS oos_count,
    ROUND(SUM(t.result_status = 'OOS') * 100.0 /
          NULLIF(COUNT(t.test_id), 0), 2)                   AS oos_rate_pct
FROM batches b
JOIN quality_tests t ON b.batch_id = t.batch_id
GROUP BY b.product_code, b.product_name
ORDER BY oos_rate_pct DESC;


-- ── Q7: Deviation count by type and severity ─────────────────
-- What types of deviations occur, and how severe are they?

SELECT
    deviation_type,
    severity,
    COUNT(*) AS deviation_count
FROM deviations
GROUP BY deviation_type, severity
ORDER BY deviation_type,
         FIELD(severity, 'Critical', 'Major', 'Minor');


-- ── Q8: CAPA status summary — open vs closed ─────────────────
-- How many open CAPAs are still pending, broken down by severity?

SELECT
    severity,
    capa_status,
    COUNT(*) AS count
FROM deviations
GROUP BY severity, capa_status
ORDER BY FIELD(severity, 'Critical', 'Major', 'Minor'),
         FIELD(capa_status, 'Open', 'In Progress', 'Closed');


-- ── Q9: Average CAPA closure time by severity ────────────────
-- How long (in days) does it typically take to close a CAPA?

SELECT
    severity,
    COUNT(*)                                                         AS closed_count,
    ROUND(AVG(DATEDIFF(closure_date, deviation_date)), 1)            AS avg_days_to_close,
    MIN(DATEDIFF(closure_date, deviation_date))                      AS min_days,
    MAX(DATEDIFF(closure_date, deviation_date))                      AS max_days
FROM deviations
WHERE capa_status = 'Closed'
GROUP BY severity
ORDER BY FIELD(severity, 'Critical', 'Major', 'Minor');


-- ── Q10: Monthly deviation trend by severity ─────────────────
-- Are deviations increasing or decreasing over time?

SELECT
    DATE_FORMAT(deviation_date, '%Y-%m')    AS month,
    SUM(severity = 'Critical')              AS critical,
    SUM(severity = 'Major')                 AS major,
    SUM(severity = 'Minor')                 AS minor,
    COUNT(*)                                AS total
FROM deviations
GROUP BY month
ORDER BY month;


-- ── Bonus: Batches with both OOS results AND open deviations ─
-- High-risk batches that need immediate attention.

SELECT DISTINCT
    b.batch_id,
    b.product_name,
    b.manufacturing_date,
    b.batch_status,
    COUNT(DISTINCT t.test_id)   AS oos_tests,
    COUNT(DISTINCT d.deviation_id) AS open_deviations
FROM batches b
JOIN quality_tests t
    ON b.batch_id = t.batch_id AND t.result_status = 'OOS'
JOIN deviations d
    ON b.batch_id = d.batch_id AND d.capa_status IN ('Open', 'In Progress')
GROUP BY b.batch_id, b.product_name, b.manufacturing_date, b.batch_status
ORDER BY open_deviations DESC, oos_tests DESC;
