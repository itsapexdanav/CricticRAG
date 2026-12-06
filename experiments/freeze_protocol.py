"""Freeze a reviewed final configuration only after an actual approved pilot exists."""
import argparse
import json
from pathlib import Path

import yaml

from experiments.storage import atomic_json
from pipeline.schemas import content_hash


def freeze(pilot_run: Path, configuration: Path, output: Path):
    pilot=json.loads((pilot_run/'manifest.json').read_text(encoding='utf-8'))
    results=json.loads((pilot_run/'result.json').read_text(encoding='utf-8'))
    if pilot['phase']!='pilot' or len(results)!=50:
        raise ValueError('An actual 50-record pilot is required before freezing final protocol')
    config=yaml.safe_load(configuration.read_text(encoding='utf-8'))
    if config['phase']!='final':
        raise ValueError('Expected reviewed final configuration')
    config={k:v for k,v in config.items() if k!='frozen_protocol'}
    if output.exists():
        raise FileExistsError('Frozen protocol already exists')
    atomic_json(output,{'schema_version':'2.0','config_hash':content_hash(config),'configuration':config,
                        'models_hash':pilot['models_hash'],'source_hashes':pilot['source_hashes'],
                        'dataset_manifest_checksum':pilot['dataset_manifest']['checksum'],
                        'pilot_manifest_hash':content_hash(pilot),
                        'note':'Freezing does not authorize final execution; phase approval remains a separate gate'})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot-run',type=Path,required=True)
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    freeze(args.pilot_run,args.config,args.output)
