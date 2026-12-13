from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, textwrap
OUT=Path('output/figures/hoat_dong'); OUT.mkdir(parents=True,exist_ok=True)
FONT='C:/Windows/Fonts/segoeui.ttf'; BOLD='C:/Windows/Fonts/segoeuib.ttf'

def font(s,b=False): return ImageFont.truetype(BOLD if b else FONT,s)

def make(name,title,lanes,nodes,edges,caption):
    W=1800; top=116; rh=142; bottom=110; maxrow=max(n['r'] for n in nodes.values()); H=top+(maxrow+1)*rh+bottom
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    navy='#123B5D'; blue='#2993D1'; pale='#D9F1FF'; lane='#F8FBFD'; border='#6C879B'; orange='#B5672F'
    d.text((W//2,28),title,font=font(34,True),fill=navy,anchor='mt')
    nlan=len(lanes); lw=W//nlan
    for i,label in enumerate(lanes):
        x0=i*lw; x1=(i+1)*lw
        d.rectangle((x0,78,x1,H-48),fill=lane,outline='#536D82',width=2)
        d.rectangle((x0,78,x1,126),fill='#E6F2F8',outline='#536D82',width=2)
        d.text(((x0+x1)//2,102),label,font=font(22,True),fill=navy,anchor='mm')
    centers=[int(lw*(i+.5)) for i in range(nlan)]
    coords={}
    for key,n in nodes.items(): coords[key]=(centers[n['l']]+n.get('dx',0),top+n['r']*rh+rh//2)
    # connectors first, through inter-row gaps
    for e in edges:
        a,b,label=e[:3]; x1,y1=coords[a]; x2,y2=coords[b]; na=nodes[a]; nb=nodes[b]
        typ=na['t']
        if na.get('loop') or y2 < y1:
            # outer return path for retry loops
            side=24 if x1 < W//2 else W-24
            sy=y1+42; ey=y2-43
            pts=[(x1,sy),(side,sy),(side,ey),(x2,ey),(x2,y2-42)]
            d.line(pts,fill=blue,width=3,joint='curve')
        else:
            sy=y1+(45 if typ in ('start','end') else (48 if typ=='decision' else 38))
            ey=y2-(44 if nb['t'] in ('start','end') else (48 if nb['t']=='decision' else 38))
            mid=max(sy+15,min(ey-10, sy+max(20,(ey-sy)//2)))
            pts=[(x1,sy),(x1,mid),(x2,mid),(x2,ey)]
            d.line(pts,fill=blue,width=3,joint='curve')
        # arrow head at target
        ah=12; ay=ey if not na.get('loop') else y2-42
        d.polygon([(x2,ay+1),(x2-ah,ay-ah),(x2+ah,ay-ah)],fill=blue)
        if label:
            mx=(x1+x2)//2 + (72 if x1==x2 else 0); my=mid-17 if not na.get('loop') else (y1+y2)//2
            bb=d.textbbox((mx,my),label,font=font(17),anchor='mm'); d.rounded_rectangle((bb[0]-5,bb[1]-2,bb[2]+5,bb[3]+2),radius=4,fill='white')
            d.text((mx,my),label,font=font(17),fill='#253A4A',anchor='mm')
    # nodes
    for key,n in nodes.items():
        x,y=coords[key]; t=n['t']; w=n.get('w',400); h=n.get('h',74)
        if t in ('start','end'):
            r=17; d.ellipse((x-r,y-r,x+r,y+r),fill='#151A1F')
            if t=='end': d.ellipse((x-r+5,y-r+5,x+r-5,y+r-5),fill='white'); d.ellipse((x-r+9,y-r+9,x+r-9,y+r-9),fill='#151A1F')
            continue
        if t=='decision':
            pts=[(x,y-54),(x+w//2,y),(x,y+54),(x-w//2,y)]
            d.polygon(pts,fill='#A9D9F5',outline=blue); d.line(pts+[pts[0]],fill=blue,width=3)
            maxchars=max(12,int(w/11)); lines=textwrap.wrap(n['s'],maxchars)
            yy=y-(len(lines)*23)//2
            for line in lines: d.text((x,yy),line,font=font(18,True),fill='#153247',anchor='mm'); yy+=23
        else:
            box=(x-w//2,y-h//2,x+w//2,y+h//2)
            d.rounded_rectangle(box,radius=17,fill=pale,outline=blue,width=3)
            maxchars=max(20,int(w/11)); lines=textwrap.wrap(n['s'],maxchars)
            yy=y-(len(lines)*23)//2
            for line in lines: d.text((x,yy),line,font=font(18),fill='#153247',anchor='mm'); yy+=23
    # footer note
    d.text((W//2,H-12),caption,font=font(16),fill='#506577',anchor='mb')
    im.save(OUT/(name+'.png'))

def N(l,r,s,t='action',**kw): return {'l':l,'r':r,'s':s,'t':t,**kw}
# 1 authentication
make('2_10_xac_thuc','2.5.1. Biểu đồ hoạt động xác thực hệ thống',['Khách hàng','Nhân viên','Hệ thống'],{
's':N(2,0,'Bắt đầu','start'),'choice':N(2,1,'Chọn loại tài khoản?','decision',w=220),'cust':N(0,2,'Nhập số điện thoại và OTP'),'otp':N(2,3,'Kiểm tra OTP và giới hạn thử'),'od':N(2,4,'OTP hợp lệ?','decision',w=210),'issuec':N(2,5,'Cấp phiên JWT khách hàng','action',w=270,dx=-160),'badc':N(2,5,'Trả lỗi OTP / thông báo khóa','action',w=270,dx=160),'endc':N(2,6,'Kết thúc','end'),'staff':N(1,7,'Nhập mã nhân viên và passcode'),'check':N(2,8,'Kiểm tra passcode và tra hồ sơ nhân viên'),'sd':N(2,9,'Thông tin hợp lệ?','decision',w=230),'issues':N(2,10,'Gán vai trò/cấp L1–L4 hoặc An ninh; cấp JWT','action',w=300,dx=-160),'bads':N(2,10,'Từ chối đăng nhập, không cấp phiên','action',w=270,dx=160),'ends':N(2,11,'Kết thúc','end')},[
('s','choice',''),('choice','cust','Khách hàng'),('choice','staff','Nhân viên'),('cust','otp',''),('otp','od',''),('od','issuec','Có'),('od','badc','Không'),('issuec','endc',''),('badc','endc',''),('staff','check',''),('check','sd',''),('sd','issues','Có'),('sd','bads','Không'),('issues','ends',''),('bads','ends','')],
'Khách hàng xác thực OTP; nhân viên dùng passcode. Phiên truy cập được ký bằng JWT.')
# 2 complaint submission
make('2_11_gui_khieu_nai','2.5.2. Biểu đồ hoạt động gửi khiếu nại giao dịch',['Khách hàng','Hệ thống','Nhân viên'],{
's':N(0,0,'Bắt đầu','start'),'select':N(0,1,'Chọn giao dịch cần khiếu nại'),'form':N(0,2,'Chọn loại/lý do và nhập thông tin cần thiết'),'submit':N(1,3,'Gửi yêu cầu khiếu nại'),'validate':N(1,4,'Kiểm tra dữ liệu, chủ sở hữu, thời hạn 60 ngày, lý do và hồ sơ trùng'),'valid':N(1,5,'Các điều kiện tiếp nhận hợp lệ?','decision',w=280),'error':N(1,6,'Thông báo lỗi, không tạo hồ sơ','action',w=260,dx=-160),'create':N(1,6,'Tạo ticket, gắn giao dịch và phiên bản workflow','action',w=330,dx=160),'review':N(1,7,'Có cần xem xét thủ công ngay?','decision',w=280),'pending':N(2,8,'Đưa vào hàng chờ nhân viên','action'),'auto':N(1,8,'Đặt NEW và kích hoạt điều tra nền'),'e1':N(1,9,'Kết thúc','end')},[
('s','select',''),('select','form',''),('form','submit',''),('submit','validate',''),('validate','valid',''),('valid','error','Không'),('valid','create','Có'),('error','e1',''),('create','review',''),('review','pending','Có'),('review','auto','Không'),('pending','e1',''),('auto','e1','')],
'Điều kiện thời hạn trong hệ thống: giao dịch phải nằm trong vòng 60 ngày tính đến lúc gửi khiếu nại.')
# 3 investigation
make('2_12_dieu_tra','2.5.3. Biểu đồ hoạt động điều tra hồ sơ',['Khách hàng','Hệ thống','Nhân viên / An ninh'],{
's':N(0,0,'Bắt đầu','start'),'dispatch':N(0,1,'Yêu cầu bắt đầu xử lý ticket'),'check':N(1,2,'Kiểm tra quyền sở hữu và trạng thái NEW'),'state':N(1,3,'Chuyển VERIFYING_IDENTITY rồi INVESTIGATING'),'run':N(1,4,'Chạy workflow đã gắn; đối chiếu giao dịch, bằng chứng và quy tắc'),'fraud':N(1,5,'Có dấu hiệu gian lận?','decision',w=240),'sec':N(2,6,'Chuyển hồ sơ sang ESCALATED_FRAUD để An ninh thẩm định'),'manual':N(1,7,'Cần nhân viên xem xét thủ công?','decision',w=280),'staff':N(2,8,'Nhân viên xem xét hồ sơ và cập nhật kết quả'),'partner':N(1,9,'Cần phản hồi đối tác/người bán?','decision',w=280),'wait':N(1,10,'Chuyển AWAITING_PARTNER hoặc AWAITING_MERCHANT','action',w=350,dx=-200),'need':N(1,10,'Có đủ căn cứ và cần xử lý tiếp?','decision',w=270,dx=180),'proposal':N(1,11,'Tạo kết luận và đề xuất phê duyệt','action',w=350,dx=-190),'noaction':N(1,11,'Đặt NO_ACTION_NEEDED hoặc CLOSED','action',w=350,dx=190),'end':N(1,12,'Kết thúc','end')},[
('s','dispatch',''),('dispatch','check',''),('check','state',''),('state','run',''),('run','fraud',''),('fraud','sec','Có'),('fraud','manual','Không'),('sec','end',''),('manual','staff','Có'),('manual','partner','Không'),('staff','end',''),('partner','wait','Có'),('partner','need','Không'),('need','proposal','Có'),('need','noaction','Không'),('wait','end',''),('proposal','end',''),('noaction','end','')],
'Hồ sơ gian lận được giới hạn quyền truy cập cho bộ phận An ninh; workflow được cố định từ lúc tiếp nhận.')
# 4 approval and refund
make('2_13_phe_duyet_hoan_tien','2.5.4. Biểu đồ hoạt động phê duyệt và hoàn tiền',['Nhân viên L1–L4','Hệ thống','Sổ cái / giao dịch'],{
's':N(0,0,'Bắt đầu','start'),'open':N(0,1,'Mở hàng chờ và xem hồ sơ, bằng chứng, mức đề xuất'),'decision':N(0,2,'Chọn quyết định xử lý','action'),'auth':N(1,3,'Xác minh phiên, cấp duyệt, trạng thái và hạn mức'),'kind':N(1,4,'Quyết định?','decision',w=220),'reject':N(1,5,'Ghi lý do từ chối; trạng thái REJECTED','action',w=280,dx=-160),'more':N(1,5,'Yêu cầu bổ sung hoặc điều chỉnh số tiền','action',w=330,dx=160),'tier':N(1,6,'Đã đủ cấp phê duyệt?','decision',w=250),'next':N(0,7,'Ghi quyết định và chuyển cấp phù hợp'),'approved':N(1,8,'Đặt APPROVED, xếp hàng thực thi'),'exec':N(2,9,'Thực thi hoàn tiền với idempotency key'),'ok':N(2,10,'Giao dịch và ghi sổ thành công?','decision',w=280),'ledger':N(2,11,'Ghi LedgerEntry, cập nhật EXECUTED'),'fail':N(1,11,'Ghi EXECUTION_FAILED để xử lý tiếp'),'end':N(2,12,'Kết thúc','end')},[
('s','open',''),('open','decision',''),('decision','auth',''),('auth','kind',''),('kind','reject','Từ chối'),('kind','more','Bổ sung / sửa số tiền'),('kind','tier','Phê duyệt'),('reject','end',''),('more','end',''),('tier','next','Chưa đủ'),('tier','approved','Đủ'),('next','open','Tiếp tục theo quy trình'),('approved','exec',''),('exec','ok',''),('ok','ledger','Có'),('ok','fail','Không'),('ledger','end',''),('fail','end','')],
'Nhân viên vừa xử lý vừa phê duyệt trong phạm vi cấp L1–L4; hoàn tiền chỉ được thực thi sau khi đủ phê duyệt.')
# 5 appeal
make('2_14_khieu_nai_lai','2.5.5. Biểu đồ hoạt động khiếu nại lại quyết định',['Khách hàng','Hệ thống','Nhân viên'],{
's':N(0,0,'Bắt đầu','start'),'send':N(0,1,'Gửi yêu cầu khiếu nại lại ticket'),'owner':N(1,2,'Xác minh phiên đăng nhập và quyền sở hữu'),'rejected':N(1,3,'Ticket đang REJECTED?','decision',w=230),'limit':N(1,4,'Đã dùng lượt khiếu nại lại?','decision',w=270),'err':N(1,5,'Từ chối yêu cầu, trả thông báo phù hợp','action',w=270,dx=-160),'new':N(1,5,'Tạo proposal mới, liên kết proposal cũ','action',w=340,dx=160),'tier':N(1,6,'Nâng cấp cấp xử lý, tối đa L4'),'save':N(1,7,'Tăng appeal_count; chuyển PENDING_APPROVAL'),'queue':N(2,8,'Đưa đề xuất mới vào hàng chờ phê duyệt'),'end':N(1,9,'Kết thúc','end')},[
('s','send',''),('send','owner',''),('owner','rejected',''),('rejected','err','Không'),('rejected','limit','Có'),('limit','err','Đã dùng'),('limit','new','Chưa dùng'),('err','end',''),('new','tier',''),('tier','save',''),('save','queue',''),('queue','end','')],
'Mỗi ticket bị từ chối được khiếu nại lại tối đa một lần; cấp xử lý được nâng nhưng không vượt L4.')
# 6 conversational intake
make('2_15_tiep_nhan_hoi_thoai','2.5.6. Biểu đồ hoạt động tiếp nhận qua hội thoại',['Khách hàng','Hệ thống','Nhân viên'],{
's':N(0,0,'Bắt đầu','start'),'open':N(0,1,'Mở hội thoại tiếp nhận khiếu nại'),'turn':N(0,2,'Trả lời câu hỏi và cung cấp thông tin'),'collect':N(1,3,'Thu thập dữ liệu, phân loại và kiểm tra trường bắt buộc'),'complete':N(1,4,'Thông tin đã đầy đủ?','decision',w=250),'ask':N(1,5,'Yêu cầu khách hàng bổ sung thông tin'),'review':N(0,6,'Xem lại nội dung và xác nhận gửi'),'idem':N(1,7,'Kiểm tra confirmation_token chống gửi trùng'),'create':N(1,8,'Tạo ticket, gắn hội thoại và khóa thread'),'new':N(1,9,'Ticket ở trạng thái NEW?','decision',w=230),'invest':N(1,10,'Kích hoạt điều tra nền'),'manual':N(2,10,'Giữ trong hàng chờ xem xét thủ công'),'end':N(1,11,'Kết thúc','end')},[
('s','open',''),('open','turn',''),('turn','collect',''),('collect','complete',''),('complete','ask','Chưa'),('ask','turn','Bổ sung lại'),('complete','review','Đủ'),('review','idem',''),('idem','create',''),('create','new',''),('new','invest','Có'),('new','manual','Không'),('invest','end',''),('manual','end','')],
'Ticket chỉ được tạo sau bước xác nhận; gửi lại cùng confirmation token không tạo ticket trùng.')
# 7 workflow lifecycle
make('2_16_quan_ly_workflow','2.5.7. Biểu đồ hoạt động quản lý phiên bản workflow',['Nhân viên soạn / trình','Hệ thống','Người ký / L4'],{
's':N(0,0,'Bắt đầu','start'),'draft':N(0,1,'Tạo bản nháp hoặc chỉnh sửa quy tắc'),'validate':N(1,2,'Kiểm tra cấu trúc và mô phỏng workflow'),'pass':N(1,3,'Kiểm tra đạt yêu cầu?','decision',w=230),'fix':N(0,4,'Chỉnh sửa theo lỗi / cảnh báo'),'submit':N(0,5,'Trình yêu cầu thay đổi'),'cr':N(1,6,'Lưu Change Request, chờ chữ ký'),'sign':N(2,7,'Người có thẩm quyền xem xét và ký'),'enough':N(1,8,'Đủ chữ ký hợp lệ?','decision',w=250),'wait':N(1,9,'Chờ bổ sung chữ ký hoặc ghi nhận từ chối'),'activate':N(2,9,'L4 kích hoạt phiên bản đã duyệt'),'active':N(1,10,'Đặt ACTIVE và ghi thời điểm hiệu lực'),'end':N(1,11,'Kết thúc','end')},[
('s','draft',''),('draft','validate',''),('validate','pass',''),('pass','fix','Không'),('fix','draft','Sửa lại'),('pass','submit','Có'),('submit','cr',''),('cr','sign',''),('sign','enough',''),('enough','wait','Chưa / bị từ chối'),('enough','activate','Đủ'),('activate','active',''),('wait','end',''),('active','end','')],
'Mỗi ticket tiếp tục theo phiên bản workflow đã được gắn lúc tiếp nhận, kể cả khi phiên bản mới được kích hoạt sau đó.')
print('Generated',len(list(OUT.glob('*.png'))),'diagrams in',OUT)



