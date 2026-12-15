"""Saved-only Phase1.7 observatory; imports no model or inference module."""
from pathlib import Path
from collections import Counter
import json
import pandas as pd
import streamlit as st
BASE=Path('results/development/phase17')
SECTIONS=['Failure attribution','False positives and negatives','Summarization traces','Human annotation progress','Reference disagreement','Task verification','Selective correction','Preservation and mitigation','Localization spans','Fresh qualification','Condition comparison','GPU and reproducibility','Readiness blockers']
def read(path,default=None):
    path=Path(path)
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default
def render(records=None,path=None,manifest=None):
    rows=read(BASE/'comparison-v1/result.json',[])
    if not rows:
        st.info('Phase1.7 comparison is pending. Saved checkpoints remain available; dashboard navigation never runs inference.');return
    st.warning('Development diagnostics. Normalized-claim references are automated. Genuine human validation and critical semantic qualification remain unresolved.')
    section=st.selectbox('Phase 1.7 analysis',SECTIONS)
    task=st.selectbox('Phase 1.7 task',['All','QA','Data2txt','Summary'])
    selected=[r for r in rows if task=='All' or r['task_type']==task]
    analysis=read(BASE/'comparison-v1/analysis-v2.json',{}).get(task,{})
    ledger=[x for x in read(BASE/'audit-v2/failure-ledger.json',[]) if x['record_id'] in {r['id'] for r in selected}]
    diagnoses=[x for x in read(BASE/'audit-v2/provisional-diagnoses.json',[]) if x['record_id'] in {r['id'] for r in selected}]
    if section=='Failure attribution':
        st.caption('Agent-authored provisional diagnoses; counts can overlap. Structural findings and semantic suspicions are separate.')
        counts=Counter(c for d in diagnoses for c in d['causes'])
        st.dataframe([{'provisional_cause':k,'claims':v} for k,v in counts.items()],hide_index=True)
        st.dataframe([{'record':x['record_id'],'claim':x['claim_id'],'structural':x['verified_structural_findings'],'review_features':x['semantic_review_features']} for x in ledger],hide_index=True)
    elif section=='False positives and negatives':
        st.caption('FP/FN are relative to the unvalidated Phase1.6 Gemma3 reference.')
        policy=st.selectbox('Disputed policy',['E8','E9'])
        st.dataframe([{'record':x['record_id'],'claim':x['claim_id'],'proposition':x['proposition'],'reasons':x['priority_reasons']} for x in ledger if any(v.startswith(policy+'_reference_') for v in x['priority_reasons'])],hide_index=True)
    elif section=='Summarization traces':
        traces=[x for x in read(BASE/'audit-v2/human-span-traces.json',[]) if x['task_type']=='Summary']
        st.caption('16 implicit_true conversion characters and91 burglary-description characters require annotation/source adjudication. Zero recall alone does not prove omitted extraction.')
        for t in traces:
            with st.expander(t['record_id']+' — '+t['human_annotation']['text']):st.json(t)
    elif section=='Human annotation progress':
        st.json(read(BASE/'human-import-status.json',{'genuine_annotations':0,'adjudicated':0,'agreement':None,'status':'No actual submissions imported'}))
        st.json(read(BASE/'human-v1/status.json',{}))
        st.json(read(BASE/'answer-human-v1/status.json',{}))
        st.info('Agreement and adjudication: N/A until genuine completed forms are imported. ADMIN mappings are coordinator-only.')
    elif section=='Reference disagreement':
        st.json(read(BASE/'human-import-status.json',{}).get('claims',{'genuine_human_comparison':'pending'}))
        sensitivity=read(BASE/'comparison-v1/reference-sensitivity.json',{})
        st.json(sensitivity.get('actual_references',{}))
        st.caption('Single-label influence is a hypothetical sensitivity diagnostic, never revised human truth.')
        st.json(sensitivity.get('human_reference',{}))
    elif section in {'Task verification','Condition comparison','Preservation and mitigation','Selective correction'}:
        branches=analysis.get('correction',{}).get('datasets',{}).get('ragtruth',{}).get('conditions',{})
        data=[]
        for name,b in branches.items():
            row={'policy':name,'coverage':str(b['branch_coverage']),**b['confusion_evaluable']}
            for key in ['supported_retention','supported_loss','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate']:
                row[key]=b['metrics'][key]['micro']['value']
            row['review_required']=analysis.get('review',{}).get(name,{}).get('review_required',0);data.append(row)
        st.dataframe(data,hide_index=True)
        if section=='Preservation and mitigation' and data:
            import plotly.express as px
            eligible=pd.DataFrame([d for d in data if branches[d['policy']]['branch_coverage']['available']==len(selected)])
            st.plotly_chart(px.scatter(eligible,x='fixed_denominator_residual_rate',y='supported_retention',text='policy'),width='stretch')
        if section=='Selective correction':st.json(analysis.get('review',{}))
        st.caption('Completeness, factual consistency and information preservation require independent answer review; the unreliable automated utility rubric is not a success criterion.')
    elif section=='Fresh qualification':st.json(read(BASE/'qualification-summary.json',{'status':'pending'}))
    elif section=='GPU and reproducibility':
        st.json(read(BASE/'cost.json',{'status':'pending'}))
        st.json(read(BASE/'validation/validation.json',{'status':'pending'}))
    elif section=='Readiness blockers':st.json(read(BASE/'decision.json',{'scientific_readiness':False,'pilot_started':False,'final_started':False,'human_review':'pending','critical_qualification':'unresolved'}))
    elif section=='Localization spans':st.json(analysis.get('detection',{}))
    st.divider();st.subheader('Inspect original evidence and actual outputs')
    record=st.selectbox('Phase 1.7 response',[r['id'] for r in selected])
    r=next(r for r in selected if r['id']==record)
    with st.expander('Original task, response and full source'):
        st.text(r['question']);st.text(r['original_response']);st.json(r['evidence'])
    with st.expander('Original human response annotations — evaluation only'):
        st.json(r['dataset_record']['annotations']);st.caption('These spans do not label normalized propositions or corrected text.')
    with st.expander('Propositions, source anchors and competing automated judgments'):
        st.json([x for x in ledger if x['record_id']==record])
    policy=st.selectbox('Phase 1.7 output policy',list(r['conditions']))
    st.text(r['conditions'][policy]['answer'])
    with st.expander('Correction actions and source-survival provenance'):st.json(r['conditions'][policy])
    with st.expander('Model localization on original response'):
        st.json({n:[{'start':a,'end':b,'quote':r['original_response'][a:b]} for a,b in spans] for n,spans in r['predicted_spans'].items()})
