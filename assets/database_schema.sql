"""
Database Schema Definition
For PostgreSQL or similar relational databases
"""

-- ============================================================================
-- FRAUD DETECTION SYSTEM - DATABASE SCHEMA
-- ============================================================================

-- Transactions Table
CREATE TABLE transactions (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(50) UNIQUE NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    user_id VARCHAR(50),
    merchant_id VARCHAR(50),
    card_last_4 VARCHAR(4),
    transaction_type VARCHAR(20),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_transaction_id (transaction_id),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
);

-- Predictions Table
CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(50) NOT NULL,
    is_fraud BOOLEAN NOT NULL,
    fraud_probability DECIMAL(5, 4) NOT NULL,
    confidence DECIMAL(5, 4) NOT NULL,
    model_version VARCHAR(20) NOT NULL,
    inference_time_ms INT,
    features_hash VARCHAR(64),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id),
    INDEX idx_transaction_id (transaction_id),
    INDEX idx_is_fraud (is_fraud),
    INDEX idx_created_at (created_at)
);

-- Fraud Alerts Table
CREATE TABLE fraud_alerts (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(50) NOT NULL,
    alert_level VARCHAR(20),  -- low, medium, high, critical
    description TEXT,
    action_taken VARCHAR(50),  -- blocked, reviewed, approved
    review_status VARCHAR(20),  -- pending, reviewed, resolved
    reviewed_by VARCHAR(50),
    reviewed_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id),
    INDEX idx_transaction_id (transaction_id),
    INDEX idx_alert_level (alert_level),
    INDEX idx_review_status (review_status)
);

-- Users Table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100),
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    phone VARCHAR(20),
    country VARCHAR(50),
    account_status VARCHAR(20),  -- active, suspended, closed
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_user_id (user_id),
    INDEX idx_email (email)
);

-- Model Versions Table
CREATE TABLE model_versions (
    id SERIAL PRIMARY KEY,
    version VARCHAR(20) UNIQUE NOT NULL,
    model_type VARCHAR(50),
    accuracy DECIMAL(5, 4),
    precision DECIMAL(5, 4),
    recall DECIMAL(5, 4),
    f1_score DECIMAL(5, 4),
    roc_auc DECIMAL(5, 4),
    training_date TIMESTAMP,
    deployment_date TIMESTAMP,
    is_active BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_version (version),
    INDEX idx_is_active (is_active)
);

-- API Usage Stats Table
CREATE TABLE api_usage_stats (
    id SERIAL PRIMARY KEY,
    endpoint VARCHAR(100),
    method VARCHAR(10),
    status_code INT,
    response_time_ms INT,
    user_agent VARCHAR(255),
    ip_address VARCHAR(45),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_endpoint (endpoint),
    INDEX idx_status_code (status_code),
    INDEX idx_created_at (created_at)
);

-- Audit Log Table
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    action VARCHAR(100),
    entity_type VARCHAR(50),
    entity_id VARCHAR(100),
    old_values TEXT,
    new_values TEXT,
    user_id VARCHAR(50),
    ip_address VARCHAR(45),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_entity_type (entity_type),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
);

-- System Health Table
CREATE TABLE system_health (
    id SERIAL PRIMARY KEY,
    check_name VARCHAR(100),
    status VARCHAR(20),  -- healthy, warning, error
    message TEXT,
    last_value DECIMAL(10, 4),
    threshold_warning DECIMAL(10, 4),
    threshold_error DECIMAL(10, 4),
    checked_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_check_name (check_name),
    INDEX idx_checked_at (checked_at)
);

-- Feature Store Table (for model retraining)
CREATE TABLE feature_store (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(50),
    features JSON,  -- Store 30 features as JSON
    target INT,  -- 0 for legitimate, 1 for fraud
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id),
    INDEX idx_transaction_id (transaction_id),
    INDEX idx_created_at (created_at)
);

-- ============================================================================
-- VIEWS
-- ============================================================================

-- Daily Statistics View
CREATE VIEW daily_stats AS
SELECT 
    DATE(t.created_at) as date,
    COUNT(*) as total_transactions,
    SUM(CASE WHEN p.is_fraud = TRUE THEN 1 ELSE 0 END) as fraud_count,
    ROUND(SUM(CASE WHEN p.is_fraud = TRUE THEN 1 ELSE 0 END)::numeric / COUNT(*) * 100, 2) as fraud_rate,
    SUM(t.amount) as total_amount,
    AVG(p.confidence) as avg_confidence
FROM transactions t
LEFT JOIN predictions p ON t.transaction_id = p.transaction_id
GROUP BY DATE(t.created_at);

-- Model Performance View
CREATE VIEW model_performance AS
SELECT 
    v.version,
    v.accuracy,
    v.precision,
    v.recall,
    v.f1_score,
    v.roc_auc,
    COUNT(p.id) as predictions_count,
    AVG(p.inference_time_ms) as avg_inference_time
FROM model_versions v
LEFT JOIN predictions p ON v.version = p.model_version
GROUP BY v.version, v.accuracy, v.precision, v.recall, v.f1_score, v.roc_auc;

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

CREATE INDEX idx_predictions_created_date ON predictions(DATE(created_at));
CREATE INDEX idx_transactions_created_date ON transactions(DATE(created_at));
CREATE INDEX idx_fraud_alerts_review_status_created ON fraud_alerts(review_status, created_at);

-- ============================================================================
-- SAMPLE QUERIES
-- ============================================================================

-- Recent frauds
-- SELECT t.*, p.* FROM transactions t
-- JOIN predictions p ON t.transaction_id = p.transaction_id
-- WHERE p.is_fraud = TRUE
-- ORDER BY t.created_at DESC
-- LIMIT 10;

-- Daily fraud rate
-- SELECT DATE(created_at) as date, 
--        SUM(CASE WHEN is_fraud THEN 1 ELSE 0 END)::float / COUNT(*) * 100 as fraud_rate
-- FROM predictions
-- GROUP BY DATE(created_at)
-- ORDER BY date DESC;

-- Model accuracy over time
-- SELECT DATE(checked_at) as date,
--        AVG(CASE WHEN check_name = 'accuracy' THEN last_value END) as accuracy
-- FROM system_health
-- GROUP BY DATE(checked_at);
