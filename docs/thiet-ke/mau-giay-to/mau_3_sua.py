"""Mẫu 3 bản sửa theo góp ý của Codex: nằm trọn vùng in 180 x 267 mm của mau_in/le_in.py,
bảng dùng hết chiều ngang, có trang tiếp nối, tách tổng hồ sơ khỏi số đề nghị chuyển.
Bố cục chỉ dùng bảng và khối thường (không flex, không grid)."""
import os,sys,subprocess
import mau_a4 as M
from mau_a4 import m,logo,CT,HANG,CHI
CSS=M.F+"""*{margin:0;padding:0;box-sizing:border-box}html{-webkit-print-color-adjust:exact}@page{size:A4;margin:0}
body{color:#101214;font:400 10.5pt/1.36 ID;background:#fff}.trang{width:210mm;height:297mm;padding:15mm;position:relative;overflow:hidden;page-break-after:always}.trang:last-child{page-break-after:auto}
i{font-size:.9em;font-weight:400;color:#55504a}table{width:100%;border-collapse:collapse;table-layout:fixed}td,th{text-align:left;vertical-align:top;font-weight:400}
.dau{position:relative;height:@D@mm}.xanh{position:absolute;left:0;top:0;width:58mm;height:100%;background:#4FDCF2}.dau h1{position:absolute;left:5mm;top:@T@mm;font:900 @C@pt/1 ID;letter-spacing:-.03em;white-space:nowrap}.lg{position:absolute;right:0;top:0}
.tin{margin-top:5mm}.tin td{padding-right:2mm;font-size:10pt;line-height:1.36}.tin td:last-child{padding-right:0;width:51mm}.tin span{display:block;font-size:9.5pt;margin-bottom:.8mm}.tin b{font-size:11pt}
.hang{margin-top:5mm}.hang th{font-size:9.5pt;font-weight:700;padding:0 2mm 1.8mm 0;border-bottom:.9mm solid #101214;line-height:1.3}.hang th i{display:block}.hang th.t i{display:inline;margin-left:1.4mm}
.hang td{padding:2.1mm 2mm 2mm 0;border-bottom:.25mm solid #101214;font-variant-numeric:tabular-nums}.hang tr{page-break-inside:avoid}.hang td b.n{font-size:12pt}.hang td i{margin-left:1.4mm}.tt{font-size:10.5pt;margin-top:.3mm}.tt span{margin-right:4mm;white-space:nowrap}
.hang tr.m td{border:0;padding-bottom:0}.hang tr.q td{padding-top:.2mm;padding-bottom:2.2mm;font-weight:400}.hang .p{text-align:right;white-space:nowrap}.hang td:last-child,.hang th:last-child{padding-right:0;font-weight:700}
.cuoi{position:absolute;left:15mm;right:15mm;bottom:15mm}.cg td{padding:.5mm 0;font-size:11pt}.cg td:last-child{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}.to{border-top:.9mm solid #101214;margin-top:1.5mm}.to td{padding-top:2.5mm;vertical-align:bottom}.to b.l{font-size:13pt;display:block}.to .so{font:900 @S@pt/.95 ID;letter-spacing:-.015em;text-align:right;white-space:nowrap}
.chu{font-size:10pt;margin-top:2.5mm}.ky{margin-top:4mm}.ky td{border-top:.25mm solid #101214;padding-top:1.6mm;height:28mm;position:relative}.ky td.h{border:0}.ky i{display:block}.ky u{position:absolute;bottom:0;left:0;text-decoration:none;font-size:9pt;color:#55504a}
.chan{font-size:9pt;border-top:.25mm solid #101214;margin-top:4mm;padding-top:1.8mm}.chan td:last-child{text-align:right}
.in .xanh{background:none;border-top:2.4mm solid #101214;width:100%}.in .dau .xanh{height:0}.in .dau h1{left:-1mm}.in .lg{top:7mm}.in .dau h1{margin-top:3mm}.tiep{position:relative;height:17mm}.tiep .xanh{width:30mm}.tiep h1{position:absolute;left:4mm;top:4.5mm;font:900 21pt/1 ID;letter-spacing:-.02em;white-space:nowrap}.tiep div.s{position:absolute;right:0;top:4mm;text-align:right;font-weight:700}
"""
def css(vc,vd,vt,vs): return CSS.replace('@C@',str(vc)).replace('@D@',str(vd)).replace('@T@',str(vt)).replace('@S@',str(vs))
def tin(x): return '<table class="tin"><tr>'+''.join(f'<td>'+''.join(f'<span>{a}: <i>{b}</i></span>{v}' for a,b,v in [o])+'</td>' for o in x)+'</tr></table>'
def ky(x):
    return '<table class="ky"><tr>'+'<td class="h" style="width:5mm"></td>'.join(f'<td><b>{a}</b><i>{b}</i><u>Ký, ghi rõ họ tên</u></td>' for a,b in x)+'</tr></table>'
def chan(so,t): return f'<table class="chan"><tr><td style="width:75%"><b>{CT["ten"]}</b>, MST {CT["mst"]}<br>{CT["dc"]}, {CT["web"]}</td><td>{so}<br>Trang {t}</td></tr></table>'
def cong(x): return '<table class="cg">'+''.join(f'<tr><td>{a} <i>{b}</i></td><td>{c}</td></tr>' for a,b,c in x)+'</table>'
def to(a,b,n): return f'<table class="to"><tr><td style="width:44mm"><b class="l">{a}</b><i>{b}</i></td><td class="so">{m(n)} đ</td></tr></table>'
def bang_mua(h,d=1):
    r='<table class="hang"><tr><th style="width:8mm">#</th><th class="t">Tên hàng<i>Item</i></th><th style="width:13mm">ĐVT<i>Unit</i></th><th class="p" style="width:14mm">SL<i>Qty</i></th><th class="p" style="width:20mm">Đơn giá<i>Price</i></th><th class="p" style="width:12mm">Thuế<i>VAT</i></th><th class="p" style="width:29mm">Thành tiền<i>Amount</i></th></tr>'
    for i,(a,b,tt,u,q,g) in enumerate(h,d):
        r+=f'<tr class="m"><td>{i:02d}</td><td><b class="n">{a}</b><i>{b}</i></td><td>{u}</td><td class="p">{m(q)}</td><td class="p">{m(g)}</td><td class="p">8%</td><td class="p">{m(q*g)}</td></tr><tr class="q"><td></td><td colspan="6" class="tt">'+' '.join(f'<span><i style="margin:0">{x}:</i> {y}</span>' for x,y in tt)+'</td></tr>'
    return r+'</table>'
def dau(ds): return f'<div class="dau"><div class="xanh"></div><h1>{"<br>".join(ds)}</h1><div class="lg">{logo("36mm")}</div></div>'
TT_MUA=[('Số','No.','<b>DMH-261231-000000</b><br>31/12/2026<br>Cần hàng: <b style="font-size:1em">02/01/2027</b><br>07:00 - 10:00'),('Nhà cung cấp','Supplier','<b>Công ty TNHH<br>Thực Phẩm Mẫu</b><br>Mã NC000000<br>MST 0000000000'),('Giao tới','Deliver to','<b>Kho Trần Cao Vân</b><br>9 Trần Cao Vân<br>Phường Sài Gòn<br>Thủ kho, 0900 000 000'),('Thanh toán','Payment terms','<b>Trong 30 ngày</b><br>từ ngày nhận hoá đơn.<br>Đơn giá chưa gồm<br>thuế GTGT.')]
DK='<div class="chu"><b>Điều kiện giao nhận.</b> '+M.DK+'</div>'
KY2=[('Người đặt hàng','Ordered by'),('Nhà cung cấp xác nhận','Confirmed by supplier')]
KY3=[('Người đề nghị','Requested by'),('Kế toán trưởng','Chief accountant'),('Giám đốc','Director')]
def cuoi_mua(h,t):
    a=sum(x[4]*x[5] for x in h);v=round(a*.08)
    return '<div class="cuoi">'+cong([('Tạm tính','Subtotal',m(a)),('Thuế GTGT 8%','VAT',m(v))])+to('Tổng cộng','Total',a+v)+DK+ky(KY2)+chan('DMH-261231-000000',t)+'</div>'
def mua():
    return css(70,56,3,46),f'<div class="trang">{dau(["đơn đặt","hàng"])}{tin(TT_MUA)}{bang_mua(HANG)}{cuoi_mua(HANG,"1/1")}</div>'
THEM=[('Bột mì T55','French flour T55',[('Nhãn hiệu','Mẫu A'),('Xuất xứ','Pháp'),('Quy cách','Bao 25 kg')],'Bao',400,660000),('Sô cô la đen 70% dạng viên dùng cho ganache','Dark chocolate 70%',[('Nhãn hiệu','Mẫu B'),('Xuất xứ','Bỉ'),('Quy cách','Túi 5 kg')],'Kg',900,512000),('Đường cát trắng','Sugar',[('Nhãn hiệu','Mẫu C'),('Xuất xứ','Việt Nam'),('Quy cách','Bao 50 kg')],'Kg',5000,24500)]
def dai():
    h=((HANG+THEM)*3)[:17]
    p=9
    return css(70,56,3,46),f'<div class="trang">{dau(["đơn đặt","hàng"])}{tin(TT_MUA)}{bang_mua(h[:p])}<div class="cuoi">{chan("DMH-261231-000000","1/2")}</div></div>'+''.join(f'<div class="trang"><div class="tiep"><div class="xanh"></div><h1>đơn đặt hàng</h1><div class="s">DMH-261231-000000<br>31/12/2026</div></div>{bang_mua(h[a:b],a+1)}{c}</div>' for a,b,c in[(p,17,cuoi_mua(h,"2/2"))])
def tra():
    r='<table class="hang"><tr><th style="width:8mm">#</th><th style="width:25mm">Ngày hoá đơn<i>Invoice date</i></th><th style="width:28mm">Số chứng từ<i>Document no.</i></th><th style="width:24mm">Số hoá đơn<i>Invoice no.</i></th><th class="t">Nội dung<i>Description</i></th><th class="p" style="width:27mm">Số tiền<i>Amount</i></th></tr>'
    for i,(d,s,h,n,p,t) in enumerate(CHI,1):
        r+=f'<tr><td>{i:02d}</td><td>{d}</td><td>{s}</td><td>{h}<br>1C26TAA</td><td><b class="n">{n}</b><div class="tt">{p}</div></td><td class="p">{m(t)}</td></tr>'
    r+='</table>';T=sum(c[5] for c in CHI);U=5000000
    assert T-U==15423400
    t=[('Số','No.','<b>APP-261231-000000</b><br>31/12/2026<br>Kính gửi:<br>Ban Giám đốc'),('Thanh toán cho','Pay to','<b>Công ty TNHH<br>Thực Phẩm Mẫu</b><br>Mã NC000000<br>MST 0000000000'),('Tài khoản nhận','Account','<b>0000 0000 0000</b><br>CONG TY TNHH<br>THUC PHAM MAU<br>Ngân hàng Mẫu'),('Nội dung chuyển khoản','Remark','<b>VAGABOND APP<br>261231 000000</b>')]
    c='<div class="cuoi">'+cong([('Tổng hồ sơ','Total',m(T)),('Trừ đã tạm ứng','Less advance','-'+m(U))])+to('Đề nghị chuyển','Amount to pay',T-U)+'<div class="chu"><b>Bằng chữ.</b> Mười lăm triệu bốn trăm hai mươi ba nghìn bốn trăm đồng.</div>'+ky(KY3)+chan('APP-261231-000000','1/1')+'</div>'
    return css(66,56,4,46),f'<div class="trang">{dau(["giấy đề nghị","thanh toán"])}{tin(t)}{r}{c}</div>'
if __name__=='__main__':
    O=os.path.abspath(sys.argv[1]);js="""const {chromium}=require('playwright');(async()=>{const O=process.argv[1],s=+process.argv[2];const b=await chromium.launch();const g=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:s});for(const k of['mua','tra','dai','mua-in','tra-in']){const f=O+'/3s-'+k;await g.goto('file://'+f+'.html');await g.evaluate(()=>document.fonts.ready.then(()=>1));console.log(k,JSON.stringify(await g.evaluate(()=>[...document.querySelectorAll('.trang')].map(t=>{const y=t.getBoundingClientRect(),q=e=>Math.round(e.getBoundingClientRect()[e.className=='hang'?'bottom':'top']-y.top);const n=t.querySelector('.to .so'),r=document.createRange();if(n)r.selectNodeContents(n);const w=[...t.querySelectorAll('h1,td,th')].map(e=>{const z=document.createRange();z.selectNodeContents(e);return [z.getBoundingClientRect().right,e.textContent.slice(0,15)]}).filter(a=>a[0]>738.5);return [q(t.querySelector('.hang')),q(t.querySelector('.cuoi')),n?Math.round(r.getBoundingClientRect().width)+'/'+n.clientWidth:'',w]}))));const e=await g.$$('.trang');for(let i=0;i<e.length;i++)await e[i].screenshot({path:f+'-'+(i+1)+'.png'});await g.pdf({path:f+'.pdf',preferCSSPageSize:true,printBackground:true})}await b.close()})()"""
    for k,h,lop in(('mua',mua,''),('tra',tra,''),('dai',dai,''),('mua-in',mua,'in'),('tra-in',tra,'in')):
        c,b=h();open(f'{O}/3s-{k}.html','w').write(f'<!doctype html><html lang=vi><meta charset=utf-8><style>{c}</style><body class="{lop}">{b}</body></html>')
    subprocess.run(['node','-e',js,O,sys.argv[2] if len(sys.argv)>2 else '1'],check=True)
    from PIL import Image
    def ghep(ten,ps):
        a=[Image.open(f'{O}/3s-{p}.png') for p in ps];w,h=a[0].size;g=20*w//794;im=Image.new('RGB',(2*w+3*g,h+2*g),'#8d8f92')
        for i,x in enumerate(a):im.paste(x,(g+i*(w+g),g))
        im.save(f'{O}/{ten}.png')
    ghep('3s-A',['mua-1','tra-1']);ghep('3s-B',['dai-1','dai-2']);ghep('3s-C',['mua-in-1','tra-in-1'])
