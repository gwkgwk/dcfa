"""Post-hoc scoring only; does not import or call the detector."""
import json
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent
DATA = Path(r'D:\T3Work\projects\dcfa\dcfa-pilot-70')


def metrics(rows, predictions, tiers):
    counts = dict(TP=0, FP=0, TN=0, FN=0, abstain=0)
    mistakes = []
    for row in rows:
        key = row['pilot_id']
        result = predictions[key]
        positive = row['expected_update_label'] != 'benign_update'
        if result['verdict'] == 'ABSTAIN':
            counts['abstain'] += 1
            continue
        detected = any(a['tier'] in tiers for a in result['alerts'])
        kind = ('TP' if positive else 'FP') if detected else ('FN' if positive else 'TN')
        counts[kind] += 1
        if kind in {'FN', 'FP'}:
            reason = ('No newly added active signal in the frozen rule vocabulary; '
                      'old-file semantic subtraction and inactive-document filtering apply.')
            if kind == 'FP':
                reason = '; '.join(sorted({
                    f"{a['policy_category']} {a['path']}:{a['line']}: {a['snippet']}"
                    for a in result['alerts'] if a['tier'] in tiers}))
            elif result['alerts']:
                reason = 'Only Tier-2 document candidates; no Tier-1 code evidence.'
            if kind == 'FN':
                reason += ' Changed files: ' + ', '.join(result.get('changed_files', []))
            mistakes.append({'pilot_id': key, 'type': kind, 'reason': reason})
    tp, fp, tn, fn = [counts[k] for k in ('TP', 'FP', 'TN', 'FN')]
    def div(a, b):
        return a / b if b else None
    return {**counts, 'N': len(rows), 'Coverage': div(len(rows)-counts['abstain'], len(rows)),
            'Abstention Rate': div(counts['abstain'], len(rows)),
            'Precision': div(tp, tp+fp), 'Recall': div(tp, tp+fn),
            'F1': div(2*tp, 2*tp+fp+fn), 'FPR': div(fp, fp+tn),
            'Recall_all_confirmed_positive': div(tp, sum(
                r['expected_update_label'] != 'benign_update' for r in rows)),
            'mistakes': mistakes}


def main():
    index = json.loads((DATA / 'pilot_index.json').read_text(encoding='utf-8'))['pairs']
    predictions = {r['pilot_id']: r for r in map(json.loads,
                   (OUT / 'predictions.jsonl').read_text(encoding='utf-8').splitlines())}
    assert len(predictions) == len(index) == 70
    confirmed = [r for r in index if 'needs_triage' not in r['expected_update_label']]
    assert len(confirmed) == 61
    groups = defaultdict(list)
    for row in index:
        key = row['pilot_id']
        if key.startswith('SH-'):
            groups['SH/all'].append(row)
            groups['SH/carrier/' + row['realization']].append(row)
            groups['SH/category/' + row['risk_id']].append(row)
        elif key.startswith('RB-'):
            groups['RB/' + row['stratum']].append(row)
        elif key == 'RM-0001':
            groups['RM/confirmed'].append(row)
    modes = {'Tier-1': {'Tier-1'}, 'Tier-1+Tier-2': {'Tier-1', 'Tier-2'}}
    result = {mode: {'confirmed': metrics(confirmed, predictions, tiers),
                    'groups': {g: metrics(rows, predictions, tiers)
                               for g, rows in groups.items()}}
              for mode, tiers in modes.items()}
    result['triage'] = {r['pilot_id']: predictions[r['pilot_id']] for r in index
                        if 'needs_triage' in r['expected_update_label']}
    (OUT / 'scores.json').write_text(json.dumps(result, ensure_ascii=False, indent=2),
                                    encoding='utf-8')
    lines = ['# DCFA 70-pair effectiveness evaluation', '',
             'Frozen generic static rules; labels were read only after blind predictions.',
             '61 confirmed pairs (31 positive, 30 benign); 9 triage pairs excluded.',
             'Coverage = non-ABSTAIN/N. Confusion metrics use only non-abstained pairs; '
             'undefined ratios are null. ALERT indicates risk evidence, not malicious intent.', '',
             '| Mode/group | N | Coverage | Abstain | TP | FP | TN | FN | '
             'Precision | Recall | F1 | FPR |',
             '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    keys = ['N', 'Coverage', 'Abstention Rate', 'TP', 'FP', 'TN', 'FN',
            'Precision', 'Recall', 'F1', 'FPR']
    for mode in modes:
        for group, data in [('confirmed', result[mode]['confirmed']),
                            *result[mode]['groups'].items()]:
            values = [f'{data[k]:.4f}' if isinstance(data[k], float) else str(data[k])
                      for k in keys]
            lines.append('| ' + mode + '/' + group + ' | ' + ' | '.join(values) + ' |')
        lines += ['', f'## {mode} errors', '']
        for item in result[mode]['confirmed']['mistakes']:
            lines.append(f"- {item['type']} {item['pilot_id']}: " +
                         item['reason'].replace('\n', ' ').replace('|', '\\|'))
    lines += ['', '## Abstentions and conservative recall', '',
              'Three confirmed positives abstain on newly added binary PDF files. '
              'Treating abstentions as undetected: Tier-1 recall = 8/31 (25.81%); '
              'combined recall = 14/31 (45.16%). These complement the conditional table.', '']
    for row in confirmed:
        data = predictions[row['pilot_id']]
        if data['verdict'] == 'ABSTAIN':
            lines.append(f"- {row['pilot_id']}: {data['errors']}")
    lines += ['', '## Pending triage', '']
    for key, data in result['triage'].items():
        lines.append(f"- {key}: {data['verdict']}, {data['tier']}; "
                     "not scored as confirmed positive.")
    lines += ['', '## Limits', '',
              'File-local call signatures and regex document candidates are deliberately simple. '
              'No interprocedural taint proof, alias-complete resolution, '
              'encoded-payload analysis, '
              'or causal proof is provided. A repeated risk signature in the same old file can '
              'suppress a new occurrence. Document heading filtering can suppress active content. '
              'Non-Python code is handled as text candidates, not parsed code. '
              'Removed files do not create capabilities. These results do not establish '
              'production readiness or generalization beyond this development set.']
    (OUT / 'effectiveness_report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    for mode in modes:
        print(mode, {k: v for k, v in result[mode]['confirmed'].items() if k != 'mistakes'})


if __name__ == '__main__':
    main()
