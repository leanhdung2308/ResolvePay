import json
from pathlib import Path
for n in ['data/corpus/r1_nlu_corpus.json','data/corpus/r2_decision_corpus.json']:
 d=json.loads(Path(n).read_text(encoding='utf-8')); print(n,d.get('case_count'),len(d.get('cases',[])))
