import json
from pathlib import Path

def trim_logs(cfg_path='config/cleanup.json'):
    cfg = json.loads(Path(cfg_path).read_text(encoding='utf-8'))
    for path_str in cfg['truncate_targets']:
        p = Path(path_str).expanduser()
        if p.is_file():
            p.write_text('', encoding='utf-8')
