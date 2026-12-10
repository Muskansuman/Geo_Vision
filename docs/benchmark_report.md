# Updated measured local results

- Run ID: `69d6e9dc-913f-4393-8da8-719e6e1f6bbb`
- Status: **COMPLETED**
- Assets processed: **4/4**
- Processing failures: **0**
- Pipeline duration: **38.34 ms** (current execution host, four small synthetic rasters)
- Quality evaluations: **56** (14 rules × 4 assets)
- Quality failures: **5**
- Quality skipped: **13**
- Automated tests: **8 passed**

The synthetic demo intentionally contains missing CRS, high nodata ratio, an undersized image, and overlapping footprints. DQ-007 and DQ-011 are skipped because no ROI/expected coverage model is configured. These are local synthetic results, not cloud throughput claims.

## Automated test validation

`pytest -v` completed successfully: **8 passed in 0.52 seconds** on Python 3.13.5.
