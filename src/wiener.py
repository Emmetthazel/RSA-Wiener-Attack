"""Wiener's attack on RSA with small private exponent (Partner B)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .continued_fractions import convergents_of_ratio
from .keygen import wiener_bound
from .number_theory import is_perfect_square


@dataclass(frozen=True)
class AttackResult:
    success: bool
    p: Optional[int] = None
    q: Optional[int] = None
    d: Optional[int] = None
    k: Optional[int] = None
    convergents_tested: int = 0
    message: str = ""

    def factors(self) -> tuple[int, int]:
        if not self.success or self.p is None or self.q is None:
            raise ValueError("attack did not recover factors")
        return (self.p, self.q) if self.p <= self.q else (self.q, self.p)


def _candidate_from_convergent(e: int, n: int, k: int, d: int) -> Optional[tuple[int, int, int, int]]:
    """Test convergent k/d as Wiener candidate; return (p, q, d, k) or None.

    From e*d = 1 + k*φ(N):
        φ = (e*d - 1) / k   (must be an integer)
        s = p+q = N - φ + 1
        Δ = s² - 4N must be a perfect square
        p,q = (s ± sqrt(Δ)) / 2
    """
    if k <= 0 or d <= 0:
        return None
    if (e * d - 1) % k != 0:
        return None
    phi = (e * d - 1) // k
    if phi <= 0 or phi >= n:
        return None
    s = n - phi + 1  # p + q
    disc = s * s - 4 * n
    ok, root = is_perfect_square(disc)
    if not ok:
        return None
    if (s + root) % 2 != 0:
        return None
    p = (s + root) // 2
    q = (s - root) // 2
    if p <= 1 or q <= 1:
        return None
    if p * q != n:
        return None
    # Optional consistency: e*d ≡ 1 (mod φ)
    if (e * d) % phi != 1:
        return None
    if p > q:
        p, q = q, p
    return p, q, d, k


def wiener_attack(e: int, n: int) -> AttackResult:
    """Factor n given public key (e, n) when d is below the Wiener bound.

    Public API for Partner B. Uses only (e, N) — no private oracle.
    """
    if e <= 0 or n <= 0:
        return AttackResult(False, message="e and n must be positive")
    if e >= n:
        return AttackResult(False, message="e must be < n")

    tested = 0
    for k, d in convergents_of_ratio(e, n):
        tested += 1
        hit = _candidate_from_convergent(e, n, k, d)
        if hit is not None:
            p, q, d_rec, k_rec = hit
            return AttackResult(
                success=True,
                p=p,
                q=q,
                d=d_rec,
                k=k_rec,
                convergents_tested=tested,
                message="factored via Wiener convergent",
            )

    bound = wiener_bound(n)
    return AttackResult(
        success=False,
        convergents_tested=tested,
        message=(
            f"no convergent worked (tested {tested}); "
            f"classical bound d < N^(1/4)/3 ≈ 2^{bound.bit_length()-1}"
        ),
    )


def verify_factors(n: int, p: int, q: int) -> bool:
    return p > 1 and q > 1 and p * q == n
