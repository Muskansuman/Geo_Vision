# Quality rules

| Rule | Meaning | Implemented behavior |
|---|---|---|
| DQ-001 | Source exists | Local file existence |
| DQ-002 | Raster readable | Rasterio open |
| DQ-003 | CRS valid | CRS present and matches expected CRS |
| DQ-004 | Dimensions | Configured minimum width/height |
| DQ-005 | Bands present | At least one band |
| DQ-006 | Nodata ratio | Below configured maximum |
| DQ-007 | ROI intersection | Bounds intersect configured ROI (same CRS required) |
| DQ-008 | Duplicate checksum | SHA-256 unique within evaluated batch |
| DQ-009 | Required metadata | Required manifest fields present |
| DQ-010 | Processing SLA | Recorded duration within threshold |
| DQ-011 | Coverage completeness | Uses explicit `coverage_complete` evidence; does not infer coverage |
| DQ-012 | Footprint overlap | Bounding-box overlap within supplied batch; policy determines if overlap is a defect |
| DQ-013 | Temporal cadence | Acquisition gap compared with configured cadence |
| DQ-014 | Band consistency | Band counts consistent within collection |

Rules 011 and 012 are evidence-driven: a true coverage gap requires an expected coverage model/ROI tiling, and overlap may be legitimate in mosaics. The MVP accepts explicit coverage evidence and uses bounding boxes for overlap screening, not exact polygon topology.
