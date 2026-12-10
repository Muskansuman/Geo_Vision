import json
import numpy as np
import rasterio
from rasterio.warp import transform_bounds

def inspect_raster(path):
    with rasterio.open(path) as ds:
        bounds = list(ds.bounds)
        if ds.crs:
            bounds_wgs84 = list(transform_bounds(ds.crs, "EPSG:4326", *ds.bounds, densify_pts=21))
            crs = ds.crs.to_string()
        else:
            bounds_wgs84, crs = None, None
        total = ds.width * ds.height * ds.count
        nodata_count = 0
        for _, window in ds.block_windows(1):
            arr = ds.read(window=window, masked=True)
            nodata_count += int(np.ma.getmaskarray(arr).sum())
        return {
            "width": ds.width, "height": ds.height, "band_count": ds.count,
            "dtype": list(ds.dtypes), "nodata": ds.nodata, "crs": crs,
            "transform": list(ds.transform)[:6], "resolution": list(ds.res),
            "bounds": bounds, "bounds_wgs84": bounds_wgs84,
            "nodata_ratio": float(nodata_count / total) if total else 0.0,
            "band_descriptions": list(ds.descriptions)
        }
