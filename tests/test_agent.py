from geovision.db import init_db, connect
from geovision.agent import investigate

def test_investigation_is_evidence_backed(tmp_path):
    db = tmp_path / "agent.db"
    init_db(db)
    with connect(db) as conn:
        conn.execute("INSERT INTO pipeline_runs(run_id,started_at,status,asset_count) VALUES('r1','now','COMPLETED',1)")
        conn.execute("INSERT INTO assets(asset_id,provider,asset_uri,ingested_at) VALUES('a1','p','./x','now')")
        conn.execute("""INSERT INTO quality_results(run_id,asset_id,rule_id,status,severity,message,checked_at)
                        VALUES('r1','a1','DQ-003','FAIL','HIGH','CRS missing','now')""")
    report = investigate("r1", db)
    assert report["evidence"][0]["asset_id"] == "a1"
    assert report["evidence"][0]["rule_id"] == "DQ-003"
    assert "root causes" in report["limitations"]
