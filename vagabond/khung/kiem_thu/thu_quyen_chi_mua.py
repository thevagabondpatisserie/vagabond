"""Nghiệm thu cửa đọc sản phẩm DUCHI, APPTT, DSTTNB, HDMUA và DCM."""
import copy
import json
import types
from contextlib import ExitStack, contextmanager
from pathlib import Path
from unittest.mock import patch

import frappe
from vagabond import du_chi, lich_du_chi, ho_so_tt, ncc
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import CU_12, _world
from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that


class Dong(dict):
    __setattr__ = dict.__setitem__

    def __getattr__(self, key):
        if key.startswith('__'):
            raise AttributeError(key)
        return self.get(key)

    def as_dict(self):
        return copy.deepcopy(dict(self))


def bi_chan(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except (frappe.PermissionError, frappe.ValidationError) as e:
        return type(e).__name__, str(e)
    raise AssertionError('Cửa ghi đã mở ' + fn.__name__)


def khop(dong, loc):
    for k, v in (loc or {}).items():
        a = dong.get(k)
        if isinstance(v, (list, tuple)):
            op, b = v
            if op == 'in' and a not in b:
                return False
            if op == 'not in' and a in b:
                return False
            if op == '!=' and a == b:
                return False
            if op == '>' and not a > b:
                return False
            if op == '>=' and not str(a) >= str(b):
                return False
        elif a != v:
            return False
    return True


@contextmanager
def du_lieu_duchi(mod):
    """SQL giả có hai công ty, lọc theo điều kiện thật do sản phẩm gửi xuống."""
    pi = [Dong(name='PI-THU-A', company='CT-THU-A', supplier='NCC-THU',
               supplier_name='Nhà cung cấp thử', posting_date='2026-08-01',
               bill_date='2026-08-01', outstanding_amount=100, docstatus=1, is_return=0),
          Dong(name='PI-THU-B', company='CT-THU-B', supplier='NCC-THU',
               supplier_name='Nhà cung cấp thử', posting_date='2026-08-01',
               bill_date='2026-08-01', outstanding_amount=200, docstatus=1, is_return=0)]
    calls = []

    def read(dt, **kw):
        calls.append((dt, copy.deepcopy(kw)))
        if dt == 'Purchase Invoice':
            return [copy.deepcopy(r) for r in pi if khop(r, kw.get('filters'))]
        return []

    with ExitStack() as st:
        st.enter_context(patch.object(frappe, 'get_all', side_effect=read))
        st.enter_context(patch.object(ncc, '_cong_ty_doc', return_value='CT-THU-A'))
        st.enter_context(patch.object(du_chi, 'ncc_can_tru_san', return_value=set()))
        st.enter_context(patch.object(du_chi, '_dang_giu', return_value={}))
        st.enter_context(patch.object(du_chi, 'so_ngay_no_cua', return_value={}))
        st.enter_context(patch.dict(mod.__dict__, {
            'so_du_kha_dung': lambda: dict(so_tien=1000, luc='', nguon='Thử'),
            '_phai_thu_hd': lambda: [], '_tre_thanh_toan': lambda: {},
            '_dot_dong': lambda **kw: [], '_app_song': lambda **kw: [],
            '_tay': lambda app: [], '_lich': lambda: [],
            '_da_co': lambda *a: set(), '_xem_so_du': lambda: False,
        }))
        yield calls


@ca('B2b DUCHI: tách cửa chặn thu trước dữ liệu, giữ vai ghi và bộ chọn')
def duchi_cua():
    mod = lich_du_chi
    with _world(scope=['DUCHI'], roles=['Accounts User']), patch.object(
            frappe, 'get_all', side_effect=AssertionError('đọc trước cửa')):
        loai, loi = bi_chan(mod.lich)
        assert loai == 'PermissionError' and loi == 'Bạn chưa được vào mục này.'
    with _world(['DUCHI'], scope=['DUCHI']), du_lieu_duchi(mod):
        kq = mod.lich()
        assert kq['tong'] > 0 and kq['quyen']['sua'] == 0
        for fn, args in ((du_chi.soan_lai, ()), (du_chi.chot, ('DOT-THU',)),
                         (du_chi.duyet, ('DOT-THU', 'fin')), (lich_du_chi.luu_muc, ())):
            bi_chan(fn, *args)
    with _world(scope=['DUCHI'], roles=['Purchase User']), patch.object(frappe, 'get_all', return_value=[]):
        assert lich_du_chi.chon_app() == []
        assert lich_du_chi.chon_hoa_don() == []


@ca('B2b DUCHI: chưa áp dụng hoặc ngoài bản 12 ô giữ kết quả, lỗi và truy vấn có dòng')
def duchi_nen():
    mod = lich_du_chi
    for scope in ([], CU_12):
        results = []
        for obj in (nen_cu(lich_du_chi, "lich"), mod):
            with _world(scope=scope, roles=['Accounts User']), du_lieu_duchi(obj) as calls:
                kq = obj.lich()
                assert kq['tong'] == 300
                results.append((kq, calls))
        assert results[0] == results[1]
        with _world(scope=scope):
            assert bi_chan(nen_cu(lich_du_chi, "lich").lich) == bi_chan(mod.lich)


@ca('B2b DUCHI: lọc nguồn trước cộng, chỉ nhận hoá đơn đúng công ty và bỏ khoản tay')
def duchi_pham_vi():
    mod = lich_du_chi
    with _world(['DUCHI'], scope=['DUCHI']), du_lieu_duchi(mod):
        kq = mod.lich()
        ma = {m['ma'] for g in kq['ngay'] for m in g['muc']}
        assert kq['tong'] == 100 and ma == {'PI-THU-A'}
        assert kq['chua_gom_nhap_tay'] == 1 and kq['lich_chi'] == []


@contextmanager
def du_lieu_apptt(mod):
    doc = Dong(name='APP-THU-A', loai='NCC', ngay='2026-08-01', trang_thai='Nhap',
               nha_cung_cap='NCC-THU', ten_ncc='Nhà cung cấp thử', tong_tien=100,
               stk_nhan='TK-GIA-THU', noi_dung_ck='Nội dung chuyển khoản thử',
               dong=[Dong(so_tien=100, noi_dung='Khoản thử', tep='FILE-THU-B')])
    f = Dong(name='FILE-THU-B', file_name='chung-tu-thu.pdf', file_url='/private/files/chung-tu-thu.pdf',
             is_private=1, file_size=4, attached_to_doctype='Vagabond Ho So TT', attached_to_name='APP-THU-B')
    calls = []

    def read(dt, **kw):
        calls.append((dt, copy.deepcopy(kw)))
        rows = [f] if dt == 'File' and khop(f, kw.get('filters')) else []
        return [r[kw['pluck']] for r in rows] if kw.get('pluck') else rows

    from vagabond import doi_chieu_app
    with ExitStack() as st:
        st.enter_context(patch.object(ncc, '_cong_ty_doc', return_value='CT-THU-A'))
        st.enter_context(patch.object(ho_so_tt, '_ma_doc_cong_ty', return_value=['APP-THU-A']))
        st.enter_context(patch.object(frappe.db, 'has_column', return_value=False, create=True))
        st.enter_context(patch.object(frappe, 'get_meta', return_value=types.SimpleNamespace(has_field=lambda key: False), create=True))
        st.enter_context(patch.object(frappe, 'has_permission', return_value=False, create=True))
        st.enter_context(patch.object(frappe, 'get_doc', return_value=doc))
        st.enter_context(patch.object(frappe, 'get_all', side_effect=read))
        st.enter_context(patch.object(doi_chieu_app, 'canh_bao_mo_lai', return_value={}))
        st.enter_context(patch.dict(mod.__dict__, {
            '_truong_hddt_pi': lambda: [], '_ten_nguoi': lambda x: '',
            '_hd_sau_cho_man': lambda d, **kw: [], '_phu_hd_sau': lambda d: {},
            '_unc_cho_man': lambda name: [],
            '_nguon_chi_cho_man': lambda d: {'ma': 'TK-CTY-GIA', 'so_tk': 'STK-CTY-GIA'},
        }))
        yield calls


@ca('B2b APPTT: cửa riêng chặn thu, thêm đọc che tài khoản và giữ cửa chi/duyệt/gửi')
def apptt_cua():
    mod = ho_so_tt
    with _world(scope=['APPTT'], roles=['Accounts User']), patch.object(
            frappe, 'get_doc', side_effect=AssertionError('đọc trước cửa')):
        assert bi_chan(mod.chi_tiet_apptt, 'APP-THU-A')[1] == 'Bạn chưa được vào mục này.'
    with _world(['APPTT'], scope=['APPTT']), du_lieu_apptt(mod):
        got = mod.chi_tiet_apptt('APP-THU-A')
        assert got['ho_so']['stk_nhan'] == '' and got['dong'][0]['so_tien'] == 100
        assert got['ho_so']['nguon_chi'] is None and 'STK-CTY-GIA' not in str(got)
        assert not any(got['quyen'].values())
        for fn, args in ((ho_so_tt.duyet, ('APP-THU-A', 'fin')),
                         (ho_so_tt.danh_dau_da_tra, ('APP-THU-A',)),
                         (ho_so_tt.gui_email_ncc, ('APP-THU-A',))):
            bi_chan(fn, *args)


@ca('B2b APPTT: nền có dòng/tệp giữ nguyên và lõi dùng chung không chịu cửa ô')
def apptt_nen():
    mod = ho_so_tt
    for scope in ([], CU_12):
        results = []
        for obj in (nen_cu(ho_so_tt, "chi_tiet"), mod):
            with _world(scope=scope, roles=['Accounts User']), du_lieu_apptt(obj) as calls:
                got = (obj.chi_tiet_apptt if obj is mod else obj.chi_tiet)('APP-THU-A')
                assert got['dong'][0]['tep_dong']
                results.append((got, calls))
        assert results[0] == results[1]
        with _world(scope=scope):
            assert bi_chan(ho_so_tt.chi_tiet, 'APP-THU-A') == bi_chan(mod.chi_tiet_apptt, 'APP-THU-A')
    with _world(scope=['APPTT'], roles=['Accounts User']), du_lieu_apptt(ho_so_tt):
        assert ho_so_tt.chi_tiet('APP-THU-A')['ho_so']['ma'] == 'APP-THU-A'


@ca('B2b APPTT: bỏ File ngoài quan hệ trước tên tệp và bytes PDF')
def apptt_tep():
    mod = ho_so_tt
    with _world(['APPTT'], scope=['APPTT']), du_lieu_apptt(mod) as calls:
        got = mod.chi_tiet_apptt('APP-THU-A')
        assert got['ho_so']['stk_nhan'] == ''
        assert got['dong'][0]['tep_dong'] == []
        assert not any('file_name' in kw.get('fields', []) for dt, kw in calls if dt == 'File')
        forged = dict(got, dong=[{'tep_dong': [{'file': 'FILE-THU-B', 'ten': 'khac.pdf'}]}])
        with patch.object(ho_so_tt, '_noi_tep', side_effect=AssertionError('đọc tệp ngoài tập')), \
                patch.object(ho_so_tt, '_anh_b64', side_effect=AssertionError('đọc ảnh ngoài tập')):
            assert ho_so_tt._gom_anh_ho_so(forged, hop_le=set()) == ([], [])
        with patch.object(frappe, 'get_all', return_value=[Dong(name='FILE-THU-A', file_name='dung.pdf', file_url='/private/files/dung.pdf', file_size=4)]):
            tep = ho_so_tt._ho_tep(['FILE-THU-B', 'FILE-THU-A'], hop_le={'FILE-THU-A'}, name='APP-THU-A')
            assert len(tep) == 1 and 'tai_tep_apptt?' in tep[0]['url']
            with patch.object(ho_so_tt, '_noi_tep', return_value=b'thu') as read, \
                    patch.object(ho_so_tt, '_pdf_ra_anh', return_value=['YW5o']):
                anh, hong = ho_so_tt._gom_anh_ho_so(dict(got, dong=[{'tep_dong': tep}]), hop_le={'FILE-THU-A'})
                assert len(anh) == 1 and not hong
                read.assert_called_once_with('FILE-THU-A')


@contextmanager
def du_lieu_dsttnb(mod):
    from vagabond import de_nghi_chi as dc
    phieu = Dong(name='TTNB-THU-A', company='CT-THU-A', nguoi_tao='lap@example.invalid',
                 loai_nghiep_vu=dc.NV_TAM_UNG, trang_thai=dc.TT_DA_CHI, tong_tien=100,
                 cac_khoan=[], so_tk='TK-GIA-THU', noi_dung_ck='')
    hoan = [Dong(name='HU-THU-A', company='CT-THU-A', thuoc_tam_ung=phieu.name,
                 tong_tien=10, trang_thai=dc.TT_DA_CHI),
            Dong(name='HU-THU-B', company='CT-THU-B', thuoc_tam_ung=phieu.name,
                 tong_tien=20, trang_thai=dc.TT_DA_CHI)]
    calls = []

    def read(dt, **kw):
        calls.append((dt, copy.deepcopy(kw)))
        return [copy.deepcopy(r) for r in hoan if khop(r, kw.get('filters'))] if dt == dc.DT else []

    with ExitStack() as st:
        st.enter_context(patch.object(frappe, 'get_doc', return_value=phieu))
        st.enter_context(patch.object(frappe.db, 'exists', return_value=True))
        st.enter_context(patch.object(frappe.db, 'count', return_value=0, create=True))
        st.enter_context(patch.object(frappe.db, 'has_column', return_value=False, create=True))
        st.enter_context(patch.object(frappe.db, 'sql', return_value=[]))
        st.enter_context(patch.object(frappe, 'get_all', side_effect=read))
        st.enter_context(patch.object(ncc, '_cong_ty_doc', return_value='CT-THU-A'))
        st.enter_context(patch.object(frappe.db, 'get_value', side_effect=lambda dt, name, fields='name', **kw: phieu.get(fields) if name == phieu.name else None))
        st.enter_context(patch.dict(mod.__dict__, {'_phieu_kiem_317': lambda *a, **kw: {},
                                                   '_phieu_chung_anh': lambda d, **kw: []}))
        yield phieu, calls


@ca('B2b DSTTNB: thêm đọc không ghi bù, che tài khoản, kiểm công ty cha và chặn duyệt')
@cua_ban_that()
def dsttnb_cua():
    from vagabond import de_nghi_chi as dc
    from vagabond import de_nghi_chi as mod
    with _world(scope=['DSTTNB'], roles=['Sales User']), patch.object(
            frappe, 'get_doc', side_effect=AssertionError('đọc trước cửa')):
        assert bi_chan(mod.chi_tiet_dsttnb, 'TTNB-THU-A')[1] == 'Bạn chưa được vào mục này.'
    with _world(['DSTTNB'], scope=['DSTTNB']), du_lieu_dsttnb(mod) as (phieu, _), \
            patch.object(frappe.db, 'set_value', side_effect=AssertionError('đọc ghi bù')):
        # Phiếu đã khớp bộ sao kê: mã giao dịch, tiền phân bổ nằm trong ô ẩn của phiếu (Codex PR 1163).
        phieu.vgb_bo_sao_ke = '{"phan": [{"gd": "ACC-BTN-THU-LO", "tien": 100}]}'
        got = mod.chi_tiet_dsttnb(phieu.name)
        assert 'ACC-BTN-THU-LO' not in json.dumps(got, default=str, ensure_ascii=False)
        assert got['so_tk'] == '' and got['noi_dung_ck'] == '' and got['tien'] == 100
        assert not any(got[k] for k in ('duoc_duyet_buoc_nay', 'gui_duoc', 'khop_duoc', 'huy_duoc'))
        bi_chan(dc.duyet, phieu.name)
        bi_chan(dc.gui_duyet, phieu.name)
        phieu.company = 'CT-THU-B'
        assert 'công ty' in bi_chan(mod.chi_tiet_dsttnb, phieu.name)[1]


@ca('B2b DSTTNB: nền giữ ghi bù cũ, lỗi và truy vấn; màn khác vẫn dùng cửa cũ')
@cua_ban_that()
def dsttnb_nen():
    from vagabond import de_nghi_chi as dc
    from vagabond import de_nghi_chi as mod
    for scope in ([], CU_12):
        results = []
        for obj in (nen_cu(dc, "chi_tiet"), mod):
            with _world(scope=scope, roles=['Accounts Manager', 'Sales User']), du_lieu_dsttnb(obj) as (phieu, calls), \
                    patch.object(frappe.db, 'set_value') as write:
                got = (obj.chi_tiet_dsttnb if obj is mod else obj.chi_tiet)(phieu.name)
                write.assert_called_once()
                results.append((got, calls, write.call_args))
        assert results[0] == results[1]
        with _world(scope=scope):
            assert bi_chan(dc.chi_tiet, 'TTNB-THU-A') == bi_chan(mod.chi_tiet_dsttnb, 'TTNB-THU-A')
    with _world(scope=['DSTTNB'], roles=['Accounts Manager', 'Sales User']), du_lieu_dsttnb(dc) as (phieu, _):
        assert dc.chi_tiet(phieu.name)['name'] == phieu.name


@ca('B2b DSTTNB: cấn trừ chỉ cộng phiếu hoàn cùng công ty')
@cua_ban_that()
def dsttnb_pham_vi():
    from vagabond import de_nghi_chi as mod
    with _world(['DSTTNB'], scope=['DSTTNB']), du_lieu_dsttnb(mod) as (phieu, _), \
            patch.object(frappe.db, 'set_value', side_effect=AssertionError('đọc ghi bù')):
        got = mod.chi_tiet_dsttnb(phieu.name)
        assert got['company'] == 'CT-THU-A' and got['so_tk'] == ''
        assert got['can_tru']['da_hoan_ung'] == 10
        assert {r['name'] for r in got['can_tru']['phieu_hoan']} == {'HU-THU-A'}


@contextmanager
def du_lieu_hdmua(mod):
    from vagabond import hoa_don_thu as thu
    hd = [Dong(name='PI-THU-A', company='CT-THU-A', supplier='NCC-THU',
               supplier_name='Nhà cung cấp thử', posting_date='2026-08-01', docstatus=1,
               grand_total=100, outstanding_amount=100, custom_minvoice_id='MI-THU-A'),
          Dong(name='PI-THU-B', company='CT-THU-B', supplier='NCC-THU',
               supplier_name='Nhà cung cấp thử', posting_date='2026-08-01', docstatus=1,
               grand_total=200, outstanding_amount=200)]
    # Cùng tên nhưng KHÁC loại chứng từ là hai quan hệ độc lập trong Frappe.
    # File này thuộc hoá đơn điện tử tên PI-THU-A, không thuộc Purchase Invoice PI-THU-A.
    f = Dong(name='FILE-THU-KHAC', attached_to_doctype=thu.DT_HD, attached_to_name='PI-THU-A',
             file_name='tep-khac-NCC.pdf', file_url='/private/files/tep-khac-NCC.pdf', creation='2026-08-02')
    calls = []

    def read(dt, **kw):
        calls.append((dt, copy.deepcopy(kw)))
        rows = hd if dt == 'Purchase Invoice' else [f] if dt == 'File' else []
        return [copy.deepcopy(r) for r in rows if khop(r, kw.get('filters'))]

    with ExitStack() as st:
        st.enter_context(patch.object(frappe, 'get_all', side_effect=read))
        st.enter_context(patch.object(mod.chung_tu, 'ds_da_bi_sua', return_value=set()))
        st.enter_context(patch.object(thu, '_moc', return_value={}))
        st.enter_context(patch.object(mod, '_o_minvoice', return_value=['custom_minvoice_id']))
        st.enter_context(patch.object(ncc, '_cong_ty_doc', return_value='CT-THU-A'))
        yield calls


@ca('B2b HDMUA: thêm đọc giới hạn tổng theo công ty, không mở kéo thư/XML')
def hdmua_cua():
    from vagabond import hoa_don_thu as thu, chu_ky_cqt
    from vagabond import ke_toan as mod
    with _world(scope=['HDMUA'], roles=['Accounts User']), patch.object(
            frappe, 'get_all', side_effect=AssertionError('đọc trước cửa')):
        assert bi_chan(mod.ds_hoa_don_mua)[1] == 'Bạn chưa được vào mục này.'
    with _world(['HDMUA'], scope=['HDMUA']), du_lieu_hdmua(mod), \
            patch.object(frappe.db, 'set_value', side_effect=AssertionError('đọc ghi dữ liệu')):
        got = mod.ds_hoa_don_mua()
        assert [r['name'] for r in got['hd']] == ['PI-THU-A'] and got['tong'] == 100
        assert got['hop_thu']['quyen'] == 0
        for fn, args in ((thu.doc_ngay, ()), (thu.quet_lai, ()), (chu_ky_cqt.tai_xml, ('PI-THU-A',))):
            bi_chan(fn, *args)


@ca('B2b HDMUA: nền có dòng giữ tổng, tệp, lỗi và truy vấn; bộ chọn ngoài ô giữ cũ')
def hdmua_nen():
    from vagabond import ke_toan
    from vagabond import ke_toan as mod
    for scope in ([], CU_12):
        results = []
        for obj in (nen_cu(ke_toan, "ds_hoa_don_mua"), mod):
            with _world(scope=scope, roles=['Accounts User']), du_lieu_hdmua(obj) as calls:
                got = obj.ds_hoa_don_mua()
                assert got['tong'] == 300 and got['hd'][0]['tep_pdf'] == ''
                results.append((got, calls))
        assert results[0] == results[1]
        with _world(scope=scope):
            assert bi_chan(ke_toan.ds_hoa_don_mua) == bi_chan(mod.ds_hoa_don_mua)
    with _world(scope=['HDMUA'], roles=['Purchase User']), patch.object(frappe, 'get_all', return_value=[]):
        assert lich_du_chi.chon_hoa_don() == []


@ca('B2b HDMUA: File cùng tên khác loại không bị ghép nhầm')
def hdmua_tep():
    from vagabond import ke_toan as mod
    with _world(['HDMUA'], scope=['HDMUA']), du_lieu_hdmua(mod) as calls:
        got = mod.ds_hoa_don_mua()
        assert got['tong'] == 100
        assert got['hd'][0]['tep_pdf'] == ''
        loc = next(k['filters'] for dt, k in calls if dt == 'File')
        assert loc['attached_to_name'] == ['in', ['PI-THU-A', 'MI-THU-A']]


@contextmanager
def du_lieu_dcm(mod):
    hd = Dong(name='PI-THU-A', company='CT-THU-A', supplier='NCC-THU', total=100, docstatus=0)
    pr = Dong(name='PR-THU-B', company='CT-THU-B', supplier='NCC-THU', docstatus=1)
    base = dict(item_code='NL-THU', item_name='Nguyên liệu thử', qty=1, uom='Gram',
                stock_uom='Gram', conversion_factor=1, stock_qty=1, idx=1)
    dong_hd = Dong(base, name='PII-THU', parent=hd.name, rate=100, amount=100, docstatus=0)
    dong_pr = Dong(base, name='PRI-THU', parent=pr.name, rate=200, amount=200, docstatus=1)
    calls = []

    def value(dt, name, fields='name', **kw):
        calls.append(('get_value', dt, name, fields, kw))
        d = hd if dt == 'Purchase Invoice' and name == hd.name else pr if dt == 'Purchase Receipt' and name == pr.name else {}
        if isinstance(fields, (list, tuple)):
            return Dong({k: d.get(k) for k in fields}) if kw.get('as_dict') else tuple(d.get(k) for k in fields)
        return d.get(fields)

    def read(dt, **kw):
        calls.append(('get_all', dt, copy.deepcopy(kw)))
        rows = [dong_hd] if dt == 'Purchase Invoice Item' else [dong_pr] if dt == 'Purchase Receipt Item' else []
        return [copy.deepcopy(r) for r in rows if khop(r, kw.get('filters'))]

    with ExitStack() as st:
        st.enter_context(patch.object(frappe.db, 'get_value', side_effect=value))
        st.enter_context(patch.object(frappe, 'get_all', side_effect=read))
        st.enter_context(patch.object(frappe.db, 'has_column', return_value=False, create=True))
        st.enter_context(patch.object(frappe, 'get_meta', return_value=types.SimpleNamespace(has_field=lambda key: False), create=True))
        st.enter_context(patch.object(ho_so_tt, '_cong_ty_chung_tu', return_value='CT-THU-A'))
        st.enter_context(patch.dict(mod.__dict__, {'_dieu_chinh': lambda name, **kw: {}, '_vuot_lech_gia_duoc': lambda: False}))
        st.enter_context(patch.object(ncc, '_cong_ty_doc', return_value='CT-THU-A'))
        st.enter_context(patch.object(mod, '_goi_y', return_value=([{'name': pr.name}], {})))
        yield hd, pr, calls


@ca('B2b DCM: thêm đọc hoá đơn đúng công ty, thu chặn trước đọc, cửa nối/ghi vẫn từ chối')
def dcm_cua():
    from vagabond import doi_chieu_mua as dc
    from vagabond import doi_chieu_mua as mod
    with _world(scope=['DCM'], roles=['Accounts User']), patch.object(
            frappe.db, 'get_value', side_effect=AssertionError('đọc trước cửa')):
        assert bi_chan(mod.so_sanh, 'PI-THU-A', [])[1] == 'Bạn chưa được vào mục này.'
    with _world(['DCM'], scope=['DCM']), du_lieu_dcm(mod) as (hd, pr, _):
        pr.company = hd.company
        got = mod.so_sanh(hd.name, [pr.name])
        assert got['dong'] and got['vuot_lech_gia_duoc'] == 0
        bi_chan(dc.noi_phieu, hd.name, [pr.name])
        bi_chan(dc.ghi_so_dieu_chinh, hd.name)
        hd.company = 'CT-THU-B'
        assert 'công ty' in bi_chan(mod.so_sanh, hd.name, [pr.name])[1]


@ca('B2b DCM: nền có dòng so sánh giữ kết quả/lỗi/truy vấn và lõi dùng chung')
def dcm_nen():
    from vagabond import doi_chieu_mua as dc
    from vagabond import doi_chieu_mua as mod
    for scope in ([], CU_12):
        results = []
        for obj in (nen_cu(dc, "so_sanh"), mod):
            with _world(scope=scope, roles=['Accounts User']), du_lieu_dcm(obj) as (hd, pr, calls):
                got = obj.so_sanh(hd.name, [pr.name])
                assert got['dong'] and got['tien_pnk'] == 200
                results.append((got, calls))
        assert results[0] == results[1]
        with _world(scope=scope):
            assert bi_chan(dc.so_sanh, 'PI-THU-A', []) == bi_chan(mod.so_sanh, 'PI-THU-A', [])
    with _world(scope=['DCM'], roles=['Accounts User']), du_lieu_dcm(dc) as (hd, pr, _):
        assert dc._kho_con_lai_tu_dong(hd.name, [Dong(item_code='NL-THU')], [pr.name])


@ca('B2b DCM: chặn phiếu khác công ty hoặc nhà cung cấp trước dòng hàng')
def dcm_pham_vi():
    from vagabond import doi_chieu_mua as mod
    with _world(['DCM'], scope=['DCM']), du_lieu_dcm(mod) as (hd, pr, calls):
        assert 'công ty' in bi_chan(mod.so_sanh, hd.name, [pr.name])[1]
        assert not any(c[0] == 'get_all' and c[1].endswith(' Item') for c in calls)
        pr.company = hd.company
        pr.supplier = 'NCC-KHAC'
        calls.clear()
        bi_chan(mod.so_sanh, hd.name, [pr.name])
        assert not any(c[0] == 'get_all' and c[1].endswith(' Item') for c in calls)
        pr.supplier = hd.supplier
        with patch.object(mod, '_goi_y', return_value=([], {})), patch.object(mod, '_dong_pnk', side_effect=AssertionError('đọc phiếu ngoài tập')):
            bi_chan(mod.so_sanh, hd.name, [pr.name])


@ca('B2b năm ô ngoài ảnh chụp: cửa thật chỉ đọc dấu một lần mỗi yêu cầu')
@cua_ban_that()
def dau_mot_lan():
    from vagabond import quyen_vao as q, quyen_hieu_luc as hl
    chinh_sach_that = q.doc_chinh_sach_hieu_luc
    from vagabond import de_nghi_chi, ke_toan, doi_chieu_mua
    cases = [(lich_du_chi, du_lieu_duchi, 'lich', ()),
             (ho_so_tt, du_lieu_apptt, 'chi_tiet_apptt', ('APP-THU-A',)),
             (ho_so_tt, du_lieu_apptt, 'chi_tiet', ('APP-THU-A',)),
             (de_nghi_chi, du_lieu_dsttnb, 'chi_tiet', ('TTNB-THU-A',)),
             (de_nghi_chi, du_lieu_dsttnb, 'ds_man', ()),
             (de_nghi_chi, du_lieu_dsttnb, 'chi_tiet_dsttnb', ('TTNB-THU-A',)),
             (ke_toan, du_lieu_hdmua, 'ds_hoa_don_mua', ()),
             (doi_chieu_mua, du_lieu_dcm, 'so_sanh', ('PI-THU-A', ['PR-THU-B']))]
    for mod, data, name, args in cases:
        for scope in ([], sorted(CU_12)):
            with _world(roles=['Accounts Manager', 'Sales User']), data(mod), \
                    patch.object(q, 'doc_chinh_sach_hieu_luc', new=chinh_sach_that), \
                    patch.object(frappe.local, '_vgb_b3a_dau', None, create=True), \
                    patch.object(hl, 'doc_ban', side_effect=AssertionError('đọc ảnh chụp ngoài phạm vi')):
                calls = []
                sql = frappe.db.sql

                def read(query, *a, **kw):
                    if 'tabSingles' in query:
                        calls.append(query)
                        return [(json.dumps(dict(da_tung_bat=bool(scope), the_he=1 if scope else 0,
                                                 ban='BAN-THU' if scope else '', pham_vi=scope)),)]
                    return sql(query, *a, **kw)

                with patch.object(frappe.db, 'sql', side_effect=read):
                    fn = getattr(mod, name)
                    one = fn(*args)
                    assert len(calls) == 1
                    assert fn(*args) == one and len(calls) == 1


@ca('B2b chi mua: năm ô đã công bố và có kiểm kê cửa sản phẩm')
def kiem_ke_san_pham():
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    declared = json.loads(Path(__file__).with_name('cua_doc_b2b1.json').read_text())
    for cell in ('DUCHI', 'APPTT', 'DSTTNB', 'HDMUA', 'DCM'):
        assert cell in O_THU_DUOC
        assert cell not in declared.get('ban_thu_chua_dat', {})
        assert declared['cua'][cell]


def nen_cu(mod, *ten):
    mau = json.loads(Path(__file__).with_name('mau_b2b_chi_mua.json').read_text())
    old = types.ModuleType('nen_cu_' + mod.__name__)
    old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(mau[mod.__name__.split('.')[-1]][fn] for fn in ten), old.__dict__)
    return old


@ca('B2b chi mua: chạy app thật, ẩn nút ghi, thu ô và giữ đường màn khác')
def man_san_pham():
    import subprocess
    subprocess.run(['node', str(Path(__file__).parent / 'hanh_vi/quyen_chi_mua.cjs')], check=True)


@ca('B2b APPTT: tập tệp xét đúng chứng từ, công ty và tải qua cửa hẹp')
def apptt_tai_tep():
    app = Dong(name='APP-THU-A', dong=[Dong(hoa_don='PI-THU-A', de_nghi_chi='DNC-THU-B')])
    files = [Dong(name='FILE-APP', attached_to_doctype='Vagabond Ho So TT', attached_to_name=app.name),
             Dong(name='FILE-PI', attached_to_doctype='Purchase Invoice', attached_to_name='PI-THU-A'),
             Dong(name='FILE-PR', attached_to_doctype='Purchase Receipt', attached_to_name='PR-THU-A'),
             Dong(name='FILE-SAI', attached_to_doctype='Vagabond De Nghi Chi', attached_to_name='DNC-THU-B'),
             Dong(name='FILE-PO-SAI', attached_to_doctype='Purchase Order', attached_to_name='PO-THU-B')]
    calls = []
    def read(dt, **kw):
        calls.append((dt, kw))
        if dt == 'Purchase Invoice Item':
            return [Dong(purchase_receipt='PR-THU-A', purchase_order='PO-THU-B')]
        assert dt == 'File' and kw.get('pluck') == 'name', 'tập hợp không đọc tên hay nội dung tệp'
        return [r.name for r in files if khop(r, kw.get('filters'))]
    def doc(dt, name):
        if dt == 'Vagabond Ho So TT': return app
        assert name in {'FILE-APP', 'FILE-PI', 'FILE-PR'}, 'đọc nội dung ngoài tập'
        return Dong(file_name='tep-thu.pdf', get_content=lambda: b'NOI-DUNG-THU')
    with _world(['APPTT'], scope=['APPTT']), patch.object(ncc, '_cong_ty_doc', return_value='CT-THU-A'), \
            patch.object(ho_so_tt, '_ma_doc_cong_ty', return_value=[app.name]), \
            patch.object(frappe.db, 'get_value', side_effect=lambda dt, name, *a, **kw: 'CT-THU-B' if name.endswith('-B') else 'CT-THU-A'), \
            patch.object(frappe, 'get_all', side_effect=read), patch.object(frappe, 'get_doc', side_effect=doc), \
            patch.object(frappe.local, 'response', {}, create=True):
        assert ho_so_tt._tap_tep_doc(app, 'CT-THU-A') == {'FILE-APP', 'FILE-PI', 'FILE-PR'}
        for name in ('FILE-SAI', 'FILE-PO-SAI'):
            bi_chan(ho_so_tt.tai_tep_apptt, app.name, name)
        ho_so_tt.tai_tep_apptt(app.name, 'FILE-PI')
        assert frappe.local.response['filecontent'] == b'NOI-DUNG-THU'
        assert not any(k['filters'].get('attached_to_name') in ('DNC-THU-B', 'PO-THU-B') for dt,k in calls if dt=='File')


@ca('B2b HDMUA: tải File đúng cặp, từ chối công ty khác trước metadata')
def hdmua_tai_tep():
    from vagabond import ke_toan as kt
    f = Dong(name='FILE-THU', attached_to_doctype='Purchase Invoice', attached_to_name='PI-THU-A',
             file_name='hoa-don-thu.pdf', get_content=lambda: b'PDF-THU')
    def read(dt, **kw):
        return [f] if dt == 'File' and khop(f, kw.get('filters')) else []
    def value(dt, name, field, **kw):
        return 'CT-THU-B' if name.endswith('-B') else 'CT-THU-A' if field == 'company' else None
    with _world(['HDMUA'], scope=['HDMUA']), patch.object(ncc, '_cong_ty_doc', return_value='CT-THU-A'), \
            patch.object(frappe.db, 'get_value', side_effect=value), patch.object(kt, '_o_minvoice', return_value=[]), \
            patch.object(frappe, 'get_all', side_effect=read) as ga, patch.object(frappe, 'get_doc', return_value=f), \
            patch.object(frappe.local, 'response', {}, create=True):
        bi_chan(kt.tai_tep_hdmua, 'PI-THU-B', 'pdf');ga.assert_not_called()
        kt.tai_tep_hdmua('PI-THU-A', 'pdf')
        assert frappe.local.response['filecontent'] == b'PDF-THU'
        f.attached_to_doctype = 'MInvoice Invoice'
        bi_chan(kt.tai_tep_hdmua, 'PI-THU-A', 'pdf')


@ca('B2b DSTTNB: hoàn ứng không trỏ tạm ứng công ty khác, ảnh trùng chỉ cùng công ty')
@cua_ban_that()
def dsttnb_hai_chieu():
    from vagabond import de_nghi_chi as dc
    chung_anh = dc._phieu_chung_anh
    with _world(['DSTTNB'], scope=['DSTTNB']), du_lieu_dsttnb(dc) as (p, calls):
        p.loai_nghiep_vu = 'Hoàn ứng'
        p.thuoc_tam_ung = 'TU-THU-B'
        got = dc.chi_tiet_dsttnb(p.name)
        assert got['can_tru'] is None and got['thuoc_tam_ung'] == ''
        p.cac_khoan = [Dong(tep='["/private/files/anh-thu.jpg"]')]
        rows = [Dong(name='DNC-A', company=p.company, trang_thai=dc.TT_DA_CHI, tong_tien=10),
                Dong(name='DNC-B', company='CT-THU-B', trang_thai=dc.TT_DA_CHI, tong_tien=20)]
        def read(dt, **kw):
            if dt == 'File':return [r.name for r in rows]
            return [r for r in rows if khop(r, kw.get('filters'))]
        with patch.object(dc, '_phieu_chung_anh', new=chung_anh), patch.object(frappe, 'get_all', side_effect=read):
            got = dc._phieu_chung_anh(p, cong_ty=p.company)
            assert [r['ma'] for r in got] == ['DNC-A']


@ca('B2b DCM: nguồn gợi ý thực lọc công ty trước đọc dòng phiếu')
def dcm_goi_y():
    from vagabond import chon_phieu_nhap as cp
    pr = [Dong(name='PR-A', supplier='NCC-THU', company='CT-THU-A', docstatus=1,is_return=0,per_billed=0),
          Dong(name='PR-B', supplier='NCC-THU', company='CT-THU-B', docstatus=1,is_return=0,per_billed=0)]
    calls = []
    def read(dt, **kw):
        calls.append((dt,kw))
        if dt=='Purchase Receipt':return [r for r in pr if khop(r,kw.get('filters'))]
        if dt=='Purchase Receipt Item':
            assert kw['filters']['parent'] == ['in',['PR-A']]
        return []
    with patch.object(frappe,'get_all',side_effect=read):
        assert cp.phieu_con_hang('NCC-THU',cong_ty='CT-THU-A') == {}
        assert any(dt=='Purchase Receipt Item' for dt,_ in calls)


@ca('B2b DUCHI: dòng đợt và hồ sơ được lọc trước cộng, lịch nhập tay không được đọc')
def duchi_nguon():
    with _world(['DUCHI'],scope=['DUCHI']), du_lieu_duchi(lich_du_chi), \
            patch.object(lich_du_chi,'_tay',side_effect=AssertionError('đọc nhập tay')), \
            patch.object(lich_du_chi,'_lich',side_effect=AssertionError('đọc lịch tháng')), \
            patch.object(lich_du_chi,'_dot_dong',return_value=[]) as dot, \
            patch.object(lich_du_chi,'_app_song',return_value=[]) as app:
        got=lich_du_chi.lich()
        dot.assert_called_once_with(cong_ty='CT-THU-A');app.assert_called_once_with(cong_ty='CT-THU-A')
        assert got['chua_gom_nhap_tay'] == 1


@ca('B2b APPTT: chạy SQL phạm vi thật với Bank Account, hoá đơn và hồ sơ trộn công ty')
def apptt_sql_pham_vi():
    import sqlite3
    db = sqlite3.connect(':memory:')
    schemas = {
        'Vagabond Ho So TT': 'name text, tk_chi text',
        'Bank Account': 'name text, account text',
        'Account': 'name text, company text',
        'Purchase Invoice': 'name text, company text',
        'Vagabond De Nghi Chi': 'name text, company text',
        'Vagabond Ho So TT Dong': 'parent text, hoa_don text, hoa_don_bo_sung text, de_nghi_chi text, tk_no text, tk_co text',
        'Vagabond Ho So TT HD Sau': 'parent text, hoa_don text',
    }
    for dt, cols in schemas.items(): db.execute('create table `tab' + dt + '` (' + cols + ')')
    db.executemany('insert into `tabAccount` values (?,?)',[('AC-A','CT-A'),('AC-B','CT-B')])
    db.executemany('insert into `tabBank Account` values (?,?)',[('BA-A','AC-A'),('BA-B','AC-B')])
    db.executemany('insert into `tabPurchase Invoice` values (?,?)',[('PI-A','CT-A'),('PI-B','CT-B')])
    db.executemany('insert into `tabVagabond Ho So TT` values (?,?)',[
        ('APP-A',''),('APP-BANK-A','BA-A'),('APP-BANK-B','BA-B'),('APP-PI-A',''),('APP-TRON','')])
    db.executemany('insert into `tabVagabond Ho So TT Dong` (parent,hoa_don) values (?,?)',[
        ('APP-PI-A','PI-A'),('APP-TRON','PI-A'),('APP-TRON','PI-B')])
    def sql(query, params, **kw):
        query=query.replace('%(ct)s',':ct').replace('%(mac_dinh)s',':mac_dinh')
        params=dict(params)
        ten=params.pop('ten',())
        if ten:
            query=query.replace('%(ten)s','('+','.join(':ten'+str(i) for i in range(len(ten)))+')')
            params.update({'ten'+str(i):v for i,v in enumerate(ten)})
        return [Dong(name=r[0]) for r in db.execute(query,params)]
    try:
        with _world(['APPTT'],scope=['APPTT']), patch.object(frappe.db,'sql',side_effect=sql), \
                patch.object(ho_so_tt,'_cong_ty_chung_tu',return_value='CT-A'):
            assert set(ho_so_tt._ma_doc_cong_ty('CT-A')) == {'APP-A','APP-BANK-A','APP-PI-A'}
            assert ho_so_tt._ma_doc_cong_ty('CT-A',['APP-BANK-A']) == ['APP-BANK-A']
            bi_chan(ho_so_tt._kiem_cong_ty_doc,'APP-TRON','CT-A')
    finally: db.close()


@ca('B2b DUCHI: nguồn dòng đợt giới hạn hoá đơn, đợt và hồ sơ trước phép cộng')
def duchi_dot_pham_vi():
    rows=[Dong(dot='DOT-A',hoa_don='PI-A',ho_so_app='',trang_thai='Nhap',so_tra=10),
          Dong(dot='DOT-TRON',hoa_don='PI-A',ho_so_app='',trang_thai='Nhap',so_tra=20),
          Dong(dot='DOT-A',hoa_don='PI-A',ho_so_app='APP-B',tt_app='Nhap',trang_thai='Nhap',so_tra=30)]
    def sql(query,args,**kw):
        assert ' and p.name in %s' in query and 'd.ho_so_app in %s' in query
        assert args[3:] == (('PI-A',),('DOT-A',),('APP-A',))
        return [r for r in rows if r.dot in args[4] and (not r.ho_so_app or r.ho_so_app in args[5])]
    with patch.object(frappe,'get_all',return_value=['PI-A']) as ga, \
            patch.object(du_chi,'_ma_dot_doc',return_value=['DOT-A']), \
            patch.object(ho_so_tt,'_ma_doc_cong_ty',return_value=['APP-A']), \
            patch.object(frappe.db,'sql',side_effect=sql):
        got=du_chi.dong_dot_giu(cong_ty='CT-A')
        assert sum(r['so_tra'] for r in got)==10
        assert ga.call_args.kwargs['filters']['company']=='CT-A'


@ca('B2b cửa APP cũ: thu mọi ô mới chặn; còn APPTT, DUCHI, TCCHO hoặc PAY vẫn giữ vai cũ')
def apptt_cua_cu():
    from vagabond import quyen_vao as q
    scope = ['APPTT', 'DUCHI', 'TCCHO', 'PAY']
    cases = [('danh_sach', '_doc_danh_sach', ()), ('xuat_excel', '_doc_xuat_excel', ()),
             ('chi_tiet', '_doc_chi_tiet', ('APP-THU-A',)),
             ('xuat_ho_so', '_doc_xuat_ho_so', ('APP-THU-A',)),
             ('xem_to_app', '_to_app_html', ('APP-THU-A',))]
    for name, core, args in cases:
        fn = getattr(ho_so_tt, name)
        with _world(scope=scope, roles=['Accounts User']), patch.object(
                ho_so_tt, core, side_effect=AssertionError('đọc trước cửa')):
            assert bi_chan(fn, *args) == ('PermissionError', 'Bạn chưa được vào mục này.')
        for cell in scope:
            with _world([cell], scope=scope, roles=['Accounts User']), patch.object(
                    ho_so_tt, core, return_value='Dòng thử') as read:
                assert fn(*args) == ({'html': 'Dòng thử'} if name == 'xem_to_app' else 'Dòng thử')
                read.assert_called_once()
            with _world([cell], scope=scope), patch.object(
                    ho_so_tt, core, side_effect=AssertionError('thêm ô mở vai cũ')):
                assert bi_chan(fn, *args)[0] == 'ValidationError'
        # False tường minh khác None/0: không tự thu ô khi chưa có quyết định.
        for pending in (None, 0):
            with _world(scope=scope, roles=['Accounts User']), patch.object(
                    q, 'duoc_vao', side_effect=lambda cell: pending if cell == 'TCCHO' else False), \
                    patch.object(ho_so_tt, core, return_value='Dòng thử'):
                assert fn(*args) == ({'html': 'Dòng thử'} if name == 'xem_to_app' else 'Dòng thử')


@ca('B2b cửa TTNB cũ: danh sách/Excel gác DSTTNB; chi tiết chung chỉ chặn khi thu mọi ô và vẫn đòi vai')
@cua_ban_that()
def dsttnb_cua_cu():
    from vagabond import de_nghi_chi as dc, quyen_vao as q
    for name, core in [('ds_man', '_doc_ds_man'), ('xuat_excel', '_doc_xuat_excel')]:
        fn = getattr(dc, name)
        with _world(scope=['DSTTNB'], roles=['Sales User']), patch.object(
                dc, core, side_effect=AssertionError('đọc trước cửa DSTTNB')):
            assert bi_chan(fn) == ('PermissionError', 'Bạn chưa được vào mục này.')
        with _world(['DSTTNB'], scope=['DSTTNB']), patch.object(
                dc, core, side_effect=AssertionError('thêm ô đọc dữ liệu cũ chưa che')):
            assert bi_chan(fn)[0] == 'ValidationError'
        with _world(['DSTTNB'], scope=['DSTTNB'], roles=['Sales User']), patch.object(
                dc, core, return_value={'dong': ['Dòng thử']}):
            assert fn() == {'dong': ['Dòng thử']}
    scope = ['APPTT', 'DUCHI', 'DSTTNB', 'DNC']
    with _world(scope=scope, roles=['Sales User']), patch.object(
            dc, '_doc_chi_tiet', side_effect=AssertionError('đọc trước cửa chung')):
        assert bi_chan(dc.chi_tiet, 'TTNB-THU-A') == ('PermissionError', 'Bạn chưa được vào mục này.')
    for cell in scope:
        with _world([cell], scope=scope, roles=['Sales User']), patch.object(
                dc, '_doc_chi_tiet', return_value={'name': 'TTNB-THU-A'}):
            assert dc.chi_tiet('TTNB-THU-A') == {'name': 'TTNB-THU-A'}
        with _world([cell], scope=scope), patch.object(
                dc, '_doc_chi_tiet', side_effect=AssertionError('thêm ô mở vai cũ')):
            assert bi_chan(dc.chi_tiet, 'TTNB-THU-A')[0] == 'ValidationError'
    for pending in (None, 0):
        with _world(scope=scope, roles=['Sales User']), patch.object(
                q, 'duoc_vao', side_effect=lambda cell: pending if cell == 'DNC' else False), \
                patch.object(dc, '_doc_chi_tiet', return_value={'name': 'TTNB-THU-A'}):
            assert dc.chi_tiet('TTNB-THU-A') == {'name': 'TTNB-THU-A'}


@ca('B2b cửa cũ giữ nền có dữ liệu, lỗi và truy vấn khi chưa bật hoặc ngoài ảnh chụp')
@cua_ban_that()
def cua_cu_nen():
    from vagabond import de_nghi_chi as dc
    for scope in ([], CU_12):
        for mod, fn, data, args in [(ho_so_tt, 'chi_tiet', du_lieu_apptt, ('APP-THU-A',)),
                                    (dc, 'chi_tiet', du_lieu_dsttnb, ('TTNB-THU-A',)),
                                    (dc, 'ds_man', du_lieu_dsttnb, ())]:
            got = []
            for obj in (nen_cu(mod, fn), mod):
                with _world(scope=scope, roles=['Accounts Manager', 'Sales User']), data(obj) as calls:
                    got.append((getattr(obj, fn)(*args), copy.deepcopy(calls)))
            if fn == 'ds_man':
                # v1418: phiếu thưởng rời Thanh toán nội bộ nên chip Đã cộng vào lương bỏ đi; mọi thứ khác giữ nguyên.
                chip = got[0][0]['chip_trang_thai']
                assert [c['k'] for c in chip].count('vao_luong') == 1
                got[0][0]['chip_trang_thai'] = [c for c in chip if c['k'] != 'vao_luong']
            assert got[0] == got[1], (mod.__name__, fn)
            with _world(scope=scope):
                assert bi_chan(getattr(nen_cu(mod, fn), fn), *args) == bi_chan(getattr(mod, fn), *args)
