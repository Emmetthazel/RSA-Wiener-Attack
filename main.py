#!/usr/bin/env python3
"""CLI for Project 10 — Wiener attack on RSA with small private exponent.

Examples
--------
  py -3 main.py demo --bits 512
  py -3 main.py demo --bits 1024 --bits 2048
  py -3 main.py attack --n ... --e ...
  py -3 main.py experiment --bits 256 --trials 20 --out out/exp
  py -3 main.py compare-secure --bits 512
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.experiments import (
    campaign_bit_sizes,
    campaign_threshold,
    maybe_plot_success_curve,
    summarize_by_fraction,
    write_records_csv,
    write_summary_json,
)
from src.keygen import generate_secure_rsa, generate_vulnerable_rsa, wiener_bound
from src.wiener import wiener_attack


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


# A 2048-bit modulus has a ~154-digit Wiener bound. Printing it in one line
# wraps the Windows console and the following demo lines are repeated or lost.
_MAX_DEMO_LINE = 120


def format_bound_line(n: int) -> str:
    """One short line: full integer when it fits, head...tail otherwise."""
    bound = wiener_bound(n)
    bits = bound.bit_length()
    digits = str(bound)
    prefix = "  Wiener bound N^(1/4)/3 = "
    suffix = f" ({bits} bits)"
    line = f"{prefix}{digits}{suffix}"
    if len(line) <= _MAX_DEMO_LINE:
        return line
    head, tail = 16, 8
    short = f"{digits[:head]}...{digits[-tail:]}"
    return f"{prefix}{short} ({bits} bits, {len(digits)} chiffres)"


def cmd_demo(args: argparse.Namespace) -> int:
    sizes = args.bits if args.bits else [512, 1024]
    for bits in sizes:
        print(f"=== Vulnerable RSA demo ({bits} bits) ===")
        t0 = time.perf_counter()
        key = generate_vulnerable_rsa(bits, fraction_of_bound=args.fraction)
        gen_ms = (time.perf_counter() - t0) * 1000
        print(key.summary())
        print(f"  keygen: {gen_ms:.1f} ms")
        print(format_bound_line(key.n))
        print(f"  |d| = {key.d.bit_length()} bits  "
              f"(d/bound = {key.d / wiener_bound(key.n):.4g})")

        t1 = time.perf_counter()
        result = wiener_attack(key.e, key.n)
        atk_ms = (time.perf_counter() - t1) * 1000
        print(f"  attack success: {result.success}  "
              f"(convergents={result.convergents_tested}, {atk_ms:.1f} ms)")
        if result.success:
            assert result.p is not None and result.q is not None
            ok = result.p * result.q == key.n and result.d == key.d
            print(f"  factors match: {result.p * result.q == key.n}")
            print(f"  recovered d matches: {result.d == key.d}")
            if not ok:
                print("  [warn] unexpected mismatch", file=sys.stderr)
                return 1
        else:
            print(f"  message: {result.message}")
            return 1
        print()
    return 0


def cmd_attack(args: argparse.Namespace) -> int:
    n = int(args.n, 0)
    e = int(args.e, 0)
    result = wiener_attack(e, n)
    payload = {
        "success": result.success,
        "p": result.p,
        "q": result.q,
        "d": result.d,
        "k": result.k,
        "convergents_tested": result.convergents_tested,
        "message": result.message,
        "wiener_bound": wiener_bound(n),
    }
    print(json.dumps(payload, indent=2))
    return 0 if result.success else 2


def cmd_compare_secure(args: argparse.Namespace) -> int:
    print(f"=== Secure RSA negative control ({args.bits} bits) ===")
    key = generate_secure_rsa(args.bits)
    print(key.summary())
    result = wiener_attack(key.e, key.n)
    print(f"  attack success (expected False): {result.success}")
    print(f"  message: {result.message}")
    return 0 if not result.success else 1


def cmd_experiment(args: argparse.Namespace) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    print(
        f"Threshold campaign: bits={args.bits}, trials/point={args.trials}, "
        f"seed={args.seed}"
    )
    records = campaign_threshold(
        args.bits,
        trials_per_point=args.trials,
        seed=args.seed,
    )
    write_records_csv(out / "trials.csv", records)
    write_summary_json(out / "summary.json", records)
    summary = summarize_by_fraction(records)
    print("target | mean d/bound | trials | success_rate | mean_ms")
    for row in summary:
        tgt = row["target_fraction"]
        tgt_s = "inf" if tgt == float("inf") else f"{tgt:6.2f}"
        print(
            f"{tgt_s:>6} | {row['d_over_bound']:12.3f} | {row['trials']:6d} | "
            f"{row['success_rate']:12.3f} | {row['mean_ms']:7.2f}"
        )
    fig = maybe_plot_success_curve(summary, out / "success_curve.png")
    if fig:
        print(f"[ok] figure -> {fig}")
    else:
        print("[warn] matplotlib missing; skipped plot")
    print(f"[ok] wrote {out / 'trials.csv'} and {out / 'summary.json'}")
    return 0


def cmd_sizes(args: argparse.Namespace) -> int:
    sizes = args.bits if args.bits else [256, 512, 1024]
    # 2048 is supported but slow to keygen; include only if requested.
    records = campaign_bit_sizes(
        sizes, fraction_of_bound=args.fraction, trials=args.trials
    )
    out = Path(args.out)
    write_records_csv(out / "size_trials.csv", records)
    succ = sum(1 for r in records if r.success)
    print(f"size campaign: {succ}/{len(records)} successes")
    for r in records:
        print(
            f"  bits={r.bits} d_bits={r.d_bits} success={r.success} "
            f"ms={r.elapsed_ms:.1f}"
        )
    print(f"[ok] -> {out / 'size_trials.csv'}")
    return 0 if succ == len(records) else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Project 10: Wiener attack on RSA with small private exponent d.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    demo = sub.add_parser("demo", help="Generate vulnerable keys and attack them.")
    demo.add_argument(
        "--bits",
        type=int,
        nargs="+",
        default=None,
        help="Modulus bit sizes (default: 512 1024). Use 2048 for full deliverable.",
    )
    demo.add_argument(
        "--fraction",
        type=float,
        default=0.5,
        help="Choose d ≈ fraction * Wiener_bound (default 0.5).",
    )
    demo.set_defaults(func=cmd_demo)

    attack = sub.add_parser("attack", help="Attack a public key (e, N) only.")
    attack.add_argument("--n", required=True, help="Modulus N (int or 0x..).")
    attack.add_argument("--e", required=True, help="Public exponent e.")
    attack.set_defaults(func=cmd_attack)

    sec = sub.add_parser("compare-secure", help="Show Wiener fails on large d.")
    sec.add_argument("--bits", type=int, default=512)
    sec.set_defaults(func=cmd_compare_secure)

    exp = sub.add_parser("experiment", help="Success rate vs d / Wiener_bound.")
    exp.add_argument("--bits", type=int, default=256)
    exp.add_argument("--trials", type=int, default=20, help="Trials per fraction.")
    exp.add_argument("--seed", type=int, default=0)
    exp.add_argument("--out", type=Path, default=Path("out/experiment"))
    exp.set_defaults(func=cmd_experiment)

    sizes = sub.add_parser("sizes", help="Vulnerable demos across bit sizes.")
    sizes.add_argument("--bits", type=int, nargs="+", default=None)
    sizes.add_argument("--trials", type=int, default=3)
    sizes.add_argument("--fraction", type=float, default=0.5)
    sizes.add_argument("--out", type=Path, default=Path("out/sizes"))
    sizes.set_defaults(func=cmd_sizes)

    return p


def main(argv: List[str] | None = None) -> int:
    _configure_stdio()
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
