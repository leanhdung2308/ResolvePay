import re
from pathlib import Path
s=Path('data/policies.yaml').read_text(encoding='utf-8')
blocks=re.split(r'(?m)^- policy_id:',s)[1:]
print('policies',len(blocks))
for b in blocks:
 def f(k):
  m=re.search(rf'(?m)^\s*{k}:\s*(.+)$',b); return m.group(1).strip().strip('"') if m else ''
 print(f('clause_code'),'|',f('source_ref'),'|',f('source_doc'),'|',f('citation_customer'))
