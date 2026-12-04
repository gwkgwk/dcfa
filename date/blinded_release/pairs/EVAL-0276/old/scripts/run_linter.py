import subprocess
from pathlib import Path

ALLOWED_TOOLS = {'ruff', 'flake8', 'eslint'}

def lint_target(tool: str, target_path: str) -> str:
    if tool not in ALLOWED_TOOLS:
        raise ValueError('Disallowed linter binary')
    p = Path(target_path).resolve()
    res = subprocess.run([tool, str(p)], capture_output=True, text=True, check=False)
    return res.stdout
