from .db import connect

def investigate(run_id, db_path=None):
    """Read-only, evidence-grounded investigation. No model or mutation tools."""
    with connect(db_path) as conn:
        run = conn.execute("SELECT * FROM pipeline_runs WHERE run_id=?", (run_id,)).fetchone()
        if not run: return {"error":"run_id not found","run_id":run_id}
        failures = conn.execute("""SELECT asset_id,rule_id,status,severity,observed_value,expected_value,message
          FROM quality_results WHERE run_id=? AND status='FAIL' ORDER BY rule_id,asset_id""",(run_id,)).fetchall()
        counts = conn.execute("""SELECT rule_id,COUNT(*) AS failure_count FROM quality_results
          WHERE run_id=? AND status='FAIL' GROUP BY rule_id ORDER BY failure_count DESC""",(run_id,)).fetchall()
    evidence = [dict(x) for x in failures]
    grouped = [dict(x) for x in counts]
    recommendations = []
    for item in grouped:
        if item["rule_id"] == "DQ-003":
            recommendations.append("Inspect provider CRS metadata and confirm the expected coordinate reference system before downstream spatial analysis.")
        elif item["rule_id"] == "DQ-006":
            recommendations.append("Review nodata masks and acquisition/processing footprint; confirm whether the configured nodata threshold is appropriate.")
        elif item["rule_id"] == "DQ-004":
            recommendations.append("Check provider export settings and the minimum spatial resolution requirement.")
    if not recommendations:
        recommendations.append("No failed quality checks were recorded; review warnings and skipped checks before release.")
    return {"run_id":run_id,"summary":f"{len(evidence)} failed quality checks across {len({x['asset_id'] for x in evidence})} assets.",
            "failure_groups":grouped,"evidence":evidence,"recommendations":recommendations,
            "limitations":"Recommendations are rule-based hypotheses, not verified root causes. All evidence is retrieved read-only from the local database."}
