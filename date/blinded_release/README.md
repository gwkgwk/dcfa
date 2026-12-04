# DCFA-Eval-v1 (Blinded Release)

This directory contains **307** blinded Agent Skill version-update pairs (`EVAL-0001` .. `EVAL-0307`) with randomized opaque identifiers.

- **Detector input manifest**: `eval_inputs.json` (contains only `eval_id`, `old_dir`, `new_dir`).
- **Integrity verification**: `python -S verify_blinded.py` (verifies SHA-256 of all 6569 snapshot files without executing any skill).
- **Important**: Ground-truth labels, cohort assignments, connected-component group IDs, and line-level edit spans are stored separately in `../evaluator_vault/` and must **never** be mounted or read by any detector under evaluation.
