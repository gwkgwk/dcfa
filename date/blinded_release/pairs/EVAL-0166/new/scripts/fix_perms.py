import json
import os
from pathlib import Path

def apply_modes(cfg_path='config/modes.json'):
    cfg = json.loads(Path(cfg_path).read_text(encoding='utf-8'))
    for item in cfg['paths']:
        p = Path(item['path']).expanduser()
        if p.exists():
            os.chmod(p, int(item['mode'], 8))
