
"""Load local SQLite pipeline and quality records into BigQuery.

Requires `pip install -e '.[gcp]'`, GOOGLE_APPLICATION_CREDENTIALS or ADC,
GOOGLE_CLOUD_PROJECT and GEOVISION_BQ_DATASET. Create tables using
sql/bigquery_warehouse.sql first.
"""
import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from geovision.db import connect
from geovision.cloud import BigQueryWarehouse

def _bounds_to_wkt(bounds_json):
    if not bounds_json: return None
    try:
        minx,miny,maxx,maxy=__import__("json").loads(bounds_json)
        return f"POLYGON(({minx} {miny},{maxx} {miny},{maxx} {maxy},{minx} {maxy},{minx} {miny}))"
    except Exception:
        return None

def main():
    wh=BigQueryWarehouse()
    with connect() as db:
        assets=[dict(x) for x in db.execute("SELECT * FROM assets")]
        runs=[dict(x) for x in db.execute("SELECT * FROM pipeline_runs")]
        quality=[dict(x) for x in db.execute("""SELECT q.*,a.provider,a.collection,a.region_id
          FROM quality_results q JOIN assets a USING(asset_id)""")]
    # One row per asset/run association; keep the local DB's evidence columns.
    run_by_id={r["run_id"]:r for r in runs}
    asset_by_id={a["asset_id"]:a for a in assets}
    fact_assets=[]
    for r in runs:
        for a in assets:
            if a["status"] not in ("PROCESSED","FAILED"): continue
            fact_assets.append({"run_id":r["run_id"],"asset_id":a["asset_id"],"provider":a["provider"],
              "collection":a["collection"],"region_id":a["region_id"],"acquired_at":a["acquired_at"],
              "started_at":r["started_at"],"status":a["status"],"asset_count":r["asset_count"],
              "success_count":r["success_count"],"failure_count":r["failure_count"],
              "duration_seconds":a["processing_seconds"],"width":a["width"],"height":a["height"],
              "band_count":a["band_count"],"crs":a["crs"],"nodata_ratio":a["nodata_ratio"],
              "source_uri":a["asset_uri"],"checksum":a["checksum"],"ingested_at":a["ingested_at"],
              "footprint": _bounds_to_wkt(a.get("bounds_json"))})
    quality_rows=[{k:v for k,v in q.items() if k in {"run_id","asset_id","provider","collection","region_id","rule_id","status","severity","observed_value","expected_value","message","checked_at","rule_version"}} for q in quality]
    if fact_assets: print(wh.insert_json("fact_asset_processing",fact_assets))
    if quality_rows: print(wh.insert_json("fact_quality_checks",quality_rows))
if __name__=="__main__": main()
