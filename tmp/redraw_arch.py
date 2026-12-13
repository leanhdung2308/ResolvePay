from PIL import Image,ImageDraw,ImageFont
p='tmp/report_build/architecture.png';im=Image.new('RGB',(1500,900),'white');d=ImageDraw.Draw(im);F=lambda n,b=False:ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf' if b else r'C:\Windows\Fonts\arial.ttf',n);nav=(24,51,84);edge=(86,117,150);pale=(244,248,252);blue=(226,238,249);ink=(35,43,52)
d.text((30,20),'KIẾN TRÚC TỔNG QUAN VÀ RANH GIỚI TIN CẬY',font=F(30,True),fill=nav)
def arr(a,b):
 import math
 d.line([a,b],fill=edge,width=4);ang=math.atan2(b[1]-a[1],b[0]-a[0]);
 for q in (2.55,-2.55):d.line([b,(b[0]+16*math.cos(ang+q),b[1]+16*math.sin(ang+q))],fill=edge,width=4)
def box(rect,title,sub,fill):
 x1,y1,x2,y2=rect;d.rounded_rectangle(rect,16,fill=fill,outline=edge,width=4);d.text((x1+15,y1+14),title,font=F(23,True),fill=nav)
 for i,line in enumerate(sub.split('\n')):d.text((x1+15,y1+50+i*28),line,font=F(17),fill=ink)
for a,b in [((380,225),(520,225)),((380,455),(520,270)),((710,310),(710,390)),((900,470),(1030,220)),((900,500),(1030,435)),((900,550),(1030,690)),((1210,300),(1210,610)),((1210,520),(1210,610)),((710,620),(710,720)),((900,780),(1030,750))]:arr(a,b)
box((50,145,380,305),'Cổng khách hàng','Form khiếu nại · Theo dõi\nTrợ lý AI',pale);box((50,380,380,540),'Cổng nhân viên','Danh sách hồ sơ · Phê duyệt\nKiểm toán',pale);box((520,150,900,310),'Frontend','React 19 · TypeScript\nVinext / Vite',pale);box((520,390,900,620),'Backend API','FastAPI · Pydantic\nXác thực · owner/RBAC guard',pale);box((1030,100,1430,300),'Điều tra nghiệp vụ','LangGraph · rule engine\nTool chỉ đọc',blue);box((1030,350,1430,520),'Trợ lý AI và RAG','NLU đề xuất · hybrid retrieval\nLLM fallback',pale);box((1030,610,1430,790),'Cơ sở dữ liệu','SQLite local / PostgreSQL\nTicket · giao dịch · audit',blue);box((520,720,900,870),'Phê duyệt và sổ cái','HITL · idempotency\nSổ cái kép',blue)
for xy,s in [((725,335),'REST API'),((930,270),'facts'),((930,445),'context'),((930,610),'SQL'),((735,665),'đề xuất'),((910,765),'sau phê duyệt')]:d.text(xy,s,font=F(15),fill=(86,101,117))
im.save(p)
