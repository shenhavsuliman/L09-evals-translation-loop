"""make_human.py - blind labelling sheet: 10 rows of A, no score or judge column.

Picks 10 loops with seed 1, at least 4 of them from 40% noise.
Usage: python make_human.py   -> results/human.csv (fill human_kept with yes/no)
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).parent


def main() -> None:
    rows = list(csv.DictReader(open(ROOT / "results" / "A.csv", encoding="utf-8")))
    finals = {}
    for line in open(ROOT / "runs" / "log-A.jsonl", encoding="utf-8"):
        rec = json.loads(line)
        finals[(rec["text"], rec["noise"], float(rec["level"]))] = rec
    rng = random.Random(1)
    heavy = [r for r in rows if float(r["level"]) == 0.4]
    rest = [r for r in rows if float(r["level"]) != 0.4]
    picked = rng.sample(heavy, 4) + rng.sample(rest, 6)
    rng.shuffle(picked)
    out = ROOT / "results" / "human.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:   # BOM so Excel shows UTF-8
        w = csv.writer(f)
        w.writerow(["id", "original", "final", "human_kept"])
        for r in picked:
            rec = finals[(r["text"], r["noise"], float(r["level"]))]
            w.writerow([r["id"], rec["original"], rec["en"], ""])
    print(f"saved {out.relative_to(ROOT)} - open it and write yes/no in human_kept")


if __name__ == "__main__":
    main()
