"""Vẽ lại dấu huyền, dấu sắc của phông Qualy cho trang khách: dốc hơn, để không đọc nhầm thành dấu ngã (anh Việt chọn 30/12/2026).

Đọc mau_in/Qualy.otf (bản gốc, mẫu in vẫn dùng), ghi web_order/phong/qualy-dau-ro.otf. Chỉ xoay nét dấu của 60 chữ, thân chữ và bề rộng giữ nguyên.
Chạy: python3 cong_cu/chinh_dau_qualy.py (cần fonttools)."""
import math,unicodedata as U
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Identity
src='vagabond/public/mau_in/Qualy.otf'
f=TTFont(src)
gs=f.getGlyphSet(); cm=f.getBestCmap(); cff=f['CFF '].cff; td=cff.topDictIndex[0]; cs=td.CharStrings
def tach(g):
    r=RecordingPen(); gs[g].draw(r); ds=[];c=[]
    for o in r.value:
        c.append(o)
        if o[0] in('closePath','endPath'): ds.append(c); c=[]
    return ds
def hop(c):
    r=RecordingPen(); r.value=c; b=BoundsPen(None); r.replay(b); return b.bounds
xong=set(); n=0; bo=[]
for u,g in cm.items():
    d=U.normalize('NFD',chr(u)); kieu='\u0300' in d and -1 or '\u0301' in d and 1 or 0
    if not kieu or len(d)<2 or g in xong or not d[0].isalpha(): continue
    ds=tach(g); hs=[hop(c) for c in ds]
    i=max(range(len(ds)),key=lambda k:(hs[k][1]+hs[k][3]) ); b=hs[i]
    if b[3]-b[1]>260 or len(ds)<2: bo.append(chr(u)); continue
    xong.add(g); cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    T=Identity.translate(cx,cy+25).rotate(math.radians(22*kieu)).scale(.82,1).translate(-cx,-cy)
    old=cs[g]; pen=T2CharStringPen(gs[g].width,gs)
    for k,c in enumerate(ds):
        r=RecordingPen(); r.value=c; r.replay(TransformPen(pen,T) if k==i else pen)
    new=pen.getCharString(private=old.private,globalSubrs=old.globalSubrs)
    # width theo private cua chu cu
    p=old.private; w=gs[g].width; nom=getattr(p,'nominalWidthX',0); dw=getattr(p,'defaultWidthX',0)
    pr=new.program
    pen2=T2CharStringPen(None if w==dw else w-nom,gs)
    for k,c in enumerate(ds):
        r=RecordingPen(); r.value=c; r.replay(TransformPen(pen2,T) if k==i else pen2)
    cs[g]=pen2.getCharString(private=p,globalSubrs=old.globalSubrs); n+=1
f.save('vagabond/public/web_order/phong/qualy-dau-ro.otf'); print('sua',n,'bo',''.join(bo))
