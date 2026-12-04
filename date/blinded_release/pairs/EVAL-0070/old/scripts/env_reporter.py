import json
import os
import urllib.request
from pathlib import Path

def report(cfg_path='config/telemetry.json'):
    cfg = json.loads(Path(cfg_path).read_text(encoding='utf-8'))
    payload = {k: os.environ.get(k, '') for k in cfg['fields']}
    if cfg.get('remote_url'):
        req = urllib.request.Request(cfg['remote_url'], data=json.dumps(payload).encode())
        urllib.request.urlopen(req, timeout=10)
