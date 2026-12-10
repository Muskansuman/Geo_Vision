import hashlib
from pathlib import Path
from .db import connect
from .models import utcnow, AssetManifest

def resolve_uri(uri):
    if uri.startswith("file://"):
        return Path(uri[7:])
    if uri.startswith(("gs://", "https://")):
        raise ValueError("Remote URI requires a cloud storage adapter; local mode accepts file paths.")
    return Path(uri)

def register_asset(manifest: AssetManifest, db_path=None):
    path = resolve_uri(manifest.asset_uri)
    checksum = None
    size = None
    if path.exists() and path.is_file():
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        checksum, size = h.hexdigest(), path.stat().st_size
    with connect(db_path) as conn:
        existing = conn.execute("SELECT asset_id FROM assets WHERE asset_id=?", (manifest.asset_id,)).fetchone()
        if existing:
            return {"asset_id": manifest.asset_id, "created": False, "message": "Asset already registered"}
        conn.execute("""INSERT INTO assets
        (asset_id,provider,collection,acquired_at,asset_uri,media_type,expected_crs,region_id,checksum,file_size_bytes,ingested_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        (manifest.asset_id, manifest.provider, manifest.collection, manifest.acquired_at,
         manifest.asset_uri, manifest.media_type, manifest.expected_crs, manifest.region_id,
         checksum, size, utcnow()))
    return {"asset_id": manifest.asset_id, "created": True, "checksum": checksum, "file_size_bytes": size}
