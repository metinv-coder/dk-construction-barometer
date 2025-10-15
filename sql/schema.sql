
-- dk-construction-barometer: Step 1 schema (PostgreSQL + PostGIS)
-- Run this in a PostGIS-enabled database (CREATE EXTENSION postgis;)

-- 0) Extensions
CREATE EXTENSION IF NOT EXISTS postgis;

-- 1) Administrative boundaries (kommuner)
-- Keep geometries in WGS84 (EPSG:4326) for simplicity
CREATE TABLE IF NOT EXISTS boundaries_kommune (
  kommune_kode VARCHAR(4) PRIMARY KEY,
  kommune_navn TEXT NOT NULL,
  geom GEOMETRY(MULTIPOLYGON, 4326) NOT NULL
);

-- 2) Raw/normalized tenders
CREATE TABLE IF NOT EXISTS tenders (
  tender_id TEXT PRIMARY KEY,          -- stable ID from source
  source TEXT NOT NULL CHECK (source IN ('TED','UDBUDDK')),
  title TEXT NOT NULL,
  buyer_name TEXT,
  buyer_orgno TEXT,
  cpv_codes TEXT[] NOT NULL,
  procedure TEXT,
  estimated_value_dkk NUMERIC,
  currency TEXT,
  date_published DATE NOT NULL,
  date_deadline DATE,
  place_raw TEXT,
  kommune_kode VARCHAR(4),             -- FK to boundaries_kommune if available
  kommune_navn TEXT,
  geom GEOMETRY(POINT, 4326),          -- geocoded point (may be NULL)
  notice_url TEXT,
  lot_count INT,
  is_framework BOOLEAN DEFAULT FALSE
);

-- Optional FK without enforcing (some rows may lack kommune on ingest)
-- ALTER TABLE tenders
--   ADD CONSTRAINT tenders_kommune_fk
--   FOREIGN KEY (kommune_kode) REFERENCES boundaries_kommune(kommune_kode);

-- 3) Metrics (the "barometer")
-- Pre-aggregated metrics for fast maps/charts.
-- window_label examples: '30d', '90d', '365d'
CREATE TABLE IF NOT EXISTS metrics (
  metric_id BIGSERIAL PRIMARY KEY,
  window_label TEXT NOT NULL,
  level TEXT NOT NULL CHECK (level IN ('kommune','region')),
  ref_code TEXT NOT NULL,   -- e.g., kommune_kode or region code
  ref_name TEXT NOT NULL,   -- e.g., kommune_navn or region name
  date_generated DATE NOT NULL DEFAULT CURRENT_DATE,
  tender_count INTEGER NOT NULL,
  total_value_dkk NUMERIC,
  avg_value_dkk NUMERIC
);

-- Helpful indexes
CREATE INDEX IF NOT EXISTS tenders_date_idx ON tenders (date_published);
CREATE INDEX IF NOT EXISTS tenders_kommune_idx ON tenders (kommune_kode);
CREATE INDEX IF NOT EXISTS metrics_level_window_idx ON metrics (level, window_label);

-- 4) A convenience view for "latest per window" at kommune level
CREATE OR REPLACE VIEW v_metrics_latest_kommune AS
SELECT DISTINCT ON (window_label, ref_code)
  window_label, ref_code, ref_name, tender_count, total_value_dkk, avg_value_dkk, date_generated
FROM metrics
WHERE level = 'kommune'
ORDER BY window_label, ref_code, date_generated DESC;
