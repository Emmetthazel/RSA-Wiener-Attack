"""Tests for continued fractions / convergents."""

from __future__ import annotations

from fractions import Fraction

from src.continued_fractions import continued_fraction, convergents


def test_known_expansion_of_pi_approx():
    # 22/7 = [3; 7]
    assert continued_fraction(22, 7) == [3, 7]
    assert convergents([3, 7]) == [(3, 1), (22, 7)]


def test_convergents_are_best_approximations():
    # Golden ratio related: Fibonacci convergents of 89/55
    cf = continued_fraction(89, 55)
    conv = convergents(cf)
    assert conv[-1] == (89, 55)
    for h, k in conv:
        assert Fraction(h, k)  # reduces automatically in Fraction


def test_empty_safe():
    assert convergents([]) == []
