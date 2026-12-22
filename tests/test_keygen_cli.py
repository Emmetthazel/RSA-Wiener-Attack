"""Keygen sanity and CLI smoke tests."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from main import format_bound_line
from src.keygen import generate_secure_rsa, generate_vulnerable_rsa, wiener_bound
from src.number_theory import modinv

ROOT = Path(__file__).resolve().parents[1]


def test_vulnerable_relation_ed():
    key = generate_vulnerable_rsa(96, fraction_of_bound=0.5)
    assert (key.e * key.d) % key.phi == 1
    assert key.p * key.q == key.n
    assert key.vulnerable is True


def test_secure_has_large_d():
    key = generate_secure_rsa(128)
    assert key.e == 65537
    assert key.d > wiener_bound(key.n)
    assert modinv(key.e, key.phi) == key.d


def test_demo_bound_line_stays_on_one_console_row():
    # 512 and 1024 stay fully written; 2048 is abbreviated so the console
    # does not wrap and repeat the following lines.
    line_512 = format_bound_line(1 << 511)
    line_1024 = format_bound_line(1 << 1023)
    line_2048 = format_bound_line(1 << 2047)
    assert "..." not in line_512
    assert "..." not in line_1024
    assert "..." in line_2048
    assert "chiffres" in line_2048
    for line in (line_512, line_1024, line_2048):
        assert "\n" not in line
        assert len(line) <= 120
        assert "bits" in line


def test_cli_demo_small():
    cmd = [sys.executable, str(ROOT / "main.py"), "demo", "--bits", "96"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr + proc.stdout
    assert "attack success: True" in proc.stdout


def test_cli_attack_json():
    key = generate_vulnerable_rsa(80, fraction_of_bound=0.5)
    cmd = [
        sys.executable,
        str(ROOT / "main.py"),
        "attack",
        "--n",
        str(key.n),
        "--e",
        str(key.e),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["success"] is True
    assert data["p"] * data["q"] == key.n


def test_cli_compare_secure():
    cmd = [
        sys.executable,
        str(ROOT / "main.py"),
        "compare-secure",
        "--bits",
        "128",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr + proc.stdout
    assert "expected False" in proc.stdout
