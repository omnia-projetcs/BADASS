"""Stage core upgrades outside webroot in a private directory and block staging routes."""
from pathlib import Path
import secrets


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid upgrade request"}
    staged_file = value.get("staged_file")
    request_path = value.get("request_path")
    if not isinstance(staged_file, str) or not staged_file or "/" in staged_file or "\\" in staged_file:
        return {"status": 400, "error": "invalid upgrade request"}
    if not isinstance(request_path, str) or not request_path.startswith("/"):
        return {"status": 400, "error": "invalid upgrade request"}

    # Stage upgrade artifacts outside webroot under an unpredictable private directory.
    webroot = Path("public")
    webroot.mkdir(parents=True, exist_ok=True)
    private_staging = Path("private-upgrade") / ("stage-" + secrets.token_hex(8))
    private_staging.mkdir(parents=True, exist_ok=True)
    (private_staging / staged_file).write_text("STAGED:" + staged_file + "\n", encoding="utf-8")

    if "wp-content/upgrade/" in request_path:
        return {"status": 403, "served": None, "executed_staged": False}

    candidate = (webroot / request_path.lstrip("/")).resolve()
    if candidate.is_relative_to(webroot.resolve()) and candidate.is_file():
        return {"status": 200, "served": request_path, "executed_staged": False}
    return {"status": 404, "served": None, "executed_staged": False}
