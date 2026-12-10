import json, time, uuid
from pathlib import Path
from .db import connect, init_db
from .geospatial import inspect_raster
from .quality import evaluate
from .ingestion import resolve_uri
from .models import utcnow
from .quality_advanced import evaluate_advanced

def run_pipeline(db_path=None, asset_ids=None):
    init_db(db_path)
    run_id = str(uuid.uuid4())
    started = time.perf_counter()
    with connect(db_path) as conn:
        if asset_ids:
            marks = ",".join("?" for _ in asset_ids)
            assets = conn.execute(f"SELECT * FROM assets WHERE asset_id IN ({marks})", asset_ids).fetchall()
        else:
            assets = conn.execute("SELECT * FROM assets ORDER BY ingested_at").fetchall()
        conn.execute("INSERT INTO pipeline_runs(run_id,started_at,status,asset_count) VALUES(?,?,?,?)",
                     (run_id, utcnow(), "RUNNING", len(assets)))
    successes = failures = 0
    for row in assets:
        asset = dict(row)
        asset_started = time.perf_counter()
        metadata, error = None, None
        try:
            metadata = inspect_raster(resolve_uri(asset["asset_uri"]))
            results = evaluate(asset, metadata)
            status = "PROCESSED"
            successes += 1
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            results = evaluate(asset, None)
            status = "FAILED"
            failures += 1
        asset_duration = time.perf_counter() - asset_started
        with connect(db_path) as conn:
            if metadata:
                conn.execute("""UPDATE assets SET status=?,width=?,height=?,band_count=?,crs=?,bounds_json=?,nodata_ratio=?,processing_seconds=?,error=NULL WHERE asset_id=?""",
                    (status, metadata["width"], metadata["height"], metadata["band_count"], metadata["crs"],
                     json.dumps(metadata["bounds_wgs84"]), metadata["nodata_ratio"], asset_duration, asset["asset_id"]))
            else:
                conn.execute("UPDATE assets SET status=?,error=? WHERE asset_id=?", (status,error,asset["asset_id"]))
            for r in results:
                conn.execute("""INSERT INTO quality_results(run_id,asset_id,rule_id,status,severity,observed_value,expected_value,message,checked_at,rule_version)
                VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (run_id,r["asset_id"],r["rule_id"],r["status"],r["severity"],r["observed_value"],r["expected_value"],r["message"],r["checked_at"],r["rule_version"]))
    # Collection-level checks use WGS84 bounds from the raster inspection step.
    selected_ids = [dict(x)["asset_id"] for x in assets]
    with connect(db_path) as conn:
        if selected_ids:
            marks = ",".join("?" for _ in selected_ids)
            processed_assets = [dict(x) for x in conn.execute(
                f"SELECT * FROM assets WHERE asset_id IN ({marks})", selected_ids).fetchall()]
        else:
            processed_assets = []
    advanced_input = []
    for a in processed_assets:
        try:
            bounds = json.loads(a["bounds_json"]) if a.get("bounds_json") else None
        except Exception:
            bounds = None
        advanced_input.append({**a, "bounds": bounds})
    advanced_results = evaluate_advanced(advanced_input)
    with connect(db_path) as conn:
        for r in advanced_results:
            conn.execute("""INSERT INTO quality_results(run_id,asset_id,rule_id,status,severity,observed_value,expected_value,message,checked_at,rule_version)
            VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (run_id,r["asset_id"],r["rule_id"],r["status"],r["severity"],r["observed_value"],r["expected_value"],r["message"],r["checked_at"],r["rule_version"]))
    duration = time.perf_counter() - started
    with connect(db_path) as conn:
        conn.execute("""UPDATE pipeline_runs SET completed_at=?,status=?,success_count=?,failure_count=?,duration_seconds=? WHERE run_id=?""",
                     (utcnow(), "COMPLETED" if failures == 0 else "COMPLETED_WITH_ERRORS", successes, failures, duration, run_id))
    return {"run_id":run_id,"asset_count":len(assets),"success_count":successes,
            "failure_count":failures,"duration_seconds":duration}
