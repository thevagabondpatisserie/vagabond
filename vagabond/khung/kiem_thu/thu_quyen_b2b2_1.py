"""Nghiệm thu tám cửa đọc B2b.2 trên mã sản phẩm."""
import copy
import json
import types
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
import sys
import importlib
if "frappe.rate_limiter" not in sys.modules:
    sys.modules["frappe.rate_limiter"] = types.SimpleNamespace(rate_limit=lambda **kw: lambda fn: fn)
from vagabond import banh_si as bs, ung_truoc_don as utd, ncc
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong, bi_chan, khop
from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
with cua_ban_that():
    for _mod in ("bao_gia", "hop_dong_pdf", "thu_hop_dong", "hop_dong_dieu_chinh"):
        importlib.import_module("vagabond." + _mod)


def nen_cu(mod, *names):
    src=json.loads(Path(__file__).with_name('mau_b2b2.json').read_text())[mod.__name__.split('.')[-1]]
    old=types.ModuleType('nen_b2b2');old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(src[n] for n in names),old.__dict__)
    return old


@contextmanager
def du_lieu_bsi(mod=bs):
    calls=[]
    rows=[Dong(name='SO-THU-'+x,company='CT-THU-'+x,docstatus=1,customer='KH-THU',customer_name='Quán thử',
        delivery_date='2026-12-28',transaction_date='2026-12-01',creation='2026-12-01',grand_total=t,
        net_total=t,rounded_total=t,total_taxes_and_charges=0,vgb_si_ma='BSI-THU-'+x,vgb_si_tt='Cuối kỳ',
        vgb_si_du_lieu='{}',vgb_si_ngay_muon='2026-12-28',vgb_si_ngay_xn='2026-12-28',vgb_si_ngay_dong_y='',vgb_si_ngay_lam='')
        for x,t in [('A',100),('B',200)]]
    def sql(s,args=None,**kw):
        calls.append(('sql',s,args,kw))
        if 'tabSales Order' in s:
            return [copy.deepcopy(r) for r in rows if 'so.company=%s' not in s or r.company==args[-1]]
        return []
    def val(dt,key,fields,**kw):
        calls.append(('value',dt,key,fields,kw))
        if dt=='Sales Order':
            r=next((r for r in rows if r.name==key),None)
            return copy.deepcopy(r) if isinstance(fields,list) else r.get(fields)
        return None
    def exists(dt,loc):
        return any(khop(r,loc) for r in rows)
    with ExitStack() as st:
        st.enter_context(patch.object(frappe.db,'sql',side_effect=sql))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=val))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=exists))
        st.enter_context(patch.object(frappe,'get_all',side_effect=lambda *a,**kw:calls.append(('all',a,kw)) or []))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.dict(bs.__dict__,{'_hang_don':lambda *a:[dict(ma='BANH-THU',ten='Bánh thử',sl=1,gia=100,tien=100)]}))
        st.enter_context(patch.dict(mod.__dict__,{'_hom_nay':lambda:'2026-12-28',
            '_hang_don':lambda *a:[dict(ma='BANH-THU',ten='Bánh thử',sl=1,gia=100,tien=100)],
            '_la_ke_toan':lambda:False}))
        yield calls


@ca('B2b2 BSI: thu trước dữ liệu; thêm chỉ đúng đơn, đúng công ty, không mở ghi')
def bsi_cua():
    with _world(scope=['BSI'],roles=['Sales User']),patch.object(frappe.db,'sql',side_effect=AssertionError('đọc trước cửa')):
        bi_chan(bs.ds_don);bi_chan(bs.xem_don,'SO-THU-A')
    with _world(['BSI'],scope=['BSI']),du_lieu_bsi():
        r=bs.ds_don();assert [x['name'] for x in r['rows']]==['SO-THU-A']
        assert r['co_tien']==r['giao_duoc']==r['la_ke_toan']==0
        assert r['rows'][0]['tong'] is None and r['rows'][0]['phieu']==[]
        assert bs.xem_don('SO-THU-A')['dong'][0]['gia'] is None
        bi_chan(bs.xem_don,'SO-THU-B');bi_chan(bs.xem_don,'SO-NGOAI')
        with patch.object(utd,'ten_don_man',return_value=[]):
            bi_chan(bs.xem_don,'SO-THU-A')
        for fn,args in [(bs.kiem_tien_ve,('SO-THU-A',)),(bs.ghi_so_phieu,('SO-THU-A','PE-THU')),
                        (bs.giao,('SO-THU-A',))] if hasattr(bs,'giao') else [(bs.kiem_tien_ve,('SO-THU-A',)),(bs.ghi_so_phieu,('SO-THU-A','PE-THU'))]:
            bi_chan(fn,*args)


@ca('B2b2 BSI: nền có đơn giữ lỗi, kết quả, SQL; lõi Đơn hàng không bị thu ô')
def bsi_nen():
    old=nen_cu(bs,'ds_don','xem_don')
    for scope in ([],CU_12):
        for fn,args in [('ds_don',()),('xem_don',('SO-THU-A',))]:
            out=[]
            for mod in (old,bs):
                with _world(scope=scope,roles=['Bếp']),du_lieu_bsi(mod) as calls:
                    # Vai bếp thật lấy từ danh bạ quyền sản phẩm.
                    with patch.object(frappe,'get_roles',return_value=[next(x for x in bs.QUYEN_XEM_SI if x not in bs.QUYEN_GIAO_SI)]):
                        out.append((getattr(mod,fn)(*args),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
            with _world(scope=scope):assert bi_chan(getattr(old,fn),*args)==bi_chan(getattr(bs,fn),*args)
    with _world(scope=['BSI'],roles=['Sales User']),du_lieu_bsi(),patch.object(bs,'_co_tien',return_value=False):
        assert len(bs._doc_ds_don()['rows'])==2


@ca('B2b2 BSI: chứng từ liên kết lọc công ty trước dữ liệu')
def bsi_lien_ket():
    with patch.object(frappe,'get_all',return_value=[]) as read:
        utd.ds_phieu('SO-THU',cong_ty='CT-THU-A')
        assert read.call_args.kwargs['filters']['company']=='CT-THU-A'
    with patch.object(frappe.db,'get_value',return_value=None) as read:
        bs._hoa_don_cua('BSI-THU',cong_ty='CT-THU-A')
        assert read.call_args.args[1].get('company')=='CT-THU-A'


@contextmanager
def du_lieu_bsikh(mod=bs):
    from vagabond import gia_si as gs
    calls=[]
    kh=Dong(name='KH-THU',customer_name='Quán thử',vgb_si_web=1,vgb_si_cuoi_ky=1,vgb_si_gpkd='/private/files/thu.pdf',image='',vgb_si_sdt='',tax_id='')
    def read(dt,**kw):
        calls.append(('all',dt,copy.deepcopy(kw)))
        if dt=='Customer':return [copy.deepcopy(kh)]
        if dt==bs.DT_DK:return [Dong(name='DK-THU',khach='KH-THU',trang_thai='Chờ duyệt',creation='2026-12-01')]
        return []
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=lambda *a,**k:calls.append(('value',a,k)) or copy.deepcopy(kh)))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=lambda dt,loc:loc.get('name',loc.get('khach'))=='KH-THU'))
        st.enter_context(patch.object(frappe.db,'sql',side_effect=lambda *a,**k:calls.append(('sql',a,k)) or []))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.dict(mod.__dict__,{'gia_cua_khach':lambda k:{'BANH-THU':dict(ten='Bánh thử',gia=100,nguon='bac')},
            '_anh_xa_si':lambda:{},'_ds_ngung':lambda k:[],'nguoi_dat_cua':lambda *a:[]}))
        for fn,val in [('bang_quan_moi','Thử'),('bac_cua_khach','Thử'),('ds_bang_chon',[]),('hd_cua_khach',[]),('bang_muc_san',''),('san_tung_mon',{})]:
            st.enter_context(patch.object(gs,fn,return_value=val))
        yield calls


@ca('B2b2 BSIKH: thu mọi cửa, thêm đọc khách sỉ, lịch sử cùng công ty và ghi vẫn chặn')
def bsikh_cua():
    for fn,args in [(bs.ds_dang_ky,()),(bs.ds_khach,()),(bs.bang_gia,('KH-THU',)),(bs.tai_tep_khach,('KH-THU','logo'))]:
        with _world(scope=['BSIKH'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
            assert bi_chan(fn,*args)[1]=='Bạn chưa được vào mục này.'
    with _world(['BSIKH'],scope=['BSIKH']),du_lieu_bsikh() as calls:
        assert bs.ds_dang_ky()['rows'];assert bs.ds_khach()['rows']
        got=bs.bang_gia('KH-THU');assert got['gia'] and got['khach']['vgb_si_gpkd'].startswith('Tệp đang ẩn')
        assert any('s.company=%s' in c[1][0] and c[1][1][-1]=='CT-THU-A' for c in calls if c[0]=='sql')
        bi_chan(bs.bang_gia,'KH-NGOAI')
        for fn,args in [(bs.duyet,('DK-THU',)),(bs.luu_khach,('KH-THU',)),(bs.luu_gia,('KH-THU','BANH-THU',100)),(bs.luu_nguoi_dat,('KH-THU',[]))]:
            bi_chan(fn,*args)


@ca('B2b2 BSIKH: nền có khách và giá giữ nguyên kết quả, lỗi, truy vấn')
def bsikh_nen():
    for fn,args in [('ds_dang_ky',()),('ds_khach',()),('bang_gia',('KH-THU',))]:
        old=nen_cu(bs,fn)
        for scope in ([],CU_12):
            out=[]
            for mod in (old,bs):
                with _world(scope=scope,roles=['Sales User']),du_lieu_bsikh(mod) as calls:
                    out.append((getattr(mod,fn)(*args),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
            with _world(scope=scope):assert bi_chan(getattr(old,fn),*args)==bi_chan(getattr(bs,fn),*args)
    # Lõi giá khách web/lên đơn không phụ thuộc BSIKH.
    with _world(scope=['BSIKH']),patch.object(bs,'_dong_gia',return_value=[]),patch('vagabond.gia_si.tang_bang',return_value=(None,{},None,{})),patch.object(bs,'mon_ngung',return_value=[]):
        assert bs.gia_cua_khach('KH-THU')=={}


@ca('B2b2 BSIKH: File sai quan hệ bị từ chối trước metadata và bytes')
def bsikh_tep():
    with _world(['BSIKH'],scope=['BSIKH']),patch.object(bs,'_kiem_khach_doc'),patch.object(frappe.local,'response',{},create=True):
        f=Dong(attached_to_doctype='Customer',attached_to_name='KH-THU',file_url='/private/files/thu.pdf',file_name='thu.pdf',get_content=lambda:b'THU')
        with patch.object(frappe.db,'get_value',side_effect=['/private/files/thu.pdf','F-THU']),patch.object(frappe,'get_doc',return_value=f):
            bs.tai_tep_khach('KH-THU','logo');assert frappe.local.response['filecontent']==b'THU'
        with patch.object(frappe.db,'get_value',side_effect=['/private/files/thu.pdf',None]),patch.object(frappe,'get_doc',side_effect=AssertionError('metadata trước quan hệ')):
            bi_chan(bs.tai_tep_khach,'KH-THU','logo')
        f.attached_to_name='KH-KHAC'
        with patch.object(frappe.db,'get_value',side_effect=['/private/files/thu.pdf','F-THU']),patch.object(frappe,'get_doc',return_value=f):
            bi_chan(bs.tai_tep_khach,'KH-THU','logo')
        # Giấy phép và hợp đồng giá có số điện thoại, địa chỉ khách: từ chối trước khi đọc.
        with patch.object(frappe.db,'get_value',side_effect=AssertionError('đọc tệp ẩn')),patch.object(frappe,'get_doc',side_effect=AssertionError('đọc tệp ẩn')):
            for loai in ('giay_phep','hop_dong'):assert 'Tệp đang ẩn' in bi_chan(bs.tai_tep_khach,'KH-THU',loai)[1],loai


@contextmanager
def du_lieu_hdg():
    calls=[]
    rows=[Dong(name='HD-THU-'+x,ten='Hợp đồng thử',trang_thai='Nhap',gia_tri=t,ma_event='',tep_hop_dong_chot='',ngay_su_kien='') for x,t in [('A',100),('B',200)]]
    def sql(s,args=None,**kw):
        calls.append(('sql',s,args))
        if 'select h.name' in s:
            assert 'ifnull(s.company,\'\')!=%s' in s
            return [('HD-THU-A',)]
        if 'count(name)' in s:
            return [(1,100,40)] if 'company=%s' in s else [(2,300,140)]
        return []
    def read(dt,**kw):
        calls.append(('all',dt,copy.deepcopy(kw)))
        if dt=='Hop Dong Ban Hang':return [copy.deepcopy(r) for r in rows if khop(r,kw.get('filters'))]
        return []
    with patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe.db,'count',return_value=0,create=True),patch.object(frappe,'get_all',side_effect=read),patch.object(frappe,'get_doc',side_effect=lambda dt,name:copy.deepcopy(next(r for r in rows if r.name==name))),patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'):
        yield calls


@ca('B2b2 HDG: mọi cửa đọc bị thu trước dữ liệu; thêm chỉ đọc hợp đồng đúng phạm vi')
def hdg_cua():
    from vagabond import hop_dong as hd, bao_gia as bg, hop_dong_pdf as pdf, thu_hop_dong as th, hop_dong_dieu_chinh as dc
    cases=[(hd.danh_sach,()),(hd.chi_tiet,('HD-THU-A',))]
    for mod,fs in [(bg,['cai_dat','danh_sach','chi_tiet','lich_su','tv_danh_sach','tv_chi_tiet','cd_doc','mau_ds','xem_truoc','xuat_pdf']),
                   (pdf,['chi_tiet','xem_truoc','xuat_pdf']),(th,['ds_phieu','xem_phieu','xem_truoc','xuat_pdf']),(dc,['lich_su','tai_ve_ban_chot'])]:
        for fn in fs:cases.append((getattr(mod,fn),() if fn in ['cai_dat','danh_sach','tv_danh_sach','cd_doc','mau_ds','ds_phieu'] else ('HD-THU-A',)))
    with _world(scope=['HDG'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')),patch.object(frappe.db,'sql',side_effect=AssertionError('SQL trước cửa')),patch.object(frappe,'get_doc',side_effect=AssertionError('hồ sơ trước cửa')):
        for fn,args in cases:bi_chan(fn,*args)
    with _world(['HDG'],scope=['HDG']),du_lieu_hdg():
        got=hd.danh_sach();assert [r.name for r in got['rows']]==['HD-THU-A']
        assert got['rows'][0]['da_xuat']==100 and got['chi_doc']==1
        assert hd.chi_tiet('HD-THU-A')['da_xuat']==100
        bi_chan(hd.chi_tiet,'HD-THU-B')
        for fn,args in [(hd.tao,('Thử',)),(hd.doi_trang_thai,('HD-THU-A','Nhap')),(hd.gan_hoa_don,('HD-THU-A','SI-THU')),(bg.luu,({},)),(th.tao_phieu,('HD-THU-A',)),(pdf.gui_email,('HD-THU-A',))]:bi_chan(fn,*args)


@ca('B2b2 HDG: nền hợp đồng có dòng giữ kết quả, lỗi và SQL')
def hdg_nen():
    from vagabond import hop_dong as hd
    old=nen_cu(hd,'danh_sach','chi_tiet')
    for scope in ([],CU_12):
        for fn,args in [('danh_sach',()),('chi_tiet',('HD-THU-A',))]:
            out=[]
            for mod in (old,hd):
                with _world(scope=scope,roles=['Sales User']),du_lieu_hdg() as calls:out.append((getattr(mod,fn)(*args),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
            with _world(scope=scope):assert bi_chan(getattr(old,fn),*args)==bi_chan(getattr(hd,fn),*args)


@ca('B2b2 HDG: người chỉ xem không mở được bản hợp đồng đã ký; cấu hình không lộ tài khoản')
def hdg_tep():
    from vagabond import hop_dong as hd, bao_gia as bg, hop_dong_dieu_chinh as dc
    with _world(['HDG'],scope=['HDG']),du_lieu_hdg(),patch.object(frappe.db,'get_value',return_value=None),patch.object(frappe,'get_doc',side_effect=AssertionError('metadata trước quan hệ')):
        assert not hasattr(hd,'tai_tep')
        bi_chan(dc.tai_ve_ban_chot,'HD-THU-B')
        with patch.object(dc,'ban_chot_cua',return_value='/private/files/thu.pdf'):assert 'Tệp đang ẩn' in bi_chan(dc.tai_ve_ban_chot,'HD-THU-A')[1]
    with _world(['HDG'],scope=['HDG']),patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'),patch.object(bg,'_cd',return_value=dict(ngan_hang_vi='TK-GIA-THU',ngan_hang_en='TK-GIA-THU')):
        assert bg.cd_doc()==dict(ngan_hang_vi='',ngan_hang_en='')


@contextmanager
def du_lieu_dsck(mod=None):
    import re
    import vagabond
    from vagabond import doi_soat_ck as ck
    mod=mod or ck;calls=[]
    rows=[Dong(name='SI-THU-'+x,company='CT-THU-'+x,creation='2026-12-28 10:00',docstatus=1,grand_total=t,
        vgb_quay='Q-THU',vgb_ma_tham_chieu='TK-GIA-THU',custom_pancake_display_id='VGBABCDE',customer_name='Khách thử',vgb_ghi_chu_doi_soat='TK-GIA-THU',custom_nguon='Quầy') for x,t in [('A',100),('B',200)]]
    fake=types.ModuleType('vagabond.ban_hang')
    fake.RE_MA_BILL=re.compile(r'VGB[A-Z]{5}')
    fake._sepay_theo_ma_bill=lambda *a,**k: calls.append(('sepay',a,k)) or ({'VGBABCDE':{'nhan':100}},[])
    fake._gan_can_ck=lambda rows:None;fake._can_ck=lambda r:r.grand_total
    old=sys.modules.get('vagabond.ban_hang');sys.modules['vagabond.ban_hang']=fake
    try:
        with patch.object(vagabond,'ban_hang',fake,create=True),patch.object(frappe,'get_all',side_effect=lambda dt,**kw:calls.append(('all',dt,copy.deepcopy(kw))) or [copy.deepcopy(r) for r in rows if khop(r,kw.get('filters')) or (kw['filters'].get('company') in (None,r.company) and dt=='Sales Invoice')]),patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'),patch.dict(mod.__dict__,{'_diem_ds_he':lambda:[]}):
            yield calls
    finally:
        if old is None:sys.modules.pop('vagabond.ban_hang',None)
        else:sys.modules['vagabond.ban_hang']=old


@ca('B2b2 DSCK: thu trước đọc, thêm đúng công ty, che tham chiếu ngân hàng, không gắn giao dịch')
@cua_ban_that()
def dsck_cua():
    from vagabond import doi_soat_ck as ck
    with _world(scope=['DSCK'],roles=['Accounts User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
        assert bi_chan(ck.ds_bill_ck)[1]=='Bạn chưa được vào mục này.'
    with _world(['DSCK'],scope=['DSCK']),du_lieu_dsck() as calls:
        r=ck.ds_bill_ck('2026-12-28');assert [x['name'] for x in r['rows']]==['SI-THU-A']
        assert r['rows'][0]['ma_tc']==r['rows'][0]['vet']==''
        assert next(x for x in calls if x[0]=='sepay')[2]['cong_ty']=='CT-THU-A'
        assert not ck.co_quyen_ngoai()
        with cua_ban_that():
            import importlib
            bi_chan(importlib.import_module('vagabond.ban_hang')._kiem_quyen_ban)


@ca('B2b2 DSCK: nền có bill giữ nguyên lỗi, kết quả và truy vấn')
def dsck_nen():
    from vagabond import doi_soat_ck as ck
    old=nen_cu(ck,'ds_bill_ck')
    for scope in ([],CU_12):
        out=[]
        for mod in (old,ck):
            with _world(scope=scope,roles=['Accounts User']),du_lieu_dsck(mod) as calls:out.append((mod.ds_bill_ck('2026-12-28'),copy.deepcopy(calls)))
        assert out[0]==out[1]
        with _world(scope=scope):assert bi_chan(old.ds_bill_ck)==bi_chan(ck.ds_bill_ck)


@contextmanager
def du_lieu_vd():
    calls=[]
    rows=[Dong(name='VD-THU-'+x,hoa_don='SI-THU-'+x,pancake_id='DON-THU-'+x,company='CT-THU-'+x,ngay_giao='2026-12-28',trang_thai='Đã giao',kenh='Ahamove',phi_giao=t,tien_thu_ho=t,shipper='giao@example.invalid',ma_don='DON-THU-'+x,khach='Khách thử',da_doi_soat=0,chuyen='') for x,t in [('A',100),('B',200)]]
    inv=[Dong(name='SI-THU-'+x,company='CT-THU-'+x,custom_pancake_id='DON-THU-'+x,docstatus=1,posting_date='2026-12-28',customer='KH-THU',grand_total=t,outstanding_amount=t,vgb_pt_thanh_toan='',vgb_khach_no='',custom_nguon='Quầy',owner='thu@example.invalid') for x,t in [('A',100),('B',200)]]
    def read(dt,**kw):
        calls.append(('all',dt,copy.deepcopy(kw)))
        return [copy.deepcopy(r) for r in (rows if dt=='Van Don' else inv if dt=='Sales Invoice' else []) if khop(r,kw.get('filters'))]
    def sql(q,args=None,**kw):
        calls.append(('sql',q,args))
        assert 'o.company=%(ct)s' in q and "ifnull(s.company,'')!=%(ct)s" in q
        return [('VD-THU-A',)]
    with patch.object(frappe,'get_all',side_effect=read),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe.db,'get_value',return_value='Người giao thử'),patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'):
        yield calls


@ca('B2b2 DSCOD: thu trước đọc, thêm đúng vận đơn, không mở xác nhận nhận tiền')
def dscod_cua():
    from vagabond import van_don as vd
    with _world(scope=['DSCOD'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
        assert bi_chan(vd.doi_soat_cod)[1]=='Bạn chưa được vào mục này.'
    with _world(['DSCOD'],scope=['DSCOD']),du_lieu_vd() as calls:
        got=vd.doi_soat_cod('2026-12-28');assert len(got)==1 and got[0]['tong_cod']==100
        assert [r['name'] for r in got[0]['don']]==['VD-THU-A']
        assert next(c for c in calls if c[0]=='all' and c[1]=='Sales Invoice')[2]['filters']['company']=='CT-THU-A'
        bi_chan(vd.xac_nhan_cod,'giao@example.invalid')


@ca('B2b2 DSCOD: nền có hai vận đơn giữ nguyên kết quả, lỗi, truy vấn')
def dscod_nen():
    from vagabond import van_don as vd
    old=nen_cu(vd,'doi_soat_cod')
    for scope in ([],CU_12):
        out=[]
        for mod in (old,vd):
            with _world(scope=scope,roles=['Sales User']),du_lieu_vd() as calls:out.append((mod.doi_soat_cod('2026-12-28'),copy.deepcopy(calls)))
        assert out[0]==out[1]
        with _world(scope=scope):assert bi_chan(old.doi_soat_cod)==bi_chan(vd.doi_soat_cod)


@contextmanager
def xlsx_gia():
    import io
    fake=types.ModuleType('frappe.utils.xlsxutils');fake.make_xlsx=lambda rows,*a:io.BytesIO(json.dumps(rows,ensure_ascii=False,default=str).encode())
    old=sys.modules.get(fake.__name__);sys.modules[fake.__name__]=fake
    try:yield
    finally:
        if old is None:sys.modules.pop(fake.__name__,None)
        else:sys.modules[fake.__name__]=old


@ca('B2b2 PHIAPP: tổng, chi tiết và Excel cùng công ty; vai cũ và cửa ghi giữ nguyên')
def phiapp_cua():
    import base64
    from vagabond import van_don as vd
    for fn in (vd.phi_book_app,vd.phi_book_app_xuat_excel):
        with _world(scope=['PHIAPP'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
            assert bi_chan(fn)[1]=='Bạn chưa được vào mục này.'
    with _world(['PHIAPP'],scope=['PHIAPP']),du_lieu_vd(),xlsx_gia():
        got=vd.phi_book_app(chi_tiet=1);assert got['tong_tien']==100 and len(got['don'])==1
        data=base64.b64decode(vd.phi_book_app_xuat_excel()['b64']).decode();assert 'VD-THU-A' in data and 'VD-THU-B' not in data
        bi_chan(vd.xac_nhan_cod,'giao@example.invalid')
    for fn in ('phi_book_app','phi_book_app_xuat_excel'):
        old=nen_cu(vd,fn)
        for scope in ([],CU_12):
            out=[]
            for mod in (old,vd):
                with _world(scope=scope,roles=['Sales User']),du_lieu_vd() as calls,xlsx_gia():out.append((getattr(mod,fn)(),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
            with _world(scope=scope):assert bi_chan(getattr(old,fn))==bi_chan(getattr(vd,fn))


@ca('B2b2 CBTT: chỉ hoá đơn, vận đơn cùng công ty; nền và cửa ghi giữ nguyên')
def cbtt_cua():
    from vagabond import van_don as vd
    with _world(scope=['CBTT'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
        assert bi_chan(vd.canh_bao_thanh_toan)[1]=='Bạn chưa được vào mục này.'
    with _world(['CBTT'],scope=['CBTT']),du_lieu_vd():
        got=vd.canh_bao_thanh_toan();assert [r['hoa_don'] for r in got['rows']]==['SI-THU-A']
        bi_chan(vd.xac_nhan_cod,'giao@example.invalid')
    old=nen_cu(vd,'canh_bao_thanh_toan')
    for scope in ([],CU_12):
        out=[]
        for mod in (old,vd):
            with _world(scope=scope,roles=['Sales User']),du_lieu_vd() as calls:out.append((mod.canh_bao_thanh_toan(),copy.deepcopy(calls)))
        assert out[0]==out[1]
        with _world(scope=scope):assert bi_chan(old.canh_bao_thanh_toan)==bi_chan(vd.canh_bao_thanh_toan)


@ca('B2b2 PHHUY: thu trước dữ liệu, thêm đúng phiếu, không ghi bù, Excel che tài khoản')
@cua_ban_that()
def phhuy_cua():
    from vagabond import don_huy as dh, hoan_tien as ht
    from vagabond.khung.kiem_thu.thu_quyen_bon_o import du_lieu_ht
    for fn,args in [(dh.ds_phieu,()),(dh.xuat_excel_phieu,()),(dh.tai_tep,('HT-THU-A','F-THU'))]:
        with _world(scope=['PHHUY'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
            assert bi_chan(fn,*args)[1]=='Bạn chưa được vào mục này.'
    with _world(['PHHUY'],scope=['PHHUY']),du_lieu_ht() as calls:
        got=dh.ds_phieu();assert [r['name'] for r in got['dong']]==['HT-THU-A']
        assert got['dong'][0]['so_tk']=='' and got['dong'][0]['diem_ban']=='DIEM-THU'
        data=dh.xuat_excel_phieu();assert data['tong_dong']==1 and 'TK-KHACH-THU' not in str(data)
        assert not [c for c in calls if c[0] in ('write','commit')]
        with patch.object(frappe.db,'get_value',side_effect=AssertionError('metadata trước phạm vi')):
            bi_chan(dh.tai_tep,'HT-THU-B','F-THU')
        with patch.object(frappe.db,'get_value',return_value=None),patch.object(ht,'ruot_tep_b64',side_effect=AssertionError('ruột trước quan hệ')):
            bi_chan(dh.tai_tep,'HT-THU-A','F-NGOAI')
        bi_chan(dh.tao_hoan,'DON-THU')
        bi_chan(ht.hoan_thanh,'HT-THU-A')


@ca('B2b2 PHHUY: nền có phiếu giữ kết quả, lỗi và truy vấn; lõi không gác ô')
@cua_ban_that()
def phhuy_nen():
    from vagabond import don_huy as dh
    from vagabond.khung.kiem_thu.thu_quyen_bon_o import du_lieu_ht
    old=nen_cu(dh,'ds_phieu','xuat_excel_phieu')
    for scope in ([],CU_12):
        for fn in ('ds_phieu','xuat_excel_phieu'):
            out=[]
            for mod in (old,dh):
                with _world(scope=scope,roles=['Sales User']),du_lieu_ht(mod) as calls:out.append((getattr(mod,fn)(),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
            with _world(scope=scope):assert bi_chan(getattr(old,fn))==bi_chan(getattr(dh,fn))
    with _world(scope=['PHHUY'],roles=['Sales User']),du_lieu_ht():
        assert len(dh._doc_ds_phieu()['dong'])==2


def _kiem_ke(env=None):
    import ast,subprocess,os
    p=Path(__file__).parent;d=json.loads((p/'cua_doc_b2b2.json').read_text())
    en=dict(os.environ,**(env or {}),VGB_QUET_ROOTS=json.dumps(list(d['man'])),VGB_QUET_STOP=json.dumps(d['ranh_man']))
    actual=json.loads(subprocess.run(['node',str(p/'quet_cua_b2a.cjs')],env=en,capture_output=True,text=True,check=True).stdout)
    assert set(d['o_cong_bo'])=={'EVSAP','EVT','QLDT','DDT','TQV','DATBAN','BTM','KM','GMBQR','KH','KSK','VD','CPX','OTP','TDW','DGQ','KBM','BSI','BSIKH','HDG','DSCK','DSCOD','PHIAPP','CBTT','PHHUY'}
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    assert set(d['o_cong_bo']) <= O_THU_DUOC, 'Mọi ô đã rà phải được công bố trong mã sản phẩm'
    assert not set(d['man']) & set(d['ranh_man']), 'Không được chặn ngay gốc màn cần kiểm kê'
    for name,got in actual.items():
        assert got['apis'],name
        assert set(got['apis']) <= set(d['api']), (name, set(got['apis']) - set(d['api']))
        row=d['man'][name];assert row['da_ra'] is True
        assert set(got['apis'])==set(row['api']),(name,set(got['apis'])^set(row['api']))
        assert got['unknown']==row['chua_ro'],name
    for api,row in d['api'].items():
        assert row['loai'] in ('cua','ghi','dung_chung') and len(row['ly_do'])>30
        if row['loai']=='cua':
            mod,fn=api.rsplit('.',1);s=Path(mod.replace('.','/')+'.py').read_text()
            node=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name==fn)
            assert row['ham_gac']+'(' in ast.unparse(node),api


@ca('B2b2: kiểm kê đủ tám ô, đường động, tệp và ranh chuyển màn')
def kiem_ke():
    _kiem_ke()


@ca('B2b2: API đọc mới chưa khai phải làm đỏ kiểm kê')
def kiem_ke_api_moi():
    try:_kiem_ke({'VGB_B2B2_THEM_API':'1'})
    except AssertionError:pass
    else:raise AssertionError('bỏ lọt cửa mới')


@ca('B2b2: app thật chặn tám ô trước API, chỉ đọc không hiện nút ghi')
def giao_dien():
    import subprocess
    subprocess.run(['node',str(Path(__file__).parent/'hanh_vi/quyen_b2b2.cjs')],check=True)


@ca('B2b2: mọi cửa thao tác trong kiểm kê vẫn từ chối người chỉ được thêm ô')
@cua_ban_that()
def cac_cua_ghi():
    import inspect,importlib,ast
    d=json.loads(Path(__file__).with_name('cua_doc_b2b2.json').read_text())
    # Các cửa hoàn tiền nhập helper trước khi kiểm vai; nạp helper sản phẩm thật.
    b=importlib.import_module('vagabond.ban_hang');source=Path('vagabond/ban_hang.py').read_text()
    for node in ast.parse(source).body:
        if isinstance(node,ast.FunctionDef) and node.name in ('_ghi_vet','_otp_kiem'):
            exec(ast.get_source_segment(source,node),b.__dict__)
    with _world(d['o_cong_bo'],scope=d['o_cong_bo']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước quyền ghi')),patch.object(frappe,'get_doc',side_effect=AssertionError('hồ sơ trước quyền ghi')),patch.object(frappe.db,'sql',side_effect=AssertionError('SQL trước quyền ghi')):
        for api,row in d['api'].items():
            if row['loai']!='ghi':continue
            mod,name=api.rsplit('.',1);module=importlib.import_module(mod)
            if mod=='vagabond.ban_hang':
                src=Path('vagabond/ban_hang.py').read_text()
                node=next(n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name==name)
                exec(ast.get_source_segment(src,node),module.__dict__)
            fn=getattr(module,name)
            args={k:'THU' for k,v in inspect.signature(fn).parameters.items() if v.default is inspect.Parameter.empty and v.kind not in (v.VAR_POSITIONAL,v.VAR_KEYWORD)}
            args.update(row.get('tham_so_thu', {}))
            try:
                # Chỉ giả thư viện vận chuyển để nhập mô đun được; gọi mạng sẽ lỗi.
                with patch.dict(sys.modules, {'requests': types.ModuleType('requests')}):
                    fn(**args)
            except (PermissionError,frappe.ValidationError) as e:
                if 'loi_cu' in row:assert str(e)==row['loi_cu'],(api,str(e))
                else:assert any(s in str(e).lower() for s in ('quyền','chỉ ','kế toán','bán hàng','sales')),(api,str(e))
            else:raise AssertionError('Mở thao tác '+api)


@ca('B2b2: tất cả cửa đọc đã công bố chặn trước dữ liệu kể cả khi còn vai cũ')
@cua_ban_that()
def tat_ca_cua_doc():
    import importlib,inspect
    d=json.loads(Path(__file__).with_name('cua_doc_b2b2.json').read_text())
    with _world(scope=d['o_cong_bo'],roles=['Sales User','Accounts User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')),patch.object(frappe,'get_doc',side_effect=AssertionError('hồ sơ trước cửa')),patch.object(frappe.db,'get_value',side_effect=AssertionError('giá trị trước cửa')),patch.object(frappe.db,'sql',side_effect=AssertionError('SQL trước cửa')):
        for api,row in d['api'].items():
            if row['loai']!='cua':continue
            mod,name=api.rsplit('.',1);fn=getattr(importlib.import_module(mod),name)
            args={k:'THU' for k,v in inspect.signature(fn).parameters.items() if v.default is inspect.Parameter.empty}
            assert bi_chan(fn,**args)==('PermissionError','Bạn chưa được vào mục này.'),api


@ca('B2b2: SQL sản phẩm loại vận đơn trộn công ty, hợp đồng event và báo giá liên kết chéo')
def pham_vi_sql():
    import sqlite3
    from vagabond import van_don as vd, hop_dong as hd, bao_gia as bg
    db=sqlite3.connect(':memory:')
    db.executescript('''
      create table `tabSales Invoice`(name text,company text,custom_hop_dong text,custom_pancake_id text);
      create table `tabSales Order`(name text,company text);
      create table `tabVan Don`(name text,hoa_don text,don_si text,pancake_id text);
      create table `tabHop Dong Ban Hang`(name text,ma_event text,bao_gia text);
      create table `tabBao Gia Ban Hang`(name text,hop_dong text);
      insert into `tabSales Invoice` values ('SI-A','A','HD-A','P-A'),('SI-B','B','HD-B','P-B');
      insert into `tabSales Order` values ('SO-A','A'),('SO-B','B');
      insert into `tabVan Don` values ('DUNG','SI-A','',''),('SI','', 'SO-A',''),('TRON','SI-A','SO-B',''),('KHAC','SI-B','',''),('MO_COI','','',''),('P','', '', 'P-A');
      insert into `tabHop Dong Ban Hang` values ('HD-A','','BG-A'),('HD-B','','BG-B'),('HD-E','EV-THU','BG-E'),('HD-CHUNG','','');
      insert into `tabBao Gia Ban Hang` values ('BG-A','HD-A'),('BG-B','HD-B'),('BG-E','HD-E'),('BG-CHUNG',''),('BG-CHEO','HD-B');
    ''')
    def sql(query,args=None,**kw):
        query=query.replace('%(ct)s',':ct').replace('%s','?')
        return db.execute(query,args or ()).fetchall()
    with patch.object(frappe.db,'sql',side_effect=sql):
        assert set(vd._ten_van_don_doc('A'))=={'DUNG','SI','P'}
        assert set(hd._ten_doc_hdg('A'))=={'HD-A','HD-CHUNG'}
        assert set(bg._ten_doc_hdg('A'))=={'BG-A','BG-CHUNG'}
    db.close()


@ca('B2b2 HDG: tờ in của người chỉ xem không nhúng bản khách đã ký, không đọc PDF ngoài công ty')
def hdg_phu_luc():
    from vagabond import hop_dong_pdf as hp, hop_dong as hd
    with _world(['HDG'],scope=['HDG']),du_lieu_hdg(),patch.object(frappe.db,'get_value',side_effect=AssertionError('đọc trước công ty')):
        bi_chan(hp._doc_xuat_pdf,'HD-THU-B',cong_ty='CT-THU-A',chi_doc=True)
    f=Dong(file_name='thu.png',file_url='/private/files/thu.png',attached_to_doctype=hp.DT,attached_to_name='HD-THU-A',get_content=lambda:b'ANH-THU')
    def value(dt,key,field,**kw):
        if dt==hp.DT:return '/private/files/thu.png' if field=='phu_luc_scan' else ''
        return 'F-THU' if key==dict(file_url=f.file_url,attached_to_doctype=hp.DT,attached_to_name='HD-THU-A') else None
    with _world(['HDG'],scope=['HDG']),patch.object(hd,'_kiem_doc_hdg'),patch.object(frappe.db,'get_value',side_effect=value),patch.object(frappe,'get_doc',return_value=f) as doc:
        html=hp._khoi_phu_luc('HD-THU-A','HD-THU-A',cong_ty='CT-THU-A',chi_doc=True)
        assert 'PHỤ LỤC 01' in html and 'QU5ILVRI' not in html and '/private/files' not in html
        assert doc.call_count==0
