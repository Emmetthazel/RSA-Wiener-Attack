"""Wiener attack correctness tests."""

from __future__ import annotations

import pytest

from src.keygen import generate_secure_rsa, generate_vulnerable_rsa, wiener_bound
from src.wiener import wiener_attack


@pytest.mark.parametrize("bits", [64, 128, 256])
def test_vulnerable_keys_are_broken(bits: int):
    key = generate_vulnerable_rsa(bits, fraction_of_bound=0.5)
    assert key.d < wiener_bound(key.n)
    result = wiener_attack(key.e, key.n)
    assert result.success
    assert result.p is not None and result.q is not None
    assert result.p * result.q == key.n
    assert result.d == key.d


def test_secure_keys_resist_classical_wiener():
    key = generate_secure_rsa(256)
    assert key.d > wiener_bound(key.n)
    result = wiener_attack(key.e, key.n)
    assert result.success is False


def test_above_bound_often_fails():
    # Far above classical bound — classical Wiener should fail.
    key = generate_vulnerable_rsa(128, fraction_of_bound=8.0)
    assert key.d > wiener_bound(key.n)
    result = wiener_attack(key.e, key.n)
    # Extremely rarely a convergent might still work; allow either but
    # document expectation: usually False.
    if key.d > 4 * wiener_bound(key.n):
        assert result.success is False


def test_attack_public_api_only_uses_e_n():
    key = generate_vulnerable_rsa(96, fraction_of_bound=0.4)
    result = wiener_attack(key.e, key.n)
    assert result.success
    assert {result.p, result.q} == {key.p, key.q}
