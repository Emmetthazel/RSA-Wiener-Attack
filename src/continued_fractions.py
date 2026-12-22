"""Continued fractions and convergents (Partner A)."""

from __future__ import annotations

from typing import Iterator, List, Tuple


def continued_fraction(numer: int, denom: int) -> List[int]:
    """Return the continued-fraction expansion [a0; a1, a2, ...] of numer/denom.

    Uses the Euclidean algorithm:
        a_i = floor(n/d), then (n, d) <- (d, n mod d).
    """
    if denom == 0:
        raise ZeroDivisionError("denominator must be non-zero")
    # Normalize sign into numerator; keep denom positive.
    if denom < 0:
        numer, denom = -numer, -denom

    coeffs: List[int] = []
    while denom:
        q = numer // denom
        coeffs.append(q)
        numer, denom = denom, numer - q * denom
    return coeffs


def convergents(cf: List[int]) -> List[Tuple[int, int]]:
    """Compute convergents h_i/k_i of a continued-fraction coefficient list.

    Recurrence (standard):
        h_{-2}=0, h_{-1}=1;  k_{-2}=1, k_{-1}=0
        h_n = a_n h_{n-1} + h_{n-2}
        k_n = a_n k_{n-1} + k_{n-2}
    """
    if not cf:
        return []
    h_prev2, h_prev1 = 0, 1
    k_prev2, k_prev1 = 1, 0
    out: List[Tuple[int, int]] = []
    for a in cf:
        h = a * h_prev1 + h_prev2
        k = a * k_prev1 + k_prev2
        out.append((h, k))
        h_prev2, h_prev1 = h_prev1, h
        k_prev2, k_prev1 = k_prev1, k
    return out


def convergents_of_ratio(numer: int, denom: int) -> List[Tuple[int, int]]:
    """Shortcut: convergents of numer/denom."""
    return convergents(continued_fraction(numer, denom))


def iter_convergents(numer: int, denom: int) -> Iterator[Tuple[int, int]]:
    """Yield convergents lazily (useful for very long expansions)."""
    for hk in convergents_of_ratio(numer, denom):
        yield hk
