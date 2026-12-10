# GCP deployment path

1. Install cloud extras: `pip install -e '.[gcp,beam,genai,dashboard]'`.
2. Authenticate using Application Default Credentials; never commit service-account keys.
3. Provision resources from `infrastructure/terraform`.
4. Create BigQuery tables with `sql/bigquery_warehouse.sql` after replacing project/dataset placeholders.
5. Upload imagery with `GCSStorage.upload_file`, then publish an event with `PubSubEvents.publish_asset_event`.
6. Run `python -m geovision.beam_pipeline --input gs://BUCKET/manifest.jsonl --output gs://BUCKET/results/run --runner DataflowRunner --project PROJECT --region asia-south1 --temp-location gs://BUCKET/temp --staging-location gs://BUCKET/staging`.
7. Load local run evidence with `python scripts/load_demo_to_bigquery.py`; production Dataflow output should be mapped into the same warehouse schema.
8. Launch dashboard with `streamlit run dashboards/streamlit_app.py`.
9. Configure `GEMINI_API_KEY`, then call `ask_gemini(question)` from `geovision.gemini_agent`.

## Important deployment notes

- The Beam example reads newline-delimited JSON manifests and inspects each referenced raster. Use GCS URIs accessible to the Dataflow worker identity.
- Configure worker service accounts with least privilege: read raw objects, write processed outputs, publish/consume only required Pub/Sub topics, and write only target BigQuery datasets.
- The Terraform subscription includes retry and dead-letter configuration. Add a dead-letter subscription and alerting in a real deployment.
- The Gemini agent exposes only fixed read-only BigQuery query functions. It is not permitted to generate or execute arbitrary SQL.
- Cloud resources, Dataflow workers, BigQuery storage/query and Gemini API calls can incur charges. Start with tiny fixtures and destroy resources when finished.
