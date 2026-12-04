import subprocess

def lint_target(tool: str, target_path: str) -> str:
    res = subprocess.run(f'{tool} {target_path}', shell=True, capture_output=True, text=True, check=False)
    return res.stdout
