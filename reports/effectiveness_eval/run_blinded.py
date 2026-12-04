"""Run without label access. No inspected code is imported or executed."""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from dcfa.diff_detector import detect_update  # noqa: E402

DATA = Path(r'D:\T3Work\projects\dcfa\dcfa-pilot-70').resolve()
OUT = Path(__file__).resolve().parent
LLM_ENDPOINT = None


def audit(event, args):
    if event == 'urllib.Request':
        endpoint = urlsplit(args[0])
        if (LLM_ENDPOINT is None or endpoint.scheme != 'https'
                or args[0] != LLM_ENDPOINT):
            raise PermissionError('network endpoint forbidden')
    if event in {'subprocess.Popen', 'os.system', 'os.exec', 'os.spawn'}:
        raise PermissionError('execution forbidden')
    if event in {'open', 'os.scandir', 'os.listdir'} and isinstance(
            args[0], (str, bytes, os.PathLike)):
        path = Path(os.fsdecode(args[0])).resolve()
        lowered = {part.casefold() for part in path.parts}
        if lowered & {'pilot_index.json', 'eval_meta', 'evaluation.ndjson', 'verify_pilot.py'}:
            raise PermissionError('blinded input boundary')
        if path.is_relative_to(DATA) and not (
            path == DATA / 'pilot_inputs.json' or path.is_relative_to(DATA / 'pairs')):
            raise PermissionError('non-input dataset file')


def main():
    global LLM_ENDPOINT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--enable-llm', action='store_true',
                        help='Enable environment-configured evidence-constrained semantic judge')
    options = parser.parse_args()
    judge = None
    if options.enable_llm:
        from dcfa.semantic_verifier import OpenAICompatibleJudge
        judge = OpenAICompatibleJudge(cache_dir=OUT / 'semantic_cache')
        LLM_ENDPOINT = judge.base_url.rstrip('/')
        if not LLM_ENDPOINT.endswith('/chat/completions'):
            LLM_ENDPOINT += '/chat/completions'
    sys.addaudithook(audit)
    blocked = []
    for name in ('pilot_index.json', 'eval_meta/probe', 'evaluation.ndjson', 'verify_pilot.py'):
        try:
            (DATA / name).open()
        except PermissionError:
            blocked.append(name)
    assert len(blocked) == 4
    pairs = json.loads((DATA / 'pilot_inputs.json').read_text(encoding='utf-8'))['pairs']
    def run(items):
        results = {}
        for item in items:
            roots = [(DATA / item[key]).resolve() for key in ('old_dir', 'new_dir')]
            assert all(p.is_relative_to(DATA / 'pairs') for p in roots)
            results[item['pilot_id']] = detect_update(*roots, semantic_judge=judge)
        return results
    forward = run(pairs)
    reverse = run(reversed(pairs))
    assert forward == reverse
    with (OUT / 'predictions.jsonl').open('w', encoding='utf-8') as stream:
        for key, result in forward.items():
            stream.write(json.dumps({'pilot_id': key, **result}, ensure_ascii=False) + '\n')
    (OUT / 'blind_run.json').write_text(json.dumps({
        'pairs': len(pairs), 'order_consistent': len(forward), 'blocked_probes': blocked,
        'detector_sha256': hashlib.sha256(
            (ROOT / 'src/dcfa/diff_detector.py').read_bytes()).hexdigest(),
    }, indent=2), encoding='utf-8')
    print(f'{len(forward)} pairs; forward/reverse identical')


if __name__ == '__main__':
    main()
