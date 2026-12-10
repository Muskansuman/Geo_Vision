
"""Local SQLite / optional BigQuery operations dashboard.
Run: streamlit run dashboards/streamlit_app.py
"""
import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import streamlit as st
import pandas as pd
from geovision.db import connect

st.set_page_config(page_title="GeoVision Operations",layout="wide")
st.title("GeoVision | Imagery Operations")
st.caption("Operational monitoring for ingestion, processing and quality outcomes.")
mode=st.sidebar.selectbox("Data source",["Local SQLite","BigQuery"])
if mode=="Local SQLite":
    with connect() as db:
        assets=pd.read_sql_query("SELECT * FROM assets",db)
        runs=pd.read_sql_query("SELECT * FROM pipeline_runs",db)
        quality=pd.read_sql_query("SELECT * FROM quality_results",db)
else:
    try:
        from google.cloud import bigquery
        client=bigquery.Client()
        project=client.project; dataset=os.environ["GEOVISION_BQ_DATASET"]
        assets=client.query(f"SELECT * FROM `{project}.{dataset}.fact_asset_processing`").to_dataframe()
        runs=assets[["run_id","started_at","status","asset_count","success_count","failure_count","duration_seconds"]].drop_duplicates()
        quality=client.query(f"SELECT * FROM `{project}.{dataset}.fact_quality_checks`").to_dataframe()
    except Exception as e:
        st.error(f"BigQuery connection failed: {e}")
        st.stop()

c1,c2,c3,c4=st.columns(4)
c1.metric("Assets",len(assets))
c2.metric("Pipeline runs",len(runs))
failed=int((quality.status=="FAIL").sum()) if not quality.empty else 0
c3.metric("Quality failures",failed)
c4.metric("Processing failures",int((assets.status=="FAILED").sum()) if not assets.empty and "status" in assets else 0)

if not quality.empty:
    st.subheader("Quality failures by rule")
    failures=quality[quality.status=="FAIL"].groupby("rule_id").size().reset_index(name="failures")
    st.bar_chart(failures.set_index("rule_id"))
    st.subheader("Quality status")
    st.bar_chart(quality.groupby("status").size())
if not assets.empty and "provider" in assets:
    st.subheader("Provider performance")
    provider=assets.groupby("provider").agg(assets=("asset_id","nunique"),processing_failures=("status",lambda x:(x=="FAILED").sum())).reset_index()
    st.dataframe(provider,use_container_width=True)
if not runs.empty:
    st.subheader("Recent pipeline runs")
    st.dataframe(runs.sort_values("started_at",ascending=False),use_container_width=True)
st.caption("This dashboard reports observed records; it does not infer live status or geographic completeness.")
