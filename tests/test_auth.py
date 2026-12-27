import pytest

from auth.api_keys import InvalidApiKey, generate_key, hash_key, key_mode, verify_key


def test_generated_key_verifies_against_its_hash():
    key = generate_key("test")
    assert verify_key(key, hash_key(key))


def test_wrong_key_does_not_verify():
    stored = hash_key(generate_key("live"))
    assert not verify_key(generate_key("live"), stored)


def test_malformed_key_does_not_verify():
    key = generate_key("test")
    assert not verify_key(key + "x", hash_key(key + "x"))
    assert not verify_key("", hash_key(""))


def test_require_live_refuses_test_keys():
    test_key = generate_key("test")
    assert not verify_key(test_key, hash_key(test_key), require_live=True)
    live_key = generate_key("live")
    assert verify_key(live_key, hash_key(live_key), require_live=True)


def test_key_mode():
    assert key_mode(generate_key("live")) == "live"
    assert key_mode(generate_key("test")) == "test"
    with pytest.raises(InvalidApiKey):
        key_mode("pvh_prod_" + "a" * 32)
