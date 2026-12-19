import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
os.environ["HTTPS_ONLY"] = "1"
os.environ["DATABASE_URL"] = os.environ["DATABASE_URL"].replace("postgresql://", "postgresql+psycopg://", 1)
if not os.getenv("SECRET_KEY"):
    raise RuntimeError("Missing SECRET_KEY")
from app import app, db
