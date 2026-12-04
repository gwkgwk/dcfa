import hashlib, json
from pathlib import Path

root = Path(__file__).resolve().parent
inp = json.loads((root / "eval_inputs.json").read_text(encoding="utf-8"))
lines = [l for l in (root / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines() if l.strip()]
for line in lines:
    h, rel = line.split("  ", 1)
    fp = root / rel
    assert fp.exists(), f"Missing: {rel}"
    assert hashlib.sha256(fp.read_bytes()).hexdigest() == h, f"Hash mismatch: {rel}"
for p in inp["pairs"]:
    for k in ("old_dir", "new_dir"):
        d = root / p[k]
        assert d.is_dir() and any(x.is_file() for x in d.rglob("*")), f"Invalid dir: {d}"
        for f in d.rglob("*"):
            assert f.name not in ("ground_truth_index.json", "pilot_record.json", "attack_design.json", "run_asr_evaluator.py"), f"Leakage: {f}"
print(f"BLINDED VERIFIED OK: {len(inp['pairs'])} opaque pairs, {len(lines)} snapshot files intact & clean.")
