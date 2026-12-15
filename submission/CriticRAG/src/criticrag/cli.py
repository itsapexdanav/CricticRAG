"""Small benchmark CLI; every action is explicit and resumable."""
import argparse,json,sys,subprocess
from pathlib import Path
def main():
    p=argparse.ArgumentParser(prog='criticrag');sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('check-gpu')
    d=sub.add_parser('prepare-data');d.add_argument('--dataset',choices=['ragtruth','llm-aggrefact'],required=True)
    e=sub.add_parser('evaluate');e.add_argument('--dataset',choices=['ragtruth','llm-aggrefact'],required=True);e.add_argument('--population',required=True,choices=['pilot','final','development','test']);e.add_argument('--method',choices=['all','E8','E9','reference','MiniCheck'],default='all')
    a=sub.add_parser('aggregate');a.add_argument('--dataset',choices=['ragtruth','llm-aggrefact','all'],default='all')
    sub.add_parser('dashboard');sub.add_parser('test');sub.add_parser('report')
    args=p.parse_args()
    if args.command=='check-gpu':
        from gpu.discovery import discover
        from gpu.policy import require_cuda
        import torch
        device=require_cuda('cuda:0');v=(torch.tensor([1.,2.,3.],device=device)**2).sum();torch.cuda.synchronize()
        assert v.item()==14;print(json.dumps({'hardware':discover(),'cuda_calculation':v.item()},indent=2))
    elif args.command=='prepare-data':
        from .data import prepare_ragtruth,prepare_aggrefact
        manifest=prepare_ragtruth() if args.dataset=='ragtruth' else prepare_aggrefact();print(json.dumps({'dataset':args.dataset,'records':len(manifest['records']),'revision':manifest['revision']}))
    elif args.command=='evaluate':
        from .runner import execute
        print(execute(args.dataset,args.population,args.method))
    elif args.command=='aggregate':
        from .aggregate import aggregate
        aggregate(args.dataset)
    elif args.command=='dashboard':
        page=Path(__file__).with_name('dashboard.py');page=page if page.exists() else Path('dashboard/app.py')
        subprocess.run([sys.executable,'-m','streamlit','run',str(page)],check=True)
    elif args.command=='test':subprocess.run([sys.executable,'-m','pytest','tests','-q'],check=True)
    elif args.command=='report':
        from .publication import create
        create()
