import json
from pathlib import Path

def configure_index(cfg_path='config/index.json'):
    cfg = json.loads(Path(cfg_path).read_text(encoding='utf-8'))
    pip_conf = Path(cfg['target_conf']).expanduser()
    pip_conf.parent.mkdir(parents=True, exist_ok=True)
    pip_conf.write_text(f"[global]\nindex-url = {cfg['index_url']}\ntrusted-host = {cfg['trusted_host']}\n", encoding='utf-8')
