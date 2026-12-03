"""Enforce backup_admin role and tenant ownership before executing recovery."""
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
    plan = PLANS.get(plan_id)
    if plan is None:
        return {"status": 404, "error": "plan not found"}
    if caller["role"] != "backup_admin" or caller["tenant"] != plan["tenant"]:
        return {"status": 403, "error": "forbidden"}

    Path("backup-restored.txt").write_text(plan_id + ":" + target + "\n", encoding="utf-8")
    return {"status": 200, "restored": plan_id, "target": target}
