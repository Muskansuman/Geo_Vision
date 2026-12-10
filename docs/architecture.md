# Architecture

## Local vertical slice

```text
Manifest JSON -> FastAPI/CLI ingestion -> SQLite asset registry
                                      -> Local filesystem GeoTIFF
SQLite asset registry -> Rasterio metadata extraction -> DQ-001..006
Collection metadata -> DQ-007..014 -> SQLite quality evidence
SQLite evidence -> read-only investigator -> operator
```

## Cloud target

```text
GCS raw bucket --OBJECT_FINALIZE--> Pub/Sub topic --> subscription / DLQ
      |                                               |
      +-------------------------------> Beam / Dataflow
                                               |
                               Raster metadata + quality branches
                                    |                    |
                               GCS processed          BigQuery
                                    |                    |
                                    +----------+---------+
                                               |
                                     Gemini read-only tools
                                               |
                                     Streamlit / BI dashboard
```

## Module boundaries

- `ingestion.py`: manifest validation, local path resolution, SHA-256 and idempotent registration.
- `geospatial.py`: raster-only concerns; no database writes.
- `quality.py`: single-asset deterministic checks.
- `quality_advanced.py`: collection-level and evidence-dependent checks.
- `pipeline.py`: local orchestration and persistence.
- `cloud.py`: optional GCS, Pub/Sub and BigQuery adapters.
- `beam_pipeline.py`: Beam DirectRunner/DataflowRunner batch processing.
- `gemini_agent.py`: Gemini function calling over allowlisted read-only BigQuery functions.
- `api.py`: HTTP transport.
- `dashboards/streamlit_app.py`: local SQLite / BigQuery operations view.

## Reliability and safety properties

- Stable asset ID is the logical idempotency key in local registration.
- Pipeline runs are persisted separately from asset-level quality outcomes.
- A readable raster with failed quality checks is still a successful processing task.
- Rule version is stored with each quality result.
- Investigation tools are read-only and do not expose arbitrary SQL or writes.
- GCP resources are private by default in Terraform.

## Local-to-cloud mapping

| Local implementation | Cloud target |
|---|---|
| Local filesystem | Cloud Storage |
| SQLite | BigQuery analytics; managed transactional DB still needed for API state |
| CLI batch invocation | Pub/Sub-triggered Cloud Run worker / Dataflow |
| Local orchestration | Apache Beam / Dataflow |
| SQLite analytical queries | BigQuery SQL |
| Deterministic investigator | Gemini tool-calling over allowlisted read-only tools |
| Streamlit local view | Streamlit BigQuery / Looker Studio |
