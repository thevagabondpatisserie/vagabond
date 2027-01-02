"""PR A: đối chiếu giao diện thật với mẫu đo ở commit gốc.
Nền 8733e429e5464f7202790afa1d8c8a39673e4f8c.
Đo lại: xuất app_bep.js của SHA trong mẫu ra tệp tạm; xuất các trường
 ten/vai/context của rows ra JSON tạm. Chạy NGUON_APP=<app-gốc>
 node vagabond/khung/kiem_thu/gia_lap_trang.js --phan-quyen-a <cảnh.json>.
So keys/lon/app và bo_cuc/nhan sau khi giải chỉ số trong bảng mẫu.
"""
import ast
import json
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from vagabond.danh_ba_o import DANH_BA, bo_cuc, tinh_o
from vagabond.khung.kiem_thu.nen import ca, dung, la, nem

GOC = Path(__file__).resolve().parents[3]
MAU = Path(__file__).with_name('mau_phan_quyen_a_1113.json')


def _goi():
    env = {'ROLE_THU_MUA': 'Thu mua', 'ROLE_GIAM_DOC': 'Giám đốc'}
    for n in ast.parse((GOC / 'vagabond/nguoi_dung.py').read_text()).body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in
                ('VAI_QLND', 'VAI_QUAN_TRI', '_DAT_HANG', '_SALES', 'GOI') for t in n.targets):
            exec(compile(ast.Module(body=[n], type_ignores=[]), 'GOI', 'exec'), env)
    return env['GOI']


@ca('v1113 máy chụp trả quyền Python theo đúng gói, ngữ cảnh và tài khoản của cảnh')
def may_chup():
    r = subprocess.run(['node', str(Path(__file__).with_name('hanh_vi') / 'may_chup_1113.cjs')],
                       input=json.dumps({g['k']: g['vai'] for g in _goi()}),
                       capture_output=True, text=True, timeout=120)
    dung('máy chủ giả và kịch bản: ' + r.stderr[-3000:], r.returncode == 0)
    if r.returncode == 0:
        kq = json.loads(r.stdout)
        la('đủ năm cảnh mới', kq['canh_moi'], 5)
        dung('đã chạy cả cảnh ghi đè cũ', kq['canh_cu'] > 0)


def _node(arg):
    r = subprocess.run(['node', str(Path(__file__).with_name('gia_lap_trang.js')),
                        '--phan-quyen-a', str(arg)], capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise AssertionError(r.stderr[-3000:])
    return json.loads(r.stdout)


@ca('v1113 ma trận 14 gói, chưa có gói, quản trị, vai lẻ, kiêm nhiệm và ngữ cảnh bằng commit gốc')
def ma_tran():
    mau = json.loads(MAU.read_text())
    cases = []
    for r in mau['rows']:
        c = {k: r[k] for k in ('ten', 'vai', 'context')}
        ma = tinh_o(c['vai'], c['context'])
        la(c['ten'] + ' phép thuần', sorted(set(ma) - {'HNGD', 'ATAPP'}), r['keys'])
        la(c['ten'] + ' ô App', 'ATAPP' in ma, r['app'])
        la(c['ten'] + ' ô lớn giám đốc', 'HNGD' in ma, r['lon'])
        c['payload'] = {'user': 'thu@example.invalid', 'ma': ma, 'danh_muc': c['context']['danh_muc']}
        cases.append(c)
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / 'cases.json'
        p.write_text(json.dumps(cases, ensure_ascii=False))
        actual = _node(p)
    la('đủ cảnh đã đo', len(actual), len(cases))
    for before, after in zip(mau['rows'], actual):
        for k in ('keys', 'lon', 'app'):
            la(before['ten'] + ' ' + k, after[k], before[k])
        for k in ('bo_cuc', 'nhan'):
            la(before['ten'] + ' ' + k, after[k], mau[k][before[k]])
    # Gói ở mẫu phải còn bằng GOI hiện hành; không để mẫu vai cũ che thay đổi gói.
    goi = _goi()
    la('đủ 14 gói', len(goi), 14)
    la('vai của gói không đổi', {g['k']: g['vai'] for g in goi},
       {r['ten']: r['vai'] for r in mau['rows'][:14]})
    la('mỗi mã khai một lần', len({o['ma'] for o in DANH_BA}), len(DANH_BA))
    la('phân hệ không đổi thứ tự', [p['k'] for p in bo_cuc()], [p['k'] for p in mau['bo_cuc'][0]])


_STATE = None


def _states():
    global _STATE
    if _STATE is None:
        _STATE = _node('--trang-thai')
    return _STATE


@ca('v1113 trang chủ chậm, lỗi, rỗng, thử lại, lời đáp muộn, đổi tài khoản, ô tìm và ô ghim')
def trang_thai():
    dung('hành vi thật đạt', _states()['ok'])


def _chung(ma, ten):
    @ca('v1113 ai cũng vào: ' + ten)
    def kiem():
        dung('không gói, có ô ' + ma, ma in tinh_o([], {'cham_cong': {}}))
        dung('máy chủ hỏng vẫn có ô ' + ma, ma in _states()['chung'])
    return kiem


for _ma, _ten in [('NSCC', 'Chấm công và nút lớn Nhân sự'), ('NSLV', 'Lịch làm việc'),
                  ('NSDK', 'Đăng ký ca'), ('Purchase', 'Yêu cầu mua'), ('DNC', 'Thanh toán nội bộ'),
                  ('DXMON', 'Đề xuất món mới'), ('TBI', 'Thiết bị và bảo trì'), ('BMH', 'Báo máy hỏng'),
                  ('ACC', 'Tài khoản'), ('CDTB', 'Thông báo'), ('CDZR', 'Nhận tin việc qua Zalo'),
                  ('HHGT', 'Hoa hồng giới thiệu của mình'), ('NBANH', 'Nhận bánh đầu ngày không khoá theo kho')]:
    _chung(_ma, _ten)


def _nhan_su():
    import sys
    import types
    for name in ('frappe.core', 'frappe.core.doctype', 'frappe.core.doctype.user', 'frappe.core.doctype.user.user'):
        sys.modules.setdefault(name, types.ModuleType(name))
    user = sys.modules['frappe.core.doctype.user.user']
    if not hasattr(user, 'User'):
        user.User = type('User', (), {})
    import frappe
    if not hasattr(frappe.utils, 'get_url'):
        frappe.utils.get_url = lambda *a, **k: 'https://example.invalid'
    from vagabond import nhan_su
    return nhan_su


@ca('v1113 API dùng phiên và vai thật, không nhận tên người hay vai do trình duyệt gửi')
def cua_may_chu():
    import types
    import frappe
    nhan_su = _nhan_su()
    with patch.object(frappe, 'session', types.SimpleNamespace(user='thu@example.invalid')), \
            patch.object(frappe, 'get_roles', return_value=['Sales User']) as roles, \
            patch.object(nhan_su, '_quyen_trang_chu', side_effect=lambda v: {'o_trang_chu': sorted(v)}):
        la('dùng vai của phiên', nhan_su.o_duoc_vao(), ['Sales User'])
        roles.assert_called_once_with()
        nem('không nhận user', lambda: nhan_su.o_duoc_vao(user='khac@example.invalid'), TypeError)
        nem('không nhận vai', lambda: nhan_su.o_duoc_vao(vai=['System Manager']), TypeError)
    with patch.object(frappe, 'session', types.SimpleNamespace(user='Guest')):
        nem('khách chưa đăng nhập bị chặn', nhan_su.o_duoc_vao)


@ca('v1113 boot ghép quyền từ vai và ngữ cảnh máy chủ, không nhận vai từ trình duyệt')
def boot_ghep():
    import sys
    import types
    from contextlib import ExitStack
    import frappe
    nhan_su = _nhan_su()
    from vagabond.khung import ds
    with ExitStack() as stack:
        # Chỉ thay các nhà cung cấp cờ nền; tránh nhập mô đun gọi mạng vào ca thuần.
        stack.enter_context(patch.dict(sys.modules, {
            'vagabond.ban_hang': types.SimpleNamespace(QUYEN_BAN_HANG={'Sales User'}, QUYEN_BAN_VA_KE_TOAN={'Sales User'}),
            'vagabond.bao_cao': types.SimpleNamespace(QUYEN_XEM={'System Manager'}),
            'vagabond.phan_tich': types.SimpleNamespace(QUYEN_BANG_SANG={'System Manager'}),
        }))
        stack.enter_context(patch.object(frappe, 'session', types.SimpleNamespace(user='thu@example.invalid')))
        stack.enter_context(patch.object(frappe, 'get_roles', return_value=['Sales User']))
        stack.enter_context(patch.object(frappe, 'get_all', return_value=[]))
        stack.enter_context(patch.object(frappe, 'has_permission', return_value=False, create=True))
        stack.enter_context(patch.object(frappe.db, 'exists', return_value=False, create=True))
        for name, value in [('_cham_cong', {'ql_nv': 1}), ('_ho_so_nv', None), ('_co_brief', 2),
                            ('_co_ke_hoach_mkt', 0), ('_co_tim_si', 0), ('_co_tai_chinh', False),
                            ('_co_atelier', False)]:
            stack.enter_context(patch.object(nhan_su, name, return_value=value))
        stack.enter_context(patch.object(ds, 'danh_ba', return_value=[{'ma':'DMSP','ten':'Sản phẩm thử'}]))
        kq = nhan_su.khoi_dong()
        for field in ('quyen_nen', 'brief', 'ke_hoach_mkt', 'tim_si'):
            la('boot có ngữ cảnh ' + field, kq['o_trang_chu'][field], kq[field])
            la('thử lại có ngữ cảnh ' + field, nhan_su.o_duoc_vao()[field],
               kq[field])
        la('đúng người', kq['o_trang_chu']['user'], 'thu@example.invalid')
        la('cùng phép thuần', kq['o_trang_chu']['ma'], tinh_o(['Sales User'], kq))
        dung('ngữ cảnh được giao brief', 'BRIEF' in kq['o_trang_chu']['ma'])
        dung('ngữ cảnh gán quản lý nhân viên', 'NSNV' in kq['o_trang_chu']['ma'])
        dung('danh mục từ máy chủ', 'DM:DMSP' in kq['o_trang_chu']['ma'])
        dung('Sales không tự có chiến dịch', 'CRMCD' not in kq['o_trang_chu']['ma'])
        dung('không báo lỗi khi chưa có hồ sơ nhân viên', not kq['o_trang_chu']['loi'])
        with patch.object(nhan_su, '_cham_cong', return_value=None):
            dung('lỗi đọc chấm công phải dùng dự phòng', nhan_su.o_duoc_vao()['loi'])


@ca('v1113 boot giữ nguyên lý do 0/1/2 của Brief và Kế hoạch, không ép bool')
def co_theo_nguoi():
    import sys
    import types
    nhan_su = _nhan_su()
    import vagabond
    for flag in (0, 1, 2):
        brief = types.SimpleNamespace(co_brief=lambda: flag)
        ke_hoach = types.SimpleNamespace(co_ke_hoach=lambda: flag)
        with patch.dict(sys.modules, {'vagabond.brief_thiet_ke': brief, 'vagabond.ke_hoach_marketing': ke_hoach}), \
                patch.object(vagabond, 'brief_thiet_ke', brief, create=True), \
                patch.object(vagabond, 'ke_hoach_marketing', ke_hoach, create=True):
            la('mã brief', nhan_su._co_brief(), flag)
            la('mã kế hoạch', nhan_su._co_ke_hoach_mkt(), flag)


@ca('v1113 toàn trang và tập API bằng nền, quyền chậm, thử lại, nền và đang gõ')
def toan_trang():
    r = subprocess.run(['node', str(Path(__file__).with_name('hanh_vi') / 'toan_trang_1113.cjs')],
                       capture_output=True, text=True, timeout=120)
    dung('hành vi toàn trang: ' + r.stderr[-3000:], r.returncode == 0)


@ca('v1113 ca quyền nền của bench chạy được ngay trong cổng: ô Báo cáo theo máy chủ, đọc phụ theo quyền')
def quyen_nen_bench():
    # Bench #1094 đỏ vì ca này còn cắt điều kiện cũ từ 02-trang-chu.js; chạy tại đây để biết sớm.
    r = subprocess.run(['node', str(GOC / 'vagabond' / 'khung' / 'staging' / 'thu_quyen_nen.cjs')],
                       capture_output=True, text=True, timeout=60)
    dung('thu_quyen_nen.cjs: ' + r.stderr[-2000:], r.returncode == 0)
