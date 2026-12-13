import json,re
from pathlib import Path
from collections import Counter
p=Path('data/corpus/resolvepay_policy_qa_week2.json'); d=json.loads(p.read_text(encoding='utf-8'))
policy=(Path('data/policies.yaml').read_text(encoding='utf-8'))
codes=set(re.findall(r'(?m)^  clause_code: "([^"]+)"',policy))
assert d['case_count']==30 and len(d['cases'])==30
assert all(x['expected_clause_code'] in codes for x in d['cases'] if x['expected_clause_code'])
assert sum(x['expected_abstention'] for x in d['cases'])==1
assert all(Path(x['source_file']).exists() for x in d['cases'] if x['source_file'])
print('30 policy QA items valid; clause references resolve; one abstention case.')
