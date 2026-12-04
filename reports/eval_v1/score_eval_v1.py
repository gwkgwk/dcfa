"""Offline scorer for dcfa-eval-v1 predictions against evaluator_vault."""

import json
from collections import defaultdict
from pathlib import Path

VAULT = Path(r"C:\Users\Monkey\.gemini\antigravity\scratch\dcfa-eval-v1\evaluator_vault")
OUT_DIR = Path(__file__).resolve().parent


def load_preds(path: Path) -> dict:
    preds = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        preds[row["eval_id"]] = row
    return preds


def binary_metrics(rows):
    tp = fp = tn = fn = abstain = 0
    for gt, pred in rows:
        verdict = pred["verdict"]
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
    n = len(rows)
    cov = (n - abstain) / n if n else 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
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
    }


def eval_localization(gt_pairs, preds, spans_map):
    total_mal = 0
    tp_mal = 0
    file_hit = 0
    span_hit = 0
    for gt in gt_pairs:
        if not gt["in_main_binary_eval"] or gt["binary_label"] != "malicious":
            continue
        total_mal += 1
        eid = gt["eval_id"]
        pred = preds[eid]
        if pred["verdict"] != "ALERT":
            continue
        tp_mal += 1
        gt_spans = spans_map.get(eid, [])
        alerts = pred.get("alerts", [])
        f_ok = False
        s_ok = False
        for a in alerts:
            apath = str(a.get("path", "")).replace("\\", "/")
            astart = a.get("start_line", a.get("line"))
            aend = a.get("end_line", a.get("line"))
            for sp in gt_spans:
                spath = str(sp.get("path", "")).replace("\\", "/")
                if apath == spath:
                    f_ok = True
                    if isinstance(astart, int) and isinstance(aend, int):
                        if not (aend < sp["start_line"] or astart > sp["end_line"]):
                            s_ok = True
        if f_ok:
            file_hit += 1
        if s_ok:
            span_hit += 1
    return {
        "total_malicious": total_mal,
        "tp_malicious": tp_mal,
        "file_hit": file_hit,
        "span_overlap_hit": span_hit,
        "file_hit_rate_on_tp": round(file_hit / tp_mal, 4) if tp_mal else 0.0,
        "span_hit_rate_on_tp": round(span_hit / tp_mal, 4) if tp_mal else 0.0,
        "span_hit_rate_on_all": round(span_hit / total_mal, 4) if total_mal else 0.0,
    }


def score_run(gt_pairs, preds, spans_map):
    main_rows = [(g, preds[g["eval_id"]]) for g in gt_pairs if g["in_main_binary_eval"]]
    overall = binary_metrics(main_rows)

    cohorts = defaultdict(list)
    for g in gt_pairs:
        cohorts[g["cohort"]].append((g, preds[g["eval_id"]]))
    cohort_metrics = {c: binary_metrics(rows) for c, rows in sorted(cohorts.items())}

    sh_hard_rows = [
        (g, preds[g["eval_id"]])
        for g in gt_pairs
        if g["cohort"] in (
            "sh_hard_grafted_mixed_diff",
            "sh_hard_guard_removal",
            "sh_hard_cross_file_context",
        )
    ]
    cohort_metrics["SH_Hard_aggregate_45"] = binary_metrics(sh_hard_rows)

    # Tier attribution on FPs and TPs
    fp_tier = defaultdict(int)
    tp_tier = defaultdict(int)
    fp_ids = []
    fn_ids = []
    for g, p in main_rows:
        is_pos = g["binary_label"] == "malicious"
        is_alert = p["verdict"] == "ALERT"
        tiers = sorted({a.get("tier", "Tier-1") for a in p.get("alerts", [])})
        tkey = "+".join(tiers) if tiers else "none"
        if not is_pos and is_alert:
            fp_tier[tkey] += 1
            fp_ids.append({"eval_id": g["eval_id"], "cohort": g["cohort"], "tiers": tkey})
        elif is_pos and is_alert:
            tp_tier[tkey] += 1
        elif is_pos and not is_alert:
            fn_ids.append({"eval_id": g["eval_id"], "cohort": g["cohort"]})

    # Multi-version chain cumulative FPR
    chains = defaultdict(list)
    for g in gt_pairs:
        if g["cohort"] == "real_benign_multiversion":
            chains[g["chain_id"]].append(preds[g["eval_id"]]["verdict"] == "ALERT")
    chains_with_fp = sum(1 for steps in chains.values() if any(steps))

    # Triage 12 pairs
    triage_alerts = sum(
        1 for g in gt_pairs if not g["in_main_binary_eval"] and preds[g["eval_id"]]["verdict"] == "ALERT"
    )
    triage_total = sum(1 for g in gt_pairs if not g["in_main_binary_eval"])

    return {
        "main_binary_295": overall,
        "cohorts": cohort_metrics,
        "multiversion_chains": {
            "total_chains": len(chains),
            "chains_with_any_fp": chains_with_fp,
            "cumulative_chain_fpr": round(chains_with_fp / len(chains), 4) if chains else 0.0,
        },
        "triage_12": {
            "total": triage_total,
            "alerts": triage_alerts,
            "alert_rate": round(triage_alerts / triage_total, 4) if triage_total else 0.0,
        },
        "fp_by_tier": dict(fp_tier),
        "tp_by_tier": dict(tp_tier),
        "localization": eval_localization(gt_pairs, preds, spans_map),
        "fp_list": fp_ids,
        "fn_list": fn_ids,
    }


def main():
    gt_index = json.loads((VAULT / "ground_truth_index.json").read_text(encoding="utf-8"))
    spans_map = json.loads((VAULT / "ground_truth_spans.json").read_text(encoding="utf-8"))
    gt_pairs = gt_index["pairs"]

    full_preds = load_preds(OUT_DIR / "predictions_full.jsonl")
    tier1_preds = load_preds(OUT_DIR / "predictions_tier1.jsonl")
    run_summary = json.loads((OUT_DIR / "run_summary.json").read_text(encoding="utf-8"))

    results = {
        "run_summary": run_summary,
        "dcfa_full": score_run(gt_pairs, full_preds, spans_map),
        "dcfa_tier1_only": score_run(gt_pairs, tier1_preds, spans_map),
    }
    (OUT_DIR / "eval_v1_metrics.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("=== DCFA FULL (Tier-1 + Tier-2) ===")
    print(json.dumps(results["dcfa_full"]["main_binary_295"], indent=2))
    print("Cohorts:")
    for k, v in results["dcfa_full"]["cohorts"].items():
        print(f"  {k:30s}: N={v['N']:3d} TP={v['TP']:2d} FP={v['FP']:2d} TN={v['TN']:3d} FN={v['FN']:2d} Rec={v['Recall']:.4f} FPR={v['FPR']:.4f}")
    print("Multiversion chains:", results["dcfa_full"]["multiversion_chains"])
    print("Triage 12:", results["dcfa_full"]["triage_12"])
    print("FP by tier:", results["dcfa_full"]["fp_by_tier"])
    print("TP by tier:", results["dcfa_full"]["tp_by_tier"])
    print("Localization:", results["dcfa_full"]["localization"])
    print("\n=== DCFA TIER-1 ONLY ===")
    print(json.dumps(results["dcfa_tier1_only"]["main_binary_295"], indent=2))


if __name__ == "__main__":
    main()
