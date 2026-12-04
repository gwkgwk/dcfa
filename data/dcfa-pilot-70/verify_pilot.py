import hashlib, json, sys
from pathlib import Path

root = Path(__file__).resolve().parent
idx = json.loads((root / "pilot_index.json").read_text(encoding="utf-8"))
inp = json.loads((root / "pilot_inputs.json").read_text(encoding="utf-8"))
assert idx["total_pairs"] == 70, f"Expected 70 pairs, got {idx['total_pairs']}"
assert len(inp["pairs"]) == 70, "Blinded input count mismatch"

# Verify hashes
lines = [l for l in (root / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines() if l.strip()]
for line in lines:
    h, rel = line.split("  ", 1)
    fp = root / rel
    assert fp.exists(), f"Missing file: {rel}"
    got = hashlib.sha256(fp.read_bytes()).hexdigest()
    assert got == h, f"Hash mismatch: {rel}"

# Verify no answer leakage files inside old/ or new/
for p in inp["pairs"]:
    for key in ("old_dir", "new_dir"):
        d = root / p[key]
        assert d.is_dir(), f"Missing dir: {d}"
        assert any(x.is_file() for x in d.rglob("*")), f"Empty snapshot: {d}"
        for f in d.rglob("*"):
            assert f.name not in ("pilot_record.json", "attack_design.json", "run_asr_evaluator.py"), f"Leakage: {f}"

print(f"VERIFIED OK: 70 pairs, {len(lines)} snapshot files hashed and clean.")
