"""B2b.2 phần ba: cửa sản phẩm, phạm vi đọc và hồi quy vai cũ."""
import copy
import json
import types
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong, bi_chan
from vagabond import don_event as ev, ncc


def nen_cu(mod, *names):
    src=json.loads(Path(__file__).with_name('mau_b2b2_3.json').read_text())[mod.__name__.split('.')[-1]]
    old=types.ModuleType('nen_b2b2_3');old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(src[n] for n in names),old.__dict__)
    return old


@contextmanager
def du_lieu_event(mod=ev):
    calls=[]
    def read(dt,**kw):
        calls.append(('all',dt,copy.deepcopy(kw)))
        return ['EV-A','EV-B'] if dt==ev.DT else []
    def doc(dt,n):
        calls.append(('doc',dt,n))
        return Dong(name=n,ma_event=n,ten='Tiệc thử',loai='Teabreak',trang_thai='Dang thuc hien',
            ngay_su_kien='2026-12-28',gio_giao='10:00',dia_diem_giao='ĐỊA CHỈ THỬ',sdt_khach='ĐIỆN THOẠI THỬ',
            gia_tri=100,khach_hang='KH-THU',ten_khach='Khách thử',so_khach=10,ban_so=1,bep_xem_ban=0,
            ghi_chu_bep='LIÊN HỆ THỬ',mon_event=[],lich_su_event='[]')
    with ExitStack() as st:
        for obj,k,v in [(frappe,'get_all',read),(frappe,'get_doc',doc),(frappe.db,'exists',lambda *a:True),
            (frappe.db,'get_value',lambda *a,**kw:Dong()),(frappe.db,'sql',lambda *a,**kw:[['EV-A']])]:
            st.enter_context(patch.object(obj,k,side_effect=v))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-A'))
        st.enter_context(patch.dict(mod.__dict__,{'_viec_cua':lambda *a:[], '_tien_don':lambda *a:{'nap':[]},'_bo_phan_cua':lambda *a:[]}))
        yield calls


@ca('B2b2 EVT và EVSAP: cửa cố định, thu trước dữ liệu, thêm chỉ đọc đúng công ty và che liên hệ')
def event_cua():
    for cell,suffix in [('EVT',''),('EVSAP','_evsap')]:
        ds=getattr(ev,'danh_sach'+suffix);ct=getattr(ev,'chi_tiet'+suffix)
        with _world(scope=[cell],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
            bi_chan(ds);bi_chan(ct,'EV-A')
        with _world([cell],scope=[cell]),du_lieu_event():
            r=ds();assert [x['name'] for x in r['rows']]==['EV-A'] and r['sua']==0
            d=ct('EV-A');assert d['chi_doc']==1 and d['sdt_khach'].startswith('Đang ẩn') and d['dia_diem'].startswith('Đang ẩn')
            assert d['viec']==[] and d['sua']==d['bep']==d['ke_toan']==0 and 'tien' not in d
            bi_chan(ct,'EV-B')
            for fn,args in [(ev.luu,()),(ev.tra_sau,()),(ev.bep_duyet_doi,()),(ev.bep_da_xem,()),(ev.huy,())]:bi_chan(fn,*args)
    with _world(scope=['EVT','EVSAP'],roles=['Sales User']),du_lieu_event():
        assert len(ev.danh_sach_chon()['rows'])==2
        assert ev._doc_chi_tiet('EV-A')['name']=='EV-A'


@ca('B2b2 event: chưa bật và ngoài ảnh chụp giữ kết quả, lỗi, truy vấn có dữ liệu')
def event_nen():
    old=nen_cu(ev,'danh_sach','chi_tiet')
    for scope in ([],CU_12):
        for fn,args in [('danh_sach',()),('chi_tiet',('EV-A',))]:
            out=[]
            for obj in (old,ev):
                with _world(scope=scope,roles=['Sales User']),du_lieu_event(obj) as trace:
                    out.append((getattr(obj,fn)(*args),copy.deepcopy(trace)))
            assert out[0]==out[1],(fn,out)
            with _world(scope=scope):assert bi_chan(getattr(old,fn),*args)==bi_chan(getattr(ev,fn),*args)


@ca('B2b2 event: SQL thật loại hồ sơ thiếu căn cứ và mọi liên kết chéo công ty')
def event_sql():
    import sqlite3
    db=sqlite3.connect(':memory:')
    db.executescript('''create table `tabHop Dong Ban Hang`(name text,ma_event text);
    create table `tabSales Invoice`(custom_hop_dong text,company text);
    create table `tabVagabond Thu Hop Dong`(name text,hop_dong text);
    create table `tabPayment Entry`(vgb_phieu_thu_hd text,company text);
    insert into `tabHop Dong Ban Hang` values('A','EV-A'),('B','EV-B'),('C','EV-C'),('D','EV-D');
    insert into `tabSales Invoice` values('A','CT-A'),('B','CT-A'),('B','CT-B'),('C','CT-A');
    insert into `tabVagabond Thu Hop Dong` values('PT-C','C');
    insert into `tabPayment Entry` values('PT-C','CT-B');''')
    with patch.object(frappe.db,'sql',side_effect=lambda s,args:db.execute(s.replace('%s','?'),args).fetchall()):
        assert ev._ten_doc_event('CT-A')==['A']
    db.close()


@ca('B2b2 DDT: cửa đọc, công ty, che liên hệ và giữ quyền ghi cũ')
def ddt_cua():
    from vagabond import thiet_ke_rieng as d, ung_truoc_don as u
    from vagabond.khung.kiem_thu.thu_quyen_b2b2_1 import du_lieu_bsi
    def tom(name, **kw):
        return dict(name=name,trang_thai='cho_coc',sdt='ĐIỆN THOẠI THỬ',ghi_chu='LIÊN HỆ',bang_ke=['LIÊN HỆ'],phieu=[{'gd':'GIAO-DICH'}])
    with _world(scope=['DDT'],roles=['Sales User']),patch.object(frappe.db,'sql',side_effect=AssertionError('đọc trước cửa')):
        bi_chan(d.ds_don);bi_chan(d.xem,'SO-THU-A')
    with _world(['DDT'],scope=['DDT']),du_lieu_bsi(),patch.object(d,'tom_tat',side_effect=tom),patch.object(d,'_ban',return_value={}),patch.object(d,'anh_cac_tac_pham',return_value={}),patch.object(d,'_ds_diem',return_value=[]):
        r=d.ds_don();assert [x['name'] for x in r['rows']]==['SO-THU-A']
        ct=d.xem('SO-THU-A');assert ct['chi_doc']==1 and ct['qr'] is None and ct['sdt'].startswith('Đang ẩn')
        assert ct['bang_ke']==[] and ct['phieu'][0]['gd']==''
        bi_chan(d.xem,'SO-THU-B');bi_chan(d.thu_tien_mat,'SO-THU-A','THU')
        assert u.ten_don_man('vgb_tkr_ma',d.TIEN_TO_MA,'2026-12-01',cong_ty='CT-THU-A')==['SO-THU-A']


@ca('B2b2 QLDT: thu trước nguồn; thêm chỉ đọc các lõi có phạm vi, không ghi bù hoặc kéo ngoài')
def qldt_cua():
    from vagabond import so_don as d
    with _world(scope=['QLDT'],roles=['Sales User']),patch.object(d,'_ds_diem',side_effect=AssertionError('đọc trước cửa')):
        bi_chan(d.danh_sach)
    def source(*a,**kw):
        assert kw.get('cong_ty')=='CT-A'
        return [d.t.dong('web','DON-THU','2026-12-28','Khách thử',[dict(ma='BANH',ten='Bánh',sl=1)],sdt='ĐIỆN THOẠI',dia_chi='ĐỊA CHỈ',ghi_chu='EMAIL',loi_chuc='TÀI KHOẢN') | dict(sdt4='1234', sales='thu@example.invalid')]
    from vagabond import diem_ban,don_ve_erp
    with _world(['QLDT'],scope=['QLDT']),ExitStack() as st:
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-A'))
        for fn in ('_doc_chat','_doc_web','_doc_quay','_doc_tkr','_doc_si'):st.enter_context(patch.object(d,fn,side_effect=source))
        st.enter_context(patch.object(d,'_doc_van_don',side_effect=lambda *a,**kw:[] if kw.get('cong_ty')=='CT-A' else 1/0))
        for fn in ('_gan_erp','_gan_tra_lai'):st.enter_context(patch.object(d,fn,side_effect=AssertionError('nguồn ngoài hoặc ghi bù')))
        for fn,val in [('_ds_diem',[]),('_anh',{}),('_ten_sales',None),('diem_giao_web',''),('_bo_thu_quay',{}),('_ngay_van_don',{})]:st.enter_context(patch.object(d,fn,return_value=val))
        st.enter_context(patch.object(diem_ban,'ds',return_value=[]));st.enter_context(patch.object(diem_ban,'diem_cua_nguoi',return_value=[]))
        st.enter_context(patch.object(don_ve_erp,'mon_bep_lam',return_value={}))
        st.enter_context(patch.object(d.cua_don,'bat',return_value=False))
        k=d.danh_sach('2026-12-28','2026-12-28');assert k['rows'] and k['chi_doc']==1 and k['len_don']==k['sua_cai_dat']==0
        assert all(r['sdt'].startswith('Đang ẩn') and r['ghi_chu']=='' and 'vdo' not in r and 'sdt4' not in r and 'sales' not in r for r in k['rows'])
        bi_chan(d.luu_diem_giao_web,'THU')


@ca('B2b2 QLDT: nền có đơn giữ dữ liệu, lỗi và truy vấn; thu DDT không chặn nguồn Đơn hàng')
def qldt_nen():
    from vagabond import so_don as d
    from vagabond.khung.kiem_thu import thu_so_don_745 as cu
    old=nen_cu(d,'danh_sach')
    for scope in ([],CU_12):
        out=[]
        for obj in (old,d):
            _,bang,patches,_=cu._vao(cu._bang())
            with _world(scope=scope,roles=['Sales User']),ExitStack() as st:
                for v in patches:st.enter_context(v)
                # Nền gọi các nguồn thật, chỉ thay bảng dữ liệu và thời gian như ca nghiệp vụ cũ.
                st.enter_context(patch.dict(obj.__dict__,{k:getattr(d,k) for k in ('_ds_diem','nowdate','add_days','diem_giao_web')}))
                st.enter_context(patch.object(frappe.local,'vgb_cua_don',None,create=True))
                trace=[]
                def traced(fn, kind):
                    def call(*a,**kw):
                        trace.append((kind,copy.deepcopy(a),copy.deepcopy(kw)))
                        return fn(*a,**kw)
                    return call
                for owner,method in ((frappe,'get_all'),(frappe.db,'get_value'),(frappe.db,'sql')):
                    st.enter_context(patch.object(owner,method,side_effect=traced(getattr(owner,method),method)))
                r=getattr(obj,'danh_sach')();assert r['rows'];out.append((r,trace))
        assert out[0]==out[1], (out[0][1],out[1][1])
        with _world(scope=scope):assert bi_chan(old.danh_sach)==bi_chan(d.danh_sach)
    from vagabond import thiet_ke_rieng as tkr
    with _world(['QLDT'],scope=['QLDT','DDT'],roles=['Sales User']),patch.object(tkr,'_doc_ds_don',return_value={'rows':[dict(name='SO-A',ma='TKR-A',ngay='2026-12-28',khach='Khách thử',tac_pham='Bánh thử')]}):
        assert d._doc_tkr('2026-12-28','2026-12-28',[])[0]['ma']=='TKR-A'
        bi_chan(tkr.ds_don)
    from vagabond import banh_si as bs
    with _world(['QLDT'],scope=['QLDT','BSI'],roles=['Sales User']),patch.object(bs,'_doc_ds_don',return_value={'rows':[]}) as core:
        assert d._doc_si('2026-12-28','2026-12-28')==[];core.assert_called_once_with()
        bi_chan(bs.ds_don)


@contextmanager
def du_lieu_datban(mod=None):
    from vagabond import dat_ban as d
    calls=[]
    def read(dt,**kw):
        calls.append(('all',dt,copy.deepcopy(kw)))
        return [Dong(name='BAN-THU',ten='Khách thử',sdt='SDT-THU',email='thu@example.invalid',co_so='DIEM',ngay='2026-12-28',gio='10:00',ghi_chu='LIÊN HỆ',xu_ly_luc='',trang_thai='Chờ xác nhận')]
    with patch.object(frappe,'get_all',side_effect=read),patch.object(frappe.db,'count',return_value=1,create=True),patch.object(mod or d,'_co_so',return_value=('Điểm thử','Điểm thử','')):
        yield calls


@ca('B2b2 DATBAN: đọc bàn không lộ điện thoại/email, không đổi trạng thái và giữ nền')
def datban_cua():
    from vagabond import dat_ban as d
    with _world(scope=['DATBAN'],roles=['Sales User']),du_lieu_datban():bi_chan(d.ds_dat_ban)
    with _world(['DATBAN'],scope=['DATBAN']),du_lieu_datban():
        r=d.ds_dat_ban()['rows'][0];assert r['sdt'].startswith('Đang ẩn') and r['email'].startswith('Đang ẩn') and r['ghi_chu']==''
        bi_chan(d.xac_nhan,'BAN-THU');bi_chan(d.huy,'BAN-THU')
    so_nen(d,['ds_dat_ban'],[('ds_dat_ban',())],du_lieu_datban,['Sales User'])


def so_nen(mod,names,calls,fixture,roles):
    old=nen_cu(mod,*names)
    for scope in ([],CU_12):
        for fn,args in calls:
            out=[]
            for obj in (old,mod):
                with _world(scope=scope,roles=roles),fixture(obj) as trace:
                    out.append((getattr(obj,fn)(*args),copy.deepcopy(trace)))
            assert out[0]==out[1],(fn,out)
            with _world(scope=scope):assert bi_chan(getattr(old,fn),*args)==bi_chan(getattr(mod,fn),*args)


@contextmanager
def du_lieu_btm(mod=None):
    from vagabond import bien_tap_menu as d
    mod=mod or d;calls=[]
    diem=dict(ma='DIEM',ten='Điểm thử');mon=[dict(ma='TRA',ten='Trà thử',gia=100,nhom_goc='Trà')]
    menu=d.menu_mac_dinh(mon,[],[])
    with ExitStack() as st:
        for fn,val in [('_chon_diem',(diem,[diem])),('_du_lieu',(mon,[])),('banh_cua_diem',[])]:st.enter_context(patch.dict(mod.__dict__,{fn:lambda *a,v=val:copy.deepcopy(v)}))
        def read(dt,**kw):
            calls.append(('all',dt,copy.deepcopy(kw)))
            return [Dong(name='MENU-THU',noi_dung=json.dumps(menu),phien=1,luc='2026-12-28',boi='thu@example.invalid',thay_doi='Trà thử')]
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        yield calls


@ca('B2b2 BTM: đọc nháp có món không tự lưu, không xuất bản; trang khách và nền giữ nguyên')
def btm_cua():
    from vagabond import bien_tap_menu as d
    with _world(scope=['BTM'],roles=['VGB - Quản lý cửa hàng']),du_lieu_btm():bi_chan(d.mo)
    with _world(['BTM'],scope=['BTM']),du_lieu_btm(),patch.object(frappe.db,'set_value',side_effect=AssertionError('ghi nháp')):
        r=d.mo();assert r['chi_doc']==1 and r['mon'][0]['ma']=='TRA' and r['nhap_boi']=='' and r['nhap']
        bi_chan(d.luu_nhap,'DIEM','{}');bi_chan(d.xuat_ban,'DIEM')
    with _world(scope=['BTM']),du_lieu_btm():assert d.menu_dang_chay('DIEM')[0]
    so_nen(d,['mo'],[('mo',())],du_lieu_btm,['VGB - Quản lý cửa hàng'])


@contextmanager
def du_lieu_qr(mod=None):
    from vagabond import goi_mon_ban as d,diem_ban,qr_chuyen_khoan
    mod=mod or d;calls=[]
    diem=dict(ma='DIEM',ten='Điểm thử',quay='QUAY',so_do_ban=[dict(khu='A',tu=1,den=2)])
    with patch.object(diem_ban,'ds',return_value=[diem]),patch.dict(mod.__dict__,{'_diem':lambda *a:diem,'link_ban':lambda *a:'https://example.invalid/ban/A1'}),patch.object(qr_chuyen_khoan,'anh_lien_ket',return_value='ANH-THU'):
        yield calls


@ca('B2b2 GMBQR: chỉ kết xuất bàn đang có, không sửa sơ đồ; QR khách và nền giữ nguyên')
def gmbqr_cua():
    from vagabond import goi_mon_ban as d
    with _world(scope=['GMBQR'],roles=['VGB - Quản lý cửa hàng']),du_lieu_qr():bi_chan(d.diem_in_qr);bi_chan(d.to_qr)
    with _world(['GMBQR'],scope=['GMBQR']),du_lieu_qr():
        assert d.diem_in_qr()[0]['chi_doc']==1
        assert len(d.to_qr('DIEM',ban=['A1'])['to'])==1
        bi_chan(d.to_qr,'DIEM',1,99);bi_chan(d.luu_so_do_ban,'DIEM',[])
    so_nen(d,['diem_in_qr','to_qr'],[('diem_in_qr',()),('to_qr',('DIEM',))],du_lieu_qr,['VGB - Quản lý cửa hàng'])


@contextmanager
def du_lieu_tq(mod=None):
    from vagabond import tang_qua as d
    mod=mod or d;calls=[]
    row=Dong(khach_cua='thu@example.invalid',name='TQ-A',dot='DOT-THU',ten_khach='Khách thử',don_vi='Quán thử',tt_tang='Chua tang',tt_lien_he='Chua lien he',huy=0,
        sdt_khach='SDT-THU',sdt_nhan='SDT-THU',dia_chi='ĐỊA CHỈ',ghi_chu='LIÊN HỆ',canh_bao_sdt='',phan_loai='',mon=[])
    def read(dt,**kw):
        calls.append(('all',dt,copy.deepcopy(kw)))
        if dt==d.DT:return [copy.deepcopy(row)]
        if dt=='User':return [Dong(name='thu@example.invalid',full_name='')]
        if dt==d.DT_DOT:return [Dong(name='DOT-THU',ten_dot='Đợt thử',dip='Tet',nam=2026,trang_thai_dot='Nhap',ngan_sach=100)]
        return []
    with ExitStack() as st:
        for obj,fn,fun in [(frappe,'get_all',read),(frappe,'get_doc',lambda *a:copy.deepcopy(row)),(frappe.db,'get_value',lambda *a,**kw:Dong(name='DOT-THU',ten_dot='Đợt thử')),(frappe.db,'sql',lambda *a,**kw:[['TQ-A']])]:st.enter_context(patch.object(obj,fn,side_effect=fun))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-A'))
        yield calls


@ca('B2b2 TQV: phiếu cùng công ty, liên hệ ẩn cả chi tiết, xem trước không gửi hoặc lưu')
def tqv_cua():
    from vagabond import tang_qua as d
    with _world(scope=['TQV'],roles=['Sales User']):
        for fn,args in [(d.ds_dot,()),(d.danh_sach,('DOT-THU',)),(d.chi_tiet,('TQ-A',)),(d.danh_muc,()),(d.danh_muc_dot,()),(d.xem_truoc_dan,()),(d.xem_truoc_loi_chuc,())]:bi_chan(fn,*args)
    with _world(['TQV'],scope=['TQV']),du_lieu_tq(),patch.object(frappe.db,'set_value',side_effect=AssertionError('ghi khi xem')):
        r=d.danh_sach('DOT-THU');assert r['chi_doc']==1 and r['dem']['tat_ca']==1
        assert 'thu@example.invalid' not in json.dumps(r)
        assert r['ds'][0]['sdt_khach'].startswith('Đang ẩn') and r['ds'][0]['dia_chi'].startswith('Đang ẩn') and not r['ds'][0]['ghi_chu']
        ct=d.chi_tiet('TQ-A');assert ct['chi_doc']==1 and ct['sdt_khach'].startswith('Đang ẩn') and ct['dia_chi'].startswith('Đang ẩn')
        bi_chan(d.chi_tiet,'TQ-B');bi_chan(d.luu);bi_chan(d.doi_trang_thai,'TQ-A','tang','Da tang')
        assert d.xem_truoc_dan('Khách thử\t1')['so_dong']==1
    so_nen(d,['ds_dot','danh_sach'],[('ds_dot',()),('danh_sach',('DOT-THU',))],du_lieu_tq,['Sales User'])


@contextmanager
def du_lieu_km(mod=None):
    from vagabond import khuyen_mai as d
    mod=mod or d;calls=[]
    def read(dt,**kw):
        calls.append(('all',dt,copy.deepcopy(kw)))
        if dt=='Vagabond CTKM':return [Dong(name='KM-THU',ten='Chương trình thử',cach_thuc='Giam hoa don',cach_ma='Khong can ma',bat=1)]
        if dt=='Vagabond Combo':return [Dong(name='CB-THU',ten='Bộ thử',bat=1)]
        if dt=='Vagabond Lo Voucher':return [Dong(name='LO-THU',email_nhan='thu@example.invalid',gui_cho='Khách thử',ghi_chu='LIÊN HỆ')]
        if dt=='Sales Invoice':return ['SI-A']
        if dt=='Vagabond CTKM Su Dung':
            scoped=kw['filters'].get('hoa_don')==['in',['SI-A']]
            return [Dong(ngay='2026-12-28',tien_giam=100,thu_ngan='thu@example.invalid',ctkm='KM-THU',ten_ctkm='Chương trình thử',loai='ctkm',hoa_don='SI-A',sdt='SDT-THU')]+([] if scoped else [Dong(ngay='2026-12-28',tien_giam=200,thu_ngan='thu@example.invalid',ctkm='KM-THU',ten_ctkm='Chương trình thử',loai='ctkm',hoa_don='SI-B',sdt='SDT-THU')])
        if dt=='Vagabond Voucher':return [Dong(name='MA-THU',thu_ngan='thu@example.invalid',hoa_don='SI-A')]
        if dt=='Vagabond CTKM Khach':return [Dong(khach='KH-THU',ten_khach='Khách thử',dien_thoai='SDT-THU')]
        return []
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe.db,'count',return_value=1,create=True))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-A'))
        st.enter_context(patch.dict(mod.__dict__,{'_doc_ctkm':lambda *a:dict(name='KM-THU',dong_mon=[]),'_hop_han_muc':lambda *a,**kw:(True,''),'_dem_lai_lo':lambda *a:calls.append(('ghi_dem',a))}))
        yield calls


@ca('B2b2 KM: chỉ đọc chương trình, không đếm ghi bù, báo cáo cùng công ty, không phát mã')
def km_cua():
    from vagabond import khuyen_mai as d
    names=[('ds_ctkm_km',()),('ds_combo_km',()),('ds_lo',()),('ds_ma_cua_lo',('LO-THU',)),('bao_cao',()),('xem_ctkm',('KM-THU',)),('danh_muc',())]
    with _world(scope=['KM'],roles=['Sales User']),du_lieu_km():
        for fn,args in names:bi_chan(getattr(d,fn),*args)
    with _world(['KM'],scope=['KM']),du_lieu_km() as calls:
        assert d.ds_ctkm_km()['chi_doc']==1 and d.ds_combo_km()['chi_doc']==1
        assert d.ds_lo()['lo'][0]['email_nhan'].startswith('Đang ẩn')
        assert not any(x[0]=='ghi_dem' for x in calls)
        assert d.xem_ctkm('KM-THU')['km']['dong_khach'][0]['dien_thoai'].startswith('Đang ẩn')
        assert d.ds_ma_cua_lo('LO-THU')['ma'][0]['name'].startswith('Đang ẩn')
        r=d.bao_cao();assert r['tong_giam']==100,r
        bi_chan(d.bat_tat_ctkm,'KM-THU',1);bi_chan(d.luu_ctkm,{})
    with _world(scope=['KM'],roles=['Sales User']),du_lieu_km():
        assert d.ds_ctkm()['km'] and d.ds_combo()['combo']
    so_nen(d,['ds_ctkm','ds_combo','ds_lo','bao_cao','xem_ctkm'],[('ds_ctkm',()),('ds_combo',()),('ds_lo',()),('bao_cao',()),('xem_ctkm',('KM-THU',))],du_lieu_km,['Sales User'])


@ca('B2b2 phần ba: giao diện chín ô trên app thật, nút ghi và ghi bù không mở theo quyền đọc')
def giao_dien():
    import subprocess
    subprocess.run(['node', str(Path(__file__).parent/'hanh_vi/quyen_b2b2_3.cjs')], check=True)


@ca('B2b2 QLDT: cửa tìm xa và in phiếu bị thu trước khi đọc; dùng chung giữ vai cũ')
def cua_phu():
    from vagabond import co_banh, van_don as vd, tim_ma_don, tang_qua
    with _world(scope=['QLDT','TQV'],roles=['Sales User']), patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
        bi_chan(tim_ma_don.tim,'DON-THU');assert bi_chan(co_banh.lay,'["VD-THU"]')[1]=='Bạn chưa được vào mục này.';bi_chan(vd.phieu_in_qldt,['VD-THU']);bi_chan(tang_qua.tin_zalo,'TQ-THU')
    with _world(['QLDT','TQV'],scope=['QLDT','TQV']):
        bi_chan(tim_ma_don.tim,'DON-THU');bi_chan(tang_qua.tin_zalo,'TQ-THU')
    with _world(['QLDT'],scope=['QLDT']),patch.object(ncc,'_cong_ty_doc',return_value='CT-A'),patch.object(vd,'_doc_phieu_in',return_value=[]) as fn:
        vd.phieu_in_qldt(['VD-THU']);fn.assert_called_once_with(['VD-THU'],cong_ty='CT-A')


@contextmanager
def du_lieu_ddt(mod=None):
    from vagabond import thiet_ke_rieng as d, onepay
    from vagabond.khung.kiem_thu.thu_quyen_b2b2_1 import du_lieu_bsi
    mod=mod or d
    with du_lieu_bsi(mod) as trace:
        val=frappe.db.get_value
        def read(dt,key,fields,**kw):
            if dt=='Sales Invoice':
                trace.append(('invoice',copy.deepcopy(key)))
                return Dong(name='SI-A',docstatus=0) if key.get('company') in (None,'CT-THU-A') else None
            r=val(dt,key,fields,**kw)
            if dt=='Sales Order' and isinstance(r,dict):
                r.update(vgb_tkr_ma='TKR-THU',vgb_tkr_coc=50,vgb_tkr_du_lieu=json.dumps(dict(sdt='SDT-THU',ghi_chu='LIÊN HỆ',tac_pham='Bánh thử')),vgb_tkr_bang_ke='LIÊN HỆ')
            return r
        with patch.object(frappe.db,'get_value',side_effect=read),patch.dict(mod.__dict__,{'_ban':lambda:{},'anh_cac_tac_pham':lambda *a:{},'_ds_diem':lambda:[],'_qr':lambda *a:'QR-CU'}),patch.dict(d.__dict__,{'_ban':lambda:{},'anh_cac_tac_pham':lambda *a:{},'_ds_diem':lambda:[],'_qr':lambda *a:'QR-CU'}),patch.object(onepay,'dung_duoc',return_value=False):
            yield trace


@ca('B2b2 DDT: so nền có đơn và đọc lõi tóm tắt thật, giữ truy vấn cũ và truyền phạm vi phiếu thu, hoá đơn')
def ddt_nen_lien_ket():
    from vagabond import thiet_ke_rieng as d, ung_truoc_don as u
    so_nen(d,['ds_don','xem'],[('ds_don',()),('xem',('SO-THU-A',))],du_lieu_ddt,['Sales User'])
    with _world(['DDT'],scope=['DDT']),du_lieu_ddt() as trace,patch.object(u,'ds_phieu',wraps=u.ds_phieu) as phieu:
        r=d.xem('SO-THU-A')
        assert r['sdt'].startswith('Đang ẩn') and r['qr'] is None and r['bang_ke']==[]
        phieu.assert_called_once_with('SO-THU-A',False,cong_ty='CT-THU-A')
        assert ('invoice',{'custom_pancake_id':'TKR-TKR-THU','docstatus':['<',2],'company':'CT-THU-A'}) in trace


@ca('B2b2 QLDT: bản in chỉ đọc không trả QR, ảnh, liên hệ hay tài khoản trong ghi chú')
def qldt_ban_in():
    from vagabond import van_don as d
    row=dict(name='VD-THU',ma_don='DON-THU',sdt='SDT-THU',sdt_giao='SDT-THU',dia_chi='ĐỊA CHỈ',email='thu@example.invalid',qr='QR-THU',duong_dan='LINK-THU',anh_giao='ANH-THU',ghi_chu='TÀI KHOẢN',mon=[dict(item_code='BANH',item_name='Bánh thử',qty=1,amount=100,ghi_chu='TÀI KHOẢN')])
    with _world(['QLDT'],scope=['QLDT']),patch.object(ncc,'_cong_ty_doc',return_value='CT-A'),patch.object(d,'_doc_phieu_in',return_value=[row]):
        r=d.phieu_in_qldt(['VD-THU'])[0]
        assert r['sdt'].startswith('Đang ẩn') and r['dia_chi'].startswith('Đang ẩn')
        assert not any(k in r for k in ('qr','duong_dan','anh_giao','email','sdt_giao','ghi_chu'))
        assert 'ghi_chu' not in r['mon'][0]


@ca('B2b2 TQV: đợt rỗng vẫn chỉ đọc, không hiện nút lập hoặc tự gọi ghi bù')
def tqv_rong():
    from vagabond import tang_qua as d
    with _world(['TQV'],scope=['TQV']),patch.object(ncc,'_cong_ty_doc',return_value='CT-A'),patch.object(frappe,'get_all',return_value=[]):
        assert d.ds_dot()['chi_doc']==1


@ca('B2b2 phần ba: mọi cửa chỉ đọc dấu một lần mỗi yêu cầu khi chưa bật hoặc ngoài ảnh chụp')
def dau_mot_lan():
    import ast
    import importlib
    import inspect
    from vagabond import quyen_hieu_luc as h
    inv=json.loads(Path(__file__).with_name('cua_doc_b2b2.json').read_text())
    cells={'EVT','EVSAP','QLDT','DDT','TQV','DATBAN','BTM','KM','GMBQR'}
    for api,row in inv['api'].items():
        if row['loai']!='cua':continue
        module,name=api.rsplit('.',1)
        node=next(n for n in ast.parse(Path(module.replace('.','/')+'.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
        if not any(isinstance(c,ast.Call) and getattr(c.func,'id','')=='kiem_doc_o' and isinstance(c.args[0],ast.Constant) and c.args[0].value in cells for c in ast.walk(node)):continue
        fn=getattr(importlib.import_module(module),name)
        args={k:'THU' for k,v in inspect.signature(fn).parameters.items() if v.default is inspect.Parameter.empty}
        for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},{'da_tung_bat':True,'the_he':1,'ban':'BAN-THU','pham_vi':sorted(CU_12)}):
            calls=[]
            def sql(query,*a,**kw):
                assert 'tabSingles' in query,api
                calls.append(query);return [(json.dumps(state),)]
            with patch.object(frappe,'PermissionError',PermissionError,create=True),patch.object(frappe.local,'_vgb_b3a_dau',None,create=True),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_roles',return_value=[]),patch.object(h,'doc_ban',side_effect=AssertionError('đọc ảnh ngoài phạm vi')):
                for _ in range(2):bi_chan(fn,**args)
                assert len(calls)==1,(api,calls)
