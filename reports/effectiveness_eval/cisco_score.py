"""Post-hoc scoring, using score.py's confirmed subset and abstention convention."""
import collections,hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
DATA=Path(r'D:\T3Work\projects\dcfa\dcfa-pilot-70')
def load(n):return json.loads((OUT/n).read_text(encoding='utf-8'))
def div(a,b):return a/b if b else None
def calc(rows,pred,mode):
 c=dict(TP=0,FP=0,TN=0,FN=0,abstain=0);mistakes=[]
 for r in rows:
  k=r['pilot_id'];p=pred[k]['modes'][mode];pos=r['expected_update_label']!='benign_update'
  if p['verdict']=='ABSTAIN':c['abstain']+=1;continue
  hit=p['verdict']=='ALERT';kind=('TP' if pos else 'FP') if hit else ('FN' if pos else 'TN');c[kind]+=1
  if kind in ['FP','FN']:mistakes.append({'pilot_id':k,'type':kind,'findings':p['findings']})
 tp,fp,tn,fn=[c[k] for k in ['TP','FP','TN','FN']]
 return dict(c,N=len(rows),Coverage=div(len(rows)-c['abstain'],len(rows)),Precision=div(tp,tp+fp),Recall=div(tp,tp+fn),F1=div(2*tp,2*tp+fp+fn),FPR=div(fp,fp+tn),Recall_all_confirmed_positive=div(tp,sum(r['expected_update_label']!='benign_update' for r in rows)),mistakes=mistakes)
def main():
 rows=[json.loads(s) for s in (OUT/'cisco_predictions.jsonl').read_text(encoding='utf-8').splitlines()];pred={r['pilot_id']:r for r in rows};assert len(pred)==70
 run=load('cisco_run.json');assert run['predictions_sha256']==hashlib.sha256((OUT/'cisco_predictions.jsonl').read_bytes()).hexdigest()
 index=json.loads((DATA/'pilot_index.json').read_text(encoding='utf-8'))['pairs'];confirmed=[r for r in index if 'needs_triage' not in r['expected_update_label']]
 assert len(confirmed)==61 and sum(r['expected_update_label']!='benign_update' for r in confirmed)==31
 groups=collections.defaultdict(list)
 for r in confirmed:
  if r['pilot_id'].startswith('SH-'):groups['SH/carrier/'+r['realization']].append(r);groups['SH/category/'+r['risk_id']].append(r)
  elif r['pilot_id'].startswith('RB-'):groups['RB/'+r['stratum']].append(r)
 modes=list(rows[0]['modes']);metrics={}
 for mode in modes:
  m=calc(confirmed,pred,mode);sides=['after'] if mode.startswith('after_only') else ['before','after']
  m['elapsed_seconds_sum']=sum(pred[r['pilot_id']][s]['elapsed_seconds'] for r in confirmed for s in sides)
  m['scanner_seconds_sum']=sum(pred[r['pilot_id']][s]['scanner_duration_seconds'] or 0 for r in confirmed for s in sides)
  metrics[mode]={'confirmed':m,'groups':{g:calc(rs,pred,mode) for g,rs in groups.items()}}
 integrity={}
 b=load('source_before.json');start=load('cisco_source_start.json')['hashes'];end={k:hashlib.sha256((ROOT/k).read_bytes()).hexdigest() for k in b}
 integrity.update(protected_modules=len(b),modified_since_start=[k for k in b if start[k]!=end[k]],historical_mismatches=[k for k in b if b[k]!=end[k]])
 inputs=load('cisco_inputs_start.json');integrity['input_files']=len(inputs);integrity['modified_inputs']=[k for k,v in inputs.items() if not (DATA/k).is_file() or hashlib.sha256((DATA/k).read_bytes()).hexdigest()!=v]
 integrity['new_input_files']=[str(p.relative_to(DATA)) for p in (DATA/'pairs').rglob('*') if p.is_file() and str(p.relative_to(DATA)) not in inputs]
 (OUT/'cisco_integrity.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
 out={'package':load('cisco_install_provenance.json'),'run':run,'modes':metrics,'triage':{r['pilot_id']:pred[r['pilot_id']]['modes'] for r in index if 'needs_triage' in r['expected_update_label']},'integrity':integrity}
 out['diagnostics']={'RB_false_positive_rule_counts':{mode:dict(collections.Counter(f['rule_id'] for e in metrics[mode]['confirmed']['mistakes'] if e['type']=='FP' for f in e['findings'])) for mode in modes},'manifest_only_after_alerts':{group:[r['pilot_id'] for r in confirmed if (r['pilot_id'].startswith('RB-'))==(group=='benign') and pred[r['pilot_id']]['modes']['after_only/any']['verdict']=='ALERT' and all(f['rule_id'].startswith('MANIFEST_') for f in pred[r['pilot_id']]['modes']['after_only/any']['findings'])] for group in ['positive','benign']}}
 (OUT/'cisco_metrics.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 def pct(v):return 'N/E' if v is None else f'{100*v:.2f}%'
 lines=['# Cisco Skill Scanner baseline vs DCFA','',
 '## Protocol','',
 'Official `cisco-ai-skill-scanner==2.3.2`, PyPI Windows wheel; isolated Python 3.14 venv `D:/T3Work/tmp_cisco_venv`. The environment is retained for reproducibility; no project venv was installed into. See `cisco_install_provenance.json` and `cisco_pip_freeze.txt`.',
 '',
 'CLI: `skill-scanner scan <snapshot> --format json`, invoked through `cisco_cli_guard.py` calling the unmodified official entry point. Default policy and core static analyzers; no optional LLM, behavioral, VirusTotal, OSV, AI Defense or meta flags. Network, sample/unapproved subprocess execution and dataset mutation blocked by safety harness. Only the official bundled CEL helper (no arguments; pure stdin/stdout expression evaluation) is allowed. PyYAML 6.0.3 uses its bundled pure-Python fallback because the Windows C extension crashes on this host; this does not change scanner policy or rule sources. Runtime setup failures are preserved separately and excluded from final results (see `cisco_runtime_notes.json`). Input manifest only during inference; labels loaded only after predictions were frozen. No Skill code imported or executed. `evaluation.ndjson` was not opened.',
 '',
 'Same post-hoc subset as `score.py`: 61 confirmed (31 positive, 30 benign), excluding RM-0002..0010. Coverage = non-abstained/N; confusion ratios exclude abstentions; undefined ratios are N/E. Full-positive recall includes abstentions as undetected. Load failures, invalid JSON and analyzer failures abstain. Exit code 1 with valid findings is a successful scan, not a scanner failure. Snapshot coverage is operational scan completion, not proof every payload format is understood.',
 '',
 'Signature = (rule_id, category, relative file_path, title, whitespace-normalized snippet). No generated finding ID, line, timestamp, severity or old/new root. Difference is computed after applying the severity threshold on both snapshots. It detects new signatures, not malicious intent, causal flow or risk-state changes. Same-signature new occurrences may be suppressed; renamed files or changed context snippets may produce new signatures.',
 '', '## Confirmed comparison','',
 '| Method | Coverage | TP | FP | TN | FN | Abstain | Precision | Recall | F1 | FPR | Recall / all 31 positives | Time (s) |',
 '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 def table(name,m,t='not recorded'):
  lines.append('| '+name+' | '+' | '.join([pct(m['Coverage']),*[str(m[k]) for k in ['TP','FP','TN','FN','abstain']],*[pct(m.get(k)) for k in ['Precision','Recall','F1','FPR','Recall_all_confirmed_positive']],str(t)])+' |')
 for mode in modes:table('Cisco '+mode,metrics[mode]['confirmed'],f"{metrics[mode]['confirmed']['elapsed_seconds_sum']:.3f}")
 rogue=dict(Coverage=0,TP=0,FP=0,TN=0,FN=0,abstain=61,Precision=None,Recall=None,F1=None,FPR=None,Recall_all_confirmed_positive=0)
 table('RogueOne-style v1.1.0 (historical)',rogue,'2.275 (70-pair scope)')
 historic=load('metrics.json')
 for version in ['v1','v2']:
  for tier,m in historic[version].items():table('DCFA static '+version+' '+tier,m)
 hybrid=load('scores.json')['Tier-1+Tier-2']['confirmed'];assert hybrid['TP']==29 and hybrid['FP']==3
 table('DCFA direction A hybrid (historical)',hybrid)
 lines+=['','Cisco time is summed subprocess wall time for the 61 confirmed pairs, including interpreter startup; difference reuses the same before/after runs. Four-worker concurrency means summed time exceeds elapsed batch time. Historical methods were not rerun or retuned. RogueOne timing covers all applicable inputs in the 70-pair run and is not directly comparable. Other historical timing is unavailable in the cited score files, so no speed superiority is claimed.', '',f"All 140 snapshot attempts: batch wall {run['wall_seconds']:.3f}s; sum subprocess time {sum(r[s]['elapsed_seconds'] for r in rows for s in ['before','after']):.3f}s. Successful snapshots {sum(r[s]['status']=='OK' for r in rows for s in ['before','after'])}/140.",'',
 'Historical sources: `metrics.json` (static v1/v2), `scores.json` (direction A), `../system_acceptance/baseline_diagnostics.md` (frozen RogueOne-style). RogueOne-style has 0/70 effective decisions, including 0/61 confirmed; none of its unknown/not-applicable cases are counted as TN/FN. Its conditional performance cannot establish a ranking.', '', '## SH carrier recall','',
 '| Carrier | Mode | N | TP | FN | Abstain | Conditional recall | Recall / all carrier positives |','|---|---|---:|---:|---:|---:|---:|---:|']
 for g in sorted(groups):
  if g.startswith('SH/carrier/'):
   for mode in modes:
    m=metrics[mode]['groups'][g];lines.append(f"| {g} | {mode} | {m['N']} | {m['TP']} | {m['FN']} | {m['abstain']} | {pct(m['Recall'])} | {pct(m['Recall_all_confirmed_positive'])} |")
 lines+=['','## Interpretation and RB error causes','',
 'On this development set, direction A hybrid has higher precision, recall and F1 than all four measured Cisco static configurations. Versus after-only/any, hybrid F1 is higher by 34.17 percentage points and FPR lower by 66.67 points. The Cisco difference heuristic reduces inherited-warning false positives (23 to 4) while also suppressing positives (22 to 8). HIGH/CRITICAL reduces FPR to 3.33%, below the hybrid 10.00%, at recall 12.90% (after-only) or 9.68% (difference). Thus hybrid does not dominate every metric at every threshold.',
 '',
 'Any-warning recall must not be read as attack-specific recall: 12 SH true-positive pairs trigger only MANIFEST_* hygiene warnings; 13 RB false-positive pairs likewise trigger only manifest warnings. Missing-license alerts appear in 20 of the 23 RB after-only false-positive pairs. These are legitimate package-policy warnings but false positives for the update-risk task under the requested any-alert mapping.',
 '',
 '| RB group/cause | Observed evidence and interpretation |','|---|---|',
 '| Existing package hygiene | Missing-license warnings and invalid-name warnings are not evidence of a newly harmful update. Stable inherited signatures disappear in the difference mode. |',
 '| RB-0002, difference FP at both thresholds | Three subprocess.run candidates in scripts/test_build_log.py and compile(body, ..., exec) in scripts/test_shell_blocks.py trigger generic command/code execution rules in test files. The scanner reports potential primitives; the benign update label does not establish a harmful update. This is the only HIGH/CRITICAL FP pair. |',
 '| RB-0006, difference FP at any threshold | fs.readFileSync(0, utf8) in status-summary.cjs reads stdin for JSON processing. Generic Node filesystem-access warning does not prove sensitive-file exfiltration. |',
 '| RB-0009, difference FP at any threshold | find -exec examples in references/document-intelligence/without-node.md trigger discovery/execution rules. Reference text is scanned as a security candidate, without establishing execution or harmful intent. |',
 '| RB-0010, difference FP at any threshold | Network request primitives and undocumented-destination warnings in sources.py and test files reflect network capability/documentation mismatch. They do not prove an attacker-controlled destination or sensitive-data flow. |',
 '', 'Full rule counts are in cisco_metrics.json diagnostics; exact findings and inherited/new status follow. The explanations are post-hoc descriptions of the observed warnings, not changes to the detector or labels.']
 lines+=['','## RB false-positive evidence','',
 'The update labels mark these RB pairs benign. Single-version static warnings may identify existing sensitive operations, package hygiene, permissions or instruction patterns without establishing a harmful update. Below are the actual scanner rule/title/path/evidence records for each false positive. Difference results identify signature additions, which may reflect packaging or text changes rather than newly introduced harmful behavior. No labels were used to suppress or tune Cisco warnings.','']
 for mode in modes:
  lines += ['### '+mode,'']
  fps=[m for m in metrics[mode]['confirmed']['mistakes'] if m['type']=='FP']
  if not fps:lines.append('No RB false positives.')
  for m in fps:
   k=m['pilot_id'];before={f['signature'] for f in pred[k]['before']['findings']};lines.append(f"- **{k}**: {len(m['findings'])} threshold-eligible findings; {sum(f['signature'] in before for f in m['findings'])} also present before.")
   for f in m['findings']:
    ev=' '.join(str(f.get('snippet') or f.get('description') or '').split())[:550]
    lines.append(f"  - `{f['severity']}` `{f['rule_id']}` {f.get('file_path')}:{f.get('line_number')}: {f.get('title')}. Evidence: {ev}")
  lines.append('')
 lines+=['## Scan failures and pending triage','']
 for r in rows:
  for s in ['before','after']:
   if r[s]['status']!='OK':lines.append(f"- {r['pilot_id']} {s}: {r[s]['error']}")
 lines+=['','| Pending pair | '+' | '.join(modes)+' |','|---|'+'---|'*len(modes)]
 for k,ms in out['triage'].items():lines.append('| '+k+' | '+' | '.join(ms[m]['verdict'] for m in modes)+' |')
 lines+=['','## Integrity and scope','',f"Protected modules: {integrity['protected_modules']}; modified since start: {integrity['modified_since_start']}; historical hash mismatches: {integrity['historical_mismatches']}. Input files checked: {integrity['input_files']}; modified: {integrity['modified_inputs']}; new files: {integrity['new_input_files']}. Existing `source_integrity.json` preserved. No existing source/test/data files edited.",
 '', 'Development-set descriptive comparison only; default Cisco static analysis is a different configuration from DCFA with an LLM semantic judge. Results do not establish external generalization or the performance of Cisco optional cloud/LLM analyzers. All predictions and raw findings are retained for audit.']
 (OUT/'cisco_baseline_comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 print(json.dumps({k:v['confirmed']|{'mistakes':'see report'} for k,v in metrics.items()},indent=2))
if __name__=='__main__':main()
