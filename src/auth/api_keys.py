"""Merchant API keys: format, generation and constant-time verification.

Keys look like ``pvh_<mode>_<32 letters/digits>``, where mode is ``live`` or ``test``.
Only the SHA-256 hash of a key is ever stored.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import string

KEY_PATTERN = re.compile(r"^pvh_(live|test)_([A-Za-z0-9]{32})$")
_ALPHABET = string.ascii_letters + string.digits


class InvalidApiKey(ValueError):
    """The value is not a well-formed Pravah API key."""


def generate_key(mode: str = "test") -> str:
    if mode not in ("live", "test"):
        raise ValueError("mode must be 'live' or 'test'")
    body = "".join(secrets.choice(_ALPHABET) for _ in range(32))
    return f"pvh_{mode}_{body}"


def key_mode(key: str) -> str:
    """'live' or 'test'; raises InvalidApiKey for anything else."""
    match = KEY_PATTERN.fullmatch(key)
    if match is None:
        raise InvalidApiKey("malformed API key")
    return match.group(1)


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def verify_key(presented: str, stored_hash: str, *, require_live: bool = False) -> bool:
    """True if the presented key is well-formed and matches the stored hash.

    With require_live=True, test-mode keys are refused (live payout endpoints).
    """
    try:
        mode = key_mode(presented)
    except InvalidApiKey:
        return False
    if require_live and mode != "live":
        return False
    return hmac.compare_digest(hash_key(presented), stored_hash)
