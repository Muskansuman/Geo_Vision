import sqlite3
from pathlib import Path
from .config import DB_PATH

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS assets (
 asset_id TEXT PRIMARY KEY, provider TEXT NOT NULL, collection TEXT,
 acquired_at TEXT, asset_uri TEXT NOT NULL, media_type TEXT,
 expected_crs TEXT, region_id TEXT, checksum TEXT, file_size_bytes INTEGER,
 status TEXT NOT NULL DEFAULT 'REGISTERED', ingested_at TEXT NOT NULL,
 width INTEGER, height INTEGER, band_count INTEGER, crs TEXT,
 bounds_json TEXT, nodata_ratio REAL, processing_seconds REAL, error TEXT
);
CREATE TABLE IF NOT EXISTS pipeline_runs (
 run_id TEXT PRIMARY KEY, started_at TEXT NOT NULL, completed_at TEXT,
 status TEXT NOT NULL, asset_count INTEGER NOT NULL DEFAULT 0,
 success_count INTEGER NOT NULL DEFAULT 0, failure_count INTEGER NOT NULL DEFAULT 0,
 duration_seconds REAL
);
CREATE TABLE IF NOT EXISTS quality_results (
 id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL, asset_id TEXT NOT NULL,
 rule_id TEXT NOT NULL, status TEXT NOT NULL, severity TEXT NOT NULL,
 observed_value TEXT, expected_value TEXT, message TEXT NOT NULL,
 checked_at TEXT NOT NULL, rule_version TEXT NOT NULL DEFAULT '1.0',
 FOREIGN KEY(run_id) REFERENCES pipeline_runs(run_id),
 FOREIGN KEY(asset_id) REFERENCES assets(asset_id)
);
CREATE INDEX IF NOT EXISTS idx_quality_run ON quality_results(run_id);
CREATE INDEX IF NOT EXISTS idx_assets_status ON assets(status);
"""

def connect(path=None):
    p = Path(path or DB_PATH)
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(p)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db(path=None):
    with connect(path) as conn:
        conn.executescript(SCHEMA)
