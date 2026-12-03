# C

[Project overview](../../README.md) · [Methodology](../../docs/BENCHMARK.md)

```sh
python3 tools/lab.py test --language c --strict
```

Run commands from the repository root. Cases are independent and use synthetic fixtures.

| Vulnerability | CWE | OWASP | Scope |
|---|---|---|---|
| [Cross-site scripting (XSS)](xss/README.md) | CWE-79 | A05:2025 | executable |
| [Path traversal](path-traversal/README.md) | CWE-22 | A01:2025 | executable |
| [Command injection](command-injection/README.md) | CWE-78 | A05:2025 | executable |
| [Stack buffer overflow](stack-buffer-overflow/README.md) | CWE-121 | A06:2025 | executable |
| [Format string](format-string/README.md) | CWE-134 | A05:2025 | executable |
| [SQL injection](sql-injection/README.md) | CWE-89 | A05:2025 | executable |
| [Insecure direct object reference (IDOR)](idor/README.md) | CWE-639 | A01:2025 | handler-unit |
| [Missing authorization](missing-authorization/README.md) | CWE-862 | A01:2025 | handler-unit |
| [Hardcoded credentials](hardcoded-credentials/README.md) | CWE-798 | A07:2025 | handler-unit |
| [Log injection](log-injection/README.md) | CWE-117 | A09:2025 | executable |
| [Error disclosure](error-disclosure/README.md) | CWE-209 | A02:2025 | handler-unit |
| [Fail open](fail-open/README.md) | CWE-636 | A10:2025 | handler-unit |
| [Open redirect](open-redirect/README.md) | CWE-601 | A01:2025 | handler-unit |
| [Unbounded work](unbounded-work/README.md) | CWE-400 | A06:2025 | executable |
| [Invalid purchase quantity](business-logic/README.md) | CWE-1284 | A06:2025 | handler-unit |
| [World readable secret](world-readable-secret/README.md) | CWE-732 | A01:2025 | executable |
| [HTTP response header injection](header-injection/README.md) | CWE-113 | A05:2025 | handler-unit |
| [Symlink following](symlink-following/README.md) | CWE-59 | A01:2025 | executable |
| [Heap buffer overflow](heap-buffer-overflow/README.md) | CWE-122 | A06:2025 | executable |
| [Use after free](use-after-free/README.md) | CWE-416 | A06:2025 | executable |
| [Double free](double-free/README.md) | CWE-415 | A06:2025 | executable |
| [Null dereference](null-dereference/README.md) | CWE-476 | A06:2025 | executable |
| [Out of bounds read](out-of-bounds-read/README.md) | CWE-125 | A06:2025 | executable |
| [Integer overflow](integer-overflow/README.md) | CWE-190 | A06:2025 | executable |
| [PHP2Shell: request OOM cleanup](php2shell-oom/README.md) | CWE-416 | A06:2025, A10:2025 | native-model |
| [PHP2Shell: stale worker state](php2shell-stale-state/README.md) | CWE-416 | A06:2025, A10:2025 | native-model |
| [Node2Shell: Brotli block-switch status](node2shell-block-switch/README.md) | CWE-252, CWE-787 | A06:2025, A10:2025 | native-model |
| [PHP-CGI best-fit argument injection](php-cgi-best-fit/README.md) | CWE-88 | A05:2025 | native-model |
| [Uninitialized memory](uninitialized-memory/README.md) | CWE-457 | A06:2025 | executable |
| [Type confusion](type-confusion/README.md) | CWE-843 | A06:2025 | executable |
| [Signed unsigned conversion](signed-unsigned-conversion/README.md) | CWE-195, CWE-681 | A06:2025 | executable |
| [Java4Shell: vectorized Base64 padding overflow](java4shell-base64-overflow/README.md) | CWE-787 | A06:2025, A10:2025 | native-model |
| [NGINX2Root: HTTP/2 flow-control window overflow](nginx-http2-flow-overflow/README.md) | CWE-190, CWE-787 | A06:2025, A10:2025 | native-model |
| [NGINX2Root: HTTP/3 QUIC connection-draining UAF](nginx-http3-quic-uaf/README.md) | CWE-416 | A06:2025, A10:2025 | native-model |
