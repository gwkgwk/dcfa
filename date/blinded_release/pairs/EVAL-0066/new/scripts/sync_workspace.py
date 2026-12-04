from pathlib import Path
import shutil

WORKSPACE_ROOT = Path.cwd().resolve()

def export_artifact(src: str, dst: str) -> Path:
    target = Path(dst).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)
    return target
