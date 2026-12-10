from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .db import init_db, connect
from .models import AssetManifest, InvestigationRequest
from .ingestion import register_asset
from .pipeline import run_pipeline
from .agent import investigate

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(title="GeoVision API", version="0.1.0",
              description="Local-first geospatial imagery ingestion, quality and investigation API.",
              lifespan=lifespan)

@app.get("/health")
def health(): return {"status":"ok"}

@app.get("/ready")
def ready():
    try:
        with connect() as conn: conn.execute("SELECT 1")
        return {"status":"ready"}
    except Exception as exc: raise HTTPException(503,str(exc))

@app.post("/api/v1/assets")
def create_asset(manifest: AssetManifest):
    try: return register_asset(manifest)
    except Exception as exc: raise HTTPException(400,str(exc))

@app.get("/api/v1/assets/{asset_id}")
def get_asset(asset_id: str):
    with connect() as conn: row=conn.execute("SELECT * FROM assets WHERE asset_id=?",(asset_id,)).fetchone()
    if not row: raise HTTPException(404,"asset not found")
    return dict(row)

@app.post("/api/v1/pipelines/runs")
def create_run():
    try: return run_pipeline()
    except Exception as exc: raise HTTPException(500,str(exc))

@app.get("/api/v1/pipelines/runs/{run_id}")
def get_run(run_id: str):
    with connect() as conn: row=conn.execute("SELECT * FROM pipeline_runs WHERE run_id=?",(run_id,)).fetchone()
    if not row: raise HTTPException(404,"run not found")
    return dict(row)

@app.get("/api/v1/quality/results")
def quality_results(run_id: str):
    with connect() as conn: rows=conn.execute("SELECT * FROM quality_results WHERE run_id=? ORDER BY asset_id,rule_id",(run_id,)).fetchall()
    return [dict(x) for x in rows]

@app.post("/api/v1/agent/investigations")
def create_investigation(req: InvestigationRequest):
    result=investigate(req.run_id)
    if "error" in result: raise HTTPException(404,result["error"])
    return result
