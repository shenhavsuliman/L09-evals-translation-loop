# /// script
# requires-python = ">=3.10"
# dependencies = ["pandas", "matplotlib"]
# ///
"""plot.py - quality vs noise: two panels (char / word), three metrics, mean over texts.

Usage: uv run plot.py --version A   -> results/noise-A.png
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
METRICS = [("cosine_sim", "cosine", "#2a6f97"),
           ("levenshtein_sim", "Levenshtein", "#e09f3e"),
           ("judge_norm", "judge score / 5", "#9e2a2b")]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="A")
    a = ap.parse_args()
    df = pd.read_csv(ROOT / "results" / f"{a.version}.csv")
    df["judge_norm"] = df["judge_score"] / 5
    clean = df[df["noise"] == "none"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, kind in zip(axes, ["char", "word"]):
        part = pd.concat([clean.assign(noise=kind), df[df["noise"] == kind]])
        mean = part.groupby("level")[[m for m, _, _ in METRICS]].mean()
        for col, label, color in METRICS:
            ax.plot(mean.index * 100, mean[col], marker="o", label=label, color=color)
        ax.set_title(f"{kind} noise")
        ax.set_xlabel("noise level (%)")
        ax.set_xticks([0, 20, 40])
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("score (0-1), mean over texts")
    axes[0].set_ylim(0, 1.05)
    axes[1].legend(loc="lower left")
    fig.suptitle(f"Translation loop quality vs noise - version {a.version} (n={len(df)} loops)")
    fig.tight_layout()
    out = ROOT / "results" / f"noise-{a.version}.png"
    fig.savefig(out, dpi=150)
    print(f"saved {out.relative_to(ROOT)}")
    print(df.groupby(["noise", "level"])[["cosine_sim", "levenshtein_sim", "judge_score"]]
          .mean().round(2).to_string())


if __name__ == "__main__":
    main()
