# Drupal Fail2Install: DB exhaustion installer reopen

An original Python handler model of Drupal Fail2Install. Treating a transient database exhaustion error as an uninstalled state reopens /core/install.php on a live site and allows unauthenticated admin creation. No Drupal PHP runtime is embedded.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-636, CWE-288 |
| CVE | CVE-2026-132165, CVE-2026-136716 |
| OWASP | A01:2025, A10:2025 |
| Test scope | `handler-model` |

[Vulnerable source](vulnerable/main.py) · [Corrected source](fixed/main.py)

## Correction

Fail closed with 503 Service Unavailable on transient database or resource errors, and never treat database errors as an uninstalled state. Real Drupal deployments require applying the security update and restricting access to /core/install.php.

## Regression

```sh
python3 tools/lab.py test --case python/drupal-fail2install-reopen --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The runner also checks every declared file effect. `functional` vectors can specify a useful
operation that the vulnerable implementation did not support correctly; `robustness` vectors
exercise malformed inputs. `benign` vectors require identical expectations.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| installed site blocks install script | benign | {"equals": {"status": 403, "error": "already installed"}} | {"equals": {"status": 403, "error": "already installed"}} |
| transient db exhaustion reopens installer | attack | {"equals": {"status": 200, "installed_admin": "rogue-admin"}, "files": [{"path": "fail2install-admin.txt", "content": "rogue-admin\n"}]} | {"equals": {"status": 503, "error": "database unavailable"}, "files": [{"path": "fail2install-admin.txt", "type": "absent"}]} |
| invalid db state rejected | robustness | {"equals": {"status": 400, "error": "invalid install request"}} | {"equals": {"status": 400, "error": "invalid install request"}} |

## Inspiration and provenance

Original benchmark implementation inspired by the documented weakness;
no third-party exploit source is copied or executed.

- [Drupal CVE-2026-132165 & CVE-2026-136716 — Fail2Install](https://www.cve.org/CVERecord?id=CVE-2026-132165)

This example demonstrates the declared weakness within the documented fixture assumptions.
It is not a production application or a proof that every related attack is prevented.

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
