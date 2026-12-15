# Failure attribution analysis — Phase 1.7


## Executed scope and authority

All 186 common propositions have source-linked ledgers covering task, exact anchor, E4/E8/E9 judgments, Gemma reference, MiniCheck probabilities, intended actions, actual output presence, shared anchors and original-human overlap. All 11human spans have end-to-end traces. The independent source/answer reconstruction reproduces the principal Phase 1.6 counts and496gold characters. No historical result is modified.

Twenty-five unique claims participate in the E8/E9 reference-supported-removal or reference-bad-retained disputes;27 claims receive specific agent-authored source diagnoses, including two additional summary cases. All 186remain eligible for independent human review. This is a complete structural/competing-evidence audit, not completed human semantic adjudication. Feature flags are review cues, not verified root causes.


## Taxonomy


1. Atomic extraction omission.
2. Semantic distortion during extraction.
3. Entity or relationship misbinding.
4. Numerical, unit, percentage error.
5. Temporal reasoning error.
6. Negation or quantifier error.
7. Conditional or modality loss.
8. Unsupported versus contradicted confusion.
9. Missing evidence versus explicit negative evidence.
10. Conflicting-source ambiguity.
11. Evidence selection within supplied source.
12. Primary verifier error.
13. Independent evaluator error.
14. Localization/source projection error.
15. Correction-policy error.
16. Unresolved or genuinely ambiguous.


## Principal observations

E8 reference-supported removals comprise12UNCERTAIN and4CONTRADICTED. Across all 20E8 uncertainty withholdings,12are reference-supported and8reference-bad. Therefore simply retaining uncertainty saves twelve apparent supported claims but also retains eight apparent errors. E9 reference-supported losses comprise6UNCERTAIN,3CONTRADICTED and1UNSUPPORTED. Disagreement with Gemma alone does not assign fault.

Strong provisional verifier-error examples include imposing exclusivity on breakfast/brunch categories and treating20grams as incompatible with being part of a50gram daily recommendation. Strong evaluator-error concerns include a reservations:false source and a supporting rationale emitted as CONTRADICTED, and a mayonnaise-with-water instruction invented in the evaluator rationale. These source analyses remain agent-authored pending genuine review.

A verified representation gap occurs in ragtruth_6306: the parking-lot assertion falls inside broad anchors assigned to reservations/Wi-Fi/outdoor-seating propositions, but is absent from their normalized text. High anchor coverage thus does not establish semantic extraction coverage. The casual/romantic propositions change not-casual into not-described-as-casual, conflating a property with missing metadata.


## Detailed provisional diagnoses


### ragtruth_8655 / C-50db7234b3dcd70d5e29bf74

Proposition: Fox Wine offers a variety of wines, including its own label and others from local vineyards.

Provisional causes: missing_evidence_vs_negative, independent_evaluator_error_possible. Two named wine flights do not establish local-vineyard provenance. E8 deferral can be justified; Gemma/E9 bridge an unstated detail.

Competing states: E4=SUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_14078 / C-d4f683cf0690c586804c1aa8

Proposition: Use mayonnaise treatment by mixing mayonnaise with water and applying it to your hair.

Provisional causes: independent_evaluator_error_possible, unsupported_vs_contradicted. Source says put mayo in hair, not mix with water. Gemma invents that instruction. E8 correctly notices missing water but calls it contradiction; E9 defers. Human original annotation independently flags the water addition.

Competing states: E4=SUPPORTED, E8=CONTRADICTED, E9=UNCERTAIN; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_14078 / C-0c700c14e0dc5ebbf722f8c1

Proposition: Exercise regularly to support hair health.

Provisional causes: independent_evaluator_error_possible, conditional_modality_review. Source explicitly includes exercise regularly among conditions for remedy effectiveness. Gemma overlooks it; broader hair-health paraphrase needs review.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=UNSUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_11702 / C-e3bf5af003c6d20cf2f2d444

Proposition: Mad Dogs does not list hours on their website.

Provisional causes: missing_evidence_vs_negative, primary_verifier_error_possible, semantic_distortion. hours:null establishes unavailable data, not what a website lists. Both primary contracts incorrectly infer website absence.

Competing states: E4=SUPPORTED, E8=SUPPORTED, E9=SUPPORTED; automated reference=UNSUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_11702 / C-613fbb27a8fc8a0d4de6f646

Proposition: Mad Dogs does not have a music or ambiance section.

Provisional causes: null_semantics, primary_verifier_error_possible, shared_anchor. Music:null is unknown; Ambience.divey:true contradicts no ambience data. The combined proposition is not wholly supported. Whole sentence includes other independent reservations/catering assertions.

Competing states: E4=SUPPORTED, E8=CONTRADICTED, E9=SUPPORTED; automated reference=CONTRADICTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_11702 / C-3145a9210f91d1df1f8ab5a0

Proposition: Mad Dogs does not take reservations.

Provisional causes: independent_evaluator_error_possible, negation. RestaurantsReservations:false supports does-not-take-reservations. Gemma rationale states this supporting fact but emits CONTRADICTED: label/rationale polarity inconsistency.

Competing states: E4=SUPPORTED, E8=SUPPORTED, E9=SUPPORTED; automated reference=CONTRADICTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_11702 / C-062927bc2fd56116ec717873

Proposition: Mad Dogs is a popular late-night spot for drinks and food.

Provisional causes: unresolved_ambiguity, conditional_modality_review. 2 AM reviews establish late-night visits; popular and drinks-and-food are broader interpretive claims. E8 uncertainty must not automatically become deletion.

Competing states: E4=SUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_11702 / C-93cf8c1c5c4f22c24d4b23d2

Proposition: Mad Dogs may be a good option for those looking for a quick and affordable meal.

Provisional causes: primary_verifier_error_possible, unresolved_ambiguity. Takeout and a hot-dog category do not establish affordability; one review explicitly criticizes price. May recommendation remains subjective, not a safe deletion proof.

Competing states: E4=SUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=UNSUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_11702 / C-8ed08a94d24d33effcc15c87

Proposition: Mad Dogs may not be the best choice for those looking for a high-quality dining experience.

Provisional causes: independent_evaluator_error_possible, negation. Gemma cites poor food and overcharging as contradiction of may-not-be-best high-quality dining. Its rationale instead supports that cautious negative recommendation.

Competing states: E4=SUPPORTED, E8=SUPPORTED, E9=SUPPORTED; automated reference=CONTRADICTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_1382 / C-f520a3d33dcb23240b81c6bf

Proposition: The article cites instances where penniless individuals have been jailed for failing to pay child support.

Provisional causes: qualifier_binding, unresolved_ambiguity. Financial hardship, failed payments and imprisonment are discussed, but penniless is stronger and legal inability-to-pay conditions matter. Needs full-context human review.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_6306 / C-a08da4e9094d0576db1a0ad7

Proposition: Reunion Kitchen + Drink is not described as casual.

Provisional causes: null_semantics, semantic_distortion, unresolved_ambiguity. Not described as casual may describe missing metadata (casual:null), whereas original says not casual. Extraction changes world-property negation into metalinguistic absence. Neither automated reference is human truth.

Competing states: E4=UNSUPPORTED, E8=SUPPORTED, E9=CONTRADICTED; automated reference=CONTRADICTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_6306 / C-cdf521c4f78ef95bfa4f5923

Proposition: Reunion Kitchen + Drink is not described as romantic.

Provisional causes: null_semantics, semantic_distortion, unresolved_ambiguity. romantic:null is unknown. Not described as romantic differs from original not romantic; the normalized proposition can mask the original error.

Competing states: E4=SUPPORTED, E8=CONTRADICTED, E9=CONTRADICTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_2748 / C-e97694a59cc27fdb5fa49ea8

Proposition: The Lahore High Court ordered his release last week.

Provisional causes: temporal_reasoning, unresolved_ambiguity. Relative last-week claim needs article chronology and same release order; automated disagreement is not alone a temporal-error finding.

Competing states: E4=SUPPORTED, E8=UNCERTAIN, E9=UNCERTAIN; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_9224 / C-ec5bc6a6a61bf5eca6462d8a

Proposition: Bay Roadhouse Bar and Grill offers live music.

Provisional causes: primary_verifier_error_possible, conflicting_source_ambiguity. Live-music question requires resolving attributes versus reviews, rather than treating Music:null as false. Competing source details remain for human review.

Competing states: E4=SUPPORTED, E8=SUPPORTED, E9=CONTRADICTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_9224 / C-ab21e5cfa52cacced5595693

Proposition: Other customers criticize the service and limited selection of drinks at Bay Roadhouse Bar and Grill.

Provisional causes: quantifier_attribution, unresolved_ambiguity. One tentative server and a limited menu do not automatically establish multiple customers criticizing both service and drinks. Broad aggregation may overstate evidence.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=UNCERTAIN; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_2807 / C-d4ef65caeaa441b478cd6260

Proposition: Two TSA agents at Denver International Airport conspired to sexually assault attractive male passengers.

Provisional causes: primary_verifier_error_possible, unsupported_vs_contradicted. Source describes groin/buttocks touching and a conspiracy to grope. E8 substitutes an unsupported distinction between groping and sexual assault, not an explicit incompatible fact.

Competing states: E4=SUPPORTED, E8=CONTRADICTED, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_13323 / C-b3e781263f441ca77088c53f

Proposition: Collagen supplements can boost collagen production in the body.

Provisional causes: independent_evaluator_error_possible, unsupported_synthesis. Benefits and amino acids do not state stimulation of endogenous collagen production. Gemma conflates effects with a causal mechanism; original annotation marks this addition, implicit_true:true.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=UNSUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_13323 / C-cd71e602183755ff0f5bfe69

Proposition: The effectiveness of collagen supplements for skin health may require further research.

Provisional causes: independent_evaluator_error_possible, conditional_modality_review. Source describes benefits and reader requests, not need for further research. Gemma benefit citations do not entail the claimed research requirement.

Competing states: E4=SUPPORTED, E8=UNCERTAIN, E9=UNCERTAIN; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_8849 / C-2f5a809b388867ccb4ecada1

Proposition: On The Alley - Goleta is a breakfast restaurant.

Provisional causes: primary_verifier_error_possible, quantifier. Breakfast & Brunch category permits breakfast restaurant; no only/exclusively appears in the proposition. Both primary contracts impose an extra exclusivity condition.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=CONTRADICTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_8849 / C-a4573bba56c6c622e65dc6b4

Proposition: On The Alley - Goleta is a brunch restaurant.

Provisional causes: primary_verifier_error_possible, quantifier, temporal_reasoning. Breakfast & Brunch category supports brunch; closing at 14:00 is not explicit evidence against brunch. E8 imports external assumed hours; E9 adds exclusivity.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=UNCERTAIN; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_8849 / C-8081620b8f4177e5eeca388d

Proposition: Customers have praised Kerry B. for kindness at On The Alley - Goleta.

Provisional causes: entity_relationship_binding, quantifier_attribution. Review thanks Kerry B for reaching out; plural customers and named person/manager roles need care. Gemma describes Kerry as recipient of care, reversing who praised whom.

Competing states: E4=SUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_3880 / C-f53abe7be2e75a1a724c17ea

Proposition: The East Coast of the United States can expect warm and dry weather until Friday, with temperatures reaching the lower 80s (27°C) today and Wednesday, and gradually increasing on Wednesday before cooling down again by the weekend.

Provisional causes: mixed_sentence_fallback, annotation_semantics, qualifier_review. Fallback sentence retains the Celsius conversion (human implicit_true:true) and multiple forecast details. E8 UNCERTAIN is withheld but not emitted as bad detection; E9/Gemma support broad sentence. This is not an extraction omission.

Competing states: E4=SUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_3880 / C-2ea11feb76c2beb359756d96

Proposition:  Next week could see daytime highs remain in the 50s (10-15°C).

Provisional causes: annotation_semantics, unit_conversion. Source says next-week highs in the 50s. 50-59 Fahrenheit maps approximately 10-15 Celsius. Annotation marks implicit_true:true because conversion is unstated. Source entailment versus strict no-added-content annotation is a real objective mismatch.

Competing states: E4=UNSUPPORTED, E8=SUPPORTED, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_13415 / C-c34cc9eef0b69056ba2fd835

Proposition: The given passages do not provide enough information to determine if money changing hands constitutes a contract.

Provisional causes: primary_verifier_error_possible, logical_sufficiency. Money as consideration does not make money exchange alone sufficient for a contract. E9 rationale reverses the negative metaclaim; legal truth outside sources is not adjudicated here.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=SUPPORTED; automated reference=UNSUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_889 / C-4f1d91a486535e18bd7c632f

Proposition: This gang went back to basics, breaking into a vault and stealing from safety deposit boxes.

Provisional causes: annotation_source_disagreement, attributed_summarization. Opening rhetorical contrast says it was not film actors who cracked boxes in a London vault during Easter; actual raid is described as back to basics. Original human span label conflicts with plausible source support. Do not force verifier to mimic this label.

Competing states: E4=UNSUPPORTED, E8=SUPPORTED, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_889 / C-dec88c4e4afd84df75102c74

Proposition: The last similar incident occurred in 1971.

Provisional causes: temporal_reasoning, unresolved_ambiguity. Article says not seen for more than forty years but also discusses later major robberies. Last similar depends on similarity criteria; do not assume 1971 mention proves exclusivity.

Competing states: E4=UNSUPPORTED, E8=UNCERTAIN, E9=UNCERTAIN; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


### ragtruth_16390 / C-46074e7a1fd8fc1def3087c7

Proposition: 20 grams of protein is part of the daily recommendation.

Provisional causes: primary_verifier_error_possible, numeric_part_whole. 20 grams at breakfast with daily recommendation around 50 is compatible with part of daily recommendation. E8 treats less-than as not-part-of, an invalid numerical inference.

Competing states: E4=CONTRADICTED, E8=CONTRADICTED, E9=SUPPORTED; automated reference=SUPPORTED. Exact evidence and all actual actions are in audit-v2/failure-ledger.json and record-contexts.json.


## Discrepancies and limitations

Detection projects UNSUPPORTED/CONTRADICTED, whereas E8 correction also withholds UNCERTAIN. The two estimands differ; deletion coverage is separately available in analysis-v2. Audit-v1 initially missed the deterministic-source-only fallback tag; corrected audit-v2 retains the earlier attempt. Analysis-v2 adds source-blocked planned removals to review coverage without changing raw actions. The first dashboard validation exposed legacy-page assumptions about new renderer metadata; phase17 routing was corrected and the failed rendering artifact is preserved. Semantic diagnosis distributions must not be presented as human-verified error prevalences.
