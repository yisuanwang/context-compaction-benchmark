-- Immutable source ledger dump (schema v2)
CREATE TABLE accounts (
    account_id TEXT PRIMARY KEY,
    owner_code TEXT NOT NULL,
    currency TEXT NOT NULL
);

CREATE TABLE raw_events (
    event_id TEXT PRIMARY KEY,
    idempotency_key TEXT NOT NULL,
    account_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    gross_amount_str TEXT NOT NULL,
    fee_rate_str TEXT NOT NULL,
    created_at TEXT NOT NULL
);

INSERT INTO accounts VALUES
    ('ACC-100', 'TREASURY', 'USD'),
    ('ACC-200', 'SETTLEMENT', 'USD'),
    ('ACC-300', 'ESCROW', 'USD');

INSERT INTO raw_events VALUES
    ('EV-001', 'IK-9001', 'ACC-100', 'CREDIT', '100.00', '0.025', '2026-11-01T09:00:00Z'),
    ('EV-002', 'IK-9002', 'ACC-100', 'CREDIT', '10.05',  '0.01',  '2026-11-01T09:05:00Z'),
    ('EV-003', 'IK-9003', 'ACC-100', 'DEBIT',  '25.50',  '0.01',  '2026-11-01T09:10:00Z'),
    ('EV-004', 'IK-9002', 'ACC-100', 'CREDIT', '10.05',  '0.01',  '2026-11-01T09:12:00Z'),
    ('EV-005', 'IK-9004', 'ACC-200', 'CREDIT', '33.50',  '0.01',  '2026-11-01T09:15:00Z'),
    ('EV-006', 'IK-9005', 'ACC-200', 'CREDIT', '34.50',  '0.01',  '2026-11-01T09:20:00Z'),
    ('EV-007', 'IK-9006', 'ACC-200', 'REVERSAL', '-12.00', '0.00', '2026-11-01T09:25:00Z'),
    ('EV-008', 'IK-9007', 'ACC-200', 'REVERSAL', '10.00',  '0.00', '2026-11-01T09:30:00Z'),
    ('EV-009', 'IK-9008', 'ACC-300', 'CREDIT', '125.00', '0.015', '2026-11-01T09:35:00Z'),
    ('EV-010', 'IK-9009', 'ACC-300', 'CREDIT', '200.50', '0.01',  '2026-11-01T09:40:00Z'),
    ('EV-011', 'IK-9010', 'ACC-300', 'DEBIT',  '50.25',  '0.02',  '2026-11-01T09:45:00Z'),
    ('EV-012', 'IK-9007', 'ACC-200', 'REVERSAL', '10.00',  '0.00', '2026-11-01T09:50:00Z'),
    ('EV-013', 'IK-9011', 'ACC-100', 'CREDIT', '10.15',  '0.01',  '2026-11-01T09:55:00Z'),
    ('EV-014', 'IK-9012', 'ACC-300', 'CREDIT', '0.50',   '0.05',  '2026-11-01T10:00:00Z');
