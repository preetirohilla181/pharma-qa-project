-- ============================================================
-- Pharma Batch Quality & Deviation Analysis
-- Phase 2: Database schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS pharma_qa
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE pharma_qa;

-- ── Table 1: batches ─────────────────────────────────────────
DROP TABLE IF EXISTS quality_tests;
DROP TABLE IF EXISTS deviations;
DROP TABLE IF EXISTS batches;

CREATE TABLE batches (
    batch_id            VARCHAR(10)     NOT NULL,
    product_code        VARCHAR(10)     NOT NULL,
    product_name        VARCHAR(100)    NOT NULL,
    dosage_form         VARCHAR(20)     NOT NULL,
    manufacturing_site  VARCHAR(50)     NOT NULL,
    operator_id         VARCHAR(10)     NOT NULL,
    manufacturing_date  DATE            NOT NULL,
    expiry_date         DATE            NOT NULL,
    batch_size_kg       DECIMAL(8,2)    NOT NULL,
    yield_actual_kg     DECIMAL(8,2)    NOT NULL,
    yield_pct           DECIMAL(5,2)    NOT NULL,
    batch_status        ENUM('Approved','Rejected','Under Review') NOT NULL,

    PRIMARY KEY (batch_id),
    INDEX idx_product_code      (product_code),
    INDEX idx_manufacturing_date(manufacturing_date),
    INDEX idx_batch_status      (batch_status)
);

-- ── Table 2: quality_tests ───────────────────────────────────
CREATE TABLE quality_tests (
    test_id         VARCHAR(10)     NOT NULL,
    batch_id        VARCHAR(10)     NOT NULL,
    test_name       VARCHAR(60)     NOT NULL,
    test_date       DATE            NOT NULL,
    spec_min        DECIMAL(10,4)   NOT NULL,
    spec_max        DECIMAL(10,4)   NOT NULL,
    unit            VARCHAR(20)     NOT NULL,
    result_value    DECIMAL(10,4)   NOT NULL,
    result_status   ENUM('Pass','Fail','OOS') NOT NULL,
    analyst_id      VARCHAR(10)     NOT NULL,
    equipment_id    VARCHAR(10)     NOT NULL,

    PRIMARY KEY (test_id),
    FOREIGN KEY (batch_id) REFERENCES batches(batch_id),
    INDEX idx_batch_id      (batch_id),
    INDEX idx_result_status (result_status),
    INDEX idx_test_name     (test_name)
);

-- ── Table 3: deviations ──────────────────────────────────────
CREATE TABLE deviations (
    deviation_id    VARCHAR(10)     NOT NULL,
    batch_id        VARCHAR(10)     NOT NULL,
    product_code    VARCHAR(10)     NOT NULL,
    deviation_date  DATE            NOT NULL,
    deviation_type  VARCHAR(50)     NOT NULL,
    severity        ENUM('Critical','Major','Minor') NOT NULL,
    description     TEXT            NOT NULL,
    root_cause      VARCHAR(200)    NOT NULL,
    assigned_to     VARCHAR(10)     NOT NULL,
    capa_status     ENUM('Open','In Progress','Closed') NOT NULL,
    closure_date    DATE            NULL,

    PRIMARY KEY (deviation_id),
    FOREIGN KEY (batch_id) REFERENCES batches(batch_id),
    INDEX idx_batch_id       (batch_id),
    INDEX idx_severity       (severity),
    INDEX idx_capa_status    (capa_status),
    INDEX idx_deviation_date (deviation_date)
);
