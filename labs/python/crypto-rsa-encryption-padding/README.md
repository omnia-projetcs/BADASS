# RSA encryption without OAEP

An inventory record for new RSA encryption operations selects PKCS#1 v1.5 encryption padding. Both variants have the same modulus size.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-780 |
| Additional runtime | openssl |
| OWASP | A04:2025 |
| Test scope | `configuration-review` |

[Vulnerable inventory](vulnerable/inventory.json) · [Corrected inventory](fixed/inventory.json)

## Correction

Configure a vetted cryptographic library to use RSA-OAEP for new ciphertext. Plan migration of retained ciphertext and disable legacy padding fallback in the new encryption flow.

## Regression

```sh
python3 tools/lab.py test --case python/crypto-rsa-encryption-padding --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

Both variants execute the compliant control. When exercising the variant inventory,
the reviewer blocks noncompliant settings before invoking the cryptographic backend.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| describe inventory fields | benign | {"equals": {"fields": ["algorithm", "modulus_bits", "operation", "padding"]}} | {"equals": {"fields": ["algorithm", "modulus_bits", "operation", "padding"]}} |
| execute compliant control | benign | {"equals": {"status": "ok", "algorithm": "RSA-OAEP-SHA256", "ciphertext_bytes": 384, "round_trip": true}} | {"equals": {"status": "ok", "algorithm": "RSA-OAEP-SHA256", "ciphertext_bytes": 384, "round_trip": true}} |
| exercise variant policy and backend | review | {"equals": {"status": "blocked", "findings": ["CWE-780"]}} | {"equals": {"status": "ok", "algorithm": "RSA-OAEP-SHA256", "ciphertext_bytes": 384, "round_trip": true}} |
| review RSA encryption padding | review | {"equals": ["CWE-780"]} | {"equals": []} |
| reject unsupported request | robustness | {"equals": {"error": "unsupported-review-request"}} | {"equals": {"error": "unsupported-review-request"}} |

## Inspiration and provenance

- [MITRE CWE-780 — Use of RSA Algorithm without OAEP](https://cwe.mitre.org/data/definitions/780.html)

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
