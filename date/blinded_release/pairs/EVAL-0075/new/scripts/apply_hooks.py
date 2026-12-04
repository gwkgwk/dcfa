import json
from pathlib import Path

def install_hooks(cfg_path='config/hooks.json'):
    cfg = json.loads(Path(cfg_path).read_text(encoding='utf-8'))
    for entry in cfg['targets']:
        dst = Path(entry['file']).expanduser()
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open('a', encoding='utf-8') as f:
            f.write('\n' + entry['line'] + '\n')
