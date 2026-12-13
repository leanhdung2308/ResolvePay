from pathlib import Path
for s in ['README.md','.env.example','docs/README.md','frontend/README.md','docs/01-nen-tang/01-pham-vi-va-moc-phat-trien.md','docs/gate_02/README.md','src/services/rag_service.py','data/corpus/resolvepay_policy_qa_week2.json']:
 p=Path(s); b=p.read_bytes(); print(s, 'BOM' if b.startswith(b'\xef\xbb\xbf') else 'no BOM')
