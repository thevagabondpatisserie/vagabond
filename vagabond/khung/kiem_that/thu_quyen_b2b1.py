"""B2b.1: chính sách chỉ trong luồng ca, không ghi dấu, không commit."""
import importlib
import json
from copy import deepcopy
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import quyen_vao as q
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.thu_quyen_bo_phan_1128 import _the_gioi, _vai_toan_bo


def _chi_mua_fixture(dt, name, **fields):
    """Chứng từ thử chỉ đọc, không submit; cột tuỳ biến có thể chưa cài trên CI."""
    meta = frappe.get_meta(dt)
    fields = {k: v for k, v in fields.items() if meta.has_field(k) or k in ('docstatus', 'parent', 'parenttype', 'parentfield', 'idx')}
    doc = frappe.get_doc(dict(doctype=dt, name=name, **fields))
    doc.db_insert()
    nen._DA_TAO.append((dt, doc.name))
    return doc


def _chi_mua_danh_muc(tag, cong_ty):
    for i, name in enumerate(cong_ty):
        _chi_mua_fixture('Company', name, company_name=name, abbr=tag[-6:] + str(i), default_currency='VND')
    _chi_mua_fixture('Supplier', tag, supplier_name='Nhà cung cấp thử', supplier_type='Company')


def _chi_mua_chan(fn, *args):
    try:
        fn(*args)
    except (frappe.ValidationError, frappe.PermissionError):
        frappe.clear_messages()
        return
    raise AssertionError('Cửa ghi đã mở: ' + fn.__name__)


@contextmanager
def _chi_mua_dem():
    dt = ('GL Entry', 'Purchase Invoice', 'Payment Entry', 'Journal Entry',
          'Vagabond Ho So TT', 'Vagabond De Nghi Chi', 'File')
    truoc = {d: frappe.db.count(d) for d in dt}
    vai = _vai_toan_bo()
    yield
    nen.la('không đổi số chứng từ và GL', {d: frappe.db.count(d) for d in dt}, truoc)
    nen.la('không đổi vai và profile', _vai_toan_bo(), vai)


def _cot_that(dt, kw):
    if isinstance(kw.get('fields'), (list, tuple)):
        meta = frappe.get_meta(dt)
        kw['fields'] = [f for f in kw['fields'] if not f.startswith(('custom_', 'vgb_')) or meta.has_field(f)]
    return kw


@contextmanager
def _chi_mua_doc_rieng(tap):
    """Giữ SQL thật của bảng thử, không để helper đọc bản ghi ngoài fixture.

    Bench mới chưa có vài cột custom/vgb: chỉ đọc các cột đã có, không thêm
    cột và không đổi mã sản phẩm vì môi trường kiểm thử.
    """
    doc = frappe.get_all

    def rieng(dt, *args, **kw):
        if dt not in tap:
            return []
        kw = dict(kw)
        if isinstance(kw.get('filters'), list):
            # Có chữ tìm thì sản phẩm gửi bộ lọc dạng danh sách: thêm một điều kiện, giữ mọi điều kiện cũ.
            kw['filters'] = [*kw['filters'], ['name', 'in', list(tap[dt]) or ['KHONG-CO-BAN-GHI-THU']]]
            return doc(dt, *args, **_cot_that(dt, kw))
        loc = dict(kw.get('filters') or {})
        # Nếu sản phẩm đã lọc name thì giao hai tập, không ghi đè điều kiện.
        ten = list(tap[dt])
        cu = loc.pop('name', None)
        if isinstance(cu, str):
            ten = [x for x in ten if x == cu]
        elif cu and cu[0] == 'in':
            ten = [x for x in ten if x in cu[1]]
        elif cu and cu[0] == 'not in':
            ten = [x for x in ten if x not in cu[1]]
        elif cu:
            raise AssertionError('Bộ lọc tên chưa được fixture hỗ trợ: ' + str(cu))
        loc['name'] = ['in', ten or ['KHONG-CO-BAN-GHI-THU']]
        kw['filters'] = loc
        return doc(dt, *args, **_cot_that(dt, kw))

    with patch.object(frappe, 'get_all', side_effect=rieng):
        yield


@nen.ca('B2b DUCHI bench: lịch chỉ cộng công ty đang xem, không mở chốt')
def thu_duchi_san_pham():
    from vagabond import du_chi as dc
    from vagabond import lich_du_chi, ncc
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag = 'B2B-DC-' + frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag, [tag + '-A', tag + '-B'])
        pi = [_chi_mua_fixture('Purchase Invoice', tag + x, company=tag + x, supplier=tag,
                              supplier_name='Nhà cung cấp thử', posting_date=frappe.utils.nowdate(),
                              bill_date=frappe.utils.nowdate(), docstatus=1, outstanding_amount=tien, is_return=0)
              for x, tien in (('-A', 100), ('-B', 200))]
        mod = lich_du_chi
        frappe.set_user(w['khac'])
        with _policy(w, ['DUCHI'], scope=['DUCHI']), _chi_mua_dem(), \
                _chi_mua_doc_rieng({'Purchase Invoice': [p.name for p in pi]}), \
                patch.object(ncc, '_cong_ty_doc', return_value=tag + '-A'), \
                patch.object(dc, 'ncc_can_tru_san', return_value=set()), \
                patch.object(dc, '_dang_giu', return_value={}), \
                patch.object(dc, 'so_ngay_no_cua', return_value={}), \
                patch.dict(mod.__dict__, {
                    'so_du_kha_dung': lambda: dict(so_tien=1000, luc='', nguon='Thử'),
                    '_phai_thu_hd': lambda: [], '_tre_thanh_toan': lambda: {},
                    '_app_song': lambda **kw: [], '_dot_dong': lambda **kw: [], '_tay': lambda a: [],
                    '_lich': lambda: [], '_da_co': lambda *a: set(), '_xem_so_du': lambda: False,
                }):
            got = mod.lich()
            nen.la('chỉ cộng công ty đang xem', got['tong'], 100)
            nen.la('báo phần chưa gồm', got['chua_gom_nhap_tay'], 1)
            nen.la('không mở sửa', got['quyen']['sua'], 0)
            _chi_mua_chan(dc.chot, tag)
            nen.dung('đã công bố', 'DUCHI' in O_THU_DUOC)


@nen.ca('B2b APPTT bench: File khác hồ sơ bị bỏ trước metadata, không mở duyệt/chi/gửi')
def thu_apptt_san_pham():
    from vagabond import ho_so_tt as hs, doi_chieu_app
    from vagabond import ncc
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag = 'B2B-APP-' + frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag, [tag])
        _chi_mua_fixture('Account', tag + '-AC', company=tag, account_name='Tài khoản thử', account_type='Bank')
        _chi_mua_fixture('Bank Account', tag + '-BA', account=tag + '-AC', is_company_account=1, company=tag)
        a = _chi_mua_fixture('Vagabond Ho So TT', tag + '-A', loai='NCC', ngay='2026-12-01',
                            trang_thai='Nhap', tong_tien=100, stk_nhan='TK-GIA-THU', noi_dung_ck='Thử', tk_chi=tag + '-BA')
        b = _chi_mua_fixture('Vagabond Ho So TT', tag + '-B', loai='NCC', trang_thai='Nhap')
        f = _chi_mua_fixture('File', tag + '-F', file_name='tep-thu.pdf', file_url='/private/files/tep-thu.pdf',
                            is_private=1, attached_to_doctype=a.doctype, attached_to_name=b.name)
        _chi_mua_fixture('Vagabond Ho So TT Dong', tag + '-D', parent=a.name, parenttype=a.doctype,
                         parentfield='dong', idx=1, so_tien=100, tep=f.name)
        mod = hs
        frappe.set_user(w['khac'])
        with _policy(w, ['APPTT'], scope=['APPTT']), _chi_mua_dem(), \
                _chi_mua_doc_rieng({'File': [f.name]}), \
                patch.object(ncc, '_cong_ty_doc', return_value=tag), \
                patch.object(hs, '_cong_ty_chung_tu', return_value=tag), \
                patch.object(doi_chieu_app, 'canh_bao_mo_lai', return_value={}), \
                patch.object(hs.thu_ncc, 'nguon_email_ncc', return_value=[]), \
                patch.object(hs.thu_ncc, 'bang_chung', return_value=[]), \
                patch.dict(mod.__dict__, {'_truong_hddt_pi': lambda: [], '_ten_nguoi': lambda a: '',
                    '_hd_sau_cho_man': lambda d, **kw: [], '_phu_hd_sau': lambda d: {}, '_unc_cho_man': lambda a: []}):
            got = mod.chi_tiet_apptt(a.name)
            nen.la('che tài khoản', got['ho_so']['stk_nhan'], '')
            nen.la('không nhận File hồ sơ khác', got['dong'][0]['tep_dong'], [])
            frappe.db.set_value('File', f.name, 'attached_to_name', a.name, update_modified=False)
            dung = mod.chi_tiet_apptt(a.name)['dong'][0]['tep_dong']
            nen.la('đọc File gắn đúng hồ sơ', len(dung), 1)
            nen.dung('tệp đi cửa hẹp', 'tai_tep_apptt?' in dung[0]['url'])
            for fn, args in ((hs.duyet, (a.name, 'fin')), (hs.danh_dau_da_tra, (a.name,)), (hs.gui_email_ncc, (a.name,))):
                _chi_mua_chan(fn, *args)
            nen.dung('đã công bố', 'APPTT' in O_THU_DUOC)


@nen.ca('B2b DSTTNB bench: không ghi bù, cấn trừ cùng công ty')
def thu_dsttnb_san_pham():
    from vagabond import de_nghi_chi as dc, ncc
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag = 'B2B-TTNB-' + frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag, [tag + '-A', tag + '-B'])
        a = _chi_mua_fixture(dc.DT, tag + '-A', company=tag + '-A', nguoi_tao=w['nv'],
                            loai_nghiep_vu=dc.NV_TAM_UNG, trang_thai=dc.TT_DA_CHI,
                            tong_tien=100, so_tk='TK-GIA-THU', noi_dung_ck='')
        hoan = [_chi_mua_fixture(dc.DT, tag + '-H' + x, company=tag + x, nguoi_tao=w['nv'],
                                loai_nghiep_vu=dc.NV_HOAN_UNG, trang_thai=dc.TT_DA_CHI,
                                thuoc_tam_ung=a.name, tong_tien=tien)
                for x, tien in (('-A', 10), ('-B', 20))]
        mod = dc
        frappe.set_user(w['khac'])
        with _policy(w, ['DSTTNB'], scope=['DSTTNB']), _chi_mua_dem(), \
                _chi_mua_doc_rieng({dc.DT: [a.name] + [p.name for p in hoan]}), \
                patch.object(ncc, '_cong_ty_doc', return_value=tag + '-A'), \
                patch.dict(mod.__dict__, {'_phieu_kiem_317': lambda *a, **kw: {}, '_phieu_chung_anh': lambda d, **kw: []}):
            got = mod.chi_tiet_dsttnb(a.name)
            nen.la('che tài khoản', got['so_tk'], '')
            nen.la('không ghi bù', frappe.db.get_value(dc.DT, a.name, 'noi_dung_ck'), '')
            nen.la('chỉ cộng công ty đang xem', got['can_tru']['da_hoan_ung'], 10)
            nguoc = mod.chi_tiet_dsttnb(hoan[0].name)
            nen.la('hoàn ứng nhìn tạm ứng cùng công ty', nguoc['can_tru']['da_ung'], 100)
            with patch.object(ncc, '_cong_ty_doc', return_value=tag + '-B'):
                khac = mod.chi_tiet_dsttnb(hoan[1].name)
                nen.la('không nhìn tạm ứng công ty khác', khac['can_tru'], None)
                nen.la('không lộ đầu nối sai', khac['thuoc_tam_ung'], '')
            _chi_mua_chan(dc.duyet, a.name)
            _chi_mua_chan(dc.gui_duyet, a.name)
            nen.dung('đã công bố', 'DSTTNB' in O_THU_DUOC)


@nen.ca('B2b cửa cũ bench: thu mọi ô chặn trước đọc, còn ô không cấp thêm vai, chứng từ/GL/vai không đổi')
def thu_cua_cu_chi_mua():
    from vagabond import ho_so_tt as hs, de_nghi_chi as dc
    with _nguoi_thu() as w, _chi_mua_dem():
        for mod, scope, cases, con in (
                (hs, ['APPTT', 'DUCHI', 'TCCHO', 'PAY'],
                 [(hs.danh_sach, ()), (hs.xuat_excel, ()), (hs.chi_tiet, ('APP-THU',)),
                  (hs.xuat_ho_so, ('APP-THU',)), (hs.xem_to_app, ('APP-THU',))], 'TCCHO'),
                (dc, ['APPTT', 'DUCHI', 'DSTTNB', 'DNC'],
                 [(dc.chi_tiet, ('TTNB-THU',))], 'DNC')):
            with ExitStack() as st:
                for core in ('_doc_danh_sach', '_doc_chi_tiet', '_doc_xuat_excel', '_doc_xuat_ho_so', '_to_app_html'):
                    if hasattr(mod, core):
                        st.enter_context(patch.object(mod, core, side_effect=AssertionError('đọc trước cửa')))
                with _policy(w, scope=scope):
                    for fn, args in cases:
                        try:
                            fn(*args)
                        except frappe.PermissionError as e:
                            nen.la('đã thu mọi ô', str(e), 'Bạn chưa được vào mục này.')
                            frappe.clear_messages()
                        else:
                            raise AssertionError(fn.__name__ + ' lọt cửa cũ')
                with _policy(w, [con], scope=scope):
                    for fn, args in cases:
                        try:
                            fn(*args)
                        except frappe.ValidationError as e:
                            nen.dung('còn ô nhưng vai cũ vẫn từ chối', str(e) != 'Bạn chưa được vào mục này.')
                            frappe.clear_messages()
                        else:
                            raise AssertionError(fn.__name__ + ' mở vai cũ')
        with _policy(w, scope=['DSTTNB']):
            for fn in (dc.ds_man, dc.xuat_excel):
                try:
                    fn()
                except frappe.PermissionError as e:
                    nen.la('cửa DSTTNB cũ đã bị thu', str(e), 'Bạn chưa được vào mục này.')
                    frappe.clear_messages()
                else:
                    raise AssertionError(fn.__name__ + ' lọt cửa DSTTNB')


@nen.ca('B2b HDMUA bench: SQL File cùng tên khác loại không ghép nhầm, không mở kéo thư/XML')
def thu_hdmua_san_pham():
    from vagabond import hoa_don_thu as thu, ncc, chu_ky_cqt, ke_toan
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag = 'B2B-HDM-' + frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag, [tag])
        a = _chi_mua_fixture('Purchase Invoice', tag, company=tag, supplier=tag, supplier_name='Nhà cung cấp thử',
                            docstatus=1, posting_date=frappe.utils.nowdate(), grand_total=100, outstanding_amount=100)
        f = _chi_mua_fixture('File', tag + '-F', attached_to_doctype=thu.DT_HD, attached_to_name=a.name,
                            file_name='tep-khac-NCC.pdf', file_url='/private/files/tep-khac-NCC.pdf', is_private=1)
        mod = ke_toan
        frappe.set_user(w['khac'])
        with _policy(w, ['HDMUA'], scope=['HDMUA']), _chi_mua_dem(), \
                _chi_mua_doc_rieng({'Purchase Invoice': [a.name], 'File': [f.name]}), \
                patch.object(ncc, '_cong_ty_doc', return_value=tag), \
                patch.object(thu, '_moc', return_value={}):
            got = mod.ds_hoa_don_mua()
            nen.la('đọc hoá đơn giả', got['tong'], 100)
            nen.la('không ghép nhầm PDF khác loại', got['hd'][0]['tep_pdf'], '')
            frappe.db.set_value('File', f.name, 'attached_to_doctype', 'Purchase Invoice', update_modified=False)
            dung = mod.ds_hoa_don_mua()['hd'][0]['tep_pdf']
            nen.dung('đọc File đúng cặp qua cửa hẹp', 'tai_tep_hdmua?' in dung)
            for fn, args in ((thu.doc_ngay, ()), (thu.quet_lai, ()), (chu_ky_cqt.tai_xml, (a.name,))):
                _chi_mua_chan(fn, *args)
            nen.dung('đã công bố', 'HDMUA' in O_THU_DUOC)


@nen.ca('B2b DCM bench: từ chối phiếu khác công ty, đọc phiếu đúng và giữ nguyên sổ')
def thu_dcm_san_pham():
    from vagabond import doi_chieu_mua as dc, ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag = 'B2B-DCM-' + frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag, [tag + '-A', tag + '-B'])
        _chi_mua_fixture('UOM', tag + '-DV', uom_name=tag + '-DV')
        _chi_mua_fixture('Item', tag, item_code=tag, item_name='Nguyên liệu thử', stock_uom=tag + '-DV')
        hd = _chi_mua_fixture('Purchase Invoice', tag + '-A', company=tag + '-A', supplier=tag,
                             total=100, docstatus=0)
        pr = _chi_mua_fixture('Purchase Receipt', tag + '-B', company=tag + '-B', supplier=tag, docstatus=1)
        fields = dict(item_code=tag, item_name='Nguyên liệu thử', qty=1, uom=tag + '-DV',
                      stock_uom=tag + '-DV', conversion_factor=1, stock_qty=1, idx=1, parentfield='items')
        hi = _chi_mua_fixture('Purchase Invoice Item', tag + '-HI', parent=hd.name, parenttype=hd.doctype,
                             docstatus=0, rate=100, amount=100, **fields)
        ri = _chi_mua_fixture('Purchase Receipt Item', tag + '-RI', parent=pr.name, parenttype=pr.doctype,
                             docstatus=1, rate=200, amount=200, **fields)
        mod = dc
        frappe.set_user(w['khac'])
        with _policy(w, ['DCM'], scope=['DCM']), _chi_mua_dem(), \
                _chi_mua_doc_rieng({'Purchase Invoice Item': [hi.name], 'Purchase Receipt Item': [ri.name]}), \
                patch.object(ncc, '_cong_ty_doc', return_value=tag + '-A'), \
                patch.dict(mod.__dict__, {'_dieu_chinh': lambda name, **kw: {}, '_vuot_lech_gia_duoc': lambda: False}):
            _chi_mua_chan(mod.so_sanh, hd.name, [pr.name])
            # Chỉ sửa dữ liệu giả trong giao dịch bench; không ghi sổ hay commit.
            frappe.db.set_value('Purchase Receipt', pr.name, 'company', hd.company, update_modified=False)
            with patch.object(mod, '_goi_y', return_value=([{'name': pr.name}], {})):
                got = mod.so_sanh(hd.name, [pr.name])
            nen.la('đọc giá phiếu đúng công ty', got['dong'][0]['gia_pnk'], 200)
            _chi_mua_chan(dc.noi_phieu, hd.name, [pr.name])
            _chi_mua_chan(dc.ghi_so_dieu_chinh, hd.name)

CUA = json.loads((Path(__file__).parents[1]/'kiem_thu/cua_doc_b2b1.json').read_text())['cua']


def _doc_o_co_that(doc_goc):
    """Bench cài mới thiếu vài ô chỉ có trên site thật: bỏ riêng ô không có cột.

    Chỉ áp trong ca đọc này. Ô chuẩn, ô con và biểu thức giữ nguyên để lỗi gõ sai
    trong điều kiện lọc vẫn nổ như thật."""
    def doc(dt,*args,**kw):
        o=kw.get('fields')
        if isinstance(o,(list,tuple)):
            kw['fields']=[f for f in o if not (isinstance(f,str) and f.isidentifier()) or frappe.db.has_column(dt,f)]
        return doc_goc(dt,*args,**kw)
    return doc


@contextmanager
def _nguoi_thu():
    old=frappe.session.user
    frappe.set_user('Administrator')  # Employee.on_update tạo User Permission bằng phiên này.
    try:
        with _the_gioi() as w:
            frappe.set_user(w['khac'])  # Tài khoản web thật, không nhận vai từ Employee.
            with patch.object(frappe,'get_all',_doc_o_co_that(frappe.get_all)):
                yield w
    finally:
        frappe.set_user(old)


@contextmanager
def _policy(w, allow=(), scope=None, user=None):
    user=user or w['khac']
    created=frappe.db.get_value('User',user,'creation')
    cs={'luoc_do':1,'phien_ban':2,'pham_vi':list(CUA if scope is None else scope),
        'nguoi':{user:{'creation':str(created),'bao_ve':False,'o':list(allow)}}}
    with patch.object(q,'doc_chinh_sach_hieu_luc',return_value=cs), patch.object(frappe.local,'_vgb_b3a_nguoi',{},create=True):
        yield


@nen.ca('B2b.1 bench 27 ô: mọi cửa whitelist bị thu, vai/profile không đổi')
def cac_cua():
    with _nguoi_thu() as w:
        before=_vai_toan_bo()
        with _policy(w):
            for cell,entries in CUA.items():
                # Việc của mình xét người đứng tên trước rồi mới tới ô: ca B2b4 dựng
                # đúng căn cứ đó và kiểm cả năm cửa NSCV.
                if cell=='NSCV': continue
                for mod,name,args in entries:
                    fn=getattr(importlib.import_module('vagabond.'+mod),name)
                    frappe.is_whitelisted(getattr(fn,'_vgb_goc',fn))
                    try: frappe.call(fn,**args)
                    except frappe.PermissionError as e:
                        nen.la(cell+'.'+name,str(e),'Bạn chưa được vào mục này.')
                        frappe.clear_messages()
                    else: raise AssertionError('Lọt cửa '+cell+'.'+name)
        nen.la('Has Role và Role Profile không đổi',_vai_toan_bo(),before)


@nen.ca('B2b.1 bench thêm danh mục đọc được bản giả, không tạo và không đổi mã vượt cửa')
def danh_muc():
    from vagabond.khung import ds
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        name='B2B1-'+frappe.generate_hash(length=10)
        doc=frappe.get_doc({'doctype':'UOM','uom_name':name,'must_be_whole_number':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('UOM',doc.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo()
        original=ds.lay_bang
        def own(ma):
            b=deepcopy(original(ma))
            b['dieu_kien']['name']=doc.name  # Chỉ đọc bản ghi của ca.
            return b
        with _policy(w,['DM:DMDVT']), patch.object(ds,'lay_bang',side_effect=own):
            got=ds.chay('DMDVT')
            nen.la('đúng mã danh mục',got['ma'],'DMDVT')
            nen.dung('có dữ liệu UOM giả',doc.name in json.dumps(got,default=str))
            nen.dung('không có nút tạo',not got['tao'])
            for fn,args in [(ds.chay,{'ma':'DMNH'}),(ds.tao_moi,{'ma':'DMDVT','gt':{'ten':'Không tạo'}})]:
                try: fn(**args)
                except (frappe.PermissionError,frappe.ValidationError): frappe.clear_messages()
                else: raise AssertionError('Mở ô hoặc quyền ghi khác')
        nen.la('vai/profile không đổi',_vai_toan_bo(),before)


@nen.ca('B2b.1 bench bản 12 ô cũ giữ nguyên cửa vai, thêm một báo cáo không lộ tổng')
def bao_cao_va_ban_cu():
    from vagabond import bao_cao as bc
    from vagabond.khung import ds
    with _nguoi_thu() as w:
        before=_vai_toan_bo()
        with _policy(w,scope=['CRMCD']):
            try: ds.chay('DMDVT')
            except frappe.ValidationError as e:
                nen.la('giữ nguyên lỗi vai cũ',str(e),ds.lay_bang('DMDVT')['loi_quyen']);frappe.clear_messages()
            else: raise AssertionError('Bản cũ đã cấp ô mới')
        with _policy(w,['BC:BC03']), patch.object(bc,'_hoa_don',return_value=[]), patch.object(bc,'_diem_ban',return_value=[]):
            nen.la('chạy thật báo cáo với nguồn hoá đơn rỗng của ca',bc.chay('BC03')['ma'],'BC03')
            for fn,args in [(bc.danh_sach,{}),(bc.chay,{'ma':'BC04'}),(bc.xuat_excel,{'ma':'BC04'})]:
                try: fn(**args)
                except frappe.PermissionError: frappe.clear_messages()
                else: raise AssertionError('Lộ dữ liệu báo cáo khác')
        nen.la('vai/profile không đổi',_vai_toan_bo(),before)


@nen.ca('B2b.1 bench đọc khoản 242 giả không mở lập, ghi sổ, chi, bỏ nháp; chứng từ và GL giữ nguyên')
def khong_mo_tien():
    from vagabond import chi_phi_242 as cp, chi_phi_meta as cm, ho_so_tt as hs
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        doc=frappe.get_doc({'doctype':cp.DT,'company':nen.cong_ty(),
            'khoa':'B2B1-'+frappe.generate_hash(length=16),'nguon_loai':cp.NGUON_KHAC,
            'ngay':'2026-08-01','dien_giai':'Khoản thử quyền đọc','nguyen_gia':120000,
            'da_phan_bo_truoc':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append((cp.DT,doc.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo()
        tables=['GL Entry','Journal Entry','Payment Entry','Purchase Invoice','Vagabond Ho So TT',cp.DT]
        counts={dt:frappe.db.count(dt) for dt in tables}
        with _policy(w,CUA), patch.object(cp,'_cty',return_value=nen.cong_ty()), patch.object(cm,'_cty',return_value=nen.cong_ty()):
            got=cp.chi_tiet(doc.name)  # Đọc tài liệu thật của ca, không mock lõi đọc.
            nen.la('đúng khoản của ca',got['name'],doc.name)
            nen.la('nguyên giá đọc được',got['nguyen_gia'],120000)
            nen.dung('không mở nút lập/ghi sổ',not got['duoc_lap'] and not got['duoc_ghi'])
            for fn,args in [(cp.khai,{'ten':doc.name}),(cp.ghi_so_thang,{'ky':'2026-08'}),
                            (hs.danh_dau_da_tra,{'name':'B2B1-KHONG-CO'}),(cm.lap,{'ky':'2026-08'}),(cm.bo_nhap,{'ky':'2026-08','ly_do':'Thử từ chối'})]:
                try:fn(**args)
                except (frappe.PermissionError,frappe.ValidationError) as e:
                    nen.dung('bị từ chối vì quyền '+fn.__name__,'quyền' in str(e))
                    frappe.clear_messages()
                else:raise AssertionError('Đã mở ghi '+fn.__name__)
        nen.la('số chứng từ và GL', {dt:frappe.db.count(dt) for dt in tables},counts)
        nen.la('vai/profile',_vai_toan_bo(),before)


@nen.ca('B2b.1b GVT đọc nguyên liệu giả thật, không mở lưu/chốt, GL và giá giữ nguyên')
def gia_von_tam_doc():
    from vagabond import gia_von_tam as g
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B1B-'+frappe.generate_hash(length=10)
        group=frappe.get_doc({'doctype':'Item Group','item_group_name':tag,'parent_item_group':'All Item Groups'}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('Item Group',group.name))
        uom=frappe.get_doc({'doctype':'UOM','uom_name':tag,'must_be_whole_number':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('UOM',uom.name))
        item=frappe.get_doc({'doctype':'Item','item_code':tag,'item_name':'Nguyên liệu thử '+tag,
            'item_group':group.name,'stock_uom':uom.name,'is_stock_item':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('Item',item.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo()
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Item Price',g.DT_THU]}
        with _policy(w,['GVT']), patch.object(g,'pham_vi_nl',return_value=[group.name]):
            result=g.tim_nl(tag)
            nen.la('chỉ nguyên liệu của ca',[r['ma'] for r in result],[item.name])
            for fn,args in [(g.chot,{}),(g.luu_he_so,{'he_so':{}}),(g.luu_thu,{'phieu':{}}),(g.bo_thu,{'name':tag})]:
                try:fn(**args)
                except frappe.ValidationError as e:
                    nen.dung('từ chối vì quyền '+fn.__name__,'quyền' in str(e));frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
        nen.la('GL, chứng từ và giá không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai/profile không đổi',_vai_toan_bo(),before)


@nen.ca('B2b BGSI đọc bảng giả thật, không dựng bảng hay mở lưu giá; GL và vai giữ nguyên')
def bang_gia_si_doc():
    from vagabond import gia_si as g
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        doc=frappe.get_doc({'doctype':g.DT_BANG,'ten':'B2B-BANG-'+frappe.generate_hash(length=10),'kieu':g.KIEU_MOT}).insert(ignore_permissions=True)
        nen._DA_TAO.append((g.DT_BANG,doc.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo();counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Item Price',g.DT_BANG]}
        read=frappe.get_all
        def own(dt,*a,**kw):
            if dt==g.DT_BANG:kw['filters']={'name':doc.name}
            return read(dt,*a,**kw)
        with _policy(w,['BGSI']),patch.object(frappe,'get_all',side_effect=own),patch.object(g,'dam_bao',side_effect=AssertionError('ghi bù')):
            got=g.ds_bang();nen.la('đúng bảng giả',[r.name for r in got['rows']],[doc.name]);nen.la('không sửa',got['sua'],0)
            try:g.luu_bang(doc.name,[])
            except (frappe.PermissionError,frappe.ValidationError):frappe.clear_messages()
            else:raise AssertionError('mở lưu giá')
        nen.la('chứng từ, giá, bảng không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b TS đọc lịch thật của tài sản giả, không đọc pháp nhân khác hoặc mở ghi')
def tai_san_doc():
    from vagabond import tai_san as ts
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-TS-'+frappe.generate_hash(length=16)
        def fixture(dt, suffix, **fields):
            # Dữ liệu đọc giả, không submit Asset hay chạy kế toán để dựng lịch.
            # SQL và quan hệ ba bảng chạy thật. Cả hai pháp nhân chỉ có trong ca.
            doc=frappe.get_doc(dict(doctype=dt,name=tag+suffix,owner=w['khac'],
                creation=frappe.utils.now_datetime(),modified=frappe.utils.now_datetime(),
                modified_by=w['khac'],**fields))
            doc.db_insert();nen._DA_TAO.append((dt,doc.name))
            return doc.name
        for i in (1,2):
            asset=fixture('Asset','-A'+str(i),docstatus=1,asset_name='Tài sản thử '+str(i),
                company=tag+'-CTY'+str(i),asset_category='Nhóm tài sản thử')
            schedule=fixture('Asset Depreciation Schedule','-S'+str(i),docstatus=1,asset=asset)
            fixture('Depreciation Schedule','-D'+str(i),docstatus=1,parent=schedule,
                parenttype='Asset Depreciation Schedule',parentfield='depreciation_schedule',idx=1,
                schedule_date='2026-08-01',depreciation_amount=12000*i,journal_entry=None)
        frappe.set_user(w['khac'])
        before=_vai_toan_bo();counts={dt:frappe.db.count(dt) for dt in
            ['GL Entry','Journal Entry','Asset','Asset Depreciation Schedule','Depreciation Schedule']}
        with _policy(w,['TS']),patch.object(ts,'_cty',return_value=tag+'-CTY1'):
            got=ts.xem_truoc_khau_hao('2026-08-31')
            nen.la('chỉ đọc tài sản đúng pháp nhân',[r['ma'] for r in got['rows']],[tag+'-A1'])
            nen.la('đúng số tiền lịch thật',got['tong'],12000)
            nen.la('không mở nút chạy',got['sua_duoc'],0)
            for fn,args in [(ts.chay_khau_hao,{}),(ts.ghi_so,{'ma':'B2B-TS-THU'}),(ts.cai_dat,{'that_su':1})]:
                try:fn(**args)
                except (frappe.PermissionError,frappe.ValidationError):frappe.clear_messages()
                else:raise AssertionError('mở ghi tài sản')
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b NCC đọc nhà cung cấp giả thật, tài khoản bị che, không gán hay sửa tài khoản')
def nha_cung_cap_doc():
    from vagabond import ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-NCC-'+frappe.generate_hash(length=12)
        doc=frappe.get_doc(dict(doctype='Supplier',supplier_name=tag,supplier_type='Company')).insert(ignore_permissions=True)
        nen._DA_TAO.append(('Supplier',doc.name))
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Purchase Invoice','Bank Account','Item Supplier']}
        before=_vai_toan_bo()
        read=frappe.get_all
        def own(dt,*args,**kw):
            if dt=='Supplier':
                kw['filters']={'name':doc.name}
            elif dt=='Item':kw['filters']={'name':tag+'-KHONG-CO'}
            elif dt=='Item Supplier':kw['filters']={'supplier':doc.name}
            return read(dt,*args,**kw)
        with _policy(w,['NCC']),patch.object(ncc,'_cong_ty_doc',return_value=tag+'-CTY'),patch.object(ncc,'_tai_khoan',side_effect=AssertionError('đọc số tài khoản')),patch.object(frappe,'get_all',side_effect=own):
            nen.la('danh sách đúng nhà giả',[r['name'] for r in ncc.danh_sach()['rows']],[doc.name])
            nen.dung('Excel đọc được',bool(ncc.xuat_excel()['b64']))
            nen.la('mặt hàng chưa gán chỉ trong ca',ncc.mon_chua_gan()['rows'],[])
            got=ncc.chi_tiet(doc.name)
            nen.la('đọc đúng nhà giả',got['ncc']['ma'],doc.name)
            nen.la('không đọc tài khoản',got['tai_khoan'],{})
            for fn,args in [(ncc.gan,('NL-THU',doc.name)),(ncc.bo_gan,('NL-THU',doc.name)),(ncc.gan_hang_loat,([],)),(ncc.luu_tai_khoan,(doc.name,))]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b GHDSI đọc hợp đồng và quan hệ File thật, không duyệt giá hay đổi GL')
def gia_hop_dong_doc():
    from vagabond import gia_si as g
    from frappe.core.doctype.file.file import File
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-GHD-'+frappe.generate_hash(length=12)
        # Dựng bản đọc bằng db_insert, không gọi nghiệp vụ duyệt/ghi giá.
        doc=frappe.get_doc(dict(doctype=g.DT_HD,name=tag,khach=tag+'-KH',mon=tag+'-MON',
            gia=100,gia_san=120,trang_thai=g.TT_CHO,tep='/private/files/'+tag+'.pdf'))
        doc.db_insert();nen._DA_TAO.append((g.DT_HD,doc.name))
        f=frappe.get_doc(dict(doctype='File',name=tag+'-F',file_name=tag+'.pdf',file_url=doc.tep,
            is_private=1,attached_to_doctype=g.DT_HD,attached_to_name=tag))
        f.db_insert();nen._DA_TAO.append(('File',f.name))
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Item Price',g.DT_HD,'File']}
        before=_vai_toan_bo()
        read=frappe.get_all
        def own(dt,*args,**kw):
            if dt==g.DT_HD:kw['filters']={'name':tag}
            return read(dt,*args,**kw)
        with _policy(w,['GHDSI']),patch.object(frappe,'get_all',side_effect=own),patch.object(File,'get_content',return_value=b'THU'):
            got=g.ds_hd();nen.la('đúng hợp đồng giả',[r.name for r in got['rows']],[tag]);nen.la('không duyệt',got['duyet'],0)
            g.tai_tep_hd(tag);nen.la('tải đúng nội dung giả',frappe.local.response.filecontent,b'THU')
            for fn,args in [(g.duyet_hd,(tag,)),(g.tra_lai_hd,(tag,)),(g.gui_gia_hd,(tag+'-KH',tag+'-MON',100))]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
            frappe.set_user('Administrator')
            frappe.db.set_value('File',f.name,'attached_to_name',tag+'-KHAC')
            frappe.set_user(w['khac'])
            try:g.tai_tep_hd(tag)
            except frappe.PermissionError:frappe.clear_messages()
            else:raise AssertionError('Tải tệp hợp đồng khác')
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b SODU đọc phiếu nạp/hoàn giả thật, không lộ tài khoản và không đổi chứng từ/GL')
def so_du_khach_doc():
    from vagabond import tra_truoc_khach as t, hoan_coc as h
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-SODU-'+frappe.generate_hash(length=12)
        def fixture(dt,suffix,**fields):
            d=frappe.get_doc(dict(doctype=dt,name=tag+suffix,**fields));d.db_insert()
            nen._DA_TAO.append((dt,d.name));return d.name
        kh=fixture('Customer','-KH',customer_name='Khách thử')
        pe=fixture(t.PE,'-NAP',docstatus=0,company=tag,party_type='Customer',party=kh,payment_type='Receive',
            posting_date='2026-12-01',paid_amount=100,unallocated_amount=100,**{t.CO:1})
        hc=fixture(h.DT,'-HC',cong_ty=tag,khach=kh,ten_khach='Khách thử',so_tien=10,
            trang_thai=h.TT_CHO,so_tk='TK-GIA-THU',ly_do='tra_du')
        khac=fixture(h.DT,'-HC-KHAC',cong_ty=tag+'-KHAC',khach=kh,so_tien=20,trang_thai=h.TT_CHO)
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry',t.PE,t.JE,h.DT]};before=_vai_toan_bo()
        with _policy(w,['SODU']),patch.object(t,'_cong_ty',return_value=tag):
            nen.la('danh sách đúng khách giả',[r['khach'] for r in t.ds()['khach']],[kh])
            got=t.so_khach(kh)
            nen.dung('có phiếu nạp thật',pe in [r['chung_tu'] for r in got['dong']])
            nen.la('chỉ hoàn đúng công ty',[r['name'] for r in got['hoan']],[hc])
            nen.la('che tài khoản',got['hoan'][0]['so_tk'],'')
            nen.la('hồ sơ hẹp',t.xem_hoan_coc(kh,hc)['name'],hc)
            try:t.xem_hoan_coc(kh,khac)
            except frappe.PermissionError:frappe.clear_messages()
            else:raise AssertionError('đọc khác công ty')
            for fn,args in [(t.tao_phieu_nap,(kh,100,'gd_thu_ho')),(t.ghi_so_phieu_nap,(t.PE,pe)),
                    (t.ap_dung,('HD-THU',kh)),(h.huy,(hc,)),(h.ghi_so,(hc,)),(h.do_tien_ra,(hc,)),
                    (h.noi_sao_ke,(hc,'GD-THU')),(h.luu_tk_gd,())]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b CN đọc hoá đơn và quan hệ phiếu giả trong DB, không mở thu/huỷ/gửi')
def cong_no_doc():
    from vagabond import cong_no as c, thu_tien as tt, ncc
    from frappe.core.doctype.file.file import File
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-CN-'+frappe.generate_hash(length=12)
        def fixture(dt,suffix,**fields):
            d=frappe.get_doc(dict(doctype=dt,name=tag+suffix,**fields));d.db_insert()
            nen._DA_TAO.append((dt,d.name));return d.name
        kh=fixture('Customer','-KH',customer_name='Khách thử')
        for suffix,cty,amount in [('-A',tag,100),('-B',tag+'-KHAC',200)]:
            hd=fixture('Sales Invoice',suffix,company=cty,customer=kh,customer_name='Khách thử',docstatus=1,
                posting_date='2026-12-01',grand_total=amount,outstanding_amount=amount,vgb_pt_thanh_toan='Công nợ')
            p=fixture('Vagabond Cong No','-P'+suffix,khach=kh,ten_khach='Khách thử',ma_phieu=tag+suffix,
                tong_tien=amount,trang_thai='Cho thu')
            fixture('Vagabond Cong No Dong','-D'+suffix,parent=p,parenttype='Vagabond Cong No',parentfield='dong',
                hoa_don=hd,khach=kh,so_tien=amount)
        account=fixture('Account','-TK',company=tag,account_currency='VND')
        bank=fixture('Bank Account','-NH',company=tag,account=account,is_company_account=1)
        fixture('Bank Transaction','-GD',bank_account=bank,docstatus=1,reference_number=tag+'-REF',
            date='2026-12-01',deposit=100,withdrawal=0,unallocated_amount=100,allocated_amount=0,currency='VND')
        pe=fixture('Payment Entry','-PE',company=tag,party_type='Customer',party=kh,party_name='Khách thử',
            payment_type='Receive',docstatus=0,vgb_huy=0,posting_date='2026-12-01',reference_no=tag+'-REF',
            paid_amount=100,received_amount=100,paid_to=account,paid_from_account_currency='VND',paid_to_account_currency='VND',
            source_exchange_rate=1,target_exchange_rate=1,vgb_thu_unc=json.dumps(['/private/files/'+tag+'.pdf']))
        fixture('Payment Entry Reference','-REF',parent=pe,parenttype='Payment Entry',parentfield='references',
            docstatus=0,reference_doctype='Sales Invoice',reference_name=tag+'-A',allocated_amount=100)
        file=fixture('File','-F',file_name='thu.pdf',file_url='/private/files/'+tag+'.pdf',attached_to_doctype='Payment Entry',
            attached_to_name=pe,attached_to_field='vgb_thu_unc',is_private=1)
        wrong_file=fixture('File','-F-KHAC',file_name='khac.pdf',file_url='/private/files/'+tag+'-khac.pdf',
            attached_to_doctype='Payment Entry',attached_to_name=tag+'-PE-KHAC',attached_to_field='vgb_thu_unc',is_private=1)
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['Sales Invoice','Payment Entry','Vagabond Cong No','GL Entry']}
        before=_vai_toan_bo()
        with _policy(w,['CN']),patch.object(ncc,'_cong_ty_doc',return_value=tag),patch.object(tt,'si_co_dong_cong_no',return_value=[]),patch.object(c,'_hd_da_gom',return_value=set()),patch.object(c,'_tien_da_ve_theo_hd',return_value={}),patch.object(File,'get_content',return_value=b'THU'):
            nen.la('tổng đúng công ty',c.ds_khach_no()['tong_ca_phieu'],100)
            nen.la('quan hệ phiếu SQL thật',c._phieu_trong_cong_ty(tag),[tag+'-P-A'])
            try:c.xem_phieu(tag+'-P-B')
            except frappe.PermissionError:frappe.clear_messages()
            else:raise AssertionError('đọc khác pháp nhân')
            nen.la('tiền về cùng công ty',c.ds_tien_da_ve()['tien'],100)
            c.tai_unc(pe,tag+'-A',file);nen.la('UNC đúng phiếu giả',frappe.local.response.filecontent,b'THU')
            for fn,args in [(c.tai_unc,(pe,tag+'-A',wrong_file)),(c.tai_unc,(pe,tag+'-B',file)),(c.tao_phieu,(kh,[])),(c.kiem_sepay,(tag+'-P-A',)),(c.huy_phieu,(tag+'-P-A',)),(c.gui_thu_da_nhan,(tag+'-P-A',))]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
        nen.la('chứng từ và GL giữ nguyên',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai giữ nguyên',_vai_toan_bo(),before)


@nen.ca('B2b CNPT hoá đơn và File giả, SQL kiểm bút toán đúng nguồn, GL giữ nguyên')
def cong_no_phai_tra_doc():
    from vagabond import cong_no_ncc as c, ncc, du_chi
    from frappe.core.doctype.file.file import File
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-CNPT-'+frappe.generate_hash(length=12)
        def fixture(dt,suffix,**fields):
            d=frappe.get_doc(dict(doctype=dt,name=tag+suffix,**fields));d.db_insert()
            nen._DA_TAO.append((dt,d.name));return d.name
        co=fixture('Company','-CT',company_name='Công ty thử',default_currency='VND')
        supplier=fixture('Supplier','-N',supplier_name='Nhà cung cấp thử')
        account=fixture('Account','-TK',company=co,account_currency='VND')
        hd=fixture('Purchase Invoice','-HD',company=co,supplier=supplier,supplier_name='Nhà cung cấp thử',credit_to=account,
            currency='VND',posting_date='2026-12-01',docstatus=1,is_return=0,grand_total=100,base_grand_total=100,outstanding_amount=100)
        je=fixture('Journal Entry','-JE',owner=w['nv'],company=co,docstatus=0,user_remark=c.DAU_TRUOC_ERP+'Thử',cheque_date='2026-12-01')
        fixture('Journal Entry Account','-JEA',parent=je,parenttype='Journal Entry',parentfield='accounts',
            account=account,party_type='Supplier',party=supplier,reference_type='Purchase Invoice',reference_name=hd,debit_in_account_currency=100)
        file=fixture('File','-F',file_name='thu.pdf',file_url='/private/files/'+tag+'.pdf',attached_to_doctype='Journal Entry',attached_to_name=je,is_private=1)
        khac=fixture('File','-F-KHAC',file_name='khac.pdf',file_url='/private/files/'+tag+'-khac.pdf',attached_to_doctype='Journal Entry',attached_to_name=tag+'-KHAC',is_private=1)
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['Purchase Invoice','Payment Entry','Journal Entry','GL Entry']};before=_vai_toan_bo()
        with _policy(w,['CNPT']),patch.object(ncc,'_cong_ty_doc',return_value=co),patch.object(du_chi,'gan_han_du_tinh',return_value=None),patch.object(File,'get_content',return_value=b'THU'):
            got=c.danh_sach();nen.la('đúng hoá đơn',[r['name'] for r in got['dong']],[hd])
            nen.dung('tệp qua cửa hẹp','tai_unc?' in got['dong'][0]['cho_duyet'][0]['unc'][0])
            c.tai_unc(hd,file);nen.la('nội dung giả',frappe.local.response.filecontent,b'THU')
            for fn,args in [(c.tai_unc,(hd,khac)),(c.lap_truoc_erp,(hd,100,'2026-12-01')),(c.duyet_truoc_erp,(je,)),(c.bo_truoc_erp,(je,))]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ngoài quyền '+fn.__name__)
        nen.la('chứng từ và GL giữ nguyên',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai giữ nguyên',_vai_toan_bo(),before)


@nen.ca('B2b SOTANG DUYETTANG đọc đơn/ảnh giả thật, không duyệt/nhắc, DTQ giữ đúng đơn mình')
def hang_tang_doc():
    from vagabond import hang_tang as t, ncc
    from frappe.core.doctype.file.file import File
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-TANG-'+frappe.generate_hash(length=12)
        def fixture(dt,suffix,**fields):
            d=frappe.get_doc(dict(doctype=dt,name=tag+suffix,owner=w['nv'],**fields));d.db_insert()
            nen._DA_TAO.append((dt,d.name));return d.name
        hd=fixture(t.SI,'-A',company=tag,customer_name='Khách thử',vgb_pt_thanh_toan=t.PT_TANG,docstatus=1,posting_date='2026-12-01',grand_total=100)
        other=fixture(t.SI,'-B',company=tag+'-KHAC',customer_name='Khách thử',vgb_pt_thanh_toan=t.PT_TANG,docstatus=1,posting_date='2026-12-01',grand_total=200)
        ql=fixture(t.SI,'-QL',company=tag+'-DTQ',customer_name='Khách thử',vgb_pt_thanh_toan=t.PT_TANG,
            docstatus=0,vgb_huy=0,posting_date='2026-12-01',grand_total=30,vgb_tang_ql_tt=t.QL_CHO,
            vgb_tang_ql=w['kt'],vgb_tang_ql_nguoi_xin=w['nv'])
        file=fixture('File','-F',file_name='thu.jpg',file_url='/private/files/'+tag+'.jpg',attached_to_doctype=t.SI,attached_to_name=hd,is_private=1)
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in [t.SI,'Journal Entry','GL Entry','Comment']};before=_vai_toan_bo()
        for suffix,cell in [('so_tang','SOTANG'),('duyet_tang','DUYETTANG')]:
            with _policy(w,[cell]),patch.object(ncc,'_cong_ty_doc',return_value=tag),patch.object(t,'_ten_diem',return_value=[]),patch.object(t,'_diem_cua_don',return_value=tag+'-DB'),patch.object(t,'_thieu_tai_khoan',return_value=0),patch.object(File,'get_content',return_value=b'THU'):
                nen.la('chỉ đơn đúng công ty',[r['name'] for r in getattr(t,'ds_'+suffix)()['dong']],[hd])
                nen.la('báo cáo cùng tập',getattr(t,'bao_cao_'+suffix)()['tien'],100)
                nen.la('Excel cùng tập',[r['name'] for r in getattr(t,'xuat_'+suffix)()[2]],[hd])
                nen.dung('chi tiết đọc món',getattr(t,'chi_tiet_'+suffix)(hd)['name']==hd)
                getattr(t,'tai_anh_'+suffix)(hd,file);nen.la('ảnh giả',frappe.local.response.filecontent,b'THU')
                for fn,args in [(getattr(t,'chi_tiet_'+suffix),(other,)),(getattr(t,'tai_anh_'+suffix),(other,file)),
                        (t.duyet,(hd,)),(t.tu_choi,(hd,)),(t.ql_duyet,(hd,)),(t.nhac_nguoi_lap,(hd,))]:
                    try:fn(*args)
                    except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                    else:raise AssertionError('Mở ngoài quyền '+fn.__name__)
        frappe.set_user(w['kt'])
        with _policy(w,[],user=w['kt']),patch.object(t,'_ten_diem',return_value=[]),patch.object(t,'_diem_cua_don',return_value=tag+'-DB'),patch.object(t,'_thieu_tai_khoan',return_value=0):
            nen.la('DTQ đúng đơn xin mình',[r['name'] for r in t.ds_don()['dong']],[ql])
            nen.la('Excel cũ chỉ cùng tập',[r['name'] for r in t.xuat_ds()[2]],[ql])
            nen.la('báo cáo cũ không lấy toàn sổ',t.bao_cao()['tien'],0)
            try:t.chi_tiet(hd)
            except frappe.PermissionError:frappe.clear_messages()
            else:raise AssertionError('DTQ đọc lại đơn trong sổ')
        frappe.set_user(w['khac'])
        nen.la('chứng từ và GL giữ nguyên',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai giữ nguyên',_vai_toan_bo(),before)


@nen.ca('B2b BNTM NQ đọc phiếu/ảnh/PDF giả thật, không ký/lập/huỷ và không đổi GL')
def nop_quy_doc():
    from vagabond import nop_quy as n, diem_ban
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag=('B2B-NQ-'+frappe.generate_hash(length=12)).upper()
        def fixture(suffix,**fields):
            d=frappe.get_doc(dict(doctype=n.NQ,name=tag+suffix,**fields));d.db_insert()
            nen._DA_TAO.append((n.NQ,d.name));return d.name
        a=fixture('-A',diem_ban=tag+'-A',nguoi_giao=w['khac'],ten_nguoi_giao='Người thử',ngay='2026-12-01',
            trang_thai=n.TT_NHAP,tong_thuc_nhan=100,anh_minh_chung='data:image/png;base64,VEhV',chu_ky_ben_giao='data:image/png;base64,VEhV')
        b=fixture('-B',diem_ban=tag+'-B',nguoi_giao=w['nv'],ngay='2026-12-01',trang_thai=n.TT_NHAP,tong_thuc_nhan=200)
        x=fixture('-X',diem_ban=tag+'-X',nguoi_giao=w['khac'],ngay='2026-12-01',trang_thai=n.TT_NHAP,tong_thuc_nhan=400)
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in [n.NQ,'Journal Entry','GL Entry']};before=_vai_toan_bo()
        for suffix,cell,expected in [('_bntm','BNTM',{a}),('','NQ',{a,b})]:
            with _policy(w,[cell]),patch.object(diem_ban,'ds',return_value=[{'ma':tag+'-A','ten':'Điểm thử A','ten_ngan':'A'},{'ma':tag+'-B','ten':'Điểm thử B','ten_ngan':'B'}]),patch('frappe.utils.pdf.get_pdf',side_effect=lambda html,**kw:html.encode()),patch('vagabond.mau_chuan.khung_trang',side_effect=lambda html,*args,**kw:html):
                nen.la('đúng tập phiếu',{r['name'] for r in getattr(n,'danh_sach'+suffix)(chi_toi=0)['ds']},expected)
                for diem,con in [('%s-A|%s-B'%(tag,tag),expected),('!%s-A'%tag,expected-{a}),('!%s-X'%tag,expected)]:
                    nen.la('chọn nhiều, loại trừ điểm',{r['name'] for r in getattr(n,'danh_sach'+suffix)(diem=diem)['ds']},con)
                nen.la('chi tiết',getattr(n,'chi_tiet'+suffix)(a)['ma'],a)
                nen.dung('PDF đọc được',bool(getattr(n,'xuat_pdf'+suffix)(a)['b64']))
                nen.la('Excel cùng tập',getattr(n,'xuat_excel'+suffix)(chi_toi=0)['so_dong'],len(expected))
                fn=n.tai_anh_bntm if suffix else n.tai_anh_nq
                fn(a);nen.la('ảnh giả',frappe.local.response.filecontent,b'THU')
                for fn,args in [(getattr(n,'chi_tiet'+suffix),(x,)),(n.ky_giao,(a,'anh')),(n.ky_nhan,(a,'anh')),
                        (n.huy,(a,'Thử')),(n.sua,(a,'Thử')),(n.tao,([],[])),(n.tao_theo_ngay,(tag+'-A',[]))]:
                    try:fn(*args)
                    except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                    else:raise AssertionError('Mở ngoài quyền '+fn.__name__)
        nen.la('chứng từ và GL giữ nguyên',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai giữ nguyên',_vai_toan_bo(),before)


@nen.ca('B2b DSVN bench: nguồn và dòng đúng công ty, cửa ghi từ chối, chứng từ và GL không đổi')
def thu_dsvn_san_pham():
    from vagabond import doi_soat_vendor as vd, ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag = 'B2B-DSVN-' + frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag, [tag+'-A', tag+'-B'])
        nguon = []
        for x, tien in [('-A', 100), ('-B', 200)]:
            nguon.append(_chi_mua_fixture(vd.DT_NGUON, tag+x, company=tag+x,
                nhom='Tiền bán', vendor='Nguồn thử', trang_thai='Đã nhận', den_ngay=frappe.utils.nowdate(),
                trang_thai_tien='Chưa thấy tiền về', thuc_nhan=tien, so_chua_noi=1, du_lieu='{}'))
            _chi_mua_fixture(vd.DT_DONG, tag+x, nguon=tag+x, company=tag+x, thuc_nhan=tien, khoa=tag+x)
        frappe.set_user(w['khac'])
        with _policy(w, ['DSVN'], scope=['DSVN']), _chi_mua_dem(), \
                _chi_mua_doc_rieng({vd.DT_NGUON:[r.name for r in nguon], vd.DT_DONG:[r.name for r in nguon]}), \
                patch.object(ncc, '_cong_ty_doc', return_value=tag+'-A'):
            kq = vd.ds()
            nen.la('chỉ nguồn A', [r['name'] for r in kq['hang']], [tag+'-A'])
            nen.la('tổng đúng nguồn A', kq['tong']['tat_ca'], 100)
            nen.la('chi tiết đúng nguồn', vd.chi_tiet(tag+'-A')['dong'][0]['thuc_nhan'], 100)
            _chi_mua_chan(vd.chi_tiet, tag+'-B')
            _chi_mua_chan(vd.doi_chieu_lai, tag+'-A')
            _chi_mua_chan(vd.nhan)
        with _policy(w, [], scope=['DSVN']):
            _chi_mua_chan(vd.ds)


@nen.ca('B2b HT bench: đọc hồ sơ đúng công ty, không ghi bù, không mở chi hay ghi sổ')
def thu_ht_san_pham():
    from vagabond import hoan_tien as ht, don_huy, ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag = 'B2B-HT-' + frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag, [tag+'-A',tag+'-B'])
        phieu=[]
        for x in ['-A','-B']:
            _chi_mua_fixture('Sales Invoice',tag+x,company=tag+x,customer=tag,customer_name='Khách thử',
                              posting_date=frappe.utils.nowdate(),docstatus=0,grand_total=100,custom_hddt_so='SO-THU')
            phieu.append(_chi_mua_fixture(ht.DT,tag+x,hoa_don=tag+x,so_tien=100,trang_thai='Cho chi',
                                         loai_hoan='Tra hang',so_tk='TK-GIA-THU',so_hddt='',diem_ban=''))
        # Bản trộn công ty phải bị loại ngay ở SQL phạm vi.
        tron=_chi_mua_fixture(ht.DT,tag+'-TRON',hoa_don=tag+'-A',hoa_don_tra=tag+'-B',so_tien=100,trang_thai='Cho chi')
        frappe.set_user(w['khac'])
        cot_bu=[f for f in ['so_hddt','diem_ban','noi_dung_ck'] if frappe.db.has_column(ht.DT,f)]
        before={r.name:frappe.db.get_value(ht.DT,r.name,cot_bu) for r in phieu}
        sql_list=frappe.db.sql_list
        def sql_pham_vi(query,*args,**kw):
            # CI chưa cài trường liên kết mới: dùng NULL cho cột chưa tồn tại.
            # Dữ liệu thử không gắn phiếu thu; các liên kết hoá đơn vẫn chạy SQL thật.
            if not frappe.db.has_column(ht.DT,'phieu_thu'):query=query.replace('h.phieu_thu','NULL')
            return sql_list(query,*args,**kw)
        with _policy(w,['HT'],scope=['HT']),_chi_mua_dem(), \
                _chi_mua_doc_rieng({ht.DT:[r.name for r in phieu]+[tron.name], 'Sales Invoice':[r.name for r in phieu]}), \
                patch.object(ncc,'_cong_ty_doc',return_value=tag+'-A'),patch.object(frappe.db,'sql_list',side_effect=sql_pham_vi):
            nen.la('SQL chỉ công ty A',set(ht._ma_doc_cong_ty(tag+'-A')) & {r.name for r in phieu+[tron]}, {tag+'-A'})
            kq=ht.ds()
            nen.la('danh sách đúng phiếu', [r['name'] for r in kq['ds']], [tag+'-A'])
            nen.la('che tài khoản khách',kq['ds'][0]['so_tk'],'')
            # Hai danh sách dùng SQL thật; trường quầy có thể chưa cài ở site thử.
            with patch.object(don_huy,'diem_cua_phieu',return_value='DIEM-THU'):
                nen.la('điểm tính ra, không ghi',don_huy._doc_ds_phieu(cong_ty=tag+"-A", chi_doc=True)['dong'][0]['diem_ban'],'DIEM-THU')
            _chi_mua_chan(ht.chi_tiet_ht,tag+'-B')
            _chi_mua_chan(ht.chi_tiet_ht,tron.name)
            _chi_mua_chan(ht.tu_choi,tag+'-A','Thử từ chối')
            _chi_mua_chan(ht.hoan_thanh,tag+'-A')
            _chi_mua_chan(ht.sinh_lai,tag+'-A')
        nen.la('không ghi bù', {r.name:frappe.db.get_value(ht.DT,r.name,cot_bu) for r in phieu}, before)


@nen.ca('B2b BT bench: bút toán giả đọc đúng công ty, mọi thao tác và gắn sao kê bị từ chối')
def thu_bt_san_pham():
    from vagabond import but_toan as bt, but_toan_sao_ke as bsk, ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-BT-'+frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag,[tag+'-A',tag+'-B'])
        for x in ['-A','-B']:
            _chi_mua_fixture('Journal Entry',tag+x,company=tag+x,posting_date=frappe.utils.nowdate(),
                              voucher_type='Journal Entry',docstatus=0,total_debit=100,total_credit=100,user_remark='TK-GIA-THU')
            _chi_mua_fixture('Account',tag+'-TK'+x,company=tag+x,account_name='Tài khoản thử',account_number='112',is_group=0)
            _chi_mua_fixture('Journal Entry Account',tag+'-DONG'+x,parent=tag+x,parenttype='Journal Entry',parentfield='accounts',
                              idx=1,account=tag+'-TK'+x,debit_in_account_currency=100,credit_in_account_currency=0)
        frappe.set_user(w['khac'])
        with _policy(w,['BT'],scope=['BT']),_chi_mua_dem(), \
                _chi_mua_doc_rieng({'Journal Entry':[tag+'-A',tag+'-B']}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'-A'):
            kq=bt.danh_sach()
            nen.la('chỉ bút toán công ty A',[r['name'] for r in kq['rows']],[tag+'-A'])
            nen.la('định khoản đọc thật',bt.xem_bt(tag+'-A')['dong'][0]['no'],100)
            _chi_mua_chan(bt.xem_bt,tag+'-B')
            for fn,args in [(bt.tao,([],)),(bt.ghi_so,(tag+'-A',)),(bt.huy,(tag+'-A',)),
                            (bsk.gan,(tag+'-A',tag+'-TK-A',[])),(bsk.bo_gan,(tag+'-A','GD-THU'))]:
                _chi_mua_chan(fn,*args)


@nen.ca('B2b SKCHO bench: sao kê giả đúng công ty, tổng thật, không gắn/gỡ/ghi sổ')
def thu_skcho_san_pham():
    from vagabond import sao_ke_cho as sk, tin_tai_chinh, but_toan as bt, but_toan_sao_ke as bsk, sao_ke_duyet as sd, ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-SKCHO-'+frappe.generate_hash(length=10)
        _chi_mua_danh_muc(tag,[tag+'-A',tag+'-B'])
        for x,t in [('-A',100),('-B',200)]:
            _chi_mua_fixture('Account',tag+'-TK'+x,company=tag+x,account_name='Tài khoản thử',account_number='112',is_group=0)
            _chi_mua_fixture('Bank Account',tag+'-BA'+x,company=tag+x,account=tag+'-TK'+x,is_company_account=1,
                              disabled=0,bank_account_no='TK-GIA-THU')
            _chi_mua_fixture('Bank Transaction',tag+'-GD'+x,bank_account=tag+'-BA'+x,date=frappe.utils.nowdate(),
                              docstatus=1,deposit=0,withdrawal=t,unallocated_amount=t,description='TK-GIA-THU')
        frappe.set_user(w['khac'])
        with _policy(w,['SKCHO'],scope=['SKCHO']),_chi_mua_dem(), \
                _chi_mua_doc_rieng({'Bank Account':[tag+'-BA-A',tag+'-BA-B']}), \
                patch.object(tin_tai_chinh,'_tk_cong_ty',return_value={tag+'-BA-A',tag+'-BA-B'}), \
                patch.object(ncc,'_cong_ty_doc',return_value=tag+'-A'):
            kq=sk.danh_sach()
            nen.la('chỉ sao kê A',[r['name'] for r in kq['rows']],[tag+'-GD-A'])
            nen.la('tổng công ty A',kq['tong']['ra'],100)
            nen.la('che nội dung có tài khoản',kq['rows'][0]['mo_ta'],'(nội dung chỉ Kế toán xem)')
            nen.la('bộ chọn đọc đúng dòng',sk.but_toan_cho(tag+'-GD-A')['con'],100)
            _chi_mua_chan(sk.but_toan_cho,tag+'-GD-B')
            for fn,args in [(bt.tao,([],)),(bt.ghi_so,(tag+'-JE',)),(bsk.gan,(tag+'-JE',tag+'-TK-A',[])),
                            (bsk.bo_gan,(tag+'-JE',tag+'-GD-A')),(sd.duyet_doi_tac,(tag+'-GD-A',))]:
                _chi_mua_chan(fn,*args)
        with _policy(w,[],scope=['SKCHO']):_chi_mua_chan(sk.danh_sach)
