"""Cửa hiệu lực: kiểm độc lập fallback và cấp đọc, không mạng."""
from contextlib import contextmanager
from unittest.mock import patch
from vagabond.khung.kiem_thu.nen import ca
from vagabond import quyen_vao as q

@contextmanager
def chinh_sach_thu(cs):
    with patch.object(q, 'doc_chinh_sach_hieu_luc', return_value=cs):
        yield

def _cs():
    return {'phien_ban': 1, 'nguoi': {'thu@example.invalid': {'bo_phan': 'Bếp thử', 'cap': 'nhan_vien', 'vai': [], 'hien_nay': []}}, 'dong': [{'bo_phan': 'Bếp thử', 'cap': 'nhan_vien', 'ma_o': 'CRMCD'}]}

@ca('B2a chưa hiệu lực: gọi nguyên cửa cũ và giữ nguyên lỗi')
def chua_hieu_luc():
    assert q.doc_chinh_sach_hieu_luc() is None
    goi = []

    def cu():
        goi.append(1)
        raise ValueError('Lỗi cũ')
    try:
        q.kiem_doc_o('CRMCD', cu)
    except ValueError as e:
        assert str(e) == 'Lỗi cũ'
    else:
        raise AssertionError('mất cửa cũ')
    assert goi == [1]

@ca('B2a thêm ô không cần vai đọc, bỏ ô không được đi tiếp bằng cửa vai cũ')
def them_bot():
    import frappe
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(_cs()):

        def cu():
            raise AssertionError('đã được ô nhưng vẫn buộc vai')
        q.kiem_doc_o('CRMCD', cu)
        assert not q.duoc_vao('CRMNHOM')
        assert not q.duoc_vao('KH')
        assert not q.duoc_vao('CRMCD', 'Guest')
        with patch.object(frappe, 'PermissionError', PermissionError, create=True), patch.object(frappe, 'throw', side_effect=PermissionError):
            try:
                q.kiem_doc_o('CRMNHOM', lambda : True)
            except PermissionError:
                pass
            else:
                raise AssertionError('vai cũ vượt cửa ô')
    assert q.doc_chinh_sach_hieu_luc() is None

@ca('B2a người bảo vệ giữ kiểm cũ, không biến thành quyền mọi thao tác')
def bao_ve():
    import frappe
    cs = _cs()
    cs['nguoi']['thu@example.invalid']['vai'] = ['System Manager']
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs):
        goi = []
        q.kiem_doc_o('CRMCD', lambda : goi.append('cũ'))
        assert goi == ['cũ']

@ca('B2a không có đường kích hoạt chính sách hoặc ghi vai trong nguồn mới')
def khong_bat():
    import ast
    from pathlib import Path
    tree = ast.parse(Path(q.__file__).read_text())
    reader = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'doc_chinh_sach_hieu_luc'))
    assert 'doc_dau' in ast.unparse(reader)
    assert not any(isinstance(n, ast.Return) and isinstance(n.value, ast.Dict) and not n.value.keys for n in ast.walk(reader))
    from vagabond import quyen_hieu_luc as h
    assert h.CHAN_AP_DUNG_CHO_NGUNG_CAP_BU is False  # Mẩu B hoàn tất chốt cấp bù; dịch vụ vẫn gác quyền và schema.
    assert not any((isinstance(n, ast.FunctionDef) and n.decorator_list for n in tree.body))
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute):
            assert n.attr not in ('add_roles', 'remove_roles', 'save', 'set_value')

@ca('B2a boot bảo vệ có chế độ, đổi người không giữ quyền người trước')
def boot():
    import frappe
    cs = _cs()
    for u in ['Administrator', 'thu@example.invalid']:
        cs['nguoi'].setdefault(u, {'vai': ['System Manager']})
        with patch.object(frappe.session, 'user', u), chinh_sach_thu(cs):
            k = {'o_trang_chu': {'ma': ['ACC', 'CRMNHOM']}}
            q.ghep_boot(k)
            assert k['o_trang_chu']['hieu_luc'] == 1
            if u != 'Administrator':
                assert k['o_trang_chu']['ma'] == ['ACC', 'CRMCD']
            else:
                assert k['o_trang_chu']['ma'] == ['ACC', 'CRMNHOM']

@ca('B2a hai bộ phận cộng, bớt thắng, không bộ phận không có ô riêng')
def phan_cong():
    import frappe
    cs = _cs()
    cs['phan_cong'] = {'thu@example.invalid': {'ngoai_le': [{'ma_o': 'CRMCD', 'cach': 'Bớt'}]}}
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs):
        assert not q.duoc_vao('CRMCD')
        cs['phan_cong'] = {}
        cs['nguoi']['thu@example.invalid']['bo_phan'] = ''
        assert not q.duoc_vao('CRMCD')

@ca('B2a so nền af3f49763d: 26 cửa nhân 14 gói và Guest, kết quả lỗi và truy vấn bằng nhau')
def so_nen():
    import ast, pathlib
    from contextlib import ExitStack
    import frappe, importlib, types
    from unittest.mock import patch
    mods = ['co_hoi', 'crm', 'mau_zalo', 'zalo_kich_ban', 'quang_cao_meta', 'quang_cao_meta_gio', 'grab_lai', 'grab_qc', 'giam_gia_app', 'goi_y_mua']
    from vagabond.khung.kiem_thu.thu_phan_quyen_a_1113 import _goi
    roles_to_check = [[]] + [g['vai'] for g in _goi()]
    passed = 0
    failures = []
    for m in mods:
        path = 'vagabond/' + m + '.py'
        new = importlib.import_module('vagabond.' + m)
        import json
        fixture = json.loads(pathlib.Path(__file__).with_name('mau_quyen_vao_b2a.json').read_text())[m]
        old = '\n\n'.join(fixture.values())
        pathlib.Path('/tmp/b2-main-' + m + '.py').write_text(old)
        base = types.ModuleType('vagabond._base_' + m)
        base.__dict__.update(new.__dict__)
        exec(compile(old, '/tmp/b2-main-' + m + '.py', 'exec'), base.__dict__)
        names = []
        for n in ast.parse(pathlib.Path(path).read_text()).body:
            if isinstance(n, ast.FunctionDef) and n.decorator_list and ('kiem_doc_o(' in ast.unparse(n)) and (n.name in fixture):
                names.append(n.name)
        for name in names:
            for roles in roles_to_check:
                outcomes = []
                for obj in [base, new]:
                    queries = []

                    def sql(*a, **k):
                        queries.append(('sql', a, k))
                        return []

                    def all_(*a, **k):
                        queries.append(('all', a, k))
                        return []
                    with ExitStack() as stack:
                        stack.enter_context(patch.object(frappe, 'get_roles', return_value=roles))
                        stack.enter_context(patch.object(frappe.session, 'user', 'thu@example.invalid' if roles else 'Guest'))
                        stack.enter_context(patch.object(frappe, 'PermissionError', PermissionError, create=True))
                        def throw(msg, cls=None, **kw): raise (cls or frappe.ValidationError)(msg)
                        stack.enter_context(patch.object(frappe, 'throw', side_effect=throw))
                        meta = types.SimpleNamespace(fields=[], has_field=lambda key: False, get_valid_columns=lambda: [])
                        stack.enter_context(patch.object(frappe, 'get_meta', return_value=meta, create=True))
                        import sys
                        password = types.ModuleType('frappe.utils.password')
                        password.get_decrypted_password = lambda *a, **k: ''
                        stack.enter_context(patch.dict(sys.modules, {'frappe.utils.password':password}))
                        # Rìa nhà cung cấp giả, không thay cửa quyền hoặc lõi SQL.
                        if m == 'quang_cao_meta':
                            stack.enter_context(patch.dict(obj.__dict__, {'co_nhom_nhan': lambda: False}))
                        if m == 'mau_zalo':
                            stack.enter_context(patch.dict(obj.__dict__, {'_mau_nho': lambda *a: ([],True,''), '_doc_mau': lambda *a: {'ok':0,'loi':'Lỗi mẫu giả'}}))
                        if m == 'zalo_kich_ban':
                            stack.enter_context(patch.dict(obj.__dict__, {'_han_muc': lambda: None}))
                        if m == 'giam_gia_app':
                            import datetime
                            stack.enter_context(patch.dict(obj.__dict__, {'_b': lambda: types.SimpleNamespace(_hom_nay=lambda: datetime.date(2026,8,15))}))
                        stack.enter_context(patch.object(frappe.db, 'sql', side_effect=sql))
                        stack.enter_context(patch.object(frappe, 'get_all', side_effect=all_))
                        for key in ('get_value', 'exists', 'count', 'get_single_value'):
                            def trace(*a, _key=key, **k):
                                queries.append((_key, a, k))
                                if a and a[0] == 'Vagabond Kich Ban Zalo':
                                    if _key == 'exists': return True
                                    if _key == 'get_value': return dict(ma=a[1],bat=0,ma_mau='',so_ngay=7,nhac_lai_ngay=0,ctkm=None)
                                return 0 if _key == 'count' else None
                            stack.enter_context(patch.object(frappe.db, key, side_effect=trace, create=True))
                        try:
                            res = getattr(obj, name)(**({'ngay':'2026-12-28'} if name == 'chi_tiet_ngay' else {}))
                            out = ('ok', res)
                        except Exception as e:
                            out = (type(e).__name__, str(e))
                    if out[0] not in ('ok','ValidationError','PermissionError'):
                        failures.append((m,name,roles,'Lỗi fixture',out))
                    outcomes.append((out, queries))
                if outcomes[0] == outcomes[1]:
                    passed += 1
                else:
                    failures.append((m, name, roles, outcomes))
    print('BASELINE', passed, 'đạt;', len(failures), 'hỏng')
    for row in failures:
        print(str(row)[:800])
    assert not failures

@ca('B2a hành vi nguyên app: chỉ đọc, từ chối, và hai đường danh sách')
def hanh_vi():
    import subprocess
    subprocess.run(['node', 'vagabond/khung/kiem_thu/gia_lap_trang.js', '--quyen-vao-b2a'], check=True)

@ca('B2a hồ sơ cuộc gọi kiểm đúng người, nhánh và chiến dịch trước đọc khách')
def ho_so_goi():
    import frappe
    from vagabond import crm
    import types
    row = types.SimpleNamespace(sales='thu@example.invalid', nhanh='Nhận', khach='KH-THU', chien_dich='CD-THU')
    cs = _cs()
    cs['dong'][0]['ma_o'] = 'CRMGOI'
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs), patch.object(crm, '_khach_dong', return_value=row), patch.object(frappe.db, 'get_value', return_value='Đang chạy'), patch.object(crm, '_doc_ho_so_crm', return_value={'ten': 'Khách thử'}) as doc:
        assert crm.ho_so_goi('DONG-THU') == {'ten': 'Khách thử'}
        doc.assert_called_once_with('KH-THU', 0)
        row.sales = 'khac@example.invalid'
        with patch.object(frappe, 'PermissionError', PermissionError, create=True), patch.object(frappe, 'throw', side_effect=PermissionError):
            try:
                crm.ho_so_goi('DONG-THU')
            except PermissionError:
                pass
            else:
                raise AssertionError('đọc người khác')
        assert doc.call_count == 1


@ca('B2a Zalo active chỉ đọc: không dựng cấu hình hoặc commit')
def zalo_chi_doc():
    import datetime
    import frappe
    from vagabond import zalo_kich_ban as z
    cs = _cs(); cs['dong'][0]['ma_o'] = 'CRMZL'
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs), patch.object(z, '_dam_bao') as dung, patch.object(frappe.db, 'commit') as commit, patch.object(z, '_bay_gio', return_value=datetime.datetime(2026,12,28)), patch.object(z, '_the', return_value={}), patch.object(z, '_cau_hinh', return_value=None), patch.object(z, '_han_muc', return_value=None), patch.object(frappe.db, 'sql', return_value=[]), patch.object(frappe, 'get_all', return_value=[]):
        z.ds_kich_ban()
        dung.assert_not_called(); commit.assert_not_called()


@ca('B2a danh sách Hiệu quả ép đã chốt, không lấy tham số client nới danh sách')
def hieu_qua():
    import frappe
    from vagabond import crm
    cs = _cs(); cs['dong'][0]['ma_o'] = 'CRMHQ'
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs), patch.object(crm, '_ds_chien_dich', return_value={'ds':[]}) as doc:
        crm.ds_chien_dich_hieu_qua()
        assert doc.call_args.args[2] == 1


@ca('B2a Guest vẫn lấy gợi ý giỏ hàng khi MONDK bị thu')
def guest():
    import frappe
    from vagabond import goi_y_mua as g
    with patch.object(frappe.session, 'user', 'Guest'), chinh_sach_thu(_cs()), patch.object(g, 'cai_dat', return_value={'bat_gio':0,'toi_da':3,'thanh_mien_phi':0}):
        assert g.goi_y_dat_truoc() == {'bat':0,'toi_da':3,'thanh_mien_phi':0,'mon':[]}


def kiem_ma_co_dinh(src):
    import ast
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'kiem_doc_o':
            assert isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)


@ca('B2a mọi cửa nghiệp vụ dùng mã ô cố định, không lấy từ client')
def ma_co_dinh():
    from pathlib import Path
    for mod in ('crm','co_hoi','mau_zalo','zalo_kich_ban','grab_lai','grab_qc','giam_gia_app','goi_y_mua','quang_cao_meta','quang_cao_meta_gio','meta_tru_the'):
        kiem_ma_co_dinh(Path('vagabond/'+mod+'.py').read_text())


# Mọi cửa riêng, kể cả tab, phân trang và hồ sơ hẹp. Không suy danh sách
# mong đợi từ mã đang kiểm: thiếu một cửa phải làm ca đỏ.
CUA_DOC = {
    'HOMNAY': [('co_hoi', 'hom_nay')],
    'CRMGOI': [('crm', 'ds_goi_cua_toi'), ('crm', 'ho_so_goi')],
    'CRMNHOM': [('crm', 'nhom_khach'), ('crm', 'ds_khach_loc'), ('crm', 'ho_so_nhom')],
    'CRMDY': [('crm', 'so_dong_y'), ('crm', 'ho_so_dong_y')],
    'CRMCD': [('crm', 'ds_sales'), ('crm', 'ds_ctkm_ma'), ('crm', 'ds_chien_dich'), ('crm', 'doc_chien_dich'), ('crm', 'bo_loc_cho_chien_dich')],
    'CRMHQ': [('crm', 'ds_chien_dich_hieu_qua'), ('crm', 'hieu_qua_chien_dich')],
    'CRMZL': [('zalo_kich_ban', 'ds_kich_ban'), ('zalo_kich_ban', 'ds_tin'), ('crm', 'ho_so_tin')],
    'MAUZL': [('mau_zalo', 'ds'), ('mau_zalo', 'xem'), ('mau_zalo', 'doc_ban')],
    'QCMETA': [('meta_tru_the', 'danh_sach_qc'), ('meta_tru_the', 'xem_qc'), ('meta_tru_the', 'tai_bien_lai_qc'), ('quang_cao_meta', 'tong_quan'), ('quang_cao_meta', 'chi_tiet_ngay'), ('quang_cao_meta_gio', 'tong_hop')],
    'GRABLAI': [('grab_lai', 'lai_grab'), ('grab_qc', 'ds_nhap')],
    'GIAMGIA': [('giam_gia_app', 'de_xuat'), ('giam_gia_app', 'danh_sach'), ('giam_gia_app', 'chi_tiet')],
    'MONDK': [('goi_y_mua', 'man_hinh'), ('goi_y_mua', 'danh_muc'), ('goi_y_mua', 'duoi_muc_giu'), ('goi_y_mua', 'bao_cao_goi_y')],
}


def _tu_choi(fn):
    import frappe
    try:
        fn()
    except frappe.PermissionError as e:
        assert str(e) == 'Bạn chưa được vào mục này.'
    else:
        raise AssertionError('Cửa đọc đã bỏ vẫn mở')


@ca('B2a 36 cửa: giữ vai đọc nhưng bỏ ô, chặn trước SQL và trước lớp lấy dữ liệu')
def tat_ca_cua():
    import importlib
    import frappe
    from contextlib import ExitStack
    cs = _cs(); cs['dong'] = []
    from vagabond.khung.kiem_thu.thu_quyen_b2b1 import CUA
    assert set(CUA_DOC) | set(CUA) | {'BGDB','CDCN','CDDB','CDHT','CDKHO','CDKS','CDMI','CDMU','CDPT','CDQQ','CDSE','CDSP','CDTDH','CDTK','CDTL','CDWEB','CDZRDS','NHAPSK','TD','KPI','KPICD','NSNV','NSMOI','NSCD','NSDY','NSXL','NSCV','NSBC','NSCDC','NSQ','NSBAO','NSBD','PO','KHSX','INGIAY','BILLBEP','CTBOM','DXCT','TIEC','GOMMUA','KHMUA','STOCK','NHANDC','NBANH','XKH','XKNB','XKPV','XKD','XKTRA','XKSI','TONCHANG','EVSAP','EVT','QLDT','DDT','TQV','DATBAN','BTM','KM','GMBQR','KH','KSK','VD','CPX','OTP','TDW','DGQ','KBM','BSI','BSIKH','HDG','DSCK','DSCOD','PHIAPP','CBTT','PHHUY'} == q.O_THU_DUOC
    assert sum(map(len, CUA_DOC.values())) == 36
    with ExitStack() as s:
        s.enter_context(patch.object(frappe.session, 'user', 'thu@example.invalid'))
        s.enter_context(chinh_sach_thu(cs))
        s.enter_context(patch.object(frappe, 'get_roles', return_value=['Sales Manager', 'Marketing', 'Accounts User']))
        s.enter_context(patch.object(frappe, 'PermissionError', PermissionError, create=True))
        def throw(msg, cls=None): raise (cls or ValueError)(msg)
        s.enter_context(patch.object(frappe, 'throw', side_effect=throw))
        for attr in ('sql', 'get_value', 'exists', 'count'):
            s.enter_context(patch.object(frappe.db, attr, side_effect=AssertionError('Đọc DB trước cửa'), create=True))
        s.enter_context(patch.object(frappe, 'get_all', side_effect=AssertionError('Đọc dữ liệu trước cửa')))
        for ds in CUA_DOC.values():
            for mod, name in ds:
                fn = getattr(importlib.import_module('vagabond.' + mod), name)
                args = {'ngay':'2026-12-28'} if name == 'chi_tiet_ngay' else {}
                _tu_choi(lambda: fn(**args))


@ca('B2a cấp riêng từng bộ phận, các cặp ô độc lập và đổi phiên bản không giữ allow cũ')
def phien_ban_va_cap():
    import frappe
    cs = _cs()
    cs['dong'] += [{'bo_phan':'Quầy thử','cap':'ql_bo_phan','ma_o':'GIAMGIA'},
                   {'bo_phan':'Quầy thử','cap':'nhan_vien','ma_o':'GRABLAI'}]
    cs['phan_cong'] = {'thu@example.invalid':{'kiem_nhiem':[{'bo_phan':'Quầy thử','cap':'nhan_vien'}]}}
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs):
        assert q.duoc_vao('GRABLAI') and q.duoc_vao('CRMCD')
        for ma in ['GIAMGIA','CRMHQ','CRMNHOM']:
            assert not q.duoc_vao(ma)
        cs['phien_ban'] = 2; cs['dong'] = []
        assert not q.duoc_vao('CRMCD') and not q.duoc_vao('GRABLAI')
    with patch.object(q, 'doc_chinh_sach_hieu_luc', side_effect=RuntimeError('Nguồn lỗi')):
        try: q.kiem_doc_o('CRMCD', lambda: (_ for _ in ()).throw(AssertionError('lùi quyền cũ')))
        except RuntimeError: pass
        else: raise AssertionError('Nuốt lỗi nguồn hiệu lực')


@ca('B2a hồ sơ nhóm kiểm khách trong bộ lọc; sổ và tin chỉ lấy khách từ dòng máy chủ')
def ho_so_hep():
    import frappe
    from vagabond import crm
    from types import SimpleNamespace
    cs = _cs(); cs['dong'] = [{'bo_phan':'Bếp thử','cap':'nhan_vien','ma_o':m} for m in ['CRMNHOM','CRMDY','CRMZL']]
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs), patch.object(crm, '_doc_ho_so_crm', return_value={'ten':'Khách thử'}) as doc:
        with patch.object(frappe.db, 'sql', return_value=[['KH-THU']]) as sql:
            crm.ho_so_nhom('KH-THU', {'nhom':['Mới']}, 20)
            assert sql.call_args.args[1][-1] == 'KH-THU'
            assert 'KH-THU' not in sql.call_args.args[0]  # tham số, không nối SQL
            doc.assert_called_with('KH-THU', 20)
        with patch.object(frappe.db, 'sql', return_value=[]), patch.object(frappe, 'PermissionError', PermissionError, create=True), patch.object(frappe, 'throw', side_effect=PermissionError('Bạn chưa được vào mục này.')):
            before = doc.call_count
            _tu_choi(lambda: crm.ho_so_nhom('KH-NGOAI', {}))
            assert doc.call_count == before
        with patch.object(frappe.db, 'get_value', return_value=SimpleNamespace(khach='KH-TU-DONG')):
            crm.ho_so_dong_y('SO-THU'); doc.assert_called_with('KH-TU-DONG', 0)
            crm.ho_so_tin('TIN-THU', 40); doc.assert_called_with('KH-TU-DONG', 40)


@ca('B2a thêm đủ 12 ô không mở cửa ghi, gửi tin hay quyền thao tác cũ')
def khong_mo_ghi():
    import importlib
    import frappe
    cs = _cs(); cs['dong'] = [{'bo_phan':'Bếp thử','cap':'nhan_vien','ma_o':m} for m in q.O_THU_DUOC]
    ghi = [('crm','luu_chien_dich'), ('crm','duyet_kich_ban'), ('crm','chot_chien_dich'),
           ('crm','ghi_lien_he'), ('crm','ghi_dong_y'), ('crm','ghi_ket_qua'), ('crm','luu_bo_loc'),
           ('zalo_kich_ban','luu_kich_ban'), ('mau_zalo','luu_ban'), ('mau_zalo','gui_thu'),
           ('goi_y_mua','doi_nhieu'), ('goi_y_mua','luu_cap'), ('goi_y_mua','luu_cai_dat'),
           ('goi_y_mua','dat_muc_giu'), ('giam_gia_app','duyet')]
    class ChanVai(Exception): pass
    def throw(msg, *args, **kwargs): raise ChanVai(msg)
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs), patch.object(frappe, 'get_roles', return_value=[]), patch.object(frappe, 'PermissionError', PermissionError, create=True), patch.object(frappe, 'throw', side_effect=throw):
        for mod, name in ghi:
            fn = getattr(importlib.import_module('vagabond.'+mod), name)
            try: fn()
            except ChanVai as e:
                assert 'chưa' in str(e).lower() or 'quyền' in str(e).lower() or 'chỉ' in str(e).lower(), (mod,name,str(e))
            else: raise AssertionError('Ô đọc mở ghi: '+mod+'.'+name)


@ca('B2a đọc bản mẫu khi chưa hiệu lực giữ cửa vai mo_ban, bộ chọn chỉ trả nhóm và bộ lọc')
def cua_moi():
    import frappe
    from vagabond import crm, mau_zalo as m
    with patch.object(m, '_quyen', side_effect=ValueError('Vai cũ')) as guard:
        for fn in (m.doc_ban, m.mo_ban):
            try: fn('BAN-THU')
            except ValueError as e: assert str(e) == 'Vai cũ'
            else: raise AssertionError('Bỏ kiểm vai lập')
            assert guard.call_args.args == (False,)
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(_cs()), patch.object(crm, '_ds_bo_loc', return_value=[]), patch.object(crm, '_doc_nhom_khach', side_effect=AssertionError('Đọc số khách ngoài ô')):
        r = crm.bo_loc_cho_chien_dich()
        assert set(r) == {'bo_loc','nhom'}
        assert all(set(n) == {'nhom'} for n in r['nhom'])


@ca('B2a metadata B1 lấy đúng 12 ô đã gắn, bốn ô còn lại không được khai thu')
def danh_muc_b1():
    from vagabond import quyen_bo_phan as b1
    ds = b1._catalogue()['o']
    assert {o['ma'] for o in ds if o['thu_duoc']} == q.O_THU_DUOC
    assert not ({'BAIDANG','TIMSI','KHMKT','BRIEF'} & q.O_THU_DUOC)


@ca('B2a ghi Chiến dịch hợp lệ không gọi ngược cửa đọc bị thu; inactive giữ đường trả cũ')
def ghi_khong_qua_cua_doc():
    import frappe
    from vagabond import crm
    class Doc(dict):
        __getattr__ = dict.get
        __setattr__ = dict.__setitem__
        def set(self, k, v): self[k] = v
        def append(self, k, v): self[k].append(v)
    doc = Doc(name='CD-THU', trang_thai='Nháp', modified='2026-12-28 10:00:00',
              kich_ban='Nội dung cuộc gọi giả để kiểm quyền', kich_ban_duyet=0, sales=[], mon=[])
    cs = _cs(); cs['dong'] = []
    with patch.object(frappe.session,'user','thu@example.invalid'), chinh_sach_thu(cs), patch.object(frappe,'PermissionError',PermissionError,create=True), patch.object(frappe,'get_roles',return_value=['Sales Manager']), patch.object(crm,'_cd',return_value=doc), patch.object(crm,'_luu_cd') as save, patch.object(crm,'_doc_chien_dich',return_value={'name':doc.name}) as read:
        assert not q.duoc_vao('CRMCD')
        r = crm.luu_chien_dich({'name':doc.name, 'ten':'Chiến dịch thử', 'modified':doc.modified,
                               'loc':{}, 'kich_ban':doc.kich_ban})
        assert r == {'name':doc.name}
        save.assert_called_once_with(doc)
        read.assert_called_once_with(doc.name)
    with patch.object(crm,'doc_chien_dich',side_effect=ValueError('Lỗi đọc cũ')) as old:
        try: crm._tra_chien_dich_sau_ghi(doc.name)
        except ValueError as e: assert str(e) == 'Lỗi đọc cũ'
        else: raise AssertionError('Mất lỗi cũ khi chưa hiệu lực')
        old.assert_called_once_with(doc.name)


@ca('B2a HTML chưa hiệu lực: 12 màn x 3 nhóm vai x rỗng/lỗi bằng nền af3f49763d')
def html_chua_hieu_luc():
    import re
    import subprocess
    import json
    from pathlib import Path
    p = Path(__file__).parent
    r = subprocess.run(['node', str(p / 'hanh_vi/quyen_vao_html_b2a.cjs')], capture_output=True, text=True, check=True)
    # Chip Chọn nhiều (v1168) đứng cuối hàng chip lọc ở mọi màn, không liên quan quyền: bỏ ra rồi so với nền.
    ra = re.sub(r'<button[^<>]*data-locnhieu.*?</button>', '', r.stdout)
    # Số đếm trên chip bọc trong <span> (v1168), chữ người xem thấy không đổi.
    ra = re.sub(r' <span>([\d.]+)</span>(?=</(?:button|span)>)', r' \1', ra)
    assert json.loads(ra) == json.loads((p / 'mau_html_b2a.json').read_text())

@ca('B2a thu Quảng cáo Meta chặn cả Trừ thẻ trước khi đọc dữ liệu')
def tru_the_bi_thu():
    import frappe
    from vagabond import meta_tru_the as m
    cs = _cs(); cs['dong'] = []
    def throw(msg, cls=None, **kw):
        raise PermissionError(msg)
    with patch.object(frappe.session, 'user', 'thu@example.invalid'), chinh_sach_thu(cs), patch.object(frappe, 'get_roles', return_value=['Marketing']), patch.object(frappe, 'PermissionError', PermissionError, create=True), patch.object(frappe, 'throw', side_effect=throw), patch.object(frappe, 'get_all', side_effect=AssertionError('Đã đọc dữ liệu khi ô bị thu')):
        try:
            m.danh_sach('2026-12-01', '2026-12-28')
        except PermissionError as e:
            assert 'Bạn chưa được vào mục này.' in str(e)
        else:
            raise AssertionError('Trừ thẻ bỏ lọt cửa')


def _kiem_ke_cua(env=None):
    import json, subprocess
    from pathlib import Path
    p = Path(__file__).parent
    actual = json.loads(subprocess.run(['node', str(p / 'quet_cua_b2a.cjs')],
                        capture_output=True, text=True, check=True, env=env).stdout)
    declared = json.loads((p / 'cua_doc_b2a.json').read_text())
    assert set(actual) == set(declared['man'])
    seen = set()
    for screen, got in actual.items():
        expected = declared['man'][screen]
        assert sorted(got['apis']) == expected['api'], (screen, set(got['apis']) ^ set(expected['api']))
        assert got['unknown'] == expected['dong'], (screen, 'Lời gọi động chưa rà')
        assert got['indirect'] == expected['qua_ham'], (screen, 'Đối số qua helper chưa rà')
        assert all(f in declared['goi_dong'] for f, _ in got['unknown'])
        seen.update(got['apis'])
    assert seen == set(declared['api'])
    import ast
    for api, row in declared['api'].items():
        assert row['loai'] in ('cua', 'doc_chung', 'thao_tac', 'ha_tang') and len(row['ly_do']) > 25, api
        if row['loai'] != 'cua':
            continue
        mod, fn = api.rsplit('.', 1)
        source = Path(mod.replace('.', '/') + '.py').read_text()
        node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == fn)
        text = ast.get_source_segment(source, node)
        assert any(guard in text for guard in ('kiem_doc_o(', '_kiem_doc_qc(', '_kiem_doc_the(')), api
    return declared


@ca('B2a kiểm kê AST 12 màn, tab, sheet, xem thêm và tệp; mọi chênh cửa có lý do')
def kiem_ke_cua():
    _kiem_ke_cua()


@ca('B2a thêm lời gọi API chưa khai trong màn thu được phải làm ca kiểm đỏ')
def kiem_ke_bat_cua_moi():
    import os
    try:
        _kiem_ke_cua(dict(os.environ, VGB_B2A_THEM_API='1'))
    except AssertionError as e:
        assert 'vagabond.thu_moi.chua_khai' in str(e)
    else:
        raise AssertionError('Quét không bắt API mới')


@ca('B2a Trừ thẻ: ba cửa hẹp, app cũ, kế toán và kết quả ghi tách quyền đọc')
def tru_the_ba_cua():
    import frappe
    from contextlib import ExitStack
    from vagabond import meta_tru_the as m
    cs = _cs(); cs['dong'] = []
    pairs = [('danh_sach', ()), ('xem', ('HS-THU',)), ('tai_bien_lai', ('HS-THU',))]
    def throw(msg, cls=None, **kw): raise PermissionError(msg)
    with ExitStack() as st:
        st.enter_context(patch.object(frappe.session, 'user', 'thu@example.invalid'))
        st.enter_context(chinh_sach_thu(cs))
        st.enter_context(patch.object(frappe, 'PermissionError', PermissionError, create=True))
        st.enter_context(patch.object(frappe, 'throw', side_effect=throw))
        cores = [st.enter_context(patch.object(m, '_doc_'+name, return_value={'gia': name})) for name, _ in pairs]
        for roles in (['Marketing'], ['Accounts User'], ['Accounts Manager']):
            with patch.object(frappe, 'get_roles', return_value=roles):
                for (name, args), core in zip(pairs, cores):
                    for fn in (name, name+'_qc'):
                        core.reset_mock()
                        if fn == name and roles != ['Marketing']:
                            assert getattr(m, fn)(*args) == {'gia':name}
                        else:
                            try: getattr(m, fn)(*args)
                            except PermissionError: pass
                            else: raise AssertionError('Bỏ lọt '+fn)
                            core.assert_not_called()
        # Thêm ô chỉ mở đọc; chưa có vai thao tác vẫn vào lõi.
        cs['dong'] = [{'bo_phan':'Bếp thử','cap':'nhan_vien','ma_o':'QCMETA'}]
        with patch.object(frappe, 'get_roles', return_value=[]):
            for name, args in pairs:
                assert getattr(m, name+'_qc')(*args) == {'gia':name}
        cs['dong'] = []
        with patch.object(frappe, 'get_roles', return_value=['Marketing']):
            assert m._xem_sau_ghi('HS-THU') == {'gia':'xem'}
            with patch.object(m, '_khoa'), patch.object(m, '_doi', return_value='Chờ duyệt'):
                assert m.lap_ho_so('HS-THU', ghi_chu='Ghi chú thử') == {'trang_thai':'Chờ duyệt'}
        with patch.object(frappe, 'get_roles', return_value=['Accounts Manager']), patch.object(m, '_khoa'), patch.object(m, '_duyet_mot', return_value='Đã duyệt'):
            assert m.duyet('HS-THU') == {'trang_thai':'Đã duyệt'}
    with patch.object(m, 'xem', side_effect=ValueError('lỗi cũ')):
        try: m._xem_sau_ghi('HS-THU')
        except ValueError as e: assert str(e) == 'lỗi cũ'
        else: raise AssertionError('Không giữ đường trả cũ')


@ca('B2a Trừ thẻ chưa hiệu lực: kết quả, lỗi và từng truy vấn bằng ebf09adf9f')
def tru_the_so_nen():
    import json, types
    from pathlib import Path
    from contextlib import ExitStack
    import frappe
    from vagabond import meta_tru_the as m, hoan_tien
    base = types.ModuleType('meta_nen')
    base.__dict__.update(m.__dict__)
    src = '\n\n'.join(json.loads(Path(__file__).with_name('mau_meta_b2a.json').read_text()).values())
    exec(compile(src, 'ebf09adf9f-meta_tru_the.py', 'exec'), base.__dict__)
    row = frappe._dict(dict.fromkeys(m.TRUONG_DS + ['ghi_chu','ly_do_tra','nguon','nguoi_lap','luc_lap','nguoi_duyet','luc_duyet']))
    row.update(name='HS-THU', ma_gd='GD-THU', luc_tru='2026-12-28 10:00:00', so_tien=100,
               tien_te='VND', trang_thai='Chưa lập', bien_lai='/private/files/thu.pdf')
    for roles in ([], ['Marketing'], ['Accounts User'], ['Accounts Manager'], ['Giám đốc']):
        for mode in ('co', 'rong', 'tep_sai'):
            for name, args in [('danh_sach', ('2026-12-01','2026-12-28')), ('xem', ('HS-THU',)), ('tai_bien_lai', ('HS-THU',))]:
                results = []
                for fn in (getattr(base,name), getattr(m,name), getattr(m,name+'_qc')):
                    queries = []
                    def all_(*a, **k):
                        queries.append(('all',a,k)); return [row] if mode != 'rong' else []
                    def doc(*a, **k):
                        queries.append(('doc',a,k)); return row
                    def value(dt, key, field, **kw):
                        queries.append(('value',dt,key,field,kw))
                        if dt == m.DT: return row.bien_lai if mode != 'rong' else None
                        assert dt == 'File' and key == {'file_url':row.bien_lai,'attached_to_doctype':m.DT,'attached_to_name':'HS-THU'}
                        return None if mode == 'tep_sai' else frappe._dict(name='FILE-THU',file_name='thu.pdf',file_url=row.bien_lai)
                    def single(*a): queries.append(('single',a)); return 0
                    def throw(msg, cls=None, **kw): raise (cls or ValueError)(msg)
                    with ExitStack() as st:
                        st.enter_context(patch.object(frappe, 'get_roles', return_value=roles))
                        st.enter_context(patch.object(frappe, 'PermissionError', PermissionError, create=True))
                        st.enter_context(patch.object(frappe, 'throw', side_effect=throw))
                        st.enter_context(patch.object(frappe, 'get_all', side_effect=all_))
                        st.enter_context(patch.object(frappe, 'get_doc', side_effect=doc))
                        st.enter_context(patch.object(frappe.db, 'get_value', side_effect=value))
                        st.enter_context(patch.object(frappe.db, 'get_single_value', side_effect=single, create=True))
                        st.enter_context(patch.object(m, '_khop_quanh', return_value={}))
                        st.enter_context(patch.dict(base.__dict__, {'_khop_quanh':m._khop_quanh}))
                        st.enter_context(patch.object(hoan_tien, 'ruot_tep_b64', return_value={'mime':'application/pdf','b64':'VEhV'}))
                        try: r = ('ok', fn(*args))
                        except Exception as e: r = ('loi', type(e).__name__, str(e))
                        results.append((r, queries))
                assert results[0] == results[1] == results[2], (roles, mode, name, results)
                if roles and mode == 'co':
                    assert results[0][0][0] == 'ok', results[0]
                if not roles:
                    assert results[0][0][1] == 'PermissionError', results[0]
    assert q.doc_chinh_sach_hieu_luc() is None


@ca('PR 1125 số việc gọi: người chưa có trong ảnh chụp đi cửa vai cũ, chỉ False mới về 0')
def dem_viec_goi_ba_trang_thai():
    import frappe
    from vagabond import crm
    for ket, mong in ((None, 7), (True, 7), (False, 0)):
        with patch.object(q, 'duoc_vao', return_value=ket), patch.object(crm, '_co', return_value=True), \
                patch.object(frappe.db, 'sql', return_value=[[7]], create=True):
            assert crm.tong_quan() == {'viec_toi': mong}, ket
