from docx import Document
p=r'D:\Downloads\Lộ trình.docx'
d=Document(p)
for x in d.paragraphs:
    if x.text.strip(): print(x.text)
for i,t in enumerate(d.tables,1):
    print(f'\nTABLE {i}')
    for row in t.rows:
        print(' | '.join(c.text.replace('\n',' / ') for c in row.cells))
