from datetime import datetime, timezone
from pathlib import Path

def _result(asset_id, rule_id, status, severity, observed, expected, message):
    return {"asset_id": asset_id, "rule_id": rule_id, "status": status,
            "severity": severity, "observed_value": str(observed) if observed is not None else None,
            "expected_value": str(expected) if expected is not None else None,
            "message": message, "checked_at": datetime.now(timezone.utc).isoformat(),
            "rule_version": "1.0"}

def evaluate(asset, metadata=None, max_nodata_ratio=0.20, min_width=32, min_height=32):
    out = []
    path = asset["asset_uri"]
    if path.startswith("file://"): path = path[7:]
    exists = Path(path).is_file()
    out.append(_result(asset["asset_id"], "DQ-001", "PASS" if exists else "FAIL", "HIGH",
                       exists, True, "Source asset exists." if exists else "Source asset is missing."))
    if metadata is None:
        for rid, msg in [("DQ-002","Raster could not be inspected."),("DQ-003","CRS could not be validated.")]:
            out.append(_result(asset["asset_id"], rid, "SKIPPED", "HIGH", None, None, msg))
        return out
    out.append(_result(asset["asset_id"], "DQ-002", "PASS", "HIGH", True, True, "Raster opened successfully."))
    crs_ok = bool(metadata["crs"]) and (not asset.get("expected_crs") or metadata["crs"] == asset["expected_crs"])
    out.append(_result(asset["asset_id"], "DQ-003", "PASS" if crs_ok else "FAIL", "HIGH",
                       metadata["crs"], asset.get("expected_crs") or "CRS present",
                       "CRS is valid." if crs_ok else "CRS is missing or differs from expected CRS."))
    dims_ok = metadata["width"] >= min_width and metadata["height"] >= min_height
    out.append(_result(asset["asset_id"], "DQ-004", "PASS" if dims_ok else "FAIL", "MEDIUM",
                       f'{metadata["width"]}x{metadata["height"]}', f">={min_width}x>={min_height}",
                       "Raster dimensions are within limits." if dims_ok else "Raster dimensions are below configured minimum."))
    bands_ok = metadata["band_count"] >= 1
    out.append(_result(asset["asset_id"], "DQ-005", "PASS" if bands_ok else "FAIL", "MEDIUM",
                       metadata["band_count"], ">=1", "Raster contains bands." if bands_ok else "No raster bands found."))
    ratio = metadata["nodata_ratio"]
    nodata_ok = ratio <= max_nodata_ratio
    out.append(_result(asset["asset_id"], "DQ-006", "PASS" if nodata_ok else "FAIL", "MEDIUM",
                       round(ratio,6), f"<={max_nodata_ratio}",
                       "Nodata ratio is acceptable." if nodata_ok else "Nodata ratio exceeds threshold."))
    return out
