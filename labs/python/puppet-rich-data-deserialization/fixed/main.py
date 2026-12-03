"""Restrict Puppet report deserialization to passive data types only."""
ALLOWED_TYPES = {"Metric"}


def _metric(payload):
    return {"type": "Metric", "name": str(payload.get("name", "")), "value": payload.get("value", 0)}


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
        if ptype not in ALLOWED_TYPES:
            return {"status": 400, "error": "disallowed rich-data type"}
        parsed.append(_metric(item))
    return {"status": 200, "agent": cert, "items": parsed}
