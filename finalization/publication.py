"""Simple methodology/metrics manuscript and figures from genuine saved outputs."""
from pathlib import Path
import json,os,textwrap,re
os.environ.setdefault('MPLCONFIGDIR',str(Path('.cache/matplotlib').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd
from .data import ROOT,read,sha
from experiments.storage import atomic_json
FIG=ROOT/'figures'
COLORS={'E1':'#8a8f98','E4':'#9d6d9c','E8':'#21618c','E9':'#d68910','MiniCheck':'#148f77'}
def percent(x):return 'N/A' if x is None else f'{100*x:.2f}%'
def interval(x):return 'N/A' if not x else percent(x[0])+' to '+percent(x[1])
def export_figure(fig,name):
    FIG.mkdir(parents=True,exist_ok=True)
    for suffix in ['png','svg','pdf']:fig.savefig(FIG/(name+'.'+suffix),dpi=300,bbox_inches='tight')
    plt.close(fig)
def diagram(name,title,nodes,edges):
    fig,ax=plt.subplots(figsize=(10,4.4));ax.set(xlim=(0,10),ylim=(0,4.4));ax.axis('off');ax.set_title(title,fontweight='bold',pad=15)
    for key,(x,y,label) in nodes.items():
        ax.add_patch(FancyBboxPatch((x,y),1.8,.78,boxstyle='round,pad=.08',facecolor='#edf4f8',edgecolor='#21618c'))
        ax.text(x+.9,y+.39,label,ha='center',va='center',fontsize=9)
    for a,b in edges:
        x,y,_=nodes[a];u,v,_=nodes[b]
        end,start=((u+.9,v+.78),(x+.9,y)) if v<y else ((u,v+.39),(x+1.8,y+.39))
        ax.annotate('',xy=end,xytext=start,arrowprops={'arrowstyle':'->','color':'#52616b','linewidth':1.3})
    export_figure(fig,name)
def collect():
    evaluations=[]
    for p in sorted((ROOT/'evaluations').glob('*/*/analysis.json')):
        evaluations.append({'dataset':p.parent.parent.name,'population':p.parent.name,'path':p.parent,'analysis':read(p),'cost':read(p.parent/'cost.json')})
    if not any(e['dataset']=='ragtruth' and e['population']=='final' for e in evaluations) or not any(e['dataset']=='llm-aggrefact' and e['population']=='test' for e in evaluations):
        raise ValueError('Final manuscript waits for both frozen held-out evaluations; do not present planned results as completed')
    return sorted(evaluations,key=lambda e:(0 if e['dataset']=='ragtruth' else 1,{'development':0,'pilot':1,'final':2,'test':3}[e['population']]))
def create():
    evaluations=collect();ragrows=[];aggrows=[]
    for e in evaluations:
        if e['dataset']=='ragtruth':
            for task,g in e['analysis'].items():
                if not g.get('correction'):continue
                for method,b in g['correction']['datasets']['ragtruth']['conditions'].items():
                    row={'population':e['population'],'task':task,'records':g['records'],'claims':g['claims'],'method':method,**{k:b['confusion_evaluable'].get(k,0) for k in ['tp','fp','fn','tn']}}
                    for key in ['supported_retention','supported_loss','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','baseline_unsupported_rate','final_unsupported_rate','fixed_denominator_residual_rate','evaluation_coverage']:
                        row[key]=b['metrics'][key]['micro']['value'];row[key+'_numerator']=b['metrics'][key]['micro']['numerator'];row[key+'_denominator']=b['metrics'][key]['micro']['denominator']
                    d=g.get('detection',{}).get(method,{})
                    for key in ['character_precision','character_recall','character_f1','exact_span_f1']:
                        v=d.get(key,{}).get('micro',{});row[key]=v.get('value');row[key+'_numerator']=v.get('numerator');row[key+'_denominator']=v.get('denominator')
                    for key in ['precision','recall','f1']:
                        v=d.get('response',{}).get(key,{});row['human_response_'+key]=v.get('value');row['human_response_'+key+'_numerator']=v.get('numerator');row['human_response_'+key+'_denominator']=v.get('denominator')
                    row['human_IoU_0.5_f1']=d.get('overlap_0.5',{}).get('f1',{}).get('value');row['clean_false_positive_rate']=d.get('clean_false_positive_rate',{}).get('value')
                    row['abstention']=b['abstention']['value'];ragrows.append(row)
        else:
            for method,m in e['analysis']['methods'].items():
                row={'population':e['population'],'method':method,'records':m['micro']['records'],**m['micro']['confusion_answered']}
                for key in ['accuracy_full','answered_precision','answered_recall','answered_f1','answered_specificity','classification_coverage','abstention_rate','invalid_rate']:row[key]=m['micro'][key]['value']
                row['balanced_accuracy_full']=m['micro']['balanced_accuracy_full'];row['macro_balanced_accuracy']=m['macro']['balanced_accuracy_full']['value'];aggrows.append(row)
    FIG.mkdir(parents=True,exist_ok=True);pd.DataFrame(ragrows).to_csv(ROOT/'ragtruth-results.csv',index=False);pd.DataFrame(aggrows).to_csv(ROOT/'aggrefact-results.csv',index=False)
    atomic_json(ROOT/'paper-tables.json',{'ragtruth':ragrows,'llm_aggrefact':aggrows,'authority':'Human original-response localization; automated diagnostic correction; official AggreFact support labels. Populations never pooled.'})
    diagram('architecture','CriticRAG: frozen verification and correction',{
      'a':(.2,2.7,'Original response\n+ full evidence'),'b':(2.7,2.7,'Atomic extraction\n+ source anchors'),'c':(5.2,2.7,'E8 ordinary verifier\nE9 structured control'),'d':(7.7,2.7,'Frozen correction\nactual output'),
      'e':(.2,.65,'Reference labels\nevaluation only'),'f':(5.2,.65,'Detection / localization\npreservation / residual')},[('a','b'),('b','c'),('c','d'),('e','f'),('d','f')])
    diagram('dataset-workflow','Complementary evaluation workflows',{
      'a':(.2,2.7,'RAGTruth\noriginal responses'),'b':(2.7,2.7,'Extraction + verifier\n+ correction'),'c':(7.7,2.7,'Pipeline metrics\nseparate authorities'),
      'd':(.2,.65,'LLM-AggreFact\ndocument + claim'),'e':(2.7,.65,'Same frozen verifier\nno extraction'),'f':(7.7,.65,'Official label metrics\ncoverage explicit')},[('a','b'),('b','c'),('d','e'),('e','f')])
    frame=pd.DataFrame(ragrows);aframe=pd.DataFrame(aggrows)
    final=frame[(frame['population']=='final')&(frame['task']=='All')];test=aframe[aframe['population']=='test']
    fig,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for ax,values,keys,title in [(axs[0],final,['removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable'],'RAGTruth held-out: automated-reference correction'),(axs[1],test,['answered_precision','answered_recall','answered_f1'],'AggreFact held-out: answered-case verification')]:
        values=values[values['method'].isin(['E8','E9','MiniCheck'])];x=np.arange(len(values))
        for i,(key,label) in enumerate(zip(keys,['Precision','Recall','F1'])):ax.bar(x+(i-1)*.24,values[key],width=.24,label=label)
        ax.set(xticks=x,xticklabels=values['method'],ylim=(0,1.05),title=title,ylabel='Fraction');ax.legend(fontsize=8)
    export_figure(fig,'precision-recall-f1')
    for key,name,label in [('supported_retention','retention','Supported retention (automated reference)'),('fixed_denominator_residual_rate','residual','Residual bad / original evaluable claims')]:
        fig,ax=plt.subplots(figsize=(7,4),layout='constrained');values=frame[(frame['task']=='All')&frame['method'].isin(['E8','E9','MiniCheck'])];pops=list(dict.fromkeys(values['population']));x=np.arange(len(pops))
        for i,method in enumerate(['E8','E9','MiniCheck']):
            v=[values[(values['population']==p)&(values['method']==method)].iloc[0][key] for p in pops];ax.bar(x+(i-1)*.24,v,width=.24,color=COLORS[method],label=method)
        ax.set(xticks=x,xticklabels=pops,ylabel=label,title='RAGTruth: separately evaluated populations');ax.legend();export_figure(fig,name)
    fig,axs=plt.subplots(1,3,figsize=(10,3.5),layout='constrained')
    for ax,(_,r) in zip(axs,test.iterrows()):
        image=ax.imshow([[r['tp'],r['fn']],[r['fp'],r['tn']]],cmap='Blues');ax.set(xticks=[0,1],xticklabels=['Non-supported','Supported'],yticks=[0,1],yticklabels=['Non-supported','Supported'],title=r['method'],xlabel='Predicted',ylabel='Official label')
        for y in range(2):
            for x in range(2):ax.text(x,y,str(int([[r['tp'],r['fn']],[r['fp'],r['tn']]][y][x])),ha='center',va='center')
    fig.suptitle('AggreFact test: answered-case confusion; unresolved rates in tables');export_figure(fig,'confusion-matrices')
    fig,ax=plt.subplots(figsize=(8,4),layout='constrained');tasks=['QA','Data2txt','Summary'];x=np.arange(3)
    for i,method in enumerate(['E8','E9','MiniCheck']):
        v=[frame[(frame['population']=='final')&(frame['task']==t)&(frame['method']==method)].iloc[0]['character_f1'] for t in tasks];ax.bar(x+(i-1)*.24,v,width=.24,color=COLORS[method],label=method)
    ax.set(xticks=x,xticklabels=tasks,ylabel='Character F1 (original human spans)',title='RAGTruth held-out task performance',ylim=(0,1.05));ax.legend();export_figure(fig,'ragtruth-tasks')
    agg=next(e for e in evaluations if e['dataset']=='llm-aggrefact' and e['population']=='test')['analysis'];constituents=sorted(agg['methods']['E8']['per_constituent']);fig,ax=plt.subplots(figsize=(10,4.5),layout='constrained');x=np.arange(len(constituents))
    for i,method in enumerate(['E8','E9','MiniCheck']):ax.bar(x+(i-1)*.24,[agg['methods'][method]['per_constituent'][d]['balanced_accuracy_full'] for d in constituents],width=.24,label=method,color=COLORS[method])
    ax.set(xticks=x,xticklabels=constituents,ylim=(0,1.05),ylabel='Full balanced accuracy',title='Balanced sampled AggreFact test; RAGTruth excluded');ax.tick_params(axis='x',rotation=35);ax.legend();export_figure(fig,'aggrefact-constituents')
    costs=[e for e in evaluations if e['population'] in {'final','test'}];fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    for e in costs:
        c=e['cost'];names=['E8','E9','MiniCheck'];seconds=[c['llm_stages'].get(n,{}).get('call_seconds',c['MiniCheck']['seconds'] if n=='MiniCheck' else 0) for n in names]
        axs[0].plot(names,seconds,marker='o',label=e['dataset']);axs[1].bar(e['dataset'],c['peak_sampled_device_bytes']/2**30)
    axs[0].set(ylabel='Recorded call/forward seconds',title='Held-out processing cost');axs[0].legend();axs[1].set(ylabel='Peak sampled device GiB',title='Device-wide memory (not exclusive)');export_figure(fig,'gpu-cost')
    source=manuscript(evaluations,ragrows,aggrows);Path('docs/FINAL_METHOD_AND_METRICS.md').write_text(source,encoding='utf-8')
    Path('docs/FINAL_PAPER.tex').write_text(latex_source(source),encoding='utf-8');render_pdf(source,Path('docs/FINAL_METHOD_AND_METRICS.pdf'))
    atomic_json(ROOT/'paper-provenance.json',{'source_sha256':sha('docs/FINAL_METHOD_AND_METRICS.md'),'pdf_sha256':sha('docs/FINAL_METHOD_AND_METRICS.pdf'),'table_sha256':sha(ROOT/'paper-tables.json'),
      'sources':[{'path':str(e['path']/'analysis.json'),'sha256':sha(e['path']/'analysis.json')} for e in evaluations],'rendering':'Matplotlib PDF backend; simple readable methodology/metrics report, not a claimed camera-ready IEEE compilation','author_details':'omitted per user request for a simple PDF'})
    print('Created genuine-result figures, CSV/JSON tables, simple PDF and editable manuscript source')
def manuscript(evaluations,ragrows,aggrows):
    p=read(ROOT/'protocol.json');rfinal=[r for r in ragrows if r['population']=='final' and r['task']=='All'];atest=[r for r in aggrows if r['population']=='test']
    totalcalls=sum(e['cost']['model_calls'] for e in evaluations);full=sum(e['cost']['full_gpu_model_calls'] for e in evaluations)
    lines=['# CriticRAG: Evidence-Grounded Atomic Claim Verification for Information-Preserving Hallucination Mitigation',
    '## Abstract',
    'This exploratory study examines whether atomic verification can reduce unsupported response content while preserving supported information. The frozen E8 ordinary Qwen3 verifier is compared with E9 structured verification and a pinned MiniCheck T5 grounding baseline. RAGTruth evaluates original-response detection, localization and correction; LLM-AggreFact evaluates supplied claims directly against official support labels. The design separates original-human annotation metrics from unvalidated automated-reference correction estimates. All results come from saved transactional checkpoints. Failed semantic qualification and pending genuine human adjudication limit the conclusions.',
    'Keywords: hallucination mitigation; atomic verification; information preservation; factual grounding; selective prediction.',
    '## 1. Research problem and related work',
    'Removing every uncertain assertion can reduce unsupported content while also deleting useful supported information. Conversely, retaining everything preserves information but provides no mitigation. The evaluation therefore reports preservation and residual error together. FActScore [1] motivates atomic factual analysis, while RARR [2] studies evidence-based revision with preservation. RAGTruth [3] supports word-level response evaluation. MiniCheck [4] provides a specialized grounding comparison. This work does not claim novelty from combining existing components or superiority over published methods from adapted, sampled experiments.',
    '## 2. Frozen methodology',
    'RAGTruth original response and complete original source -> qualifier-preserving atomic extraction -> exact original source anchors -> frozen E8/E9 verification -> correction ledger -> actual final answer representation -> separate evaluation. No new answer is generated and no external retrieval is used. Human hallucination annotations and reference labels are never sent to extraction, verification or correction.',
    'The existing Phi3.5 extractor uses its unchanged audited atomic contract. Schema/qualifier failure produces a disclosed exact source-sentence fallback, rather than deleting the record or inventing repaired claims. Fallback sentences are not claimed to be atomic. Every compared method shares the same extracted population for each response. Exact offsets prove literal source association, not semantic fidelity.',
    'E8 uses ordinary Qwen3-4B-Instruct-2507 Q4_K_M verification. E9 uses the same model with structured component alignment. Each proposition receives SUPPORTED, UNSUPPORTED, CONTRADICTED, UNCERTAIN or INVALID. Support/conflict quotations must reference supplied evidence. The frozen correction retains SUPPORTED propositions, removes or withholds the remainder, and emits an explicit abstention when no supported proposition remains. UNCERTAIN is not relabelled as factual contradiction. Withholding still counts as information loss when the reference supports the original proposition.',
    'The specialized baseline is the existing MiniCheck-Flan-T5-Large revision96eafd01cee2d16cf81aaa2fb226b14f422a37b3. It uses CUDA bfloat16, batch1, an uncalibrated support threshold above0.5, the official predict-prefix/document/EOS/claim convention and explicit2048-token covering windows. This is an adapted baseline, not a reproduction of published headline scores. Non-support does not imply an explicit contradiction.',
    'No optional improvement was adopted. Prior selective policies improved retention at an unacceptable recall cost; evidence reordering increased summary span overlap while adding false positives; exact-token alignment did not improve union localization. E8 was selected before held-out outcomes for the strongest overall development removal F1 and simpler contract. E9 remains a competing preservation/localization method, especially on the newer development subset.',
    '## 3. Data and frozen experimental protocol',
    'RAGTruth uses official revisionc103204b9ce28d6bbad859304bf30de72b8ed8fe. The original20development responses and186common propositions are preserved and reused. New exploratory evaluation uses15reserved pilot responses (5per task) and100held-out responses (34QA,33data-to-text,33summarization). The pilot uses the official train split; all100held-out responses use the official test split. Source groups are disjoint across development, pilot and held-out populations. Original benchmark responses and annotation offsets remain unchanged. These bounded sizes were fixed before examining new outcomes; the larger300-response reservation was not executed.',
    'LLM-AggreFact is pinned at revision981dfd0bd8e58e7238a9ab92b2e6ea44bce918e4. Authenticated access and evaluation-only conditions were verified; its card lists CC BY-ND4.0. The sample contains50separate development claims and300test claims, each balanced between supported and non-supported labels. The test sample contains30claims per eligible constituent across10datasets. RAGTruth is excluded; duplicate document/claim pairs and development documents appearing in the official test pool are excluded. The same frozen population is used for all compared methods. This balanced sampled evaluation is not the complete official leaderboard.',
    'AggreFact inference is document plus supplied claim -> same verifier -> mapped prediction -> official label evaluation. There is no atomic extraction, response generation, external retrieval or replacement Gemma reference. SUPPORTED maps to supported; UNSUPPORTED/CONTRADICTED map to non-supported; UNCERTAIN is abstention; INVALID is a technical invalid prediction. No forced binary uncertainty mapping is used.',
    'Models load sequentially on the verified RTX3050Laptop GPU with6GiB VRAM. E8/E9 use8192context and1024output tokens; the separate diagnostic Gemma3 RAGTruth reference uses12288context. Exact tokenizer budgeting rejects oversized evidence rather than cropping it. Context overflow remains INVALID and contributes to incomplete coverage/unsuccessful full accuracy. CPU is used for tokenization, I/O, orchestration and metric bookkeeping, with model inference and tensor scoring on CUDA.',
    '## 4. Metric definitions',
    'For correction, let C be fixed original propositions; S the evaluable supported set; B the evaluable unsupported/contradicted set; and P the propositions actually represented in the final output. TP=|B minus P|; FP=|S minus P|; FN=|B intersect P|; TN=|S intersect P|. Both removal and withholding count as absent representation. Ledger intentions alone are insufficient: final answer strings/source ranges are checked.',
    'Supported retention=TN/(TN+FP); supported loss=FP/(TN+FP). Removal precision=TP/(TP+FP); recall=TP/(TP+FN); F1=2TP/(2TP+FP+FN). Original bad rate=(TP+FN)/|S union B|. Fixed-denominator residual=FN/|S union B|; final bad rate=FN/(TN+FN). The fixed denominator prevents an apparent improvement from merely shrinking the answer. Unresolved original references remain unknown: complete-population F1 is undefined if any original reference is unknown. Undefined denominators are reported asN/A.',
    'Original-human detection uses any annotated span as response-level positive. Character precision/recall/F1 use unions of original Python-character intervals. Exact-span evaluation requires equal interval boundaries. Overlap evaluation uses maximum one-to-one matching at IoU0.1and0.5. Clean-response false positives and QA/data-to-text/summary results are separate. Human original-response spans do not label normalized claims and are never transferred onto corrected text. Detection projects bad labels only, whereas frozen correction also withholds uncertainty; these are distinct estimands.',
    'For AggreFact, the positive class is non-supported (official label0). Full accuracy is the number of successful correct classifications divided by every sampled claim: abstentions and invalid predictions are unsuccessful. Full balanced accuracy is one half ofTP/allreference-positive plusTN/allreference-negative. Answered-case precision, recall, F1, specificity and accuracy use answered cases only, with coverage displayed. Classification coverage=answered/all; abstention and invalid rates remain separate. Binary labels cannot evaluate unsupported-versus-contradicted distinctions or validate complete answer correction.',
    'Micro metrics sum raw numerators/denominators; macro metrics average defined per-record or constituent scores with eligibility. Descriptive95%intervals use2,000source/document-group bootstrap replicates with seed20261207. Paired comparisons use matched records. The small, inspected development population and sampled exploratory test do not establish statistically general superiority.',
    '## 5. Development findings and ablations',
    'On the unchanged186-proposition development population under the unvalidated Gemma3 reference, E8 hasTP12/FP16/FN4/TN154: retention90.59%, precision42.86%, recall75.00%, F154.55%. E9 hasTP9/FP10/FN7/TN160: retention94.12%, precision47.37%, recall56.25%, F151.43%. On the new15-record subset, E9 has better removal F1 than E8, so no universal dominance is asserted.',
    'Prior E12 selective removal raised retention to97.65%but lowered recall to18.75%. E13 evidence ordering improved summary annotation overlap but increased supported losses and clean false positives. E16 MiniCheck T5 raised recall to81.25%but lost30supported propositions. These completed ablations are preserved, not repeated as new held-out baselines. The failed semantic gate and evaluator polarity/rationale errors remain unresolved.']
    for e in evaluations:
        lines += ['## Exploratory results: '+('RAGTruth ' if e['dataset']=='ragtruth' else 'LLM-AggreFact ')+e['population']]
        if e['dataset']=='ragtruth':
            g=e['analysis']['All'];coverage=g['correction']['datasets']['ragtruth']['conditions']['E1']['metrics']['evaluation_coverage']['micro'];lines.append(f"Actual coverage: {g['records']}responses, {g['claims']}common propositions, {g['source_groups']}source groups. Evaluable automated references: {coverage['numerator']}/{coverage['denominator']}; unknown references remain unknown. Correction P/R/F1 below are evaluable-subset estimates, not complete-population human truth. Original-human annotation metrics remain distinct.")
            lines += ['|Method|TP/FP/FN/TN|Retention|Evaluable precision|Evaluable recall|Evaluable F1|Residual/original|Human character F1|','|---|---|---|---|---|---|---|---|']
            for r in [v for v in ragrows if v['population']==e['population'] and v['task']=='All']:
                lines.append('|'+r['method']+'|'+'/'.join(str(r[k]) for k in ['tp','fp','fn','tn'])+'|'+'|'.join(percent(r[k]) for k in ['supported_retention','removal_precision_evaluable','removal_recall_evaluable','removal_f1_evaluable','fixed_denominator_residual_rate','character_f1'])+'|')
            lines.append('Fallback responses: '+str(g['extraction_fallback_rate']['numerator'])+'/'+str(g['records'])+'. Human answer completeness, factual consistency, semantic task compliance and genuine supported-information preservation remain pending. Deterministic word-limit checks and automated-reference estimates are available in the source tables, without pretending to be human judgments.')
            if e['population']=='final':
                lines += ['Original-human benchmark metrics (detection marks only UNSUPPORTED/CONTRADICTED claims; unresolved predictions do not become confirmed hallucinations):',
                  '|Method|Response P|Response R|Response F1|Character P|Character R|Exact span F1|IoU 0.5 F1|Clean FP rate|','|---|---|---|---|---|---|---|---|---|']
                for r in [v for v in ragrows if v['population']=='final' and v['task']=='All' and v['method']!='E1']:
                    lines.append('|'+r['method']+'|'+'|'.join(percent(r[k]) for k in ['human_response_precision','human_response_recall','human_response_f1','character_precision','character_recall','exact_span_f1','human_IoU_0.5_f1','clean_false_positive_rate'])+'|')
                lines += ['Descriptive 95% source-group bootstrap intervals:', '|Method|Retention 95% interval|Evaluable removal F1 95% interval|Human character F1 95% interval|','|---|---|---|---|']
                for method in ['E8','E9','MiniCheck']:
                    lines.append('|'+method+'|'+interval(g['intervals'][method]['supported_retention']['ci95'])+'|'+interval(g['intervals'][method]['removal_f1_evaluable']['ci95'])+'|'+interval(g['detection'][method]['character_f1_interval']['ci95'])+'|')
        else:
            lines += ['|Method|Full accuracy|Full balanced accuracy|Answered precision|Answered recall|Answered F1|Coverage|Abstention|Invalid|','|---|---|---|---|---|---|---|---|---|']
            for r in [v for v in aggrows if v['population']==e['population']]:lines.append('|'+r['method']+'|'+'|'.join(percent(r[k]) for k in ['accuracy_full','balanced_accuracy_full','answered_precision','answered_recall','answered_f1','classification_coverage','abstention_rate','invalid_rate'])+'|')
            lines.append('Per-constituent, micro/macro, answered confusion counts, unclassified reference counts, paired accuracy differences and document-group intervals are retained in the JSON/CSV artifacts. High answered-case performance cannot be interpreted without its coverage.')
            if e['population']=='test':
                lines += ['|Method|Full accuracy 95% interval|Macro full balanced accuracy|Answered specificity|','|---|---|---|---|']
                for method in ['E8','E9','MiniCheck']:
                    m=e['analysis']['methods'][method];lines.append('|'+method+'|'+interval(m['intervals']['accuracy_full']['ci95'])+'|'+percent(m['macro']['balanced_accuracy_full']['value'])+'|'+percent(m['micro']['answered_specificity']['value'])+'|')
                for name,pair in e['analysis']['paired_accuracy'].items():
                    lines.append(name+f" paired full-accuracy difference: {100*pair['mean_accuracy_difference']:+.2f} percentage points; descriptive 95% interval "+interval(pair['interval']['ci95']).replace('%','')+' percentage points.')
    rb={r['method']:r for r in rfinal};ab={r['method']:r for r in atest}
    def change(a,b):return 'N/A' if a is None or b is None else f'{100*(a-b):+.2f} percentage points'
    lines += ['## Comparative analysis',
      'On the same held-out RAGTruth responses, E9 minus E8 changes automated-reference supported retention by '+change(rb['E9']['supported_retention'],rb['E8']['supported_retention'])+', evaluable removal F1 by '+change(rb['E9']['removal_f1_evaluable'],rb['E8']['removal_f1_evaluable'])+', and original-human character F1 by '+change(rb['E9']['character_f1'],rb['E8']['character_f1'])+'. These are different estimands; a benefit in one does not establish better overall correction.',
      'On the same sampled AggreFact test, E9 minus E8 full accuracy differs by '+change(ab['E9']['accuracy_full'],ab['E8']['accuracy_full'])+'; MiniCheck minus E8 differs by '+change(ab['MiniCheck']['accuracy_full'],ab['E8']['accuracy_full'])+'. These paired comparisons retain every sampled claim, including unsuccessful invalid/abstained classifications. The methods remain frozen; no final-outcome tuning or re-selection is performed.',
      '## Computational analysis and reproducibility',
    f"New saved execution records {totalcalls}LLM calls, with {full}passing full-GPU checks before and after inference. MiniCheck pair/window counts and CUDA placement are reported separately. Context failures, schema retries, token counts, stage loading/unloading and device-wide sampled VRAM are preserved. Sampled memory is not exclusive process allocation and can miss unsampled peaks. SQLite checkpoints preserve raw attempts before parsing; completed-run resume is tested without repeating successful inference.",
    'The complete original working repository has a separately verified recoverable archive, including uncommitted research and the local runtime. A smaller clean submission export preserves active shared implementations, selected benchmark artifacts, exact model/data provenance and the six-page saved-only dashboard. Historical failed experiments and human review materials remain available. Clean-host installation and stochastic replication have not been established.',
    'Execution encountered an NVIDIA NVML telemetry error, Windows checkpoint-export locks and a transient local Ollama residency-check connection timeout. It resumed from committed claim checkpoints after health and integrity checks. Only the bounded checkpoint file-replacement retry window was extended; scientific contracts remained frozen. Original failure logs, telemetry errors and I/O recovery tests are retained. Saved elapsed times may include host pauses or interruption effects; they are observed local runtime rather than controlled hardware benchmark estimates. Recorded-call totals exclude attempts that failed before a complete audited response could be saved. Previously saved stages and raw events were checked for unchanged checksums before continuing.',
    '## Limitations, discussion and conclusion',
    'This study is exploratory. New independent project-reviewer annotations remain zero; this does not deny the existing original benchmark human annotations. The prepared186claim and101answer materials have not been adjudicated. The separate Gemma correction reference exhibits demonstrated support/polarity and rationale concerns. Extraction can omit content or distort qualifiers, exact anchors can be broad, and several original summary annotations have interpretation conflicts (including implicit unit conversions and rhetorical source support). These limitations are not solved by an additional binary verification benchmark.',
    'MiniCheck uses an adapted input/windowing implementation and uncalibrated scores. Its documented training uses ANLI and synthetic examples; exact pretraining overlap for any model is unknown. Excluding the RAGTruth constituent reduces direct cross-benchmark overlap but does not prove contamination-free evaluation. Balanced samples, one device, one seed, context-dependent invalid coverage and pending human preservation assessment limit generalization.',
    'The defensible outcome is the measured preservation–mitigation trade-off, not an arbitrary90–95%target or novelty claim based on component combination. E8 remains the frozen primary method and E9 the structured comparison; the final numerical tables, rather than favorable judge ratings, support the discussion. Future work requires genuine adjudication, independently reviewed semantic qualification, improved extraction/source alignment and new controlled evidence before stronger claims or laboratory deployment.',
    '## References',
    '[1]S.Min etal. FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation. EMNLP2023, pp.12076–12100. https://aclanthology.org/2023.emnlp-main.741/',
    '[2]L.Gao etal. RARR: Researching and Revising What Language Models Say, Using Language Models. ACL2023, pp.16477–16508. https://aclanthology.org/2023.acl-long.910/',
    '[3]C.Niu etal. RAGTruth: A Hallucination Corpus for Developing Trustworthy Retrieval-Augmented Language Models. ACL2024. https://aclanthology.org/2024.acl-long.585/',
    '[4]L.Tang, P.Laban andG.Durrett. MiniCheck: Efficient Fact-Checking of LLMs on Grounding Documents. EMNLP2024, pp.8818–8847. https://aclanthology.org/2024.emnlp-main.499/',
    '[5]Official LLM-AggreFact dataset card, pinned dataset revision in manifests. https://huggingface.co/datasets/lytang/LLM-AggreFact']
    text='\n\n'.join(lines)+'\n'
    text=re.sub(r'(?<=\|)\n\n(?=\|)','\n',text)
    for old,new in [('revision96','revision 96'),('revisionc103','revision c103'),('revision981','revision 981'),('F154.55%','F1 54.55%'),('F151.43%','F1 51.43%'),('retention90.59%','retention 90.59%'),('retention94.12%','retention 94.12%'),('precision42.86%','precision 42.86%'),('precision47.37%','precision 47.37%'),('recall75.00%','recall 75.00%'),('recall56.25%','recall 56.25%')]:text=text.replace(old,new)
    text=re.sub(r'\b(original|and|uses|use|all|with|contains|across|unchanged|new|to|lost|prepared|arbitrary|at)(?=\d)',r'\1 ',text)
    text=re.sub(r'\b(\d+)(?=(?:common|development|reserved|held|separate|test|claims|responses|datasets|source|per|context|output|tokens|supported|GiB|replicates|task|QA|and|claim|answer|source|LLM|passing)\b)',r'\1 ',text)
    text=re.sub(r'(?<=%)(?=[A-Za-z])',' ',text)
    text=text.replace('hasTP','has TP')
    text=re.sub(r'\b(TP|FP|FN|TN)(?=\d)',r'\1 ',text)
    text=text.replace('EMNLP2023','EMNLP 2023').replace('EMNLP2024','EMNLP 2024').replace('ACL2023','ACL 2023').replace('ACL2024','ACL 2024').replace('BY-ND4.0','BY-ND 4.0')
    text=re.sub(r'\b(batch|above|explicit|label|Descriptive)(?=\d)',r'\1 ',text)
    text=text.replace('one half ofTP/allreference-positive plusTN/allreference-negative','(TP/all reference-positive + TN/all reference-negative)/2')
    text=text.replace('larger300','larger 300').replace(',33data-to-text,33summarization',', 33 data-to-text, 33 summarization')
    text=re.sub(r'(\[\d+\])(?=[A-Z])',r'\1 ',text).replace('pp.','pp. ')
    for old,new in [('186-proposition','186-proposition'),('6GiB','6 GiB'),('50separate','50 separate'),('300test','300 test'),('30claims','30 claims'),('10datasets','10 datasets'),('186claim','186 claim'),('101answer','101 answer'),('etal.','et al.'),('andG.Durrett','and G. Durrett'),('S.Min','S. Min'),('L.Gao','L. Gao'),('C.Niu','C. Niu'),('L.Tang','L. Tang'),('P.Laban','P. Laban'),('RTX3050Laptop','RTX 3050 Laptop'),('IoU0.1and0.5','IoU 0.1 and 0.5'),('2,000source','2,000 source'),('95%intervals','95% intervals'),('seed20261207','seed 20261207'),('supported propositions.','supported propositions.')]:
        text=text.replace(old,new)
    return text
def latex_source(markdown):
    def esc(t):
        for a,b in [('&',r'\&'),('%',r'\%'),('_',r'\_'),('#',r'\#')]:t=t.replace(a,b)
        return t
    out=[r'\documentclass[10pt]{article}',r'\usepackage[a4paper,margin=22mm]{geometry}',r'\usepackage[T1]{fontenc}',r'\usepackage{hyperref}',r'\begin{document}']
    for block in markdown.split('\n\n'):
        if block.startswith('# '):out += [r'\title{'+esc(block[2:])+r'}',r'\date{}\maketitle']
        elif block.startswith('## '):out.append(r'\section*{'+esc(block[3:])+'}')
        elif block.startswith('|'):out.append(r'\begin{verbatim}'+ '\n'+block+'\n'+r'\end{verbatim}')
        else:out.append(esc(block)+'\n')
    return '\n'.join(out+[r'\end{document}'])
def render_pdf(markdown,target):
    """Simple readable PDF; editable Markdown/TeX retained, no extra dependency."""
    target.parent.mkdir(parents=True,exist_ok=True);page_number=0;fig=None;y=0
    previews=ROOT/'paper-previews';previews.mkdir(parents=True,exist_ok=True)
    for old in previews.glob('page-[0-9][0-9].png'):old.unlink()
    with PdfPages(target,metadata={'Title':'CriticRAG — Methodology and Metrics','Author':'','Subject':'Genuine exploratory evaluation; methodology and metric definitions'}) as pdf:
        def new_page():
            nonlocal fig,y,page_number
            if fig is not None:
                pdf.savefig(fig)
                fig.savefig(previews/f'page-{page_number:02d}.png',dpi=120)
                if page_number==1:fig.savefig(ROOT/'paper-first-page.png',dpi=140)
                plt.close(fig)
            fig=plt.figure(figsize=(8.27,11.69));fig.text(.07,.965,'CriticRAG · Methodology and Metrics',fontsize=9,color='#52616b');page_number+=1;fig.text(.91,.035,str(page_number),fontsize=8);y=.925
        new_page()
        for block in markdown.split('\n\n'):
            if not block.strip():continue
            heading=block.startswith('#');table=block.startswith('|');text=block.lstrip('# ').replace('**','').replace('`','')
            if table:
                parsed=[[c.strip() for c in line.strip('|').split('|')] for line in text.splitlines() if not set(line.replace('|','').strip())<={'-',':',' '}]
                if len(parsed)<2:continue
                height=.055+.031*(len(parsed)-1)
                if y-height<.08:new_page()
                ax=fig.add_axes([.055,y-height,.89,height]);ax.axis('off')
                headers=['\n'.join(textwrap.wrap(c.replace('Residual/original','Residual / original'),width=12)) for c in parsed[0]]
                table_artist=ax.table(cellText=parsed[1:],colLabels=headers,loc='center',bbox=[0,0,1,1]);table_artist.auto_set_font_size(False);table_artist.set_fontsize(8)
                for (row,col),cell in table_artist.get_celld().items():
                    cell.set_edgecolor('#cbd5df');cell.set_linewidth(.4)
                    if row==0:cell.set_facecolor('#e8eff5');cell.set_text_props(weight='bold')
                y-=height+.03;continue
            size=15 if block.startswith('# ') else 12 if heading else 9.5
            prop=FontProperties(family='DejaVu Serif',size=size,weight='bold' if heading else 'normal')
            renderer=fig.canvas.get_renderer();limit=.86*fig.get_figwidth()*fig.dpi
            wrapped=[];line=''
            for word in text.split():
                candidate=(line+' '+word).strip()
                if line and renderer.get_text_width_height_descent(candidate,prop,False)[0]>limit:
                    wrapped.append(line);line=word
                else:line=candidate
            if line:wrapped.append(line)
            if heading and y-(len(wrapped)+2)*.019<.08:new_page()
            for line in wrapped:
                if y<.075:new_page()
                fig.text(.07,y,line,fontsize=size,fontfamily='DejaVu Serif',weight='bold' if heading else 'normal');y-=.024 if heading else .016
            y-=.012
        if fig is not None:
            pdf.savefig(fig);fig.savefig(previews/f'page-{page_number:02d}.png',dpi=120);plt.close(fig)
        # Append the three most directly useful metric figures to the simple PDF.
        for pair in [('architecture','precision-recall-f1'),('ragtruth-tasks','aggrefact-constituents'),('gpu-cost','dataset-workflow')]:
            fig=plt.figure(figsize=(8.27,11.69))
            for name,top in zip(pair,[.92,.46]):
                ax=fig.add_axes([.04,top-.37,.92,.33]);ax.imshow(plt.imread(FIG/(name+'.png')));ax.axis('off');fig.text(.07,top,name.replace('-',' ').title(),fontsize=13)
            page_number+=1;pdf.savefig(fig);fig.savefig(previews/f'page-{page_number:02d}.png',dpi=120);plt.close(fig)
