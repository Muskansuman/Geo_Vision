
-- Run after setting PROJECT_ID and DATASET_ID. BigQuery Standard SQL.
CREATE SCHEMA IF NOT EXISTS `PROJECT_ID.DATASET_ID`;

CREATE TABLE IF NOT EXISTS `PROJECT_ID.DATASET_ID.dim_provider` (
  provider_key STRING NOT NULL, provider_name STRING NOT NULL
);
CREATE TABLE IF NOT EXISTS `PROJECT_ID.DATASET_ID.dim_region` (
  region_key STRING NOT NULL, region_name STRING, footprint GEOGRAPHY
);
CREATE TABLE IF NOT EXISTS `PROJECT_ID.DATASET_ID.dim_collection` (
  collection_key STRING NOT NULL, collection_name STRING, provider_key STRING
);
CREATE TABLE IF NOT EXISTS `PROJECT_ID.DATASET_ID.dim_date` (
  date_key INT64 NOT NULL, calendar_date DATE NOT NULL, year INT64, month INT64, day INT64
);
CREATE TABLE IF NOT EXISTS `PROJECT_ID.DATASET_ID.fact_asset_processing` (
  run_id STRING, asset_id STRING, provider STRING, collection STRING, region_id STRING,
  acquired_at TIMESTAMP, started_at TIMESTAMP, status STRING, asset_count INT64,
  success_count INT64, failure_count INT64, duration_seconds FLOAT64,
  width INT64, height INT64, band_count INT64, crs STRING, nodata_ratio FLOAT64,
  footprint GEOGRAPHY, source_uri STRING, checksum STRING, ingested_at TIMESTAMP
)
PARTITION BY DATE(ingested_at) CLUSTER BY provider, region_id, status;

CREATE TABLE IF NOT EXISTS `PROJECT_ID.DATASET_ID.fact_quality_checks` (
  run_id STRING, asset_id STRING, provider STRING, collection STRING, region_id STRING,
  rule_id STRING, status STRING, severity STRING, observed_value STRING,
  expected_value STRING, message STRING, checked_at TIMESTAMP, rule_version STRING
)
PARTITION BY DATE(checked_at) CLUSTER BY rule_id, provider, status;

CREATE OR REPLACE VIEW `PROJECT_ID.DATASET_ID.vw_quality_failure_rate` AS
SELECT provider, rule_id, COUNT(*) AS checks,
 COUNTIF(status='FAIL') AS failures,
 SAFE_DIVIDE(COUNTIF(status='FAIL'),COUNT(*)) AS failure_rate
FROM `PROJECT_ID.DATASET_ID.fact_quality_checks`
GROUP BY provider, rule_id;

CREATE OR REPLACE VIEW `PROJECT_ID.DATASET_ID.vw_region_coverage` AS
SELECT region_id, COUNT(DISTINCT asset_id) AS asset_count,
 COUNTIF(status='FAIL') AS quality_failures
FROM `PROJECT_ID.DATASET_ID.fact_quality_checks`
GROUP BY region_id;


-- Spatial coverage examples (requires footprint to be populated as GEOGRAPHY).
-- Assets intersecting a region of interest:
-- SELECT asset_id FROM `PROJECT_ID.DATASET_ID.fact_asset_processing`
-- WHERE ST_INTERSECTS(footprint, ST_GEOGFROMTEXT('POLYGON((...))'));

-- Detect intersecting imagery footprints within a provider/collection.
-- SELECT a.asset_id, b.asset_id
-- FROM `PROJECT_ID.DATASET_ID.fact_asset_processing` a
-- JOIN `PROJECT_ID.DATASET_ID.fact_asset_processing` b
--   ON a.asset_id < b.asset_id
--  AND a.collection = b.collection
--  AND ST_INTERSECTS(a.footprint, b.footprint);

-- Region-level quality failure rates:
-- SELECT region_id, rule_id, COUNTIF(status='FAIL') AS failures, COUNT(*) AS checks
-- FROM `PROJECT_ID.DATASET_ID.fact_quality_checks`
-- GROUP BY region_id, rule_id;
