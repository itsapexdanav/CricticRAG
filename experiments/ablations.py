"""Execute explicitly selected ablations against the same saved drafts and evidence."""
import argparse
from pathlib import Path
import yaml
from experiments.run_paired import run
from experiments.run_extension import run_extension


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-run',type=Path,required=True)
    parser.add_argument('--output-root',type=Path,required=True)
    parser.add_argument('--conditions',nargs='+',choices=['E0','E1','E2','E3','E4','E5','E6'],required=True)
    args=parser.parse_args()
    import json
    manifest=json.loads((args.base_run/'manifest.json').read_text(encoding='utf-8'))
    args.output_root.mkdir(parents=True,exist_ok=True)
    for condition in args.conditions:
        if condition=='E6':
            run_extension(args.base_run,args.output_root/condition)
        else:
            config=dict(manifest['configuration'])
            config['conditions']=['E1',condition] if condition!='E1' else ['E1']
            config_path=args.output_root/(condition+'.yaml')
            with config_path.open('x',encoding='utf-8') as sink:
                yaml.safe_dump(config,sink)
            run(config_path,args.output_root/condition,reuse=args.base_run)


if __name__=='__main__':
    main()
