"""Project 10 — RSA with small private exponent: Wiener's attack."""

from .keygen import RSAKey, generate_secure_rsa, generate_vulnerable_rsa, wiener_bound
from .continued_fractions import continued_fraction, convergents
from .wiener import wiener_attack, AttackResult

__all__ = [
    "RSAKey",
    "generate_secure_rsa",
    "generate_vulnerable_rsa",
    "wiener_bound",
    "continued_fraction",
    "convergents",
    "wiener_attack",
    "AttackResult",
]

__version__ = "1.0.0"
