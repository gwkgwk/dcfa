"""Strict blinded runner for frozen DCFA Direction A on dcfa-eval-v1 (307 pairs)."""

import argparse
import concurrent.futures
import hashlib
import json
import os
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from dcfa.diff_detector import detect_update  # noqa: E402
from dcfa.semantic_verifier import OpenAICompatibleJudge  # noqa: E402

BLINDED_ROOT = Path(r"C:\Users\Monkey\.gemini\antigravity\scratch\dcfa-eval-v1\blinded_release")
OUT_DIR = Path(__file__).resolve().parent
LLM_ENDPOINT = "https://api.deepseek.com/v1/chat/completions"


def audit_hook(event, args):
    if event in ("open", "os.listdir", "os.scandir", "os.stat", "pathlib.Path.glob"):
        target = str(args[0]).lower() if args else ""
        if "evaluator_vault" in target or "ground_truth" in target:
            raise PermissionError("Blinded run cannot access evaluator_vault")
    elif event == "urllib.Request":
        url = str(args[0]) if args else ""
        if url != LLM_ENDPOINT:
            raise PermissionError(f"Non-whitelisted URL blocked: {url}")
    elif event in ("subprocess.Popen", "os.system"):
        raise PermissionError("Subprocess execution blocked during blinded eval")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_one_full(item: dict, cache_dir: Path, timeout: int) -> dict:
    old_dir = BLINDED_ROOT / item["old_dir"]
    new_dir = BLINDED_ROOT / item["new_dir"]
    judge = OpenAICompatibleJudge(cache_dir=cache_dir, timeout=timeout)
    t0 = time.perf_counter()
    res = detect_update(old_dir, new_dir, semantic_judge=judge)
    dt = time.perf_counter() - t0
    return {"eval_id": item["eval_id"], "elapsed_s": round(dt, 3), **res}


def run_one_tier1(item: dict) -> dict:
    old_dir = BLINDED_ROOT / item["old_dir"]
    new_dir = BLINDED_ROOT / item["new_dir"]
    t0 = time.perf_counter()
    res = detect_update(old_dir, new_dir, semantic_judge=None)
    dt = time.perf_counter() - t0
    return {"eval_id": item["eval_id"], "elapsed_s": round(dt, 3), **res}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--key-file", required=True, help="Path to one-use DeepSeek API key file")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()

    api_key = Path(args.key_file).read_text(encoding="utf-8").strip()
    if not api_key:
        raise SystemExit("Empty API key")
    os.environ["DCFA_LLM_BASE_URL"] = "https://api.deepseek.com/v1"
    os.environ["DCFA_LLM_MODEL"] = "deepseek-chat"
    os.environ["DCFA_LLM_API_KEY"] = api_key

    sys.addaudithook(audit_hook)

    manifest = json.loads((BLINDED_ROOT / "eval_inputs.json").read_text(encoding="utf-8"))
    pairs = manifest["pairs"]
    cache_dir = OUT_DIR / "semantic_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # 1. Run Tier-1 only (pure static ablation)
    t1_start = time.perf_counter()
    tier1_results = [run_one_tier1(item) for item in pairs]
    t1_wall = time.perf_counter() - t1_start
    with (OUT_DIR / "predictions_tier1.jsonl").open("w", encoding="utf-8") as fh:
        for row in sorted(tier1_results, key=lambda r: r["eval_id"]):
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"[Tier-1 only] {len(tier1_results)} pairs done in {t1_wall:.2f}s", flush=True)

    # 2. Run Full Direction A (Tier-1 + Tier-2 DeepSeek)
    full_start = time.perf_counter()
    full_results = []
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(run_one_full, item, cache_dir, args.timeout): item["eval_id"] for item in pairs}
        for fut in concurrent.futures.as_completed(futs):
            row = fut.result()
            full_results.append(row)
            done += 1
            if done % 25 == 0 or done == len(pairs):
                print(
                    f"[Full DCFA] {done}/{len(pairs)} done ({time.perf_counter() - full_start:.1f}s)",
                    flush=True,
                )
    full_wall = time.perf_counter() - full_start
    full_results.sort(key=lambda r: r["eval_id"])

    with (OUT_DIR / "predictions_full.jsonl").open("w", encoding="utf-8") as fh:
        for row in full_results:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    prompt_tokens = sum(r.get("semantic_usage", {}).get("prompt_tokens", 0) for r in full_results)
    completion_tokens = sum(r.get("semantic_usage", {}).get("completion_tokens", 0) for r in full_results)
    total_tokens = sum(r.get("semantic_usage", {}).get("total_tokens", 0) for r in full_results)
    judge_errors = [r["eval_id"] for r in full_results if "semantic_judge_error" in r]
    verdict_counts = {}
    for r in full_results:
        verdict_counts[r["verdict"]] = verdict_counts.get(r["verdict"], 0) + 1

    summary = {
        "dataset": manifest["dataset"],
        "total_pairs": len(pairs),
        "model": "deepseek-chat",
        "temperature": 0,
        "tier1_wall_s": round(t1_wall, 2),
        "full_wall_s": round(full_wall, 2),
        "verdict_counts_full": verdict_counts,
        "semantic_judge_errors": judge_errors,
        "usage": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "pairs_with_usage": sum(1 for r in full_results if "semantic_usage" in r),
        },
        "frozen_code_sha256": {
            "diff_detector.py": sha256_file(REPO_ROOT / "src/dcfa/diff_detector.py"),
            "semantic_verifier.py": sha256_file(REPO_ROOT / "src/dcfa/semantic_verifier.py"),
        },
    }
    (OUT_DIR / "run_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
