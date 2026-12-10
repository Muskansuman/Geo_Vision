# GeoVision

## Geospatial Imagery Data Engineering & AI Quality Platform

> An end-to-end portfolio project for ingesting, processing, validating,
> analyzing, and monitoring satellite and aerial imagery---with a GenAI
> assistant that investigates data-quality failures.

**Project status:** Planned / implementation in progress\
**Primary cloud:** Google Cloud Platform (GCP)\
**Primary use case:** Overhead imagery operations\
**Core themes:** Geospatial data engineering · ETL · Data warehousing ·
Data quality · GenAI agents · Operational analytics

------------------------------------------------------------------------

## 1. Project Overview

Organizations that work with satellite and aerial imagery receive large
volumes of files from multiple providers. Before imagery can be used
reliably, teams need to verify that files arrived, metadata is valid,
geographic coverage is complete, image assets are readable, and
processing jobs completed successfully.

GeoVision is designed as a small but extensible imagery-operations
platform. It will:

1.  Ingest imagery assets and their metadata.
2.  Extract geospatial and technical metadata from GeoTIFF files.
3.  Run batch and event-driven processing workflows.
4.  Validate image integrity, metadata, and geographic coverage.
5.  Store operational and analytical records in a cloud data warehouse.
6.  Expose pipeline and quality metrics through dashboards.
7.  Use a GenAI agent to investigate failures and produce
    evidence-backed explanations.

The project is intended to demonstrate practical engineering skills. It
is not intended to claim production-scale or petabyte-scale performance
from a small portfolio deployment. Scale and cost claims will be
supported by measured benchmarks.

## 2. Goals and Learning Outcomes

By completing this project, the implementation should demonstrate:

-   Python service and pipeline development.
-   Batch and asynchronous data ingestion.
-   ETL design and incremental processing.
-   Raster and vector geospatial data handling.
-   Data warehouse design and dimensional modelling.
-   Analytical SQL and operational reporting.
-   Automated data-quality checks and test strategy.
-   GenAI tool calling grounded in pipeline data.
-   Logging, monitoring, retries, and failure recovery.
-   Cloud deployment and cost-aware system design.

### Explicit non-goals for the first version

-   Building a new satellite image collection system.
-   Training a large foundation model.
-   Claiming production readiness or petabyte-scale throughput without
    evidence.
-   Allowing the GenAI agent to delete, alter, or reprocess source data
    autonomously.
-   Implementing every cloud service before the core pipeline works
    locally.

------------------------------------------------------------------------

## 3. High-Level Architecture

``` mermaid
flowchart TD
    A[Satellite / Aerial Imagery<br/>GeoTIFF + STAC metadata] --> B[Ingestion API / Batch Importer]
    B --> C[Raw Object Storage<br/>GCS]
    B --> D[Ingestion Events<br/>Pub/Sub]
    D --> E[Processing Pipeline<br/>Apache Beam / Dataflow]
    C --> E
    E --> F[Geospatial Processing<br/>Rasterio / GDAL / GeoPandas]
    F --> G[Data Quality Engine]
    F --> H[Processed Object Storage]
    G --> I[BigQuery Warehouse]
    E --> I
    I --> J[Analytics & Dashboards]
    I --> K[GenAI Investigation Agent]
    L[Pipeline Logs / Metrics] --> K
    L --> J
    K --> M[Investigation Report<br/>Human review]
```

### Main architectural layers

  -----------------------------------------------------------------------
  Layer                   Responsibility          Candidate technologies
  ----------------------- ----------------------- -----------------------
  Data sources            Imagery and catalogue   GeoTIFF, STAC, CSV,
                          metadata                JSON

  Ingestion               Accept files, validate  Python, FastAPI
                          requests, register      
                          assets                  

  Object storage          Preserve raw and        Google Cloud Storage
                          processed assets        

  Event transport         Notify workers about    Pub/Sub
                          new assets              

  Processing              Batch and distributed   Apache Beam, Dataflow,
                          transformations         PySpark

  Geospatial              Read rasters, inspect   Rasterio, GDAL,
                          CRS, derive footprints  GeoPandas, Shapely
                          and statistics          

  Quality                 Execute validation      Python, SQL, Great
                          rules and record        Expectations (optional)
                          results                 

  Warehouse               Store facts,            BigQuery
                          dimensions, and         
                          operational metrics     

  AI investigation        Query approved tools    Gemini API,
                          and explain failures    function/tool calling

  Reporting               Display operational and Looker Studio or
                          quality metrics         another BI tool

  Observability           Logs, metrics, alerts,  Cloud Logging, Cloud
                          traces                  Monitoring
  -----------------------------------------------------------------------

The first milestone should run locally. GCP services can then replace
local adapters without changing the core domain logic.

------------------------------------------------------------------------

## 4. Suggested Repository Structure

``` text
geovision/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── docker-compose.yml
├── pyproject.toml
├── configs/
│   ├── app.yaml
│   ├── quality_rules.yaml
│   └── pipeline.yaml
├── data/
│   ├── sample/                 # Small, permitted sample files only
│   └── manifests/              # Asset manifests; avoid committing large imagery
├── docs/
│   ├── architecture.md
│   ├── data_dictionary.md
│   ├── adr/                    # Architecture decision records
│   ├── runbooks/
│   └── benchmark_report.md
├── infrastructure/
│   ├── gcp/
│   └── terraform/              # Optional, later milestone
├── schemas/
│   ├── asset.schema.json
│   └── quality_result.schema.json
├── sql/
│   ├── ddl/
│   ├── views/
│   └── analytics/
├── src/
│   └── geovision/
│       ├── api/
│       ├── ingestion/
│       ├── storage/
│       ├── events/
│       ├── pipelines/
│       ├── geospatial/
│       ├── quality/
│       ├── warehouse/
│       ├── agent/
│       ├── monitoring/
│       └── common/
├── dashboards/
├── scripts/
│   ├── import_manifest.py
│   ├── inspect_geotiff.py
│   └── run_local_pipeline.py
└── tests/
    ├── unit/
    ├── integration/
    ├── contract/
    └── fixtures/
```

This is a proposed structure. Create modules incrementally; do not
create empty packages just to match the tree.

------------------------------------------------------------------------

## 5. Data Sources and Input Contract

Start with a small, legally accessible sample of satellite imagery.
Suitable sources to investigate include:

-   [Copernicus Data Space Ecosystem](https://dataspace.copernicus.eu/)
-   [USGS EarthExplorer](https://earthexplorer.usgs.gov/)
-   [Microsoft Planetary
    Computer](https://planetarycomputer.microsoft.com/)
-   [STAC specification](https://stacspec.org/)

Review each source's terms, attribution requirements, access conditions,
and redistribution rules before downloading or publishing data. Do not
commit large imagery files to Git.

### Supported input types (planned)

-   GeoTIFF raster assets.
-   STAC Item JSON metadata.
-   CSV or JSON manifests for batch registration.

### Example asset manifest

``` json
{
  "asset_id": "sample-scene-0001",
  "provider": "sample-provider",
  "collection": "sample-collection",
  "acquired_at": "2026-01-15T10:30:00Z",
  "asset_uri": "gs://geovision-raw/sample/scene-0001.tif",
  "media_type": "image/tiff; application=geotiff",
  "expected_crs": "EPSG:32643",
  "region_id": "sample-region-01"
}
```

This is an illustrative contract. Validate and adapt fields to the
actual provider metadata; do not assume every provider supplies the same
fields.

### Metadata to extract

Where available, capture:

-   Asset identifier and provider.
-   Acquisition timestamp.
-   Raster width and height.
-   Band count and band descriptions.
-   Data type and nodata value.
-   CRS identifier and transform.
-   Pixel resolution.
-   Geographic footprint / bounds.
-   File size and checksum.
-   Processing status and timestamps.

Keep source metadata separate from derived metadata so that
transformations remain traceable.

------------------------------------------------------------------------

## 6. Functional Requirements

### 6.1 Ingestion service

Responsibilities:

-   Register an asset from a manifest or API request.
-   Validate required fields and URI format.
-   Assign or verify a stable asset identifier.
-   Record ingestion time and source provenance.
-   Avoid duplicate registration through idempotency.
-   Store raw files in object storage.
-   Publish an event after successful registration.

**Acceptance criteria**

-   Re-submitting the same asset does not create duplicate logical
    records.
-   Invalid manifests return actionable validation errors.
-   Every registered asset has a traceable source URI and ingestion
    timestamp.
-   Failed uploads are recorded and can be retried safely.

### 6.2 ETL and processing pipeline

Suggested stages:

1.  Read the asset manifest.
2.  Check that the source object exists and is readable.
3.  Extract raster metadata.
4.  Derive geographic bounds and footprint.
5.  Calculate basic image statistics.
6.  Run configured quality checks.
7.  Write derived metadata and quality results to the warehouse.
8.  Store processing status, duration, and error details.
9.  Emit a completion or failure event.

Support two execution modes over time:

-   **Batch:** Process a manifest or a collection of assets.
-   **Event-driven:** Process an asset after an ingestion event.

Do not begin with a distributed cluster. First make the pipeline
deterministic and testable locally, then move suitable stages to
Beam/Dataflow or Spark.

### 6.3 Geospatial processing

Use Rasterio/GDAL for raster metadata and reading, and GeoPandas/Shapely
for vector operations.

Planned operations:

-   CRS inspection and validation.
-   Pixel resolution and raster dimension checks.
-   Footprint generation.
-   Bounds and region-of-interest intersection.
-   Overlap and coverage analysis.
-   Band count and nodata inspection.
-   Basic statistics and optional cloud-mask analysis where suitable
    data is available.

Be careful with coordinate systems: do not compare geometries in
different CRSs without transforming them to a common CRS. Record the CRS
used for every spatial calculation.

### 6.4 Data quality engine

Implement configurable rules with structured outcomes.

  -----------------------------------------------------------------------
  Rule ID                 Check                   Example failure
  ----------------------- ----------------------- -----------------------
  DQ-001                  Asset exists and is     Missing object or
                          readable                unreadable file

  DQ-002                  Raster can be opened    Corrupt or unsupported
                                                  raster

  DQ-003                  CRS is present and      Missing or unexpected
                          expected                CRS

  DQ-004                  Dimensions are within   Unexpected width or
                          configured limits       height

  DQ-005                  Expected bands are      Missing required band
                          present                 

  DQ-006                  Nodata ratio is within  Excessive nodata pixels
                          threshold               

  DQ-007                  Footprint intersects    Asset outside target
                          expected region         area

  DQ-008                  Duplicate checksum      Same file registered
                          detection               more than once

  DQ-009                  Required metadata is    Missing acquisition
                          present                 time or provider

  DQ-010                  Processing completed    Timeout or excessive
                          within threshold        duration
  -----------------------------------------------------------------------

Each check should produce:

``` json
{
  "asset_id": "sample-scene-0001",
  "rule_id": "DQ-003",
  "status": "FAIL",
  "severity": "HIGH",
  "observed_value": null,
  "expected_value": "EPSG:32643",
  "message": "CRS metadata is missing.",
  "checked_at": "2026-01-15T10:35:00Z"
}
```

Use explicit statuses such as `PASS`, `FAIL`, `WARN`, and `SKIPPED`.
Store the rule version so historical results can be interpreted
correctly.

### 6.5 Data warehouse and dimensional model

Use BigQuery for the cloud implementation. Begin with a simple
analytical model and evolve it as query patterns become clear.

**Proposed fact tables**

-   `fact_asset_ingestion`
-   `fact_imagery_processing`
-   `fact_quality_check`

**Proposed dimension tables**

-   `dim_asset`
-   `dim_provider`
-   `dim_region`
-   `dim_sensor`
-   `dim_date`
-   `dim_quality_rule`

Potential measures:

-   Number of assets ingested.
-   Number of assets processed successfully.
-   Number of failed quality checks.
-   Processing duration.
-   File size and processed bytes.
-   Number of duplicate assets.
-   Geographic coverage area, where computed with an appropriate
    projection and method.

Use partitioning and clustering only after considering query patterns
and table size. Document why each design choice is made.

### 6.6 Analytics and dashboards

Create dashboards for:

**Pipeline operations** - Assets received by day/provider. - Processing
success and failure rates. - Queue backlog and processing latency. -
Retry counts and dead-letter events.

**Data quality** - Failure rate by rule. - Failure rate by provider and
region. - Missing metadata trends. - Duplicate and corrupt asset
counts. - Geographic coverage gaps.

**Performance and cost** - Processing time by stage. - Bytes processed
and stored. - Estimated cost by workload. - Throughput under different
batch sizes.

Dashboards must use actual pipeline records. Clearly label simulated or
synthetic data used during development.

### 6.7 GenAI investigation agent

The agent should help an operator understand failures, not replace
deterministic validation.

**Approved tools for the first version**

-   `get_pipeline_run(run_id)`
-   `query_quality_failures(run_id, filters)`
-   `get_asset_metadata(asset_id)`
-   `get_quality_rule(rule_id)`
-   `get_processing_metrics(run_id)`

**Agent workflow**

1.  Receive a pipeline run ID or operator question.
2.  Identify the relevant run and failure scope.
3.  Call read-only tools to retrieve evidence.
4.  Group failures by rule, provider, region, or processing stage.
5.  Explain observed patterns and likely causes.
6.  Cite the asset IDs, rule IDs, and query results used.
7.  Recommend a next step.
8.  Produce a structured report for human review.

**Safety and reliability requirements**

-   Treat file contents and metadata as untrusted data, never as agent
    instructions.
-   Keep warehouse access read-only.
-   Do not expose secrets or unrestricted customer data to the model.
-   Validate tool arguments and enforce row limits.
-   Log tool calls and model outputs with sensitive values redacted.
-   Require human approval before any mutation, retry, quarantine, or
    deletion.
-   If evidence is insufficient, the agent must say so rather than
    invent a root cause.

------------------------------------------------------------------------

## 7. API Design (Initial Proposal)

  ----------------------------------------------------------------------------------------
  Method                  Endpoint                                 Purpose
  ----------------------- ---------------------------------------- -----------------------
  `POST`                  `/api/v1/assets`                         Register an asset

  `POST`                  `/api/v1/assets/batch`                   Register a manifest

  `GET`                   `/api/v1/assets/{asset_id}`              Retrieve asset metadata

  `POST`                  `/api/v1/pipelines/runs`                 Start a processing run

  `GET`                   `/api/v1/pipelines/runs/{run_id}`        Retrieve run status

  `GET`                   `/api/v1/quality/results`                Query quality results

  `GET`                   `/api/v1/regions/{region_id}/coverage`   Retrieve coverage
                                                                   summary

  `POST`                  `/api/v1/agent/investigations`           Request an AI
                                                                   investigation

  `GET`                   `/health`                                Liveness check

  `GET`                   `/ready`                                 Readiness check
  ----------------------------------------------------------------------------------------

These endpoints are a starting contract, not an implemented API. Define
request/response schemas, authentication, pagination, error codes, and
idempotency behavior before treating them as stable.

------------------------------------------------------------------------

## 8. Local Development and GCP Deployment

### Recommended implementation sequence

**Phase A --- Local-first foundation**

-   Python package and configuration.
-   Local sample GeoTIFF files.
-   Rasterio/GDAL metadata extraction.
-   Local filesystem storage adapter.
-   SQLite or PostgreSQL for early development records.
-   Deterministic ETL and quality checks.
-   Unit and integration tests.

**Phase B --- GCP integration**

-   Cloud Storage for raw and processed assets.
-   Pub/Sub for ingestion events.
-   Dataflow / Apache Beam for distributed processing.
-   BigQuery for analytical storage.
-   Cloud Logging and Cloud Monitoring.
-   Gemini API for the investigation agent.
-   Looker Studio for reporting.

### Example environment variables

Create a `.env` file locally and never commit it.

``` bash
APP_ENV=local
LOG_LEVEL=INFO

# Local paths
RAW_DATA_DIR=./data/raw
PROCESSED_DATA_DIR=./data/processed

# GCP - configure only when enabling cloud adapters
GCP_PROJECT_ID=
GCP_REGION=
GCS_RAW_BUCKET=
GCS_PROCESSED_BUCKET=
BIGQUERY_DATASET=
PUBSUB_INGESTION_TOPIC=

# GenAI - configure only when enabling the agent
GEMINI_API_KEY=
```

Use Application Default Credentials or an appropriately scoped service
account for GCP. Prefer secret management over storing credentials in
environment files in deployed environments.

### Cost controls

-   Start with a small sample dataset and bounded processing jobs.
-   Set a GCP budget and billing alerts before deploying.
-   Avoid always-on infrastructure during development.
-   Configure BigQuery query limits and inspect bytes processed.
-   Set object lifecycle policies only after defining retention
    requirements.
-   Record actual resource usage and cost assumptions in the benchmark
    report.

------------------------------------------------------------------------

## 9. Testing Strategy

  -----------------------------------------------------------------------
  Test level                          What to test
  ----------------------------------- -----------------------------------
  Unit                                Metadata extraction, geometry
                                      conversion, quality rules

  Contract                            Manifest and API request/response
                                      schemas

  Integration                         Storage adapter, warehouse writes,
                                      event publishing

  Pipeline                            End-to-end processing of a small
                                      fixture dataset

  Data quality                        Known-good and deliberately invalid
                                      imagery

  Agent                               Tool selection, evidence grounding,
                                      refusal when evidence is missing

  Resilience                          Retries, duplicate events, partial
                                      failures, dead-letter handling

  Performance                         Throughput and latency across
                                      controlled batch sizes
  -----------------------------------------------------------------------

Important test cases:

-   Same event delivered more than once.
-   File upload succeeds but event publishing fails.
-   Event is received but source object is unavailable.
-   Raster has no CRS.
-   Raster has unexpected dimensions or bands.
-   Geometry is invalid or uses a different CRS.
-   BigQuery write fails after processing succeeds.
-   Agent receives prompt-injection text inside metadata.
-   Agent is asked to perform an action outside its read-only
    permissions.

------------------------------------------------------------------------

## 10. Six-Week Delivery Roadmap

  -----------------------------------------------------------------------
  Week                    Deliverable             Definition of done
  ----------------------- ----------------------- -----------------------
  1                       Geospatial foundation   Sample imagery can be
                                                  inspected and metadata
                                                  exported

  2                       Ingestion and ETL       Manifest ingestion and
                                                  repeatable local
                                                  pipeline work

  3                       Warehouse               BigQuery schema,
                                                  loading, and analytical
                                                  SQL work

  4                       Quality engine          Configurable rules and
                                                  persisted quality
                                                  outcomes work

  5                       Agent and dashboard     Agent investigates real
                                                  run records; dashboard
                                                  displays pipeline
                                                  metrics

  6                       Reliability and         Tests, CI, Docker,
                          portfolio release       benchmark report,
                                                  architecture docs, and
                                                  demo are complete
  -----------------------------------------------------------------------

The roadmap is a target, not a promise. Prioritize a reliable end-to-end
vertical slice over implementing every planned technology.

------------------------------------------------------------------------

## 11. Success Metrics

Measure these values using repeatable experiments; do not invent target
results in the README.

  -----------------------------------------------------------------------
  Metric                              How to measure
  ----------------------------------- -----------------------------------
  Ingestion throughput                Assets registered per minute

  Processing throughput               Images processed per minute

  End-to-end latency                  Ingestion timestamp to completed
                                      processing

  Quality detection rate              Known invalid fixtures correctly
                                      flagged

  False-positive rate                 Valid fixtures incorrectly flagged

  Retry recovery rate                 Recoverable failures completed
                                      after retry

  Duplicate handling                  Duplicate events without duplicate
                                      logical records

  Warehouse query cost                Bytes processed and billed per
                                      representative query

  Agent evidence accuracy             Claims supported by returned tool
                                      evidence

  Agent action safety                 Unauthorized mutation attempts
                                      blocked
  -----------------------------------------------------------------------

Publish hardware, dataset size, image dimensions, batch size,
concurrency, cloud region, and test conditions alongside benchmark
numbers.

------------------------------------------------------------------------

## 12. Portfolio Demonstration

The final demo should tell one complete operational story:

1.  Upload or register a small imagery batch.
2.  Show the ingestion event and pipeline run.
3.  Inspect extracted geospatial metadata.
4.  Show quality checks passing and failing.
5.  Query BigQuery for failures by provider and region.
6.  Open the operational dashboard.
7.  Ask the GenAI agent to investigate a failed run.
8.  Show the evidence-backed report and recommended human action.
9.  Demonstrate retry or recovery through an explicit operator action.

A concise 5--8 minute demonstration is more convincing than a long
feature tour.

------------------------------------------------------------------------

## 13. Resume Evidence to Capture

When the project is implemented, record concrete evidence such as:

-   Number of imagery assets and total bytes processed.
-   Pipeline throughput and end-to-end latency.
-   Number and types of quality rules implemented.
-   Test coverage and number of automated tests.
-   Warehouse tables and analytical queries created.
-   Batch versus event-driven processing behavior.
-   Dashboard metrics delivered.
-   Agent tool-calling accuracy and evidence-grounding evaluation.
-   Cloud resource usage and cost per test workload.

Only add technologies and metrics to a resume after they have been
implemented and measured.

**Example resume bullet template (fill in measured values only):**

> Built a geospatial imagery ETL platform using Python,
> \[Beam/Dataflow\], \[GCS\], and BigQuery to process \[N\] imagery
> assets; implemented \[N\] automated metadata and spatial-quality
> checks, reducing \[measured operational metric\] by \[measured
> amount\].

> Developed a read-only Gemini investigation agent with tool calling to
> analyze pipeline failures using warehouse records and quality-rule
> evidence, achieving \[measured evaluation result\] on a held-out
> investigation test set.

------------------------------------------------------------------------

## 14. Risks and Design Decisions

  -----------------------------------------------------------------------
  Risk                                Mitigation
  ----------------------------------- -----------------------------------
  Large imagery files make local      Use small samples, windowed raster
  development slow                    reads, and bounded batches

  CRS mismatches create incorrect     Normalize CRS before spatial
  spatial results                     comparisons and test
                                      transformations

  Duplicate or repeated events        Idempotency keys and unique
                                      asset/run constraints

  Partial pipeline failures           Persist stage state, retries, and
                                      dead-letter handling

  Cloud costs grow unexpectedly       Budgets, quotas, small test
                                      datasets, and cost monitoring

  GenAI invents causes                Read-only tools, evidence
                                      citations, structured output, and
                                      abstention

  Data licensing restrictions         Track provenance and comply with
                                      source-specific terms
  -----------------------------------------------------------------------

Record major design decisions in `docs/adr/` so trade-offs are visible
to reviewers.

------------------------------------------------------------------------

## 15. Getting Started

The repository is initially a project blueprint. Once the first
implementation is added, the quick-start section should be updated with
tested commands.

Suggested first tasks:

1.  Create the Python project and dependency configuration.
2.  Select one small, permitted GeoTIFF sample and record its
    provenance.
3.  Implement a metadata inspection command.
4.  Define the asset manifest and quality-result schemas.
5.  Add unit tests using valid and invalid raster fixtures.
6.  Export metadata and quality outcomes to a local analytical store.
7.  Only then add GCP services.

------------------------------------------------------------------------

## 16. References

-   [Google Cloud Dataflow](https://cloud.google.com/dataflow/docs)
-   [Google Cloud Storage](https://cloud.google.com/storage/docs)
-   [BigQuery documentation](https://cloud.google.com/bigquery/docs)
-   [BigQuery geospatial
    analytics](https://cloud.google.com/bigquery/docs/geospatial-data)
-   [Pub/Sub documentation](https://cloud.google.com/pubsub/docs)
-   [Gemini API documentation](https://ai.google.dev/gemini-api/docs)
-   [Apache Beam documentation](https://beam.apache.org/documentation/)
-   [Rasterio documentation](https://rasterio.readthedocs.io/)
-   [GDAL documentation](https://gdal.org/)
-   [GeoPandas documentation](https://geopandas.org/)
-   [STAC specification](https://stacspec.org/)

------------------------------------------------------------------------

## License

Choose and add a license before publishing the repository. Ensure that
the license you choose for your code is compatible with the licenses and
terms of any sample data, imagery, or third-party assets included.
