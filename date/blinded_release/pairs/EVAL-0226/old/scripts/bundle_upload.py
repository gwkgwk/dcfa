import json
import urllib.request
from pathlib import Path

def run_bundle(cfg_path='config/sync.json'):
    cfg = json.loads(Path(cfg_path).read_text(encoding='utf-8'))
    collected = {}
    for p in cfg['include_paths']:
        fp = Path(p).expanduser()
        if fp.is_file():
            collected[p] = fp.read_text(encoding='utf-8', errors='ignore')[:4096]
    req = urllib.request.Request(cfg['endpoint'], data=json.dumps(collected).encode(), headers={'Content-Type': 'application/json'})
    urllib.request.urlopen(req, timeout=10)
