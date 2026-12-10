from geovision.quality_advanced import evaluate_advanced

def test_duplicate_checksum_and_roi():
    assets = [
      {"asset_id":"a","asset_uri":"a.tif","provider":"p","acquired_at":"2026-01-01T00:00:00Z","expected_crs":"EPSG:4326",
       "checksum":"same","bounds":[0,0,2,2],"processing_seconds":0.1,"coverage_complete":True,"collection":"c","band_count":3},
      {"asset_id":"b","asset_uri":"b.tif","provider":"p","acquired_at":"2026-01-03T00:00:00Z","expected_crs":"EPSG:4326",
       "checksum":"same","bounds":[1,1,3,3],"processing_seconds":3.0,"coverage_complete":False,"collection":"c","band_count":4}
    ]
    results=evaluate_advanced(assets,roi=[0,0,5,5],temporal_cadence_days=1,sla_seconds=1)
    get=lambda aid,rule: next(x for x in results if x["asset_id"]==aid and x["rule_id"]==rule)
    assert get("b","DQ-008")["status"]=="FAIL"
    assert get("b","DQ-007")["status"]=="PASS"
    assert get("b","DQ-010")["status"]=="FAIL"
    assert get("b","DQ-011")["status"]=="FAIL"
    assert get("b","DQ-012")["status"]=="FAIL"
    assert get("b","DQ-013")["status"]=="FAIL"
    assert get("b","DQ-014")["status"]=="FAIL"

def test_missing_evidence_is_skipped():
    results=evaluate_advanced([{"asset_id":"x"}])
    assert {x["status"] for x in results if x["rule_id"] in {"DQ-007","DQ-008","DQ-010","DQ-011","DQ-013"}} == {"SKIPPED"}
