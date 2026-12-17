# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""run_loop.py - the manager agent: every text x every noise condition, one loop each.

Loop: noise (before translator-fr only) -> fr -> he -> en -> judge (sees ORIGINAL + FINAL only).
Usage:
    uv run run_loop.py --version A
    uv run run_loop.py --version B --workers 2 --texts t1 t2
"""
import argparse
import csv
import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from judge_tools import compare
from llm import call, first_json
from noise import apply_noise

ROOT = Path(__file__).parent
CONDITIONS = [("none", 0.0), ("char", 0.2), ("char", 0.4), ("word", 0.2), ("word", 0.4)]
SEED = 42
STEPS = [("translator-fr", "fr"), ("translator-he", "he"), ("translator-en", "en")]
FIELDS = ["id", "text", "noise", "level", "cosine_sim", "levenshtein_sim", "judge_score",
          "meaning_preserved", "names_ok", "numbers_ok", "negation_ok", "invented",
          "judge_reason", "input_tokens", "output_tokens", "cost_usd", "seconds",
          "product_cost_usd", "testing_cost_usd"]
_metric_lock = threading.Lock()   # the embedding model is shared between threads
_log_lock = threading.Lock()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def one_loop(version: str, text_id: str, noise: str, level: float, log) -> dict:
    original = read(ROOT / "texts" / f"{text_id}.txt")
    current = apply_noise(original, noise, level, SEED)
    record = {"version": version, "text": text_id, "noise": noise, "level": level,
              "original": original, "noisy": current}
    calls = []
    for agent, key in STEPS:
        prompt = read(ROOT / "versions" / version / f"{agent}.md")
        res = call("haiku", prompt, current)
        current = res["text"]
        record[key] = current
        calls.append(res)
    with _metric_lock:
        metrics = compare(original, current)
    judge_in = (f"ORIGINAL:\n{original}\n\nFINAL:\n{current}\n\n"
                f"METRICS (judge_tools.py): {json.dumps(metrics)}")
    jres = call("sonnet", read(ROOT / "versions" / "judge.md"), judge_in)
    verdict = first_json(jres["text"])
    record["judge"] = verdict
    with _log_lock:
        log.write(json.dumps(record, ensure_ascii=False) + "\n")
        log.flush()
    product = sum(c["cost_usd"] for c in calls)
    return {
        "text": text_id, "noise": noise, "level": level,
        "cosine_sim": metrics["cosine_sim"], "levenshtein_sim": metrics["levenshtein_sim"],
        "judge_score": verdict.get("score"),
        "meaning_preserved": verdict.get("meaning_preserved"),
        "names_ok": verdict.get("names_ok"), "numbers_ok": verdict.get("numbers_ok"),
        "negation_ok": verdict.get("negation_ok"), "invented": verdict.get("invented"),
        "judge_reason": verdict.get("reason", ""),
        "input_tokens": sum(c["input_tokens"] for c in calls) + jres["input_tokens"],
        "output_tokens": sum(c["output_tokens"] for c in calls) + jres["output_tokens"],
        "cost_usd": round(product + jres["cost_usd"], 5),
        "seconds": round(sum(c["seconds"] for c in calls) + jres["seconds"], 1),
        "product_cost_usd": round(product, 5),
        "testing_cost_usd": round(jres["cost_usd"], 5),
    }


def _typed(row: dict) -> dict:
    """CSV gives strings; restore the numbers needed for sorting and totals."""
    for key in ("level", "cost_usd", "seconds", "cosine_sim"):
        row[key] = float(row[key])
    for key in ("input_tokens", "output_tokens"):
        row[key] = int(row[key])
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, choices=["A", "B"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--texts", nargs="*", help="e.g. t1 t2 (default: all)")
    ap.add_argument("--resume", action="store_true",
                    help="keep results/<V>.csv and run only the loops missing from it")
    a = ap.parse_args()
    texts = a.texts or sorted(p.stem for p in (ROOT / "texts").glob("t*.txt"))
    grid = [(t, n, lv) for t in texts for n, lv in CONDITIONS]
    (ROOT / "runs").mkdir(exist_ok=True)
    (ROOT / "results").mkdir(exist_ok=True)
    out = ROOT / "results" / f"{a.version}.csv"
    rows, mode = [], "w"
    if a.resume and out.exists():
        rows = [_typed(r) for r in csv.DictReader(open(out, encoding="utf-8"))]
        done = {(r["text"], r["noise"], r["level"]) for r in rows}
        grid = [g for g in grid if g not in done]
        mode = "a"
        print(f"resume: {len(rows)} loops kept, {len(grid)} to run")
    with open(ROOT / "runs" / f"log-{a.version}.jsonl", mode, encoding="utf-8") as log, \
            ThreadPoolExecutor(a.workers) as pool:
        futures = {pool.submit(one_loop, a.version, t, n, lv, log): (t, n, lv)
                   for t, n, lv in grid}
        for i, fut in enumerate(as_completed(futures), 1):
            t, n, lv = futures[fut]
            try:
                row = fut.result()
            except Exception as exc:          # keep going; report the broken loop
                print(f"[{i:>2}/{len(grid)}] {t} {n} {lv} ERROR {exc}")
                continue
            rows.append(row)
            ok = "OK" if row["meaning_preserved"] else "FAIL"
            print(f"[{i:>2}/{len(grid)}] {t} {n:<4} {lv:.1f} cos {row['cosine_sim']:.2f} "
                  f"judge {row['judge_score']} {ok}", flush=True)
    order = {c: i for i, c in enumerate(CONDITIONS)}
    rows.sort(key=lambda r: (r["text"], order[(r["noise"], r["level"])]))
    for i, r in enumerate(rows, 1):
        r["id"] = i
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"saved {out.relative_to(ROOT)} - runs/log-{a.version}.jsonl")
    print(f"{len(rows) * 4} calls - {sum(r['input_tokens'] for r in rows) / 1000:.0f}k tokens in"
          f" - {sum(r['output_tokens'] for r in rows) / 1000:.1f}k out"
          f" - ${sum(r['cost_usd'] for r in rows):.2f}"
          f" - {sum(r['seconds'] for r in rows) / 60:.1f} agent-minutes")


if __name__ == "__main__":
    main()
