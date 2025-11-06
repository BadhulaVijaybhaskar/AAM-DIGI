-- AAM Database Schema - Initial Migration
-- Creates all core tables for campaigns, leads, proposals, approvals, and logging

-- Campaigns table
CREATE TABLE IF NOT EXISTS campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    phase VARCHAR(50) DEFAULT 'planning',
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    budget_limit DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Leads table (with PII protection)
CREATE TABLE IF NOT EXISTS leads (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200),
    email_hash VARCHAR(100) NOT NULL, -- sha256 hash for privacy
    source VARCHAR(100) DEFAULT 'unknown',
    utm_json JSONB DEFAULT '{}',
    status VARCHAR(20) DEFAULT 'new',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Proposals table
CREATE TABLE IF NOT EXISTS proposals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent VARCHAR(50) NOT NULL,
    campaign_id UUID REFERENCES campaigns(id),
    type VARCHAR(50) NOT NULL,
    payload_json JSONB NOT NULL,
    est_metrics_json JSONB DEFAULT '{}',
    risk_score DECIMAL(3,2) DEFAULT 0.0,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Approvals table (for HITL workflow)
CREATE TABLE IF NOT EXISTS approvals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    proposal_id UUID REFERENCES proposals(id),
    user_id VARCHAR(100) NOT NULL,
    action VARCHAR(20) NOT NULL, -- approve, reject, edit, escalate
    edits_json JSONB DEFAULT '{}',
    reason TEXT,
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Agent task log
CREATE TABLE IF NOT EXISTS agent_task_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent VARCHAR(50) NOT NULL,
    task VARCHAR(100) NOT NULL,
    payload_json JSONB NOT NULL,
    result_json JSONB DEFAULT '{}',
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Budget ledger
CREATE TABLE IF NOT EXISTS budget_ledger (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    date DATE NOT NULL,
    campaign_id UUID REFERENCES campaigns(id),
    amount_requested DECIMAL(10,2) NOT NULL,
    amount_approved DECIMAL(10,2) NOT NULL,
    source VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Executions table (for Phase D)
CREATE TABLE IF NOT EXISTS executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    proposal_id UUID REFERENCES proposals(id),
    external_ids JSONB NOT NULL, -- platform-specific IDs
    status VARCHAR(20) NOT NULL, -- queued, running, completed, failed
    idempotency_token VARCHAR(100) UNIQUE NOT NULL,
    started_at TIMESTAMP,
    finished_at TIMESTAMP,
    error_message TEXT,
    rollback_data JSONB -- for rollback operations
);

-- KPI reports from connectors
CREATE TABLE IF NOT EXISTS kpi_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    execution_id UUID REFERENCES executions(id),
    date DATE NOT NULL,
    metrics JSONB NOT NULL, -- normalized metrics
    collected_at TIMESTAMP DEFAULT NOW()
);

-- Rollback log
CREATE TABLE IF NOT EXISTS rollbacks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    execution_id UUID REFERENCES executions(id),
    user_id VARCHAR(100) NOT NULL,
    reason TEXT,
    rollback_data JSONB,
    status VARCHAR(20) DEFAULT 'completed',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Notifications log
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    proposal_id UUID REFERENCES proposals(id),
    type VARCHAR(50) NOT NULL, -- email, slack
    recipient VARCHAR(200) NOT NULL,
    status VARCHAR(20) DEFAULT 'sent',
    sent_at TIMESTAMP DEFAULT NOW()
);

-- Tenants table (Phase F)
CREATE TABLE IF NOT EXISTS tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    email VARCHAR(200) NOT NULL,
    plan VARCHAR(50) DEFAULT 'basic',
    api_key VARCHAR(100) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    limits JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Connector installs
CREATE TABLE IF NOT EXISTS connector_installs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    connector_id VARCHAR(100) NOT NULL,
    config JSONB DEFAULT '{}',
    status VARCHAR(20) DEFAULT 'active',
    installed_at TIMESTAMP DEFAULT NOW()
);

-- Billing records
CREATE TABLE IF NOT EXISTS billing_records (
    id VARCHAR(100) PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    connector_id VARCHAR(100) NOT NULL,
    billing_type VARCHAR(50) NOT NULL,
    amount DECIMAL(10,4) NOT NULL,
    usage_data JSONB DEFAULT '{}',
    calculation JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tenant usage tracking
CREATE TABLE IF NOT EXISTS tenant_usage (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    resource_type VARCHAR(100) NOT NULL,
    amount INTEGER NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_campaigns_status ON campaigns(status);
CREATE INDEX IF NOT EXISTS idx_leads_source ON leads(source);
CREATE INDEX IF NOT EXISTS idx_proposals_status ON proposals(status);
CREATE INDEX IF NOT EXISTS idx_proposals_agent ON proposals(agent);
CREATE INDEX IF NOT EXISTS idx_approvals_proposal_id ON approvals(proposal_id);
CREATE INDEX IF NOT EXISTS idx_executions_status ON executions(status);
CREATE INDEX IF NOT EXISTS idx_budget_ledger_date ON budget_ledger(date);
CREATE INDEX IF NOT EXISTS idx_tenants_api_key ON tenants(api_key);
CREATE INDEX IF NOT EXISTS idx_connector_installs_tenant ON connector_installs(tenant_id);
CREATE INDEX IF NOT EXISTS idx_billing_records_tenant ON billing_records(tenant_id);
CREATE INDEX IF NOT EXISTS idx_tenant_usage_tenant ON tenant_usage(tenant_id, resource_type);

-- Insert sample data for testing
INSERT INTO campaigns (id, name, phase, start_date, end_date, budget_limit, status) VALUES
('550e8400-e29b-41d4-a716-446655440000', 'Atom Cloud Launch', 'active', '2024-01-01', '2024-12-31', 15000.00, 'active')
ON CONFLICT (id) DO NOTHING;

INSERT INTO leads (id, name, email_hash, source, status) VALUES
('550e8400-e29b-41d4-a716-446655440001', 'Test User', 'sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 'organic', 'new')
ON CONFLICT (id) DO NOTHING;

-- Insert sample tenant
INSERT INTO tenants (id, name, email, plan, api_key, status) VALUES
('550e8400-e29b-41d4-a716-446655440002', 'Demo Tenant', 'demo@example.com', 'basic', 'aam_demo_api_key_123', 'active')
ON CONFLICT (id) DO NOTHING;