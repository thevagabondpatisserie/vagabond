"""Quyền đọc nhà cung cấp và công nợ: dữ liệu giả, không gọi mạng."""
import ast
import json
import io
import types
import sys
from contextlib import ExitStack, contextmanager
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import ncc
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12


if "frappe.rate_limiter" not in sys.modules:
    limiter = types.ModuleType("frappe.rate_limiter")
    limiter.rate_limit = lambda **kw: (lambda fn: fn)
    sys.modules["frappe.rate_limiter"] = limiter


class Row(dict):
    __getattr__ = dict.get


def bi_chan(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except (frappe.ValidationError, PermissionError):
        return
    raise AssertionError('Không chặn ' + fn.__name__)


@contextmanager
def du_lieu_ncc(mod=ncc, chi_doc=False):
    calls=[]
    supplier=Row(name='NCC-THU', supplier_name='Nhà cung cấp thử',supplier_group='Nhóm thử',
        disabled=0, email_id='thu@example.invalid',mobile_no='',tax_id='',custom_ma_ncc='',custom_ma_ipos='',
        custom_dien_thoai_ipos='',kenh_dat_hang_mac_dinh='',khong_chiu_thue_gtgt=0)
    def get_all(dt, **kw):
        calls.append((dt,kw))
        if dt=='Supplier': return [supplier]
        if dt=='Purchase Invoice':
            assert kw['filters']==dict(docstatus=1, **({'company':'Công ty thử'} if chi_doc else {}))
            return [Row(supplier=supplier.name,outstanding_amount=100,posting_date='2026-12-01')]
        if dt=='Item':return [Row(name='NL-THU',item_name='Nguyên liệu thử',stock_uom='Gram')]
        return []
    def sql(text,args,**kw):
        calls.append(('sql',text,args,kw))
        if chi_doc:assert 'company = %s' in text and args[-1]=='Công ty thử'
        return [Row(item_code='NL-THU',item_name='Nguyên liệu thử',rate=10,posting_date='2026-12-01',hoa_don='HD-THU',supplier=supplier.name)]
    xlsx=types.ModuleType('frappe.utils.xlsxutils')
    xlsx.make_xlsx=lambda rows,title: io.BytesIO(json.dumps([rows,title],ensure_ascii=False,default=str).encode())
    with ExitStack() as st:
        st.enter_context(patch.dict(sys.modules,{'frappe.utils.xlsxutils':xlsx}))
        st.enter_context(patch.object(frappe,'get_all',side_effect=get_all))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=lambda *a:(calls.append(('doc',a)) or supplier)))
        st.enter_context(patch.object(frappe.db,'sql',side_effect=sql))
        st.enter_context(patch.dict(mod.__dict__,{'_bo_to_chenh':lambda:'','_cong_ty_doc':lambda:'Công ty thử',
            '_tai_khoan':lambda ma: (_ for _ in ()).throw(AssertionError('đọc tài khoản')) if chi_doc else {'so_tk':'TK-GIA-THU'}}))
        yield calls


@ca('B2b NCC so nền có dòng: chưa áp dụng và ngoài ảnh chụp giữ kết quả, lỗi, truy vấn')
def ncc_so_nen():
    old=types.ModuleType('nen_ncc');old.__dict__.update(ncc.__dict__)
    for body in json.loads(Path(__file__).with_name('mau_b2b_ncc.json').read_text()).values():exec(body,old.__dict__)
    for scope in ([],CU_12):
        for fn,args in [('danh_sach',{}),('chi_tiet',{'ncc':'NCC-THU'}),('mon_chua_gan',{}),('xuat_excel',{})]:
            results=[]
            for obj in (old,ncc):
                with _world(scope=scope,roles=['Accounts User']),du_lieu_ncc(obj) as calls:
                    got=getattr(obj,fn)(**args)
                    assert got.get('rows') or got.get('tung_mua') or got.get('b64')
                    results.append((got,calls))
            assert results[0]==results[1],fn
            errors=[]
            for obj in (old,ncc):
                with _world(scope=scope),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước quyền')):
                    try:getattr(obj,fn)(**args)
                    except frappe.ValidationError as e:errors.append((type(e),str(e)))
                    else:raise AssertionError('bỏ vai cũ')
            assert errors[0]==errors[1]


@ca('B2b NCC thêm đọc: đúng công ty, không đọc tài khoản và không gán hay đổi tài khoản')
def ncc_them():
    with _world(['NCC'],scope=['NCC']),du_lieu_ncc(chi_doc=True):
        assert ncc.danh_sach()['quyen']==0
        assert ncc.xuat_excel()['b64']
        detail=ncc.chi_tiet('NCC-THU')
        assert detail['tung_mua'] and detail['tai_khoan']=={} and detail['chi_doc']==1
        assert ncc.mon_chua_gan()['chi_doc']==1
        for fn,args in [(ncc.gan,('NL-THU','NCC-THU')),(ncc.gan_hang_loat,([],)),
                (ncc.bo_gan,('NL-THU','NCC-THU')),(ncc.luu_tai_khoan,('NCC-THU',))]:bi_chan(fn,*args)


@ca('B2b NCC bị thu trước mọi truy vấn; Desk và lõi chọn tài khoản vẫn theo quyền cũ')
def ncc_thu():
    with _world(scope=['NCC'],roles=['Accounts User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc sau thu')),patch.object(frappe,'get_doc',side_effect=AssertionError('đọc sau thu')):
        for fn,args in [(ncc.danh_sach,()),(ncc.chi_tiet,('NCC-THU',)),(ncc.mon_chua_gan,()),(ncc.xuat_excel,())]:bi_chan(fn,*args)
        with patch.object(frappe.db,'exists',return_value=True),patch.object(frappe,'has_permission',return_value=True,create=True),patch.object(ncc,'_tai_khoan',return_value={'so_tk':'TK-GIA-THU'}):
            assert ncc.tai_khoan('NCC-THU')['so_tk']=='TK-GIA-THU'
        with patch.object(frappe.db,'exists',return_value=True),patch.object(frappe,'has_permission',return_value=False,create=True):bi_chan(ncc.tai_khoan,'NCC-THU')


@ca('B2b NCC GHDSI SODU màn thật chỉ đọc/bị thu, HTML nền không đổi')
def man_ncc():
    import subprocess
    subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_ncc_no.cjs'],check=True)


@contextmanager
def du_lieu_ghd():
    from vagabond import gia_si as g
    calls=[]
    def read(dt,**kw):
        calls.append((dt,kw))
        if dt!=g.DT_HD:return []
        return [Row(name='HD-THU',khach='KH-THU',ten_khach='Quán thử',mon='MON-THU',ten_mon='Món thử',
            gia=100,gia_san=120,so_hd='HD-THU',tep='/private/files/hop-dong-thu.pdf',
            tu_ngay='2026-12-01',den_ngay='',luc_gui='2026-12-01',luc_duyet='',nguoi_gui='',trang_thai=g.TT_CHO,ly_do='')]
    with patch.object(frappe,'get_all',side_effect=read):yield calls


@ca('B2b GHDSI so nền có tệp: kết quả, lỗi và truy vấn giữ nguyên ngoài ảnh chụp')
def ghd_so_nen():
    from vagabond import gia_si as g
    old=types.ModuleType('nen_ghd');old.__dict__.update(g.__dict__)
    exec(json.loads(Path(__file__).with_name('mau_b2b_ghd.json').read_text())['ds_hd'],old.__dict__)
    for scope in ([],CU_12):
        results=[]
        for obj in (old,g):
            with _world(scope=scope,roles=['Accounts User']),du_lieu_ghd() as calls:
                got=obj.ds_hd();assert got['rows'];results.append((got,calls))
        assert results[0]==results[1]
        errors=[]
        for obj in (old,g):
            with _world(scope=scope),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước quyền')):
                try:obj.ds_hd()
                except frappe.ValidationError as e:errors.append((type(e),str(e)))
                else:raise AssertionError('bỏ vai cũ')
        assert errors[0]==errors[1]


@ca('B2b GHDSI thêm ô chỉ đọc, tệp qua mã hợp đồng, không duyệt/gửi/trả lại')
def ghd_them():
    from vagabond import gia_si as g
    with _world(['GHDSI'],scope=['GHDSI']),du_lieu_ghd():
        got=g.ds_hd();assert got['duyet']==0
        assert got['rows'][0]['tep']=='/api/method/vagabond.gia_si.tai_tep_hd?name=HD-THU'
        for fn,args in [(g.duyet_hd,('HD-THU',)),(g.tra_lai_hd,('HD-THU',)),(g.gui_gia_hd,('KH-THU','MON-THU',100))]:bi_chan(fn,*args)
    with _world(scope=['GHDSI'],roles=['Accounts User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc sau thu')),patch.object(frappe.db,'get_value',side_effect=AssertionError('đọc tệp sau thu')):
        bi_chan(g.ds_hd);bi_chan(g.tai_tep_hd,'HD-THU')
    with _world(scope=['GHDSI']),patch.object(frappe,'get_all',return_value=[Row(name='HD-THU')]):
        assert g.hd_cua_khach('KH-THU')[0].name=='HD-THU'


@ca('B2b GHDSI tệp phải thuộc đúng hợp đồng, không nhận URL hay File của hợp đồng khác')
def ghd_tep():
    from vagabond import gia_si as g
    url='/private/files/thu.pdf'
    f=Row(attached_to_doctype=g.DT_HD,attached_to_name='HD-THU',file_url=url,file_name='thu.pdf',get_content=lambda:b'THU')
    def read(dt,key,field):
        if dt==g.DT_HD:return url
        assert key==dict(file_url=url,attached_to_doctype=g.DT_HD,attached_to_name='HD-THU')
        return 'FILE-THU'
    with _world(['GHDSI'],scope=['GHDSI']),patch.object(frappe.db,'get_value',side_effect=read),patch.object(frappe,'get_doc',return_value=f),patch.object(frappe.local,'response',types.SimpleNamespace(),create=True):
        g.tai_tep_hd('HD-THU');assert frappe.local.response.filecontent==b'THU'
        for field,value in [('attached_to_name','HD-KHAC'),('attached_to_doctype','Customer'),('file_url','/private/files/khac.pdf')]:
            with patch.dict(f,{field:value}):bi_chan(g.tai_tep_hd,'HD-THU')
        with patch.object(frappe.db,'get_value',return_value=None):bi_chan(g.tai_tep_hd,'HD-THU')


@contextmanager
def cua_ban_that():
    # Nạp nguyên cổng vai từ nguồn, không kéo mô đun đồng bộ mạng vào ca khung.
    src=Path('vagabond/ban_hang.py').read_text()
    wanted={'QUYEN_BAN_HANG','QUYEN_BAN_HANG_THAT','QUYEN_BAN_VA_KE_TOAN','_kiem_quyen_ban','_kiem_quyen'}
    mod=types.ModuleType('vagabond.ban_hang');mod.frappe=frappe
    for n in ast.parse(src).body:
        if isinstance(n,ast.Assign) and any(isinstance(v,ast.Name) and v.id in wanted for v in n.targets) or isinstance(n,ast.FunctionDef) and n.name in wanted:
            exec(ast.get_source_segment(src,n),mod.__dict__)
    with patch.dict(sys.modules,{'vagabond.ban_hang':mod}):yield


@contextmanager
def du_lieu_sodu(mod=None, chi_doc=False):
    from vagabond import tra_truoc_khach as t, hoan_coc as h
    mod=mod or t
    calls=[]
    def nap(*a,**kw):
        calls.append(('nap',a,kw))
        return [dict(name='NAP-THU',khach='KH-THU',party_name='Khách thử',loai=t.PE,docstatus=0,
            posting_date='2026-12-01',tong=100,con=100)]
    def read(dt,**kw):
        calls.append((dt,kw))
        if dt==h.DT:
            assert kw['filters'].get('cong_ty')=='Công ty thử'
            if chi_doc:assert not set(kw['fields']) & {'so_tk','ngan_hang','ten_tk','vgb_bo_sao_ke','gd_ra'}
            if kw['filters'].get('name') not in (None,'HC-THU') or kw['filters'].get('khach')!='KH-THU':return []
            return [Row(name='HC-THU',khach='KH-THU',ten_khach='Khách thử',so_tien=10,ly_do='tra_du',
                trang_thai=h.TT_CHO,creation='2026-12-01',ngay_ghi_so='',**({} if chi_doc else {'so_tk':'TK-GIA-THU'}))]
        return []
    with ExitStack() as st:
        st.enter_context(patch.dict(mod.__dict__,{'cac_phieu_nap':nap,'_dong_giu_cho':lambda *a:[],
            '_hoan':lambda *a:({},{}),'_cong_ty':lambda:'Công ty thử'}))
        st.enter_context(patch.object(t,'_cong_ty',return_value='Công ty thử'))
        st.enter_context(patch.object(h,'_toi_da',return_value=(90,100,{})))
        st.enter_context(patch.object(h,'_hop_dong_du',return_value=None))
        st.enter_context(patch.object(frappe.db,'exists',return_value=True))
        st.enter_context(patch.object(frappe.db,'get_value',return_value='Khách thử'))
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        yield calls


@ca('B2b SODU so nền có phiếu nạp và hoàn: kết quả, lỗi, truy vấn giữ nguyên')
@cua_ban_that()
def sodu_so_nen():
    from vagabond import tra_truoc_khach as t
    old=types.ModuleType('nen_sodu');old.__dict__.update(t.__dict__)
    for body in json.loads(Path(__file__).with_name('mau_b2b_sodu.json').read_text()).values():exec(body,old.__dict__)
    for scope in ([],CU_12):
        for fn,args in [('ds',()),('so_khach',('KH-THU',))]:
            results=[]
            for obj in (old,t):
                with _world(scope=scope,roles=['Sales User']),du_lieu_sodu(obj) as calls:
                    got=getattr(obj,fn)(*args);assert got.get('khach');results.append((got,calls))
            assert results[0]==results[1],fn
            errors=[]
            for obj in (old,t):
                with _world(scope=scope),patch.object(frappe.db,'exists',side_effect=AssertionError('đọc trước quyền')):
                    try:getattr(obj,fn)(*args)
                    except frappe.ValidationError as e:errors.append((type(e),str(e)))
                    else:raise AssertionError('bỏ vai cũ')
            assert errors[0]==errors[1]


@ca('B2b SODU thêm đọc không lộ số tài khoản hoàn, đúng khách/công ty; mọi ghi giữ cửa cũ')
@cua_ban_that()
def sodu_them():
    from vagabond import tra_truoc_khach as t, hoan_coc as h
    with _world(['SODU'],scope=['SODU']),du_lieu_sodu(chi_doc=True):
        assert t.ds()['chi_doc']==1
        got=t.so_khach('KH-THU');assert got['dong'] and got['chi_doc']==1
        assert not got['hoan'][0]['so_tk'] and got['hoan_duoc']==0
        got=t.xem_hoan_coc('KH-THU','HC-THU');assert got['name']=='HC-THU' and not got['so_tk'] and got['sao_ke']==[]
        bi_chan(t.xem_hoan_coc,'KH-KHAC','HC-THU');bi_chan(t.xem_hoan_coc,'KH-THU','HC-KHAC')
        for fn,args in [(t.ap_dung,('HD-THU','KH-THU')),(t.ghi_so_phieu_nap,(t.PE,'NAP-THU')),
                (t.luu_tk_gd,()),(h.huy,('HC-THU',)),(h.ghi_so,('HC-THU',)),
                (h.noi_sao_ke,('HC-THU','GD-THU')),(h.luu_tk_gd,()),(h.do_tien_ra,('HC-THU',)),
                (t.tao_phieu_nap,('KH-THU',100,'gd_thu_ho'))]:bi_chan(fn,*args)


@ca('B2b SODU bị thu không đọc; tài chính, ô số dư của bán hàng và hoàn cọc giữ cửa cũ')
@cua_ban_that()
def sodu_thu():
    from vagabond import tra_truoc_khach as t, tai_chinh as tc, hoan_coc as h
    with _world(scope=['SODU'],roles=['Sales User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc sau thu')),patch.object(t,'cac_phieu_nap',side_effect=AssertionError('đọc sau thu')):
        bi_chan(t.ds);bi_chan(t.so_khach,'KH-THU');bi_chan(t.xem_hoan_coc,'KH-THU','HC-THU')
    with _world(scope=['SODU'],roles=['Sales User']),du_lieu_sodu():
        assert tc._tra_truoc()==(0.0,0)  # Phiếu nạp còn nháp.
        with patch.object(t,'so_du_khach',return_value={'kha_dung':100}):assert t.so_du('KH-THU')['kha_dung']==100
        with patch.object(h,'chi_tiet',return_value={'cu':1}) as old:
            with _world(scope=CU_12,roles=['Sales User']):assert t.xem_hoan_coc('KH-THU','HC-THU')=={'cu':1}
            old.assert_called_once_with('HC-THU')


def thu_tach_cua(mod, fn, cell, old_guard, core):
    """Biên dịch thân thật thành lõi và cửa cố định, chỉ trong bộ nhớ ca thử."""
    from vagabond import quyen_vao as q
    src=Path(mod.__file__).read_text()
    node=next(n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name==fn)
    body=ast.get_source_segment(src,node).replace('def '+fn+'(', 'def '+core+'(',1)
    body=body.replace(old_guard,'',1)
    trial=dict(mod.__dict__,kiem_doc_o=q.kiem_doc_o)
    exec(body,trial)
    exec('def '+fn+'(*args, **kwargs):\n    kiem_doc_o('+repr(cell)+', _kiem_quyen_cong_no)\n    return '+core+'(*args, **kwargs)\n',trial)
    return trial


@ca('B2b thử CN thật: gác ô và tách lõi đọc được nhưng tổng còn gộp hai công ty, chưa công bố')
@cua_ban_that()
def cn_thu_pham_vi():
    from vagabond import cong_no as c, thu_tien as tt, quyen_vao as q
    trial=thu_tach_cua(c,'ds_khach_no','CN','\t_kiem_quyen_cong_no()\n','_doc_khach_no')
    def read(dt,**kw):
        if dt!='Sales Invoice':return []
        rows=[Row(name='HD-A',customer='KH-THU',customer_name='Khách thử',posting_date='2026-12-01',
            grand_total=100,outstanding_amount=100,vgb_pt_thanh_toan='Công nợ',company='Công ty A'),
            Row(name='HD-B',customer='KH-THU',customer_name='Khách thử',posting_date='2026-12-01',
            grand_total=200,outstanding_amount=200,vgb_pt_thanh_toan='Công nợ',company='Công ty B')]
        loc=kw.get('filters',{})
        return [r for r in rows if not loc.get('company') or r.company==loc['company']]
    with _world(['CN'],scope=['CN']),patch.object(frappe,'get_all',side_effect=read),patch.object(frappe.db,'sql',return_value=[]),patch.object(tt,'bang_dong_cua',return_value={}),patch.object(tt,'si_co_dong_cong_no',return_value=[]),patch.object(tt,'phieu_thu_nhap',return_value=[]):
        got=trial['ds_khach_no']()
        assert got['tong']==300 and [d['name'] for d in got['khach'][0]['hd']]==['HD-A','HD-B']
        # Chỉ có ô đọc thì cửa thử đã mở, nhưng lõi còn mất ranh giới pháp nhân.
        # Bộ trường TRUONG_NO cũng không trả company để lọc an toàn sau cộng.
        assert 'company' not in c.TRUONG_NO
        bi_chan(c.tao_phieu,khach='KH-THU',hoa_don=['HD-A'])
    with _world(scope=['CN'],roles=['Sales Manager']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc khi thu')):
        bi_chan(trial['ds_khach_no'])
    assert 'CN' not in q.O_THU_DUOC


@ca('B2b thử CN tab tiền về thật: cửa mở nhưng còn trả URL UNC gốc, chưa an toàn cho người thêm ô')
@cua_ban_that()
def cn_thu_tep():
    from vagabond import cong_no as c, thu_tien as tt
    trial=thu_tach_cua(c,'ds_tien_da_ve','CN','\t_kiem_quyen_cong_no()\n','_doc_tien_da_ve')
    receipt=dict(pe='PE-THU',hd=[('HD-THU',100)],da_xac_minh=1,tien=100,ly_do='',ten_khach='Khách thử',
        ngay_ve='2026-12-01',ma_gd='GD-THU',so_tep=1,tep_unc=['/private/files/unc-thu.pdf'])
    with _world(['CN'],scope=['CN']),patch.object(tt,'phieu_thu_nhap',return_value=[receipt]),patch.object(tt,'si_co_dong_cong_no',return_value=[]),patch.object(frappe,'get_all',return_value=[Row(name='HD-THU',customer_name='Khách thử',vgb_pt_thanh_toan='Công nợ',posting_date='2026-12-01')]):
        got=trial['ds_tien_da_ve']()
        assert got['dong'][0]['tep_unc']==['/private/files/unc-thu.pdf']
        assert got['ke_toan']==0


@ca('B2b thử CNPT thật: lõi theo công ty đọc được nhưng danh sách còn URL UNC gốc, chưa công bố')
def cnpt_thu_cua():
    from vagabond import cong_no_ncc as c, quyen_vao as q, du_chi
    src=Path(c.__file__).read_text()
    trial=dict(c.__dict__,kiem_doc_o=q.kiem_doc_o,_kiem_cu=c.chon_cong_ty)
    # Thử tách quyền mua khỏi bộ chọn công ty và đọc theo công ty cố định.
    # Dùng get_all chỉ bên trong lõi thử, không nới get_list của sản phẩm.
    for name in ('_doc','_ket_qua','danh_sach'):
        node=next(n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name==name)
        body=ast.get_source_segment(src,node)
        if name=='_doc':body=body.replace('frappe.get_list(', 'frappe.get_all(')
        if name=='danh_sach':body=body.replace('def danh_sach(', 'def _doc_ds(')
        exec(body,trial)
    def company(cong_ty=None):
        if cong_ty not in (None,'Công ty A'):frappe.throw('Khác công ty.',frappe.PermissionError)
        co=Row(name='Công ty A',default_currency='VND');return [co],co
    trial['chon_cong_ty']=company
    trial['_nhan_tk']=lambda tk:tk
    exec('def danh_sach(**loc):\n    kiem_doc_o("CNPT", lambda: _kiem_cu())\n    return _doc_ds(**loc)\n',trial)
    def read(dt,**kw):
        if dt=='Purchase Invoice':
            assert kw['filters']['company']=='Công ty A'
            return [Row(name='PI-THU',company='Công ty A',supplier='NCC-THU',supplier_name='Nhà thử',
                posting_date='2026-12-01',due_date='2026-12-31',grand_total=100,outstanding_amount=100,
                currency='VND',credit_to='331-THU')]
        if dt=='Supplier':return [Row(name='NCC-THU',supplier_group='Nhóm thử')]
        if dt=='Account':return [('331-THU','VND')]
        if dt=='File':return [Row(attached_to_name='JE-THU',file_url='/private/files/unc-thu.pdf')]
        return []
    def sql(text,args,**kw):
        if 'sum(a.debit_in_account_currency)' in text:
            return [('PI-THU','JE-THU',100,'thu@example.invalid','2026-12-01','2026-12-01',c.DAU_TRUOC_ERP+'Thử')]
        return []
    with _world(['CNPT'],scope=['CNPT']),patch.object(frappe,'get_all',side_effect=read),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe.utils,'get_fullname',return_value='Người thử',create=True),patch.object(du_chi,'gan_han_du_tinh',return_value=None):
        got=trial['danh_sach']()
        assert got['cong_ty']=='Công ty A' and got['so_hd']==1 and not got['ke_toan']
        # Đã tách công ty và cờ ghi, nhưng URL chưa kiểm lại phiếu ở lúc tải.
        assert got['dong'][0]['cho_duyet'][0]['unc']==['/private/files/unc-thu.pdf']
        bi_chan(trial['danh_sach'],cong_ty='Công ty B')
        bi_chan(c.lap_truoc_erp,'PI-THU',100,'2026-12-01')
        bi_chan(c.duyet_truoc_erp,'JE-THU')
    with _world(scope=['CNPT']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc khi bị thu')):
        bi_chan(trial['danh_sach'])
    assert 'CNPT' not in q.O_THU_DUOC


@ca('B2b ba ô mới dùng cửa thật: chưa bật hoặc bản cũ chỉ thêm một SQL dấu mỗi yêu cầu')
@cua_ban_that()
def dau_ba_o():
    from vagabond import gia_si as g, tra_truoc_khach as t, quyen_hieu_luc as hl
    for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},
            {'da_tung_bat':True,'the_he':1,'ban':'BAN-THU','pham_vi':sorted(CU_12)}):
        calls=[]
        def sql(*a,**kw):calls.append(a);return [(json.dumps(state),)]
        with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_roles',return_value=['Accounts User']),patch.object(frappe,'get_all',return_value=[]),patch.object(hl,'doc_ban',side_effect=AssertionError('ảnh chụp ngoài phạm vi')),patch.object(t,'cac_phieu_nap',return_value=[]),patch.object(t,'_dong_giu_cho',return_value=[]),patch.object(t,'_hoan',return_value=({},{})):
            for fn in (ncc.danh_sach,g.ds_hd,t.ds,ncc.danh_sach,g.ds_hd,t.ds):
                fn();assert len(calls)==1


@ca('B2b SODU không đọc hoá đơn phân bổ khác công ty hay khách dù tham chiếu cùng phiếu nạp')
@cua_ban_that()
def sodu_hoa_don():
    from vagabond import tra_truoc_khach as t
    seen=[]
    def value(dt,key,fields,**kw):
        if dt=='Sales Invoice':
            seen.append(key)
            assert key==dict(name='HD-KHAC',company='Công ty thử',customer='KH-THU',docstatus=1)
            return None
        return 'Khách thử'
    with _world(['SODU'],scope=['SODU']),du_lieu_sodu(chi_doc=True),patch.object(t,'cac_phieu_nap',return_value=[dict(name='NAP-THU',khach='KH-THU',loai=t.PE,docstatus=1,tong=100,con=100)]),patch.object(frappe,'get_all',side_effect=lambda dt,**kw:[Row(parent='HD-KHAC',allocated_amount=100)] if dt=='Sales Invoice Advance' else []),patch.object(frappe.db,'get_value',side_effect=value):
        got=t.so_khach('KH-THU')
        assert seen and all(r['chung_tu']!='HD-KHAC' for r in got['dong'])
