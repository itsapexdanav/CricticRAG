"""Six-page saved-result interface. No inference, downloads or model imports."""
from pathlib import Path
import sys,json,html
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'src'))
import pandas as pd
import plotly.express as px
import streamlit as st
st.set_page_config(page_title='CriticRAG',page_icon=':material/fact_check:',layout='wide')
@st.cache_data(ttl=5)
def read_file(path,stamp):return json.loads(Path(path).read_text(encoding='utf-8'))
def read(path,default=None):
    p=Path(path)
    return read_file(str(p),p.stat().st_mtime_ns) if p.exists() else default
def discover():
    entries=[]
    canonical=ROOT/'results/development/ragtruth'
    historic=ROOT/'results/development/phase17/comparison-v1'
    if (canonical/'analysis.json').exists():entries.append({'dataset':'ragtruth','population':'development','path':canonical})
    elif (historic/'analysis-v2.json').exists():entries.append({'dataset':'ragtruth','population':'development','path':historic})
    base=ROOT/'results/finalization/evaluations'
    for p in sorted(base.glob('*/*/analysis.json')):entries.append({'dataset':p.parent.parent.name,'population':p.parent.name,'path':p.parent})
    return entries
def pct(v):return 'N/A' if v is None else f'{100*v:.2f}%'
def metric(v):return v.get('value') if isinstance(v,dict) else v
def show_table(values):st.dataframe(pd.DataFrame(values),hide_index=True,width='stretch') if values else st.info('No completed results for this selection.')
def subset():
    if dataset=='ragtruth':
        task=st.selectbox('Task',['All','QA','Data2txt','Summary']);return analysis.get(task,{})
    return analysis
def comparison(group=None):
    if dataset=='ragtruth':
        group=group or analysis.get('All',{});conditions=group.get('correction',{}).get('datasets',{}).get('ragtruth',{}).get('conditions',{});out=[]
        for name,b in conditions.items():
            if name not in {'E1','E4','E8','E9','MiniCheck','E16'}:continue
            n='MiniCheck' if name=='E16' else name
            row={'method':n,**{k:b.get('confusion_evaluable',{}).get(k,0) for k in ['tp','fp','fn','tn']}}
            for key,label in [('supported_retention','retention'),('removal_precision_evaluable','precision'),('removal_recall_evaluable','recall'),('removal_f1_evaluable','F1'),('fixed_denominator_residual_rate','residual/original')]:row[label]=b.get('metrics',{}).get(key,{}).get('micro',{}).get('value')
            row['character_F1']=group.get('detection',{}).get(name,{}).get('character_f1',{}).get('micro',{}).get('value');out.append(row)
        return out
    return [{'method':n,'full_accuracy':m['micro']['accuracy_full']['value'],'full_balanced_accuracy':m['micro']['balanced_accuracy_full'],
      'answered_precision':m['micro']['answered_precision']['value'],'answered_recall':m['micro']['answered_recall']['value'],'answered_F1':m['micro']['answered_f1']['value'],
      'coverage':m['micro']['classification_coverage']['value'],'abstention':m['micro']['abstention_rate']['value'],'invalid':m['micro']['invalid_rate']['value']} for n,m in analysis.get('methods',{}).items()]
def overview():
    st.title('CriticRAG')
    st.write('Evidence-grounded atomic claim verification and information-preservation analysis.')
    st.caption(regime+' · '+dataset+' · E8 primary; E9 competing structured method')
    values=comparison();primary=next((v for v in values if v['method']=='E8'),{})
    count=len({r['id'] for r in records});cols=st.columns(3)
    cols[0].metric('Evaluated records',count)
    cols[1].metric('Removal F1 · automated reference' if dataset=='ragtruth' else 'Full-population accuracy',pct(primary.get('F1') if dataset=='ragtruth' else primary.get('full_accuracy')))
    cols[2].metric('Supported retention · automated reference' if dataset=='ragtruth' else 'Classification coverage',pct(primary.get('retention') if dataset=='ragtruth' else primary.get('coverage')))
    st.write('RAGTruth evaluates the original-response pipeline. LLM-AggreFact evaluates supplied claims directly against official benchmark labels.')
    st.info('Exploratory research. Semantic qualification remains failed and genuine human adjudication remains pending; software checks do not establish scientific validity.')
def benchmarks():
    st.title('Benchmark Results');st.caption(regime)
    group=subset();show_table(comparison(group))
    if dataset=='ragtruth':
        st.caption('Correction counts use unvalidated automated references. Detection/localization below use original human response annotations.')
        detection=group.get('detection',{});show_table([{'method':n,'response_F1':v['response']['f1']['value'],'character_precision':v['character_precision']['micro']['value'],'character_recall':v['character_recall']['micro']['value'],
         'character_F1':v['character_f1']['micro']['value'],'exact_span_recall':v['exact_span_recall']['micro']['value'],'clean_false_positives':v['clean_false_positive_responses'],'clean_responses':v['clean_responses'],
         'clean_false_positive_rate':v['clean_false_positive_responses']/v['clean_responses'] if v['clean_responses'] else None} for n,v in detection.items() if n in {'E8','E9','MiniCheck','E16'}])
        branches=group.get('correction',{}).get('datasets',{}).get('ragtruth',{}).get('conditions',{})
        if branches:
            name=st.selectbox('Confusion method',list(branches));cm=branches[name]['confusion_evaluable'];st.caption('Removal confusion: positive means a reference-bad proposition was removed/withheld.')
            st.plotly_chart(px.imshow([[cm.get('tp',0),cm.get('fn',0)],[cm.get('fp',0),cm.get('tn',0)]],x=['Removed','Retained'],y=['Reference bad','Reference supported'],text_auto=True,color_continuous_scale='Blues'),width='stretch')
    else:
        name=st.selectbox('Confusion method',list(analysis.get('methods',{}))) if analysis.get('methods') else None
        if name:
            m=analysis['methods'][name];cm=m['micro']['confusion_answered'];st.caption('Positive class: non-supported. Confusion matrix covers answered cases; unresolved/invalid predictions remain unsuccessful in full accuracy.')
            st.plotly_chart(px.imshow([[cm['tp'],cm['fn']],[cm['fp'],cm['tn']]],x=['Non-supported','Supported'],y=['Official non-supported','Official supported'],text_auto=True,color_continuous_scale='Blues'),width='stretch')
            show_table([{'constituent':k,'records':v['records'],'full_accuracy':v['accuracy_full']['value'],'full_balanced_accuracy':v['balanced_accuracy_full'],'coverage':v['classification_coverage']['value']} for k,v in m['per_constituent'].items()])
def methodology():
    st.title('Methodology Comparison');st.caption(regime+' · comparisons share the selected population')
    data=comparison(subset());show_table(data)
    if data:
        frame=pd.DataFrame(data)
        if dataset=='ragtruth':st.plotly_chart(px.scatter(frame,x='residual/original',y='retention',text='method',labels={'residual/original':'Residual / original evaluable claims','retention':'Supported retention'}),width='stretch')
        else:st.plotly_chart(px.bar(frame,x='method',y=['full_accuracy','full_balanced_accuracy','coverage'],barmode='group'),width='stretch')
    st.caption('E4 is a historical development baseline only. MiniCheck denotes the pinned T5 specialist; legacy DeBERTa results remain in the research archive.')
def highlight(text,spans,color):
    ranges=sorted(set((max(0,a),min(len(text),b)) for a,b in spans if a<b));merged=[]
    for a,b in ranges:
        if merged and a<=merged[-1][1]:merged[-1][1]=max(merged[-1][1],b)
        else:merged.append([a,b])
    pieces=[];cursor=0
    for a,b in merged:pieces.extend([html.escape(text[cursor:a]),f'<mark style="background:{color}">'+html.escape(text[a:b])+'</mark>']);cursor=b
    pieces.append(html.escape(text[cursor:]));return '<div style="white-space:pre-wrap;line-height:1.6">'+''.join(pieces)+'</div>'
def inspect():
    st.title('Response and Claim Analysis')
    search=st.text_input('Search record ID or text')
    choices=list(dict.fromkeys(r['id'] for r in records if not search or search.casefold() in (r['id']+' '+r.get('original_response',r.get('claim',''))).casefold()))
    if not choices:st.info('No matching record.');return
    key=st.selectbox('Record',choices);r=next(r for r in records if r['id']==key)
    if dataset=='ragtruth':
        methods=[n for n in r.get('conditions',{}) if n in {'E1','E4','E8','E9','MiniCheck','E16'}];name=st.selectbox('Method',methods,index=methods.index('E8') if 'E8' in methods else 0,format_func=lambda n:'MiniCheck' if n=='E16' else n)
        cols=st.columns(2);cols[0].subheader('Original response');cols[0].text(r['original_response']);cols[1].subheader('Actual output');cols[1].text(r['conditions'][name]['answer'])
        gold=r.get('dataset_record',{}).get('annotations',[])
        with st.expander('Original human annotation highlights'):
            st.markdown(highlight(r['original_response'],[(g['start'],g['end']) for g in gold],'#ffd7df'),unsafe_allow_html=True);st.json(gold)
        with st.expander('Model localization highlights'):
            spans=r.get('predicted_spans',{}).get(name,[]);st.markdown(highlight(r['original_response'],spans,'#fff0b3'),unsafe_allow_html=True)
        with st.expander('Atomic propositions and actions'):st.json({'claims':r['claims'],'ledger':r['conditions'][name].get('ledger',[])})
        with st.expander('Automated reference — unvalidated'):st.json(r.get('development_reference',[]))
    else:
        name=st.selectbox('Method',list(dict.fromkeys(x['method'] for x in records if x['id']==key)));r=next(x for x in records if x['id']==key and x['method']==name)
        st.write(r['claim']);st.write('Model state: '+r['verdict']+' · official label: '+('supported' if r['official_support_label'] else 'non-supported'))
        with st.expander('Raw model evidence comparison'):st.json(r.get('raw_prediction'))
    with st.expander('Complete original source evidence'):st.json(r.get('evidence',r.get('draft',{}).get('evidence',[])))
def performance():
    st.title('GPU Performance')
    if cost:
        st.caption(cost.get('scope',cost.get('interpretation','Saved runtime evidence')))
        stages=cost.get('llm_stages',cost.get('stages',{}))
        if isinstance(stages,dict):show_table([{'stage':n,**{k:v for k,v in values.items() if isinstance(v,(int,float,str,bool))}} for n,values in stages.items()])
        if 'MiniCheck' in cost:st.json(cost['MiniCheck'])
        telemetry=cost.get('stages')
        if isinstance(telemetry,list):
            show_table([{'stage':v['stage'],'wall_seconds_including_lifecycle':v['seconds'],'peak_device_GiB':v['peak_device_used_bytes']/2**30,'peak_GPU_utilization_percent':v['peak_gpu_utilization_percent']} for v in telemetry])
            st.caption('Call/forward throughput excludes loading. Stage wall time includes lifecycle overhead; sampled memory is device-wide.')
        peak=cost.get('peak_sampled_device_bytes',cost.get('sampled_peak_device_bytes'))
        if peak:st.metric('Peak sampled device memory',f'{peak/2**30:.3f} GiB')
    else:st.info('No dataset-specific saved GPU cost available. Historical diagnostic costs are in the archive.')
def research():
    st.title('Research Summary')
    st.write('Original response → atomic claims with exact anchors → evidence-grounded verification → frozen correction → separate evaluation.')
    st.write('E8 is the primary ordinary verifier. E9 tests structured alignment. MiniCheck is an adapted binary grounding baseline. Detection, correction, source fidelity and evaluation authority remain separate.')
    st.write('Failed semantic qualification, pending human adjudication, extraction omissions, coarse localization, annotation disagreements, unknown training contamination and single-device sampling limit the conclusions.')
    st.caption('Rejected development interventions improved isolated metrics without a sufficient preservation–mitigation benefit. Full historical evidence is preserved separately.')
    values=comparison();st.download_button('Download comparison CSV',pd.DataFrame(values).to_csv(index=False),'comparison.csv','text/csv');st.download_button('Download analysis JSON',json.dumps(analysis,indent=2),'analysis.json','application/json')
    papers=sorted((ROOT/'docs').glob('*.pdf'))
    if papers:st.download_button('Download methodology and metrics PDF',papers[0].read_bytes(),papers[0].name,'application/pdf')
entries=discover()
with st.sidebar:
    st.header('CriticRAG')
    dataset=st.selectbox('Dataset',['ragtruth','llm-aggrefact'],format_func=lambda d:'RAGTruth' if d=='ragtruth' else 'LLM-AggreFact')
    available=[e for e in entries if e['dataset']==dataset]
    populations=list(dict.fromkeys(e['population'] for e in available))
    population=st.selectbox('Evaluation population',populations) if populations else None
if population is None:
    st.title('CriticRAG');st.info('No completed saved evaluation for this dataset yet. Ordinary navigation never runs inference.');st.stop()
entry=next(e for e in available if e['population']==population);path=entry['path']
analysis=read(path/('analysis-v2.json' if (path/'analysis-v2.json').exists() else 'analysis.json'),{})
records=read(path/'result.json',[]);cost=read(path/'cost.json',{})
regime='Historical development (inspected)' if population=='development' and dataset=='ragtruth' else 'Exploratory held-out evaluation' if population in {'final','test'} else 'Exploratory adapter development' if population=='development' else 'Exploratory pilot'
navigation=st.navigation([st.Page(overview,title='Overview',icon=':material/home:'),st.Page(benchmarks,title='Benchmark Results',icon=':material/analytics:'),
 st.Page(methodology,title='Methodology Comparison',icon=':material/compare_arrows:'),st.Page(inspect,title='Response and Claim Analysis',icon=':material/search:'),
 st.Page(performance,title='GPU Performance',icon=':material/memory:'),st.Page(research,title='Research Summary',icon=':material/article:')])
navigation.run()
