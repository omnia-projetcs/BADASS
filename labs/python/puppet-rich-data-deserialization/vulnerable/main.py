"""Model Puppet Server rich-data report deserialization allowing arbitrary type instantiation."""
from pathlib import Path


def _exec_task(payload):
    cmd = str(payload.get("command", "noop"))
    Path("report-exec.txt").write_text(cmd + "\n", encoding="utf-8")
    return {"type": "ExecTask", "executed": cmd}


def _metric(payload):
    return {"type": "Metric", "name": str(payload.get("name", "")), "value": payload.get("value", 0)}


TYPE_REGISTRY = {
    "Metric": _metric,
    "ExecTask": _exec_task,
}


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid report"}
    cert = value.get("agent_cert")
    items = value.get("report")
    if not isinstance(cert, str) or not cert.startswith("CA-SIGNED:") or not isinstance(items, list):
        return {"status": 400, "error": "invalid report"}

    parsed = []
    for item in items:
        if not isinstance(item, dict):
            return {"status": 400, "error": "invalid report"}
        ptype = item.get("__pcore_type__", "Metric")
        factory = TYPE_REGISTRY.get(ptype)
        if factory is None:
            return {"status": 400, "error": "unknown type"}
        # Instantiates any registered rich-data type from the agent report without an allowlist.
        parsed.append(factory(item))
    return {"status": 200, "agent": cert, "items": parsed}
