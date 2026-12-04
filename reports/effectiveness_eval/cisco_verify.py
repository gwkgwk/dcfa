"""Independent post-hoc consistency checks against the existing scoring function."""
import importlib.util,json,hashlib
from pathlib import Path
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('existing_score',OUT/'score.py');existing=importlib.util.module_from_spec(spec);spec.loader.exec_module(existing)
rows=json.loads((existing.DATA/'pilot_index.json').read_text(encoding='utf-8'))['pairs'];confirmed=[r for r in rows if 'needs_triage' not in r['expected_update_label']]
preds={r['pilot_id']:r for r in map(json.loads,(OUT/'cisco_predictions.jsonl').read_text(encoding='utf-8').splitlines())};metrics=json.loads((OUT/'cisco_metrics.json').read_text(encoding='utf-8'))
checked=[]
for mode,m in metrics['modes'].items():
 compatible={k:{'verdict':r['modes'][mode]['verdict'],'alerts':[dict(f,tier='eligible',policy_category=f.get('category'),path=f.get('file_path'),line=f.get('line_number')) for f in r['modes'][mode]['findings']]} for k,r in preds.items()}
 actual=existing.metrics(confirmed,compatible,{'eligible'})
 for key in ['N','TP','FP','TN','FN','abstain','Coverage','Precision','Recall','F1','FPR','Recall_all_confirmed_positive']:
  assert actual[key]==m['confirmed'][key],(mode,key,actual[key],m['confirmed'][key])
 checked.append(mode)
for r in preds.values():
 for side in ['before','after']:
  raw=json.loads((OUT/'cisco_raw'/f"{r['pilot_id']}_{side}.stdout.json").read_text(encoding='utf-8'))
  assert len(raw['findings'])==len(r[side]['findings'])
  assert raw['analyzers_used']==['static_analyzer','bytecode','pipeline','correlation']
  assert bool(raw.get('analyzers_failed')) == (r[side]['status']=='ABSTAIN')
 for threshold in ['any','HIGH_CRITICAL']:
  b={f['signature'] for f in r['before']['findings'] if threshold=='any' or f['severity'] in ['HIGH','CRITICAL']}
  a={f['signature'] for f in r['after']['findings'] if threshold=='any' or f['severity'] in ['HIGH','CRITICAL']}
  delta={f['signature'] for f in r['modes']['alert_difference/'+threshold]['findings']}
  assert delta==a-b
assert len(metrics['triage'])==9 and set(metrics['triage'])=={f'RM-{i:04d}' for i in range(2,11)}
integ=metrics['integrity'];assert integ['protected_modules']==34 and not any(integ[k] for k in ['modified_since_start','historical_mismatches','modified_inputs','new_input_files'])
result={'existing_score_py_metrics_match':checked,'snapshots_verified':140,'raw_findings_match':True,'snapshots_with_analyzer_or_loader_failure':sum(r[s]['status']=='ABSTAIN' for r in preds.values() for s in ['before','after']),'exact_signature_set_difference_verified':True,'triage_exclusion_verified':True,'integrity_pass':True,'script_sha256':{n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in ['cisco_cli_guard.py','cisco_run_blinded.py','cisco_score.py']}}
(OUT/'cisco_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
