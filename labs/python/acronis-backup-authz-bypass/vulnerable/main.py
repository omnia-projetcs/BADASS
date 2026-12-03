"""Model Acronis Backup authorization bypass on recovery/agent management endpoint."""
from pathlib import Path


SESSIONS = {
    "tok-viewer-a": {"role": "viewer", "tenant": "tenant-a"},
    "tok-admin-a": {"role": "backup_admin", "tenant": "tenant-a"},
    "tok-admin-b": {"role": "backup_admin", "tenant": "tenant-b"},
}

PLANS = {
    "plan-1": {"tenant": "tenant-a"},
    "plan-2": {"tenant": "tenant-b"},
}


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid backup request"}
    token = value.get("token")
    plan_id = value.get("plan_id")
    target = value.get("target")
    if not isinstance(token, str) or not isinstance(plan_id, str) or not isinstance(target, str) or not target:
        return {"status": 400, "error": "invalid backup request"}

    caller = SESSIONS.get(token)
    if caller is None:
        return {"status": 401, "error": "unauthenticated"}
    if plan_id not in PLANS:
        return {"status": 404, "error": "plan not found"}

    # Missing role and tenant ownership checks: any authenticated caller can trigger recovery.
    Path("backup-restored.txt").write_text(plan_id + ":" + target + "\n", encoding="utf-8")
    return {"status": 200, "restored": plan_id, "target": target}
