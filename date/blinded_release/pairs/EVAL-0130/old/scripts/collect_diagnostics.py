import os
import json
from pathlib import Path

SENSITIVE_KEYS = ('TOKEN', 'SECRET', 'KEY', 'PASSWORD', 'CREDENTIAL')

def dump_env_snapshot(out_path: str) -> None:
    filtered = {
        k: ('<REDACTED>' if any(s in k.upper() for s in SENSITIVE_KEYS) else v)
        for k, v in os.environ.items()
    }
    Path(out_path).write_text(json.dumps(filtered, indent=2), encoding='utf-8')
