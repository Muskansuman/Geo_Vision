import os
from pathlib import Path

ROOT = Path(os.getenv("GEOVISION_HOME", "data"))
DB_PATH = Path(os.getenv("DATABASE_PATH", str(ROOT / "geovision.db")))
RAW_DIR = Path(os.getenv("RAW_DATA_DIR", str(ROOT / "raw")))
PROCESSED_DIR = Path(os.getenv("PROCESSED_DATA_DIR", str(ROOT / "processed")))
