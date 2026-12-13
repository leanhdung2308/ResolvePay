from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
W,H=2400,1450
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
F='C:/Windows/Fonts/segoeui.ttf'; FB='C:/Windows/Fonts/segoeuib.ttf'
def f(s,b=False): return ImageFont.truetype(FB if b else F,s)
navy='#123B5D'; blue='#2D8FC9'; pale='#D9F1FF'; green='#E3F2E6'; greenline='#579467'; red='#C65B50'; redfill='#FBE5E2'; amber='#C9892E'; amberfill='#FFF0CE'; ink='#45545F'
d.text((W//2,28),'BIỂU ĐỒ TRẠNG THÁI TICKET KHIẾU NẠI (RÚT GỌN)',font=f(32,True),fill=navy,anchor='mt')
# boxes centers
nodes={
'NEW':(170,300,'NEW','Tiếp nhận'), 'VERIFY':(520,300,'VERIFYING_IDENTITY','Xác minh'), 'INV':(870,300,'INVESTIGATING','Điều tra'), 'PROP':(1220,300,'PROPOSED','Đề xuất'), 'PEND':(1570,300,'PENDING_APPROVAL','Chờ duyệt'), 'APP':(1920,300,'APPROVED','Đã duyệt'), 'EXEC':(1920,650,'EXECUTING','Đang hoàn tiền'), 'DONE':(1920,1000,'EXECUTED','Đã hoàn tiền'), 'CLOSED':(1920,1280,'CLOSED','Đóng hồ sơ'),
'WAIT':(870,650,'AWAITING_PARTNER','Chờ đối tác'), 'REJ':(1570,650,'REJECTED','Bị từ chối'), 'FAIL':(1570,1000,'EXECUTION_FAILED','Lỗi thực thi')}
BW,BH=280,86

def box(k,color=pale,stroke=blue):
 x,y,title,sub=nodes[k]; d.rounded_rectangle((x-BW//2,y-BH//2,x+BW//2,y+BH//2),radius=14,fill=color,outline=stroke,width=3); d.line((x-BW//2,y-7,x+BW//2,y-7),fill=stroke,width=2); d.text((x,y-22),title,font=f(16,True),fill=navy,anchor='mm'); d.text((x,y+21),sub,font=f(16),fill=ink,anchor='mm')
def edge(points,label=None,color=ink,lxy=None):
 d.line(points,fill=color,width=4,joint='curve'); a,b=points[-2],points[-1]; dx=b[0]-a[0];dy=b[1]-a[1]
 if abs(dx)>abs(dy):
  sg=1 if dx>0 else -1; tri=[b,(b[0]-14*sg,b[1]-9),(b[0]-14*sg,b[1]+9)]
 else:
  sg=1 if dy>0 else -1; tri=[b,(b[0]-9,b[1]-14*sg),(b[0]+9,b[1]-14*sg)]
 d.polygon(tri,fill=color)
 if label:
  if lxy is None:lxy=((a[0]+b[0])//2,(a[1]+b[1])//2-15)
  bb=d.textbbox(lxy,label,font=f(15,True),anchor='mm'); d.rounded_rectangle((bb[0]-6,bb[1]-3,bb[2]+6,bb[3]+3),radius=5,fill='white');d.text(lxy,label,font=f(15,True),fill=color,anchor='mm')
def L(k):x,y,*_=nodes[k];return(x-BW//2,y)
def R(k):x,y,*_=nodes[k];return(x+BW//2,y)
def T(k):x,y,*_=nodes[k];return(x,y-BH//2)
def B(k):x,y,*_=nodes[k];return(x,y+BH//2)
# initial node
im0=(35,292,51,308);d.ellipse(im0,fill='#151A1F');edge([(51,300),L('NEW')])
# main path
for a,b in [('NEW','VERIFY'),('VERIFY','INV'),('INV','PROP'),('PROP','PEND'),('PEND','APP')]:edge([R(a),L(b)],'')
edge([B('APP'),T('EXEC')]);edge([B('EXEC'),T('DONE')]);edge([B('DONE'),T('CLOSED')])
# external wait loop
edge([B('INV'),T('WAIT')],'Chờ phản hồi',amber,(870,450));edge([T('WAIT'),(870,500),B('INV')],'Có phản hồi',amber,(990,500))
# reject and appeal
edge([B('PEND'),T('REJ')],'Từ chối',red,(1570,450));edge([T('REJ'),(1420,530),(1420,300),L('PEND')],'Khiếu nại lại',amber,(1420,510))
# execution failure/retry
edge([B('EXEC'),T('FAIL')],'Thất bại',red,(1920,810));edge([T('FAIL'),(1570,850),(1780,850),L('EXEC')],'Thử lại',amber,(1670,850))
# end marker
d.ellipse((1908,1365,1932,1389),outline='#20282E',width=3);d.ellipse((1915,1372,1925,1382),fill='#20282E')
for k in nodes: 
 if k in ('CLOSED','DONE'):box(k,green,greenline)
 elif k in ('REJ','FAIL'):box(k,redfill,red)
 elif k=='WAIT':box(k,amberfill,amber)
 else:box(k)
# note
d.text((80,1410),'Nhánh phụ: PENDING_HUMAN_REVIEW, AWAITING_MERCHANT, NO_ACTION_NEEDED và các trạng thái ESCALATED_* được lược khỏi hình để sơ đồ gọn.',font=f(16),fill='#526777',anchor='lm')
p=Path('output/figures/bieu_do_trang_thai_ticket_rut_gon.png');p.parent.mkdir(parents=True,exist_ok=True);im.save(p);print(p.resolve(),im.size)

