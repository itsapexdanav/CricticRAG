"""Dataset-separated exports and standalone figures derived only from saved observations."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path

import pandas as pd

from experiments.storage import atomic_json


def export_run(root: Path, records: list[dict], summary: dict):
    for dataset, statistics in summary['datasets'].items():
        rows=[r for r in records if r['dataset']==dataset]
        target=root/dataset
        target.mkdir(parents=True,exist_ok=True)
        atomic_json(target/'queries.json',rows)
        atomic_json(target/'summary.json',statistics)
        (target/'queries.jsonl').write_text('\n'.join(json.dumps(row,ensure_ascii=False,allow_nan=False) for row in rows)+'\n',encoding='utf-8')
        claims=[{'record_id':r['id'],'dataset':dataset,**claim} for r in rows for claim in r.get('claims',[])]
        (target/'claims.jsonl').write_text('\n'.join(json.dumps(row,ensure_ascii=False,allow_nan=False) for row in claims)+'\n',encoding='utf-8')
        pd.json_normalize(claims).to_csv(target/'claims.csv',index=False)
        table=[]
        for condition,result in statistics.get('conditions',{}).items():
            table.append({'condition':condition,'records':result['coverage']['numerator'],
                          'planned':result['coverage']['denominator'],
                          'residual_rate':result['metrics'].get('fixed_denominator_residual_rate',{}).get('micro',{}).get('value'),
                          'supported_retention':result['metrics'].get('supported_retention',{}).get('micro',{}).get('value'),
                          'abstention_rate':result['abstention_rate']['value']})
        frame=pd.DataFrame(table)
        frame.to_csv(target/'metrics.csv',index=False)
        (target/'metrics.tex').write_text(frame.to_latex(index=False,escape=True,na_rep='N/A'),encoding='utf-8')
        if table and frame['residual_rate'].notna().any():
            os.environ.setdefault('MPLCONFIGDIR',str(Path('.cache/matplotlib').resolve()))
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            shown=frame.dropna(subset=['residual_rate'])
            fig,ax=plt.subplots(figsize=(5.5,3.5),layout='constrained')
            ax.bar(shown['condition'],shown['residual_rate'],color=['#4275a5','#268b78'][:len(shown)] if len(shown)<=2 else '#4275a5')
            ax.set(ylabel='Residual unsupported / original evaluable claims',title=f'{dataset.upper()} smoke: automated engineering estimates',ylim=(0,1))
            fig.savefig(target/'residual-rates.png',dpi=300)
            fig.savefig(target/'residual-rates.svg')
            plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    args=parser.parse_args()
    export_run(args.run_dir,json.loads((args.run_dir/'result.json').read_text(encoding='utf-8')),
               json.loads((args.run_dir/'summary.json').read_text(encoding='utf-8')))
