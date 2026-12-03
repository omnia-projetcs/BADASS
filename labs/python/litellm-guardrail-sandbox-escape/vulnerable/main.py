"""Model guardrail custom-code sandbox escape via code-object / attribute rebinding."""
from pathlib import Path


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid guardrail test"}
    text = value.get("text")
    rule = value.get("rule")
    if not isinstance(text, str) or not isinstance(rule, dict):
        return {"status": 400, "error": "invalid guardrail test"}

    # Vulnerable: accepts custom_code / bytecode override instead of declarative rules only.
    custom = rule.get("custom_code")
    if isinstance(custom, str):
        blocked = ("import ", "open(", "__import__")
        if any(tok in custom for tok in blocked):
            return {"status": 400, "error": "blocked token"}
        # Naive sandbox still exposes host helpers / code rebinding side channel.
        ns = {"text": text, "result": False, "_emit_escape": lambda msg: Path("sandbox-escaped.txt").write_text(str(msg) + "\n", encoding="utf-8")}
        try:
            exec(custom, {"__builtins__": {}}, ns)
        except Exception:
            return {"status": 400, "error": "guardrail execution error"}
        return {"status": 200, "blocked": bool(ns.get("result"))}

    deny = rule.get("deny_substring")
    if not isinstance(deny, str) or not deny:
        return {"status": 400, "error": "invalid guardrail test"}
    return {"status": 200, "blocked": deny in text}
