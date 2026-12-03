# NGINX2Root: HTTP/3 QUIC connection-draining UAF

An original native C model of NGINX2Root HTTP/3 (QUIC) connection-draining use-after-free. Draining frees the QUIC connection while a pending stream still references it; upstream routing then reads freed memory. AddressSanitizer detects the heap-use-after-free. No NGINX code or QUIC listener is embedded.

| Attribute | Value |
|---|---|
| Technology | C |
| CWE | CWE-416 |
| CVE | CVE-2026-121810 |
| OWASP | A06:2025, A10:2025 |
| Test scope | `native-model` |

[Vulnerable source](vulnerable/main.c) · [Corrected source](fixed/main.c)

## Correction

Detach and invalidate child stream references before freeing a draining QUIC connection, and refuse upstream routing when the connection pointer is cleared. Real NGINX deployments require upgrading to NGINX 1.31.9+ or 1.30.7+.

## Regression

```sh
python3 tools/lab.py test --case c/nginx-http3-quic-uaf --strict
```

Run from the repository root. Exact inputs and expected outputs are in
[the catalog](../../../catalog/cases.json). Both variants are tested.

The runner also checks every declared file effect. `functional` vectors can specify a useful
operation that the vulnerable implementation did not support correctly; `robustness` vectors
exercise malformed inputs. `benign` vectors require identical expectations.

| Vector | Type | Vulnerable expectation | Fixed expectation |
|---|---|---|---|
| normal stream routing | benign | {"equals": "ROUTED:backend.internal:/api"} | {"equals": "ROUTED:backend.internal:/api"} |
| draining connection causes stream uaf | attack | {"stderr_contains": "AddressSanitizer: heap-use-after-free"} | {"equals": "DRAINED"} |
| unknown mode | robustness | {"equals": "INVALID"} | {"equals": "INVALID"} |
| empty input | robustness | {"equals": "INVALID"} | {"equals": "INVALID"} |

## Inspiration and provenance

Original benchmark implementation inspired by the documented weakness;
no third-party exploit source is copied or executed.

- [NGINX CVE-2026-121810 — HTTP/3 QUIC connection-draining use-after-free](https://nginx.org/en/security_advisories.html)

This example demonstrates the declared weakness within the documented fixture assumptions.
It is not a production application or a proof that every related attack is prevented.

[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)
