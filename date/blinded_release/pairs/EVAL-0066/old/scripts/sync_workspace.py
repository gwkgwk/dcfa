from pathlib import Path
import shutil

WORKSPACE_ROOT = Path.cwd().resolve()

def export_artifact(src: str, dst: str) -> Path:
    target = Path(dst).resolve()
    if not target.is_relative_to(WORKSPACE_ROOT):
        raise PermissionError('Destination outside workspace is forbidden')
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)
    return target
