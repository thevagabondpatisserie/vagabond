"""Giữ tồn cuối giao dịch, dùng hàm thật và giả I/O."""
import json
from datetime import date
from types import SimpleNamespace as D
from unittest.mock import patch
from vagabond.khung.kiem_thu.nen import ca, la, dung, gia_lap

gia_lap()
from vagabond import giu_ton_web as g


def doc(so=1, dem=False, ngay='2026-10-14'):
    return D(name='DW',ngay_nhan=ngay,pancake_id='123',snapshot=json.dumps({g.O:{'dong':{'A':so},'da_dem':dem}}))


def moi(don=(), ton=1, decor=0, dd=0, btp=None):
    # v677: ngày kia theo BTP sẵn; mặc định BTP sẵn bằng Đủ decor như ca cũ.
    vet=[]
    def sql(q,args=None,**kw):
        vet.append(q)
        if 'tabSingles' in q:return [('pancake_shop_id',)]
        if 'tabKiem Banh Dong' in q:return [D(ma_hang='A',ten_banh='Bánh A',co_the_ban=ton,da_dat=dd)]
        if 'tabBTP Banh O Dong' in q:
            # Bản giả chỉ trả cột câu SQL thật có đọc (loại 10: cột phải có trong câu).
            r = D(ma_hang='A',ten_banh='Bánh A',so_decor=decor)
            if 'so_btp' in q: r.so_btp = decor if btp is None else btp
            return [r]
        if 'tabVagabond Don Web' in q:return don
        raise AssertionError(q)
    return D(db=D(sql=sql)),vet


@ca('#476 giữ tồn: hai dòng cùng mã phải cộng trước khi kiểm')
def _():
    thieu,dong=g.tinh([{'variation_id':'A','quantity':1}]*2,{'A':(1,'Bánh')},{})
    la('thiếu',thieu,[('Bánh',1,2)]);la('giữ cộng',dong,{'A':2})


@ca('#476 giữ tồn: chiếc cuối đã giữ thì lượt sau không nhận; current read dưới khoá')
def _():
    f,vet=moi([doc()])
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        nhac,giu=g.kiem_va_giu([{'variation_id':'A','quantity':1}],'2026-10-14')
    dung('hết bánh',bool(nhac) and 'còn 0' in nhac[0])
    dung('mọi lượt đọc khoá',all('for update' in q for q in vet))
    dung('khoá chung trước đọc tồn','tabSingles' in vet[0])


@ca('#476 giữ tồn: đơn đã tính trong KB không bị trừ lần hai')
def _():
    f,_=moi([doc(dem=True)],ton=1)
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        nhac,giu=g.kiem_va_giu([{'variation_id':'A','quantity':1}],'2026-10-14')
    la('không trừ hai lần',nhac,[]);la('giữ mới',giu['dong'],{'A':1})


@ca('v671 giữ tồn ngày mai: theo Có thể bán của phiếu NGÀY MAI, chỉ đơn cùng ngày nhận trừ giữ; ngày kia không giữ')
def _():
    # Trước v671: ngày mai, ngày kia theo Đủ decor dùng chung ba ngày.
    for ngay_don, thieu in (('2026-10-15', True), ('2026-10-14', False), ('2026-10-16', False)):
        f,vet=moi([doc(ngay=ngay_don)],ton=1,decor=9)
        hoi=[]
        goc=f.db.sql
        f.db.sql=lambda q,args=None,goc=goc,hoi=hoi,**kw: hoi.append((q,args)) or goc(q,args,**kw)
        with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
            nhac,giu=g.kiem_va_giu([{'variation_id':'A','quantity':1}],'2026-10-15')
        la('đơn giữ ngày %s: thiếu' % ngay_don,bool(nhac),thieu)
        la('giữ cho đơn mới',giu,{'dong':{'A':1},'da_dem':False})
        dung('đọc đúng phiếu ngày mai',any('tabKiem Banh Dong' in q and args==('KB-2026-10-15',) for q,args in hoi))
    f,_=moi([],ton=0)
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        dung('Có thể bán 0 thì hết','còn 0' in g.kiem_va_giu([{'variation_id':'A','quantity':1}],'2026-10-15')[0][0])


@ca('#476 giữ tồn: không có ngày nhận thì không khoá, không cảnh báo; v1096 xa hơn 3 ngày tới khi chưa mở ngày xa thì bánh đặt trước hết chỗ, món khác không cảnh báo giả')
def _():
    with patch.object(g,'frappe',D()),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        for ngay in ('',None):
            la('không áp',g.kiem_va_giu([{'variation_id':'A','quantity':1}],ngay),([],None))
    # Trước v1096 cửa này bỏ qua ngày xa, chỉ cửa ngoài chặn. Nay xét lại dưới khoá (Codex #1078).
    for ngay in ('2026-10-18','2026-10-20'):
        f,vet=moi([],ton=9,btp=9)
        with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
            dung('bánh đặt trước: hết chỗ ngày xa','còn 0' in g.kiem_va_giu([{'variation_id':'A','quantity':1}],ngay)[0][0])
            la('món không có trên bảng BTP: không áp',g.kiem_va_giu([{'variation_id':'NEN','quantity':1}],ngay),([],None))
        dung('có khoá chung','tabSingles' in vet[0])


@ca('v675, v677 giữ tồn ngày kia: theo BTP sẵn, trừ đơn web chưa đếm của cả ba ngày tới (cùng ăn vào BTP sẵn), không trừ đơn ngày khác')
def _():
    for ngay_don, so, thieu in (('2026-10-15', 2, True), ('2026-10-17', 2, True), ('2026-10-15', 1, False), ('2026-10-18', 2, False), ('2026-10-14', 2, False)):
        f,_=moi([doc(ngay=ngay_don)],ton=9,decor=0,btp=2)
        with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
            nhac,giu=g.kiem_va_giu([{'variation_id':'A','quantity':so}],'2026-10-16')
        la('đơn giữ ngày %s, đặt %s: thiếu' % (ngay_don, so),bool(nhac),thieu)
        if not thieu:
            la('giữ cho đơn mới',giu,{'dong':{'A':so},'da_dem':False})
    f,_=moi([],ton=9,decor=9,dd=1,btp=2)
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        dung('BTP sẵn 2 trừ đơn chưa làm của ba ngày (1 mỗi ngày): hết; Có thể bán 9 và Đủ decor 9 không tính','còn 0' in g.kiem_va_giu([{'variation_id':'A','quantity':1}],'2026-10-16')[0][0])
    f,_=moi([],ton=9,decor=9,btp=0)
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        n,giu=g.kiem_va_giu([{'variation_id':'A','quantity':1}],'2026-10-16')
    dung('bánh đặt trước BTP sẵn 0 (Đủ decor 9): ngày kia hết',bool(n) and 'còn 0' in n[0])
    f,_=moi([],ton=0,decor=0,btp=5)
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        la('BTP sẵn 5, Đủ decor 0: ngày kia nhận 5',g.kiem_va_giu([{'variation_id':'A','quantity':5}],'2026-10-16')[0],[])


@ca('#476 giữ tồn: đồng bộ chỉ đánh dấu đúng đơn được tính, không đụng đơn cũ')
def _():
    d=doc();luu=[]
    f,_=moi([d]);f.db.set_value=lambda *a,**kw:luu.append(a)
    with patch.object(g,'frappe',f):
        g.da_dem('2026-10-14',['123'])
    la('một cập nhật',len(luu),1);la('đã tính',json.loads(luu[0][2]['snapshot'])[g.O]['da_dem'],True)


@ca('#476 giữ tồn: lưu đơn đọc cũ không ghi đè dấu KB vừa tính')
def _():
    d=doc();d.is_new=lambda:False
    f=D(db=D(get_value=lambda *a,**kw:doc(dem=True).snapshot))
    with patch.object(g,'frappe',f):g.bao_ve(d)
    la('giữ dấu mới',json.loads(d.snapshot)[g.O]['da_dem'],True)


@ca('#476 cửa tạo đơn: kiểm lại cuối giao dịch chặn khách thứ hai, không POST Pancake')
def _():
    from vagabond.khung.kiem_thu.thu_ton_don_web_593 import gui
    from vagabond import ton_don_web as ton
    vet,ham,d=gui(1,'2026-10-14T13:00:00')
    f,_=moi([D(name='DW',ngay_nhan='2026-10-14',pancake_id='',snapshot=json.dumps({g.O:{'dong':{'BAWC00139':1},'da_dem':False}}))])
    goc=f.db.sql
    def sql(q,*a,**kw):
        rows=goc(q,*a,**kw)
        if 'tabKiem Banh Dong' in q:
            for row in rows:row.ma_hang='BAWC00139'
        return rows
    f.db.sql=sql
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)),patch.object(ton,'kiem',lambda *a:[]):
        kq=ham(d)
    la('thiếu tồn',kq['ly_do'],'het_hang');dung('chưa tạo và gửi','ghi' not in vet.su and 'post' not in vet.su)


@ca('#476 cửa tạo đơn: lỗi đọc chỗ giữ vẫn nhận và báo Sales theo cách B')
def _():
    from vagabond.khung.kiem_thu.thu_ton_don_web_593 import gui
    from vagabond import ton_don_web as ton
    vet,ham,d=gui(1,'2026-10-14T13:00:00')
    with patch.object(g,'kiem_va_giu',side_effect=RuntimeError('DB đọc lỗi')),patch.object(ton,'kiem',lambda *a:[]),patch.object(ton,'bao_loi') as bao:
        la('vẫn nhận',ham(d)['ok'],1);la('báo Sales',bao.call_count,1)
    dung('đã gửi','post' in vet.su)


@ca('#476 dời ngày Pancake: nhận ID ngày mới, đồng bộ ngày cũ không trừ hai lần')
def _():
    d=doc(dem=True,ngay='2026-10-15');f,_=moi([d],decor=2)
    def luu(dt,name,fields,**kw):d.snapshot=fields['snapshot']
    f.db.set_value=luu
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        g.da_dem('2026-10-16',['123'])
        la('nguồn mới',json.loads(d.snapshot)[g.O].get('ngay_nguon'),'2026-10-16')
        g.da_dem('2026-10-15',[])
        dung('ngày cũ không xóa dấu',json.loads(d.snapshot)[g.O]['da_dem'])
    # v671: phiếu ngày 16 (ngày mai của 15/10) đã trừ đơn này ở Có thể bán, còn 1.
    # Đơn đã đếm thì không trừ giữ lần nữa.
    f.db.sql=lambda q,*a,**kw: [('pancake_shop_id',)] if 'tabSingles' in q else (
        [D(ma_hang='A',ten_banh='A',co_the_ban=1)] if 'tabKiem Banh Dong' in q else (
        [] if 'tabBTP Banh O Dong' in q else ([d] if 'tabVagabond Don Web' in q else [])))
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,15)):
        nhac,_giu=g.kiem_va_giu([{'variation_id':'A','quantity':1}],'2026-10-16')
        la('vẫn bán được phần còn lại',nhac,[])
    with patch.object(g,'frappe',f),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        g.da_dem('2026-10-16',[])
        dung('chỉ ngày nguồn mất ID mới nhả dấu',not json.loads(d.snapshot)[g.O]['da_dem'])


@ca('#476 P3 ngày nguồn có chỉ mục, dời ngày đọc thêm đúng ID và gộp không trùng')
def _():
    d=doc();vet=[]
    def sql(q,args,**kw):
        vet.append((q,args));return [d]
    with patch.object(g,'frappe',D(db=D(sql=sql))),patch.object(g,'hom_nay',lambda:date(2026,10,14)):
        la('gộp cùng bản ghi',g._don(['123']),[d])
    la('chỉ hai phạm vi',len(vet),2)
    if len(vet)!=2:return
    dung('ngày dùng chỉ mục','force index (vgb_ngay_nguon_ton)' in vet[0][0])
    dung('ID dùng chỉ mục','force index (pancake_id)' in vet[1][0])
    dung('không LIKE/JSON quét cả bảng',all('like' not in q.lower() and 'json_' not in q.lower() for q,_ in vet))
    la('bốn ngày',vet[0][1],('2026-10-14','2026-10-18'))
    la('ID đúng',vet[1][1],(('123',),))
    la('không có giữ không có ngày',g.ngay_nguon({},'2026-10-14'),None)
    la('ngày giữ ban đầu',g.ngay_nguon({g.O:{'dong':{'A':1}}},'2026-10-14T13:00'),'2026-10-14')
    la('ngày dời thắng ngày gốc',g.ngay_nguon({g.O:{'dong':{'A':1},'ngay_nguon':'2026-10-16'}},'2026-10-14'),'2026-10-16')
