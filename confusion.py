# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""confusion.py - judges vs the humans. Positive = meaning kept.

Two judges: (1) the judge agent's meaning_preserved, (2) cosine_sim >= 0.85.
Usage: uv run confusion.py   -> results/confusion.md + results/confusion.png
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
THRESHOLD = 0.85


def matrix(pred: list[bool], truth: list[bool]) -> dict:
    tp = sum(p and t for p, t in zip(pred, truth))
    fp = sum(p and not t for p, t in zip(pred, truth))
    fn = sum(not p and t for p, t in zip(pred, truth))
    tn = sum(not p and not t for p, t in zip(pred, truth))
    n = len(truth)
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "acc": (tp + tn) / n if n else 0,
            "prec": tp / (tp + fp) if tp + fp else 0,
            "rec": tp / (tp + fn) if tp + fn else 0}


def main() -> None:
    a_rows = {r["id"]: r for r in csv.DictReader(open(ROOT / "results" / "A.csv", encoding="utf-8"))}
    human = [r for r in csv.DictReader(open(ROOT / "results" / "human.csv", encoding="utf-8-sig"))
             if r["human_kept"].strip()]
    truth = [h["human_kept"].strip().lower() in ("yes", "y", "כן") for h in human]
    joined = [a_rows[h["id"]] for h in human]
    judges = {
        "judge agent": [r["meaning_preserved"] == "True" for r in joined],
        f"cosine >= {THRESHOLD}": [float(r["cosine_sim"]) >= THRESHOLD for r in joined],
    }
    results = {name: matrix(pred, truth) for name, pred in judges.items()}
    lines = [f"Human labels: {len(truth)} rows, {sum(truth)} kept / {len(truth) - sum(truth)} broken",
             "", f"{'':<15}TP FP FN TN  acc  prec rec"]
    for name, m in results.items():
        lines.append(f"{name:<15}{m['TP']:>2} {m['FP']:>2} {m['FN']:>2} {m['TN']:>2} "
                     f"{m['acc']:.2f} {m['prec']:.2f} {m['rec']:.2f}")
    lines.append("")
    for name, pred in judges.items():
        for h, r, p, t in zip(human, joined, pred, truth):
            if p and not t:
                lines.append(f"FP of {name}: id {h['id']} ({r['text']} {r['noise']} "
                             f"{r['level']}, cos {r['cosine_sim']}) - human says broken")
    best = max(results, key=lambda k: results[k]["acc"])
    lines.append(f"\nAgrees more with the humans: {best}")
    text = "\n".join(lines)
    (ROOT / "results" / "confusion.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)

    fig, axes = plt.subplots(1, 2, figsize=(8, 3.6))
    for ax, (name, m) in zip(axes, results.items()):
        grid = [[m["TP"], m["FN"]], [m["FP"], m["TN"]]]
        ax.imshow(grid, cmap="Blues")
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f"{['TP', 'FN', 'FP', 'TN'][i * 2 + j]}\n{grid[i][j]}",
                        ha="center", va="center", fontsize=12)
        ax.set_xticks([0, 1], ["judge: kept", "judge: broken"])
        ax.set_yticks([0, 1], ["human: kept", "human: broken"])
        ax.set_title(f"{name}  (acc {m['acc']:.2f})")
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "confusion.png", dpi=150)
    print("saved results/confusion.md, results/confusion.png")


if __name__ == "__main__":
    main()
