-- Additive per-language QR scan split for the Ausmalwiese stats Worker.
-- Apply to D1 (coloring-pages-stats-v1) BEFORE deploying the Worker version
-- that writes daily_print_qr_scans_by_lang. The Worker also tolerates the
-- table being absent (writes fail soft, overview omits the split fields),
-- so applying it first is safe for the currently deployed Worker too.
-- The existing daily_print_qr_scans table is untouched and stays the
-- all-language total; its history is not split retroactively.
CREATE TABLE IF NOT EXISTS daily_print_qr_scans_by_lang (
  day TEXT NOT NULL,
  lang TEXT NOT NULL CHECK (lang IN ('de', 'en')),
  scan_count INTEGER NOT NULL DEFAULT 0 CHECK (scan_count >= 0),
  PRIMARY KEY (day, lang)
);
