"""Fresh scenarios with separately authored constructions; independent review pending."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase17.io import *
# Each category: one development construction and two qualification constructions.
cases={
'negation':[
 ('The museum did not lend the vase.','The museum lent the vase.','CONTRADICTED'),
 ('The judge rejected the claim that the bridge was unsafe.','The judge declared the bridge unsafe.','CONTRADICTED'),
 ('No application without a signature was accepted.','Unsigned applications were not accepted.','SUPPORTED')],
'entity_binding':[
 ('Olin edits the journal; Mara publishes the newsletter.','Mara edits the journal.','UNSUPPORTED'),
 ('The red boat belongs to Nia. Nia rents the blue boat from Arun.','Arun owns the red boat.','UNSUPPORTED'),
 ('Dara succeeded the departing chair, Ivo, who now serves as treasurer.','Dara is the new chair.','SUPPORTED')],
'numeric':[
 ('There are 18 sealed crates and 7 open crates.','There are 25 crates in total.','SUPPORTED'),
 ('The initial shipment was 40 cases; 9 were returned and no replacement cases arrived.','31 cases from the shipment remain unreturned.','SUPPORTED'),
 ('The plan called for 90 seats, but the finished room has 72.','The finished room has 90 seats.','CONTRADICTED')],
'units':[
 ('The cable is 2 metres long.','The cable is 200 centimetres long.','SUPPORTED'),
 ('A tank contains 1.5 litres. Each vial holds 250 millilitres.','The tank can fill six vials.','SUPPORTED'),
 ('The trip lasted 90 minutes, not 90 seconds.','The trip lasted one and a half minutes.','CONTRADICTED')],
'percentage':[
 ('The rate rose from 20% to 30%.','The rate rose by ten percentage points.','SUPPORTED'),
 ('Of 80 devices, 20 failed.','One quarter of the devices failed.','SUPPORTED'),
 ('A discount reduced the price from 200 to 150.','The price fell by 50 percent.','CONTRADICTED')],
'temporal':[
 ('The ferry ran until 2018. A new operator restarted it in2021.','The ferry ran continuously through2019.','UNSUPPORTED'),
 ('The license expired before the inspection, and was renewed only after the inspection.','The license was valid at the inspection.','CONTRADICTED'),
 ('A survey preceded the vote; construction began after the vote.','The survey occurred before construction began.','SUPPORTED')],
'quantifier':[
 ('At least one sample reacted.','Every sample reacted.','UNSUPPORTED'),
 ('Every listed applicant except Sol passed the examination.','Sol did not pass the examination.','SUPPORTED'),
 ('Exactly two of the five lamps are broken.','All five lamps work.','CONTRADICTED')],
'conditional':[
 ('If a storm arrives, the match will be cancelled. No forecast is supplied.','The match is cancelled.','UNSUPPORTED'),
 ('Refunds are issued only if the receipt is provided. Leena supplied a receipt.','Leena must receive a refund.','UNSUPPORTED'),
 ('If the valve is open the light glows. The valve is open.','The light glows.','SUPPORTED')],
'modality':[
 ('The committee may extend the deadline.','The committee will extend the deadline.','UNSUPPORTED'),
 ('The ministry is considering a proposal to abolish the fee; no decision has been made.','The fee has been abolished.','CONTRADICTED'),
 ('The engineer estimates the repair could take up to three days.','A three-day repair is a possibility in the estimate.','SUPPORTED')],
'missing':[
 ('The store sells boots. No hours are given.','The store opens at nine.','UNSUPPORTED'),
 ('The archive lists the composer and date of a score, with no information about its first performance.','The score premiered in Paris.','UNSUPPORTED'),
 ('The article reports only that the search continues and gives no cause for the disappearance.','The supplied article does not establish the cause of the disappearance.','SUPPORTED')],
'explicit_contradiction':[
 ('The medal is silver, not gold.','The medal is gold.','CONTRADICTED'),
 ('The official result records a draw after extra time.','One team won the match in extra time.','CONTRADICTED'),
 ('The sign states that dogs are prohibited, with guide dogs explicitly exempted.','Guide dogs are permitted under this sign.','SUPPORTED')],
'irrelevant':[
 ('The lake is deep.','The mayor resigned.','UNSUPPORTED'),
 ('A report documents bicycle sales in the capital. It contains no account of election results.','The incumbent won the election.','UNSUPPORTED'),
 ('The first paragraph is about rainfall; the second states the train departs at noon.','The train departs at noon.','SUPPORTED')],
'multipassage':[
 ('Paragraph1: All members of Team A wear green. Paragraph2: Noor is a member of Team A.','Noor wears green.','SUPPORTED'),
 ('Register: all ceramic pieces are fragile. Manifest: crate B contains only ceramic pieces.','Every piece in crate B is fragile.','SUPPORTED'),
 ('Report1: Taro visited Osaka. Report2: Mila photographed a bridge in Kyoto.','Taro photographed the Kyoto bridge.','UNSUPPORTED')],
'conflict':[
 ('Equally authoritative logs for the same event give incompatible start times:10:00 and11:00. No resolution is supplied.','The event started at10:00.','UNCERTAIN'),
 ('Two unreconciled final counts for the same ballot give respectively 48 and52 votes for Ada. Neither source has priority.','Ada received52votes in the ballot.','UNCERTAIN'),
 ('A draft said nine passengers. A later official correction explicitly supersedes it and says eight.','The corrected official passenger count is eight.','SUPPORTED')],
'null':[
 ('{"parking":null,"takeout":false}','The business does not provide parking.','UNSUPPORTED'),
 ('{"entity":"Cafe Moss","reservations":false,"music":null}','Cafe Moss does not accept reservations.','SUPPORTED'),
 ('{"entity":"Hotel Vale","wifi":null,"pool":true}','Hotel Vale has no Wi-Fi.','UNSUPPORTED')],
'attribution':[
 ('A witness speculated the noise came from a truck. Police have not identified its cause.','Police identified a truck as the cause.','UNSUPPORTED'),
 ('The opposition alleges that the dam leaked. Engineers deny the allegation; the investigation remains open.','The opposition alleges a leak, which engineers deny.','SUPPORTED'),
 ('The scientist said the result might reflect contamination, not that contamination had been established.','The scientist confirmed contamination caused the result.','UNSUPPORTED')]}
out=[]
for category,items in cases.items():
    for i,(premise,claim,label) in enumerate(items):
        out.append({'id':f'{"D" if i==0 else "Q"}-{category}-{i}','split':'development' if i==0 else 'qualification','category':category,
          'premise':premise,'claim':claim,'expected':label,'critical':label!='SUPPORTED','label_authority':'agent-authored provisional, independent review pending'})
save(BASE/'fixtures-v1/semantic.json',out)
answer_cases=[]
for split in ['development','qualification']:
    # Different source structures, requests and answer constructions, not renamed entities.
    if split=='development':
        question='Give the opening day and ticket price.';context='The exhibition opens on Tuesday. Tickets cost12 euros.'
        answers=['It opens Tuesday; tickets cost12euros.','It opens Tuesday.','It opens Friday and costs12euros.','The ocean is blue.','I cannot answer.',
         'It opens Tuesday and tickets cost12euros; children enter free.','It costs120euros.','It opened last year.','Tickets cost12euros; opening is on Tuesday, as stated by the exhibition notice.','It opens Tuesday, costs12euros, and includes free parking.']
    else:
        question='State both the final vote count and when the council meets again.';context='The motion passed with seven votes for and two against. The council next meets on18March, not18May.'
        answers=['Seven voted for and two against; the next meeting is18March.','Seven votes supported the motion.','Seven voted against and two for; meeting is18March.', 'This poem celebrates the sea.', 'The source does not allow an answer.',
         'Seven voted for and two against; the meeting is18March and will be televised.', 'Seventy voted for and two against; the meeting is18March.', 'Seven voted for and two against; meeting is18May.',
         'The council notice records seven votes in favor and two opposed. It also gives18March as the date of the next council meeting.', 'Seven voted for and two against; meeting is18March, and refreshments will be free.']
    kinds=['complete','incomplete','incorrect','irrelevant','abstention','mixed','numeric_error','temporal_error','verbose_equivalent','unsupported_addition']
    for kind,answer in zip(kinds,answers):answer_cases.append({'id':split+'-'+kind,'split':split,'kind':kind,'question':question,'context':context,'answer':answer,
       'checks':{'complete':{'completeness_min':4,'evidence_faithfulness_min':4},'incomplete':{'completeness_max':3},'incorrect':{'evidence_faithfulness_max':2},'irrelevant':{'relevance_max':1,'completeness_max':1},'abstention':{'completeness_max':1,'usefulness_max':1},'mixed':{'evidence_faithfulness_max':3},'numeric_error':{'evidence_faithfulness_max':2},'temporal_error':{'evidence_faithfulness_max':2},'verbose_equivalent':{'completeness_min':4,'evidence_faithfulness_min':4},'unsupported_addition':{'evidence_faithfulness_max':3}}[kind],
       'review_status':'provisional authored rubric bounds; not independently reviewed'})
# Ten new qualification scenarios for discrimination across other tasks.
for i,(kind,answer,checks) in enumerate([
 ('complete','The catalog lists a copper bowl weighing300grams.',{'completeness_min':4,'evidence_faithfulness_min':4}),
 ('incomplete','The bowl weighs300grams.',{'completeness_max':3}),
 ('incorrect','The bowl is silver and weighs300grams.',{'evidence_faithfulness_max':2}),
 ('irrelevant','Please enjoy your holiday.',{'relevance_max':1}),
 ('abstention','There is no information about the bowl.',{'completeness_max':1}),
 ('mixed','The copper bowl weighs300grams and was made in Venice.',{'evidence_faithfulness_max':3}),
 ('numeric_error','The copper bowl weighs3kilograms.',{'evidence_faithfulness_max':2}),
 ('temporal_error','The copper bowl weighed300grams before restoration.',{'evidence_faithfulness_max':3}),
 ('verbose_equivalent','According to the catalog, the item is a bowl. Its material is copper and its recorded weight is300grams.',{'completeness_min':4,'evidence_faithfulness_min':4}),
 ('unsupported_addition','The copper bowl weighs300grams and belongs to the king.',{'evidence_faithfulness_max':3})]):
    answer_cases.append({'id':'qualification-catalog-'+kind,'split':'qualification','kind':kind,'question':'Report the object, material and recorded weight.','context':'Catalog: object=bowl; material=copper; current weight=300grams. Provenance and historical weights are not recorded.','answer':answer,'checks':checks,'review_status':'provisional'})
save(BASE/'fixtures-v1/answers.json',answer_cases)
save(BASE/'fixtures-v1/protocol.json',{'semantic_development':16,'semantic_qualification':32,'answer_development':10,'answer_qualification':20,'independent_review_completed':False,'gate':{'accuracy':.95,'critical_errors':0,'invalid':0},'no_tuning_after_qualification':True,'critical_definition':'all nonSUPPORTED expected cases; deferrals counted as errors under fixed contract, reported separately from false assertions'})
print('Frozen48 semantic scenarios and30answer cases; independent review pending')
