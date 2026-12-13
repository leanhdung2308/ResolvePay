from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from textwrap import wrap
import os
BASE=Path(r'D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main')
OUT=BASE/'tmp'/'report_build'; OUT.mkdir(parents=True,exist_ok=True)
FONT='/Windows/Fonts/arial.ttf'; BOLD='/Windows/Fonts/arialbd.ttf'
# fall back to system font path available on Windows
if not Path(FONT).exists(): FONT=r'C:\Windows\Fonts\arial.ttf'; BOLD=r'C:\Windows\Fonts\arialbd.ttf'

def font(sz,bold=False): return ImageFont.truetype(BOLD if bold else FONT,sz)
NAVY=(24,51,84); BLUE=(226,238,249); PALE=(244,248,252); INK=(35,43,52); MUTED=(86,101,117); WHITE=(255,255,255); EDGE=(86,117,150)
def box(draw,xy,title,sub='',fill=PALE,w=4):
    x1,y1,x2,y2=xy; draw.rounded_rectangle(xy,16,fill=fill,outline=EDGE,width=w)
    draw.text((x1+16,y1+13),title,font=font(23,True),fill=NAVY)
    if sub:
        lines=wrap(sub, max(20,int((x2-x1-28)/13)))
        for i,line in enumerate(lines[:3]): draw.text((x1+16,y1+46+i*27),line,font=font(17),fill=INK)
def arrow(draw,a,b,label=None):
    draw.line([a,b],fill=EDGE,width=4)
    import math
    ang=math.atan2(b[1]-a[1],b[0]-a[0]); L=16
    for q in (2.55,-2.55):
        draw.line([b,(b[0]+L*math.cos(ang+q),b[1]+L*math.sin(ang+q))],fill=EDGE,width=4)
    if label:
        x=(a[0]+b[0])//2; y=(a[1]+b[1])//2-27; draw.rounded_rectangle((x-65,y-4,x+65,y+23),6,fill=WHITE); draw.text((x-60,y),label,font=font(15),fill=MUTED)

def canvas(size,title):
    im=Image.new('RGB',size,WHITE); d=ImageDraw.Draw(im); d.text((30,20),title,font=font(30,True),fill=NAVY); return im,d
# Architecture
im,d=canvas((1500,900),'KIẾN TRÚC TỔNG QUAN VÀ RANH GIỚI TIN CẬY')
box(d,(60,150,390,290),'Cổng khách hàng','Form khiếu nại · Theo dõi · Trợ lý AI')
box(d,(60,390,390,530),'Cổng nhân viên','Danh sách hồ sơ · Phê duyệt · Audit')
box(d,(540,160,900,330),'Frontend','React 19 · TypeScript · Vinext / Vite')
box(d,(540,420,900,650),'Backend API','FastAPI · Pydantic · xác thực · owner/RBAC guard')
box(d,(1060,90,1430,260),'Điều tra nghiệp vụ','LangGraph · rule engine · tool chỉ đọc',BLUE)
box(d,(1060,330,1430,500),'Trợ lý AI và RAG','NLU đề xuất · hybrid retrieval · LLM fallback')
box(d,(1060,590,1430,760),'Cơ sở dữ liệu','SQLite local / PostgreSQL · ticket · giao dịch · audit',BLUE)
box(d,(540,710,900,850),'Phê duyệt và sổ cái','HITL · idempotency · ledger kép',BLUE)
arrow(d,(390,220),(540,240)); arrow(d,(390,460),(540,260)); arrow(d,(720,330),(720,420),'REST API')
arrow(d,(900,480),(1060,190),'facts'); arrow(d,(900,520),(1060,410),'context'); arrow(d,(900,570),(1060,660),'SQL')
arrow(d,(1245,260),(1245,590),'đọc dữ liệu'); arrow(d,(1245,500),(1245,590),'chính sách')
arrow(d,(900,620),(1080,665),'đọc / ghi'); arrow(d,(720,650),(720,710),'đề xuất'); arrow(d,(900,790),(1060,730),'sau phê duyệt')
im.save(OUT/'architecture.png')
# usecase
im,d=canvas((1500,920),'CÁC CA SỬ DỤNG CHÍNH')
d.rounded_rectangle((350,115,1160,850),22,fill=(250,252,255),outline=EDGE,width=4)
d.text((600,132),'HỆ THỐNG XỬ LÝ KHIẾU NẠI',font=font(23,True),fill=NAVY)
actors=[(150,260,'Khách hàng'),(150,650,'Nhân viên'),(1350,450,'Quản trị workflow')]
for x,y,t in actors:
    d.ellipse((x-20,y-70,x+20,y-30),outline=NAVY,width=4); d.line((x,y-30,x,y+35),fill=NAVY,width=4); d.line((x-35,y-5,x+35,y-5),fill=NAVY,width=4); d.line((x,y+35,x-28,y+75),fill=NAVY,width=4); d.line((x,y+35,x+28,y+75),fill=NAVY,width=4); d.text((x-65,y+85),t,font=font(18,True),fill=INK)
uc=[(500,220,'Đăng nhập và xem ví'),(900,220,'Tạo khiếu nại'),(500,370,'Theo dõi hồ sơ'),(900,370,'Hỏi đáp chính sách'),(500,540,'Điều tra và phân loại'),(900,540,'Xem xét thủ công'),(500,710,'Duyệt / từ chối đề xuất'),(900,710,'Thực thi sau phê duyệt')]
for x,y,t in uc:
    d.ellipse((x-160,y-38,x+160,y+42),fill=BLUE,outline=EDGE,width=3); bb=d.textbbox((0,0),t,font=font(19,True)); d.text((x-(bb[2]-bb[0])/2,y-8),t,font=font(19,True),fill=NAVY)
for a,b in [((185,235),(340,220)),((185,260),(740,370)),((185,245),(340,370)),((185,635),(340,540)),((185,650),(340,710)),((185,650),(740,540)),((1160,730),(1310,470)),((1160,710),(1310,470))]: arrow(d,a,b)
# connect internal process
arrow(d,(660,540),(740,370),'kết quả'); arrow(d,(660,710),(740,710),'đã duyệt')
im.save(OUT/'usecase.png')
# workflow
im,d=canvas((1500,780),'LUỒNG XỬ LÝ KHIẾU NẠI VÀ KIỂM SOÁT TÀI CHÍNH')
steps=[(50,240,300,440,'1. Tiếp nhận','Form chính thức\nKhách xác nhận khi dùng AI'),(350,240,600,440,'2. Xác thực','Kiểm phiên\nKiểm chủ giao dịch'),(650,240,900,440,'3. Điều tra','Tool chỉ đọc\nRule engine + audit trace'),(950,240,1200,440,'4. Quyết định','Đề xuất / chờ đối tác\n/ từ chối / chuyển người'),(1250,240,1480,440,'5. Phê duyệt','Nhân viên đúng cấp\nThực thi có kiểm tra lại')]
for x1,y1,x2,y2,t,s in steps: box(d,(x1,y1,x2,y2),t,s,BLUE)
for i in range(4): arrow(d,(steps[i][2],340),(steps[i+1][0],340))
d.text((370,540),'Nếu có tác động số dư: đề xuất dừng chờ người duyệt; không có cạnh tự động từ AI đến ghi tiền.',font=font(22,True),fill=NAVY)
d.text((570,600),'Khi thực thi: kiểm tra quyền, trạng thái, snapshot, idempotency và ghi sổ kép.',font=font(19),fill=INK)
im.save(OUT/'workflow.png')
# ER
im,d=canvas((1500,980),'MÔ HÌNH DỮ LIỆU NGHIỆP VỤ (RÚT GỌN)')
entities=[(60,150,400,350,'CUSTOMER','customer_id (PK)\nphone, KYC'),(560,150,900,350,'ACCOUNT','account_id (PK)\ncustomer_id (FK), balance'),(1080,140,1440,380,'TRANSACTION','tx_id (PK)\nowner_id (FK), status, amount'),(60,520,400,770,'TICKET','ticket_id (PK)\ncustomer_id, tx_id (FK)\ncategory, state'),(560,520,900,770,'PROPOSAL / APPROVAL','proposal_id (PK)\nticket_id · amount · status\napproval_chain'),(1080,520,1440,770,'LEDGER_ENTRY','entry_id (PK)\njournal_id · account_id (FK)\ntx_id · DEBIT / CREDIT'),(560,820,900,950,'CONVERSATION','conversation_id (PK)\nticket_id · phase')]
for x1,y1,x2,y2,t,s in entities: box(d,(x1,y1,x2,y2),t,s,BLUE)
arrow(d,(400,250),(560,250),'1 - n'); arrow(d,(900,250),(1080,250),'1 - n'); arrow(d,(250,350),(250,520),'1 - n'); arrow(d,(400,650),(560,650),'1 - 0..n'); arrow(d,(900,650),(1080,650),'proposal'); arrow(d,(400,285),(1080,285),'owner')
arrow(d,(730,770),(730,820),'0..1'); arrow(d,(1240,380),(1240,520),'1 - n')
im.save(OUT/'er.png')
print(OUT)
