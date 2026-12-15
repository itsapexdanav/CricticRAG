"""Persistent submission task status and exact recovery commands."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from finalization.data import ROOT,read
from experiments.storage import atomic_json
if (ROOT/'closeout.json').exists() and read(ROOT/'closeout.json').get('status')=='completed exploratory finalization':
    print('Final closeout exists; preserve completed status. See results/finalization/closeout.json')
    raise SystemExit(0)
state={'objective':'Bounded final evaluation and simple methodology/metrics PDF plus clean submission ZIP',
 'authorization':'Exploratory pilot/heldout RAGTruth and official LLM-AggreFact allowed by latest user request; no laboratory deployment',
 'selection':'E8 unchanged; E9 competing; pinned T5 MiniCheck baseline; optional improvement declined',
 'sample_sizes':{'ragtruth_development_reused':20,'ragtruth_pilot':15,'ragtruth_heldout':100,'aggrefact_development':50,'aggrefact_test':300},
 'checkpoint':read('submission_history/checkpoint.json') if Path('submission_history/checkpoint.json').exists() else {'status':'pending verification'},
 'protocol':'results/finalization/protocol.json','access':read(ROOT/'aggrefact-access.json'),
 'execution':read(ROOT/'execution-progress.json') if (ROOT/'execution-progress.json').exists() else {},
 'runs':{str(p.parent.relative_to(ROOT)):read(p) for p in (ROOT/'runs').glob('*/*/progress.json')},
 'completed':['Principal development metrics independently reconstructed','Full46773file recovery checkpoint verified','Methodology/populations frozen before new outcome inspection','Official gated AggreFact access verified and data pinned','9adapter/metric tests passed','Six-page dashboard implemented','Clean export dependency closure implemented; preliminary export created'],
 'pending':['Complete checkpointed GPU evaluations','Aggregate genuine outputs and group uncertainty','Publication figures/tables','Simple methodology-and-metrics PDF and editable source','Clean export refresh and historical archive','Essential tests, all6dashboardpages/datasetfilters, actual completed-run resume','Safe regenerable-cache cleanup and final ZIP/checklist'],
 'resume_commands':['Inspect current Python execution before launching another orchestrator','.venv\\Scripts\\python.exe -X utf8 -u finalization/execute.py','Checkpointed postprocessing: .venv\\Scripts\\python.exe -X utf8 -u finalization/after.py','After successful validation: inspect PDF; safe-cache cleanup; closeout; refresh export; historical and submission ZIPs'],
 'important_constraints':['Do not edit finalization/data.py,runtime.py,runner.py or frozen shared model code during active runs: manifests hash them','Do not repeat successful stages; per-claim SQLite checkpoints/raw events are authoritative','Keep original working research paths; simplify separate submission/CriticRAG export','User asked a SIMPLE PDF focused mainly on methodology and metrics; no author/affiliation requests needed','HF token is configured locally; never expose it','Raw model cache9.5GB and env6.75GB preserved; backup16.6GB is outside clean project']}
state['completed_populations']=[str(p.parent.relative_to(ROOT/'runs')) for p in (ROOT/'runs').glob('*/*/result-inference-only.json')]
state['postprocessing']=read(ROOT/'postprocessing.json') if (ROOT/'postprocessing.json').exists() else {'status':'waiting for all four inference populations'}
state['work_ready_for_finalization']=['finalization/after.py','finalization/closeout.py','finalization/cleanup.ps1','finalization/package.py']
atomic_json(ROOT/'progress.json',state);print(state['execution'].get('next_step','pending'))
