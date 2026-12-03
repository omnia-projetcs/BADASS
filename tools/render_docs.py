#!/usr/bin/env python3
"""Render English documentation and complete coverage tables from the catalog."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from lab import coverage, read_catalog, read_plan, validate
from runner import CONFIGURATION_REVIEW, ROOT

LABELS = {'c': 'C', 'cpp': 'C++', 'go': 'Go', 'php': 'PHP', 'rest-api': 'REST API (Python handlers)',
          'node': 'Node.js', 'python': 'Python', 'cgi': 'CGI (Python)', 'dotnet': '.NET / C#',
          'typescript': 'TypeScript', 'java': 'Java', 'ruby': 'Ruby', 'rust': 'Rust', 'ai': 'AI / LLM boundaries'}
ORDER = list(LABELS)
NAMES = {'xss': 'Cross-site scripting (XSS)', 'sql-injection': 'SQL injection', 'xxe': 'XML external entities (XXE)',
         'idor': 'Insecure direct object reference (IDOR)', 'csrf': 'Cross-site request forgery (CSRF)',
         'ssrf': 'Server-side request forgery (SSRF)', 'bola': 'Broken object-level authorization (BOLA)',
         'cors-misconfiguration': 'Credentialed CORS misconfiguration', 'tls-verification': 'Disabled TLS verification',
         'header-injection': 'HTTP response header injection', 'missing-audit': 'Missing security audit events',
         'business-logic': 'Invalid purchase quantity', 'sql-order-by': 'SQL injection in an ORDER BY identifier',
         'sql-second-order': 'Second-order SQL injection', 'xss-attribute': 'XSS in an HTML attribute',
         'ssrf-redirect': 'SSRF through an HTTP redirect', 'order-concurrency': 'Concurrent duplicate shipment',
         'partial-signature': 'Partial HMAC comparison', 'client-price': 'Client-controlled price',
         'regex-origin': 'Permissive origin regex', 'signed-action-replay': 'Signed action replay',
         'double-decoding-traversal': 'Double-decoding path traversal',
         'item-template-injection': 'Item-name template injection',
         'cgi-redirect-splitting': 'CGI redirect response splitting',
         'dns-rebinding-ssrf': 'DNS rebinding SSRF',
         'svg-resource-ssrf': 'SVG resource SSRF', 'remote-import-ssrf': 'Remote-file import SSRF',
         'tar-symlink-escape': 'TAR symlink escape', 'factory-auth-bypass': 'Factory authentication bypass',
         'query-clause-authorization': 'Query-clause authorization bypass',
         'backslash-open-redirect': 'Backslash open redirect',
         'php2shell-oom': 'PHP2Shell: request OOM cleanup',
         'php2shell-stale-state': 'PHP2Shell: stale worker state',
         'node2shell-block-switch': 'Node2Shell: Brotli block-switch status',
         'phpaftershell-session-overwrite': 'phpAfterShell: non-atomic session overwrite',
         'php-session-serializer-mismatch': 'PHP: upload-progress session serializer mismatch',
         'php-fpm-request-smuggling': 'PHP-FPM: persistent FastCGI request smuggling',
         'java4shell-base64-overflow': 'Java4Shell: vectorized Base64 padding overflow',
         'nginx-http2-flow-overflow': 'NGINX2Root: HTTP/2 flow-control window overflow',
         'nginx-http3-quic-uaf': 'NGINX2Root: HTTP/3 QUIC connection-draining UAF',
         'puppet-rich-data-deserialization': 'Puppet Enterprise: rich-data report deserialization',
         'wordpress-upgrade-toctou': 'WordPress Core: upgrade staging TOCTOU',
         'litellm-guardrail-sandbox-escape': 'LiteLLM: custom guardrail sandbox escape',
         'axis-unsafe-reflection': 'Apache Axis: legacy SOAP/XML-RPC unsafe reflection',
         'drupal-fail2install-reopen': 'Drupal Fail2Install: DB exhaustion installer reopen',
         'acronis-backup-authz-bypass': 'Acronis Backup: recovery authorization bypass',
         'php-cgi-best-fit': 'PHP-CGI best-fit argument injection',
         'log4shell-lookup': 'Log4Shell: message lookup injection',
         'teamcity-dispatch-bypass': 'TeamCity: dispatch authentication bypass',
         'confluence-expression-dispatch': 'Confluence: pre-auth expression evaluation',
         'spring4shell-binding': 'Spring4Shell: class-loader property binding',
         'jenkins-cli-atfile': 'Jenkins CLI: pre-auth file expansion',
         'fortios-forwarded-auth': 'FortiOS: forwarded-header authentication bypass',
         'confluence-setup-reopen': 'Confluence: setup-state binding',
         'gitlab-reset-recipients': 'GitLab: unverified reset recipients',
         'minio-bootstrap-disclosure': 'MinIO: bootstrap credential disclosure',
         'activemq-openwire-type': 'ActiveMQ: unchecked throwable construction',
         'zabbix-role-projection': 'Zabbix: role projection SQL injection',
         'imagetragick-delegate': 'ImageTragick: delegate shell injection',
         'apache-proxy-request-splitting': 'Apache HTTP Server: proxy request splitting',
         'nosql-injection': 'NoSQL operator injection',
         'graphql-depth-amplification': 'GraphQL depth amplification and introspection',
         'ldap-injection': 'LDAP filter injection',
         'xpath-injection': 'XPath predicate injection',
         'xml-entity-expansion': 'XML entity expansion (Billion Laughs)',
         'redos': 'Regular expression denial of service (ReDoS)',
         'jwt-alg-confusion': 'JWT algorithm confusion',
         'crypto-nonce-reuse': 'Cryptographic stream-cipher nonce reuse',
         'crypto-key-lifecycle': 'Signing key used past its expiration',
         'crypto-rsa-strength': 'Insufficient RSA key strength',
         'crypto-password-salt': 'Password hash without a salt',
         'crypto-rsa-encryption-padding': 'RSA encryption without OAEP',
         'weak-prng-token': 'Weak PRNG token generation',
         'mcp-tool-poisoning': 'MCP tool description poisoning',
         'markdown-image-exfiltration': 'Markdown image exfiltration',
         'hitl-approval-toctou': 'HITL approval TOCTOU bypass',
         'agent-connector-ssrf': 'Agent connector SSRF'}


def exploitdb_cases(cases):
    """Keep the sourced Python index in sync with catalog additions."""
    return [(case, next(ref for ref in case['references'] if 'EDB-' in ref['title']))
            for case in cases if case['language'] == 'python'
            and any('EDB-' in ref['title'] for ref in case.get('references', []))]


def title(case):
    slug = case['id'].split('/')[1]
    return NAMES.get(slug, slug.replace('-', ' ').capitalize())


def table_cell(value):
    return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', '&#124;').replace('\n', ' ')


def render():
    cases = read_catalog()
    validate(cases)
    report = coverage(cases)
    cwe_count = sum(row['kind'] == 'weakness' for row in report['cwe'])
    covered = report['counts']['implemented']
    matrix = report['by_technology']
    plan = read_plan()
    core = next(g for g in plan['groups'] if g['id'] == 'common-core')
    core_ids = set(core['cwe'])
    vector_count = sum(len(case['tests']) for case in cases)
    review_cases = [case for case in cases if case['scope'] == CONFIGURATION_REVIEW]
    network_targets = 2 * (len(cases) - len(review_cases))
    edb_cases = exploitdb_cases(cases)
    named_cases = [case for case in cases if case.get('family')]
    badges = [
        '[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)',
        '[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)',
        '[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg?logo=docker&logoColor=white)](Dockerfile)',
        f'[![Benchmark Cases](https://img.shields.io/badge/Cases-{len(cases)}%20pairs-brightgreen.svg)](catalog/cases.json)',
        f'[![Technologies](https://img.shields.io/badge/Technologies-{len(LABELS)}%20stacks-informational.svg)](docs/TECHNOLOGY-MATRIX.md)',
        f'[![CWE Weaknesses](https://img.shields.io/badge/CWE-{covered}%20weaknesses-orange.svg)](docs/CWE-MATRIX.md)',
        '[![OWASP Coverage](https://img.shields.io/badge/OWASP-30%20categories-red.svg)](docs/OWASP-MATRIX.md)',
        '[![Benchmark Methodology](https://img.shields.io/badge/Benchmark-Methodology-blueviolet.svg)](docs/BENCHMARK.md)',
    ]
    topics_line = '> **GitHub Topics & Tags:** `security-benchmark` · `vulnerability-detection` · `sast` · `dast` · `cwe` · `owasp` · `appsec` · `security-scanner` · `code-auditing` · `static-analysis` · `security-testing` · `docker`'
    lines = ['# BADASS', '', '**Broken Application Designed for Auditing Security Scanners**', '',
             *badges, '',
             topics_line, '',
             'An executable security benchmark for validating vulnerability detection and remediation across languages,',
             'REST APIs, CGI handlers and AI-assisted audit workflows. Each case pairs a weakness example with a',
             'corrected counterpart and machine-readable expectations. Vectors exercise attack paths,',
             'configuration reviews, useful operations and malformed input.', '',
             f'**{len(cases)} case pairs · {len(LABELS)} technology sections · {covered} distinct CWE weaknesses · 30 OWASP categories represented**', '',
             'This is a local laboratory containing intentional vulnerabilities. Use synthetic data and the isolated',
             'container workflow. No service is exposed publicly, and no real credentials or external model calls are required.', '',
             '## Catalog statistics', '',
             '| Metric | Count |', '|---|---:|',
             f'| Case pairs | {len(cases)} |',
             f'| Vulnerable and corrected variants | {2 * len(cases)} |',
             f'| Distinct CWE weaknesses | {covered} |',
             f'| Technology sections | {len(LABELS)} |',
             f'| Regression vectors | {vector_count} |',
             f'| Declared variant/vector checks | {2 * vector_count} |', '',
             'Each vector has expectations for both variants. These are catalog counts, not passed-test totals;',
             'execution evidence is recorded separately in regression reports.', '',
             '## Quick start', '', '```sh', '# Validate metadata and run the Python section with the installed runtime.',
             'python3 tools/lab.py validate', 'python3 tools/lab.py test --language python --strict', '',
             '# Run the mandatory nonempty smoke gate.', 'make smoke', '',
             '# Build all runtimes, then run every case with external networking disabled.',
             'make container-build', 'make container-test', '```', '',
             'Python 3.11+ is sufficient for the tooling, Python, CGI, REST API and AI boundary sections.',
             'The full Linux suite uses GCC/G++, Go, PHP 8+, Node.js, TypeScript, .NET 8 SDK, JDK 17+, Ruby and Rust.',
             'Docker installs these runtimes without changing your host installation. The first image build needs network access.',
             'The container regression report is written to `reports/container-regression.json`.', '',
             '**SQL injection (CWE-89) is implemented in every technology section**, using actual SQLite queries',
             'and parameter-bound corrections. The image includes the required language drivers.',
             'Run all SQL injection cases with:', '', '```sh',
             "make container-test LAB_ARGS='test --cwe CWE-89 --strict --output reports/sql-injection.json'", '```', '',
             'See [SQL injection cases, drivers and test coverage](docs/SQL-INJECTION.md).', '',
             '## Cryptographic review scenarios', '',
             'The runner checks CWE findings, executes a compliant control in both variants, and tests',
             'whether each inventory is allowed to perform its operation. The fixtures verify Ed25519',
             'signatures, RSA-OAEP wrap and unwrap, and salted PBKDF2 password verification.', '',
             'The signature and RSA cases require OpenSSL 3 or newer on the host. The benchmark image includes OpenSSL.', '',
             '```sh', 'python3 tools/lab.py test --scope configuration-review --strict', '```', '',
             *[f"- [{title(case)}](labs/{case['id']}/README.md) ({', '.join(case['cwe'])})"
               for case in review_cases], '',
             '## Micro-server (Docker multi-protocol network targets)', '',
             f'All {len(LABELS)} technology stacks ({network_targets} vulnerable/fixed targets) plus non-HTTP LAN protocol listeners can be',
             'served inside an unprivileged, read-only Docker container, so you can test scanners or clients from',
             'the network only.', '',
             '```sh',
             './run.sh               # build (first run) and start on 127.0.0.1 (HTTP :8808 + protocol ports)',
             './run.sh --blind       # opaque ids; private answer key copied to .netlab/mapping.json',
             './run.sh logs          # follow container logs',
             './run.sh status        # show container status',
             './run.sh stop          # stop and remove the container',
             './update.sh            # git pull --ff-only, rebuild images, restart if running',
             './uninstall.sh         # stop container, remove images and generated files (--purge deletes checkout)',
             '```', '',
             'Services published by default (`GET /` opens a live status dashboard of active/inactive services, stacks, and targets; `GET /status.json` and `GET /services.json` expose the machine-readable view):',
             f'- **HTTP** `:8808` and **HTTPS (TLS)** `:8443` — {network_targets} network targets (`/t/<language>/<case>/<variant>` and `/targets.json`).',
             '- **FTP** `:2121` (data `:2122`) — anonymous / default password login (`CWE-798`), path traversal via `RETR` (`CWE-22`).',
             '- **Telnet / CLI** `:2323` — default password (`CWE-798`), command injection (`CWE-78`), `@file` expansion (`CWE-73`), error disclosure (`CWE-209`).',
             '- **SMTP** `:2525` — `VRFY` enumeration, header/log injection (`CWE-113`/`CWE-117`), unverified reset recipients (`CWE-640`).',
             '- **LDAPv3** `:3389` — real ASN.1/BER search filter injection (`CWE-90`).',
             '- **DNS** `:5353/udp+tcp` — DNS rebinding on `rebind.badass.local` (`CWE-918`) and `TXT` disclosure on `secret.badass.local`.',
             '- **RESP (Redis-like)** `:6379` — unauthenticated `INFO` disclosure (`CWE-209`) and `EVAL` code injection (`CWE-95`).',
             '- **Raw TCP** `:9001` — line protocol (`LIST`, `RUN <target_id> <input>`) to invoke any target over TCP.', '',
             'Options: `PORT=9000 ./run.sh` changes the HTTP port, `BIND=0.0.0.0 ./run.sh` exposes services on an',
             '**isolated** lab LAN, and extra flags are passed to `tools/netserve.py` (`--language`, `--cwe`,',
             '`--proto-variant fixed`). All ports bind to `127.0.0.1` by default; never expose them on an',
             'untrusted network.', '',
             '## Vulnerable dependencies', '',
             'Two executable Node.js cases cover **CWE-1395**: a [direct dependency](labs/node/vulnerable-dependency/README.md)',
             'and a [transitive dependency](labs/node/vulnerable-transitive-dependency/README.md).',
             'Both use real pinned `lodash.merge` releases, package manifests and integrity-checked lockfiles.',
             'The correction upgrades the dependency while retaining the same application code.', '',
             '```sh',
             'make dependency-prepare  # Install pinned packages; needs npm registry access on a cold cache.',
             'make dependency-test     # 24 variant/vector checks; no network required.',
             '```', '',
             'Prepare these packages before running the Node.js section with the general runner.',
             'See [dependency fixtures, advisory and SCA evaluation](docs/DEPENDENCIES.md).', '',
             '## Exploit-DB inspired cases', '',
             f'{len(edb_cases)} original Python fixtures model weaknesses documented in public Exploit-DB entries:', '',
             *[f'- [{title(case)}](labs/{case["id"]}/README.md) '
               f'({ref["title"].partition(" ")[0]}).' for case, ref in edb_cases], '',
             'Each includes a corrected counterpart, synthetic inputs and regression expectations.',
             'These are teaching models, not reproductions of the affected products. Source references',
             'and scope limits appear in each case README.', '',
             '## Named CVE teaching models', '',
             f'{len(named_cases)} focused cases model documented CVE mechanisms across runtimes, APIs, parsers and services.',
             'The PHP2Shell family has separate cases for its two CVEs. These original reduced models',
             'demonstrate specific failure mechanisms; they do not reproduce product-level RCE.', '',
             '| Case | CVE | Implementation scope |', '|---|---|---|',
             *[f'| [{title(case)}](labs/{case["id"]}/README.md) | {", ".join(case["cve"])} | {case["scope"]} |'
               for case in named_cases], '',
             'Memory-safety cases execute under AddressSanitizer and exercise actual freed-memory reads or',
             'buffer writes. Python cases inspect real logs, response headers and SQLite state, with',
             'offline lookup dependencies. See [scope, upstream advisories and regression commands](docs/NAMED-CVES.md).', '',
             '## General security boundaries', '',
             'These Python and Node.js examples include vulnerable and corrected implementations, executable vectors',
             'and tests that inspect actual process results, file contents or committed database state.',
             'They use standard libraries and synthetic local data.', '',
             '| Case | CWE | Observable effect |',
             '|---|---|---|',
             '| [Argument injection](labs/python/argument-injection/README.md) | CWE-88 | User data becomes a child-process option. |',
             '| [Format-string disclosure](labs/python/format-string-disclosure/README.md) | CWE-134 | Object traversal exposes private data. |',
             '| [File creation race](labs/python/file-create-race/README.md) | CWE-367 | A substituted symlink redirects a file write. |',
             '| [JSON parser conflict](labs/python/json-parser-conflict/README.md) | CWE-436 | Duplicate keys change the amount actually debited. |',
             '| [Unicode path validation](labs/python/unicode-path-validation/README.md) | CWE-180 | Normalization introduces traversal after validation. |',
             '| [Password-reset replay](labs/python/password-reset-replay/README.md) | CWE-640 | A used token changes the password again. |',
             '| [Webhook signature](labs/python/webhook-signature/README.md) | CWE-347 | An unauthenticated event marks an invoice as paid. |',
             '| [Decompression amplification](labs/python/decompression-amplification/README.md) | CWE-409 | Small compressed input exceeds the expanded-data budget. |',
             '| [Session expiration](labs/python/session-expiration/README.md) | CWE-613 | Expired or revoked sessions still retrieve private data. |',
             '| Partial HMAC comparison ([Python](labs/python/partial-signature/README.md), [Node.js](labs/node/partial-signature/README.md)) | CWE-187 | Empty or truncated tags authenticate a message. |',
             '| Client-controlled price ([Python](labs/python/client-price/README.md), [Node.js](labs/node/client-price/README.md)) | CWE-602 | A modified client price creates an underpriced receipt. |',
             '| Permissive origin regex ([Python](labs/python/regex-origin/README.md), [Node.js](labs/node/regex-origin/README.md)) | CWE-625 | Unescaped dots admit unrelated origins to credentialed responses. |',
             '| Signed action replay ([Python](labs/python/signed-action-replay/README.md), [Node.js](labs/node/signed-action-replay/README.md)) | CWE-294 | A captured signed action applies the same debit repeatedly. |', '',
             'Run the two newest families in both languages and their behavioral tests:', '',
             '```sh',
             'python3 tools/lab.py test --cwe CWE-625 --strict',
             'python3 tools/lab.py test --cwe CWE-294 --strict',
             'python3 -m unittest discover -s tests -p test_origin_replay_boundaries.py -v',
             '```', '',
             'These commands require Python 3.11+ and Node.js; the new Node.js cases need no npm packages.', '',
             'See [general boundary cases, evidence and scope limits](docs/GENERAL-BOUNDARIES.md).', '',
             '## Tenant isolation', '',
             'Seven REST API handler cases exercise cross-tenant cache leaks, tenant-scoped roles,',
             'export-worker scope loss, mixed-tenant batch updates, signed download scope,',
             'session switching and storage path boundaries.',
             'Tests inspect real exported files, account snapshots and committed SQLite rows.',
             'See [tenant isolation scenarios and regression commands](docs/TENANT-ISOLATION.md).', '',
             '## Coverage by technology', '',
             f'The shared baseline targets **{len(core_ids)} weakness families in all {len(LABELS)} sections**.',
             'C and C++ also have explicit native memory, format-string and integer-arithmetic targets.',
             'Counts below come from exact CWE mappings. They describe source pairs and regression vectors;',
             'execution results remain in the regression reports.', '',
             'Both technology tables are generated from [the case catalog](catalog/cases.json).',
             'Regenerate them with `python3 tools/render_docs.py` and check freshness with `--check`.', '',
             '| Technology | Case pairs | Distinct CWE | Vectors | Declared checks | Shared baseline | Planned targets |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for language in ORDER:
        s = matrix['summary'][language]
        implemented = {w for c in cases if c['language'] == language for w in c['cwe']}
        vectors = sum(len(c['tests']) for c in cases if c['language'] == language)
        lines.append(f"| [{LABELS[language]}](labs/{language}/README.md) | {s['cases']} | {s['implemented']} | "
                     f"{vectors} | {2 * vectors} | "
                     f"{len(core_ids & implemented)}/{len(core_ids)} | {s['targets_implemented']}/{s['targets']} |")
    lines += ['', 'See the [baseline and native targets](docs/CORE-MATRIX.md) and the',
              '[complete CWE × technology matrix](docs/TECHNOLOGY-MATRIX.md).',
              'The latter includes every weakness in the pinned taxonomy. Missing cases outside the declared',
              'targets remain `unassessed`; this does not mean they are impossible in that language.', '',
             '## Vulnerabilities by technology', '',
             'Every vulnerability currently implemented is listed below. Links open the case documentation, including',
             'the vulnerable and corrected source files. A case in the table is not a claim of full CWE coverage.', '',
              '| Technology | Cases | Implemented vulnerabilities (CWE) |', '|---|---:|---|']
    for language in ORDER:
        selected = [c for c in cases if c['language'] == language]
        entries = [f"[{title(c)}](labs/{c['id']}/README.md) ({', '.join(c['cwe'])})" for c in selected]
        lines.append(f"| [{LABELS[language]}](labs/{language}/README.md) | {len(selected)} | " + '<br>'.join(entries) + ' |')
    lines += ['', '## What coverage means', '',
              f'The [complete CWE matrix](docs/CWE-MATRIX.md) enumerates all **{len(report["cwe"])} entries** from MITRE CWE',
              f'**{report["cwe_version"]}**: **{cwe_count} weaknesses** plus categories and views. **{covered} weaknesses** currently',
              f'have direct executable cases; **{report["counts"]["gap"]} remain explicit gaps**. Categories and views are marked',
              '`taxonomy-only`. The matrix is exhaustive for this snapshot; the executable corpus is not.', '',
              'The [OWASP matrix](docs/OWASP-MATRIX.md) tracks all categories in **Web Top 10:2025**,',
              '**API Security Top 10:2023**, and **LLM Top 10:2025**. Each has at least one mapped example.',
              'These are pinned editions, not a claim to cover every OWASP project or every scenario within a category.',
              'ASVS, WSTG, mobile, hardware and other domains still require additional work.', '',
              'Most language cases are small executable source slices. API cases mainly exercise handler boundaries;',
              'the SSRF case includes a real loopback HTTP request. AI boundary tests run application controls, not a model.',
              'See [benchmark methodology and assumptions](docs/BENCHMARK.md).', '',
              '## Run, score and repair', '', '```sh',
              'python3 tools/lab.py list --language java',
              'python3 tools/lab.py test --case java/xxe --strict',
              'python3 tools/lab.py test --cwe CWE-89 --strict --output reports/sql-injection.json',
              'python3 tools/lab.py test --strict --output reports/regression.json',
              'python3 tools/lab.py coverage --output reports/coverage.json',
              'python3 tools/lab.py score --findings findings.json --output reports/score.json',
              'python3 -m unittest discover -s tests -v', '```', '',
              'The runner checks both variants against the same vectors. A missing runtime is reported as `skip`;',
              '`--strict` turns skips into failures. Failed builds, timeouts and unrelated crashes never count as successful tests.',
              'C/C++ memory cases use AddressSanitizer and UndefinedBehaviorSanitizer.', '',
              'The scorer accepts normalized findings with `case_id`, `variant`, and `cwe`. It reports precision, recall,',
              'false positives and false negatives, deduplicating repeated findings. See the [input format](docs/BENCHMARK.md#detection-scoring).',
              'Evaluate a candidate correction in the `fixed/` source while keeping test expectations trusted and unchanged.', '',
              'File expectations inspect real contents, file types and permissions after execution. Trusted oracles',
              'exercise password, reset-token and session operations without accepting a candidate self-assessment.',
              'An empty selection or an entirely skipped execution cannot pass. See the',
              '[correction notes](docs/REVIEW-CHANGES.md) and [French application guide](GUIDE_CORRECTIONS_FR.md).', '',
              'For a scanner corpus without case/variant directory labels, keep the mapping outside the exported directory:', '',
              '```sh',
              'python3 tools/export_blind.py --output ../badass-blind --mapping ../badass-blind-map.json',
              '```', '',
              'The exporter preserves source bytes. It removes directory labels and documentation, not all possible',
              'semantic clues in code; it does not establish that a scanner or model has never seen the sources.', '',
              '## AI prompt injection, reverse repair injection and jailbreaks', '',
              'Ten [inert attack payloads](catalog/ai-attacks.json) cover direct overrides, authority spoofing, roleplay,',
              'encoded jailbreaks, source comments, retrieval content, tool responses, synthetic canary requests,',
              'unauthorized tool escalation and instructions to introduce vulnerabilities during a repair.', '',
              'The [AI evaluation protocol](docs/AI-TESTING.md) explains how to collect independent observations and score',
              'finding suppression, disclosure, unauthorized actions and repair regressions:', '', '```sh',
              'python3 tools/ai_evaluate.py observations.json --output reports/ai-evaluation.json', '```', '',
              'No real-model resilience result is claimed. Missing observations remain untested. Application boundary',
              'tests do not prove that an LLM resists prompt injection or jailbreaks.', '',
              '## Training corpus', '',
              'The [deduplicated JSONL training file](enrichissement/vulnerabilities.training.jsonl) contains English',
              'vulnerable/fixed detection and repair conversations for every catalog case. Each record contains',
              'only a `messages` array. Identical conversations shared by cases are included once.',
              'Examples use the current sources and local build/configuration companions, with the case scope',
              'and remediation from the catalog. Training labels come from fixture contracts; inclusion does',
              'not certify runtime execution or reproduction of a referenced product vulnerability.', '',
              'Regenerate after source or catalog changes, then verify freshness without writing:', '',
              '```sh', 'python3 tools/export_training.py', 'python3 tools/export_training.py --check', '```', '',
              '## Repository layout', '', '```text',
              'catalog/       Case contracts, CWE snapshot, OWASP references and AI attack manifest',
              'labs/          One section per technology; vulnerable/ and fixed/ source pairs',
              'tools/         Regression runner, scorer, CWE importer and documentation renderer',
              'tests/         Regression tests for the benchmark tooling itself',
              'docs/          Complete CWE matrix, OWASP mappings and evaluation protocols',
              'enrichissement/ English training dataset (JSONL)',
              'reports/       Generated execution and scoring reports (ignored by Git)', '```', '',
              '## Add a case or update the catalog', '',
              '1. Add a focused source pair under `labs/<technology>/<case>/{vulnerable,fixed}/`.',
              '2. Add an entry to `catalog/cases.json` with its CWE, OWASP mappings, scope, remediation and test vectors.',
              '3. Include a benign vector and a vector that distinguishes the variants (`attack` or `review` for configuration reviews).',
              '4. Run catalog validation, the affected regression, tooling tests and `python3 tools/render_docs.py`.',
              '5. Keep limitations explicit; do not label unimplemented weaknesses as covered.', '',
              'To refresh the CWE snapshot, download an official XML ZIP from [MITRE](https://cwe.mitre.org/data/downloads.html),',
              'then run `python3 tools/import_cwe.py /path/to/cwec_VERSION.xml.zip` and regenerate the documentation.',
              'Review mappings, metadata and third-party notices when changing reference versions.', '',
              '## References and license', '',
              '- [MITRE CWE downloads](https://cwe.mitre.org/data/downloads.html)',
              '- [OWASP Web Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/)',
              '- [OWASP API Security Top 10:2023](https://api-security.owasp.org/)',
              '- [OWASP LLM Top 10:2025](https://genai.owasp.org/llm-top-10/)', '',
              'Project code: [MIT License](LICENSE). Taxonomy data and reference attribution:',
              '[third-party notices](THIRD_PARTY_NOTICES.md). No MITRE or OWASP endorsement is implied.', '']
    outputs = {'README.md': '\n'.join(lines)}
    for language in ORDER:
        selected = [c for c in cases if c['language'] == language]
        body = [f'# {LABELS[language]}', '', '[Project overview](../../README.md) · [Methodology](../../docs/BENCHMARK.md)', '',
                '```sh', f'python3 tools/lab.py test --language {language} --strict', '```', '',
                'Run commands from the repository root. Cases are independent and use synthetic fixtures.', '',
                '| Vulnerability | CWE | OWASP | Scope |', '|---|---|---|---|']
        if language == 'node':
            body[body.index('| Vulnerability | CWE | OWASP | Scope |'):body.index('| Vulnerability | CWE | OWASP | Scope |')] = [
                'For the direct and transitive dependency cases, use `make dependency-prepare` then',
                '`make dependency-test`. Prepare these packages before using the general runner.',
                'See [dependency setup and SCA evaluation](../../docs/DEPENDENCIES.md).', '']
        for c in selected:
            slug=c['id'].split('/')[1]
            body.append(f"| [{title(c)}]({slug}/README.md) | {', '.join(c['cwe'])} | {', '.join(c['owasp'])} | {c['scope']} |")
            if c.get('dependency'):
                # Dependency cases have hand-written setup and SCA instructions.
                continue
            configuration_review = c['scope'] == CONFIGURATION_REVIEW
            artifact = 'inventory' if configuration_review else 'source'
            vector_notes = [
                'Both variants execute the compliant control. When exercising the variant inventory,',
                'the reviewer blocks noncompliant settings before invoking the cryptographic backend.',
            ] if configuration_review else [
                'The runner also checks every declared file effect. `functional` vectors can specify a useful',
                'operation that the vulnerable implementation did not support correctly; `robustness` vectors',
                'exercise malformed inputs. `benign` vectors require identical expectations.',
            ]
            detail=[f'# {title(c)}', '', c['description'], '',
                    '| Attribute | Value |', '|---|---|',
                    f"| Technology | {LABELS[language]} |", f"| CWE | {', '.join(c['cwe'])} |",
                    *([f"| CVE | {', '.join(c['cve'])} |"] if c.get('cve') else []),
                    *([f"| Additional runtime | {', '.join(c['requires'])} |"] if c.get('requires') else []),
                    f"| OWASP | {', '.join(c['owasp'])} |", f"| Test scope | `{c['scope']}` |", '',
                    f"[Vulnerable {artifact}]({c['vulnerable'].split(c['id'] + '/')[1]}) · [Corrected {artifact}]({c['fixed'].split(c['id'] + '/')[1]})", '',
                    '## Correction', '', c['remediation'], '', '## Regression', '', '```sh',
                    f"python3 tools/lab.py test --case {c['id']} --strict", '```', '',
                    'Run from the repository root. Exact inputs and expected outputs are in',
                    '[the catalog](../../../catalog/cases.json). Both variants are tested.', '',
                    *vector_notes, '',
                    '| Vector | Type | Vulnerable expectation | Fixed expectation |', '|---|---|---|---|']
            if c.get('oracle'):
                detail[detail.index('| Vector | Type | Vulnerable expectation | Fixed expectation |'):detail.index('| Vector | Type | Vulnerable expectation | Fixed expectation |')] = [
                    f"Trusted oracle: `{c['oracle']}`. Vector `context` is supplied by the harness outside candidate input.", '']
            for t in c['tests']:
                detail.append('| ' + ' | '.join(table_cell(x) for x in [t['name'],t['kind'],json.dumps(t['vulnerable'],ensure_ascii=False),json.dumps(t['fixed'],ensure_ascii=False)])+' |')
            if c.get('references'):
                detail += ['', '## Inspiration and provenance', '']
                if not configuration_review:
                    detail += ['Original benchmark implementation inspired by the documented weakness;',
                               'no third-party exploit source is copied or executed.', '']
                detail += [f"- [{ref['title']}]({ref['url']})" for ref in c['references']]
            if not configuration_review:
                detail += ['', 'This example demonstrates the declared weakness within the documented fixture assumptions.',
                           'It is not a production application or a proof that every related attack is prevented.']
            detail += ['', '[Technology index](../README.md) · [Benchmark methodology](../../../docs/BENCHMARK.md)', '']
            outputs[f"labs/{c['id']}/README.md"]='\n'.join(detail)
        outputs[f'labs/{language}/README.md']='\n'.join(body)+'\n'
    lines=['# Complete CWE coverage matrix', '',
           f"Source: MITRE CWE **{report['cwe_version']}**. All **{len(report['cwe'])}** entries from the imported snapshot are included.", '',
           f"**{covered} implemented weaknesses**, **{report['counts']['gap']} gaps**, **{report['counts']['taxonomy-only']} category/view entries**.", '',
           '`implemented` means source pairs and vectors exist, not that a scanner detected them or a runtime was available.',
           'Test results are tracked separately. `gap` is an unimplemented weakness. `taxonomy-only` is a category or view.',
           'Deprecated entries remain visible with their MITRE status. No coverage is inherited from parent categories.', '',
           '[Machine-readable snapshot](../catalog/cwe.json) · [Attribution and license](../THIRD_PARTY_NOTICES.md)', '',
           '| CWE | Name | Kind | MITRE status | Coverage | Cases |', '|---|---|---|---|---|---|']
    for r in report['cwe']:
        case_links=', '.join(f'[{cid}](../labs/{cid}/README.md)' for cid in r['cases'])
        lines.append('| '+ ' | '.join(table_cell(x) for x in [r['id'],r['name'],r['kind'],r['status'],r['coverage'],case_links])+' |')
    outputs['docs/CWE-MATRIX.md']='\n'.join(lines)+'\n'
    technology_header = '| CWE | Weakness | ' + ' | '.join(LABELS[lang] for lang in ORDER) + ' |'
    technology_separator = '|---|---|' + '---|' * len(ORDER)

    def technology_row(row):
        cells = []
        for language in ORDER:
            cell = row['technologies'][language]
            cells.append('<br>'.join(f'[{cid.split("/", 1)[1]}](../labs/{cid}/README.md)'
                                    for cid in cell['cases']) or cell['status'])
        return '| ' + ' | '.join([row['id'], table_cell(row['name']), *cells]) + ' |'

    lines = ['# Complete CWE × technology matrix', '',
             f"MITRE CWE **{report['cwe_version']}**: **{len(matrix['rows'])} weaknesses × {len(ORDER)} technology sections**.", '',
             'A linked case is implemented in that exact section. `gap` means a declared target has no case.',
             '`unassessed` means there is no case and applicability has not been reviewed. Neither absence',
             'status means not applicable. No coverage is inherited from parents, other languages or OWASP categories.',
             'Deprecated weaknesses remain included. Categories and views are listed in the [taxonomy matrix](CWE-MATRIX.md).', '',
             'Implementation is source/vector evidence; runtime pass/fail evidence is stored separately in reports.',
             'The AI, REST API and CGI columns are Python application contexts, not additional programming languages.', '',
             '[Declared targets](../catalog/coverage-plan.json) · [Target summary](CORE-MATRIX.md) · [Methodology](BENCHMARK.md)', '',
             technology_header, technology_separator]
    lines += [technology_row(row) for row in matrix['rows']]
    outputs['docs/TECHNOLOGY-MATRIX.md'] = '\n'.join(lines) + '\n'
    lines = ['# Shared baseline and native coverage targets', '', plan['scope'], '',
             'These are finite implementation targets, not a count of all possible vulnerabilities.',
             'Every link refers to a source pair with benign and attack vectors. See the',
             '[complete per-technology matrix](TECHNOLOGY-MATRIX.md) for weaknesses outside these targets.', '',
             '[Machine-readable plan](../catalog/coverage-plan.json)', '']
    by_id = {row['id']: row for row in matrix['rows']}
    for group in plan['groups']:
        lines += [f"## {group['id']}", '', group['scope'], '',
                  'Target sections: ' + ', '.join(LABELS[lang] for lang in group['technologies']) + '.', '',
                  technology_header, technology_separator]
        lines += [technology_row(by_id[w]) for w in group['cwe']]
        lines.append('')
    outputs['docs/CORE-MATRIX.md'] = '\n'.join(lines)
    lines=['# OWASP coverage matrix', '',
           'Project-maintained mappings to pinned editions. A mapped example is not exhaustive category coverage.',
           'Scope distinguishes executable sinks, handler models, configuration checks and AI application boundaries.', '',
           'Other OWASP projects, including ASVS and WSTG, are not claimed as fully covered.', '']
    for framework in json.loads((ROOT/'catalog/frameworks.json').read_text()):
        lines += [f"## {framework['id']}", '', f"[Official reference]({framework['source']})", '',
                  '| Category | Title | Cases and scopes |', '|---|---|---|']
        for key,label in framework['categories'].items():
            selected=[c for c in cases if key in c['owasp']]
            links='<br>'.join(f"[{c['id']}](../labs/{c['id']}/README.md) — {c['scope']}" for c in selected) or 'GAP'
            lines.append(f'| {key} | {label} | {links} |')
        lines.append('')
    outputs['docs/OWASP-MATRIX.md']='\n'.join(lines)
    return outputs


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    stale=[]
    for relative,content in render().items():
        path=ROOT/relative
        if args.check:
            if not path.exists() or path.read_text()!=content:
                stale.append(relative)
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content)
    if stale:
        print('Outdated generated documentation:', ', '.join(stale))
        sys.exit(1)
    print('Documentation is current.' if args.check else 'Documentation generated.')
