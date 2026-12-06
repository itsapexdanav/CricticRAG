"""Actual CUDA embedding, reranker and NLI qualification on deterministic fixtures."""
from datetime import datetime, timezone
import json
from pathlib import Path
import time

import numpy as np

from critic.nli import NLIVerifier
from experiments.storage import atomic_json
from gpu.discovery import discover
from gpu.lifecycle import ModelLifecycle
from retrieval.dense_search import DenseSearch
from retrieval.reranker import CrossEncoderReranker


def main():
    hardware = discover()
    lifecycle = ModelLifecycle('cuda:0',hardware['gpus'][0]['uuid'])
    docs=[{'chunk_id':'a','text':'The company provides cloud storage services.'},
          {'chunk_id':'b','text':'The bakery sells bread and cakes.'},
          {'chunk_id':'c','text':'The company was founded in 2010.'}]
    report={'hardware':hardware,'fixture_only':True,'checks':{},'artifacts':{
        role:json.loads((Path('configs/model_artifacts')/(role+'.json')).read_text(encoding='utf-8')) for role in ['embedding','reranker','nli']}}
    with lifecycle.stage('embedding_qualification'):
        started=time.perf_counter()
        dense=DenseSearch(docs)
        report['embedding_load_seconds']=time.perf_counter()-started
        try:
            query='Which company services are offered?'
            ranked=dense.search(query,3,chunk_size=1)
            q=dense._encode([query])[0]
            reference=np.asarray(dense.vectors)@q
            expected=sorted(range(3),key=lambda i:(-float(reference[i]),docs[i]['chunk_id']))
            report['checks']['embedding_cuda_chunk_reference']=[r['chunk_id'] for r in ranked]==[docs[i]['chunk_id'] for i in expected]
            report['checks']['embedding_normalized']=bool(np.allclose(np.linalg.norm(dense.vectors,axis=1),1,atol=1e-3))
            report['embedding_ranking']=ranked
        finally:
            dense.close()
    with lifecycle.stage('reranker_qualification'):
        started=time.perf_counter()
        reranker=CrossEncoderReranker()
        report['reranker_load_seconds']=time.perf_counter()-started
        try:
            ranked=reranker.rerank('When was the company founded?',[{**d,'retrieval_score':1} for d in docs])
            report['checks']['reranker_relevant_passage_first']=ranked[0]['chunk_id']=='c'
            report['reranking']=ranked
        finally:
            reranker.close()
    with lifecycle.stage('nli_qualification'):
        started=time.perf_counter()
        nli=NLIVerifier()
        report['nli_load_seconds']=time.perf_counter()-started
        try:
            predictions=[nli.predict(text,[docs[2]]) for text in ['The company was founded in 2010.','The company operates in 15 countries.','The company was founded in 1998.']]
            report['nli_predictions']=predictions
            for expected,result in zip(['SUPPORTED','UNSUPPORTED','CONTRADICTED'],predictions):
                report['checks']['nli_'+expected]=result['verdict']==expected
        finally:
            nli.close()
    report['lifecycle']=lifecycle.events
    report['passed']=all(report['checks'].values())
    target=Path('results/qualification')/('encoders-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.json')
    atomic_json(target,report)
    print(json.dumps({'path':str(target),'passed':report['passed'],'checks':report['checks']},indent=2))
    raise SystemExit(0 if report['passed'] else 1)


if __name__=='__main__':
    main()
