"""Experimental evaluation: success rate vs d relative to N^{1/4} (Partner B)."""

from __future__ import annotations

import csv
import json
import random
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Optional

from .keygen import RSAKey, generate_secure_rsa, generate_vulnerable_rsa, wiener_bound
from .number_theory import integer_nth_root
from .wiener import wiener_attack


@dataclass
class TrialRecord:
    bits: int
    d_bits: int
    bound_bits: int
    ratio_d_over_n14: float
    ratio_d_over_bound: float
    target_fraction: float
    success: bool
    convergents_tested: int
    elapsed_ms: float
    vulnerable_key: bool


def _ratios_from_d(n: int, d: int) -> tuple[float, float]:
    n14 = integer_nth_root(n, 4)
    bound = wiener_bound(n)
    return d / n14, d / bound


def run_trial(key: RSAKey, *, target_fraction: float = float("nan")) -> TrialRecord:
    t0 = time.perf_counter()
    result = wiener_attack(key.e, key.n)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    r_n14, r_bound = _ratios_from_d(key.n, key.d)
    ok = result.success and result.p is not None and result.p * result.q == key.n
    return TrialRecord(
        bits=key.bits,
        d_bits=key.d.bit_length(),
        bound_bits=wiener_bound(key.n).bit_length(),
        ratio_d_over_n14=r_n14,
        ratio_d_over_bound=r_bound,
        target_fraction=target_fraction,
        success=bool(ok),
        convergents_tested=result.convergents_tested,
        elapsed_ms=elapsed_ms,
        vulnerable_key=key.vulnerable,
    )


def campaign_threshold(
    bits: int = 256,
    *,
    fractions: Optional[Iterable[float]] = None,
    trials_per_point: int = 20,
    seed: int = 0,
) -> List[TrialRecord]:
    """Sweep d ≈ fraction * Wiener_bound and measure empirical success rate.

    Fractions < 1 are classically expected to succeed; fractions >> 1 should fail
    (Boneh–Durfee extends the theoretical region, but we do not implement it).
    """
    if fractions is None:
        fractions = (0.25, 0.5, 0.9, 1.0, 1.5, 2.0, 4.0, 8.0)
    rng = random.Random(seed)
    # secrets module is used inside keygen; seed only documents reproducibility
    # of the fraction schedule / trial counts. Prime sampling remains OS-CSPRNG.
    _ = rng
    records: List[TrialRecord] = []
    for frac in fractions:
        for _ in range(trials_per_point):
            key = generate_vulnerable_rsa(bits, fraction_of_bound=frac)
            records.append(run_trial(key, target_fraction=float(frac)))
    # Also include a few secure keys (large d) as negative controls.
    for _ in range(max(2, trials_per_point // 5)):
        key = generate_secure_rsa(bits)
        records.append(run_trial(key, target_fraction=float("inf")))
    return records


def campaign_bit_sizes(
    sizes: Iterable[int] = (256, 512, 1024),
    *,
    fraction_of_bound: float = 0.5,
    trials: int = 5,
) -> List[TrialRecord]:
    """Demo campaign on several modulus sizes (vulnerable keys)."""
    records: List[TrialRecord] = []
    for bits in sizes:
        for _ in range(trials):
            key = generate_vulnerable_rsa(bits, fraction_of_bound=fraction_of_bound)
            records.append(run_trial(key, target_fraction=fraction_of_bound))
    return records


def summarize_by_fraction(records: Iterable[TrialRecord]) -> List[dict]:
    """Group by intended target_fraction (falls back to measured ratio).

    Computes mean and dispersion (standard deviation / standard error) for
    success rate, runtime, and convergents tested.
    """
    import math

    buckets: dict[float, list] = {}
    for r in records:
        if r.target_fraction == r.target_fraction:  # not NaN
            key = float(r.target_fraction)
        else:
            key = round(r.ratio_d_over_bound, 3)
        buckets.setdefault(key, []).append(r)
    rows = []
    for key, group in sorted(buckets.items(), key=lambda kv: kv[0]):
        n = len(group)
        succ = sum(1 for g in group if g.success)
        p = succ / n if n else 0.0
        # Binomial standard error of the empirical success rate.
        p_se = math.sqrt(p * (1.0 - p) / n) if n else 0.0
        mean_ratio = sum(g.ratio_d_over_bound for g in group) / n if n else 0.0
        times = [g.elapsed_ms for g in group]
        mean_ms = sum(times) / n if n else 0.0
        std_ms = (
            math.sqrt(sum((t - mean_ms) ** 2 for t in times) / (n - 1))
            if n > 1
            else 0.0
        )
        convs = [g.convergents_tested for g in group]
        mean_conv = sum(convs) / n if n else 0.0
        std_conv = (
            math.sqrt(sum((c - mean_conv) ** 2 for c in convs) / (n - 1))
            if n > 1
            else 0.0
        )
        rows.append(
            {
                "target_fraction": key,
                "d_over_bound": mean_ratio,
                "trials": n,
                "successes": succ,
                "success_rate": p,
                "success_se": p_se,
                "mean_ms": mean_ms,
                "std_ms": std_ms,
                "mean_convergents": mean_conv,
                "std_convergents": std_conv,
            }
        )
    return rows


def write_records_csv(path: Path, records: Iterable[TrialRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [asdict(r) for r in records]
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_summary_json(path: Path, records: List[TrialRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "n_trials": len(records),
        "success_rate_overall": (
            sum(1 for r in records if r.success) / len(records) if records else 0.0
        ),
        "by_d_over_bound": summarize_by_fraction(records),
        "records": [asdict(r) for r in records],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def maybe_plot_success_curve(summary_rows: List[dict], path: Path) -> Optional[Path]:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    # Prefer finite target fractions on the x-axis; drop secure-key infinity bucket.
    finite = [row for row in summary_rows if row["target_fraction"] != float("inf")]
    xs = [row["target_fraction"] for row in finite]
    ys = [row["success_rate"] for row in finite]
    yerr = [1.96 * row.get("success_se", 0.0) for row in finite]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.errorbar(xs, ys, yerr=yerr, marker="o", capsize=3, label="Empirical success (95% CI)")
    ax.axvline(1.0, color="gray", linestyle="--", label="Wiener bound (d / bound = 1)")
    ax.set_xlabel(r"Target $d / (N^{1/4} / 3)$")
    ax.set_ylabel("Empirical success rate")
    ax.set_title("Wiener attack success rate vs. private-exponent size")
    ax.set_ylim(-0.05, 1.08)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
