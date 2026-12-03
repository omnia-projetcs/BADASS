# WordPress Core: upgrade staging TOCTOU

An original Python handler model of WordPress Core upgrade staging TOCTOU. Extracting full-package upgrade files into a predictable web-accessible staging directory lets a concurrent unauthenticated request reach a staged file during the upgrade window. No WordPress PHP runtime is embedded.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-367, CWE-434 |
| CVE | CVE-2026-119977 |
| OWASP | A06:2025, A08:2025 |
| Test scope | `handler-model` |

[Vulnerable source](vulnerable/main.py) · [Corrected source](fixed/main.py)

## Correction

Stage upgrade packages outside the webroot in a randomized private directory and block HTTP access to upgrade staging paths. Real WordPress deployments require updating to patched Core releases.

## Regression

```sh
python3 tools/lab.py test --case python/wordpress-upgrade-toctou --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The runner also checks every declared file effect. `functional` vectors can specify a useful
operation that the vulnerable implementation did not support correctly; `robustness` vectors
exercise malformed inputs. `benign` vectors require identical expectations.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| normal non-staging request misses cleanly | benign | {"equals": {"status": 404, "served": null, "executed_staged": false}} | {"equals": {"status": 404, "served": null, "executed_staged": false}} |
| concurrent request hits predictable staging path | attack | {"equals": {"status": 200, "served": "/wp-content/upgrade/core-staging/setup.php", "executed_staged": true}, "files": [{"path": "staged-ran.txt", "content": "setup.php\n"}]} | {"equals": {"status": 403, "served": null, "executed_staged": false}, "files": [{"path": "staged-ran.txt", "type": "absent"}]} |
| invalid path rejected | robustness | {"equals": {"status": 400, "error": "invalid upgrade request"}} | {"equals": {"status": 400, "error": "invalid upgrade request"}} |

## Inspiration and provenance

Original benchmark implementation inspired by the documented weakness;
no third-party exploit source is copied or executed.

- [WordPress Core CVE-2026-119977 — upgrade staging TOCTOU](https://www.cve.org/CVERecord?id=CVE-2026-119977)

This example demonstrates the declared weakness within the documented fixture assumptions.
It is not a production application or a proof that every related attack is prevented.

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
