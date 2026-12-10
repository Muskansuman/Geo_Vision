-- Run against the local SQLite database (adapt date functions for BigQuery).
SELECT rule_id, status, COUNT(*) AS check_count
FROM quality_results GROUP BY rule_id, status ORDER BY rule_id, status;

SELECT provider, status, COUNT(*) AS asset_count
FROM assets GROUP BY provider, status ORDER BY provider, status;

SELECT run_id, asset_count, success_count, failure_count, duration_seconds
FROM pipeline_runs ORDER BY started_at DESC;
