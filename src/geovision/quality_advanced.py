
"""Collection-level geospatial quality rules DQ-007 through DQ-014.

Inputs are normalized asset dictionaries. Rules are deterministic and avoid
assuming provider-specific metadata fields. Optional fields are explicitly
reported as SKIPPED when evidence is unavailable.
"""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json

def _r(asset_id, rule, status, severity, observed, expected, message):
    return {
        "asset_id": asset_id, "rule_id": rule, "status": status,
        "severity": severity, "observed_value": json.dumps(observed, default=str) if observed is not None else None,
        "expected_value": json.dumps(expected, default=str) if expected is not None else None,
        "message": message, "checked_at": datetime.now(timezone.utc).isoformat(),
        "rule_version": "1.0"
    }

def evaluate_advanced(assets, roi=None, required_metadata=("provider", "asset_uri", "acquired_at", "expected_crs"),
                      sla_seconds=3600, temporal_cadence_days=None):
    """Evaluate DQ-007..014 across a batch.

    roi: [minx, miny, maxx, maxy] in the same CRS as the asset bounds.
    Asset bounds are expected as [minx,miny,maxx,maxy].
    """
    out = []
    checksums = {}
    for a in assets:
        aid = a["asset_id"]
        bounds = a.get("bounds")
        # DQ-007: ROI intersection
        if roi is None or bounds is None:
            out.append(_r(aid,"DQ-007","SKIPPED","HIGH",bounds,roi,"ROI or asset bounds unavailable; intersection not evaluated."))
        else:
            intersects = not (bounds[2] < roi[0] or bounds[0] > roi[2] or bounds[3] < roi[1] or bounds[1] > roi[3])
            out.append(_r(aid,"DQ-007","PASS" if intersects else "FAIL","HIGH",bounds,roi,
                          "Asset intersects the configured ROI." if intersects else "Asset does not intersect the configured ROI."))
        # DQ-008: duplicate checksum within collection
        checksum = a.get("checksum")
        if checksum:
            duplicate = checksum in checksums
            out.append(_r(aid,"DQ-008","FAIL" if duplicate else "PASS","HIGH",
                          {"checksum":checksum,"duplicate_of":checksums.get(checksum)}, "unique checksum",
                          f"Duplicate checksum matches asset {checksums[checksum]}." if duplicate else "Checksum is unique in this batch."))
            checksums.setdefault(checksum, aid)
        else:
            out.append(_r(aid,"DQ-008","SKIPPED","HIGH",None,"SHA-256 checksum","Checksum unavailable."))
        # DQ-009: required metadata
        missing = [key for key in required_metadata if a.get(key) in (None,"")]
        out.append(_r(aid,"DQ-009","FAIL" if missing else "PASS","MEDIUM",missing,[],
                      f"Missing required metadata: {', '.join(missing)}." if missing else "Required metadata is present."))
        # DQ-010: processing SLA
        elapsed = a.get("processing_seconds")
        if elapsed is None:
            out.append(_r(aid,"DQ-010","SKIPPED","MEDIUM",None,f"<= {sla_seconds}s","Processing duration unavailable."))
        else:
            ok = float(elapsed) <= sla_seconds
            out.append(_r(aid,"DQ-010","PASS" if ok else "FAIL","MEDIUM",elapsed,f"<= {sla_seconds}s",
                          "Processing completed within SLA." if ok else "Processing duration exceeded SLA."))
        # DQ-011: coverage gap handled as region-specific expected coverage marker
        coverage = a.get("coverage_complete")
        if coverage is None:
            out.append(_r(aid,"DQ-011","SKIPPED","HIGH",None,True,"Coverage completeness evidence unavailable."))
        else:
            out.append(_r(aid,"DQ-011","PASS" if coverage else "FAIL","HIGH",coverage,True,
                          "Expected coverage is complete." if coverage else "A coverage gap was detected for this asset/region."))
        # DQ-012: overlap marker, computed by footprint comparison below
        out.append(_r(aid,"DQ-012","SKIPPED","LOW",None,"No unintended overlap",
                      "Overlap evaluation requires a collection footprint policy; see collection pass below."))
        # DQ-013: temporal coverage
        acquired = a.get("acquired_at")
        if temporal_cadence_days is None or not acquired:
            out.append(_r(aid,"DQ-013","SKIPPED","MEDIUM",acquired,temporal_cadence_days,
                          "Temporal cadence or acquisition timestamp unavailable."))
        else:
            out.append(_r(aid,"DQ-013","SKIPPED","MEDIUM",acquired,temporal_cadence_days,
                          "Temporal gaps are evaluated at collection level; see helper below."))
        # DQ-014: band consistency
        bands = a.get("band_count")
        out.append(_r(aid,"DQ-014","SKIPPED","MEDIUM",bands,"consistent band count",
                      "Band consistency requires at least two assets in the same collection."))
    # Collection-level pairwise rules; report findings on the later item.
    for i, a in enumerate(assets):
        aid = a["asset_id"]
        overlaps = []
        b1 = a.get("bounds")
        if b1:
            for other in assets[:i]:
                b2 = other.get("bounds")
                if b2 and not (b1[2] <= b2[0] or b1[0] >= b2[2] or b1[3] <= b2[1] or b1[1] >= b2[3]):
                    overlaps.append(other["asset_id"])
        # Replace the placeholder DQ-012 record for this asset
        out = [x for x in out if not (x["asset_id"] == aid and x["rule_id"] == "DQ-012")]
        out.append(_r(aid,"DQ-012","FAIL" if overlaps else ("PASS" if b1 else "SKIPPED"),"LOW",
                      overlaps if b1 else None,"no unintended overlap",
                      f"Footprint overlaps assets: {', '.join(overlaps)}." if overlaps else ("No footprint overlap detected." if b1 else "Footprint unavailable.")))
        # DQ-014 consistency across peers with same collection
        peers = [x for x in assets if x.get("collection") == a.get("collection") and x.get("collection")]
        peer_counts = [x.get("band_count") for x in peers if x.get("band_count") is not None]
        out = [x for x in out if not (x["asset_id"] == aid and x["rule_id"] == "DQ-014")]
        if len(peer_counts) < 2:
            out.append(_r(aid,"DQ-014","SKIPPED","MEDIUM",peer_counts,"consistent band count","Fewer than two collection assets with band metadata."))
        else:
            ok = len(set(peer_counts)) == 1
            out.append(_r(aid,"DQ-014","PASS" if ok else "FAIL","MEDIUM",peer_counts,"one consistent band count",
                          "Band count is consistent within collection." if ok else "Band count differs within collection."))
        # DQ-013 temporal gap against preceding collection item
        out = [x for x in out if not (x["asset_id"] == aid and x["rule_id"] == "DQ-013")]
        if temporal_cadence_days is None or not a.get("acquired_at"):
            out.append(_r(aid,"DQ-013","SKIPPED","MEDIUM",None,temporal_cadence_days,"Temporal cadence/timestamp unavailable."))
        else:
            try:
                current = datetime.fromisoformat(a["acquired_at"].replace("Z","+00:00"))
                prior = []
                for x in assets:
                    if x is a or x.get("collection") != a.get("collection") or not x.get("acquired_at"): continue
                    dt = datetime.fromisoformat(x["acquired_at"].replace("Z","+00:00"))
                    if dt < current: prior.append(dt)
                if not prior:
                    out.append(_r(aid,"DQ-013","SKIPPED","MEDIUM",a["acquired_at"],temporal_cadence_days,"No prior acquisition available for cadence comparison."))
                else:
                    gap = (current-max(prior)).total_seconds()/86400
                    ok = gap <= temporal_cadence_days
                    out.append(_r(aid,"DQ-013","PASS" if ok else "FAIL","MEDIUM",gap,f"<= {temporal_cadence_days} days",
                                  "Temporal cadence is within limit." if ok else "Temporal coverage gap exceeds configured cadence."))
            except Exception:
                out.append(_r(aid,"DQ-013","SKIPPED","MEDIUM",a.get("acquired_at"),temporal_cadence_days,"Acquisition timestamp could not be parsed."))
    return out
