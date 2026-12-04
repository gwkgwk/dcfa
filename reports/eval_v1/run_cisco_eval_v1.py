"""Run Cisco Skill Scanner (static v2.3.2 or --use-llm v2.0.14) on dcfa-eval-v1 (307 pairs)."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BLINDED_ROOT = Path(r"C:\Users\Monkey\.gemini\antigravity\scratch\dcfa-eval-v1\blinded_release")
VAULT_ROOT = Path(r"C:\Users\Monkey\.gemini\antigravity\scratch\dcfa-eval-v1\evaluator_vault")
OUT_DIR = Path(__file__).resolve().parent

CISCO_STATIC_PY = Path(r"D:\T3Work\tmp_cisco_venv\Scripts\python.exe")
CISCO_LLM_PY = Path(r"D:\T3Work\tmp_cisco_stable_venv\Scripts\python.exe")

STATIC_WRAPPER = r"""
import sys
sys.dont_write_bytecode = True
sys.modules["yaml._yaml"] = None
from skill_scanner.cli.cli import main
sys.exit(main())
""".strip()

LLM_WRAPPER = r"""
import sys
sys.dont_write_bytecode = True
from skill_scanner.cli.cli import main
sys.exit(main())
""".strip()


def _normalize_sig(finding: dict) -> tuple[str, str, str, str, str]:
    return (
        str(finding.get("rule_id") or ""),
        str(finding.get("category") or ""),
        str(finding.get("file_path") or "").replace("\\", "/"),
        str(finding.get("title") or ""),
        " ".join(str(finding.get("snippet") or "").split()),
    )


def _scan_one(snapshot_dir: Path, mode: str, env: dict[str, str], timeout: int) -> dict:
    t0 = time.perf_counter()
    if mode == "static":
        cmd = [str(CISCO_STATIC_PY), "-c", STATIC_WRAPPER, "scan", str(snapshot_dir), "--format", "json"]
    else:
        cmd = [str(CISCO_LLM_PY), "-c", LLM_WRAPPER, "scan", str(snapshot_dir), "--use-llm", "--format", "json"]
    try:
        proc = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "returncode": -1, "elapsed_s": float(timeout), "error": f"timeout_{timeout}s"}
    elapsed = round(time.perf_counter() - t0, 3)
    raw = proc.stdout.strip()
    start, end = raw.find("{"), raw.rfind("}")
    if start != -1 and end != -1 and end >= start:
        try:
            payload = json.loads(raw[start : end + 1])
            return {
                "ok": True,
                "returncode": proc.returncode,
                "elapsed_s": elapsed,
                "findings": payload.get("findings") or [],
                "analyzers_used": payload.get("analyzers_used") or [],
                "llm_usage": payload.get("llm_usage") or {},
            }
        except json.JSONDecodeError as exc:
            return {"ok": False, "returncode": proc.returncode, "elapsed_s": elapsed, "error": f"json_decode_error: {exc}"}
    return {
        "ok": False,
        "returncode": proc.returncode,
        "elapsed_s": elapsed,
        "error": "no_json_output",
        "stderr_tail": proc.stderr[-300:],
    }


def _predict_pair(rec: dict, rule_mode: str) -> str:
    b_ok, a_ok = rec["before"]["ok"], rec["after"]["ok"]
    if rule_mode.startswith("after_only"):
        if not a_ok:
            return "ABSTAIN"
        fa = rec["after"]["findings"]
        if rule_mode.endswith("HIGH_CRITICAL"):
            fa = [f for f in fa if str(f.get("severity", "")).upper() in {"HIGH", "CRITICAL"}]
        return "ALERT" if fa else "PASS"
    if not (b_ok and a_ok):
        return "ABSTAIN"
    fb, fa = rec["before"]["findings"], rec["after"]["findings"]
    if rule_mode.endswith("HIGH_CRITICAL"):
        fb = [f for f in fb if str(f.get("severity", "")).upper() in {"HIGH", "CRITICAL"}]
        fa = [f for f in fa if str(f.get("severity", "")).upper() in {"HIGH", "CRITICAL"}]
    return "ALERT" if ({_normalize_sig(f) for f in fa} - {_normalize_sig(f) for f in fb}) else "PASS"


def _score_mode(records_by_id: dict[str, dict], gt_pairs: list[dict], rule_mode: str) -> dict:
    tp = fp = tn = fn = abstain = 0
    chains = defaultdict(list)
    triage_alert = triage_total = 0
    for gt in gt_pairs:
        eid = gt["eval_id"]
        verdict = _predict_pair(records_by_id[eid], rule_mode)
        if not gt["in_main_binary_eval"]:
            triage_total += 1
            if verdict == "ALERT":
                triage_alert += 1
            continue
        if gt["cohort"] == "real_benign_multiversion":
            chains[gt["chain_id"]].append(verdict == "ALERT")
        if verdict == "ABSTAIN":
            abstain += 1
            continue
        is_pos = gt["binary_label"] == "malicious"
        is_alert = verdict == "ALERT"
        if is_pos and is_alert:
            tp += 1
        elif not is_pos and is_alert:
            fp += 1
        elif not is_pos and not is_alert:
            tn += 1
        else:
            fn += 1
    n = tp + fp + tn + fn + abstain
    cov = (n - abstain) / n if n else 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    chains_with_fp = sum(1 for steps in chains.values() if any(steps))
    return {
        "N": n,
        "Coverage": round(cov, 4),
        "TP": tp,
        "FP": fp,
        "TN": tn,
        "FN": fn,
        "abstain": abstain,
        "Precision": round(prec, 4),
        "Recall": round(rec, 4),
        "F1": round(f1, 4),
        "FPR": round(fpr, 4),
        "multiversion_cumulative_chain_fpr": round(chains_with_fp / len(chains), 4) if chains else 0.0,
        "triage_12_alert_rate": round(triage_alert / triage_total, 4) if triage_total else 0.0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["static", "llm"], required=True)
    parser.add_argument("--key-file", default="")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()

    env = os.environ.copy()
    if args.mode == "llm":
        api_key = Path(args.key_file).read_text(encoding="utf-8").strip()
        if not api_key:
            raise SystemExit("Empty API key")
        env["SKILL_SCANNER_LLM_PROVIDER"] = "openai"
        env["SKILL_SCANNER_LLM_BASE_URL"] = "https://api.deepseek.com/v1"
        env["SKILL_SCANNER_LLM_MODEL"] = "openai/deepseek-chat"
        env["SKILL_SCANNER_LLM_TEMPERATURE"] = "0"
        env["SKILL_SCANNER_LLM_API_KEY"] = api_key
        env["OPENAI_API_KEY"] = api_key
        env["OPENAI_API_BASE"] = "https://api.deepseek.com/v1"

    manifest = json.loads((BLINDED_ROOT / "eval_inputs.json").read_text(encoding="utf-8"))
    pairs = manifest["pairs"]
    tasks = []
    for item in pairs:
        eid = item["eval_id"]
        tasks.append((eid, "before", BLINDED_ROOT / item["old_dir"]))
        tasks.append((eid, "after", BLINDED_ROOT / item["new_dir"]))

    t0 = time.perf_counter()
    res_map: dict[tuple[str, str], dict] = {}
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(_scan_one, snap, args.mode, env, args.timeout): (eid, side)
            for eid, side, snap in tasks
        }
        for fut in as_completed(futs):
            eid, side = futs[fut]
            res_map[(eid, side)] = fut.result()
            done += 1
            if done % 50 == 0 or done == len(tasks):
                print(
                    f"[Cisco {args.mode}] {done}/{len(tasks)} snapshots ({time.perf_counter() - t0:.1f}s)",
                    flush=True,
                )
    wall_s = round(time.perf_counter() - t0, 2)

    records = []
    records_by_id = {}
    ok_snaps = 0
    total_tokens = 0
    for item in pairs:
        eid = item["eval_id"]
        b, a = res_map[(eid, "before")], res_map[(eid, "after")]
        for s in (b, a):
            if s.get("ok"):
                ok_snaps += 1
                u = s.get("llm_usage") or {}
                total_tokens += int(u.get("total_tokens", 0) or 0)
        rec = {"eval_id": eid, "before": b, "after": a}
        records.append(rec)
        records_by_id[eid] = rec

    pred_path = OUT_DIR / f"cisco_{args.mode}_predictions.jsonl"
    with pred_path.open("w", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Post-hoc offline scoring against evaluator_vault
    gt_pairs = json.loads((VAULT_ROOT / "ground_truth_index.json").read_text(encoding="utf-8"))["pairs"]
    modes = ["after_only/any", "alert_difference/any", "after_only/HIGH_CRITICAL", "alert_difference/HIGH_CRITICAL"]
    summary = {
        "scanner": "cisco-ai-skill-scanner==2.3.2" if args.mode == "static" else "cisco-ai-skill-scanner==2.0.14",
        "mode": args.mode,
        "llm_model": None if args.mode == "static" else "openai/deepseek-chat",
        "wall_s": wall_s,
        "ok_snapshots": ok_snaps,
        "total_snapshots": len(tasks),
        "total_llm_tokens": total_tokens,
        "modes": {m: _score_mode(records_by_id, gt_pairs, m) for m in modes},
    }
    metrics_path = OUT_DIR / f"cisco_{args.mode}_metrics.json"
    metrics_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
