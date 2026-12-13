from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ps=sorted(Path('tmp/report_render').glob('page-*.png'),key=lambda p:int(p.stem.split('-')[1]))
thumb_w=360; gap=18; cap=30; cols=4; rows=(len(ps)+cols-1)//cols
sheet=Image.new('RGB',(cols*(thumb_w+gap)+gap,rows*(int(thumb_w*1.414)+cap+gap)+gap),'#e7ebef')
d=ImageDraw.Draw(sheet)
for i,p in enumerate(ps):
 im=Image.open(p).convert('RGB'); im.thumbnail((thumb_w,int(thumb_w*1.414)))
 x=gap+(i%cols)*(thumb_w+gap); y=gap+(i//cols)*(int(thumb_w*1.414)+cap+gap)
 sheet.paste(im,(x,y+cap)); d.text((x,y),f'Page {i+1}',fill='#17385d')
sheet.save('tmp/report_render/contact.png')
