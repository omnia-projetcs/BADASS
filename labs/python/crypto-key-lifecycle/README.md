# Signing key used past its expiration

A signing event uses a key at or after its signing cutoff. The inventory treats the cutoff as the first instant when new signatures are disallowed.

| Attribute | Value |
|---|---|
| Technology | Python |
| CWE | CWE-324 |
| OWASP | A04:2025 |
| Test scope | `configuration-review` |

[Vulnerable inventory](vulnerable/inventory.json) · [Corrected inventory](fixed/inventory.json)

## Correction

Check the cutoff before signing. Rotate to an active key and keep retired public keys available for verifying historical signatures according to policy.

## Regression

```sh
python3 tools/lab.py test --case python/crypto-key-lifecycle --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The reviewer checks synthetic configuration metadata against the expected CWE finding.
An empty finding list means that the inventory meets the control under review.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| describe inventory fields | benign | {"equals": {"fields": ["operation", "signed_at", "signing_cutoff"]}} | {"equals": {"fields": ["operation", "signed_at", "signing_cutoff"]}} |
| review signing cutoff | review | {"equals": ["CWE-324"]} | {"equals": []} |
| reject unsupported request | robustness | {"equals": {"error": "unsupported-review-request"}} | {"equals": {"error": "unsupported-review-request"}} |

## Inspiration and provenance

- [MITRE CWE-324 — Use of a Key Past its Expiration Date](https://cwe.mitre.org/data/definitions/324.html)

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
