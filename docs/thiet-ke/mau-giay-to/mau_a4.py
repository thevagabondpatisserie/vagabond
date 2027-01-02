import re,io,base64,sys,os
import numpy as np
from PIL import Image
from html import escape as e
DAY=os.path.dirname(os.path.abspath(__file__))
R=os.path.normpath(DAY+'/../../../vagabond/public')
# npm i @fontsource/ibm-plex-mono; phong Inter cua may
NM=os.environ.get('PHONG_NPM',DAY+'/node_modules/@fontsource')
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
def ff(n,p,w=400,st='normal',ur=''):
    return f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{st};src:url(data:font/{'woff2' if p.endswith('2') else 'otf'};base64,{b64(p)}){';unicode-range:'+ur if ur else ''}}}"
VN='U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB'
F=ff('Vaga',f'{R}/mau_in/VagabondSans-Regular.otf')
for w in (400,500,700):
    for s,u in (('latin',''),('vietnamese',VN)):
        F+=ff('Plex',f'{NM}/ibm-plex-mono/files/ibm-plex-mono-{s}-{w}-normal.woff2',w,'normal',u)
for w,n in((400,'Regular'),(500,'Medium'),(700,'Bold'),(900,'Black')): F+=ff('ID',f'/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf',w)
F+=ff('ID','/usr/share/fonts/opentype/inter/InterDisplay-Italic.otf',400,'italic')
LOGO=open(f'{R}/images/logo-den.svg').read()
def word(bg): return re.sub(r'<svg [^>]*>','<svg viewBox="33.45 -.3 81.6 23.4" xmlns="http://www.w3.org/2000/svg" style="width:100%;display:block">',LOGO,count=1).replace('</svg>',f'<rect x="83" y="20.35" width="8" height="6" fill="{bg}"/></svg>')
def logo(w,mau='#101214'): return re.sub(r'<svg [^>]*>',f'<svg viewBox="0 0 116.916 50.41" xmlns="http://www.w3.org/2000/svg" style="width:{w};display:block">',LOGO,count=1).replace('#000',mau)
def tinh(i,n):
    a=Image.open(f'{R}/web_order/ho-chieu/hanh-tinh-{i}.webp').convert('RGBA');a=a.crop(a.getbbox())
    bg=Image.new('RGBA',a.size,'white');bg.alpha_composite(a)
    v=np.asarray(bg.convert('L').resize((n,round(n*a.height/a.width)),Image.LANCZOS)).astype(float)/255
    v=np.clip((v-.12)/.8,0,1)**.8;H,W=v.shape
    for y in range(H):
        for x in range(W):
            o=v[y,x];q=1. if o>.5 else 0.;v[y,x]=q;d=(o-q)/8
            for dx,dy in((1,0),(2,0),(-1,1),(0,1),(1,1),(0,2)):
                if 0<=x+dx<W and y+dy<H:v[y+dy,x+dx]+=d
    k=(v<=.5).astype('uint8')*255
    im=Image.fromarray(np.dstack([np.full_like(k,16),np.full_like(k,18),np.full_like(k,20),k]),'RGBA').resize((W*4,H*4),0)
    b=io.BytesIO();im.save(b,'PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
m=lambda n:f'{n:,}'.replace(',','.')
# ---- du lieu GIA
HANG=[('Sữa thanh trùng 4,3% béo','Pasteurized milk',[('Nhãn hiệu','Meiji'),('Xuất xứ','Thái Lan'),('Quy cách','Hộp 946 ml')],'Hộp',60,45000),
('Kem tươi whipping','Whipping cream',[('Nhãn hiệu','Elle & Vire'),('Xuất xứ','Pháp'),('Quy cách','Hộp 1 lít, thùng 12 hộp')],'Hộp',48,155000),
('Bơ lạt','Unsalted butter',[('Nhãn hiệu','Échiré'),('Xuất xứ','Pháp'),('Quy cách','Cuộn 1 kg')],'Kg',20,420000),
('Hộp bánh kem ribbon nhỏ','Cake box, small',[('Quy cách','150 x 150 x 150 mm'),('Chất liệu','Ivory 350 gsm'),('In ấn','2 màu 1 mặt, cán mờ')],'Cái',500,8560)]
TAM=sum(h[4]*h[5] for h in HANG);THUE=round(TAM*.08);TONG=TAM+THUE
CT=dict(ten='CÔNG TY TNHH PATISSERIE VAGABOND',mst='0318561568',dc='9 Trần Cao Vân, Phường Sài Gòn, TP.HCM',web='thevagabondpatisserie.com')
NCC='Công ty TNHH Thực Phẩm Mẫu'
CHI=[('31/12/2026','HDM-000001','0000123','Sữa, kem, bơ tuần 52','Theo đơn DMH-261231-000000',9861000),
('31/12/2026','HDM-000002','0000124','Hộp bánh kem ribbon nhỏ','Theo đơn DMH-261231-000000',4622400),
('30/12/2026','HDM-000003','0000119','Bột mì T55, 10 bao','Theo đơn DMH-261230-000000',5940000)]
TC=sum(c[5] for c in CHI)
CHU='Hai mươi triệu bốn trăm hai mươi ba nghìn bốn trăm đồng'
assert TC==20423400
def n2(v,a,c=''): return f'<span class="nh {c}"><b>{v}</b><i>{a}</i></span>'
def th(cs): return '<tr>'+''.join(f'<th class="{c}">{v}<i>{a}</i></th>' for v,a,c in cs)+'</tr>'
def bang(loai):
    if loai=='dmh':
        r=th([('#','','so'),('Tên hàng','Item','t'),('ĐVT','Unit','g'),('SL','Qty','p'),('Đơn giá','Price','p'),('VAT','','p'),('Thành tiền','Amount','p')])
        for i,(a,b,tt,u,q,g) in enumerate(HANG,1):
            r+=f'<tr><td class="so">{i:02d}</td><td class="t"><b>{a}</b><i>{b}</i><div class="tt">'+''.join(f'<span><em>{x}:</em> {e(y)}</span>' for x,y in tt)+f'</div></td><td class="g">{u}</td><td class="p">{m(q)}</td><td class="p">{m(g)}</td><td class="p">8%</td><td class="p d">{m(q*g)}</td></tr>'
    else:
        r=th([('#','','so'),('Ngày','Date','g'),('Số chứng từ','Document no.','g'),('Hoá đơn NCC','Invoice no.','g'),('Nội dung','Description','t'),('Số tiền','Amount','p')])
        for i,(d,s,h,nd,p,t) in enumerate(CHI,1):
            r+=f'<tr><td class="so">{i:02d}</td><td class="g">{d}</td><td class="g">{s}</td><td class="g">{h}</td><td class="t"><b>{nd}</b><div class="tt"><span>{p}</span></div></td><td class="p d">{m(t)}</td></tr>'
    return f'<table class="{loai}">{r}</table>'
def ky(loai):
    o=[('Người đề nghị','Requested by'),('Kế toán trưởng','Chief accountant'),('Giám đốc','Director')] if loai!='dmh' else [('Người đặt hàng','Ordered by'),('Nhà cung cấp xác nhận','Confirmed by supplier')]
    return '<div class="ky">'+''.join(f'<div><b>{a}</b><i>{b}</i><u>Ký, ghi rõ họ tên</u></div>' for a,b in o)+'</div>'
def cap(x): return ''.join(f'<div class="o {c}"><span>{a}<i>{b}</i></span><p>{v}</p></div>' for a,b,v,c in x)
def tin(loai):
    if loai=='dmh': return [('Nhà cung cấp:','Supplier',f'<b>{NCC}</b><br>Mã NC000000<br>12 Đường Mẫu, TP.HCM','r'),('Giao tới:','Deliver to','<b>Kho Trần Cao Vân</b><br>9 Trần Cao Vân, Phường Sài Gòn<br>Người nhận: Thủ kho<br>0900 000 000','r'),('Ngày cần hàng:','Required date','<b>02/01/2027</b><br>07:00 - 10:00','')]
    return [('Thanh toán cho:','Pay to',f'<b>{NCC}</b><br>Mã NC000000','r'),('Tài khoản nhận:','Beneficiary account','<b>0000 0000 0000</b><br>Ngân hàng Mẫu','r'),('Nội dung chuyển khoản:','Transfer remark','<b>VAGABOND APP<br>261231 000000</b>','')]
SO={'dmh':'DMH-261231-000000','app':'APP-261231-000000'}
TEN={'dmh':('Đơn đặt hàng','Purchase order'),'app':('Giấy đề nghị thanh toán','Payment request')}
DK='Giao đúng nhãn hiệu, xuất xứ, quy cách đã ghi. Hàng còn ít nhất 2/3 hạn sử dụng. Ghi số đơn đặt hàng trên phiếu giao và hoá đơn.'
def cong(loai):
    if loai=='dmh': return [('Tạm tính','Subtotal',m(TAM)),('Thuế GTGT 8%','VAT',m(THUE))]
    return [('Số chứng từ','Documents','3'),('Hình thức','Method','Chuyển khoản')]
def dcong(loai): return ''.join(f'<div class="dc"><span>{a}<i>{b}</i></span><b>{c}</b></div>' for a,b,c in cong(loai))
def tong(loai): return m(TONG if loai=='dmh' else TC)
def duoi(loai): return f'<b>Điều kiện giao nhận</b>{DK}' if loai=='dmh' else f'<b>Bằng chữ</b>{CHU}.'
BASE=F+"""*{margin:0;padding:0;box-sizing:border-box}@page{size:A4;margin:0}html{-webkit-print-color-adjust:exact}
body{width:210mm;height:297mm;position:relative;overflow:hidden;color:#101214;font-family:ID;font-size:9pt;line-height:1.38;}
i{display:block;font-size:.86em;font-weight:400;color:#6d675f}u{text-decoration:none}table{border-collapse:collapse;width:100%}td,.dc b{font-variant-numeric:tabular-nums}.nw{white-space:nowrap}td,th{text-align:left;vertical-align:top;font-weight:400}
.p{text-align:right!important;white-space:nowrap}.g{white-space:nowrap}.t>i{display:inline;margin-left:1.6mm}.tt span{margin-right:3mm;white-space:nowrap}.tt em{font-style:normal;color:#6d675f}.d{font-weight:700}
.tin{display:flex}.o{flex:1}.o span{display:block}.ky{display:flex}.ky>div{flex:1}.ky b,.ky i,.ky u{display:block}.dc{display:flex;justify-content:space-between}.dc i{display:inline;margin-left:1.5mm}
"""
def A(l):
    css="""body{padding:11mm 12mm;background:#fff}.w{margin:0}.hd{display:flex;justify-content:space-between;font:500 7.6pt/1.45 Plex;margin-top:3.5mm}
.r{border-top:1.1mm solid #101214;margin-top:4mm}.ti{display:flex;justify-content:space-between;align-items:flex-end;padding:4mm 0 5mm}.ti h1{font:900 25pt/1 ID;letter-spacing:-.03em}.ti h1 i{font:400 10pt/1 ID;font-style:italic;letter-spacing:0;margin-top:1.8mm}.ti div{font:500 9.5pt/1.5 Plex;text-align:right}
.tin{border-top:.35mm solid #101214;padding:3mm 0 5mm;gap:6mm}.o.r{border:0;margin:0}.o span{font-size:8pt;margin-bottom:1.6mm}.o b{font-size:10pt}
th{border-top:1.1mm solid #101214;border-bottom:.35mm solid #101214;padding:2mm 2mm 2mm 0;font-size:8.4pt;font-weight:700}td{padding:2.7mm 2mm 2.7mm 0;border-bottom:.2mm solid #b9b3a8}td.p,td.g,td.so{font:400 8.8pt/1.5 Plex}td.d{font-weight:700}td b{font-size:10.4pt}.tt{font-size:8.2pt;margin-top:.6mm}td:last-child,th:last-child{padding-right:0}.so{width:9mm}
.band{position:absolute;left:0;right:0;bottom:49mm;background:#4FDCF2;padding:5mm 12mm 4mm;display:flex;justify-content:space-between;align-items:stretch}.band .l{width:62mm;display:flex;flex-direction:column;justify-content:space-between}.band i{color:#101214}.band .dc{font-size:9pt}.band .dc b{font-family:Plex}.band .to{font:400 62pt/.92 Vaga;text-align:right}.band .to small{font-size:30pt}.band .tl{font-weight:900;font-size:13pt}
.cu{position:absolute;left:12mm;right:12mm;bottom:9mm;height:36mm;display:flex;gap:8mm}.cu .g1{width:52mm;font-size:8.2pt}.cu .g1 b{display:block;font-size:9pt;margin-bottom:1mm}.ky{flex:1;gap:5mm}.ky>div{border-top:.35mm solid #101214;padding-top:1.8mm}.ky u{font-size:7.6pt;color:#6d675f;margin-top:20mm}"""
    return css,f"""<div class="w">{word('#fff')}</div><div class="hd"><span>{CT['ten']}<br>MST {CT['mst']}</span><span style="text-align:right">{CT['dc']}<br>{CT['web']}</span></div><div class="r"></div>
<div class="ti"><h1>{TEN[l][0]}<i>{TEN[l][1]}</i></h1><div><b>{SO[l]}</b><br>31/12/2026{KG[l]}</div></div><div class="tin">{cap(tin(l))}</div>{bang(l)}
<div class="band"><div class="l"><div>{dcong(l)}</div><div class="tl">Tổng cộng<i style="font-size:8.5pt">Total</i></div></div><div class="to">{tong(l)}<small> đ</small></div></div><div class="cu"><div class="g1">{duoi(l)}</div>{ky(l)}</div>"""
# chu ky tu
G={'V':r""" __   __
/_/\ /_/\
\ \ \\ \ \
\ \ \\ \ \
\ \ \\ \ \
\ \_\/ / /
\____/_/""",'A':r""" _______
/______/\
\   _  \ \
\  (_) \ \
\   __ \ \
\  \\  \ \
\__\/\__\/""",'G':r""" _______
/______/\
\   ___\/
\  \ ____
\  \/_  /\
\  \_\ \ \
\______\/""",'B':r""" _______
/______/\
\   _  \ \
\  (_) \/
\   _  \ \
\  (_) \ \
\______\/""",'O':r""" _______
/______/\
\  ___ \ \
\ \  \ \ \
\ \  \ \ \
\ \__\ \ \
\______\/""",'N':r""" ___  __
/__/\/_/\
\  \\\ \ \
\   \\ \ \
\ \    \ \
\ \\   \ \
\_\/\__\/""",'D':r""" _______
/______/\
\  ___ \ \
\ \  \ \ \
\ \  \ \ \
\ \_/  / /
\_____/_/"""}
def ghep(w,b=11):
    o=[[' ']*110 for _ in range(7)]
    for k,c in enumerate(w):
        for y,d in enumerate(G[c].split('\n')):
            for x,t in enumerate(d):
                if t!=' ': o[y][k*b+max(0,y-2)+x]=t
    return '\n'.join(''.join(r).rstrip() for r in o)
KG={'dmh':'','app':'<br>Kính gửi: Ban Giám đốc'}
def B(l):
    H=ghep('VAGABOND')
    g='<div class="gc"></div>'
    css="""body{padding:11mm 12mm;background:#fff;font:400 8.6pt/1.5 Plex}pre{font:700 9.72pt/.98 Plex;margin:4mm 0 4mm;letter-spacing:0}i{font-style:normal;color:#6d675f}b{font-weight:700}
.sao{height:3mm;overflow:hidden;white-space:nowrap;font:500 9pt/1 Plex;letter-spacing:0}.gc{border-top:.4mm dashed #101214;margin:3mm 0}.hd{display:flex;justify-content:space-between;margin-top:2.5mm}
.ti{display:flex;justify-content:space-between;align-items:center;background:#4FDCF2;margin:4mm -12mm;padding:4mm 12mm}.ti h1{font:700 23pt/1 Plex;letter-spacing:-.04em;text-transform:uppercase}.ti div{text-align:right;font-weight:500}.ti i{color:#101214}
.tin{gap:6mm}.o span{margin-bottom:1mm}.o i{line-height:1.2}
th{font-weight:700;padding:0 1.5mm 2.4mm 0;border-bottom:.4mm dashed #101214}td{padding:2.6mm 1.5mm 0 0}tr:nth-child(2) td{padding-top:3.4mm}td b{font-size:9.6pt}.tt{font-size:7.1pt}.tt span{margin-right:1.6mm}td:last-child,th:last-child{padding-right:0}.so{width:9mm}
.dn{position:absolute;left:12mm;right:12mm;bottom:11mm}.dc{line-height:1.7;align-items:baseline}.dc i{font-size:1em}.dc span{flex:1;display:flex;white-space:nowrap;overflow:hidden}.dc span:after{content:' ........................................................................................................................';flex:1;overflow:hidden;margin:0 2mm}.to{display:flex;justify-content:space-between;align-items:baseline;font:700 12pt/1 Plex}.to b{font:700 40pt/1 Plex;letter-spacing:-.05em;margin-right:.03em;word-spacing:-.25em}.g1 b{display:block}.g1{font-size:8.2pt}.ky{gap:5mm}.ky u{color:#6d675f;margin-top:21mm;border-top:.4mm dashed #101214;padding-top:1.5mm;font-size:7.8pt}"""
    sao='<div class="sao">'+'*'*140+'</div>'
    return css,f"""{sao}<pre>{e(H)}</pre>{sao}<div class="hd"><span>{CT['ten']}<br>MST {CT['mst']}</span><span style="text-align:right">{CT['dc']}<br>{CT['web']}</span></div>
<div class="ti"><h1>{TEN[l][0]}</h1><div>{SO[l]}<br>31/12/2026{KG[l]}</div></div><div class="tin">{cap(tin(l))}</div>{g}{bang(l)}
<div class="dn">{g}{dcong(l)}{g}<div class="to"><span>TỔNG CỘNG<i style="font-weight:400;font-size:8.5pt;margin-top:1.5mm">Total</i></span><b>{tong(l)} đ</b></div>{g}<div class="g1">{duoi(l)}</div>{g}{ky(l)}</div>"""
def C(l):
    css="""body{background:#fff}.cot{position:absolute;left:0;top:0;bottom:0;width:58mm;background:#4FDCF2}h1{position:absolute;left:9mm;top:VTOPmm;font:900 VCOpt/1 ID;letter-spacing:-.03em}h1 span{display:block;white-space:nowrap}
.lg{position:absolute;right:11mm;top:11mm}.tr{position:absolute;left:9mm;width:42mm;top:88mm;bottom:11mm;display:flex;flex-direction:column}.cot i,.tr i{color:#101214}.o{flex:none;margin-bottom:5.5mm;font-size:8.6pt}.o span{font-size:7.8pt;margin-bottom:.8mm}.o span i{display:inline;margin-left:1.2mm}.o b{font-size:10pt;line-height:1.2}.ph{margin-top:auto;font-size:7.6pt}
.ph b{display:block}.ph .g1{margin-bottom:6mm}.ni{position:absolute;left:66mm;right:11mm;top:88mm}
th{font-size:8.2pt;font-weight:700;padding:0 2.5mm 2mm 0;border-bottom:.9mm solid #101214}td{padding:2.7mm 2.5mm 2.7mm 0;border-bottom:.2mm solid #101214;font-size:8.8pt}td b{font-size:10pt}.tt{font-size:8pt}.tt span{display:block}td:last-child,th:last-child{padding-right:0}.so{width:7mm}
.dn{position:absolute;left:66mm;right:11mm;bottom:11mm}.dc{line-height:1.8}.tl{display:flex;justify-content:space-between;align-items:flex-end;border-top:.9mm solid #101214;margin-top:2mm;padding-top:3mm;font-weight:700;font-size:10pt}.tl b{font:900 41pt/.9 ID;letter-spacing:-.03em}.ky{margin-top:7mm;gap:4mm}.ky>div{border-top:.2mm solid #101214;padding-top:1.5mm}.ky u{font-size:7.4pt;color:#6d675f;margin-top:22mm}
.app td:not(:last-child),.app th:not(:last-child){padding-right:1.8mm}.app td.g{font-size:8.2pt}.app td b{font-size:9pt}.app .tt{font-size:7.2pt}"""
    ds=['đơn đặt','hàng'] if l=='dmh' else ['giấy đề nghị','thanh toán']
    css=css.replace('VCO','98' if l=='dmh' else '78').replace('VTOP','8' if l=='dmh' else '14')
    x=[('Số:','No.',f'<b>{SO[l]}</b><br>31/12/2026{KG[l]}','')]+tin(l)
    x=[(a,b,v.replace('Công ty TNHH Thực','Công ty TNHH<br>Thực').replace('Vân, Phường','Vân<br>Phường'),k) for a,b,v,k in x]
    return css,f"""<div class="cot"></div><h1>{''.join(f'<span>{d}</span>' for d in ds)}</h1>
<div class="tr">{cap(x)}<div class="ph"><div class="g1">{duoi(l)}</div>{logo('40mm')}<b style="margin-top:4mm">CÔNG TY TNHH<br>PATISSERIE VAGABOND</b>MST {CT['mst']}<br>9 Trần Cao Vân<br>Phường Sài Gòn, TP.HCM<br>{CT['web']}</div></div><div class="ni">{bang(l)}</div>
<div class="dn">{dcong(l)}<div class="tl"><span>Tổng cộng<i>Total</i></span><b>{tong(l)} đ</b></div>{ky(l)}</div>"""
def D(l):
    css="""body{background:#4FDCF2;padding:11mm 12mm}i,.tt em{color:#101214!important}.ht{position:absolute;right:-20mm;top:-26mm;width:106mm}.ct{font-size:8.2pt;margin-top:4mm}h1{font:400 VCOpt/.98 Vaga;margin:VTOPmm -1mm 0;white-space:nowrap;position:relative}
.ti{display:flex;justify-content:space-between;font-size:9.6pt;border-top:.9mm solid #101214;margin-top:3mm;padding-top:2mm}.ti i{display:inline}.tin{gap:6mm;margin-top:5mm}.o span{font-size:8pt;margin-bottom:1mm}.o span i{display:inline;margin-left:1.3mm}.o b{font-size:10.4pt}table{margin-top:6mm}
th{font-size:8.2pt;font-weight:700;padding:1.8mm 2mm 1.8mm 0;border-top:.9mm solid #101214;border-bottom:.25mm solid #101214}td{padding:2.5mm 2mm 2.5mm 0;border-bottom:.25mm solid #101214}td b{font-size:10.4pt}.tt{font-size:8.2pt}td:last-child,th:last-child{padding-right:0}.so{width:9mm}
.dn{position:absolute;left:0;right:0;bottom:0;background:#101214;color:#4FDCF2;padding:6mm 12mm 6mm;display:flex;justify-content:space-between;align-items:flex-end}.dn i{color:#4FDCF2!important}.dn .l{width:58mm}.dn .tl{font-weight:700;margin-top:3mm;font-size:12pt}.dn .to{font:400 60pt/.86 Vaga}.dn small{font-size:28pt}
.cu{position:absolute;left:12mm;right:12mm;bottom:42mm;height:38mm;display:flex;gap:8mm}.g1{width:52mm;font-size:8.2pt}.g1 b{display:block}.ky{flex:1;gap:5mm}.ky>div{border-top:.25mm solid #101214;padding-top:1.6mm}.ky u{font-size:7.6pt;margin-top:19mm}"""
    css=css.replace('VCO','93' if l=='dmh' else '56').replace('VTOP','15' if l=='dmh' else '26')
    return css,f"""<img class="ht" src="{tinh(HT[l],250)}"><div style="position:relative">{logo('42mm')}<div class="ct"><b>{CT['ten']}</b><br>MST {CT['mst']}<br>{CT['dc']}</div></div>
<h1>{TEN[l][0].upper()}</h1><div class="ti"><span><b>{TEN[l][1]}</b></span><span>{SO[l]}</span><span>31/12/2026{KG[l].replace('<br>',' &nbsp; ')}</span></div><div class="tin">{cap(tin(l))}</div>{bang(l)}
<div class="cu"><div class="g1">{duoi(l)}</div>{ky(l)}</div><div class="dn"><div class="l">{dcong(l)}<div class="tl">Tổng cộng<i>Total</i></div></div><div class="to">{tong(l)}<small> đ</small></div></div>"""
HT={'dmh':1,'app':8}
if __name__=='__main__':
    import subprocess
    O=os.path.abspath(sys.argv[1]);ch=sys.argv[2] if len(sys.argv)>2 else 'ABCD';sc=sys.argv[3] if len(sys.argv)>3 else '1'
    for k in ch:
        for l in('dmh','app'):
            c,h=globals()[k](l);open(f'{O}/{k}-{l}.html','w').write(f'<!doctype html><html lang=vi><meta charset=utf-8><style>{BASE}{c}</style><body class="{l}">{h}</body></html>')
    subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'chup.cjs'),O,ch,sc],check=True)
    for k in ch:
        a=[Image.open(f'{O}/{k}-{l}.png') for l in('dmh','app')];w,h=a[0].size;im=Image.new('RGB',(2*w+60,h+40),'#8d8f92')
        im.paste(a[0],(20,20));im.paste(a[1],(w+40,20));im.save(f'{O}/{k}.png')
