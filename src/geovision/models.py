from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator
from typing import Optional

def utcnow():
    return datetime.now(timezone.utc).isoformat()

class AssetManifest(BaseModel):
    asset_id: str = Field(min_length=1, max_length=128)
    provider: str = Field(min_length=1, max_length=128)
    collection: Optional[str] = None
    acquired_at: Optional[str] = None
    asset_uri: str = Field(min_length=1)
    media_type: str = "image/tiff; application=geotiff"
    expected_crs: Optional[str] = None
    region_id: Optional[str] = None

    @field_validator("asset_uri")
    @classmethod
    def valid_uri(cls, value):
        if not (value.startswith("file://") or value.startswith("./") or value.startswith("/") or value.startswith("gs://") or value.startswith("https://") or "://" not in value):
            raise ValueError("asset_uri must be a supported file, GCS, or HTTPS URI")
        return value

class InvestigationRequest(BaseModel):
    run_id: str
    question: str = "Summarize the quality failures."
