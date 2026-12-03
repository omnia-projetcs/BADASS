# Insufficient RSA key strength

An RSA-OAEP record for wrapping new data keys uses a modulus below this fixture's policy minimum of 3072 bits.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-326 |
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

The reviewer checks synthetic configuration metadata against the expected CWE finding.
An empty finding list means that the inventory meets the control under review.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| describe inventory fields | benign | {"equals": {"fields": ["algorithm", "modulus_bits"]}} | {"equals": {"fields": ["algorithm", "modulus_bits"]}} |
| review wrapping key size | review | {"equals": ["CWE-326"]} | {"equals": []} |
| reject unsupported request | robustness | {"equals": {"error": "unsupported-review-request"}} | {"equals": {"error": "unsupported-review-request"}} |

## Inspiration and provenance

- [MITRE CWE-326 — Inadequate Encryption Strength](https://cwe.mitre.org/data/definitions/326.html)

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
