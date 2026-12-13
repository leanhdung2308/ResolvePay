import json
from pathlib import Path
for name in ['data/corpus/r2_decision_corpus.json','data/corpus/r1_nlu_corpus.json']:
 d=json.loads(Path(name).read_text(encoding='utf-8')); print('\n',name); print(json.dumps(d['cases'][0],ensure_ascii=False,indent=2)[:2000])
