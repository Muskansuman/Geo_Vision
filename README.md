# GeoVision — Geospatial Imagery Data Engineering & AI Quality Platform

GeoVision is an extensible portfolio project for ingesting imagery, extracting geospatial metadata, validating quality, storing analytical records, and investigating operational failures.

**This repository now contains a runnable local implementation plus optional GCP, Apache Beam, BigQuery, Gemini, dashboard, Docker and Terraform integrations.** Cloud deployment is scaffolded but has not been applied to a real GCP account; no cloud execution or cloud cost claims are made.

## Implemented capabilities

### Local core
- Manifest registration, SHA-256 checksums and idempotency.
- Rasterio GeoTIFF inspection and windowed nodata statistics.
- SQLite operational store and FastAPI endpoints.
- 14 quality rules (DQ-001 to DQ-014).
- Actual per-asset processing duration and pipeline duration.
- Read-only evidence-based investigator.
- Reproducible synthetic GeoTIFF fixtures and pytest tests.

### Cloud and analytics extensions
- GCS upload/download adapter and Pub/Sub event publisher.
- GCS object-finalize notification infrastructure in Terraform.
- Apache Beam batch metadata pipeline (DirectRunner / DataflowRunner).
- BigQuery dimensional/fact schema and analytical views.
- Local SQLite-to-BigQuery loader.
- Gemini investigation agent with three allowlisted read-only BigQuery tools.
- Streamlit dashboard for local SQLite or BigQuery.
- Docker and Docker Compose.
- GitHub Actions CI workflow.
- Terraform for private GCS buckets, Pub/Sub topic/subscription/DLQ and BigQuery dataset.

## Quick start — local mode

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'

python scripts/create_demo_data.py
geovision init
geovision import-manifest data/manifests/demo.json
geovision run
pytest
```

Run API:

```bash
uvicorn geovision.api:app --reload
```

Open `http://127.0.0.1:8000/docs`.

Run dashboard:

```bash
pip install -e '.[dashboard]'
streamlit run dashboards/streamlit_app.py
```

Run with Docker:

```bash
docker compose up --build
```

- API: `http://localhost:8000/docs`
- Dashboard: `http://localhost:8501`

## Quality rules

| Rule | Description |
|---|---|
| DQ-001 | Source file exists |
| DQ-002 | Raster is readable |
| DQ-003 | CRS is present and matches expectation |
| DQ-004 | Raster dimensions meet minimum |
| DQ-005 | At least one band exists |
| DQ-006 | Nodata ratio is within threshold |
| DQ-007 | Footprint intersects configured ROI |
| DQ-008 | SHA-256 checksum is unique in evaluated batch |
| DQ-009 | Required manifest metadata exists |
| DQ-010 | Processing duration meets SLA |
| DQ-011 | Explicit coverage-completeness evidence is true |
| DQ-012 | Bounding-box footprint overlap screening |
| DQ-013 | Acquisition cadence has no excessive temporal gap |
| DQ-014 | Band count is consistent within a collection |

Rules requiring external expected-state evidence (ROI, expected coverage tiles, overlap policy) are skipped when that evidence is unavailable. Bounding-box overlap is a screening signal, not a claim that overlap is always invalid.

## Run Apache Beam locally

Install Beam:

```bash
pip install -e '.[beam]'
python -m geovision.beam_pipeline \
  --input data/manifests/demo.json \
  --output /tmp/geovision-demo \
  --runner DirectRunner
```

For Dataflow, pass `--runner DataflowRunner`, `--project`, `--region`, `--temp-location` and `--staging-location`. The Beam vertical slice reads manifest records, inspects referenced rasters and writes processed/failed JSONL outputs. BigQuery loading is provided separately through the warehouse loader and schema.

## GCP setup

Install cloud dependencies:

```bash
pip install -e '.[gcp,beam,genai,dashboard]'
gcloud auth application-default login
cp infrastructure/terraform/terraform.tfvars.example infrastructure/terraform/terraform.tfvars
# Edit project_id, then:
cd infrastructure/terraform
terraform init
terraform plan
terraform apply
```

Terraform provisions:
- Private raw and processed GCS buckets.
- GCS object-finalize notification to Pub/Sub.
- Pub/Sub processing subscription with retries and dead-letter topic.
- BigQuery dataset.
- Required Google APIs.

**Cloud costs may apply.** Review IAM, region, retention and lifecycle settings before applying. This does not deploy a Cloud Run subscriber or Dataflow job automatically.

Create warehouse tables:

1. Open `sql/bigquery_warehouse.sql`.
2. Replace `PROJECT_ID` and `DATASET_ID`.
3. Execute using BigQuery SQL.

Upload a file and publish an event:

```python
from geovision.cloud import GCSStorage, PubSubEvents

stored = GCSStorage().upload_file(
    "data/sample/valid_scene.tif",
    "demo/valid_scene.tif"
)
event = PubSubEvents().publish_asset_event(
    "demo-valid-001",
    stored["uri"]
)
print(stored, event)
```

Note: Terraform also creates a native GCS OBJECT_FINALIZE notification. The explicit publisher above is useful for application-originated asset events; avoid publishing duplicate events for the same upload in production.

Load local records into BigQuery:

```bash
python scripts/load_demo_to_bigquery.py
```

The script expects BigQuery tables to exist and Application Default Credentials to be configured.

## Gemini investigation assistant

Set `GEMINI_API_KEY` and `GEOVISION_BQ_DATASET` in your environment. The Gemini integration exposes only these read-only functions:

- `get_quality_failures(days)`
- `get_provider_quality(days)`
- `get_recent_pipeline_runs(limit)`

Example:

```python
from geovision.gemini_agent import ask_gemini

report = ask_gemini("Which quality rules failed most in the last week?")
print(report["answer"])
print(report["evidence"])
```

The model cannot execute arbitrary SQL or write to the warehouse. Tool outputs are returned as evidence. Treat the assistant's root-cause suggestions as hypotheses until independently verified.

## API endpoints

- `GET /health`
- `GET /ready`
- `POST /api/v1/assets`
- `GET /api/v1/assets/{asset_id}`
- `POST /api/v1/pipelines/runs`
- `GET /api/v1/pipelines/runs/{run_id}`
- `GET /api/v1/quality/results?run_id=...`
- `POST /api/v1/agent/investigations`

## Measured local demo results

Latest local validation: **8 pytest tests passed**. The latest synthetic run processed 4/4 assets in approximately **38.34 ms** and recorded 56 quality evaluations across 14 rules. See `results/README.md`, `results/demo_run.json`, `results/quality_summary.json`, and `results/test_results.txt`. The checked-in run uses four small synthetic GeoTIFFs and is not representative of production imagery throughput.

## Repository map

```text
src/geovision/          local core, GCP adapters, Beam and Gemini modules
data/manifests/         sample manifest
data/sample/            four generated GeoTIFF fixtures
tests/                  unit and API tests
sql/                    BigQuery DDL, views and analytical SQL
dashboards/             Streamlit operations dashboard
infrastructure/terraform GCP resources
docs/                   architecture, quality rules and deployment notes
results/                measured local run evidence
.github/workflows/      CI
```

## Known limitations and next engineering tasks

- Configure ROI polygons/expected coverage grids per region before treating DQ-007 and DQ-011 as operationally complete.
- DQ-012 uses bounding-box overlap; add exact footprint geometry and per-collection overlap policy.
- Add a Pub/Sub push consumer/Cloud Run worker and explicit dead-letter subscription/alerting.
- Extend Beam output sinks to write directly to BigQuery for a fully managed Dataflow deployment.
- Add Cloud Run deployment, IAM service accounts, Secret Manager, Cloud Logging/Monitoring and Terraform state management.
- Add integration tests using GCP emulators or isolated cloud test projects.
- Evaluate Gemini with a held-out question/evidence set, prompt-injection tests and answer-grounding metrics.

See `docs/gcp_deployment.md`, `docs/quality_rules.md`, `docs/architecture.md` and `docs/benchmark_report.md`.
