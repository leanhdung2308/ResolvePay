from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

OUT = Path(r"D:\Downloads\vinapay-dispute-resolution-main\vinapay-dispute-resolution-main\output\figures\bieu_do_trien_khai_he_thong_vinapay.png")
OUT.parent.mkdir(parents=True, exist_ok=True)
W,H=2200,1450
im=Image.new("RGB",(W,H),(250,252,255)); d=ImageDraw.Draw(im)
fontdir=Path(r"C:\Windows\Fonts")
def font(size,bold=False,italic=False):
    name="segoeuib.ttf" if bold else ("segoeuii.ttf" if italic else "segoeui.ttf")
    p=fontdir/name
    if not p.exists(): p=fontdir/"arial.ttf"
    return ImageFont.truetype(str(p),size)
F={"title":font(44,True),"sub":font(24),"head":font(29,True),"label":font(23,True),"body":font(21),"small":font(18),"caption":font(25,italic=True)}
blue="#1D4ED8"; aqua="#B8E5F5"; aqua2="#DDF3FB"; pale="#EFF9FD"; ink="#172B4D"; line="#34495E"; white="#FFFFFF"; green="#DFF4E5"; orange="#FFF0D6"
def rr(box,fill,outline=blue,r=18,w=3): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def text(x,y,s,ft,fill=ink,anchor=None): d.text((x,y),s,font=ft,fill=fill,anchor=anchor)
def centered(box,s,ft,fill=ink):
    x1,y1,x2,y2=box; b=d.multiline_textbbox((0,0),s,font=ft,spacing=6,align="center"); d.multiline_text(((x1+x2-(b[2]-b[0]))/2,(y1+y2-(b[3]-b[1]))/2),s,font=ft,fill=fill,spacing=6,align="center")
def arrow(points,label=None,ly=None,dashed=False,color=line,width=4):
    # line and arrow head
    for a,b in zip(points,points[1:]):
        if dashed:
            import math
            dx,dy=b[0]-a[0],b[1]-a[1]; ln=max(1,math.hypot(dx,dy)); ux,uy=dx/ln,dy/ln; pos=0
            while pos<ln-12:
                end=min(pos+13,ln-12); d.line((a[0]+ux*pos,a[1]+uy*pos,a[0]+ux*end,a[1]+uy*end),fill=color,width=width); pos+=23
        else: d.line((a,b),fill=color,width=width)
    import math
    a,b=points[-2],points[-1]; ang=math.atan2(b[1]-a[1],b[0]-a[0]); size=16
    p1=(b[0]-size*math.cos(ang-.45),b[1]-size*math.sin(ang-.45)); p2=(b[0]-size*math.cos(ang+.45),b[1]-size*math.sin(ang+.45)); d.polygon([b,p1,p2],fill=color)
    if label:
        x,y=ly or points[len(points)//2]; bb=d.textbbox((x,y),label,font=F["small"]); d.rounded_rectangle((bb[0]-8,bb[1]-4,bb[2]+8,bb[3]+4),radius=7,fill=(250,252,255)); d.text((x,y),label,font=F["small"],fill=ink)
def node(box,title,sub,fill=white):
    rr(box,fill,"#4C83CB",12,3); d.line((box[0],box[1]+50,box[2],box[1]+50),fill="#7BA9DA",width=2)
    centered((box[0]+12,box[1]+3,box[2]-12,box[1]+48),title,F["label"])
    centered((box[0]+16,box[1]+53,box[2]-16,box[3]-10),sub,F["body"])

centered((80,30,2120,100),"BIỂU ĐỒ TRIỂN KHAI HỆ THỐNG VINAPAY",F["title"])
centered((120,100,2080,150),"Hệ thống tiếp nhận và xử lý khiếu nại giao dịch ví điện tử",F["sub"],"#52657F")

# client
rr((70,220,510,630),aqua,"#2563EB",20,4); centered((85,228,495,282),"THIẾT BỊ NGƯỜI DÙNG",F["head"])
rr((112,310,468,580),"#D2EFF9","#2874C8",18,3); centered((122,315,458,365),"Trình duyệt Web",F["label"])
node((145,390,435,535),"Ứng dụng VinaPay","Giao diện khách hàng\nCổng nhân viên xử lý L1–L4",white)

# server cloud enclosure
rr((630,195,1650,1055),aqua,"#2563EB",22,4); centered((650,203,1630,258),"MÁY CHỦ ỨNG DỤNG · DOCKER COMPOSE",F["head"])
rr((680,285,1600,980),"#CDEBF6","#2874C8",18,3); centered((700,290,1580,340),"Mạng triển khai trên máy chủ",F["label"])

# reverse proxy
node((980,370,1320,495),"Caddy 2","Reverse proxy · TLS/HTTPS\nCổng công khai 80 / 443",white)
# frontend/backend
node((735,595,1085,755),"Frontend · Vinext","React 19 · Node.js 22\nWeb runtime :3000",white)
node((1190,595,1545,755),"Backend API · FastAPI","Python 3.11 · Uvicorn\nREST API :8000",white)
# backend data/index
rr((1165,805,1570,930),pale,"#5B8FCB",14,3); centered((1180,812,1555,855),"Dữ liệu ứng dụng",F["label"])
rr((1200,865,1390,915),white,"#6B9BD1",10,2); centered((1205,866,1385,914),"ChromaDB\nChỉ mục RAG",F["small"])
rr((1410,865,1540,915),white,"#6B9BD1",10,2); centered((1415,866,1535,914),"/app/data\nVolume",F["small"])

# database enclosure
rr((1715,300,2120,740),aqua,"#2563EB",20,4); centered((1730,310,2105,365),"MẠNG DỮ LIỆU RIÊNG",F["head"])
rr((1760,410,2075,670),"#DDF3FB","#2874C8",18,3); centered((1770,415,2065,465),"Container Cơ sở dữ liệu",F["label"])
rr((1800,500,2035,625),white,"#6B9BD1",15,3); centered((1810,504,2025,555),"PostgreSQL 16",F["label"]); centered((1810,558,2025,615),"CSDL giao dịch\nTCP 5432 · Volume",F["small"])

# external providers
rr((1715,825,2120,1095),orange,"#D08A20",20,4); centered((1730,836,2105,890),"DỊCH VỤ TÍCH HỢP",F["head"])
node((1760,920,2075,1045),"Nhà cung cấp LLM","Mistral / OpenAI / Gemini\nHTTPS · bật theo API key",white)

# arrows
arrow([(435,455),(590,455),(590,405),(980,405)],"HTTPS · APP_DOMAIN / API_DOMAIN",(600,367),False,blue,4)
arrow([(980,495),(980,570),(900,570),(900,595)],"Reverse proxy → Frontend :3000",(690,538),False,line,3)
arrow([(1320,435),(1460,435),(1460,570),(1360,570),(1360,595)],"/api · Reverse proxy → API :8000",(1335,520),False,line,3)
arrow([(1365,755),(1365,805)],"Đọc/ghi chỉ mục",(1385,770),False,line,3)
arrow([(1545,665),(1650,665),(1650,565),(1800,565)],"TCP/IP · PostgreSQL :5432",(1558,610),False,line,4)
arrow([(1545,700),(1660,700),(1660,980),(1760,980)],"HTTPS · LLM (tùy cấu hình)",(1553,935),True,"#B7791F",3)

# footer notes
rr((70,760,510,1140),"#F2F7FF","#94A9C6",16,2); text(100,795,"Ghi chú triển khai",F["label"])
d.multiline_text((100,850),"• Caddy kết thúc TLS và định tuyến\n  tên miền giao diện / API.\n\n• Backend và PostgreSQL dùng mạng\n  dữ liệu nội bộ; DB không mở cổng\n  trực tiếp ra Internet.\n\n• ChromaDB và dữ liệu RAG được lưu\n  bền vững qua volume backend.",font=F["body"],fill=ink,spacing=8)

# caption
centered((160,1160,2040,1215),"Hình 2.xx: Biểu đồ triển khai hệ thống tiếp nhận và xử lý khiếu nại VinaPay",F["caption"],"#222222")
centered((160,1230,2040,1320),"Luồng triển khai production theo compose.prod.yml; các kết nối và cổng được thể hiện theo cấu hình hiện có.",F["small"],"#58677D")
OUT.parent.mkdir(parents=True,exist_ok=True); im.save(OUT,optimize=True)
print(OUT)

