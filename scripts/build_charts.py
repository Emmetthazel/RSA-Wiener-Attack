#!/usr/bin/env python3
"""Generate clean, high-DPI, keynote-styled French charts for Project 10."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "out" / "reproduce"

NAVY = "#0F172A"
EMERALD = "#0B6E4F"
TEAL = "#0EA5A4"
SLATE = "#475569"


def build_success_curve() -> Path:
    summary = json.loads((OUT_DIR / "summary.json").read_text(encoding="utf-8"))
    rows = [r for r in summary["by_d_over_bound"] if r["target_fraction"] != float("inf")]

    xs = [r["target_fraction"] for r in rows]
    ys = [r["success_rate"] * 100.0 for r in rows]
    yerr = [1.96 * r.get("success_se", 0.0) * 100.0 for r in rows]

    fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#F8FAFC")

    ax.axvspan(0.0, 1.0, color="#D1FAE5", alpha=0.55, label=r"Zone de Wiener ($d \leq N^{1/4}/3$)")
    ax.axvline(1.0, color=EMERALD, linestyle="--", linewidth=1.8)

    ax.errorbar(
        xs,
        ys,
        yerr=yerr,
        color=NAVY,
        marker="o",
        markersize=7,
        linewidth=2.4,
        capsize=4,
        ecolor=TEAL,
        label="Succès empirique (IC 95 %, n = 100 / point)",
    )

    ax.set_xlabel(r"Rapport cible $d / (N^{1/4} / 3)$", fontsize=12, fontweight="bold", color=NAVY)
    ax.set_ylabel("Taux de succès (%)", fontsize=12, fontweight="bold", color=NAVY)
    ax.set_title("Taux de succès de Wiener selon la taille de d", fontsize=13, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlim(0, 8.4)
    ax.set_ylim(-5, 110)
    ax.grid(True, linestyle=":", alpha=0.5, color="#94A3B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=9.5, loc="upper right")

    out = OUT_DIR / "success_curve.png"
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def build_timing_chart() -> Path:
    labels = ["512 bits\n(70 réd.)", "1024 bits\n(160 réd.)", "2048 bits\n(302 réd.)"]
    times_ms = [0.20, 0.74, 1.74]
    colors = [TEAL, EMERALD, NAVY]

    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#F8FAFC")

    bars = ax.barh(labels, times_ms, color=colors, height=0.52, edgecolor="none")
    for bar, val in zip(bars, times_ms):
        ax.text(
            val + 0.05,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.2f} ms".replace(".", ","),
            va="center",
            ha="left",
            fontsize=11,
            fontweight="bold",
            color=NAVY,
        )

    ax.set_xlabel("Temps d'attaque (ms)", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_title("Temps de factorisation sur clés RSA vulnérables", fontsize=12.5, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlim(0, 2.25)
    ax.invert_yaxis()
    ax.grid(axis="x", linestyle=":", alpha=0.5, color="#94A3B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    out = OUT_DIR / "timing_chart.png"
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def build_convergents_chart() -> Path:
    summary = json.loads((OUT_DIR / "summary.json").read_text(encoding="utf-8"))
    rows = [r for r in summary["by_d_over_bound"] if r["target_fraction"] != float("inf")]

    xs = [str(r["target_fraction"]).replace(".", ",") for r in rows]
    means = [r["mean_convergents"] for r in rows]
    stds = [r["std_convergents"] for r in rows]

    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#F8FAFC")

    colors = [EMERALD if r["target_fraction"] <= 1.0 else TEAL if r["target_fraction"] <= 2.0 else NAVY for r in rows]
    ax.bar(xs, means, yerr=stds, color=colors, capsize=3, width=0.58, ecolor=SLATE, alpha=0.92)
    ax.set_xlabel(r"Rapport cible $d / (N^{1/4} / 3)$", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_ylabel("Réduites testées (moy. ± écart-type)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_title("Coût et dispersion autour du seuil (n = 100 / point)", fontsize=11.5, fontweight="bold", color=NAVY, pad=8)
    ax.grid(axis="y", linestyle=":", alpha=0.5, color="#94A3B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    out = OUT_DIR / "convergents_chart.png"
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


if __name__ == "__main__":
    p1 = build_success_curve()
    p2 = build_timing_chart()
    p3 = build_convergents_chart()
    print(f"[ok] {p1}")
    print(f"[ok] {p2}")
    print(f"[ok] {p3}")
