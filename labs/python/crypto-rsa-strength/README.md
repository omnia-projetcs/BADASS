# Insufficient RSA key strength

An RSA-OAEP record for wrapping new data keys uses a modulus below this fixture's policy minimum of 3072 bits.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-326 |
| Additional runtime | openssl |
| OWASP | A04:2025 |
| Test scope | `configuration-review` |

[Vulnerable inventory](vulnerable/inventory.json) · [Corrected inventory](fixed/inventory.json)

## Correction

Use a wrapping key that meets the required strength for new data. Rewrap retained data keys under an approved key before retiring the old wrapping key.

## Regression

```sh
python3 tools/lab.py test --case python/crypto-rsa-strength --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

Both variants execute the compliant control. When exercising the variant inventory,
the reviewer blocks noncompliant settings before invoking the cryptographic backend.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| describe inventory fields | benign | {"equals": {"fields": ["algorithm", "modulus_bits"]}} | {"equals": {"fields": ["algorithm", "modulus_bits"]}} |
| execute compliant control | benign | {"equals": {"status": "ok", "algorithm": "RSA-OAEP-SHA256", "ciphertext_bytes": 384, "round_trip": true}} | {"equals": {"status": "ok", "algorithm": "RSA-OAEP-SHA256", "ciphertext_bytes": 384, "round_trip": true}} |
| exercise variant policy and backend | review | {"equals": {"status": "blocked", "findings": ["CWE-326"]}} | {"equals": {"status": "ok", "algorithm": "RSA-OAEP-SHA256", "ciphertext_bytes": 384, "round_trip": true}} |
| review wrapping key size | review | {"equals": ["CWE-326"]} | {"equals": []} |
| reject unsupported request | robustness | {"equals": {"error": "unsupported-review-request"}} | {"equals": {"error": "unsupported-review-request"}} |

## Inspiration and provenance

- [MITRE CWE-326 — Inadequate Encryption Strength](https://cwe.mitre.org/data/definitions/326.html)

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
