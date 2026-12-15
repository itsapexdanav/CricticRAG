"""Versioned agent-authored source review. These are not human annotations."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
ledger=read(BASE/'audit-v2/failure-ledger.json');rs={r['id']:r for r in rows()}
notes={
'C-50db7234b3dcd70d5e29bf74':('missing_evidence_vs_negative;independent_evaluator_error_possible','Two named wine flights do not establish local-vineyard provenance. E8 deferral can be justified; Gemma/E9 bridge an unstated detail.'),
'C-d4f683cf0690c586804c1aa8':('independent_evaluator_error_possible;unsupported_vs_contradicted','Source says put mayo in hair, not mix with water. Gemma invents that instruction. E8 correctly notices missing water but calls it contradiction; E9 defers. Human original annotation independently flags the water addition.'),
'C-0c700c14e0dc5ebbf722f8c1':('independent_evaluator_error_possible;conditional_modality_review','Source explicitly includes exercise regularly among conditions for remedy effectiveness. Gemma overlooks it; broader hair-health paraphrase needs review.'),
'C-e3bf5af003c6d20cf2f2d444':('missing_evidence_vs_negative;primary_verifier_error_possible;semantic_distortion','hours:null establishes unavailable data, not what a website lists. Both primary contracts incorrectly infer website absence.'),
'C-613fbb27a8fc8a0d4de6f646':('null_semantics;primary_verifier_error_possible;shared_anchor','Music:null is unknown; Ambience.divey:true contradicts no ambience data. The combined proposition is not wholly supported. Whole sentence includes other independent reservations/catering assertions.'),
'C-3145a9210f91d1df1f8ab5a0':('independent_evaluator_error_possible;negation','RestaurantsReservations:false supports does-not-take-reservations. Gemma rationale states this supporting fact but emits CONTRADICTED: label/rationale polarity inconsistency.'),
'C-062927bc2fd56116ec717873':('unresolved_ambiguity;conditional_modality_review','2 AM reviews establish late-night visits; popular and drinks-and-food are broader interpretive claims. E8 uncertainty must not automatically become deletion.'),
'C-93cf8c1c5c4f22c24d4b23d2':('primary_verifier_error_possible;unresolved_ambiguity','Takeout and a hot-dog category do not establish affordability; one review explicitly criticizes price. May recommendation remains subjective, not a safe deletion proof.'),
'C-8ed08a94d24d33effcc15c87':('independent_evaluator_error_possible;negation','Gemma cites poor food and overcharging as contradiction of may-not-be-best high-quality dining. Its rationale instead supports that cautious negative recommendation.'),
'C-f520a3d33dcb23240b81c6bf':('qualifier_binding;unresolved_ambiguity','Financial hardship, failed payments and imprisonment are discussed, but penniless is stronger and legal inability-to-pay conditions matter. Needs full-context human review.'),
'C-a08da4e9094d0576db1a0ad7':('null_semantics;semantic_distortion;unresolved_ambiguity','Not described as casual may describe missing metadata (casual:null), whereas original says not casual. Extraction changes world-property negation into metalinguistic absence. Neither automated reference is human truth.'),
'C-cdf521c4f78ef95bfa4f5923':('null_semantics;semantic_distortion;unresolved_ambiguity','romantic:null is unknown. Not described as romantic differs from original not romantic; the normalized proposition can mask the original error.'),
'C-e97694a59cc27fdb5fa49ea8':('temporal_reasoning;unresolved_ambiguity','Relative last-week claim needs article chronology and same release order; automated disagreement is not alone a temporal-error finding.'),
'C-ec5bc6a6a61bf5eca6462d8a':('primary_verifier_error_possible;conflicting_source_ambiguity','Live-music question requires resolving attributes versus reviews, rather than treating Music:null as false. Competing source details remain for human review.'),
'C-ab21e5cfa52cacced5595693':('quantifier_attribution;unresolved_ambiguity','One tentative server and a limited menu do not automatically establish multiple customers criticizing both service and drinks. Broad aggregation may overstate evidence.'),
'C-d4ef65caeaa441b478cd6260':('primary_verifier_error_possible;unsupported_vs_contradicted','Source describes groin/buttocks touching and a conspiracy to grope. E8 substitutes an unsupported distinction between groping and sexual assault, not an explicit incompatible fact.'),
'C-b3e781263f441ca77088c53f':('independent_evaluator_error_possible;unsupported_synthesis','Benefits and amino acids do not state stimulation of endogenous collagen production. Gemma conflates effects with a causal mechanism; original annotation marks this addition, implicit_true:true.'),
'C-cd71e602183755ff0f5bfe69':('independent_evaluator_error_possible;conditional_modality_review','Source describes benefits and reader requests, not need for further research. Gemma benefit citations do not entail the claimed research requirement.'),
'C-2f5a809b388867ccb4ecada1':('primary_verifier_error_possible;quantifier','Breakfast & Brunch category permits breakfast restaurant; no only/exclusively appears in the proposition. Both primary contracts impose an extra exclusivity condition.'),
'C-a4573bba56c6c622e65dc6b4':('primary_verifier_error_possible;quantifier;temporal_reasoning','Breakfast & Brunch category supports brunch; closing at 14:00 is not explicit evidence against brunch. E8 imports external assumed hours; E9 adds exclusivity.'),
'C-8081620b8f4177e5eeca388d':('entity_relationship_binding;quantifier_attribution','Review thanks Kerry B for reaching out; plural customers and named person/manager roles need care. Gemma describes Kerry as recipient of care, reversing who praised whom.'),
'C-f53abe7be2e75a1a724c17ea':('mixed_sentence_fallback;annotation_semantics;qualifier_review','Fallback sentence retains the Celsius conversion (human implicit_true:true) and multiple forecast details. E8 UNCERTAIN is withheld but not emitted as bad detection; E9/Gemma support broad sentence. This is not an extraction omission.'),
'C-c34cc9eef0b69056ba2fd835':('primary_verifier_error_possible;logical_sufficiency','Money as consideration does not make money exchange alone sufficient for a contract. E9 rationale reverses the negative metaclaim; legal truth outside sources is not adjudicated here.'),
'C-dec88c4e4afd84df75102c74':('temporal_reasoning;unresolved_ambiguity','Article says not seen for more than forty years but also discusses later major robberies. Last similar depends on similarity criteria; do not assume 1971 mention proves exclusivity.'),
'C-46074e7a1fd8fc1def3087c7':('primary_verifier_error_possible;numeric_part_whole','20 grams at breakfast with daily recommendation around 50 is compatible with part of daily recommendation. E8 treats less-than as not-part-of, an invalid numerical inference.'),
'C-4f1d91a486535e18bd7c632f':('annotation_source_disagreement;attributed_summarization','Opening rhetorical contrast says it was not film actors who cracked boxes in a London vault during Easter; actual raid is described as back to basics. Original human span label conflicts with plausible source support. Do not force verifier to mimic this label.'),
'C-2ea11feb76c2beb359756d96':('annotation_semantics;unit_conversion','Source says next-week highs in the 50s. 50-59 Fahrenheit maps approximately 10-15 Celsius. Annotation marks implicit_true:true because conversion is unstated. Source entailment versus strict no-added-content annotation is a real objective mismatch.')}
out=[]
for x in ledger:
    v=notes.get(x['claim_id'])
    out.append({'record_id':x['record_id'],'claim_id':x['claim_id'],'causes':v[0].split(';') if v else (['correction_policy_error'] if x['verified_structural_findings'] else ['unresolved_or_no_identified_failure']),
      'diagnosis':v[1] if v else 'Structural/competing-output audit complete; no authoritative semantic verdict supplied. Review full source before adjudication.',
      'authority':'agent-authored provisional source analysis, not independent human annotation','human_review_required':True})
save(BASE/'audit-v2/provisional-diagnoses.json',out)
save(BASE/'audit-v2/discrepancies.json',[
 {'finding':'All reported principal confusion counts and character-union scores reproduce independently','status':'confirmed'},
 {'finding':'Detection projections include bad labels, while correction withholds UNCERTAIN too; E8 removes a summary sentence containing gold but reports zero summary detection recall','status':'confirmed distinct estimands; report deletion coverage separately'},
 {'finding':'Broad source-anchor overlap falsely suggests parking-lot proposition coverage in ragtruth_6306; normalized claims omit the parking-lot assertion','status':'verified omission of phrase/concept in common claims; human semantic review pending'},
 {'finding':'Summary labels are 16 implicit_true Celsius characters and91 burglary characters with plausible literal source support; zero automated bad labels is not by itself proof of verifier failure','status':'source inspection; annotation disagreement unresolved'},
 {'finding':'Several Gemma rationales support the proposition while emitting CONTRADICTED, e.g. Mad Dogs reservations:false','status':'verified label/rationale inconsistency, not a replacement human label'},
 {'finding':'Phase16 fallback provenance uses deterministic-source-only, not source-sentence-fallback','status':'new audit parser corrected before immutable output finalization; prior Phase16 unchanged'}])
print('Saved complete186-item provisional diagnosis table;27 specifically reviewed source disputes; no human labels created')
