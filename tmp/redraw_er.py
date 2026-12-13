from PIL import Image,ImageDraw,ImageFont
p='tmp/report_build/er.png'; im=Image.new('RGB',(1500,980),'white');d=ImageDraw.Draw(im);F=lambda n,b=False:ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf' if b else r'C:\Windows\Fonts\arial.ttf',n);nav=(24,51,84);edge=(86,117,150);blue=(226,238,249);ink=(35,43,52)
d.text((30,20),'MÔ HÌNH DỮ LIỆU NGHIỆP VỤ (RÚT GỌN)',font=F(30,True),fill=nav)
def arr(a,b):
 import math
 d.line([a,b],fill=edge,width=4);ang=math.atan2(b[1]-a[1],b[0]-a[0]);
 for q in (2.55,-2.55):d.line([b,(b[0]+16*math.cos(ang+q),b[1]+16*math.sin(ang+q))],fill=edge,width=4)
def box(r,title,sub):
 x1,y1,x2,y2=r;d.rounded_rectangle(r,16,fill=blue,outline=edge,width=4);d.text((x1+15,y1+14),title,font=F(23,True),fill=nav)
 for i,line in enumerate(sub.split('\n')):d.text((x1+15,y1+50+i*28),line,font=F(17),fill=ink)
# links route between boxes, without direct owner line crossing ACCOUNT
for a,b in [((400,250),(560,250)),((900,250),(1080,250)),((250,350),(250,520)),((400,650),(560,650)),((900,650),(1080,650)),((1240,380),(1240,520)),((730,770),(730,820))]:arr(a,b)
box((60,150,400,350),'CUSTOMER','customer_id (PK) · phone\nKYC');box((560,150,900,350),'ACCOUNT','account_id (PK)\ncustomer_id (FK) · balance');box((1080,140,1440,380),'TRANSACTION','tx_id (PK) · owner_id (FK)\nstatus · amount · created_at');box((60,520,400,770),'TICKET','ticket_id (PK)\ncustomer_id · tx_id (FK)\ncategory · state');box((560,520,900,770),'PROPOSAL / APPROVAL','proposal_id (PK)\nticket_id · amount · status\napproval_chain');box((1080,520,1440,770),'LEDGER_ENTRY','entry_id (PK) · journal_id\naccount_id (FK) · tx_id\nDEBIT / CREDIT');box((560,820,900,950),'CONVERSATION','conversation_id (PK)\nticket_id · phase')
for xy,s in [((425,220),'1 - n'),((925,220),'1 - n'),((180,420),'1 - n'),((425,620),'1 - 0..n'),((930,620),'proposal'),((1260,420),'1 - n'),((750,785),'0..1')]:d.text(xy,s,font=F(15),fill=(86,101,117))
im.save(p)
