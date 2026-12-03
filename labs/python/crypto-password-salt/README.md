# Password hash without a salt

A password verifier records a zero-byte salt. Both inventories describe the same password derivation function and assume an approved work factor.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-759 |
| OWASP | A04:2025 |
| Test scope | `configuration-review` |

[Vulnerable inventory](vulnerable/inventory.json) · [Corrected inventory](fixed/inventory.json)

## Correction

Generate a fresh, cryptographically random salt for each password record and store it with the verifier. Rehash legacy records on successful login or password reset.

## Regression

```sh
python3 tools/lab.py test --case python/crypto-password-salt --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

Both variants execute the compliant control. When exercising the variant inventory,
the reviewer blocks noncompliant settings before invoking the cryptographic backend.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| describe inventory fields | benign | {"equals": {"fields": ["derivation_function", "salt_bytes"]}} | {"equals": {"fields": ["derivation_function", "salt_bytes"]}} |
| execute compliant control | benign | {"equals": {"status": "ok", "algorithm": "PBKDF2-HMAC-SHA256", "salt_bytes": 16, "correct_password_verified": true, "wrong_password_rejected": true, "different_salt_changes_verifier": true}} | {"equals": {"status": "ok", "algorithm": "PBKDF2-HMAC-SHA256", "salt_bytes": 16, "correct_password_verified": true, "wrong_password_rejected": true, "different_salt_changes_verifier": true}} |
| exercise variant policy and backend | review | {"equals": {"status": "blocked", "findings": ["CWE-759"]}} | {"equals": {"status": "ok", "algorithm": "PBKDF2-HMAC-SHA256", "salt_bytes": 16, "correct_password_verified": true, "wrong_password_rejected": true, "different_salt_changes_verifier": true}} |
| review password salt | review | {"equals": ["CWE-759"]} | {"equals": []} |
| reject unsupported request | robustness | {"equals": {"error": "unsupported-review-request"}} | {"equals": {"error": "unsupported-review-request"}} |

## Inspiration and provenance

- [MITRE CWE-759 — Use of a One-Way Hash without a Salt](https://cwe.mitre.org/data/definitions/759.html)

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
