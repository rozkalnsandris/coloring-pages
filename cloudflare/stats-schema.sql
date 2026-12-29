PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS page_stats (
  page_id TEXT PRIMARY KEY,
  print_count INTEGER NOT NULL DEFAULT 0 CHECK (print_count >= 0),
  like_count INTEGER NOT NULL DEFAULT 0 CHECK (like_count >= 0),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS daily_prints (
  page_id TEXT NOT NULL,
  day TEXT NOT NULL,
  print_count INTEGER NOT NULL DEFAULT 0 CHECK (print_count >= 0),
  PRIMARY KEY (page_id, day)
);
CREATE TABLE IF NOT EXISTS likes (
  page_id TEXT NOT NULL,
  visitor_hash TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (page_id, visitor_hash)
);
CREATE INDEX IF NOT EXISTS idx_daily_prints_day ON daily_prints(day, print_count DESC);
CREATE TRIGGER IF NOT EXISTS likes_after_insert
AFTER INSERT ON likes
BEGIN
  INSERT INTO page_stats (page_id, like_count, updated_at)
  VALUES (NEW.page_id, 1, datetime('now'))
  ON CONFLICT(page_id) DO UPDATE SET like_count=like_count+1, updated_at=datetime('now');
END;
CREATE TRIGGER IF NOT EXISTS likes_after_delete
AFTER DELETE ON likes
BEGIN
  UPDATE page_stats
  SET like_count=MAX(like_count-1,0), updated_at=datetime('now')
  WHERE page_id=OLD.page_id;
END;

CREATE TABLE IF NOT EXISTS daily_views (
  page_id TEXT NOT NULL,
  day TEXT NOT NULL,
  view_count INTEGER NOT NULL DEFAULT 0 CHECK (view_count >= 0),
  PRIMARY KEY (page_id, day)
);
CREATE INDEX IF NOT EXISTS idx_daily_views_day ON daily_views(day, view_count DESC);


CREATE TABLE IF NOT EXISTS daily_campaign_events (
  campaign TEXT NOT NULL,
  event TEXT NOT NULL CHECK (event IN ('landing', 'catalog', 'detail', 'print')),
  page_id TEXT NOT NULL DEFAULT '',
  day TEXT NOT NULL,
  event_count INTEGER NOT NULL DEFAULT 0 CHECK (event_count >= 0),
  PRIMARY KEY (campaign, event, page_id, day)
);
CREATE INDEX IF NOT EXISTS idx_daily_campaign_events_day
ON daily_campaign_events(campaign, day, event, event_count DESC);

-- Aggregate QR link arrivals from printed sheets. No per-person or per-page data.
CREATE TABLE IF NOT EXISTS daily_print_qr_scans (
  day TEXT PRIMARY KEY,
  scan_count INTEGER NOT NULL DEFAULT 0 CHECK (scan_count >= 0)
);

-- Per-language split of the same QR arrivals (additive; the shared table
-- above remains the all-language total and keeps its history).
CREATE TABLE IF NOT EXISTS daily_print_qr_scans_by_lang (
  day TEXT NOT NULL,
  lang TEXT NOT NULL CHECK (lang IN ('de', 'en')),
  scan_count INTEGER NOT NULL DEFAULT 0 CHECK (scan_count >= 0),
  PRIMARY KEY (day, lang)
);

CREATE TABLE IF NOT EXISTS like_cookie_sessions (
  cookie_hash TEXT PRIMARY KEY
    CHECK (length(cookie_hash) = 64 AND cookie_hash NOT GLOB '*[^0-9a-f]*'),
  consent_notice_version INTEGER NOT NULL CHECK (consent_notice_version > 0),
  consent_recorded_at TEXT NOT NULL DEFAULT (datetime('now')),
  expires_at INTEGER NOT NULL CHECK (expires_at > 0)
);
CREATE INDEX IF NOT EXISTS idx_like_cookie_sessions_expiry
  ON like_cookie_sessions(expires_at);

CREATE TABLE IF NOT EXISTS archived_like_totals (
  page_id TEXT PRIMARY KEY,
  like_count INTEGER NOT NULL DEFAULT 0 CHECK (like_count >= 0)
);

-- Server-side unique visitor census (Andris decision 2026-12-29).
-- The raw IP is never stored; a visitor exists only as a period-scoped
-- HMAC-SHA-256 hash. At period end the hashes are deleted (lazy rollover)
-- and only the period total remains. The Pages Function also creates these
-- tables itself via ensureSchema (functions/_unique-visitors.js).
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
