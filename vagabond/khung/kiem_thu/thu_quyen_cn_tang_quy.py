"""Cửa đọc công nợ, hàng tặng và biên nhận: chỉ dữ liệu giả, không gọi mạng."""
import json
import types
import sys
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_ncc_no import Row, bi_chan, cua_ban_that


@contextmanager
def pdf_gia():
    old=sys.modules.get('frappe.utils.pdf')
    mod=types.ModuleType('frappe.utils.pdf');mod.get_pdf=lambda html,**kw:html.encode()
    sys.modules['frappe.utils.pdf']=mod
    try:yield
    finally:
        if old is None:sys.modules.pop('frappe.utils.pdf',None)
        else:sys.modules['frappe.utils.pdf']=old


@contextmanager
def du_lieu_cn(mod, scoped=False):
    from vagabond import thu_tien as tt, cong_no as c
    calls=[]
    def read(dt, **kw):
        calls.append((dt,kw))
        if dt=='Sales Invoice':
            rows=[Row(name='HD-A',company='CT-A',customer='KH-THU',customer_name='Khách thử',posting_date='2026-12-01',
                grand_total=100,outstanding_amount=100,vgb_pt_thanh_toan='Công nợ'),
                Row(name='HD-B',company='CT-B',customer='KH-THU',customer_name='Khách thử',posting_date='2026-12-01',
                grand_total=200,outstanding_amount=200,vgb_pt_thanh_toan='Công nợ')]
            if scoped:assert kw['filters'].get('company')=='CT-A'
            return [r for r in rows if not kw['filters'].get('company') or r.company==kw['filters']['company']]
        return []
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(tt,'si_co_dong_cong_no',return_value=[]))
        st.enter_context(patch.object(tt,'bang_dong_cua',return_value={}))
        st.enter_context(patch.object(c,'_tien_da_ve_theo_hd',return_value={}))
        st.enter_context(patch.dict(mod.__dict__,{'_hd_da_gom':lambda:set(),'_tien_da_ve_theo_hd':lambda *a:{}}))
        st.enter_context(patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'))
        yield calls


@ca('B2b CN so nền có hai pháp nhân, kết quả/lỗi/truy vấn cũ giữ nguyên')
@cua_ban_that()
def cn_nen():
    from vagabond import cong_no as c
    old=types.ModuleType('cn_cu');old.__dict__.update(c.__dict__)
    for text in json.loads(Path(__file__).with_name('mau_b2b_cn.json').read_text()).values():exec(text,old.__dict__)
    for scope in ([],CU_12):
        got=[]
        for mod in (old,c):
            with _world(scope=scope,roles=['Sales Manager']),du_lieu_cn(mod) as calls:
                r=mod.ds_khach_no();assert r['tong_ca_phieu']==300;got.append((r,calls))
        assert got[0]==got[1]
        errors=[]
        for mod in (old,c):
            with _world(scope=scope):
                try:mod.ds_khach_no()
                except frappe.ValidationError as e:errors.append((type(e),str(e)))
                else:raise AssertionError('mất cửa cũ')
        assert errors[0]==errors[1]


@ca('B2b CN thêm đọc lọc mọi tổng theo công ty, chặn ghi; Tài chính và khách giữ lõi')
@cua_ban_that()
def cn_them():
    from vagabond import cong_no as c, tai_chinh as tc
    with _world(['CN'],scope=['CN']),du_lieu_cn(c,True):
        got=c.ds_khach_no();assert got['tong_ca_phieu']==100 and got['khach'][0]['hd'][0]['name']=='HD-A'
        for fn,args in [(c.tao_phieu,('KH-THU',[])),(c.kiem_sepay,('CN-THU',)),(c.huy_phieu,('CN-THU',)),(c.gui_thu_da_nhan,('CN-THU',))]:bi_chan(fn,*args)
    with _world(scope=['CN'],roles=['Sales Manager']),du_lieu_cn(c):
        bi_chan(c.ds_khach_no)
        assert tc._phai_thu()==300
        assert c.bang_khach_no(khach='KH-THU')['tong_ca_phieu']==300


@ca('B2b CN phiếu khác công ty bị từ chối, QR không được đọc, đường sau ghi giữ lõi')
@cua_ban_that()
def cn_phieu():
    from vagabond import cong_no as c
    with pdf_gia(),_world(['CN'],scope=['CN']),patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'),patch.object(frappe.db,'sql',return_value=[]):
        for fn in (c.xem_phieu,c.xem_truoc_phieu,c.xuat_phieu,c.xem_truoc_thu):bi_chan(fn,'CN-KHAC')
    doc=Row(name='CN-THU',ma_phieu='CN-THU',khach='KH-THU',ten_khach='Khách thử',tong_tien=100,da_thu=0,
        trang_thai='Cho thu',dong=[],ghi_chu='Nội dung riêng')
    with _world(['CN'],scope=['CN']),patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'),patch.object(frappe.db,'sql',return_value=[('CN-THU',)]),patch.object(frappe,'get_doc',return_value=doc),patch.object(c,'_sepay_cn',return_value={}),patch.object(c,'_da_nhan_phieu',return_value=0),patch.object(c,'_phieu_thu_cua_phieu',return_value=[]),patch.object(c,'_cac_khach_phieu',return_value=[]),patch.object(c.tai_khoan,'tk_phieu_no',side_effect=AssertionError('lộ tài khoản')),patch.object(c,'_link_the',side_effect=AssertionError('lộ link')):
        got=c.xem_phieu('CN-THU');assert got['qr']=={} and got['link_the']=='' and got['ghi_chu']=='' and got['huy_duoc']==0
        assert 'CN-THU' in c.xem_truoc_phieu('CN-THU')['html']
    with _world(scope=['CN'],roles=['Sales Manager']),patch.object(c,'_doc_xem_phieu',return_value={'name':'CN-THU'}):
        # Lõi sau ghi không có cửa ô; kiểm này chạy đúng lời gọi của kiem_sepay.
        with patch.object(frappe,'get_doc',return_value=doc),patch.object(c,'_sepay_cn',return_value={}),patch('vagabond.bo_sao_ke_thu.tu_dong',return_value={}):
            assert c.kiem_sepay('CN-THU')['name']=='CN-THU'


@ca('B2b CN UNC kiểm phiếu, khách, công ty, quan hệ tệp; tab chỉ trả cửa hẹp')
@cua_ban_that()
def cn_tep():
    from vagabond import cong_no as c, thu_tien as tt
    p=dict(pe='PE-THU',khach='KH-THU',hd=[('HD-A',100)],hd_dau='HD-A',tep_unc=['/private/files/thu.pdf'],da_xac_minh=1)
    f=Row(name='FILE-THU',attached_to_doctype='Payment Entry',attached_to_name='PE-THU',attached_to_field='vgb_thu_unc',file_url=p['tep_unc'][0],file_name='thu.pdf',get_content=lambda:b'THU')
    def read(dt,**kw):
        if dt=='File':return [f]
        assert kw['filters']=={'name':['in',['HD-A']],'company':'CT-A','customer':'KH-THU'}
        return ['HD-A']
    def phieu(**kw):
        assert kw['cong_ty']=='CT-A'
        return [dict(p)]
    with _world(['CN'],scope=['CN']),patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'),patch.object(tt,'phieu_thu_nhap',side_effect=phieu),patch.object(frappe,'get_all',side_effect=read),patch.object(frappe,'get_doc',return_value=f),patch.object(frappe.local,'response',Row(),create=True):
        got=c._tien_ve_doc(p);assert 'tai_unc?' in got['tep_unc'][0] and '/private/files/' not in str(got)
        c.tai_unc('PE-THU','HD-A','FILE-THU');assert frappe.local.response.filecontent==b'THU'
        bi_chan(c.tai_unc,'PE-KHAC','HD-A','FILE-THU')
        bi_chan(c.tai_unc,'PE-THU','HD-B','FILE-THU')
        for key,value in [('attached_to_name','PE-KHAC'),('attached_to_field','khac'),('file_url','/files/khac.pdf')]:
            with patch.dict(f,{key:value}):bi_chan(c.tai_unc,'PE-THU','HD-A','FILE-THU')
        with patch.object(frappe,'get_all',return_value=[]):bi_chan(c.tai_unc,'PE-THU','HD-A','FILE-THU')


@ca('B2b CN tab tiền về lọc trước số tổng và lý do, xuất giữ cùng tập')
@cua_ban_that()
def cn_tien_ve():
    from vagabond import cong_no as c, thu_tien as tt
    rows=[dict(pe='PE-'+suffix,hd=[('HD-'+suffix,amount)],da_xac_minh=1,tien=amount,ly_do='',ten_khach='Khách thử',khach='KH-THU',
        ngay_ve='2026-12-01',ma_gd='GD-THU',so_tep=0,tep_unc=[]) for suffix,amount in [('A',100),('B',200)]]
    def payments(**kw):
        assert kw=={'cong_ty':'CT-A'}
        return [dict(r) for r in rows]
    with _world(['CN'],scope=['CN']),du_lieu_cn(c,True),patch.object(tt,'phieu_thu_nhap',side_effect=payments):
        got=c.ds_tien_da_ve();assert got['tien']==100 and got['tong_dong']==1 and got['dong'][0]['ma_gd']==''
        assert [r['pe'] for r in c.xuat_tien_da_ve()[2]]==['PE-A']


@contextmanager
def du_lieu_cnpt():
    from vagabond import cong_no_ncc as c, du_chi
    calls=[]
    company=Row(name='CT-A',default_currency='VND')
    hd=Row(name='PI-THU',company='CT-A',supplier='NCC-THU',supplier_name='Nhà thử',
        posting_date='2026-12-01',due_date='2026-12-31',grand_total=100,base_grand_total=100,outstanding_amount=100,
        currency='VND',credit_to='331-THU',docstatus=1,is_return=0)
    def read(dt,**kw):
        calls.append((dt,kw))
        if dt=='Company':return [company]
        if dt=='Purchase Invoice':
            assert kw['filters']['company']=='CT-A'
            return [Row(hd)]
        if dt=='Supplier':return [Row(name='NCC-THU',supplier_group='Nhóm thử')]
        if dt=='Account':return [('331-THU','VND')]
        if dt=='File':return [Row(name='FILE-THU',attached_to_name='JE-THU',file_url='/private/files/unc-thu.pdf')]
        return []
    def sql(text,args,**kw):
        calls.append(('sql',text,args,kw))
        if 'sum(a.debit_in_account_currency)' in text and 'reference_name in' in text:
            return [('PI-THU','JE-THU',100,'thu@example.invalid','2026-12-01','2026-12-01',c.DAU_TRUOC_ERP+'Thử')]
        return []
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_list',side_effect=read,create=True))
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe,'get_doc',return_value=hd))
        st.enter_context(patch.object(frappe.db,'sql',side_effect=sql))
        st.enter_context(patch.object(frappe.db,'get_value',return_value=company))
        st.enter_context(patch.object(frappe,'defaults',types.SimpleNamespace(get_user_default=lambda k:'CT-A'),create=True))
        st.enter_context(patch.object(frappe.utils,'get_fullname',return_value='Người thử',create=True))
        st.enter_context(patch.object(du_chi,'gan_han_du_tinh',return_value=None))
        yield calls


@ca('B2b CNPT so nền có hoá đơn và UNC, giữ nguyên lỗi và truy vấn ngoài ảnh chụp')
def cnpt_nen():
    from vagabond import cong_no_ncc as c
    old=types.ModuleType('cnpt_cu');old.__dict__.update(c.__dict__)
    for text in json.loads(Path(__file__).with_name('mau_b2b_cnpt.json').read_text()).values():exec(text,old.__dict__)
    for scope in ([],CU_12):
        got=[]
        for mod in (old,c):
            with _world(scope=scope,roles=['Purchase User']),du_lieu_cnpt() as calls:
                r=mod.danh_sach();assert r['so_hd']==1;got.append((r,calls))
        assert got[0]==got[1]
        for args in ({},{'trang_thai':'SAI'}):
            errors=[]
            for mod in (old,c):
                with _world(scope=scope):
                    try:mod.danh_sach(**args)
                    except frappe.ValidationError as e:errors.append((type(e),str(e)))
                    else:raise AssertionError('bỏ quyền nền')
            assert errors[0]==errors[1]


@ca('B2b CNPT thêm ô chỉ đọc hoá đơn đúng công ty, UNC hẹp; lập/duyệt/bỏ vẫn từ chối')
def cnpt_them():
    from vagabond import cong_no_ncc as c
    with _world(['CNPT'],scope=['CNPT']),du_lieu_cnpt():
        got=c.danh_sach();assert got['so_hd']==1 and got['cong_ty']=='CT-A' and not got['ke_toan']
        pending=got['dong'][0]['cho_duyet'][0]
        assert 'tai_unc?' in pending['unc'][0] and not pending['tk_co'] and not pending['dien_giai']
        bi_chan(c.danh_sach,cong_ty='CT-B')
        for fn,args in [(c.lap_truoc_erp,('PI-THU',100,'2026-12-01')),(c.duyet_truoc_erp,('JE-THU',)),(c.bo_truoc_erp,('JE-THU',)),(c.luu_unc,('PI-THU','PE-THU',[]))]:bi_chan(fn,*args)
        with patch.object(frappe.db,'exists',return_value=True):
            assert c.khoan_da_tra('PI-THU')['hoa_don']=='PI-THU'
            r=c.xem_truoc_erp('PI-THU');assert r['tk_tam']=='' and r['tk_co']==''
        with patch.object(frappe.db,'exists',return_value=False):bi_chan(c.xem_truoc_erp,'PI-KHAC')
    with _world(scope=['CNPT'],roles=['Purchase User']),du_lieu_cnpt():
        bi_chan(c.danh_sach)
        assert c._ket_qua()['so_hd']==1  # Tài chính giữ lõi.


@ca('B2b CNPT tải UNC kiểm hoá đơn, bút toán, công ty, nhà cung cấp và tài khoản nguồn')
def cnpt_tep():
    from vagabond import cong_no_ncc as c
    hd=Row(name='PI-THU',company='CT-A',supplier='NCC-THU',credit_to='331-THU')
    f=Row(attached_to_doctype='Journal Entry',attached_to_name='JE-THU',file_url='/private/files/thu.pdf',file_name='thu.pdf',get_content=lambda:b'THU')
    def sql(text,args,**kw):
        assert args==('JE-THU','CT-A',c.DAU_TRUOC_ERP+'%','PI-THU','NCC-THU','331-THU')
        assert 'je.company=%s' in text and "a.reference_type='Purchase Invoice'" in text
        return [('JE-THU',)]
    with _world(['CNPT'],scope=['CNPT']),patch.object(c,'_hoa_don_doc_cnpt',return_value=hd),patch.object(frappe,'get_doc',return_value=f),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe.local,'response',Row(),create=True):
        c.tai_unc('PI-THU','FILE-THU');assert frappe.local.response.filecontent==b'THU'
        with patch.object(frappe.db,'sql',return_value=[]):bi_chan(c.tai_unc,'PI-THU','FILE-KHAC')
        with patch.dict(f,{'attached_to_doctype':'Payment Entry'}):bi_chan(c.tai_unc,'PI-THU','FILE-THU')


@ca('B2b CNPT thẻ đối chiếu: đúng công ty, tệp đúng biên bản, cửa gửi và lõi khách giữ nguyên')
def cnpt_doi_chieu():
    from vagabond import doi_chieu_ncc as d, cong_no_ncc as c
    bb=Row(cong_ty='CT-A',ncc='NCC-THU',tep='[{"ma":"FILE-THU","ten":"thu.pdf","luc":"2026-12-01"}]')
    f=Row(attached_to_doctype=d.DT,attached_to_name='BB-THU',get_content=lambda:b'THU')
    with _world(['CNPT'],scope=['CNPT']),patch.object(c,'_cong_ty_doc_cnpt',return_value=([Row(name='CT-A')],Row(name='CT-A'))),patch.object(frappe.db,'get_value',return_value=bb),patch.object(frappe,'get_doc',return_value=f),patch.object(frappe.local,'response',Row(),create=True):
        d.tai_tep('BB-THU','FILE-THU');assert frappe.local.response.filecontent==b'THU'
        with patch.dict(f,{'attached_to_name':'BB-KHAC'}):bi_chan(d.tai_tep,'BB-THU','FILE-THU')
        for fn in (d.gui,d.chep_link,d.gui_loat,d.doi_link):bi_chan(fn,cong_ty='CT-A',ncc='NCC-THU') if fn!=d.gui_loat else bi_chan(fn,cong_ty='CT-A')


@contextmanager
def du_lieu_tang():
    from vagabond import hang_tang as t
    calls=[]
    def read(dt,**kw):
        calls.append((dt,kw))
        if dt!=t.SI:return []
        rows=[Row(name='TANG-A',company='CT-A',docstatus=1,grand_total=100,creation='2026-12-01',posting_date='2026-12-01',owner='nguoi@example.invalid'),
              Row(name='TANG-B',company='CT-B',docstatus=1,grand_total=200,creation='2026-12-01',posting_date='2026-12-01',owner='nguoi@example.invalid'),
              Row(name='TANG-QL',company='CT-A',docstatus=0,grand_total=30,creation='2026-12-01',posting_date='2026-12-01',vgb_tang_ql_tt=t.QL_CHO,vgb_tang_ql='thu@example.invalid',vgb_tang_ql_nguoi_xin='nguoi@example.invalid',vgb_tang_loai='noi_bo',vgb_tang_ma_ly_do='N1',vgb_tang_ly_do='Thử món, kiểm mẻ')]
        loc=kw.get('filters',{})
        if loc.get('company'):rows=[r for r in rows if r.company==loc['company']]
        if 'vgb_tang_ql' in loc:
            assert loc['vgb_tang_ql']=='thu@example.invalid' and loc['docstatus']==0 and loc['vgb_tang_ql_nguoi_xin']==['!=','thu@example.invalid']
            rows=[r for r in rows if r.vgb_tang_ql==loc['vgb_tang_ql'] and r.vgb_tang_ql_tt==loc['vgb_tang_ql_tt'] and r.docstatus==0]
        return rows
    with patch.object(frappe,'get_all',side_effect=read),patch.object(t,'_diem_cua_don',return_value='DB-THU'),patch.object(t,'_ten_diem',return_value=[]),patch.object(t,'_thieu_tai_khoan',return_value=0),patch.object(t.ten_nguoi,'gan',return_value=None),patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'):
        yield calls


@ca('B2b SOTANG DUYETTANG so nền có dòng, lỗi và truy vấn giữ nguyên')
@cua_ban_that()
def tang_nen():
    from vagabond import hang_tang as t
    old=types.ModuleType('tang_cu');old.__dict__.update(t.__dict__)
    for text in json.loads(Path(__file__).with_name('mau_b2b_tang.json').read_text()).values():exec(text,old.__dict__)
    for scope in ([],CU_12):
        for legacy,current in [('ds_don','ds_so_tang'),('ds_don','ds_duyet_tang'),('bao_cao','bao_cao_so_tang'),('bao_cao','bao_cao_duyet_tang'),('xuat_ds','xuat_so_tang'),('xuat_ds','xuat_duyet_tang')]:
            got=[]
            for mod,fn in [(old,legacy),(t,current)]:
                with _world(scope=scope,roles=['Sales User']),du_lieu_tang() as calls,patch.dict(mod.__dict__,{'_diem_cua_don':lambda q:'DB-THU','_ten_diem':lambda:[],'_thieu_tai_khoan':lambda:0}):
                    r=getattr(mod,fn)();got.append((r,calls))
            # v1183 thêm chặng Chưa khai xong, v1185 thêm con_thieu: ba ô trên dòng, một chip và một lượt đếm ảnh (chỉ khoá đơn đã lọc phạm vi). Còn lại giữ y nền.
            moi,goi=got[1]
            for d in (moi[2] if isinstance(moi,tuple) else moi.get('dong') or []):d.pop('chua_khai',None);d.pop('chang_tang',None);d.pop('con_thieu',None)
            if 'cac_chang' in moi:moi['cac_chang']=[c for c in moi['cac_chang'] if c['k']!='chua_khai']
            if 'cac_chang' in got[0][0]:got[0][0]['cac_chang']=[c for c in got[0][0]['cac_chang'] if c['k']!='chua_khai']
            assert (got[0][0],[c for c in got[0][1] if c[0]!='File'])==(moi,[c for c in goi if c[0]!='File']),current
            errors=[]
            for mod,fn in [(old,legacy),(t,current)]:
                with _world(scope=scope):
                    try:getattr(mod,fn)()
                    except frappe.ValidationError as e:errors.append((type(e),str(e)))
                    else:raise AssertionError('Mất cửa vai cũ '+fn)
            assert errors[0]==errors[1]


@ca('B2b SOTANG DUYETTANG độc lập, chỉ đọc đúng công ty, không mở duyệt và nhắc')
@cua_ban_that()
def tang_them():
    from vagabond import hang_tang as t
    for suffix,cell,other in [('so_tang','SOTANG','ds_duyet_tang'),('duyet_tang','DUYETTANG','ds_so_tang')]:
        with _world([cell],scope=['SOTANG','DUYETTANG']),du_lieu_tang():
            rows=getattr(t,'ds_'+suffix)()['dong'];assert {r['name'] for r in rows}=={'TANG-A','TANG-QL'}
            assert not any(r['ql_duoc'] for r in rows)
            assert getattr(t,'bao_cao_'+suffix)()['tien']==100
            assert {r['name'] for r in getattr(t,'xuat_'+suffix)()[2]}=={'TANG-A','TANG-QL'}
            bi_chan(getattr(t,other))
            for fn in (t.duyet,t.tu_choi,t.ql_duyet,t.ql_tu_choi,t.nhac_nguoi_lap):bi_chan(fn,'TANG-A')


@ca('B2b thu Sổ/Duyệt vẫn mở DTQ, chỉ đơn xin mình duyệt tại quầy, không đọc lại sổ/tổng')
@cua_ban_that()
def tang_dtq():
    from vagabond import hang_tang as t
    for allow in ([],['SOTANG'],['DUYETTANG']):
        with _world(allow,scope=['SOTANG','DUYETTANG'],roles=['VGB - Quản lý cửa hàng']),du_lieu_tang():
            rows=t.ds_don()['dong'];assert [r['name'] for r in rows]==['TANG-QL']
            assert t.ds_don(chang='hoan_tat')['dong']==[]
            # Excel/báo cáo cũ vẫn giữ cửa vai Sales riêng, không mở cho quản lý mới.
            bi_chan(t.xuat_ds);bi_chan(t.bao_cao)
            with patch.object(frappe.db,'exists',return_value=False):bi_chan(t.chi_tiet,'TANG-A')
    with _world(scope=['SOTANG','DUYETTANG'],roles=['Sales User']),du_lieu_tang():
        assert [r['name'] for r in t.xuat_ds()[2]]==['TANG-QL']
        got=t.bao_cao();assert got['tien']==0 and got['cho_tien']==30
        assert t._da_tang_thang('nguoi@example.invalid',t._pham_vi_dtq())['tien']==30


@ca('B2b ảnh tặng kiểm ô, đúng đơn cùng công ty; không trả mã bảo mật hoá đơn')
@cua_ban_that()
def tang_anh():
    from vagabond import hang_tang as t
    f=Row(name='FILE-THU',file_name='thu.jpg',file_url='/private/files/thu.jpg',attached_to_doctype=t.SI,attached_to_name='TANG-A',get_content=lambda:b'THU')
    def exists(dt,loc):
        assert loc=={'name':'TANG-A','vgb_pt_thanh_toan':t.PT_TANG,'docstatus':['<',2],'company':'CT-A'}
        return True
    for suffix,cell in [('so_tang','SOTANG'),('duyet_tang','DUYETTANG')]:
        with _world([cell],scope=['SOTANG','DUYETTANG']),patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'),patch.object(frappe.db,'exists',side_effect=exists),patch.object(frappe,'get_doc',return_value=f),patch.object(frappe.local,'response',Row(),create=True):
            fn=getattr(t,'tai_anh_'+suffix);fn('TANG-A','FILE-THU');assert frappe.local.response.filecontent==b'THU'
            with patch.dict(f,{'attached_to_name':'TANG-B'}):bi_chan(fn,'TANG-A','FILE-THU')
            with patch.object(frappe.db,'exists',return_value=False):bi_chan(fn,'TANG-B','FILE-THU')
        with _world([cell],scope=['SOTANG','DUYETTANG']),du_lieu_tang(),patch.object(frappe.db,'has_column',return_value=False,create=True),patch.object(frappe.db,'exists',return_value=True),patch.object(frappe.db,'get_value',return_value=Row(name='TANG-A',custom_hddt_sobaomat='MA-THU')),patch.object(frappe,'get_all',side_effect=lambda dt,**kw:[f] if dt=='File' else []):
            d=getattr(t,'chi_tiet_'+suffix)('TANG-A');assert 'custom_hddt_sobaomat' not in d and 'tai_anh_'+suffix in d['anh'][0]['url']


@contextmanager
def du_lieu_quy():
    from vagabond import nop_quy as n, diem_ban
    import io, sys
    calls=[]
    rows=[Row(name='NQ-A',diem_ban='DB-A',nguoi_giao='thu@example.invalid',trang_thai=n.TT_NHAP,tong_thuc_nhan=100,ngay='2026-12-01'),
          Row(name='NQ-B',diem_ban='DB-B',nguoi_giao='khac@example.invalid',trang_thai=n.TT_NHAP,tong_thuc_nhan=200,ngay='2026-12-01'),
          Row(name='NQ-X',diem_ban='DB-X',nguoi_giao='thu@example.invalid',trang_thai=n.TT_NHAP,tong_thuc_nhan=400,ngay='2026-12-01')]
    def matches(row,loc):
        for key,v in loc.items():
            if key not in ('diem_ban','nguoi_giao','name'):continue
            if isinstance(v,list):
                if row.get(key) not in v[1]:return False
            elif row.get(key)!=v:return False
        return True
    def read(dt,**kw):
        calls.append((dt,kw))
        return [Row(r) for r in rows if matches(r,kw.get('filters',{}))] if dt==n.NQ else []
    def exists(dt,loc):return any(matches(r,loc) for r in rows)
    def doc(dt,name):
        calls.append(('doc',dt,name))
        r=Row(next(r for r in rows if r.name==name));r.update(ca=[],menh_gia=[],anh_minh_chung='data:image/png;base64,VEhV',chu_ky_ben_giao='data:image/png;base64,VEhV');return r
    def value(dt,key,field,**kw):
        return 'data:image/png;base64,VEhV'
    xlsx=types.ModuleType('frappe.utils.xlsxutils');xlsx.make_xlsx=lambda rows,title:io.BytesIO(json.dumps(rows,ensure_ascii=False,default=str).encode())
    pdf=types.ModuleType('frappe.utils.pdf');pdf.get_pdf=lambda html,**kw:html.encode()
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=doc))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=exists))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=value))
        st.enter_context(patch.object(frappe.local,'response',Row(),create=True))
        st.enter_context(patch.object(diem_ban,'ds',return_value=[{'ma':x,'ten':x,'ten_ngan':x} for x in ['DB-A','DB-B']]))
        st.enter_context(patch.dict(sys.modules,{'frappe.utils.xlsxutils':xlsx,'frappe.utils.pdf':pdf}))
        st.enter_context(patch('vagabond.mau_chuan.khung_trang',side_effect=lambda html,*a,**kw:html))
        yield calls


@ca('B2b BNTM NQ nền có phiếu, ảnh, PDF và Excel: kết quả/lỗi/truy vấn giữ nguyên')
@cua_ban_that()
def quy_nen():
    from vagabond import nop_quy as n
    old=types.ModuleType('quy_cu');old.__dict__.update(n.__dict__)
    for text in json.loads(Path(__file__).with_name('mau_b2b_quy.json').read_text()).values():exec(text,old.__dict__)
    for scope in ([],CU_12):
        for suffix in ('','_bntm'):
            for fn,args in [('danh_sach',{}),('chi_tiet',{'ma':'NQ-A'}),('xuat_excel',{}),('xuat_pdf',{'ma':'NQ-A'})]:
                if suffix and fn in ('danh_sach','xuat_excel'):args={'chi_toi':1}
                got=[]
                for mod,name in [(old,fn),(n,fn+suffix)]:
                    with _world(scope=scope,roles=['Sales User']),du_lieu_quy() as calls:
                        r=getattr(mod,name)(**args);got.append((r,calls))
                assert got[0]==got[1],(fn,suffix)
                errors=[]
                for mod,name in [(old,fn),(n,fn+suffix)]:
                    with _world(scope=scope):
                        try:getattr(mod,name)(**args)
                        except frappe.ValidationError as e:errors.append((type(e),str(e)))
                        else:raise AssertionError('bỏ vai cũ')
                assert errors[0]==errors[1]


@ca('B2b BNTM NQ thêm đọc đúng người/điểm bán, PDF và ảnh hẹp, không ký/lập/sửa/huỷ')
@cua_ban_that()
def quy_them():
    from vagabond import nop_quy as n
    import base64
    for suffix,cell,names,other in [('_bntm','BNTM',['NQ-A'],'danh_sach'),('','NQ',['NQ-A','NQ-B'],'danh_sach_bntm')]:
        with _world([cell],scope=['BNTM','NQ']),du_lieu_quy():
            got=getattr(n,'danh_sach'+suffix)(chi_toi=0)
            assert [r['name'] for r in got['ds']]==names and got['dem']['']==len(names)
            assert getattr(n,'xuat_excel'+suffix)(chi_toi=0)['so_dong']==len(names)
            bi_chan(getattr(n,other))
            bi_chan(getattr(n,'danh_sach'+suffix),diem='DB-X')
            # Chọn nhiều, loại trừ điểm (#1164) giao với phạm vi được xem (#1163), màn và Excel như nhau.
            for diem,con in [('DB-A',['NQ-A']),('DB-A|DB-B',names),('!DB-A',[x for x in names if x!='NQ-A']),('!DB-X',names),('!DB-A|DB-B',[])]:
                assert [r['name'] for r in getattr(n,'danh_sach'+suffix)(diem=diem)['ds']]==con,(suffix,diem)
                assert getattr(n,'xuat_excel'+suffix)(diem=diem)['so_dong']==len(con),(suffix,diem)
            bi_chan(getattr(n,'danh_sach'+suffix),diem='DB-A|DB-X')
            bi_chan(getattr(n,'chi_tiet'+suffix),'NQ-X')
            if suffix:bi_chan(n.chi_tiet_bntm,'NQ-B')
            d=getattr(n,'chi_tiet'+suffix)('NQ-A');assert 'tai_anh_' in d['anh_minh_chung'] and 'data:' not in d['chu_ky_ben_giao']
            assert not d['duoc_ky_nhan'] and not d['duoc_sua_huy']
            body=base64.b64decode(getattr(n,'xuat_pdf'+suffix)('NQ-A')['b64']).decode()
            assert 'data:image/png;base64,VEhV' in body and '/api/method/' not in body
            fn=n.tai_anh_bntm if suffix else n.tai_anh_nq
            fn('NQ-A');assert frappe.local.response.filecontent==b'THU'
            bi_chan(fn,'NQ-X');bi_chan(fn,'NQ-A','truong_khac')
            for fn,args in [(n.tao,([],[])),(n.tao_theo_ngay,('DB-A',[])),(n.ky_giao,('NQ-A','anh')),
                    (n.ky_nhan,('NQ-A','anh')),(n.huy,('NQ-A','Thử')),(n.sua,('NQ-A','Thử')),(n.xem_de_sua,('NQ-A',))]:bi_chan(fn,*args)


@ca('B2b BNTM người có vai cũ không đổi tham số để đọc phiếu người khác khi NQ bị thu')
@cua_ban_that()
def quy_khong_doi_cua():
    from vagabond import nop_quy as n
    with _world(['BNTM'],scope=['BNTM','NQ'],roles=['Sales User']),du_lieu_quy():
        assert [r['name'] for r in n.danh_sach_bntm(chi_toi=0)['ds']]==['NQ-A']
        bi_chan(n.chi_tiet_bntm,'NQ-B');bi_chan(n.xuat_pdf_bntm,'NQ-B')
        # Bộ chọn màn lập giữ cửa cũ, không đi qua NQ/BNTM.
        assert len(n.doanh_thu_diem()['diem'])==2
    with _world(scope=['BNTM','NQ'],roles=['System Manager']),du_lieu_quy():
        assert n.xem_de_sua('NQ-A')['ma']=='NQ-A'


@ca('B2b ảnh biên nhận dạng File phải gắn đúng phiếu, không sửa File cũ')
@cua_ban_that()
def quy_file():
    from vagabond import nop_quy as n
    f=Row(file_name='thu.png',file_url='/private/files/thu.png',attached_to_doctype=n.NQ,attached_to_name='NQ-A',get_content=lambda:b'THU')
    def value(dt,key,field,**kw):return f.file_url if dt==n.NQ else 'FILE-THU'
    with _world(['NQ'],scope=['BNTM','NQ']),du_lieu_quy(),patch.object(frappe.db,'get_value',side_effect=value),patch.object(frappe,'get_doc',return_value=f):
        n.tai_anh_nq('NQ-A');assert frappe.local.response.filecontent==b'THU'
        with patch.dict(f,{'attached_to_name':'NQ-B'}):bi_chan(n.tai_anh_nq,'NQ-A')


@ca('B2b sáu ô dùng cửa thật: chưa bật/bản 12 ô chỉ đọc một dấu, không tải ảnh chụp')
@cua_ban_that()
def dau_sau_o():
    from vagabond import quyen_hieu_luc as hl, cong_no as c, cong_no_ncc as cnpt, hang_tang as t, nop_quy as n
    for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},
            {'da_tung_bat':True,'the_he':1,'ban':'BAN-THU','pham_vi':sorted(CU_12)}):
        calls=[]
        def sql(*a,**kw):calls.append(a);return [(json.dumps(state),)]
        with ExitStack() as st:
            st.enter_context(patch.object(frappe.local,'_vgb_b3a_dau',None,create=True))
            st.enter_context(patch.object(frappe.db,'sql',side_effect=sql))
            st.enter_context(patch.object(frappe,'get_roles',return_value=['Accounts User']))
            st.enter_context(patch.object(hl,'doc_ban',side_effect=AssertionError('đọc ảnh chụp ngoài đợt')))
            # Chỉ thay lõi dữ liệu để tách riêng SQL dấu. Ca nền ở trên so toàn bộ truy vấn nghiệp vụ.
            st.enter_context(patch.object(c,'bang_khach_no',return_value={}))
            st.enter_context(patch.object(cnpt,'_ket_qua',return_value={'dong':[],'so_hd':0}))
            st.enter_context(patch.object(t,'_doc_ds_don',return_value={}))
            st.enter_context(patch.object(n,'_doc_danh_sach',return_value={}))
            for fn in (c.ds_khach_no,cnpt.danh_sach,t.ds_so_tang,t.ds_duyet_tang,n.danh_sach_bntm,n.danh_sach)*2:
                fn();assert len(calls)==1,fn.__name__


@ca('B2b sáu ô: màn thật gọi cửa đúng ô, không vẽ thao tác cho người chỉ đọc')
def hanh_vi():
    import subprocess
    subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_cn_tang_quy.cjs'],check=True)


@ca('B2b CN tổng SePay và tiền chờ của người thêm ô không lấy pháp nhân khác')
@cua_ban_that()
def cn_tong_cong_ty():
    from vagabond import cong_no as c, thu_tien as tt
    calls=[]
    def sql(text,args,**kw):
        calls.append((text,args))
        assert 'bank_account in (select name from `tabBank Account` where company=%s)' in text and args[-1]=='CT-A'
        return [Row(name='GD-A',description='DNTT-26-12-00001',reference_number='THU',deposit=100,withdrawal=0)]
    with _world(['CN'],scope=['CN']),patch.object(frappe.db,'sql',side_effect=sql):
        got=c._sepay_cn('DNTT-26-12-00001','CT-A');assert got.get('nhan')==100 and len(calls)==1
    def payments(**kw):
        assert kw=={'cac_si':['HD-A'],'cong_ty':'CT-A'}
        return []
    with patch.object(tt,'phieu_thu_nhap',side_effect=payments) as read:
        assert c._tien_da_ve_theo_hd(['HD-A'],'CT-A')=={};read.assert_called_once()


@ca('B2b CNPT Đối chiếu dùng số sổ thật theo công ty/kỳ, không mở hồ sơ ngoài danh sách')
def cnpt_so_doi_chieu():
    from vagabond import doi_chieu_ncc as d, cong_no_ncc as c
    co=Row(name='CT-A',default_currency='VND')
    supplier=Row(name='NCC-THU',supplier_name='Nhà cung cấp thử',supplier_group='Nhóm thử')
    def value(dt,key,fields,**kw):
        if dt=='Company':return co
        if dt=='Supplier':return supplier
        return None
    def sql(text,args,**kw):
        assert args['cty']=='CT-A' and 'g.company=%(cty)s' in text
        if args['ncc']=='NCC-KHAC':return []
        if 'group by 1, 2' in text:return [('NCC-THU','VND',100)]
        return []
    with _world(['CNPT'],scope=['CNPT']),patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'),patch.object(frappe.db,'get_value',side_effect=value),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe.db,'exists',return_value=False),patch.object(frappe,'get_all',side_effect=lambda dt,**kw:[supplier] if dt=='Supplier' else []),patch.object(d,'_email_mac_dinh',return_value=''),patch.object(d,'_so_cho_duyet',side_effect=AssertionError('đọc người nhận mã')):
        r=d.danh_sach(ky='2026');assert r['tong']=={'VND':100} and r['so']==1 and r['cho_duyet']==0
        r=d.chi_tiet(ky='2026',ncc='NCC-THU');assert r['tong']['VND']['cuoi']==100 and r['xn']=={} and r['xm']=={}
        bi_chan(d.chi_tiet,ky='2026',ncc='NCC-KHAC')
        bi_chan(d.tai_bien_ban,ky='2026',ncc='NCC-KHAC')
        bi_chan(d.danh_sach,cong_ty='CT-B',ky='2026')
        bi_chan(c.danh_sach,cong_ty='CT-B')


@ca('B2b CN so nền phiếu có tiền về: danh sách và chi tiết giữ kết quả/truy vấn/vai cũ')
@cua_ban_that()
def cn_nen_phieu():
    from vagabond import cong_no as c
    old=types.ModuleType('cn_cu');old.__dict__.update(c.__dict__)
    for text in json.loads(Path(__file__).with_name('mau_b2b_cn.json').read_text()).values():exec(text,old.__dict__)
    for scope in ([],CU_12):
        for fn,args in [('ds_phieu',()),('xem_phieu',('CN-THU',))]:
            results=[]
            for mod in (old,c):
                calls=[]
                def doc():return Row(name='CN-THU',ma_phieu='DNTT-26-12-00001',khach='KH-THU',ten_khach='Khách thử',
                    tong_tien=100,da_thu=20,trang_thai='Thu thieu',dong=[],ghi_chu='Thử',ma_gd='GD-THU')
                def read(dt,**kw):
                    calls.append((dt,kw));return [doc()] if dt=='Vagabond Cong No' else []
                with _world(scope=scope,roles=['Sales Manager']),patch.object(frappe,'get_all',side_effect=read),patch.object(frappe,'get_doc',side_effect=lambda *a:(calls.append(('doc',a)) or doc())),patch.object(frappe.db,'count',return_value=0,create=True),patch.object(c.tai_khoan,'tk_phieu_no',return_value={'so_tk':'TK-GIA'}),patch.object(c,'_link_the',return_value=''),patch.object(c,'_sepay_cn',return_value={'nhan':30}),patch.object(c,'_phieu_thu_cua_phieu',return_value=[]),patch.object(c,'_gd_chua_ghi',return_value={}),patch.object(c,'_sepay_theo_ma_cn',return_value=({},[])),patch.dict(mod.__dict__,{'_sepay_cn':lambda *a:{'nhan':30},'_phieu_thu_cua_phieu':lambda *a:[],'_gd_chua_ghi':lambda *a:{},'_sepay_theo_ma_cn':lambda *a:({},[]),'_link_the':lambda *a:''}):
                    got=getattr(mod,fn)(*args);assert got;results.append((got,calls))
            assert results[0]==results[1],fn
