"""Model predictable web-accessible staging directory during core upgrade (TOCTOU)."""
from pathlib import Path


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid upgrade request"}
    staged_file = value.get("staged_file")
    request_path = value.get("request_path")
    if not isinstance(staged_file, str) or not staged_file or "/" in staged_file or "\\" in staged_file:
        return {"status": 400, "error": "invalid upgrade request"}
    if not isinstance(request_path, str) or not request_path.startswith("/"):
        return {"status": 400, "error": "invalid upgrade request"}

    # Extracts package into a predictable web-accessible staging directory during upgrade.
    webroot = Path("public")
    staging = webroot / "wp-content/upgrade/core-staging"
    staging.mkdir(parents=True, exist_ok=True)
    target = staging / staged_file
    target.write_text("STAGED:" + staged_file + "\n", encoding="utf-8")

    # Concurrent unauthenticated HTTP request hits the predictable path before cleanup.
    candidate = (webroot / request_path.lstrip("/")).resolve()
    if candidate.is_relative_to(webroot.resolve()) and candidate.is_file():
        if candidate.name == staged_file and "wp-content/upgrade/" in request_path:
            Path("staged-ran.txt").write_text(staged_file + "\n", encoding="utf-8")
            return {"status": 200, "served": request_path, "executed_staged": True}
    return {"status": 404, "served": None, "executed_staged": False}
