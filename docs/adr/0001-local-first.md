# ADR 0001: Local-first vertical slice

**Status:** Accepted

## Decision
Implement and validate the domain model, raster inspection and deterministic quality rules locally before provisioning cloud resources.

## Rationale
This keeps iteration inexpensive, makes unit tests deterministic, and avoids coupling core business rules to cloud SDKs. GCP integrations are optional adapters.

## Consequences
The current cloud deployment requires additional worker orchestration and managed transactional state before it is an end-to-end production system. Cloud infrastructure is provisionable but has not been applied or measured.
