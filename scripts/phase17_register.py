"""Freeze bounded hypotheses before new model inference or policy evaluation."""
from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
registry={'version':'phase17-v1','checkpoint':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
 'population':'same20sourcegroups/186commonpropositions; no new examples or extraction replacement',
 'qualification':{'accuracy':.95,'critical_errors':0,'invalid':0,'review':'agent-authored provisional; independent review unavailable','prompt_tuning_after_qualification':False},
 'conditions':{
 'E12':{'hypothesis':'Retaining UNCERTAIN/INVALID and unsupported-without-conflict avoids policy-induced supported loss','change':'saved E8; REMOVE only CONTRADICTED with exact valid conflicting source quote, all other nonSUPPORTED REVIEW_REQUIRED; same normalized renderer','acceptance':'FP <16, TP>=11 (no more than1 additional missed error), no shared-anchor harm in source-patch variant','rejection':'negligible mitigation or unsupported precision claims; exact quote is provenance not proof'},
 'E12-source':{'hypothesis':'Whole-anchor protection retains source wording and shared supported content','change':'E12 decisions with exact original full-anchor deletion only when every overlapping claim authorized and fully contained','acceptance':'same preservation/mitigation criteria plus no partial claim deletion','rejection':'otherwise retain as rejected diagnostic'},
 'E13':{'hypothesis':'Lexical evidence-unit ordering can reduce distraction without discarding long-summary context','change':'same Qwen ordinary contract, claims/seed/context; reorder ALL original sentence evidence units by query token overlap only on seven Summary records; other13 exact E8 reuse','acceptance':'original-human Summary recall improves above0 without additional clean false positives; scrutinize implicit_true/annotation conflicts','rejection':'no benefit, semantic failure or context overflow; no prompt repair'},
 'E14':{'hypothesis':'Unique exact-token alignment narrows broad anchors without changing bad-claim classification','change':'same saved E8 bad verdicts; use full normalized proposition token sequence only if unique exact contiguous original token match inside anchor; else preserve anchor; no partial editing','acceptance':'characterF1 > E8 with no recall loss; exact/IoU and cleanFP also reported','rejection':'no improvement or semantic mismatch; no gold-based span expansion'},
 'E15':{'status':'deferred','reason':'Combine only individually supported interventions; source preservation alone is not sufficient'},
 'E16':{'hypothesis':'MiniCheck Flan-T5-Large specialization reduces DeBERTa and instruction-model support errors','candidate':'lytang/MiniCheck-Flan-T5-Large','change':'same186claimpopulation; adapted covering2048token windows/64overlap; official predict: doc EOS claim and binary0/1decoder scores, fixed.5cutoff; standalone baseline only','acceptance':'fresh binary>=95%, zero critical/invalid, naturaljointFP/TP scrutiny; binary cannot qualifyfour-statecontract','scope':'one new model only; no sweep; fullCUDA prerequisite'}},
 'evaluator_audit':'Existing Gemma3 claim contract on fresh48 fixtures; original answer rubric on30freshanswers plus10presentation perturbations; no revised reference promoted',
 'inference_budget':{'Qwen_fresh_claims':48,'Gemma_fresh_claims':48,'Gemma_answer_items':40,'E13_summary_claims':58,'T5_fixture_and_natural_pairs':234,'bounded_parse_retries':'existing3attempt schema contract; no semantic tuning'},
 'policy_selection':'Retain E8/E9 competing controls unless jointpreservation/mitigation+qualification+reference sensitivity supports replacement; no readiness without humans',
 'statistics':'2000sourcegroupbootstrapseed17017, micro/macro eligibility, pairedsamegroups; no significance claim',
 'forbidden':{'pilot':True,'final':True,'lab':True,'new_records':True,'human_label_fabrication':True}}
save(BASE/'registration-v1.json',registry)
plan='''# Phase 1.7 research plan

The Phase1.6 source and complete artifact inventory are checkpointed before changes. All187 historical files and138 Phase1.6 artifacts are frozen. The independently reconstructed186-proposition confusion counts match the reports. No pilot, final, laboratory or additional development-record inference is authorized.

## Hypotheses and controls registered before inference

RQ1: twelve of sixteen E8 reference-supported losses are UNCERTAIN withholding; test explicit evidence-bound removal against unchanged E8. RQ2: Summary gold comprises16 implicit-true conversion characters and91 characters plausibly supported by a rhetorical source opening; trace annotation interpretation as well as model failure. RQ3: selective correction must lower FP while retaining at least11/12 E8 true-positive removals, rather than winning by doing nothing. RQ4: exact-token source alignment is evaluated with fixed classifications, independent of correction. RQ5: preserve original/revised/new automated references, quantify rank sensitivity and keep human truth pending. RQ6: one justified specialized candidate, MiniCheck Flan-T5-Large, is tested under a frozen provisional fresh suite and measured fullGPU residency.

The machine-readable registration-v1.json defines E12, its source-output variant, E13 summary-only evidence ordering, E14 localization-only exact token alignment and E16 specialized baseline. E15 is deferred until component evidence supports combination. No factual rewriting. Original20records,186claimIDs, full source evidence and task instructions remain fixed; original5/new15/task/clean/bad/fallback groups are separate. Replayed policies consume saved primary decisions only; automated independent references and human spans are evaluation-only.

Fresh semantic fixtures have16development and32qualification scenarios with different reasoning constructions across splits. The gate remains accuracy>=95%, zero critical errors, zero invalid. Labels are agent-authored and provisional until independently reviewed; no unseen-human-test claim. Freeze contracts before evaluation and do not tune after failures. Binary specialized qualification does not meet a four-state semantic contract. Evaluator rubric tests keep factual support, extraction fidelity, localization, factual consistency, compliance, completeness, preservation and usefulness distinct.

The complete audit covers186source-linked propositions. Semantic diagnoses are provisional agent analyses and never imported as human references. Human forms expand to186claims for two independent reviewers, with separate extraction fidelity and coordinator-only priority/reference mappings. Human annotations and independent fixture review are currently unavailable; continue engineering but withhold scientific readiness.

Metrics use actual represented output, unknown-reference propagation, eligible micro/macro, sourcegroup bootstrap and paired differences. With16bad/170supported claims, recall>=80% requires>=13TP, precision>=90% permits at most1FP for13TP (at most1FP even for16TP), retention>=95% permits at most8FP. F1>=85% with13TP requires FP<=1 (26/(26+1+3)=86.67%). These targets are integer-constrained, not promises. The human population may change them.

Local engineering validation includes full tests, source/hash preservation, no-call completed-run resume, saved-only dashboard rendering and final source snapshots. Clean-host install, stochastic replication, real human validation and reserved data evaluation remain unexecuted.
'''
Path('docs/PHASE1_7_RESEARCH_PLAN.md').write_text(plan,encoding='utf-8')
print('Frozen Phase1.7 hypotheses, conditions and bounds before execution')
