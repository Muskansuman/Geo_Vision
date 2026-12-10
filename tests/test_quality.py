from geovision.quality import evaluate

def make_asset(tmp_path):
    f = tmp_path / "a.tif"
    f.write_bytes(b"fixture")
    return {"asset_id": "a", "asset_uri": str(f), "expected_crs": "EPSG:32643"}

def test_quality_detects_missing_crs(tmp_path):
    meta = {"crs": None, "width": 128, "height": 128, "band_count": 3, "nodata_ratio": 0.0}
    results = evaluate(make_asset(tmp_path), meta)
    assert next(x for x in results if x["rule_id"] == "DQ-003")["status"] == "FAIL"

def test_quality_detects_nodata(tmp_path):
    meta = {"crs": "EPSG:32643", "width": 128, "height": 128, "band_count": 3, "nodata_ratio": 0.7}
    results = evaluate(make_asset(tmp_path), meta)
    assert next(x for x in results if x["rule_id"] == "DQ-006")["status"] == "FAIL"

def test_quality_passes_good_asset(tmp_path):
    meta = {"crs": "EPSG:32643", "width": 128, "height": 128, "band_count": 3, "nodata_ratio": 0.01}
    assert all(x["status"] == "PASS" for x in evaluate(make_asset(tmp_path), meta))
