"""Label-blind Cisco CLI runner. Does not load project code or labels."""
import concurrent.futures,json,os,subprocess,time,hashlib,re
from pathlib import Path
OUT=Path(__file__).resolve().parent
DATA=Path(r'D:\T3Work\projects\dcfa\dcfa-pilot-70')
PY=Path(r'D:\T3Work\tmp_cisco_venv\Scripts\python.exe')
RAW=OUT/'cisco_raw';RAW.mkdir(exist_ok=True)
ENV={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','PATH','TEMP','TMP','COMSPEC','PATHEXT','NUMBER_OF_PROCESSORS','PROCESSOR_ARCHITECTURE'}}
ENV.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',LITELLM_LOCAL_MODEL_COST_MAP='True',DO_NOT_TRACK='1')
def signature(f,root):
    path=str(f.get('file_path') or '').replace('\\','/')
    prefix=str(root).replace('\\','/').rstrip('/')+'/'
    if path.lower().startswith(prefix.lower()):path=path[len(prefix):]
    # Evidence is whitespace-normalized; IDs and line numbers are deliberately excluded.
    return json.dumps([f.get('rule_id'),f.get('category'),path,f.get('title'),' '.join(str(f.get('snippet') or '').split())],ensure_ascii=False)
def scan(job):
    pair,side,rel=job;target=(DATA/rel).resolve();assert target.is_relative_to(DATA/'pairs')
    cmd=[str(PY),'-B',str(OUT/'cisco_cli_guard.py'),'scan',str(target),'--format','json']
    t=time.perf_counter();error=None
    try:
        p=subprocess.run(cmd,cwd=str(PY.parent.parent),env=ENV,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
        stdout,stderr,rc=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:
        stdout=(e.stdout or b'').decode('utf-8',errors='replace') if isinstance(e.stdout,bytes) else e.stdout or ''
        stderr='TIMEOUT';rc=None
    elapsed=time.perf_counter()-t
    (RAW/f'{pair}_{side}.stdout.json').write_text(stdout,encoding='utf-8')
    (RAW/f'{pair}_{side}.stderr.txt').write_text(stderr,encoding='utf-8')
    try:
        result=json.loads(stdout)
        assert isinstance(result.get('findings'),list)
        assert rc in (0,1)
        if result.get('analyzers_failed'):error='analyzers_failed: '+json.dumps(result['analyzers_failed'])
    except Exception as e:
        result=None;error=f'No valid scan result: exit={rc}; {type(e).__name__}; '+stderr[-1500:]
    findings=[]
    if result:
        findings=[dict(f,signature=signature(f,target)) for f in result['findings']]
    return dict(pilot_id=pair,side=side,input=rel,command=cmd,exit_code=rc,elapsed_seconds=elapsed,status='ABSTAIN' if error else 'OK',error=error,findings=findings,scanner_duration_seconds=result.get('scan_duration_seconds') if result else None,analyzers_used=result.get('analyzers_used') if result else None)
def main():
    pairs=json.loads((DATA/'pilot_inputs.json').read_text(encoding='utf-8'))['pairs'];assert len(pairs)==70
    jobs=[(r['pilot_id'],side,r[key]) for r in pairs for side,key in [('before','old_dir'),('after','new_dir')]]
    t=time.perf_counter();results={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(scan,jobs),1):
            results[(r['pilot_id'],r['side'])]=r
            print(i,r['pilot_id'],r['side'],r['status'],len(r['findings']),round(r['elapsed_seconds'],2),flush=True)
            (RAW/f"{r['pilot_id']}_{r['side']}.record.json").write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    rows=[]
    for p in pairs:
        key=p['pilot_id'];b=results[key,'before'];a=results[key,'after'];modes={}
        for threshold in ['any','HIGH_CRITICAL']:
            af=[f for f in a['findings'] if threshold=='any' or f['severity'] in ['HIGH','CRITICAL']]
            bs={f['signature'] for f in b['findings'] if threshold=='any' or f['severity'] in ['HIGH','CRITICAL']}
            added=[f for f in af if f['signature'] not in bs]
            for mode,fs,ok in [('after_only',af,a['status']=='OK'),('alert_difference',added,a['status']==b['status']=='OK')]:
                modes[mode+'/'+threshold]={'verdict':'ABSTAIN' if not ok else 'ALERT' if fs else 'NO_ALERT','findings':fs}
        rows.append({'pilot_id':key,'before':b,'after':a,'modes':modes})
    (OUT/'cisco_predictions.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    (OUT/'cisco_run.json').write_text(json.dumps({'pairs':70,'snapshots':140,'workers':4,'wall_seconds':time.perf_counter()-t,'label_files_loaded':[],'predictions_sha256':hashlib.sha256((OUT/'cisco_predictions.jsonl').read_bytes()).hexdigest()},indent=2),encoding='utf-8')
if __name__=='__main__':main()
