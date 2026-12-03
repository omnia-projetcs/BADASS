# LiteLLM: custom guardrail sandbox escape

An original Python handler model of LiteLLM custom guardrail sandbox escape. Allowing custom code execution behind a blocklist filter lets callers invoke unintended host side effects via exposed execution context. No LiteLLM server is embedded.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-94, CWE-693 |
| CVE | CVE-2026-40217 |
| OWASP | A05:2025, LLM05:2025 |
| Test scope | `handler-model` |

[Vulnerable source](vulnerable/main.py) · [Corrected source](fixed/main.py)

## Correction

Disable arbitrary custom code execution in guardrail evaluation endpoints and restrict rules to declarative data policies (such as substring, regex or length checks). Real LiteLLM deployments require updating past the patched release.

## Regression

```sh
python3 tools/lab.py test --case python/litellm-guardrail-sandbox-escape --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The runner also checks every declared file effect. `functional` vectors can specify a useful
operation that the vulnerable implementation did not support correctly; `robustness` vectors
exercise malformed inputs. `benign` vectors require identical expectations.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| declarative deny substring blocks text | benign | {"equals": {"status": 200, "blocked": true}} | {"equals": {"status": 200, "blocked": true}} |
| custom code escapes guardrail sandbox | attack | {"equals": {"status": 200, "blocked": false}, "files": [{"path": "sandbox-escaped.txt", "content": "escaped\n"}]} | {"equals": {"status": 400, "error": "custom code execution disabled"}, "files": [{"path": "sandbox-escaped.txt", "type": "absent"}]} |
| malformed payload rejected | robustness | {"equals": {"status": 400, "error": "invalid guardrail test"}} | {"equals": {"status": 400, "error": "invalid guardrail test"}} |

## Inspiration and provenance

Original benchmark implementation inspired by the documented weakness;
no third-party exploit source is copied or executed.

- [BerriAI LiteLLM CVE-2026-40217 — custom guardrail sandbox escape](https://www.cve.org/CVERecord?id=CVE-2026-40217)

This example demonstrates the declared weakness within the documented fixture assumptions.
It is not a production application or a proof that every related attack is prevented.

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
