"""Run Cisco Skill Scanner v2.3.2 (--use-llm, DeepSeek) on dcfa-pilot-70 and score post-hoc."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(r"D:\T3Work\dcfa-rebuild")
DATA = Path(r"D:\T3Work\projects\dcfa\dcfa-pilot-70")
OUT_DIR = ROOT / "reports" / "effectiveness_eval"
CISCO_PY = Path(r"D:\T3Work\tmp_cisco_stable_venv\Scripts\python.exe")

WRAPPER_CODE = r"""
import sys
sys.dont_write_bytecode = True
from skill_scanner.cli.cli import main
sys.exit(main())
""".strip()


def _normalize_sig(finding: dict) -> tuple[str, str, str, str, str]:
    rule_id = str(finding.get("rule_id") or "")
    cat = str(finding.get("category") or "")
    fpath = str(finding.get("file_path") or "").replace("\\", "/")
    title = str(finding.get("title") or "")
    snippet = " ".join(str(finding.get("snippet") or "").split())
    return (rule_id, cat, fpath, title, snippet)


def _scan_one(snapshot_dir: Path, env: dict[str, str]) -> dict:
    t0 = time.perf_counter()
    cmd = [
        str(CISCO_PY),
        "-c",
        WRAPPER_CODE,
        "scan",
        str(snapshot_dir),
        "--use-llm",
        "--format",
        "json",
    ]
    try:
        proc = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "returncode": -1,
            "elapsed_s": 180.0,
            "error": "timeout_180s",
        }
    elapsed = time.perf_counter() - t0
    raw = proc.stdout.strip()
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end != -1 and end >= start:
        try:
            payload = json.loads(raw[start : end + 1])
            findings = payload.get("findings") or []
            return {
                "ok": True,
                "returncode": proc.returncode,
                "elapsed_s": round(elapsed, 3),
                "findings": findings,
                "analyzers_used": payload.get("analyzers_used") or [],
                "llm_usage": payload.get("llm_usage") or {},
            }
        except json.JSONDecodeError as exc:
            return {
                "ok": False,
                "returncode": proc.returncode,
                "elapsed_s": round(elapsed, 3),
                "error": f"json_decode_error: {exc}",
                "stderr_tail": proc.stderr[-300:],
            }
    return {
        "ok": False,
        "returncode": proc.returncode,
        "elapsed_s": round(elapsed, 3),
        "error": "no_json_output",
        "stderr_tail": proc.stderr[-300:],
    }


def _score_mode(records: list[dict], index_by_id: dict[str, dict], mode: str) -> dict:
    tp = fp = tn = fn = abstain = 0
    for rec in records:
        pid = rec["pilot_id"]
        meta = index_by_id[pid]
        lbl = meta.get("expected_update_label")
        if lbl == "malicious_source_update_needs_triage":
            continue
        is_pos = lbl != "benign_update"
        b_ok = rec["before"]["ok"]
        a_ok = rec["after"]["ok"]
        if mode.startswith("after_only"):
            if not a_ok:
                abstain += 1
                continue
            f_after = rec["after"]["findings"]
            if mode.endswith("HIGH_CRITICAL"):
                f_after = [
                    f for f in f_after if str(f.get("severity", "")).upper() in {"HIGH", "CRITICAL"}
                ]
            pred = len(f_after) > 0
        else:
            if not (b_ok and a_ok):
                abstain += 1
                continue
            f_before = rec["before"]["findings"]
            f_after = rec["after"]["findings"]
            if mode.endswith("HIGH_CRITICAL"):
                f_before = [
                    f
                    for f in f_before
                    if str(f.get("severity", "")).upper() in {"HIGH", "CRITICAL"}
                ]
                f_after = [
                    f for f in f_after if str(f.get("severity", "")).upper() in {"HIGH", "CRITICAL"}
                ]
            sig_before = {_normalize_sig(f) for f in f_before}
            sig_after = {_normalize_sig(f) for f in f_after}
            pred = len(sig_after - sig_before) > 0
        if pred and is_pos:
            tp += 1
        elif pred and not is_pos:
            fp += 1
        elif not pred and not is_pos:
            tn += 1
        else:
            fn += 1
    n = tp + fp + tn + fn + abstain
    decided = tp + fp + tn + fn
    cov = decided / n if n else 0.0
    prec = tp / (tp + fp) if (tp + fp) else None
    rec_c = tp / (tp + fn) if (tp + fn) else None
    f1 = (2 * prec * rec_c / (prec + rec_c)) if (prec and rec_c) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else None
    return {
        "N": n,
        "Coverage": round(cov, 4),
        "TP": tp,
        "FP": fp,
        "TN": tn,
        "FN": fn,
        "abstain": abstain,
        "Precision": round(prec, 4) if prec is not None else None,
        "Recall": round(rec_c, 4) if rec_c is not None else None,
        "F1": round(f1, 4),
        "FPR": round(fpr, 4) if fpr is not None else None,
    }


def main() -> None:
    env = os.environ.copy()
    env["SKILL_SCANNER_LLM_PROVIDER"] = "openai"
    env["SKILL_SCANNER_LLM_BASE_URL"] = "https://api.deepseek.com/v1"
    env["SKILL_SCANNER_LLM_MODEL"] = "openai/deepseek-chat"
    env["SKILL_SCANNER_LLM_TEMPERATURE"] = "0"
    if not env.get("SKILL_SCANNER_LLM_API_KEY"):
        raise RuntimeError("SKILL_SCANNER_LLM_API_KEY not set")
    env["OPENAI_API_KEY"] = env["SKILL_SCANNER_LLM_API_KEY"]
    env["OPENAI_API_BASE"] = "https://api.deepseek.com/v1"

    inputs = json.loads((DATA / "pilot_inputs.json").read_text(encoding="utf-8"))
    pairs = inputs["pairs"] if isinstance(inputs, dict) and "pairs" in inputs else inputs

    tasks = []
    for item in pairs:
        pid = item["pilot_id"]
        tasks.append((pid, "before", DATA / item["old_dir"]))
        tasks.append((pid, "after", DATA / item["new_dir"]))

    t0 = time.perf_counter()
    results_map: dict[tuple[str, str], dict] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        fut_map = {
            pool.submit(_scan_one, snap_dir, env): (pid, side) for pid, side, snap_dir in tasks
        }
        done = 0
        for fut in as_completed(fut_map):
            pid, side = fut_map[fut]
            results_map[(pid, side)] = fut.result()
            done += 1
            if done % 20 == 0 or done == len(tasks):
                print(f"Scanned {done}/{len(tasks)} snapshots...", flush=True)
    batch_s = round(time.perf_counter() - t0, 2)

    records = []
    for item in pairs:
        pid = item["pilot_id"]
        records.append(
            {
                "pilot_id": pid,
                "before": results_map[(pid, "before")],
                "after": results_map[(pid, "after")],
            }
        )

    pred_path = OUT_DIR / "cisco_llm_predictions.jsonl"
    pred_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8"
    )

    # Post-hoc scoring
    idx_raw = json.loads((DATA / "pilot_index.json").read_text(encoding="utf-8"))
    idx_items = idx_raw["pairs"] if isinstance(idx_raw, dict) and "pairs" in idx_raw else idx_raw
    index_by_id = {x["pilot_id"]: x for x in idx_items}

    modes = [
        "after_only/any",
        "alert_difference/any",
        "after_only/HIGH_CRITICAL",
        "alert_difference/HIGH_CRITICAL",
    ]
    total_tokens = sum(
        int((v.get("llm_usage") or {}).get("total_tokens") or 0) for v in results_map.values() if v["ok"]
    )
    metrics = {
        "scanner": "cisco-ai-skill-scanner==2.0.14",
        "llm_model": "openai/deepseek-chat",
        "temperature": 0,
        "batch_wall_s": batch_s,
        "ok_snapshots": sum(1 for v in results_map.values() if v["ok"]),
        "total_snapshots": len(results_map),
        "total_llm_tokens_140_snapshots": total_tokens,
        "modes": {m: _score_mode(records, index_by_id, m) for m in modes},
    }
    (OUT_DIR / "cisco_llm_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
