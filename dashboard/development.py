"""Saved-artifact Phase 1.5 comparisons. No inference or backend clients."""
from __future__ import annotations
from collections import Counter
from copy import deepcopy
import html
import pandas as pd
import plotly.express as px
import streamlit as st
from metrics.phase15 import score,summarize,represented

def normalized_records(records,reference='current'):
    output=[]
    for record in records:
        if not record.get('claims') or not record.get('conditions'): continue
        row=deepcopy(record)
        labels=[c.get('historical_independent') if reference=='frozen' and c.get('historical_independent') else c.get('independent') for c in row['claims']]
        if not all(labels): continue
        for condition,branch in row['conditions'].items():
            present=([c['claim_id'] for c in row['claims'] if c['original_text'] in branch['answer']] if branch.get('source_span_projection')
                     else represented(row['claims'],branch['answer'],branch.get('render_spans'),baseline=condition=='E1'))
            branch['metrics']=score(row['claims'],labels,present,branch.get('qualified_claim_ids',[]))
        output.append(row)
    return output

def policy_comparison(records):
    reference=st.radio('Automated reference population',['Frozen Phase 1','Revised Phase 1.5'],horizontal=True,key='policy_reference')
    rows=normalized_records(records,'frozen' if reference.startswith('Frozen') else 'current')
    st.caption(f'{len(rows)}/{len(records)} records have branches and complete reference-state entries. INVALID remains unevaluable. These repeatedly inspected records are development data.')
    if not rows:
        st.info('Comparisons will appear after persisted correction and evaluation stages.'); return
    summary=summarize(rows)
    for dataset,group in summary['datasets'].items():
        st.subheader(dataset.upper())
        values=[]
        for condition,b in group['conditions'].items():
            values.append({'Condition':condition,'Supported retention':b['metrics']['supported_retention']['micro']['value'],
                'Residual bad / original':b['metrics']['fixed_denominator_residual_rate']['micro']['value'],
                'Removal precision (evaluable)':b['metrics']['removal_precision_evaluable']['micro']['value'],
                'Removal F1 (evaluable)':b['metrics']['removal_f1_evaluable']['micro']['value'],
                'Abstention':b['abstention']['value'],'Completeness / 4':b['completeness'],
                'Qualified claims':b['qualified'],'Unknown removed':b['unknown_removed'],**b['confusion_evaluable']})
        frame=pd.DataFrame(values)
        st.dataframe(frame,hide_index=True)
        st.plotly_chart(px.scatter(frame,x='Residual bad / original',y='Supported retention',text='Condition',
            color='Condition',hover_data=['Removal precision (evaluable)','Abstention','Qualified claims'],range_x=[0,1],range_y=[0,1]),key='tradeoff_'+dataset)
        condition=st.selectbox('Correction confusion matrix',list(group['conditions']),key='confusion_'+dataset)
        counts=group['conditions'][condition]['confusion_evaluable']
        st.plotly_chart(px.imshow([[counts.get('tn',0),counts.get('fp',0)],[counts.get('fn',0),counts.get('tp',0)]],
            x=['Present','Removed / withheld'],y=['Reference supported','Reference bad'],text_auto=True,
            color_continuous_scale='Blues'),key='matrix_'+dataset)
        with st.expander('Micro / macro, raw denominators and descriptive uncertainty'):
            st.json(group)
    st.caption('Qualified unresolved propositions still count toward residual error if the reference marks them unsupported/contradicted. Literal presence is not proof of preserved meaning. Complete-population removal metrics remain N/A where unknown removed labels exist.')

def disagreements(records):
    rows=[]
    for record in records:
        for claim in record.get('claims',[]):
            primary=(claim.get('critic') or {}).get('verdict')
            nli=(claim.get('nli') or {}).get('verdict')
            ref=(claim.get('independent') or {}).get('verdict')
            for condition,b in record.get('conditions',{}).items():
                present=(claim['original_text'] in b['answer'] if b.get('source_span_projection') else claim['claim_id'] in represented([claim],b['answer'],b.get('render_spans'),baseline=condition=='E1'))
                rows.append({'record':record['id'],'claim_id':claim['claim_id'],'claim':claim['text'],'condition':condition,
                    'primary':primary,'original_NLI':nli,'audited_NLI':((claim.get('audited_nli') or {}).get('aggregates',{}).get('relevant_any') or {}).get('verdict'),
                    'secondary':(claim.get('secondary') or {}).get('verdict'),'reference':ref,'supported_loss':ref=='SUPPORTED' and not present,
                    'disagreement':primary!=nli})
    if not rows: st.info('No evaluated claim traces saved yet.'); return
    only=st.checkbox('Show independently supported claims absent from the answer',value=True)
    st.dataframe(pd.DataFrame([r for r in rows if not only or r['supported_loss']]),hide_index=True)
    items=[(r,c) for r in records for c in r.get('claims',[])]
    selected=st.selectbox('Inspect claim evidence and probabilities',range(len(items)),format_func=lambda i:items[i][0]['id']+' · '+items[i][1]['text'])
    record,claim=items[selected]
    st.write(claim['original_text'])
    st.caption(f"Original source offsets {claim['start']}:{claim['end']} · ID {claim['claim_id']}")
    probabilities=[]
    for index,w in enumerate((claim.get('nli') or {}).get('windows',[])):
        for label in ['entailment','contradiction','neutral']:
            probabilities.append({'Input':f'Original window {index}','State':label,'Probability':w[label]})
    for unit in (claim.get('audited_nli') or {}).get('units',[]):
        for index,w in enumerate(unit.get('windows',[])):
            for label in ['entailment','contradiction','neutral']:
                probabilities.append({'Input':unit['unit_id']+f' / {index}','State':label,'Probability':w[label]})
    if probabilities:
        st.plotly_chart(px.bar(pd.DataFrame(probabilities),x='Input',y='Probability',color='State',barmode='group'))
    st.caption('Raw probabilities are uncalibrated. High contradiction probability is not evidence of factual conflict by itself.')
    st.json({'claim':claim,'evidence':(record.get('draft') or {}).get('evidence',[]),
             'policy_decisions':{k:[d for d in b.get('ledger',[]) if d['claim_id']==claim['claim_id']] for k,b in record.get('conditions',{}).items()}})

def highlight(text,spans):
    occupied={i for a,b in spans for i in range(a,b)}
    chunks=[]; start=0
    for index in range(1,len(text)+1):
        if index==len(text) or (index in occupied)!=((index-1) in occupied):
            fragment=html.escape(text[start:index])
            chunks.append('<mark>'+fragment+'</mark>' if start in occupied else fragment)
            start=index
    return '<div style="white-space:pre-wrap;line-height:1.7">'+''.join(chunks)+'</div>'

def localization(records):
    rows=[r for r in records if r['dataset']=='ragtruth' and r.get('draft')]
    if not rows:
        st.info('Original human span annotations are available for RAGTruth only.'); return
    row=st.selectbox('Original response for span inspection',rows,format_func=lambda r:r['id'])
    text=row['draft']['text']; gold=[(s['start'],s['end']) for s in row['dataset_record']['annotations']]
    st.markdown('**Original human hallucination spans**'); st.html(highlight(text,gold))
    variants=row.get('detection_variants') or {'historical_sentence':{'predicted_spans':row.get('predicted_hallucination_spans') or [],'metrics':row.get('span_metrics')}}
    selected=st.selectbox('Prediction and projection',list(variants))
    st.markdown('**Predicted original-response spans**'); st.html(highlight(text,variants[selected]['predicted_spans']))
    st.json(variants[selected]['metrics'])
    st.caption('The localizer does not receive gold spans or truth labels. Exact copied substrings validate offsets, not semantic minimality. Original labels are never transferred to corrected answers.')
