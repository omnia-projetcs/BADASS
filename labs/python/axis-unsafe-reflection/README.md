# Apache Axis: legacy SOAP/XML-RPC unsafe reflection

An original Python handler model of Apache Axis 1.x unsafe reflection. Dispatching client-supplied service and method names across an unrestricted class registry lets callers invoke internal helper classes instead of published SOAP/XML-RPC methods. No Java or Axis runtime is embedded.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-470 |
| CVE | CVE-2026-90436 |
| OWASP | A06:2025, A08:2025 |
| Test scope | `handler-model` |

[Vulnerable source](vulnerable/main.py) · [Corrected source](fixed/main.py)

## Correction

Dispatch SOAP/XML-RPC calls strictly through an explicit allowlist of published (service, method) pairs and disable legacy Axis endpoints where unused.

## Regression

```sh
python3 tools/lab.py test --case python/axis-unsafe-reflection --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The runner also checks every declared file effect. `functional` vectors can specify a useful
operation that the vulnerable implementation did not support correctly; `robustness` vectors
exercise malformed inputs. `benign` vectors require identical expectations.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| published echo service works | benign | {"equals": {"status": 200, "result": "ECHO:ping"}} | {"equals": {"status": 200, "result": "ECHO:ping"}} |
| reflection invokes internal runtime helper | attack | {"equals": {"status": 200, "result": "REFLECTED:axis-cmd"}, "files": [{"path": "axis-reflected.txt", "content": "axis-cmd\n"}]} | {"equals": {"status": 403, "error": "service method not allowed"}, "files": [{"path": "axis-reflected.txt", "type": "absent"}]} |
| malformed call rejected | robustness | {"equals": {"status": 400, "error": "invalid soap call"}} | {"equals": {"status": 400, "error": "invalid soap call"}} |

## Inspiration and provenance

Original benchmark implementation inspired by the documented weakness;
no third-party exploit source is copied or executed.

- [Apache Axis CVE-2026-90436 — unsafe reflection in legacy SOAP/XML-RPC](https://www.cve.org/CVERecord?id=CVE-2026-90436)

This example demonstrates the declared weakness within the documented fixture assumptions.
It is not a production application or a proof that every related attack is prevented.

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
