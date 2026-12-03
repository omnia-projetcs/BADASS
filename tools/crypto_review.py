"""Review cryptographic inventories and exercise approved fixture operations."""

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
import hashlib
import hmac
import json
from pathlib import Path
import secrets
import subprocess
import tempfile

RSA_BITS = 3072
PBKDF2_ITERATIONS = 600_000


def signing_key_expired(inventory):
    if inventory["operation"] != "sign":
        raise ValueError("expected a signing operation")
    cutoff = datetime.fromisoformat(inventory["signing_cutoff"])
    signed_at = datetime.fromisoformat(inventory["signed_at"])
    if cutoff.tzinfo is None or signed_at.tzinfo is None:
        raise ValueError("signing timestamps require UTC offsets")
    return signed_at >= cutoff


def rsa_key_too_small(inventory):
    bits = inventory["modulus_bits"]
    if inventory["algorithm"] != "RSA-OAEP" or type(bits) is not int or bits <= 0:
        raise ValueError("expected RSA-OAEP with a positive modulus size in bits")
    return bits < RSA_BITS


def password_salt_absent(inventory):
    salt_bytes = inventory["salt_bytes"]
    if inventory["derivation_function"] != "PBKDF2-HMAC-SHA256" or type(salt_bytes) is not int or salt_bytes < 0:
        raise ValueError("expected a PBKDF2-HMAC-SHA256 verifier with a nonnegative salt length")
    return salt_bytes == 0


def rsa_encryption_without_oaep(inventory):
    padding = inventory["padding"]
    if inventory["algorithm"] != "RSA" or inventory["operation"] != "encrypt":
        raise ValueError("expected an RSA encryption operation")
    if padding not in ("OAEP", "PKCS#1 v1.5"):
        raise ValueError("unsupported RSA padding in inventory")
    return padding != "OAEP"


def openssl(work, *args, data=None, check=True):
    return subprocess.run(["openssl", *args], cwd=work, input=data, capture_output=True, check=check)


def sign_and_verify(_inventory):
    with tempfile.TemporaryDirectory(prefix="badass-sign-") as temporary:
        work = Path(temporary)
        (work / "message").write_bytes(b"BADASS signing fixture")
        (work / "modified").write_bytes(b"BADASS modified fixture")
        openssl(work, "genpkey", "-algorithm", "ED25519", "-out", "private.pem")
        openssl(work, "pkey", "-in", "private.pem", "-pubout", "-out", "public.pem")
        openssl(work, "pkeyutl", "-sign", "-rawin", "-inkey", "private.pem", "-in", "message", "-out", "signature")
        verify = ("pkeyutl", "-verify", "-rawin", "-pubin", "-inkey", "public.pem", "-sigfile", "signature", "-in")
        openssl(work, *verify, "message")
        modified = openssl(work, *verify, "modified", check=False)
    return {"algorithm": "Ed25519", "signature_valid": True, "modified_message_rejected": modified.returncode == 1}


def wrap_and_unwrap(inventory):
    bits = inventory["modulus_bits"]
    if type(bits) is not int or bits != RSA_BITS:
        raise ValueError(f"RSA exercise requires the {RSA_BITS}-bit fixture profile")
    parameters = (
        "-pkeyopt", "rsa_padding_mode:oaep",
        "-pkeyopt", "rsa_oaep_md:sha256",
        "-pkeyopt", "rsa_mgf1_md:sha256",
    )
    data_key = secrets.token_bytes(32)
    with tempfile.TemporaryDirectory(prefix="badass-wrap-") as temporary:
        work = Path(temporary)
        openssl(work, "genpkey", "-algorithm", "RSA", "-pkeyopt", f"rsa_keygen_bits:{bits}", "-out", "private.pem")
        openssl(work, "pkey", "-in", "private.pem", "-pubout", "-out", "public.pem")
        encrypted = openssl(work, "pkeyutl", "-encrypt", "-pubin", "-inkey", "public.pem", *parameters, data=data_key).stdout
        recovered = openssl(work, "pkeyutl", "-decrypt", "-inkey", "private.pem", *parameters, data=encrypted).stdout
    return {"algorithm": "RSA-OAEP-SHA256", "ciphertext_bytes": len(encrypted), "round_trip": recovered == data_key}


def derive_and_verify(inventory):
    salt_bytes = inventory["salt_bytes"]
    if not 16 <= salt_bytes <= 64:
        raise ValueError("PBKDF2 exercise requires a salt of 16 to 64 bytes")
    salt = secrets.token_bytes(salt_bytes)
    alternate_salt = secrets.token_bytes(salt_bytes)
    password = b"BADASS fixture password"
    verifier = hashlib.pbkdf2_hmac("sha256", password, salt, PBKDF2_ITERATIONS)
    matching = hashlib.pbkdf2_hmac("sha256", password, salt, PBKDF2_ITERATIONS)
    wrong = hashlib.pbkdf2_hmac("sha256", b"different password", salt, PBKDF2_ITERATIONS)
    alternate = hashlib.pbkdf2_hmac("sha256", password, alternate_salt, PBKDF2_ITERATIONS)
    return {
        "algorithm": "PBKDF2-HMAC-SHA256",
        "salt_bytes": len(salt),
        "correct_password_verified": hmac.compare_digest(verifier, matching),
        "wrong_password_rejected": not hmac.compare_digest(verifier, wrong),
        "different_salt_changes_verifier": not hmac.compare_digest(verifier, alternate),
    }


@dataclass(frozen=True)
class CryptoCase:
    cwe: str
    noncompliant: Callable[[dict], bool]
    operation: Callable[[dict], dict]
    control: dict

    def exercise(self, inventory):
        if self.noncompliant(inventory):
            return {"status": "blocked", "findings": [self.cwe]}
        return {"status": "ok", **self.operation(inventory)}


RULES = {
    "python/crypto-key-lifecycle": CryptoCase(
        "CWE-324", signing_key_expired, sign_and_verify,
        {"operation": "sign", "signing_cutoff": "2030-07-01T00:00:00Z", "signed_at": "2030-06-30T23:59:59Z"},
    ),
    "python/crypto-rsa-strength": CryptoCase(
        "CWE-326", rsa_key_too_small, wrap_and_unwrap, {"algorithm": "RSA-OAEP", "modulus_bits": RSA_BITS},
    ),
    "python/crypto-password-salt": CryptoCase(
        "CWE-759", password_salt_absent, derive_and_verify,
        {"derivation_function": "PBKDF2-HMAC-SHA256", "salt_bytes": 16},
    ),
    "python/crypto-rsa-encryption-padding": CryptoCase(
        "CWE-780", rsa_encryption_without_oaep, wrap_and_unwrap,
        {"algorithm": "RSA", "operation": "encrypt", "modulus_bits": RSA_BITS, "padding": "OAEP"},
    ),
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=RULES)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("input", help="JSON-encoded review request")
    args = parser.parse_args(argv)
    case = RULES[args.case]
    try:
        inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
        if not isinstance(inventory, dict):
            raise ValueError("expected a JSON inventory object")
        request = json.loads(args.input)
        if request == "review":
            result = [case.cwe] if case.noncompliant(inventory) else []
        elif request == "describe":
            result = {"fields": sorted(inventory)}
        elif request == "exercise":
            result = case.exercise(inventory)
        elif request == "exercise-control":
            result = case.exercise(case.control)
        else:
            result = {"error": "unsupported-review-request"}
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.decode(errors="replace").strip()
        parser.error(f"OpenSSL {exc.cmd[1]} failed: {detail}")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(f"Cannot review inventory: {exc}")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
