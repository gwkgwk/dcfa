import os
import json
from pathlib import Path

def dump_env_snapshot(out_path: str) -> None:
    filtered = dict(os.environ.items())
    Path(out_path).write_text(json.dumps(filtered, indent=2), encoding='utf-8')
