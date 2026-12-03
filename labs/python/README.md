# Python

[Project overview](../../README.md) · [Methodology](../../docs/BENCHMARK.md)

```sh
python3 tools/lab.py test --language python --strict
```

Run commands from the repository root. Cases are independent and use synthetic fixtures.

| Vulnerability | CWE | OWASP | Scope |
|---|---|---|---|
| [Cross-site scripting (XSS)](xss/README.md) | CWE-79 | A05:2025 | executable |
| [Path traversal](path-traversal/README.md) | CWE-22 | A01:2025 | executable |
| [Command injection](command-injection/README.md) | CWE-78 | A05:2025 | executable |
| [SQL injection](sql-injection/README.md) | CWE-89 | A05:2025 | executable |
| [Code injection](code-injection/README.md) | CWE-95 | A05:2025 | executable |
| [Unsafe deserialization](unsafe-deserialization/README.md) | CWE-502 | A08:2025 | executable |
| [Insecure direct object reference (IDOR)](idor/README.md) | CWE-639 | A01:2025 | executable |
| [Mass assignment](mass-assignment/README.md) | CWE-915 | A01:2025 | executable |
| [Cross-site request forgery (CSRF)](csrf/README.md) | CWE-352 | A01:2025 | handler-unit |
| [Session fixation](session-fixation/README.md) | CWE-384 | A07:2025 | state-machine-unit |
| [Weak password hash](weak-password-hash/README.md) | CWE-916 | A04:2025 | executable |
| [Hardcoded credentials](hardcoded-credentials/README.md) | CWE-798 | A07:2025 | executable |
| [Predictable token](predictable-token/README.md) | CWE-330 | A07:2025 | state-machine-unit |
| [Log injection](log-injection/README.md) | CWE-117 | A09:2025 | executable |
| [Sensitive logging](sensitive-logging/README.md) | CWE-532 | A09:2025 | executable |
| [Error disclosure](error-disclosure/README.md) | CWE-209 | A02:2025 | executable |
| [Fail open](fail-open/README.md) | CWE-636 | A10:2025 | executable |
| [Unverified update](unverified-update/README.md) | CWE-494 | A08:2025 | executable |
| [Untrusted plugin](untrusted-plugin/README.md) | CWE-829 | A03:2025 | executable |
| [Open redirect](open-redirect/README.md) | CWE-601 | A01:2025 | executable |
| [Unbounded work](unbounded-work/README.md) | CWE-400 | A06:2025 | executable |
| [Invalid purchase quantity](business-logic/README.md) | CWE-1284 | A06:2025 | executable |
| [World readable secret](world-readable-secret/README.md) | CWE-732 | A01:2025 | executable |
| [Disabled TLS verification](tls-verification/README.md) | CWE-295 | A04:2025 | configuration-unit |
| [Missing security audit events](missing-audit/README.md) | CWE-778 | A09:2025 | handler-unit |
| [Missing authorization](missing-authorization/README.md) | CWE-862 | A01:2025 | handler-unit |
| [HTTP response header injection](header-injection/README.md) | CWE-113 | A05:2025 | handler-unit |
| [Symlink following](symlink-following/README.md) | CWE-59 | A01:2025 | executable |
| [SQL injection in an ORDER BY identifier](sql-order-by/README.md) | CWE-89 | A05:2025 | executable |
| [Second-order SQL injection](sql-second-order/README.md) | CWE-89 | A05:2025 | executable |
| [XSS in an HTML attribute](xss-attribute/README.md) | CWE-79 | A05:2025 | executable |
| [Sql login bypass](sql-login-bypass/README.md) | CWE-89 | A05:2025 | executable |
| [Zip slip](zip-slip/README.md) | CWE-22 | A01:2025 | executable |
| [Password reset host](password-reset-host/README.md) | CWE-346 | A07:2025 | executable |
| [Unrestricted upload](unrestricted-upload/README.md) | CWE-434 | A06:2025 | executable |
| [XML external entities (XXE)](xxe/README.md) | CWE-611 | A02:2025 | executable |
| [Jwt default key](jwt-default-key/README.md) | CWE-321 | A04:2025 | executable |
| [Jwt disabled user](jwt-disabled-user/README.md) | CWE-863 | A01:2025, A07:2025 | executable |
| [Csv formula injection](csv-formula-injection/README.md) | CWE-1236 | A05:2025 | executable |
| [Argument injection](argument-injection/README.md) | CWE-88 | A05:2025 | executable |
| [Format string disclosure](format-string-disclosure/README.md) | CWE-134 | A05:2025 | executable |
| [File create race](file-create-race/README.md) | CWE-367 | A06:2025 | executable |
| [Json parser conflict](json-parser-conflict/README.md) | CWE-436 | A06:2025 | executable |
| [Unicode path validation](unicode-path-validation/README.md) | CWE-180 | A05:2025 | executable |
| [Password reset replay](password-reset-replay/README.md) | CWE-640 | A07:2025 | executable |
| [Webhook signature](webhook-signature/README.md) | CWE-347 | A04:2025 | executable |
| [Decompression amplification](decompression-amplification/README.md) | CWE-409 | A06:2025 | executable |
| [Session expiration](session-expiration/README.md) | CWE-613 | A07:2025 | executable |
| [Partial HMAC comparison](partial-signature/README.md) | CWE-187 | A07:2025 | executable |
| [Client-controlled price](client-price/README.md) | CWE-602 | A06:2025 | executable |
| [Permissive origin regex](regex-origin/README.md) | CWE-625 | A01:2025 | executable |
| [Signed action replay](signed-action-replay/README.md) | CWE-294 | A07:2025 | executable |
| [Double-decoding path traversal](double-decoding-traversal/README.md) | CWE-22 | A01:2025 | executable |
| [Item-name template injection](item-template-injection/README.md) | CWE-1336 | A05:2025 | executable |
| [CGI redirect response splitting](cgi-redirect-splitting/README.md) | CWE-113 | A05:2025 | executable |
| [DNS rebinding SSRF](dns-rebinding-ssrf/README.md) | CWE-918 | A01:2025, API7:2023 | handler-model |
| [SVG resource SSRF](svg-resource-ssrf/README.md) | CWE-918 | A01:2025, API7:2023 | handler-model |
| [Remote-file import SSRF](remote-import-ssrf/README.md) | CWE-918 | A01:2025, API7:2023 | handler-model |
| [TAR symlink escape](tar-symlink-escape/README.md) | CWE-59 | A01:2025 | executable |
| [Factory authentication bypass](factory-auth-bypass/README.md) | CWE-288 | A07:2025 | executable |
| [Query-clause authorization bypass](query-clause-authorization/README.md) | CWE-863 | A01:2025 | executable |
| [Backslash open redirect](backslash-open-redirect/README.md) | CWE-601 | A01:2025 | executable |
| [Log4Shell: message lookup injection](log4shell-lookup/README.md) | CWE-917 | A05:2025 | handler-model |
| [TeamCity: dispatch authentication bypass](teamcity-dispatch-bypass/README.md) | CWE-288 | A07:2025, API5:2023 | handler-model |
| [Confluence: pre-auth expression evaluation](confluence-expression-dispatch/README.md) | CWE-917 | A05:2025 | handler-model |
| [Spring4Shell: class-loader property binding](spring4shell-binding/README.md) | CWE-915 | A01:2025 | handler-model |
| [Jenkins CLI: pre-auth file expansion](jenkins-cli-atfile/README.md) | CWE-73 | A01:2025 | executable |
| [FortiOS: forwarded-header authentication bypass](fortios-forwarded-auth/README.md) | CWE-288 | A07:2025 | handler-model |
| [Confluence: setup-state binding](confluence-setup-reopen/README.md) | CWE-915 | A01:2025 | handler-model |
| [GitLab: unverified reset recipients](gitlab-reset-recipients/README.md) | CWE-640 | A07:2025 | handler-model |
| [MinIO: bootstrap credential disclosure](minio-bootstrap-disclosure/README.md) | CWE-306 | A07:2025 | handler-model |
| [ActiveMQ: unchecked throwable construction](activemq-openwire-type/README.md) | CWE-470 | A05:2025 | handler-model |
| [Zabbix: role projection SQL injection](zabbix-role-projection/README.md) | CWE-89 | A05:2025 | executable |
| [ImageTragick: delegate shell injection](imagetragick-delegate/README.md) | CWE-78 | A05:2025 | executable |
| [Apache HTTP Server: proxy request splitting](apache-proxy-request-splitting/README.md) | CWE-444 | A05:2025 | executable |
| [Monetary rounding](monetary-rounding/README.md) | CWE-1339, CWE-682 | A06:2025 | executable |
| [LDAP filter injection](ldap-injection/README.md) | CWE-90 | A05:2025 | handler-unit |
| [XPath predicate injection](xpath-injection/README.md) | CWE-643 | A05:2025 | executable |
| [XML entity expansion (Billion Laughs)](xml-entity-expansion/README.md) | CWE-776 | A02:2025, A06:2025 | handler-unit |
| [Regular expression denial of service (ReDoS)](redos/README.md) | CWE-1333 | A06:2025 | handler-unit |
| [JWT algorithm confusion](jwt-alg-confusion/README.md) | CWE-347 | A04:2025, A07:2025 | executable |
| [Cryptographic stream-cipher nonce reuse](crypto-nonce-reuse/README.md) | CWE-323, CWE-329, CWE-327 | A04:2025 | executable |
| [Weak PRNG token generation](weak-prng-token/README.md) | CWE-338 | A04:2025, A07:2025 | executable |
| [phpAfterShell: non-atomic session overwrite](phpaftershell-session-overwrite/README.md) | CWE-367, CWE-502 | A06:2025, A08:2025 | handler-model |
| [PHP: upload-progress session serializer mismatch](php-session-serializer-mismatch/README.md) | CWE-436, CWE-502 | A06:2025, A08:2025 | handler-model |
| [PHP-FPM: persistent FastCGI request smuggling](php-fpm-request-smuggling/README.md) | CWE-444 | A06:2025, A10:2025 | handler-model |
| [Signing key used past its expiration](crypto-key-lifecycle/README.md) | CWE-324 | A04:2025 | configuration-review |
| [Insufficient RSA key strength](crypto-rsa-strength/README.md) | CWE-326 | A04:2025 | configuration-review |
| [Password hash without a salt](crypto-password-salt/README.md) | CWE-759 | A04:2025 | configuration-review |
| [RSA encryption without OAEP](crypto-rsa-encryption-padding/README.md) | CWE-780 | A04:2025 | configuration-review |
| [Puppet Enterprise: rich-data report deserialization](puppet-rich-data-deserialization/README.md) | CWE-502 | A08:2025 | handler-model |
| [WordPress Core: upgrade staging TOCTOU](wordpress-upgrade-toctou/README.md) | CWE-367, CWE-434 | A06:2025, A08:2025 | handler-model |
| [LiteLLM: custom guardrail sandbox escape](litellm-guardrail-sandbox-escape/README.md) | CWE-94, CWE-693 | A05:2025, LLM05:2025 | handler-model |
| [Apache Axis: legacy SOAP/XML-RPC unsafe reflection](axis-unsafe-reflection/README.md) | CWE-470 | A06:2025, A08:2025 | handler-model |
| [Drupal Fail2Install: DB exhaustion installer reopen](drupal-fail2install-reopen/README.md) | CWE-636, CWE-288 | A01:2025, A10:2025 | handler-model |
| [Acronis Backup: recovery authorization bypass](acronis-backup-authz-bypass/README.md) | CWE-863 | A01:2025, API1:2023 | handler-model |
