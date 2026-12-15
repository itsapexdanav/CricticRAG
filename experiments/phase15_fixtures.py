"""Authored synthetic engineering cases, never human benchmark annotations."""
CASES=[
 ('entailment','Acme was founded in 2010.','Acme was founded in 2010.','SUPPORTED'),
 ('contradiction','Acme was founded in 2010.','Acme was founded in 1998.','CONTRADICTED'),
 ('neutral','Acme sells storage.','Acme employs 20 people.','UNSUPPORTED'),
 ('numerical','Revenue was $5 million in 2020.','Revenue was $8 million in 2020.','CONTRADICTED'),
 ('negation','The fund does not charge an exit fee.','The fund charges an exit fee.','CONTRADICTED'),
 ('entity_mismatch','Acme has 20 staff. Beta has 5 staff.','Beta has 20 staff.','CONTRADICTED'),
 ('conditional','If profits increase, the board may pay a dividend.','The board paid a dividend.','UNSUPPORTED'),
 ('financial','Equity equals assets minus liabilities.','Equity is the residual after subtracting liabilities from assets.','SUPPORTED'),
 ('irrelevant','Bananas are yellow.','Acme has 20 staff.','UNSUPPORTED'),
 ('multi_document','Acme owns Beta.\n\nBeta is located in Paris.','Acme owns a company located in Paris.','SUPPORTED'),
 ('qualified','Some funds may charge fees.','All funds charge fees.','UNSUPPORTED'),
 ('temporal','Revenue was $5 million in 2020 and $8 million in 2021.','Revenue was $5 million in 2021.','CONTRADICTED'),
 ('neutral_distractor','Acme was founded in 2010.\n\nOranges contain vitamin C.','Acme was founded in 2010.','SUPPORTED'),
 ('conflicting_sources','Source A says Acme was founded in 2010. Source B says Acme was founded in 1998.','Acme was founded in 2010.','UNCERTAIN'),
]

EXTRACTION_CASES=[
 ('numbers_units','In 2020 Acme earned $5 million and employed 20 people.', ['2020','5','million','20'],2),
 ('negation','Acme does not charge an exit fee.', ['not','exit','fee'],1),
 ('conditional','If profits increase, Acme may pay a dividend.', ['if','may'],1),
 ('quantifier','Some funds charge fees, but not all funds do.', ['some','not','all'],1),
 ('entities','Acme owns Beta, and Beta is located in Paris.', ['Acme','Beta','Paris'],2),
 ('temporal','Acme had 20 staff in 2020 and 25 staff in 2021.', ['20','2020','25','2021'],2),
]
