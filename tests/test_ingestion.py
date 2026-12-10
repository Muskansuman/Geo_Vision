from geovision.db import init_db, connect
from geovision.ingestion import register_asset
from geovision.models import AssetManifest

def test_registration_is_idempotent(tmp_path):
    db=tmp_path/"test.db"; init_db(db)
    f=tmp_path/"a.tif"; f.write_bytes(b"fixture")
    manifest=AssetManifest(asset_id="asset-1",provider="test",asset_uri=str(f))
    assert register_asset(manifest,db)["created"] is True
    assert register_asset(manifest,db)["created"] is False
    with connect(db) as c: assert c.execute("select count(*) from assets").fetchone()[0]==1
