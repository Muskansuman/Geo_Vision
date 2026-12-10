
"""Apache Beam batch pipeline for metadata records (not raster pixel processing).

Run locally with DirectRunner:
  python -m geovision.beam_pipeline --input data/manifests/demo.json --output /tmp/geovision
Dataflow requires GCP project, staging/temp buckets and Beam GCP extras.
"""
import argparse, json, os
from pathlib import Path

def _transform(record):
    from .geospatial import inspect_raster
    from .ingestion import resolve_uri
    try:
        metadata = inspect_raster(resolve_uri(record["asset_uri"]))
        record.update(metadata)
        record["processing_status"] = "PROCESSED"
        return ("good", record)
    except Exception as exc:
        record["processing_status"] = "FAILED"
        record["error"] = f"{type(exc).__name__}: {exc}"
        return ("bad", record)

def run(input_path, output_prefix, runner="DirectRunner", project=None, region=None,
        temp_location=None, staging_location=None, bigquery_table=None, failed_bigquery_table=None):
    try:
        import apache_beam as beam
        from apache_beam.options.pipeline_options import PipelineOptions
    except ImportError as e:
        raise RuntimeError("Install Beam: pip install -e '.[beam]'") from e
    options = {"runner":runner}
    if project: options["project"]=project
    if region: options["region"]=region
    if temp_location: options["temp_location"]=temp_location
    if staging_location: options["staging_location"]=staging_location
    with beam.Pipeline(options=PipelineOptions([], **options)) as p:
        records = (p | "Read manifest" >> beam.io.ReadFromText(input_path)
                     | "Parse JSON" >> beam.Map(json.loads)
                     | "Inspect geospatial asset" >> beam.Map(_transform))
        good = records | "Select good" >> beam.Filter(lambda x:x[0]=="good") | "Good records" >> beam.Map(lambda x:json.dumps(x[1]))
        bad = records | "Select bad" >> beam.Filter(lambda x:x[0]=="bad") | "Bad records" >> beam.Map(lambda x:json.dumps(x[1]))
        if bigquery_table:
            schema = "asset_id:STRING,provider:STRING,collection:STRING,acquired_at:STRING,asset_uri:STRING,processing_status:STRING,width:INTEGER,height:INTEGER,band_count:INTEGER,crs:STRING,nodata_ratio:FLOAT,error:STRING"
            good_rows = good | "Good records for BigQuery" >> beam.Map(json.loads)
            good_rows | "Write processed to BigQuery" >> beam.io.WriteToBigQuery(
                bigquery_table, schema=schema,
                write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED)
        else:
            good | "Write good" >> beam.io.WriteToText(output_prefix+"_processed", file_name_suffix=".jsonl")
        if failed_bigquery_table:
            schema = "asset_id:STRING,provider:STRING,collection:STRING,acquired_at:STRING,asset_uri:STRING,processing_status:STRING,width:INTEGER,height:INTEGER,band_count:INTEGER,crs:STRING,nodata_ratio:FLOAT,error:STRING"
            bad_rows = bad | "Bad records for BigQuery" >> beam.Map(json.loads)
            bad_rows | "Write failures to BigQuery" >> beam.io.WriteToBigQuery(
                failed_bigquery_table, schema=schema,
                write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
                create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED)
        else:
            bad | "Write failed" >> beam.io.WriteToText(output_prefix+"_failed", file_name_suffix=".jsonl")
    return {"runner":runner,"output_prefix":output_prefix}

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True); ap.add_argument("--output",required=True)
    ap.add_argument("--runner",default=os.getenv("BEAM_RUNNER","DirectRunner"))
    ap.add_argument("--project",default=os.getenv("GOOGLE_CLOUD_PROJECT"))
    ap.add_argument("--region",default=os.getenv("GOOGLE_CLOUD_REGION"))
    ap.add_argument("--temp-location",default=os.getenv("BEAM_TEMP_LOCATION"))
    ap.add_argument("--staging-location",default=os.getenv("BEAM_STAGING_LOCATION"))
    ap.add_argument("--bigquery-table",default=os.getenv("BEAM_BIGQUERY_TABLE"))
    ap.add_argument("--failed-bigquery-table",default=os.getenv("BEAM_FAILED_BIGQUERY_TABLE"))
    a=ap.parse_args()
    print(json.dumps(run(a.input,a.output,a.runner,a.project,a.region,a.temp_location,a.staging_location,
                         a.bigquery_table,a.failed_bigquery_table),indent=2))
