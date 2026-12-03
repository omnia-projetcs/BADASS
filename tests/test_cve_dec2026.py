"""Verify late Nov / Dec 2026 named CVE models (NGINX HTTP/3, Puppet, WordPress, LiteLLM, Axis, Drupal, Acronis)."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

from test_named_cves import load, workspace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lab import read_catalog, validate
from runner import prepare, process, run_cases

DEC2026_IDS = {
    "c/nginx-http3-quic-uaf": ["CVE-2026-121810"],
    "python/puppet-rich-data-deserialization": ["CVE-2026-115731"],
    "python/wordpress-upgrade-toctou": ["CVE-2026-119977"],
    "python/litellm-guardrail-sandbox-escape": ["CVE-2026-40217"],
    "python/axis-unsafe-reflection": ["CVE-2026-90436"],
    "python/drupal-fail2install-reopen": ["CVE-2026-132165", "CVE-2026-136716"],
    "python/acronis-backup-authz-bypass": ["CVE-2026-87887"],
}


class Dec2026CatalogTests(unittest.TestCase):
    def test_dec2026_contracts_validate_and_run(self):
        catalog = read_catalog()
        self.assertEqual(validate(catalog), len(catalog))
        cases = [c for c in catalog if c["id"] in DEC2026_IDS]
        self.assertEqual({c["id"] for c in cases}, set(DEC2026_IDS))
        for case in cases:
            self.assertEqual(case["cve"], DEC2026_IDS[case["id"]])
            self.assertTrue(case["references"])
            for kind in ("benign", "attack", "robustness"):
                self.assertTrue(any(t["kind"] == kind for t in case["tests"]), (case["id"], kind))
        if not shutil.which("cc"):
            cases = [c for c in cases if c["language"] != "c"]
        records, failed = run_cases(cases, strict=True)
        self.assertFalse(failed, json.dumps(records, indent=2))
        self.assertEqual(sum(len(r["checks"]) for r in records), 2 * sum(len(c["tests"]) for c in cases))


@unittest.skipUnless(shutil.which("cc"), "Native CVE regressions require a C compiler")
class Dec2026NativeEvidenceTests(unittest.TestCase):
    def test_asan_observes_uaf_in_nginx_http3_quic_drain(self):
        case = next(c for c in read_catalog() if c["id"] == "c/nginx-http3-quic-uaf")
        with tempfile.TemporaryDirectory() as directory:
            build = Path(directory)
            command = prepare(case, "vulnerable", build)
            result = process(
                command + ["drain:/api"],
                build,
                env_overrides={"ASAN_OPTIONS": "detect_leaks=0:halt_on_error=1"},
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("AddressSanitizer: heap-use-after-free", result.stderr)
            self.assertIn("READ of size", result.stderr)
            self.assertIn(case["vulnerable"], result.stderr)


class Dec2026HandlerEvidenceTests(unittest.TestCase):
    def test_handler_side_effects_occur_only_in_vulnerable_variants(self):
        scenarios = [
            (
                "puppet-rich-data-deserialization",
                {"agent_cert": "CA-SIGNED:node01", "report": [{"__pcore_type__": "ExecTask", "command": "marker-run"}]},
                "report-exec.txt",
            ),
            (
                "wordpress-upgrade-toctou",
                {"staged_file": "setup.php", "request_path": "/wp-content/upgrade/core-staging/setup.php"},
                "staged-ran.txt",
            ),
            (
                "litellm-guardrail-sandbox-escape",
                {"text": "hello", "rule": {"custom_code": "_emit_escape('escaped'); result = False"}},
                "sandbox-escaped.txt",
            ),
            (
                "axis-unsafe-reflection",
                {"service": "RuntimeHelper", "method": "invoke", "arg": "axis-cmd"},
                "axis-reflected.txt",
            ),
            (
                "drupal-fail2install-reopen",
                {"path": "/core/install.php", "db_state": "exhausted", "admin_user": "rogue-admin"},
                "fail2install-admin.txt",
            ),
            (
                "acronis-backup-authz-bypass",
                {"token": "tok-viewer-a", "plan_id": "plan-1", "target": "vm-01"},
                "backup-restored.txt",
            ),
        ]
        for slug, payload, marker_name in scenarios:
            for variant in ("vulnerable", "fixed"):
                module = load(slug, variant)
                with self.subTest(case=slug, variant=variant), workspace() as work:
                    module.run(payload)
                    self.assertEqual((work / marker_name).exists(), variant == "vulnerable")


if __name__ == "__main__":
    unittest.main()
