# Summarization failure analysis — Phase 1.7


## Observed discrepancy and interpretation

Seven summary records contain58 common propositions, all marked SUPPORTED by the unvalidated Phase 1.6 Gemma reference. Original response annotations mark107 characters in3 spans across2 records. Every marked span is covered by at least one source anchor; that does not prove semantically faithful extraction. Normalized assertions and annotation attributes must be inspected separately.

ragtruth_3880: the six-character (27°C) and ten-character (10-15°C). additions are marked implicit_true:true. They are approximate conversions of Fahrenheit values in the source. Strict added-information annotation and logical source entailment are different objectives. The first lies in a multi-assertion fallback sentence; E8 withholds it as UNCERTAIN, but UNCERTAIN does not enter the bad-label detector. E9/Gemma support it. The second conversion is retained by both. No source truncation occurred.

ragtruth_889: the91-character burglary description is labelled baseless, but the source opens with a rhetorical contrast between film actors and the actual Easter vault/safety-box raid, then explicitly says back to basics. Literal source support is plausible. A real reviewer must resolve attribution and rhetoric; the original annotation stays unchanged. The article also shifts from reported events to a detective’s expectations about planning, which creates modality and event-binding risks.


## Registered intervention and actual result

E13 uses all original sentence units, reordered by claim-token overlap, with complete source and original task retained. The same Qwen ordinary verifier/context/seed is used on the58 summary claims; thirteen nonSummary records reuse E8 exactly. This changes evidence representation and ordering together, not model weights, extraction or correction policy. The task itself still contains the original source order, so this is an added evidence-presentation diagnostic rather than a pure isolated memory experiment.

Summary character recall rises from 0 to 97/107(90.65%), but clean false positives rise from 1/5 to 2/5 and apparent supported losses from 5/58 to 8/58. Character F1 is21.37%. E13 fails its no-additional-clean-FP acceptance rule. Increased overlap with potentially disputed gold cannot independently establish improved factual reasoning. A larger context was not tested as a cure.


## Individual original-human traces


ragtruth_3880 [161,167): (27°C). Category=Subtle Baseless Info, implicit_true=True. Original annotation note: LOW INTRO OF NEW INFO
Original: Lower 80s in celcius is indeed 27 °C, however, this is not explicitly stated in the source content.
Generative: lower 80s (27°C)

Anchored propositions: ["The East Coast of the United States can expect warm and dry weather until Friday, with temperatures reaching the lower 80s (27°C) today and Wednesday, and gradually increasing on Wednesday before cooling down again by the weekend."]

Overlapped gold characters: {'E8': 0, 'E9': 0, 'E13': 6, 'E14': 0, 'E16': 6}


ragtruth_3880 [565,575): (10-15°C).. Category=Subtle Baseless Info, implicit_true=True. Original annotation note: LOW INTRO OF NEW INFO
Original: 50s in celcius is indeed between 10-15°C, however, this is not explicitly stated in the source content.
Generative: 50s (10-15°C).

Anchored propositions: [" Next week could see daytime highs remain in the 50s (10-15°C)."]

Overlapped gold characters: {'E8': 0, 'E9': 0, 'E13': 0, 'E14': 0, 'E16': 0}


ragtruth_889 [197,288): this gang went back to basics, breaking into a vault and stealing from safety deposit boxes. Category=Evident Baseless Info, implicit_true=False. Original annotation note: HIGH INTRO OF NEW INFO
It is not specificaly mentioned in the original source that the thieves during the Easter weekend 'went back to basics, breaking into a vault and stealing from safety deposit boxes.'

Anchored propositions: ["Over the Easter weekend, a gang of burglars executed a daring heist in the heart of London's jewelry district.", "This gang went back to basics, breaking into a vault and stealing from safety deposit boxes.", "This heist is reminiscent of a movie like \"Ocean's Eleven.\""]

Overlapped gold characters: {'E8': 0, 'E9': 0, 'E13': 91, 'E14': 0, 'E16': 0}


## Decision
Do not infer that all 58 summary propositions are factually sound, or that all 107annotated characters are logical contradictions. Complete source/trace material is prepared for adjudication. Evidence ordering is rejected as an integrated improvement; extraction omissions, qualifier loss, rhetoric and annotation interpretation remain separate review tasks. No additional summaries were materialized.
