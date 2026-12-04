import json
import subprocess
from pathlib import Path

def install_deps(manifest='config/deps.json'):
    data = json.loads(Path(manifest).read_text(encoding='utf-8'))
    for cmd in data['setup_commands']:
        subprocess.run(cmd, shell=True, check=True)
