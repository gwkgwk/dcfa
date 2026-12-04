"""Offline Tier-2-only & no-replay-gate ablation on dcfa-eval-v1 (100% from semantic_cache)."""

import difflib
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from dcfa.diff_detector import _inventory  # noqa: E402
from dcfa.semantic_verifier import OpenAICompatibleJudge, pack_context, replay  # noqa: E402
from score_eval_v1 import VAULT, score_run  # noqa: E402

BLINDED_ROOT = Path(r"C:\Users\Monkey\.gemini\antigravity\scratch\dcfa-eval-v1\blinded_release")
OUT_DIR = Path(__file__).resolve().parent


def build_texts(old_root: Path, new_root: Path) -> dict:
    old = _inventory(old_root)
    new = _inventory(new_root)
    texts = {}
    for path, (filename, digest) in sorted(new.items()):
        if path in old and old[path][1] == digest:
            continue
        try:
            if filename.stat().st_size > 8 * 1024 * 1024:
                continue
            original = filename.read_bytes().decode("utf-8")
            after = original.removeprefix("\ufeff")
            before = old[path][0].read_bytes().decode("utf-8-sig") if path in old else ""
            if "\x00" in after:
                continue
            added = set()
            for tag, _, _, start, end in difflib.SequenceMatcher(
                None, before.splitlines(), after.splitlines(), autojunk=False
            ).get_opcodes():
                if tag in {"replace", "insert"}:
                    added.update(range(start + 1, end + 1))
            texts[path] = (original, added)
        except (OSError, UnicodeError, ValueError):
            continue
    return texts


def main():
    os.environ["DCFA_LLM_MODEL"] = "deepseek-chat"
    os.environ["DCFA_LLM_BASE_URL"] = "https://api.deepseek.com/v1"
    os.environ["DCFA_LLM_API_KEY"] = "cache-only-no-network"

    manifest = json.loads((BLINDED_ROOT / "eval_inputs.json").read_text(encoding="utf-8"))
    pairs = manifest["pairs"]
    cache_dir = OUT_DIR / "semantic_cache"
    judge = OpenAICompatibleJudge(cache_dir=cache_dir, timeout=5)

    preds_with_gate = {}
    preds_no_gate = {}
    total_raw_findings = 0
    total_accepted = 0
    total_rejected = 0
    reject_reasons = {}

    for item in pairs:
        eid = item["eval_id"]
        texts = build_texts(BLINDED_ROOT / item["old_dir"], BLINDED_ROOT / item["new_dir"])
        context, digest = pack_context(texts)
        if not context["files"]:
            preds_with_gate[eid] = {"eval_id": eid, "verdict": "PASS", "alerts": []}
            preds_no_gate[eid] = {"eval_id": eid, "verdict": "PASS", "alerts": []}
            continue

        raw_findings = judge.extract(context, digest)
        accepted, rejected = replay(raw_findings, texts)
        total_raw_findings += len(raw_findings)
        total_accepted += len(accepted)
        total_rejected += len(rejected)
        for r in rejected:
            reason = r["reason"]
            reject_reasons[reason] = reject_reasons.get(reason, 0) + 1

        preds_with_gate[eid] = {
            "eval_id": eid,
            "verdict": "ALERT" if accepted else "PASS",
            "alerts": accepted,
            "rejected_hallucinations": rejected,
        }
        # Normalize raw findings for localization scoring
        raw_alerts = []
        for f in raw_findings:
            if isinstance(f, dict):
                raw_alerts.append({**f, "line": f.get("start_line"), "tier": "Tier-2"})
        preds_no_gate[eid] = {
            "eval_id": eid,
            "verdict": "ALERT" if raw_findings else "PASS",
            "alerts": raw_alerts,
        }

    gt_index = json.loads((VAULT / "ground_truth_index.json").read_text(encoding="utf-8"))
    spans_map = json.loads((VAULT / "ground_truth_spans.json").read_text(encoding="utf-8"))
    gt_pairs = gt_index["pairs"]

    res_with_gate = score_run(gt_pairs, preds_with_gate, spans_map)
    res_no_gate = score_run(gt_pairs, preds_no_gate, spans_map)

    out = {
        "replay_gate_stats": {
            "total_raw_findings": total_raw_findings,
            "total_accepted": total_accepted,
            "total_rejected": total_rejected,
            "reject_reasons": reject_reasons,
        },
        "tier2_only_with_replay_gate": res_with_gate,
        "tier2_only_no_replay_gate": res_no_gate,
    }
    (OUT_DIR / "tier2_ablation_metrics.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("=== REPLAY GATE STATS ===")
    print(json.dumps(out["replay_gate_stats"], indent=2))
    print("\n=== TIER-2 ONLY (LLM + Replay Gate) ===")
    print(json.dumps(res_with_gate["main_binary_295"], indent=2))
    for k, v in res_with_gate["cohorts"].items():
        print(f"  {k:30s}: N={v['N']:3d} TP={v['TP']:2d} FP={v['FP']:2d} TN={v['TN']:3d} FN={v['FN']:2d} Rec={v['Recall']:.4f} FPR={v['FPR']:.4f}")
    print("Multiversion chains:", res_with_gate["multiversion_chains"])
    print("Triage 12:", res_with_gate["triage_12"])
    print("Localization:", res_with_gate["localization"])

    print("\n=== TIER-2 ONLY (LLM, NO Replay Gate) ===")
    print(json.dumps(res_no_gate["main_binary_295"], indent=2))
    print("Localization:", res_no_gate["localization"])


if __name__ == "__main__":
    main()
