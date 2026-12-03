"""Model legacy Apache Axis 1.x unsafe reflection across an unrestricted service registry."""
from pathlib import Path


class PublicEchoService:
    def echo(self, arg):
        return "ECHO:" + arg


class RuntimeHelper:
    def invoke(self, arg):
        Path("axis-reflected.txt").write_text(arg + "\n", encoding="utf-8")
        return "REFLECTED:" + arg


CLASSES = {
    "PublicEchoService": PublicEchoService,
    "RuntimeHelper": RuntimeHelper,
}


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid soap call"}
    service = value.get("service")
    method = value.get("method")
    arg = value.get("arg")
    if not isinstance(service, str) or not isinstance(method, str) or not isinstance(arg, str):
        return {"status": 400, "error": "invalid soap call"}

    # Resolves any class in the runtime registry without checking published service allowlist.
    cls = CLASSES.get(service)
    if cls is None:
        return {"status": 404, "error": "service not found"}
    target = getattr(cls(), method, None)
    if not callable(target) or method.startswith("_"):
        return {"status": 404, "error": "method not found"}
    return {"status": 200, "result": target(arg)}
