# Architecture

## Local vertical slice

```text
Manifest JSON -> FastAPI/CLI ingestion -> SQLite asset registry
                                      -> Local filesystem GeoTIFF
SQLite asset registry -> Rasterio metadata extraction -> quality rules
                                                -> SQLite run + results
SQLite evidence -> read-only investigation report -> operator
```

## Boundaries

- `ingestion.py`: manifest validation, local path resolution, SHA-256 and idempotent registration.
- `geospatial.py`: raster-only concerns; no database writes.
- `quality.py`: deterministic checks; receives metadata and returns structured outcomes.
- `pipeline.py`: orchestration and persistence.
- `agent.py`: read-only evidence retrieval and cautious recommendations.
- `api.py`: HTTP transport; domain logic remains callable from CLI/tests.

## Reliability properties

- Stable asset ID is the logical idempotency key.
- Pipeline runs are persisted separately from asset-level quality outcomes.
- A readable raster with failed quality checks is still a successfully executed pipeline task.
- Rule version is stored with each quality result.
- Investigation reads evidence only and cannot mutate assets or launch retries.

## Deferred cloud mapping

| Local implementation | Later GCP adapter |
|---|---|
| Local filesystem | Cloud Storage |
| SQLite event/run records | Cloud SQL / BigQuery |
| CLI batch invocation | Pub/Sub-triggered worker |
| Local orchestration | Apache Beam / Dataflow |
| SQLite analytical queries | BigQuery SQL |
| Deterministic investigator | Gemini tool-calling layer over allowlisted read-only tools |
