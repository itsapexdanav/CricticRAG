"""Phase 1.6 saved-artifact research views; no inference dependencies."""
from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from dashboard.development import highlight

def read(path,default=None):
    return json.loads(Path(path).read_text(encoding='utf-8')) if Path(path).is_file() else default

def render(records,path,manifest):
    if manifest.get('phase')!='phase16-development':
        st.info('Select a saved Phase 1.6 run for RAGTruth-only task comparisons. Historical FiQA remains in the saved-run selector.');return
    st.caption('Human spans describe original responses. Claim references and answer rubrics are automated; real human review is pending.')
    task=st.selectbox('RAGTruth task category',['All']+sorted({r.get('task_type','unknown') for r in records}),key='phase16_task')
    rows=[r for r in records if task=='All' or r.get('task_type')==task]
    analysis=read(Path(path)/'analysis.json',{});group=analysis.get(task,{})
    with st.container(horizontal=True):
        st.metric('Development responses',len(rows),border=True)
        st.metric('Source groups',len({r['source_id'] for r in rows}),border=True)
        st.metric('Actual human claim reviews',0,border=True)
    st.warning('Research readiness: pending human adjudication and critical verifier qualification. Pilot/final execution has not started.')
    if group:
        table=[]
        for name,b in group['correction']['datasets']['ragtruth']['conditions'].items():
            table.append({'Policy':name,'Supported retention':b['metrics']['supported_retention']['micro']['value'],
               'Residual / original':b['metrics']['fixed_denominator_residual_rate']['micro']['value'],
               'Removal precision':b['metrics']['removal_precision_evaluable']['micro']['value'],
               'Removal recall':b['metrics']['removal_recall_evaluable']['micro']['value'],
               'Removal F1':b['metrics']['removal_f1_evaluable']['micro']['value'],'Completeness /4':b['completeness'],
               'Abstention':b['abstention']['value'],'Available branches':b['branch_coverage']['available'],**b['confusion_evaluable']})
        frame=pd.DataFrame(table);st.dataframe(frame,hide_index=True)
        comparable=frame[frame['Available branches']==len(rows)]
        st.plotly_chart(px.scatter(comparable,x='Residual / original',y='Supported retention',text='Policy',color='Policy',hover_data=['Removal precision','Completeness /4','Available branches']))
        st.caption('The plot includes only policies covering this entire selected population. Historical E5 subset results remain in the table with explicit coverage.')
        st.subheader('Original-response detection — original human spans')
        st.dataframe(pd.json_normalize([{'Policy':name,**v} for name,v in group['detection'].items()]),hide_index=True)
        with st.expander('Raw counts, micro/macro, coverage and source-group uncertainty'):st.json(group)
    if rows and rows[0].get('original_response'):
        chosen=st.selectbox('Inspect original task, evidence and correction',rows,format_func=lambda r:r['id'],key='phase16_response')
        st.write(chosen['original_prompt'])
        with st.expander('Complete original source evidence'):st.json(chosen['evidence'])
        policies=list(chosen.get('predicted_spans',{}))
        policy=st.selectbox('Predicted localization policy',policies,key='phase16_span_policy') if policies else None
        gold=[(s['start'],s['end']) for s in chosen.get('dataset_record',{}).get('annotations',[])]
        st.markdown('**Original human annotation spans**');st.html(highlight(chosen['original_response'],gold))
        if policy:
            st.markdown('**Model-predicted spans on original response**');st.html(highlight(chosen['original_response'],chosen['predicted_spans'][policy]))
        condition=st.selectbox('Corrected answer policy',list(chosen.get('conditions',{})),key='phase16_answer_policy')
        branch=chosen['conditions'][condition];st.write(branch['answer'])
        with st.expander('Decision ledger and exact source preservation'):st.json(branch)
        with st.expander('Atomic claims, offsets, evidence and evaluator disagreement'):st.json({'claims':chosen['claims'],'judgments':chosen.get('policy_judgments',{})})
    with st.expander('Model capability results and failed cases'):st.json(read('results/development/phase16/capability-summary-v2.json',{'status':'benchmark still running'}))
    with st.expander('GPU cost and recorded stages'):st.json(read(Path(path)/'cost.json',{'status':'not yet aggregated'}))
    with st.expander('Human annotation status'):st.json(read('results/development/phase16/human-review-v1/status.json',{}))
    st.caption('E5 is historical on five records only. Source-group reservations are not pilot/final execution. All navigation reads saved files.')
