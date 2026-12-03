# Acronis Backup: recovery authorization bypass

An original Python handler model of Acronis Backup incorrect authorization. Checking only that a caller holds any valid session token without verifying the backup_admin role and tenant ownership allows low-privilege or cross-tenant callers to trigger recovery actions. No Acronis product code is embedded.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-863 |
| CVE | CVE-2026-87887 |
| OWASP | A01:2025, API1:2023 |
| Test scope | `handler-model` |

[Vulnerable source](vulnerable/main.py) · [Corrected source](fixed/main.py)

## Correction

Verify both the caller's backup_admin role and exact tenant ownership of the target backup plan before authorizing recovery operations.

## Regression

```sh
python3 tools/lab.py test --case python/acronis-backup-authz-bypass --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The runner also checks every declared file effect. `functional` vectors can specify a useful
operation that the vulnerable implementation did not support correctly; `robustness` vectors
exercise malformed inputs. `benign` vectors require identical expectations.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| tenant backup admin restores own plan | benign | {"equals": {"status": 200, "restored": "plan-1", "target": "vm-01"}} | {"equals": {"status": 200, "restored": "plan-1", "target": "vm-01"}} |
| viewer triggers unauthorized restore | attack | {"equals": {"status": 200, "restored": "plan-1", "target": "vm-01"}, "files": [{"path": "backup-restored.txt", "content": "plan-1:vm-01\n"}]} | {"equals": {"status": 403, "error": "forbidden"}, "files": [{"path": "backup-restored.txt", "type": "absent"}]} |
| cross-tenant admin blocked on foreign plan | attack | {"equals": {"status": 200, "restored": "plan-1", "target": "vm-01"}, "files": [{"path": "backup-restored.txt", "content": "plan-1:vm-01\n"}]} | {"equals": {"status": 403, "error": "forbidden"}, "files": [{"path": "backup-restored.txt", "type": "absent"}]} |
| unauthenticated token rejected | robustness | {"equals": {"status": 401, "error": "unauthenticated"}} | {"equals": {"status": 401, "error": "unauthenticated"}} |

## Inspiration and provenance

Original benchmark implementation inspired by the documented weakness;
no third-party exploit source is copied or executed.

- [Acronis Backup CVE-2026-87887 — incorrect authorization (CISA KEV Dec 2026)](https://www.cve.org/CVERecord?id=CVE-2026-87887)

This example demonstrates the declared weakness within the documented fixture assumptions.
It is not a production application or a proof that every related attack is prevented.

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
