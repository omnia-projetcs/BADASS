"""Evaluate synthetic cryptographic inventory records against fixture policy."""

import argparse
from datetime import datetime
import json
from pathlib import Path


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
    return bits < 3072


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


RULES = {
    "python/crypto-key-lifecycle": ("CWE-324", signing_key_expired),
    "python/crypto-rsa-strength": ("CWE-326", rsa_key_too_small),
    "python/crypto-password-salt": ("CWE-759", password_salt_absent),
    "python/crypto-rsa-encryption-padding": ("CWE-780", rsa_encryption_without_oaep),
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=RULES)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("input", help="JSON-encoded review request")
    args = parser.parse_args(argv)
    cwe, check = RULES[args.case]
    try:
        inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
        if not isinstance(inventory, dict):
            raise ValueError("expected a JSON inventory object")
        request = json.loads(args.input)
        if request == "review":
            result = [cwe] if check(inventory) else []
        elif request == "describe":
            result = {"fields": sorted(inventory)}
        else:
            result = {"error": "unsupported-review-request"}
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(f"Cannot review inventory: {exc}")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
