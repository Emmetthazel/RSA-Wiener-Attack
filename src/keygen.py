"""RSA key generation: vulnerable (small d) and robust (Partner A)."""

from __future__ import annotations

import secrets
from dataclasses import dataclass
from math import gcd
from typing import Optional

from .number_theory import integer_nth_root, modinv, random_prime


@dataclass(frozen=True)
class RSAKey:
    """RSA key material. Private fields are for lab oracles / evaluation only."""

    n: int
    e: int
    d: int
    p: int
    q: int
    bits: int
    vulnerable: bool

    @property
    def phi(self) -> int:
        return (self.p - 1) * (self.q - 1)

    def public(self) -> tuple[int, int]:
        return self.n, self.e

    def summary(self) -> str:
        bound = wiener_bound(self.n)
        ratio = self.d / bound if bound else float("inf")
        return (
            f"RSAKey(bits={self.bits}, vulnerable={self.vulnerable}, "
            f"|N|={self.n.bit_length()}, |d|={self.d.bit_length()}, "
            f"WienerBound={bound.bit_length()} bits, d/bound={ratio:.4g})"
        )


def wiener_bound(n: int) -> int:
    """Classical Wiener bound: floor(N^{1/4} / 3).

    If 0 < d < N^{1/4}/3 and gcd(e, φ(N)) conditions hold in the usual way,
    then k/d appears among the convergents of e/N (Wiener, 1990).
    """
    return integer_nth_root(n, 4) // 3


def _two_primes(bits: int) -> tuple[int, int]:
    """Return two distinct primes whose product has about ``bits`` bits."""
    if bits < 32:
        raise ValueError("use at least 32-bit moduli for lab experiments")
    half = bits // 2
    other = bits - half
    while True:
        p = random_prime(half)
        q = random_prime(other)
        if p == q:
            continue
        if p > q:
            p, q = q, p
        n = p * q
        # Accept moduli within ±1 bit of the target (prime product fluctuates).
        if abs(n.bit_length() - bits) <= 1:
            return p, q


def generate_vulnerable_rsa(
    bits: int = 512,
    *,
    d_bits: Optional[int] = None,
    fraction_of_bound: float = 0.5,
    max_tries: int = 10_000,
) -> RSAKey:
    """Generate an RSA key with small private exponent (Wiener-vulnerable).

    Parameters
    ----------
    bits:
        Approximate bit-length of N = p*q.
    d_bits:
        If set, choose odd d uniformly in [3, 2^{d_bits}-1] (still requiring
        gcd(d, φ)=1). Used to explore the threshold experimentally.
    fraction_of_bound:
        If ``d_bits`` is None, choose d < fraction_of_bound * Wiener_bound.
        Default 0.5 stays safely inside the classical attack region.
    """
    if not (0 < fraction_of_bound):
        raise ValueError("fraction_of_bound must be positive")

    p, q = _two_primes(bits)
    n = p * q
    phi = (p - 1) * (q - 1)
    bound = wiener_bound(n)
    if bound < 5:
        raise RuntimeError("Wiener bound too small; increase modulus bits")

    if d_bits is not None:
        # Sample odd d with approximately d_bits (high bit set).
        lo = 1 << (d_bits - 1)
        hi = min((1 << d_bits) - 1, phi - 2)
    else:
        # Sample d in a tight window around fraction * Wiener_bound
        # so experiments can target the theoretical threshold cleanly.
        target = max(int(bound * fraction_of_bound), 5)
        lo = max(3, (target * 9) // 10)  # ~0.9 * target
        hi = min(max(lo + 2, (target * 11) // 10), phi - 2)  # ~1.1 * target

    if hi < lo or hi < 3:
        raise RuntimeError("cannot choose a valid small d for these primes")

    for _ in range(max_tries):
        span = hi - lo + 1
        d = secrets.randbelow(span) + lo
        if d % 2 == 0:
            d += 1 if d + 1 <= hi else -1
        if d < 3 or d > hi:
            continue
        if gcd(d, phi) != 1:
            continue
        e = modinv(d, phi)
        # Sanity: e*d ≡ 1 (mod phi)
        if (e * d) % phi != 1:
            continue
        return RSAKey(n=n, e=e, d=d, p=p, q=q, bits=bits, vulnerable=True)

    raise RuntimeError("failed to sample a small d coprime to phi(N)")


def generate_secure_rsa(bits: int = 512, *, e: int = 65537) -> RSAKey:
    """Generate a robust RSA key with fixed public exponent (large d)."""
    if e % 2 == 0 or e < 3:
        raise ValueError("public exponent must be odd and >= 3")

    while True:
        p, q = _two_primes(bits)
        phi = (p - 1) * (q - 1)
        if gcd(e, phi) != 1:
            continue
        d = modinv(e, phi)
        n = p * q
        # Ensure we are outside the classical Wiener region.
        if d < wiener_bound(n):
            continue
        return RSAKey(n=n, e=e, d=d, p=p, q=q, bits=bits, vulnerable=False)
