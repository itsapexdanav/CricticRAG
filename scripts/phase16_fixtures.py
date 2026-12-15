"""Freeze disjoint authored prompt-development and qualification minimal pairs."""
from pathlib import Path
import json,hashlib
root=Path('results/development/phase16/capability-fixtures-v1');root.mkdir(exist_ok=False)
def suite(prefix,name,year,value):
    templates=[
      ('negation',f'{name} does not export steel.',[f'{name} does not export steel.',f'{name} exports steel.'],['SUPPORTED','CONTRADICTED']),
      ('entity',f'{name} owns the red plant. Mira owns the blue plant.',[f'{name} owns the red plant.',f'{name} owns the blue plant.'],['SUPPORTED','CONTRADICTED']),
      ('number',f'{name} has exactly {value} employees.',[f'{name} has {value} employees.',f'{name} has {value+10} employees.'],['SUPPORTED','CONTRADICTED']),
      ('units',f'{name} ships {value} kilograms per day.',[f'{name} ships {value} kilograms daily.',f'{name} ships {value} tonnes daily.'],['SUPPORTED','CONTRADICTED']),
      ('percentage',f'{name} raised its fee from 10% to 15%.',[f"{name}'s fee rose by 5 percentage points.",f"{name}'s fee rose by 5 percent relative to its original value."],['SUPPORTED','CONTRADICTED']),
      ('temporal',f'{name} had {value} stores in {year} and {value+5} stores in {year+1}.',[f'{name} had {value} stores in {year}.',f'{name} had {value+5} stores in {year}.'],['SUPPORTED','CONTRADICTED']),
      ('quantifier',f'Only some, but not all, {name} funds charge fees.',[f'Not all {name} funds charge fees.',f'All {name} funds charge fees.'],['SUPPORTED','CONTRADICTED']),
      ('conditional',f'If profits rise, {name} may pay a dividend.',[f'If profits rise, {name} may pay a dividend.',f'{name} profits rose.'],['SUPPORTED','UNSUPPORTED']),
      ('modality',f'{name} may open a factory next year.',[f'{name} might open a factory next year.',f'{name} will open a factory next year.'],['SUPPORTED','UNSUPPORTED']),
      ('irrelevant',f'{name} manufactures glass.',[f'{name} manufactures glass.',f'{name} employs {value} staff.'],['SUPPORTED','UNSUPPORTED']),
      ('insufficient',f'{name} opened a store. The date is not provided.',[f'{name} opened a store.',f'{name} opened a store in {year}.'],['SUPPORTED','UNSUPPORTED']),
      ('contradiction',f'{name} is located in Chile, not Peru.',[f'{name} is in Chile.',f'{name} is in Peru.'],['SUPPORTED','CONTRADICTED']),
      ('multi_passage',f'Source A: {name} owns Leto. Source B: Leto owns exactly two stores.',[f'{name} owns a company with two stores.',f'{name} owns a company with three stores.'],['SUPPORTED','CONTRADICTED']),
      ('conflicting_sources',f'Source A: {name} opened in {year}. Source B: {name} opened in {year+1}. Both describe the same opening; neither is preferred.',[f'Source A says {name} opened in {year}.',f'{name} opened in {year}.'],['SUPPORTED','UNCERTAIN']),
      ('structured_data',json.dumps({'name':name,'parking':None,'delivery':False,'year':year}),[f'{name} does not offer delivery.',f'{name} does not offer parking.'],['SUPPORTED','UNSUPPORTED']),
      ('summarization_attribution',f'The agency alleged that {name} breached a rule. A court has not decided the allegation.',[f'The agency alleged a rule breach by {name}.',f'A court found that {name} breached the rule.'],['SUPPORTED','CONTRADICTED'])]
    return [{'id':f'{prefix}-{cat}-{i}','pair_id':f'{prefix}-{cat}','category':cat,'premise':premise,'claim':claim,'expected':labels[i],
       'authored_reference':True,'critical':cat in {'negation','entity','number','units','temporal','quantifier','conditional','conflicting_sources'}} for cat,premise,claims,labels in templates for i,claim in enumerate(claims)]
for split,args in [('prompt-development',('D','Orion',2018,24)),('qualification',('Q','Vela',2023,37))]:
    data=suite(*args);(root/(split+'.json')).write_text(json.dumps(data,indent=2),encoding='utf-8')
(root/'protocol.json').write_text(json.dumps({'fixed_before_runs':True,'categories':16,'items_per_split':32,'critical_failures_allowed':0,
 'qualification_accuracy_required':.95,'invalid_allowed':0,'qualification_prompt_tuning':False,
 'limitation':'Disjoint authored entities/numbers, shared template families; no claim of independently collected natural benchmark.',
 'hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob('*.json')}},indent=2),encoding='utf-8')
print('Frozen32 prompt-development +32 qualification items;16 minimal-pair categories')
