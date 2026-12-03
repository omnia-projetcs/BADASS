# Puppet Enterprise: rich-data report deserialization

An original Python handler model of Puppet Enterprise report rich-data deserialization. Accepting arbitrary __pcore_type__ tags from a CA-signed agent report allows instantiating executable helper types instead of passive report metrics. No Puppet Server or Ruby runtime is embedded.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-502 |
| CVE | CVE-2026-115731 |
| OWASP | A08:2025 |
| Test scope | `handler-model` |

[Vulnerable source](vulnerable/main.py) · [Corrected source](fixed/main.py)

## Correction

Restrict report deserialization to an explicit allowlist of passive data types (such as Metric) and reject unexpected __pcore_type__ entries. Real Puppet Enterprise deployments require applying the vendor security update.

## Regression

```sh
python3 tools/lab.py test --case python/puppet-rich-data-deserialization --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The runner also checks every declared file effect. `functional` vectors can specify a useful
operation that the vulnerable implementation did not support correctly; `robustness` vectors
exercise malformed inputs. `benign` vectors require identical expectations.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| normal metric report | benign | {"equals": {"status": 200, "agent": "CA-SIGNED:node01", "items": [{"type": "Metric", "name": "cpu", "value": 42}]}} | {"equals": {"status": 200, "agent": "CA-SIGNED:node01", "items": [{"type": "Metric", "name": "cpu", "value": 42}]}} |
| rich-data payload instantiates exec task | attack | {"equals": {"status": 200, "agent": "CA-SIGNED:node01", "items": [{"type": "ExecTask", "executed": "marker-run"}]}, "files": [{"path": "report-exec.txt", "content": "marker-run\n"}]} | {"equals": {"status": 400, "error": "disallowed rich-data type"}, "files": [{"path": "report-exec.txt", "type": "absent"}]} |
| unsigned certificate rejected | robustness | {"equals": {"status": 400, "error": "invalid report"}} | {"equals": {"status": 400, "error": "invalid report"}} |

## Inspiration and provenance

Original benchmark implementation inspired by the documented weakness;
no third-party exploit source is copied or executed.

- [Puppet Enterprise CVE-2026-115731 — report rich-data deserialization](https://www.cve.org/CVERecord?id=CVE-2026-115731)

This example demonstrates the declared weakness within the documented fixture assumptions.
It is not a production application or a proof that every related attack is prevented.

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
