"""Elementary number-theory helpers (Partner A arithmetic layer)."""

from __future__ import annotations

import secrets
from math import gcd, isqrt


def egcd(a: int, b: int) -> tuple[int, int, int]:
    """Return (g, x, y) with g = gcd(a, b) = a*x + b*y."""
    if b == 0:
        return abs(a), (1 if a >= 0 else -1), 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y


def modinv(a: int, m: int) -> int:
    g, x, _ = egcd(a % m, m)
    if g != 1:
        raise ValueError("modular inverse does not exist")
    return x % m


def is_perfect_square(n: int) -> tuple[bool, int]:
    if n < 0:
        return False, 0
    r = isqrt(n)
    return r * r == n, r


def integer_nth_root(n: int, k: int) -> int:
    """Floor of the integer k-th root of n (n >= 0, k >= 1)."""
    if n < 0 or k < 1:
        raise ValueError("n must be >= 0 and k >= 1")
    if n in (0, 1) or k == 1:
        return n
    # Binary search
    lo, hi = 1, 1 << ((n.bit_length() + k - 1) // k)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        p = mid**k
        if p == n:
            return mid
        if p < n:
            lo = mid
        else:
            hi = mid - 1
    return lo


def miller_rabin(n: int, rounds: int = 40) -> bool:
    """Probabilistic primality test (error < 2^{-80} for rounds=40)."""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if n in small:
        return True
    if any(n % p == 0 for p in small):
        return False

    # n-1 = 2^s * d
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2  # in [2, n-2]
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def random_odd(bit_length: int) -> int:
    if bit_length < 2:
        raise ValueError("bit_length must be >= 2")
    x = secrets.randbits(bit_length)
    x |= 1 << (bit_length - 1)  # set MSB
    x |= 1  # odd
    return x


def random_prime(bit_length: int) -> int:
    """Generate a probable prime of the requested bit length."""
    while True:
        cand = random_odd(bit_length)
        if miller_rabin(cand):
            return cand


def lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(a, b) if a and b else 0
