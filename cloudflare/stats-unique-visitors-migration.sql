-- Server-side unique visitor census (Andris decision 2026-12-29).
--
-- SOURCE / DOCUMENTATION ONLY: in LIVE these tables are also created by the
-- Pages Function itself through the D1 binding (ensureSchema in
-- functions/_unique-visitors.js, CREATE TABLE IF NOT EXISTS), so no manual
-- D1 console step is required for deployment.
--
-- Privacy shape: the raw IP address is never stored. A visitor exists only
-- as an HMAC-SHA-256 hash of IP + User-Agent, scoped to one period (day /
-- ISO week / calendar month) by including the period in the HMAC message.
-- At period end the hashes are deleted (lazy rollover) and only the period
-- total in unique_period_totals remains.

CREATE TABLE IF NOT EXISTS unique_visitor_hashes (
  period_type TEXT NOT NULL,
  period_key TEXT NOT NULL,
  visitor_hash TEXT NOT NULL,
  PRIMARY KEY (period_type, period_key, visitor_hash)
);
CREATE INDEX IF NOT EXISTS idx_unique_visitor_hashes_period
  ON unique_visitor_hashes (period_type, period_key);

CREATE TABLE IF NOT EXISTS unique_period_totals (
  period_type TEXT NOT NULL,
  period_key TEXT NOT NULL,
  unique_count INTEGER NOT NULL DEFAULT 0 CHECK (unique_count >= 0),
  closed_at TEXT,
  PRIMARY KEY (period_type, period_key)
);
