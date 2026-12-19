"""Single-origin Vue + Flask production entry point."""
from pathlib import Path

from flask import abort, send_from_directory
from app import app

DIST = Path(__file__).resolve().parents[1] / "frontend/dist"


@app.get("/healthz")
def health():
    return {"status": "ready"}


@app.get("/")
@app.get("/<path:path>")
def spa(path=""):
    if path == "api" or path.startswith("api/"):
        abort(404)
    if path.startswith(("assets/", "portraits/")) or path in {"arena.webp", "app.webmanifest", "sw.js", "icon192.png", "icon512.png", "offline.html", "rank-history.json"}:
        return send_from_directory(DIST, path)
    return send_from_directory(DIST, "index.html")
