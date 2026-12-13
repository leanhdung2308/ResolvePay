from pathlib import Path
from docx import Document
from PIL import Image, ImageDraw, ImageFont
import textwrap, math

src=Document('output/docx/Thiet_ke_co_so_du_lieu_VinaPay.docx')
# Read exact table names and columns in the data dictionary.
name_labels=['customer','account','transaction','ticket','activity_log','refund_proposals','approval_chains','idempotency_records','ledger_entry','conversation','message','conversation_summary','intake_session','workflow_param','workflow_definition','workflow_version','workflow_change_request','workflow_signature','transfer_intent','policy_document','policy_chunk','auth_session']
data={}
for name,tb in zip(name_labels,src.tables):
    data[name]=[(r.cells[1].text.strip(),r.cells[2].text.strip()) for r in tb.rows[1:]]

W,H=6300,3900
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
font_path='C:/Windows/Fonts/segoeui.ttf'; bold_path='C:/Windows/Fonts/segoeuib.ttf'
def ft(sz,b=False): return ImageFont.truetype(bold_path if b else font_path,sz)
navy='#123B5D'; blue='#69A9D8'; header='#94BCE0'; body='#FFFFFF'; panel='#F5FAFE'; line='#657B8A'; fkcolor='#536E82'; logical='#B36232'; text='#202D36'
# Main title
d.text((W//2,35),'LƯỢC ĐỒ CƠ SỞ DỮ LIỆU HỆ THỐNG TIẾP NHẬN VÀ XỬ LÝ KHIẾU NẠI',font=ft(38,True),fill=navy,anchor='mt')
# Group panels
zones=[(70,125,1570,H-125,'KHÁCH HÀNG VÀ GIAO DỊCH'),(1640,125,3250,H-125,'KHIẾU NẠI VÀ HỘI THOẠI'),(3320,125,4850,H-125,'WORKFLOW VÀ PHÊ DUYỆT'),(4920,125,6230,H-125,'CHÍNH SÁCH')]
for x1,y1,x2,y2,title in zones:
 d.rounded_rectangle((x1,y1,x2,y2),radius=18,fill=panel,outline='#B8CCD9',width=3)
 d.rounded_rectangle((x1,y1,x2,y1+52),radius=16,fill='#E3F1F9',outline='#B8CCD9',width=2)
 d.text(((x1+x2)//2,y1+26),title,font=ft(22,True),fill=navy,anchor='mm')
# positions top-left; box w=650
pos={
'customer':(120,190),'account':(870,190),'transaction':(120,850),'transfer_intent':(870,850),'ledger_entry':(495,1540),'auth_session':(120,2150),'idempotency_records':(870,2150),
'ticket':(1690,190),'refund_proposals':(2440,190),'approval_chains':(2440,800),'activity_log':(1690,1080),'conversation':(1690,1740),'intake_session':(2440,1740),'message':(1690,2550),'conversation_summary':(2440,2550),
'workflow_definition':(3370,190),'workflow_version':(4120,190),'workflow_param':(3370,850),'workflow_change_request':(4120,1050),'workflow_signature':(4120,1760),
'policy_document':(5180,190),'policy_chunk':(5180,660)
}
BW=650; title_h=52; row_h=27; boxh={k:title_h+row_h*len(data[k])+12 for k in pos}
# helpers for connectors
def dashed_line(points,color):
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        length=math.hypot(x2-x1,y2-y1); steps=max(1,int(length/22))
        for i in range(0,steps,2):
            a=i/steps; b=min(1,(i+1)/steps)
            d.line((x1+(x2-x1)*a,y1+(y2-y1)*a,x1+(x2-x1)*b,y1+(y2-y1)*b),fill=color,width=4)
def connector(points,label,kind='fk',label_xy=None):
    color=fkcolor if kind=='fk' else logical
    if kind=='fk': d.line(points,fill=color,width=4,joint='curve')
    else: dashed_line(points,color)
    # arrow tip toward last endpoint
    (x0,y0),(x1,y1)=points[-2],points[-1]
    if abs(x1-x0)>=abs(y1-y0):
        sign=1 if x1>x0 else -1; pts=[(x1,y1),(x1-14*sign,y1-9),(x1-14*sign,y1+9)]
    else:
        sign=1 if y1>y0 else -1; pts=[(x1,y1),(x1-9,y1-14*sign),(x1+9,y1-14*sign)]
    d.polygon(pts,fill=color)
    if label:
        if label_xy is None:
            lens=[math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(points,points[1:])]; j=max(range(len(lens)),key=lens.__getitem__); a,b=points[j],points[j+1]; label_xy=((a[0]+b[0])//2,(a[1]+b[1])//2-14)
        bb=d.textbbox(label_xy,label,font=ft(16,True),anchor='mm'); d.rounded_rectangle((bb[0]-8,bb[1]-4,bb[2]+8,bb[3]+4),radius=6,fill='white',outline='#D5E0E8',width=1); d.text(label_xy,label,font=ft(16,True),fill=color,anchor='mm')
# Relationships: draw before entity cards.
# Customer/wallet relations
connector([(770,295),(870,295)],'customer_id')
connector([(445,boxh['customer']+190),(445,850)],'owner_id / counterparty_id',label_xy=(445,690))
connector([(870,360),(830,360),(830,905),(770,905)],'merchant_id',label_xy=(830,680))
connector([(770,325),(800,325),(800,780),(1610,780),(1610,520),(1690,520)],'customer_id',label_xy=(1190,780))
connector([(770,960),(810,960),(810,690),(1630,690),(1630,610),(1690,610)],'tx_id',label_xy=(1190,690))
connector([(770,1000),(870,1000)],'tx_id')
connector([(445,boxh['transaction']+850),(445,1540)],'tx_id',label_xy=(445,1410))
connector([(870,boxh['account']+190),(820,420),(820,1510),(495,1510),(495,1540)],'account_id',label_xy=(820,1260))
connector([(770,335),(825,335),(825,930),(870,930)],'customer_id',label_xy=(825,580))
connector([(120,340),(90,340),(90,2145),(120,2145)],'customer_id',label_xy=(90,1270))
# Complaint links
connector([(2340,340),(2440,340)],'ticket_id · logical','logical')
connector([(2015,boxh['ticket']+190),(2015,1080)],'ticket_id · logical','logical',label_xy=(2015,900))
connector([(1688,450),(1665,450),(1665,1740),(1690,1740)],'ticket_id · logical','logical',label_xy=(1665,1320))
connector([(2015,boxh['ticket']+190),(2015,720),(3350,720),(3350,640),(4120,640)],'workflow_version_id · logical','logical',label_xy=(3340,720))
connector([(2770,boxh['refund_proposals']+190),(2770,800)],'proposal_id · logical','logical')
connector([(2340,1900),(2440,1900)],'conversation_id')
connector([(2015,boxh['conversation']+1740),(2015,2470),(2400,2470),(2400,2550),(2440,2550)],'conversation_id',label_xy=(2400,2440))
connector([(2015,boxh['conversation']+1740),(2015,2550)],'conversation_id')
connector([(2770,boxh['refund_proposals']+190),(3150,690),(3150,1480),(1145,1480),(1145,1540),(1145,1540)],'proposal_id · logical','logical',label_xy=(3090,1480))
# workflow links
connector([(4020,315),(4120,315)],'workflow_id')
connector([(4020,980),(4085,980),(4085,650),(4120,650)],'param_version_id',label_xy=(4085,810))
connector([(4445,boxh['workflow_version']+190),(4445,1050)],'version_id')
connector([(4445,boxh['workflow_change_request']+1050),(4445,1760)],'request_id')
# Policy logical association
connector([(5505,boxh['policy_document']+190),(5505,660)],'doc_id · logical','logical')
logical_fields={'conversation':{'ticket_id','parent_ticket_id'},'activity_log':{'ticket_id','approval_id','workflow_version_id'},'refund_proposals':{'ticket_id'},'approval_chains':{'proposal_id'},'ledger_entry':{'proposal_id'},'intake_session':{'selected_tx_id','ticket_id'},'workflow_version':{'based_on_version'},'policy_chunk':{'doc_id'}}
# Now draw entity boxes with all attributes.
for name,(x,y) in pos.items():
    h=boxh[name]
    d.rectangle((x,y,x+BW,y+h),fill=body,outline='#5C7890',width=3)
    d.rectangle((x,y,x+BW,y+title_h),fill=header,outline='#5C7890',width=3)
    d.text((x+BW//2,y+title_h//2),name,font=ft(23,True),fill=navy,anchor='mm')
    for i,(col,typ) in enumerate(data[name]):
        # Compact the column type for a readable schema card; preserve PK/FK/nullability markers.
        marks=''
        if 'Khóa chính' in next((r.cells[3].text for r in src.tables[name_labels.index(name)].rows[1:] if r.cells[1].text.strip()==col),''): marks=' <PK>'
        if '[FK' in typ or typ.endswith('FK') or typ.startswith('VARCHAR') and 'Khóa ngoại' in next((r.cells[3].text for r in src.tables[name_labels.index(name)].rows[1:] if r.cells[1].text.strip()==col),''): marks=' <FK>'
        # Types from the report already include NULL/UNIQUE labels.
        if col in logical_fields.get(name,set()): marks += ' <LOGIC>'
        line=f'{col} : {typ}{marks}'
        yy=y+title_h+10+i*row_h
        d.text((x+14,yy),line,font=ft(16),fill=text)
# Legend and scope note
legy=H-76
d.line((220,legy,380,legy),fill=fkcolor,width=5); d.text((395,legy),'Khóa ngoại được khai báo trong schema',font=ft(17),fill=text,anchor='lm')
dashed_line([(1080,legy),(1240,legy)],logical); d.text((1255,legy),'Liên kết logic, không có FK',font=ft(17),fill=text,anchor='lm')
d.text((2450,legy),'PK: khóa chính   FK: khóa ngoại   LOGIC: mã tham chiếu ứng dụng   NULL: cho phép rỗng   UNIQUE: duy nhất',font=ft(17),fill=text,anchor='lm')
d.text((W//2,H-34),'Không có bảng users riêng trong schema; mã nhân viên/vai trò được lưu dạng chuỗi. auth_session là model tương thích, không dùng trong luồng JWT hiện tại.',font=ft(16),fill='#536575',anchor='mm')
path=Path('output/figures/luoc_do_co_so_du_lieu_he_thong_vinapay.png'); path.parent.mkdir(parents=True,exist_ok=True); im.save(path)
# SVG companion is emitted by converting the raster drawing to PNG only; output is high-resolution for Word insertion.
print(path.resolve(), im.size, 'tables',len(data),'fields',sum(len(v) for v in data.values()))




