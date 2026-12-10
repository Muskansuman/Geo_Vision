from pathlib import Path
import numpy as np, rasterio
from rasterio.transform import from_origin
OUT=Path("data/sample"); OUT.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(42)
def write(name, crs="EPSG:32643", nodata_ratio=0.02, width=128, height=96):
    data=rng.integers(1,250,size=(3,height,width),dtype=np.uint8)
    if nodata_ratio:
        mask=rng.random((height,width)) < nodata_ratio
        data[:,mask]=0
    kwargs=dict(driver="GTiff",height=height,width=width,count=3,dtype="uint8",
                transform=from_origin(500000,3100000,10,10),nodata=0)
    if crs: kwargs["crs"]=crs
    with rasterio.open(OUT/name,"w",**kwargs) as ds: ds.write(data)
write("valid_scene.tif")
write("missing_crs.tif",crs=None)
write("high_nodata.tif",nodata_ratio=0.55)
write("small_scene.tif",width=16,height=16,nodata_ratio=0.01)
print("Created four deterministic demo GeoTIFFs.")
