from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
W,H=6400,2900
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
F='C:/Windows/Fonts/segoeui.ttf'; FB='C:/Windows/Fonts/segoeuib.ttf'
def f(s,b=False): return ImageFont.truetype(FB if b else F,s)
navy='#143B58'; mainfill='#D7EEFC'; mainline='#348EC5'; auxfill='#FFF0CE'; auxline='#C9892E'; terminalfill='#E4F3E7'; terminalline='#579467'; errorfill='#FCE3E0'; errorline='#C65B50'; connector='#4A5862'
d.text((W//2,34),'BIỂU ĐỒ TRẠNG THÁI VÒNG ĐỜI TICKET KHIẾU NẠI',font=f(40,True),fill=navy,anchor='mt')
d.text((W//2,92),'Hệ thống tiếp nhận và xử lý khiếu nại giao dịch ví điện tử',font=f(23),fill='#526777',anchor='mt')
# Background phase bands
groups=[(80,170,1430,2700,'TIẾP NHẬN VÀ ĐIỀU TRA'),(1450,170,3300,2700,'KẾT LUẬN VÀ PHÊ DUYỆT'),(3320,170,5000,2700,'THỰC THI HOÀN TIỀN'),(5020,170,6320,2700,'KẾT THÚC')]
for x1,y1,x2,y2,t in groups:
 d.rounded_rectangle((x1,y1,x2,y2),radius=24,fill='#FAFCFE',outline='#DFE8EE',width=2)
 d.text(((x1+x2)//2,y1+28),t,font=f(21,True),fill='#547185',anchor='mm')
# Nodes cx,cy,state,detail,category
nodes={
'NEW':(350,1000,'NEW','Mới tiếp nhận','main'),
'VERIFY':(1000,1000,'VERIFYING_IDENTITY','Xác minh danh tính','main'),
'INV':(1650,1000,'INVESTIGATING','Đang điều tra','main'),
'PROPOSED':(2300,1000,'PROPOSED','Đã có đề xuất xử lý','main'),
'PENDING':(2950,1000,'PENDING_APPROVAL','Chờ phê duyệt','main'),
'APPROVED':(3600,1000,'APPROVED','Đã phê duyệt','main'),
'EXECUTING':(4250,1000,'EXECUTING','Đang thực thi hoàn tiền','main'),
'EXECUTED':(4900,1000,'EXECUTED','Hoàn tiền đã thực hiện','terminal'),
'PHR':(1300,350,'PENDING_HUMAN_REVIEW','Chờ nhân viên xem xét','aux'),
'FRAUD':(2250,350,'ESCALATED_FRAUD','Chuyển bộ phận An ninh','error'),
'TIER':(3000,350,'ESCALATED_TIER','Chuyển cấp phê duyệt','aux'),
'NOACTION':(950,1700,'NO_ACTION_NEEDED','Không cần xử lý thêm','terminal'),
'PARTNER':(1550,2150,'AWAITING_PARTNER','Chờ phản hồi đối tác','aux'),
'MERCHANT':(2350,2150,'AWAITING_MERCHANT','Chờ phản hồi đơn vị bán','aux'),
'SLA':(3300,2350,'ESCALATED_SLA','Quá thời hạn SLA','error'),
'REJECTED':(3600,1700,'REJECTED','Đề xuất bị từ chối','error'),
'EXECFAIL':(4300,1700,'EXECUTION_FAILED','Thực thi hoàn tiền lỗi','error'),
'CLOSED':(5650,2350,'CLOSED','Đã đóng hồ sơ','terminal')
}
BW,BH=420,128

def arrow(points,label=None,kind='main',label_xy=None):
    col=connector if kind=='main' else (auxline if kind=='aux' else errorline)
    # draw polyline; rounded joints are visually smooth enough at this scale
    d.line(points,fill=col,width=5,joint='curve')
    (x0,y0),(x1,y1)=points[-2],points[-1]
    dx,dy=x1-x0,y1-y0
    if abs(dx)>abs(dy):
        sign=1 if dx>0 else -1; tri=[(x1,y1),(x1-18*sign,y1-11),(x1-18*sign,y1+11)]
    else:
        sign=1 if dy>0 else -1; tri=[(x1,y1),(x1-11,y1-18*sign),(x1+11,y1-18*sign)]
    d.polygon(tri,fill=col)
    if label:
        if not label_xy:
            seg=max(zip(points,points[1:]),key=lambda s:math.hypot(s[1][0]-s[0][0],s[1][1]-s[0][1]))
            label_xy=((seg[0][0]+seg[1][0])//2,(seg[0][1]+seg[1][1])//2-18)
        bb=d.textbbox(label_xy,label,font=f(18,True),anchor='mm')
        d.rounded_rectangle((bb[0]-8,bb[1]-4,bb[2]+8,bb[3]+4),radius=7,fill='white',outline='#D8E0E6',width=1)
        d.text(label_xy,label,font=f(18,True),fill=col,anchor='mm')

def top(k): x,y,*_=nodes[k]; return (x,y-BH//2)
def bottom(k): x,y,*_=nodes[k]; return (x,y+BH//2)
def left(k): x,y,*_=nodes[k]; return (x-BW//2,y)
def right(k): x,y,*_=nodes[k]; return (x+BW//2,y)
# Initial dot -> NEW
d.ellipse((95,985,125,1015),fill='#131A20'); arrow([(125,1000),left('NEW')])
# Main path
for a,b in [('NEW','VERIFY'),('VERIFY','INV'),('INV','PROPOSED'),('PROPOSED','PENDING'),('PENDING','APPROVED'),('APPROVED','EXECUTING'),('EXECUTING','EXECUTED')]:
 arrow([right(a),left(b)],label={'PROPOSED':'Trình phê duyệt','APPROVED':'Đủ thẩm quyền'} .get(a))
# Intake and investigation branches
arrow([(1000,top('VERIFY')[1]),(1000,520),(1300,520),bottom('PHR')],'Cần xem xét',kind='aux',label_xy=(1120,520))
arrow([right('PHR'),(1520,350),top('INV')],'Tiếp tục điều tra',kind='aux',label_xy=(1540,350))
arrow([right('PHR'),right('FRAUD')],'Nghi gian lận',kind='error')
arrow([bottom('PHR'),(1300,1500),top('NOACTION')],'Không cần hành động',kind='aux',label_xy=(1300,1300))
# Investigation returns and alternative outcomes
arrow([(1650,top('INV')[1]),(1650,520),(1450,520),right('PHR')],'Yêu cầu xem xét',kind='aux',label_xy=(1550,520))
arrow([bottom('INV'),top('NOACTION')],'Không đủ căn cứ hoàn',kind='aux',label_xy=(1440,1370))
arrow([bottom('INV'),(1650,1920),top('PARTNER')],'Chờ đối tác',kind='aux',label_xy=(1650,1860))
arrow([(1750,1050),(1950,1050),(1950,1980),(left('MERCHANT')[0],1980),top('MERCHANT')],'Chờ đơn vị bán',kind='aux',label_xy=(1950,1500))
arrow([(1850,900),(2050,900),(2050,520),(left('FRAUD')[0],520),bottom('FRAUD')],'Phát hiện dấu hiệu gian lận',kind='error',label_xy=(2050,700))
# Waiting / SLA exits
arrow([top('PARTNER'),(1550,1800),(1650,1800),bottom('INV')],'Đã nhận phản hồi',kind='aux',label_xy=(1500,1800))
arrow([right('PARTNER'),(2200,2150),left('SLA')],'Quá SLA',kind='error',label_xy=(2130,2120))
arrow([top('MERCHANT'),(2350,1900),(2300,1900),bottom('PROPOSED')],'Có kết quả xử lý',kind='aux',label_xy=(2340,1840))
arrow([left('MERCHANT'),(1850,2150),(1450,2150),(1450,1800),right('NOACTION')],'Không cần hành động',kind='aux',label_xy=(1650,2150))
arrow([right('MERCHANT'),(2900,2150),left('SLA')],'Quá SLA',kind='error',label_xy=(2920,2120))
arrow([top('SLA'),(3300,1500),(1650,1500),bottom('INV')],'Tiếp tục điều tra',kind='aux',label_xy=(2500,1500))
arrow([top('SLA'),(3300,1500),(2300,1500),bottom('PROPOSED')],'Đủ căn cứ lập đề xuất',kind='aux',label_xy=(2950,1500))
# Approval and rejection branches
arrow([top('PENDING'),(2950,500),bottom('TIER')],'Vượt thẩm quyền',kind='aux')
arrow([bottom('TIER'),(3000,700),top('PENDING')],'Chuyển cấp duyệt',kind='aux')
arrow([bottom('PENDING'),(2950,1400),(3600,1400),top('REJECTED')],'Từ chối',kind='error',label_xy=(3300,1400))
arrow([top('REJECTED'),(3600,1250),(2950,1250),bottom('PENDING')],'Khiếu nại lại',kind='aux',label_xy=(3290,1250))
arrow([top('PENDING'),(2950,650),(1800,650),top('INV')],'Yêu cầu điều tra bổ sung',kind='aux',label_xy=(2350,650))
# Self transition on PENDING_APPROVAL (same tier / waiting for info)
arrow([right('PENDING'),(3200,1000),(3200,720),(2950,720),top('PENDING')],'Tiếp tục chờ duyệt',kind='aux',label_xy=(3200,820))
# Execution outcomes / retry
arrow([bottom('EXECUTING'),(4250,1500),top('EXECFAIL')],'Lỗi thực thi',kind='error')
arrow([top('EXECFAIL'),(4300,1220),bottom('EXECUTING')],'Thử thực hiện lại',kind='aux')
arrow([left('EXECFAIL'),(3950,1700),(3950,1250),(2950,1250),bottom('PENDING')],'Cần phê duyệt lại',kind='aux',label_xy=(3750,1250))
# Terminal close routes; distinct corridors to avoid merging labels
arrow([right('EXECUTED'),(5150,1000),(5350,1000),(5350,2200),left('CLOSED')],'Hoàn tất',kind='main',label_xy=(5350,1600))
arrow([bottom('NOACTION'),(950,2520),(5200,2520),left('CLOSED')],'Đóng hồ sơ',kind='main',label_xy=(2550,2520))
arrow([right('REJECTED'),(3900,1700),(3900,2660),(5420,2660),(5420,2350),left('CLOSED')],'Đóng sau từ chối',kind='error',label_xy=(4650,2660))
arrow([right('EXECFAIL'),(4550,1700),(4550,2790),(5500,2790),(5500,2414)],'Đóng sau lỗi không khắc phục',kind='error',label_xy=(5000,2790))
arrow([right('FRAUD'),(2470,350),(6200,350),(6200,2280),(5860,2280)],'Kết thúc thẩm định an ninh',kind='error',label_xy=(4800,350))
# Verification hard-stop path (closed after invalid identity)
arrow([(1000,1064),(1000,2820),(5500,2820),(5500,2414)],'Đóng khi xác minh thất bại',kind='error',label_xy=(2600,2820))
# NO_ACTION_NEEDED and CLOSED end marker
# State boxes drawn on top of connections.
for key,(x,y,state,desc,cat) in nodes.items():
    fill,stroke=(mainfill,mainline) if cat=='main' else ((auxfill,auxline) if cat=='aux' else ((errorfill,errorline) if cat=='error' else (terminalfill,terminalline)))
    d.rounded_rectangle((x-BW//2,y-BH//2,x+BW//2,y+BH//2),radius=20,fill=fill,outline=stroke,width=4)
    d.line((x-BW//2,y-14,x+BW//2,y-14),fill=stroke,width=2)
    d.text((x,y-38),state,font=f(19,True),fill=navy,anchor='mm')
    d.text((x,y+18),desc,font=f(17),fill='#304553',anchor='mm')
# Final marker after CLOSED
d.line((5860,2350,5940,2350),fill=connector,width=4)
d.ellipse((5940,2330,5980,2370),outline='#1B252C',width=4); d.ellipse((5951,2341,5969,2359),fill='#1B252C')
# Legend
y=H-50
d.rounded_rectangle((160,y-18,195,y+18),radius=7,fill=mainfill,outline=mainline,width=3); d.text((210,y),'Luồng xử lý chính',font=f(17),fill='#304553',anchor='lm')
d.rounded_rectangle((570,y-18,605,y+18),radius=7,fill=auxfill,outline=auxline,width=3); d.text((620,y),'Chờ xử lý / chuyển cấp',font=f(17),fill='#304553',anchor='lm')
d.rounded_rectangle((1080,y-18,1115,y+18),radius=7,fill=errorfill,outline=errorline,width=3); d.text((1130,y),'Nhánh lỗi / gian lận / quá SLA',font=f(17),fill='#304553',anchor='lm')
d.rounded_rectangle((1780,y-18,1815,y+18),radius=7,fill=terminalfill,outline=terminalline,width=3); d.text((1830,y),'Trạng thái kết thúc hoặc không cần xử lý',font=f(17),fill='#304553',anchor='lm')
d.text((3500,y),'Các mũi tên thể hiện chuyển trạng thái hợp lệ của Ticket theo state machine.',font=f(17),fill='#526777',anchor='lm')
path=Path('output/figures/bieu_do_trang_thai_ticket_khieu_nai.png'); path.parent.mkdir(parents=True,exist_ok=True); im.save(path)
print(path.resolve(), im.size, 'states',len(nodes))

