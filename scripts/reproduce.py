#!/usr/bin/env python3
"""Reproducible Project 10 evaluation campaign.

Produces:
  out/reproduce/demo_summary.txt
  out/reproduce/threshold_trials.csv
  out/reproduce/summary.json
  out/reproduce/success_curve.png  (if matplotlib available)

Notes
-----
- Prime generation uses the OS CSPRNG (secrets), so exact keys differ across runs.
- The fraction grid, trial counts, and bit sizes are fixed (seed documented).
- For a fast machine check we use 192-bit moduli in the threshold sweep;
  use ``main.py demo --bits 512 1024 2048`` for the full deliverable sizes.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.experiments import (
    campaign_threshold,
    maybe_plot_success_curve,
    summarize_by_fraction,
    write_records_csv,
    write_summary_json,
)
from src.keygen import generate_secure_rsa, generate_vulnerable_rsa, wiener_bound
from src.wiener import wiener_attack

SEED = 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

    out = ROOT / "out" / "reproduce"
    out.mkdir(parents=True, exist_ok=True)
    lines = [f"Project 10 reproduce (seed={SEED})", ""]

    # 1) Functional demos at deliverable sizes: 512, 1024, 2048 bits.
    for bits in (512, 1024, 2048):
        key = generate_vulnerable_rsa(bits, fraction_of_bound=0.5)
        t0 = time.perf_counter()
        res = wiener_attack(key.e, key.n)
        ms = (time.perf_counter() - t0) * 1000
        line = (
            f"vulnerable {bits}-bit: success={res.success}, "
            f"|d|={key.d.bit_length()}, bound_bits={wiener_bound(key.n).bit_length()}, "
            f"convergents={res.convergents_tested}, ms={ms:.2f}"
        )
        lines.append(line)
        print(line)
        if not res.success:
            return 1

    sec = generate_secure_rsa(512)
    res_sec = wiener_attack(sec.e, sec.n)
    line = f"secure 512-bit: success={res_sec.success} (expect False)"
    lines.append(line)
    print(line)

    # 2) Threshold sweep: >=100 trials per point with mean and dispersion.
    print("Running threshold campaign (192-bit, 100 trials/point)...")
    records = campaign_threshold(192, trials_per_point=100, seed=SEED)
    write_records_csv(out / "threshold_trials.csv", records)
    write_summary_json(out / "summary.json", records)
    summary = summarize_by_fraction(records)
    lines.append("")
    lines.append("target | mean d/bound | trials | success_rate +- SE | mean_ms +- std_ms")
    for row in summary:
        tgt = row["target_fraction"]
        tgt_s = "inf" if tgt == float("inf") else f"{tgt:6.2f}"
        line = (
            f"{tgt_s:>6} | {row['d_over_bound']:12.3f} | "
            f"{row['trials']:6d} | {row['success_rate']:.3f} +- {row['success_se']:.3f} | "
            f"{row['mean_ms']:.3f} +- {row['std_ms']:.3f}"
        )
        lines.append(line)
        print(line)

    fig = maybe_plot_success_curve(summary, out / "success_curve.png")
    if fig:
        lines.append(f"figure: {fig}")
        print(f"[ok] figure -> {fig}")

    (out / "demo_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[ok] wrote reports under {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
