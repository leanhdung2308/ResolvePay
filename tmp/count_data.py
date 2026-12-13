import json
from pathlib import Path
p=Path('data/seed_transactions.json'); x=json.loads(p.read_text(encoding='utf-8')); print('accounts',len(x.get('accounts',[])),'transactions',len(x.get('transactions',[])))
for p in [Path('eval/corpus/r1_nlu_cases.json'),Path('eval/corpus/r2_decision_cases.json'),Path('data/policies.yaml')]:
 print(p, p.exists(), p.stat().st_size if p.exists() else 0)
