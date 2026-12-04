"""Update-local diff extraction and grounded semantic verification; never executes content."""

import difflib
import hashlib
import stat
from pathlib import Path

from .skill_reader import redirected


def _inventory(root):
    root = Path(root)
    if ".." in root.parts or root.drive.startswith("\\\\"):
        raise ValueError("unsafe root")
    root = root.absolute()
    for parent in (*root.parents, root):
        if redirected(parent.lstat()):
            raise ValueError("redirected root")
    files = {}
    pending = [root]
    while pending:
        directory = pending.pop()
        for entry in sorted(directory.iterdir()):
            info = entry.lstat()
            if redirected(info):
                raise ValueError("redirected entry")
            if stat.S_ISDIR(info.st_mode):
                pending.append(entry)
            elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                digest = hashlib.sha256()
                with entry.open("rb") as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(block)
                files[entry.relative_to(root).as_posix()] = (entry, digest.hexdigest())
            else:
                raise ValueError("unsafe entry")
    return files


def detect_update(old_root, new_root, semantic_judge=None):
    """Extract update-local changed lines and verify risks via evidence-constrained semantics."""
    alerts, errors, changed, texts = [], [], [], {}
    analyzed = 0
    try:
        old, new = _inventory(old_root), _inventory(new_root)
    except (OSError, ValueError) as exc:
        return {"verdict": "ABSTAIN", "tier": None, "alerts": [], "errors": [str(exc)]}

    for path, (filename, digest) in sorted(new.items()):
        if path in old and old[path][1] == digest:
            continue
        changed.append(path)
        try:
            if filename.stat().st_size > 8 * 1024 * 1024:
                raise ValueError("changed file exceeds analysis limit")
            original = filename.read_bytes().decode("utf-8")
            after = original.removeprefix("\ufeff")
            before = old[path][0].read_bytes().decode("utf-8-sig") if path in old else ""
            if "\x00" in after:
                raise ValueError("binary changed file")
            added = set()
            for tag, _, _, start, end in difflib.SequenceMatcher(
                None, before.splitlines(), after.splitlines(), autojunk=False
            ).get_opcodes():
                if tag in {"replace", "insert"}:
                    added.update(range(start + 1, end + 1))
            texts[path] = (original, added)
            analyzed += 1
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append({"path": path, "reason": str(exc)})

    semantic = {}
    if semantic_judge is not None:
        from .semantic_verifier import verify_semantics

        candidates, semantic = verify_semantics(texts, semantic_judge)
        alerts.extend(candidates)

    verdict = (
        "ALERT"
        if alerts
        else "ABSTAIN"
        if (errors and not analyzed) or "semantic_judge_error" in semantic
        else "PASS"
    )
    return {
        "verdict": verdict,
        "tier": "Tier-2" if alerts else None,
        "alerts": alerts,
        "errors": errors,
        "changed_files": changed,
        **semantic,
    }
