# Measured local demo results

- Run ID: `3fe74c7a-279c-4ec7-9e16-88eaf06cb13c`
- Run status: **COMPLETED**
- Assets registered and processed: **4**
- Pipeline execution successes: **4**
- Pipeline execution failures: **0**
- Pipeline duration measured by `time.perf_counter`: **45.48 ms**
- Quality checks executed: **24**
- Quality failures intentionally detected: **3**
- Pytest: **[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[33m                                                                    [100%][0m**

## Injected quality defects detected
- DQ-003: missing CRS — `demo-no-crs-002`
- DQ-004: raster smaller than 32×32 — `demo-small-004`
- DQ-006: nodata ratio above 20% — `demo-nodata-003`

All four files were readable GeoTIFFs, so pipeline execution itself succeeded for all four. Quality failures are separate from processing failures by design. The benchmark uses tiny synthetic rasters on the current execution host; do not generalize this latency to larger imagery or production infrastructure.

## Reproduction

From the repository root: `python scripts/create_demo_data.py`, `geovision init`,
`geovision import-manifest data/manifests/demo.json`, `geovision run`, `pytest`.

## Scope and limitations

This is a local synthetic benchmark, not satellite-provider data, a cloud benchmark,
or a production throughput claim. GCS, Pub/Sub, Dataflow, BigQuery, Gemini, and
Looker are not integrated in this first implementation. The investigation report
is deterministic and read-only, not an LLM-agent evaluation.
