"""Evaluate only declarative guardrail policies without dynamic code execution."""


def run(value):
    if not isinstance(value, dict):
        return {"status": 400, "error": "invalid guardrail test"}
    text = value.get("text")
    rule = value.get("rule")
    if not isinstance(text, str) or not isinstance(rule, dict):
        return {"status": 400, "error": "invalid guardrail test"}
    if "custom_code" in rule:
        return {"status": 400, "error": "custom code execution disabled"}

    deny = rule.get("deny_substring")
    if not isinstance(deny, str) or not deny:
        return {"status": 400, "error": "invalid guardrail test"}
    return {"status": 200, "blocked": deny in text}
