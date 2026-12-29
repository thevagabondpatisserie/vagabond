"""Đợt hai, phần hai: gọi mã sản phẩm, giữ nền và quyền thao tác cũ."""
import ast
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
from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
with cua_ban_that():
    from vagabond import khach_hang as kh
from vagabond import ncc


def nen_cu(mod, *names):
    src=json.loads(Path(__file__).with_name('mau_b2b2_2.json').read_text())[mod.__name__.split('.')[-1]]
    old=types.ModuleType('nen_b2b2_2');old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(src[n] for n in names),old.__dict__)
    return old


def so_nen(mod, names, calls, fixture, roles):
    old=nen_cu(mod,*names)
    for scope in ([],CU_12):
        for fn,args in calls:
            out=[]
            for obj in (old,mod):
                with _world(scope=scope,roles=roles),fixture(obj) as trace:
                    out.append((getattr(obj,fn)(*args),copy.deepcopy(trace)))
            assert out[0]==out[1],(fn,out)
            with _world(scope=scope):
                assert bi_chan(getattr(old,fn),*args)==bi_chan(getattr(mod,fn),*args),fn


@contextmanager
def du_lieu_kh(mod=kh):
    calls=[]
    customer=Dong(name='KH-THU',customer_name='Khách thử',customer_group='Lẻ',mobile_no='SDT-THU',tax_id='MST-THU',vgb_diem=3)
    def sql(s,args=None,**kw):
        calls.append(('sql',s,copy.deepcopy(args),kw))
        if '%(cong_ty)s' in s:assert args['cong_ty']=='CT-THU-A'
        if 'tabVagabond So Diem' in s:
            if 'inner join' in s:
                assert 'i.customer=%s' in s and 'i.company=%s' in s and args==('KH-THU','KH-THU','CT-THU-A')
                return [Dong(name='D-THU',ngay='2026-12-28',loai='Tích',diem=1,hoa_don='SI-A')]
            return [[3]]
        if 'tabCustomer` c left join' in s:
            total=100 if 'company = %(cong_ty)s' in s else 300
            if 'count(*) n' in s:return [Dong(n=1,tien=total,si=0)]
            return [Dong(**customer,hang='',tien_erp=total,tieu_cu=0,so_don=1)]
        if 'tabSales Invoice' in s:
            total=100 if 'company = %s' in s else 300
            return [Dong(customer='KH-THU',tien=total,so_don=1,gan_nhat='2026-12-28')]
        return []
    def read(dt,**kw):
        calls.append(('all',dt,kw))
        if dt=='Sales Invoice':return [Dong(name='SI-A',grand_total=100)]+([] if kw['filters'].get('company') else [Dong(name='SI-B',grand_total=200)])
        if dt==kh.SO_DIEM:return [Dong(name='D-THU',diem=3)]
        return []
    with ExitStack() as st:
        for obj,name,value in [(frappe.db,'sql',sql),(frappe,'get_all',read),(frappe.db,'get_value',lambda *a,**kw:copy.deepcopy(customer)),(frappe.db,'exists',lambda *a,**kw:True),(frappe.db,'has_column',lambda *a:True),(frappe.db,'set_value',lambda *a,**kw:calls.append(('write',a,kw))),(frappe,'get_meta',lambda *a:types.SimpleNamespace(get_valid_columns=lambda:list(customer)))]:
            st.enter_context(patch.object(obj,name,side_effect=value,create=True))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.dict(mod.__dict__,{'_lien_he':lambda k:{'sdt':'SDT-THU','email':'thu@example.invalid'},'_kiem_quyen_ban':kiem_ban_that}))
        yield calls


def kiem_ban_that():
    from vagabond.ban_hang import QUYEN_BAN_VA_KE_TOAN
    if not QUYEN_BAN_VA_KE_TOAN & set(frappe.get_roles()):
        frappe.throw('Tài khoản của bạn chưa được cấp quyền bán hàng.')


@ca('B2b2 KH: thu trước dữ liệu; thêm chỉ đọc, che liên hệ, không ghi bù điểm')
@cua_ban_that()
def kh_cua():
    with _world(scope=['KH'],roles=['Sales User']),patch.object(frappe.db,'sql',side_effect=AssertionError('đọc trước quyền')),patch.object(frappe.db,'has_column',side_effect=AssertionError('đọc cấu trúc trước quyền'),create=True):
        for fn,args in [(kh.ds_khach,()),(kh.ho_so_kh,('KH-THU',)),(kh.so_diem_kh,('KH-THU',)),(kh.ds_hang_kh,())]:bi_chan(fn,*args)
    with _world(['KH'],scope=['KH']),du_lieu_kh() as calls:
        ds=kh.ds_khach();assert ds['tong_tien']==100 and ds['khach'][0]['dt'].startswith('Đang ẩn')
        hs=kh.ho_so_kh('KH-THU');assert hs['chi_doc']==1 and len(hs['don_gan_day'])==1
        assert hs['the']['diem']==1 and hs['the']['tien_ky']==100 and hs['lien_he']['sdt'].startswith('Đang ẩn')
        assert 'mobile_no' not in hs['khach']
        assert kh.so_diem_kh('KH-THU')['so_du']==1
        assert not any(c[0]=='write' for c in calls)
        bi_chan(kh.luu_ho_so,'KH-THU',{});bi_chan(kh.dat_hang,'KH-THU','THU');bi_chan(kh.sua_diem,'KH-THU',1,'Thử')


@ca('B2b2 KH: nền có khách và sổ điểm giữ SQL, lỗi; thu KH không chặn hồ sơ màn khác')
@cua_ban_that()
def kh_nen():
    so_nen(kh,['ds_khach','ds_hang','ho_so','so_diem','_chi_tieu'],[('ds_khach',()),('ho_so',('KH-THU',)),('so_diem',('KH-THU',))],du_lieu_kh,['Sales User'])
    with _world(scope=['KH'],roles=['Sales User']),du_lieu_kh():
        assert len(kh.ho_so('KH-THU')['don_gan_day'])==2
        assert kh.bang_hang()=={'hang':[]}
    from vagabond import quyen_vao as q
    with _world(scope=['KH'],roles=['Sales User']),du_lieu_kh(),patch.object(q,'duoc_vao',return_value=False):bi_chan(kh.ho_so,'KH-THU')
    for remaining in (True,None,0):
        with _world(scope=['KH'],roles=['Sales User']),du_lieu_kh(),patch.object(q,'duoc_vao',side_effect=lambda c:remaining if c=='POS' else False):
            assert kh.ho_so('KH-THU')['khach']['name']=='KH-THU'


@contextmanager
def du_lieu_ksk(mod=None):
    from vagabond import noi_dung_web as nd
    calls=[]
    def read(*a,**kw):
        calls.append((a,kw));return [Dong(name='VE-THU',tiec_id='SK-THU',ten='Khách thử',so_ve=2,sdt='SDT-THU',trang_thai='Đã xác nhận')]
    with patch.object(frappe,'get_all',side_effect=read),patch.object(nd,'_ban_cong_khai',return_value={'khoi':[{'id':'SK-THU','loai':'tiec','bat_dau':'2099-01-01'}]}):yield calls


@ca('B2b2 KSK: nền có vé, thu trước dữ liệu; thêm chỉ xem sự kiện trong danh sách')
def ksk_cua():
    from vagabond import tiec_web as t
    so_nen(t,['ds_su_kien','khach_su_kien'],[('ds_su_kien',()),('khach_su_kien',('SK-THU',))],du_lieu_ksk,['Sales User'])
    with _world(scope=['KSK'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
        bi_chan(t.ds_su_kien);bi_chan(t.khach_su_kien,'SK-THU')
    with _world(['KSK'],scope=['KSK']),du_lieu_ksk():
        assert t.ds_su_kien()['su_kien'][0]['so_ve']==2
        assert t.khach_su_kien('SK-THU')['khach'][0]['sdt'].startswith('Đang ẩn')
        bi_chan(t.khach_su_kien,'SK-KHAC');bi_chan(t.vao_cua,'VE-THU')


@contextmanager
def du_lieu_vd(mod=None):
    from vagabond import van_don as vd
    from vagabond.khung.kiem_thu.thu_quyen_chi_mua import khop
    mod=mod or vd;calls=[]
    rows=[Dong(name='VD-'+x,ngay_giao='2026-12-28',trang_thai='Chờ giao',ma_don=x,hoa_don='SI-'+x,pancake_id='P-'+x,shipper='',owner='THU',anh_giao='/private/files/thu.png',la_dieu_chuyen=0) for x in ('A','B')]
    def read(dt,**kw):
        calls.append(('all',dt,kw))
        if dt=='Van Don':return [copy.deepcopy(r) for r in rows if khop(r,kw['filters'])]
        if dt=='Sales Invoice Item':return [Dong(item_code='BANH-THU',item_name='Bánh thử',qty=1,amount=100)]
        return []
    def value(dt,name,fields,**kw):
        calls.append(('value',dt,name,fields))
        if dt=='Van Don':
            r=next(r for r in rows if r.name==name);return copy.deepcopy(r) if isinstance(fields,list) else r.get(fields)
        if dt=='File':return 'FILE-THU' if name.get('attached_to_name')=='VD-A' else None
        return ''
    with ExitStack() as st:
        for obj,name,fn in [(frappe,'get_all',read),(frappe.db,'get_value',value),(frappe.db,'exists',lambda *a,**k:True),(frappe.db,'has_column',lambda *a:False),(frappe.utils,'get_url',lambda:'https://thu.invalid')]:st.enter_context(patch.object(obj,name,side_effect=fn,create=True))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.dict(mod.__dict__,{'_ten_van_don_doc':lambda c:['VD-A'],'_qr_svg':lambda s:'QR-THU',
            '_chup_in':lambda d:calls.append(('chup',d)), '_don_pancake':lambda p:calls.append(('mang',p)) or {},
            '_mon_tu_pancake':lambda p:[], '_ghi_mon':lambda *a:calls.append(('ghi',a))}))
        yield calls


@ca('B2b2 VD: nền có vận đơn giữ SQL; thêm đúng công ty không gọi hãng, ghi món hoặc dấu in')
def vd_cua():
    from vagabond import van_don as v
    so_nen(v,['danh_sach','bo_loc','phieu_in','mon_van_don'],[('danh_sach',('2026-12-28',)),('bo_loc',('2026-12-28',)),('phieu_in',(['VD-A'],)),('mon_van_don',('VD-A',))],du_lieu_vd,['Sales User'])
    with _world(scope=['VD'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
        for fn,args in [(v.danh_sach_vd,()),(v.bo_loc_vd,()),(v.phieu_in_vd,(['VD-A'],)),(v.chi_tiet_vd,('VD-A',)),(v.ds_shipper_vd,()),(v.ds_diem_pickup_vd,()),(v.tai_tep_vd,('VD-A','anh_giao'))]:bi_chan(fn,*args)
    with _world(['VD'],scope=['VD']),du_lieu_vd() as calls:
        assert [r['name'] for r in v.danh_sach_vd('2026-12-28')]==['VD-A']
        assert v.bo_loc_vd('2026-12-28')['tong']==1
        assert v.chi_tiet_vd('VD-A')['chi_doc']==1
        assert 'tai_tep_vd?' in v.chi_tiet_vd('VD-A')['anh_giao']
        assert len(v.phieu_in_vd(['VD-A']))==1
        bi_chan(v.chi_tiet_vd,'VD-B');bi_chan(v.phieu_in_vd,['VD-B']);bi_chan(v.tai_tep_vd,'VD-B','anh_giao')
        assert not any(c[0] in ('mang','ghi','chup') for c in calls)
        bi_chan(v.gan_shipper,'VD-A','THU');bi_chan(v.giao_xong,'VD-A');bi_chan(v.nhan_don,'VD-A')
    with _world(scope=['VD','QLDT','POS','BSI','DGQ'],roles=['Sales User']),du_lieu_vd():
        # QR đã in và màn khác đi cửa cũ, kể cả khi mọi ô liên quan bị thu.
        assert len(v.danh_sach('2026-12-28'))==2
        assert len(v.phieu_in(['VD-A']))==1
    import sys
    client=types.ModuleType('frappe.client')
    with _world(scope=[],roles=['Sales User']),patch.dict(sys.modules,{'frappe.client':client}),patch.object(client,'get',return_value={'name':'VD-A','cot_duoc_doc':1},create=True) as read:
        assert v.chi_tiet_vd('VD-A')=={'name':'VD-A','cot_duoc_doc':1}
        read.assert_called_once_with(doctype='Van Don',name='VD-A')


@ca('B2b2 VD: ảnh hẹp kiểm vận đơn và File trước bytes, không đổi quyền File')
def vd_tep():
    from vagabond import van_don as v
    f=Dong(file_name='thu.png',get_content=lambda:b'ANH-THU')
    with _world(['VD'],scope=['VD']),du_lieu_vd(),patch.object(frappe,'get_doc',return_value=f) as doc,patch.object(frappe.local,'response',{},create=True):
        v.tai_tep_vd('VD-A','anh_giao');assert frappe.local.response['filecontent']==b'ANH-THU'
        doc.assert_called_once_with('File','FILE-THU')
        with patch.object(frappe.db,'get_value',return_value=None):bi_chan(v.tai_tep_vd,'VD-A','anh_giao')
        bi_chan(v.tai_tep_vd,'VD-A','tuy_y');assert doc.call_count==1


@contextmanager
def du_lieu_cpx(mod=None):
    import io,sys
    from vagabond.khung.kiem_thu.thu_quyen_chi_mua import khop
    calls=[]
    rows=[Dong(name='CP-'+x,shipper='NV-'+x,ngay='2026-12-28',loai='Đổ xăng',so_tien=100,trang_thai='Chờ duyệt',anh_hoa_don='/private/files/thu.png') for x in ('A','B')]
    def read(dt,**kw):
        calls.append(('all',dt,kw));return [copy.deepcopy(r) for r in rows if khop(r,kw['filters'])]
    def sql(q,args=None,**kw):
        calls.append(('sql',q,args));assert 'e.company=%s' in q and 'not exists' in q and args==('CT-THU-A',);return [('NV-A',)]
    xlsx=types.ModuleType('frappe.utils.xlsxutils');xlsx.make_xlsx=lambda *a,**k:io.BytesIO(json.dumps(a,default=str).encode())
    with patch.object(frappe,'get_all',side_effect=read),patch.object(frappe.db,'sql',side_effect=sql),patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'),patch.dict(sys.modules,{'frappe.utils.xlsxutils':xlsx}):yield calls


@ca('B2b2 CPX: nền có chi phí và Excel; chỉ nhân viên cùng công ty, không tạo hoặc duyệt')
def cpx_cua():
    from vagabond import van_don as v
    so_nen(v,['chi_phi_danh_sach','chi_phi_xuat_excel','_chi_phi_quet'],[('chi_phi_danh_sach',()),('chi_phi_xuat_excel',())],du_lieu_cpx,['Sales User'])
    with _world(scope=['CPX'],roles=['Sales User']):
        bi_chan(v.chi_phi_danh_sach);bi_chan(v.chi_phi_xuat_excel);bi_chan(v.tai_tep_cpx,'CP-A')
    with _world(['CPX'],scope=['CPX']),du_lieu_cpx():
        r=v.chi_phi_danh_sach();assert r['tong_tien']==100 and r['la_ke_toan']==0
        assert 'tai_tep_cpx?' in r['rows'][0]['anh_hoa_don'];assert v.chi_phi_xuat_excel()['b64']
        bi_chan(v.tao_chi_phi,'Đổ xăng',100);bi_chan(v.duyet_chi_phi,'CP-A','duyet')


@contextmanager
def ban_otp():
    with cua_ban_that():
        import sys
        b=sys.modules['vagabond.ban_hang'];b.__file__='vagabond/ban_hang.py';s=Path(b.__file__).read_text()
        for n in ast.parse(s).body:
            if isinstance(n,ast.FunctionDef) and n.name in ('otp_hien_tai','otp_muc','_doc_otp_hien_tai','_kiem_doc_otp'):
                exec(ast.get_source_segment(s,n),b.__dict__)
        b._otp_la_sep=lambda:False;b._otp_ma=lambda b:'MA-THU';b._otp_buoc=lambda:1;b.OTP_PHUT=10;b.time=types.SimpleNamespace(time=lambda:600)
        yield b


@ca('B2b2 OTP: quyền đọc thêm không sinh hoặc trả mã; Quầy và lỗi nền giữ nguyên')
def otp_cua():
    with ban_otp() as b:
        old=nen_cu(b,'otp_hien_tai')
        for scope in ([],CU_12):
            for roles,sep in [([],False),(['Sales User'],False),(['Sales User'],True)]:
                out=[]
                for obj in (old,b):
                    with _world(scope=scope,roles=roles),patch.object(obj,'_otp_la_sep',return_value=sep):
                        if sep:out.append(obj.otp_hien_tai())
                        else:out.append(bi_chan(obj.otp_hien_tai))
                assert out[0]==out[1]
        with _world(scope=['OTP'],roles=['Sales User']),patch.object(b,'_otp_la_sep',return_value=True):
            bi_chan(b.otp_muc);assert b.otp_hien_tai()['ma']=='MA-THU'
        with _world(['OTP'],scope=['OTP']),patch.object(b,'_otp_ma',side_effect=AssertionError('lộ mã')):
            assert b.otp_muc()=={'dang_an':1,'thong_bao':'Đang ẩn. Chỉ quản lý được cấp mã xem được.'}
            bi_chan(b.otp_hien_tai)


@contextmanager
def du_lieu_tdw(mod=None):
    from vagabond import thu_ho_quay as q, thu_ho_pancake as p
    from vagabond.khung.kiem_thu.thu_quyen_chi_mua import khop
    mod=mod or q;calls=[]
    rows=[Dong(name='DW-THU-'+x,creation='2026-12-28 10:00:00',ngay_nhan='2026-12-28',ho_ten='Khách thử',tien_banh=100,snapshot='{}',vgb_kenh='',sales_invoice='SI-'+x,trang_thai='Mới') for x in ('A','B')]
    def read(dt,**kw):
        calls.append(('all',dt,kw))
        if dt==q.DT:return [copy.deepcopy(r) for r in rows if khop(r,kw.get('filters',{}))]
        return []
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.object(p,'dong_man',side_effect=lambda *a,**kw:([],'')))
        st.enter_context(patch.dict(mod.__dict__,{'_ten_don_doc':lambda c:['DW-THU-A'],'_cac_diem':lambda:[{'ma':'DIEM-THU','ten':'Điểm thử'}],
            '_ca_mo':lambda d:1,'_ds_pt':lambda:[], '_khoang_loc':lambda k:{},'_tim_ma':lambda s:{'name':s} if s else None,'_ma_pancake':lambda s:'','_anh_mon':lambda m:{}}))
        yield calls


@ca('B2b2 TDW: nền có đơn, thêm đúng công ty và mã tìm; không mở thu hoặc gỡ tiền')
@cua_ban_that()
def tdw_cua():
    from vagabond import thu_ho_quay as q
    so_nen(q,['danh_sach','_don_da_ghi_so'],[('danh_sach',())],du_lieu_tdw,['Sales User'])
    with _world(scope=['TDW'],roles=['Sales User']):bi_chan(q.danh_sach_tdw)
    with _world(['TDW'],scope=['TDW']),du_lieu_tdw():
        r=q.danh_sach_tdw();assert [d['ma'] for d in r['ds']]==['DW-THU-A']
        assert r['chi_doc']==1 and r['ds'][0]['ma_the']=='' and r['ds'][0]['chi_doc']==1
        assert q.danh_sach_tdw(tim='DW-THU-B')['ds']==[]
        bi_chan(q.thu,'DW-THU-A','DIEM-THU','Tiền mặt',100);bi_chan(q.huy,'DW-THU-A')
    with _world(scope=['TDW','VD','QLDT','POS'],roles=['Sales User']),du_lieu_tdw():assert len(q.danh_sach()['ds'])==2


@contextmanager
def du_lieu_dgq(mod=None):
    from vagabond import don_quay as q, thu_ho_quay as tq, bien_tap_menu as b, goi_mon_ban as g
    from vagabond.khung.kiem_thu.thu_quyen_chi_mua import khop
    mod=mod or q;calls=[]
    rows=[Dong(name='DW-THU-'+x,creation='2099-01-01 10:00:00',ho_ten='Khách thử',tien_banh=100,snapshot='{}',vgb_kenh=q.KENH,vgb_diem='DIEM-THU',vgb_tt_quay=q.TT_CHO_XN,vgb_tt_da_thu=100) for x in ('A','B')]
    def read(dt,**kw):
        calls.append(('all',dt,kw));return [copy.deepcopy(r) for r in rows if khop(r,kw.get('filters',{}))]
    with patch.object(frappe,'get_all',side_effect=read),patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'),patch.object(tq,'_ten_don_doc',return_value=['DW-THU-A']),patch.object(b,'_diem_co_quay',return_value=[{'ma':'DIEM-THU','ten':'Điểm thử'}]),patch.object(g,'_anh_mon',return_value={}),patch.dict(mod.__dict__,{'_diem_giao':lambda d:{'ma':'DIEM-THU','ten':'Điểm thử'}}):yield calls


@ca('B2b2 DGQ: nền có đơn; thêm chỉ xem công ty, không nhận, gọi xe, giao hoặc thu')
@cua_ban_that()
def dgq_cua():
    from vagabond import don_quay as q
    so_nen(q,['danh_sach'],[('danh_sach',())],du_lieu_dgq,['Sales User'])
    with _world(scope=['DGQ'],roles=['Sales User']):bi_chan(q.danh_sach)
    with _world(['DGQ'],scope=['DGQ']),du_lieu_dgq():
        r=q.danh_sach();assert [x['ma'] for x in r['ds']]==['DW-THU-A'] and r['ds'][0]['chi_doc']==1
        for fn in (q.xac_nhan,q.tu_choi,q.goi_xe,q.xong):
            import inspect
            args={k:'THU' for k,v in inspect.signature(fn).parameters.items() if v.default is inspect.Parameter.empty}
            bi_chan(fn,**args)


class HoSo(Dong):
    def as_dict(self):return dict(self)


@contextmanager
def du_lieu_kbm(mod=None):
    from datetime import date
    from vagabond import mua_vu as m, tat_ban_web as tat
    mod=mod or m;calls=[]
    row=HoSo(ma_hang='BANH-THU',ten_banh='Bánh thử',hinh='https://thu.invalid/banh.png',san_xuat=10,co_the_ban=8,ten_khach_cho='Khách thử')
    doc=HoSo(name='MUA-THU',ten_mua='Mùa thử',tu_ngay=date(2026,12,1),den_ngay=date(2026,12,31),tinh_trang='Dang chay',dong=[row],lich=[],dinh_muc=[],san_luong=[],dot=[],doi_ruot=[],ton_dau=[])
    def read(dt,**kw):
        calls.append(('all',dt,kw))
        return [copy.deepcopy(HoSo({k:v for k,v in doc.items() if k not in ('dong','lich')}))] if dt==m.DT else []
    def gd(dt,name):calls.append(('doc',dt,name));return copy.deepcopy(doc)
    with ExitStack() as st:
        for obj,name,fn in [(frappe,'get_all',read),(frappe,'get_doc',gd),(frappe.db,'exists',lambda *a:True),(frappe.db,'count',lambda *a:1)]:st.enter_context(patch.object(obj,name,side_effect=fn,create=True))
        st.enter_context(patch.object(tat,'bang',return_value={}))
        st.enter_context(patch.dict(mod.__dict__,{'_da_nhan_ngay':lambda d:{}}))
        yield calls


@ca('B2b2 KBM: nền có mùa và bánh; thêm đọc số lượng, không lưu hoặc đồng bộ; lõi dùng chung giữ nguyên')
@cua_ban_that()
def kbm_cua():
    from vagabond import mua_vu as m, bao_bi as b
    so_nen(m,['danh_sach','bang','bang_ngay'],[('danh_sach',()),('bang',('MUA-THU',)),('bang_ngay',('MUA-THU','2026-12-28'))],du_lieu_kbm,['Sales User'])
    with _world(scope=['KBM'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước quyền')):
        for fn,args in [(m.danh_sach,()),(m.bang,('MUA-THU',)),(m.bang_ngay,('MUA-THU',)),(b.tong_ket,('MUA-THU',))]:bi_chan(fn,*args)
    with _world(['KBM'],scope=['KBM']),du_lieu_kbm():
        assert m.danh_sach()['ds'][0]['name']=='MUA-THU'
        r=m.bang('MUA-THU');assert r['dong'][0]['san_xuat']==10 and r['dong'][0]['ten_khach_cho'].startswith('Đang ẩn')
        assert m.bang_ngay('MUA-THU','2026-12-28')['dong']
        for fn,args in [(m.tao_mua,()),(m.luu_o,()),(m.xin_dong_bo,()),(m.ngung_ngay,()),(m.dat_san_luong,())]:bi_chan(fn,*args)
    with _world(scope=['KBM'],roles=['Sales User']),du_lieu_kbm():
        assert m._doc_bang('MUA-THU')['dong'][0]['ten_khach_cho']=='Khách thử'


@ca('B2b2 CPX: ảnh chỉ đọc đúng khoản chi và đúng File đính kèm')
def cpx_tep():
    from vagabond import van_don as v
    def value(dt,key,field,**kw):
        if dt=='Chi Phi Shipper':
            assert key.get('shipper')==['in',['NV-A']]
            return '/private/files/thu.png' if key['name']=='CP-A' else None
        return 'FILE-THU' if key=={'file_url':'/private/files/thu.png','attached_to_doctype':'Chi Phi Shipper','attached_to_name':'CP-A'} else None
    with _world(['CPX'],scope=['CPX']),du_lieu_cpx(),patch.object(frappe.db,'get_value',side_effect=value),patch.object(frappe,'get_doc',return_value=Dong(file_name='thu.png',get_content=lambda:b'ANH-THU')) as doc,patch.object(frappe.local,'response',{},create=True):
        v.tai_tep_cpx('CP-A');assert frappe.local.response['filecontent']==b'ANH-THU'
        bi_chan(v.tai_tep_cpx,'CP-B')
        with patch.object(frappe.db,'get_value',return_value=None):bi_chan(v.tai_tep_cpx,'CP-A')
        assert doc.call_count==1


@ca('B2b2 TDW DGQ CPX: SQL thật loại liên kết chéo công ty, thiếu chứng từ và nhân viên nhiều công ty')
def pham_vi_sql():
    import sqlite3
    from vagabond import thu_ho_quay as q,van_don as v
    db=sqlite3.connect(':memory:')
    db.executescript('''
      create table `tabSales Invoice`(name text,company text,custom_pancake_id text);
      create table `tabVagabond Don Web`(name text,sales_invoice text,vgb_bill_quay text,pancake_id text,pancake_display_id text);
      create table `tabEmployee`(name text,user_id text,company text);
      insert into `tabSales Invoice` values ('SI-A','A','P-A'),('SI-B','B','P-B');
      insert into `tabVagabond Don Web` values ('DUNG','SI-A','','',''),('QUAY','','SI-A','',''),('P','','','P-A',''),('TRON','SI-A','SI-B','',''),('NGOAI','SI-B','','',''),('THIEU','SI-MAT','','',''),('MO_COI','','','',''),('P-CHEO','SI-A','','P-B','');
      insert into `tabEmployee` values ('E-A','NV-A','A'),('E-B','NV-B','B'),('E-C','NV-C','A'),('E-D','NV-C','B'),('E-E','NV-D','A'),('E-F','NV-D',''),('E-G','','A');
    ''')
    def sql(query,args=None,**kw):return db.execute(query.replace('%(ct)s',':ct').replace('%s','?'),args or ()).fetchall()
    with patch.object(frappe.db,'sql',side_effect=sql),patch.object(ncc,'_cong_ty_doc',return_value='A'):
        assert set(q._ten_don_doc('A'))=={'DUNG','QUAY','P'}
        assert v._nguoi_cpx()==['NV-A']
        db.execute("insert into `tabSales Invoice` values ('SI-C','B','P-A')")
        assert set(q._ten_don_doc('A'))=={'DUNG','QUAY'}
    db.close()


@ca('B2b2 TDW: đọc đơn ERP bằng ngày ISO thật, đúng khoảng, không kéo hoặc ghi nguồn ngoài')
@cua_ban_that()
def tdw_don_erp():
    from vagabond import thu_ho_pancake as p, cua_don as c, van_don as v
    from vagabond.ngay_pancake import unix_tu_iso
    def sql(query,args=None,**kw):
        assert args==('CT-THU-A',) and "i.company=%s" in query and 'not exists' in query
        return [('VGB-THU-A',),('VGB-THU-CU',),('P-NGOAI',)]
    docs={'VGB-THU-A':dict(id='VGB-THU-A',display_id='VGB-THU-A',inserted_at='2026-12-28T01:00:00',estimate_delivery_date='2026-12-29T01:00:00',status=1,bill_full_name='Khách thử',items=[]),
          'VGB-THU-CU':dict(id='VGB-THU-CU',inserted_at='2026-12-01T01:00:00',status=1,items=[])}
    with patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_all',return_value=[]),patch.object(frappe.db,'get_value',return_value={}),patch.object(c,'la_ma',side_effect=lambda p:p.startswith('VGB-')),patch.object(c,'doc',side_effect=lambda ma:docs[ma]) as read,patch.object(p,'_khoa',side_effect=AssertionError('gọi mạng')),patch.object(p,'_khoang',return_value=('inserted_at',unix_tu_iso('2026-12-28T00:00:00'),unix_tu_iso('2026-12-28T23:59:59'))),patch.object(v,'_mon_tu_pancake',return_value=[]):
        rows,msg=p.dong_man('dat1',cong_ty='CT-THU-A')
        assert [r['pc'] for r in rows]==['VGB-THU-A'] and 'cùng công ty' in msg
        read.reset_mock();assert p.dong_man('dat1','VGB-THU-B',cong_ty='CT-THU-A')[0]==[];read.assert_not_called()
        assert len(p.dong_man('dat1','VGB-THU-CU',cong_ty='CT-THU-A')[0])==1


@ca('B2b2: mỗi cửa đọc thật chỉ thêm một SQL dấu trong yêu cầu, ngoài ảnh chụp giữ lỗi cũ')
@cua_ban_that()
def dau_mot_lan():
    import importlib,inspect
    from vagabond import quyen_hieu_luc as h
    inv=json.loads(Path(__file__).with_name('cua_doc_b2b2.json').read_text())
    for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},{'da_tung_bat':True,'the_he':1,'ban':'BAN-THU','pham_vi':sorted(CU_12)}):
        for api,row in inv['api'].items():
            if row['loai']!='cua' or not any(api in m['api'] for m in inv['man'].values() if m['ma_o'] in ('KH','KSK','VD','CPX','OTP','TDW','DGQ','KBM')):continue
            mod,name=api.rsplit('.',1);fn=getattr(importlib.import_module(mod),name)
            args={k:'THU' for k,v in inspect.signature(fn).parameters.items() if v.default is inspect.Parameter.empty}
            calls=[]
            def sql(query,*a,**kw):
                assert 'tabSingles' in query,api
                calls.append(query);return [(json.dumps(state),)]
            with patch.object(frappe,'PermissionError',PermissionError,create=True),patch.object(frappe.local,'_vgb_b3a_dau',None,create=True),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_roles',return_value=[]),patch.object(h,'doc_ban',side_effect=AssertionError('đọc bản ngoài phạm vi')):
                for _ in range(2):bi_chan(fn,**args)
                assert len(calls)==1,(api,calls)


@ca('B2b2.2: hành vi trên app thật của tám ô và hai lối dùng chung')
def giao_dien():
    import subprocess
    subprocess.run(['node',str(Path(__file__).parent/'hanh_vi/quyen_b2b2_2.cjs')],check=True)


@contextmanager
def du_lieu_bao_bi(mod=None):
    import importlib,sqlite3
    importlib.import_module('vagabond.khung.kiem_thu.thu_ma_trung_992')
    db=sqlite3.connect(':memory:');calls=[]
    db.executescript('''
      create table `tabWarehouse`(name text,company text);
      create table `tabBin`(warehouse text,item_code text,actual_qty real);
      create table `tabPurchase Order`(name text,company text,docstatus int,transaction_date text);
      create table `tabPurchase Order Item`(name text,parent text,item_code text,schedule_date text);
      create table `tabPurchase Receipt`(name text,company text,docstatus int,is_return int,posting_date text);
      create table `tabPurchase Receipt Item`(parent text,item_code text,stock_qty real,purchase_order_item text);
      insert into `tabWarehouse` values ('K-A','CT-THU-A'),('K-B','CT-THU-B');
      insert into `tabBin` values ('K-A','BB-THU',3),('K-B','BB-THU',7);
      insert into `tabPurchase Order` values ('PO-A','CT-THU-A',1,'2026-12-01'),('PO-B','CT-THU-B',1,'2026-12-01');
      insert into `tabPurchase Order Item` values ('I-A','PO-A','BB-THU','2026-12-05'),('I-B','PO-B','BB-THU','2026-12-05');
      insert into `tabPurchase Receipt` values ('PR-A','CT-THU-A',1,0,'2026-12-06'),('PR-B','CT-THU-B',1,0,'2026-12-20');
      insert into `tabPurchase Receipt Item` values ('PR-A','BB-THU',10,'I-A'),('PR-B','BB-THU',20,'I-B');
    ''')
    def sql(query,args=None,**kw):
        calls.append(('sql',query,copy.deepcopy(args),kw))
        pars={**args,'ma0':args['ma'][0]};pars.pop('ma')
        cur=db.execute(query.replace('%(ma)s','(:ma0)').replace('%(ct)s',':ct'),pars)
        rs=cur.fetchall()
        return [Dong(zip([x[0] for x in cur.description],r)) for r in rs] if kw.get('as_dict') else rs
    def read(dt,**kw):
        calls.append(('all',dt,kw))
        if dt=='Item':return [Dong(name='BB-THU',item_name='Hộp Tết 2026',stock_uom='Cái')]
        if dt=='Purchase Receipt' and kw['filters'].get('company'):assert kw['filters']['company']=='CT-THU-A'
        return []
    with patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_all',side_effect=read),patch.object(frappe.db,'get_value',return_value=Dong(name='MUA-THU',ten_mua='Tết 2026',tu_ngay='2026-12-01',den_ngay='2026-12-31')),patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'):
        yield calls
    db.close()


@ca('B2b2 KBM: tổng kết có số liệu thật, SQL cũ giữ nguyên, kho và phiếu nhận chỉ cùng công ty')
@cua_ban_that()
def kbm_tong_ket():
    from vagabond import bao_bi as b
    so_nen(b,['tong_ket','lich_giao'],[('tong_ket',('MUA-THU',))],du_lieu_bao_bi,['Sales User'])
    with _world(['KBM'],scope=['KBM']),du_lieu_bao_bi():
        r=b.tong_ket('MUA-THU')
        assert r['dong'][0]['tua']=='Hộp Tết 2026 về trễ 1 ngày'
        assert r['dong'][1]['phu']=='Đã nhận 10, trong kho còn 3'


@ca('B2b2 KH: câu SQL không phạm vi giống hệt nền, đủ tham số khi có công ty')
def kh_cau_nen():
    from vagabond import khach_thuan as kt
    old=nen_cu(kt,'cau_ds_khach')
    for hang in (True,False):
        for cu in (True,False):
            for si in (True,False):
                assert kt.cau_ds_khach('1=1',hang,cu,dem_si=si)==old.cau_ds_khach('1=1',hang,cu,dem_si=si)


@ca('B2b2 VD: dòng xác nhận trước khi giao chỉ còn dấu trạng thái, không lộ số người đặt, người nhận hộ')
def vd_xac_nhan():
    from vagabond import van_don as v
    goc=dict(name='VD-A',trang_thai='Chờ giao',sdt='0900000001',sdt_nhan='0900000002',sdt_dat='0900000003',
             xn_tt='nguoi_khac',xn_ten='Người nhận hộ thử',xn_sdt='0900000004',xn_noi_dung='Lời khách thử',xn_luc='2026-12-28 10:00:00')
    da_gan=dict({k:x for k,x in goc.items() if not k.startswith('xn_') and k!='sdt_dat'},
                xn={'k':'nguoi_khac','thieu_sdt':0,'ten':'Người nhận hộ thử','sdt':'0900000004'})
    for d in (copy.deepcopy(goc),copy.deepcopy(da_gan)):
        v._tep_vd_doc(d)
        chu=json.dumps(d,ensure_ascii=False,default=str)
        for lo in ('090000000','Người nhận hộ thử','Lời khách thử'):assert lo not in chu,(lo,chu)
    assert d['xn']=={'k':'nguoi_khac','thieu_sdt':0}
