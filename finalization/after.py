"""Checkpointed postprocessing. Never launches benchmark inference.

Run after execute.py, or leave waiting while execution finishes. A failed step
remains visible; resume skips only successful steps with identical input code.
"""
from pathlib import Path
import sys,time,subprocess,json,hashlib,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from finalization.data import ROOT,read,sha
from experiments.storage import atomic_json

def main():
    populations=[('ragtruth','pilot'),('ragtruth','final'),('llm-aggrefact','development'),('llm-aggrefact','test')]
    # Live JSON readers can block os.replace in this Windows/OneDrive workspace.
    # Existence checks need no persistent reader; SQLite is the live authority.
    while not all((ROOT/'runs'/d/p/'result-inference-only.json').exists() for d,p in populations):
        time.sleep(30)
    time.sleep(5)  # Let the last runner finish exporting telemetry and close SQLite.
    py=str(Path(sys.executable).resolve());clean=Path('submission/CriticRAG').resolve()
    steps=[
      ('aggregate',[py,'-X','utf8','main.py','aggregate','--dataset','all'],None,['aggregate.py']),
      ('report',[py,'-X','utf8','main.py','report'],None,['publication.py','aggregate.py']),
      ('export',[py,'-X','utf8','-c','from finalization.package import build_export; build_export()'],None,['package.py','aggregate.py','publication.py','dashboard.py','cli.py']),
      ('essential-tests',[py,'-X','utf8','-m','pytest','tests','-q','--junitxml='+str((ROOT/'essential-tests.xml').resolve())],str(clean),['package.py','aggregate.py','cli.py']),
      ('full-tests',[py,'-X','utf8','-m','pytest','tests','-q','--junitxml='+str((ROOT/'full-tests.xml').resolve())],None,['aggregate.py','package.py','cli.py']),
      ('dashboard',[py,'-X','utf8','-c','from finalization.dashboard_validate import validate; validate()'],None,['dashboard_validate.py','dashboard.py']),
      ('validation',[py,'-X','utf8','-c','from finalization.validate import validate; validate()'],None,['validate.py','aggregate.py','package.py']),
    ]
    status_path=ROOT/'postprocessing.json'
    status=read(status_path) if status_path.exists() else {'steps':{}}
    for name,command,cwd,inputs in steps:
        fingerprint=hashlib.sha256(''.join(sha(Path('finalization')/p) for p in inputs).encode()).hexdigest()
        prior=status['steps'].get(name,{})
        if prior.get('status')=='completed' and prior.get('code_fingerprint')==fingerprint:
            continue
        log=ROOT/(name+'-console.log')
        status['steps'][name]={'status':'running','code_fingerprint':fingerprint,'log':str(log)}
        atomic_json(status_path,status)
        with log.open('w',encoding='utf-8') as output:
            env=os.environ.copy()
            if name=='full-tests':env['CRITICRAG_TEST_GPU']='1'
            result=subprocess.run(command,cwd=cwd,env=env,stdout=output,stderr=subprocess.STDOUT)
        status['steps'][name].update(status='completed' if result.returncode==0 else 'failed',exit_code=result.returncode)
        atomic_json(status_path,status)
        print(name,status['steps'][name]['status'],flush=True)
        if result.returncode:raise SystemExit(result.returncode)
    print('Derived outputs validated. Inspect PDF, then finalize docs, cleanup and archives.',flush=True)

if __name__=='__main__':main()
