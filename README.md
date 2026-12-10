# GeoVision — Geospatial Imagery Data Engineering & AI Quality Platform

A runnable, local-first implementation of the supplied GeoVision blueprint. It ingests GeoTIFF manifests, extracts raster metadata, executes deterministic quality checks, persists operational records in SQLite, exposes a FastAPI service, and generates a read-only evidence-backed investigation report.

> **Results are real execution results on a synthetic four-scene demo dataset.** They are not satellite-provider data, GCP benchmarks, production-scale claims, or Gemini-agent evaluation results.

## Implemented in this repository

- Manifest registration with stable asset IDs and idempotent duplicate handling.
- SHA-256 checksum and file-size capture for local files.
- Rasterio metadata extraction: dimensions, bands, dtype, CRS, transform, resolution, bounds, nodata ratio.
- Six quality checks: DQ-001 through DQ-006.
- Pipeline run and per-check persistence in SQLite.
- Read-only investigation endpoint/CLI with cited asset/rule evidence.
- FastAPI endpoints and pytest coverage.
- Reproducible synthetic GeoTIFF fixtures and benchmark outputs.

## Quick start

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

The manifest paths are relative to the repository root. Run commands from the repository root.

## API

```bash
uvicorn geovision.api:app --reload
```

Open `http://127.0.0.1:8000/docs`.

- `GET /health`, `GET /ready`
- `POST /api/v1/assets`
- `GET /api/v1/assets/{asset_id}`
- `POST /api/v1/pipelines/runs`
- `GET /api/v1/pipelines/runs/{run_id}`
- `GET /api/v1/quality/results?run_id=...`
- `POST /api/v1/agent/investigations`

## Demo workflow

1. Generate four controlled GeoTIFFs.
2. Import `data/manifests/demo.json`.
3. Execute the pipeline.
4. Inspect the run and quality summary under `results/`.
5. Run `geovision investigate <RUN_ID>` for evidence-backed diagnosis.

## Expected demo interpretation

| Scene | Injected condition | Expected quality outcome |
|---|---|---|
| `valid_scene.tif` | Valid CRS, dimensions, low nodata | Pass core checks |
| `missing_crs.tif` | CRS deliberately omitted | DQ-003 fails |
| `high_nodata.tif` | 55% nodata pixels | DQ-006 fails |
| `small_scene.tif` | 16×16 pixels | DQ-004 fails |

Actual outputs are saved in `results/`. Timing is machine-dependent. The executed sample run processed 4/4 files in 45.48 ms on this host; it detected the three deliberately injected quality defects (missing CRS, undersized raster, high nodata). Six automated tests pass.

## Project structure

```text
src/geovision/       API, ingestion, raster inspection, quality, pipeline, agent
scripts/             deterministic demo data generator
data/manifests/      demo asset manifest
tests/               unit and API tests
sql/                 starter analytical queries
configs/             quality thresholds and rule IDs
docs/                benchmark scope and limitations
results/             measured demo outputs
```

## Architecture decisions

- **Local-first:** SQLite/filesystem keep the first vertical slice inexpensive and reproducible.
- **Rasterio:** provides GDAL-backed GeoTIFF inspection and windowed nodata counting.
- **Deterministic quality rules:** hard validation remains independent of GenAI.
- **Read-only investigation:** the assistant reports observed failures and possible next steps; it cannot mutate assets or trigger retries.
- **Cloud adapters deferred:** interfaces and domain logic should be stabilized before adding GCS, Pub/Sub, Dataflow, BigQuery, Gemini, and Looker.

## Security and operational notes

- Treat imagery metadata and file contents as untrusted input.
- Do not expose credentials in manifests or commit `.env`.
- Remote `gs://` and HTTPS asset ingestion is intentionally not implemented in local mode.
- The investigation component is rule-based, not a Gemini integration.
- Do not publish source imagery without checking its license and attribution terms.

## Next milestones

1. Add DQ-007 region intersection, DQ-008 cross-asset checksum duplicate detection, DQ-009 required metadata, and DQ-010 processing SLA.
2. Add PostgreSQL and object-storage adapters.
3. Add event-driven processing with Pub/Sub.
4. Add BigQuery dimensional tables and dashboard.
5. Integrate Gemini function calling over the existing read-only investigation tools, with a held-out evaluation set and prompt-injection tests.
6. Add CI, coverage reporting, Docker deployment, and measured cloud cost/throughput.

See `docs/benchmark_report.md` and `results/` for the reproducible demo evidence.
