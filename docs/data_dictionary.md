# Data dictionary

## assets
One logical row per registered imagery asset. `asset_id` is the primary key. `asset_uri` preserves the source location. `checksum` is SHA-256 for local files. Raster-derived fields are populated after processing.

## pipeline_runs
One row per execution request. `asset_count`, `success_count`, and `failure_count` describe execution outcomes, not quality pass rates. `duration_seconds` is measured on the local host.

## quality_results
One row per rule evaluation per asset and run. Status is `PASS`, `FAIL`, or `SKIPPED`. `observed_value`, `expected_value`, and `message` preserve evidence for later investigation. `rule_version` supports historical interpretation.
