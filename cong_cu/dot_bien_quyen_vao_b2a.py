"""Đột biến trong bộ nhớ, không sửa nguồn hay index. Chạy từ gốc repo.
TZ=UTC PYTHONPATH=/tmp/chanreq:. python3 -B cong_cu/dot_bien_quyen_vao_b2a.py
"""
import ast
from pathlib import Path
from unittest.mock import patch
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_quyen_vao_b2a as t
from vagabond import quyen_vao as q, crm, zalo_kich_ban as z, goi_y_mua as g

KET_QUA = []


def thu(ten, fn, loai=AssertionError):
    try:
        fn()
    except loai:
        KET_QUA.append((ten, True))
        print('BẮT', ten)
    else:
        KET_QUA.append((ten, False))
        print('SÓT', ten)


src = Path(q.__file__).read_text()
base = dict(q.__dict__)
mutants = [
    ('bỏ cửa', 'if not duoc_vao(ma_o):', 'if False:'),
    ('vai cũ vượt cửa', 'frappe.throw(message, frappe.PermissionError)', 'return kiem_cu()'),
    ('buộc vai đọc dù đã thêm ô', "if cs is None or ('luoc_do' in cs and ma_o not in cs['pham_vi']) or _giu_cu(cs, frappe.session.user):", 'if True:'),
    ('mất phiên bản boot', "cu['hieu_luc'] = cs['phien_ban']", "cu['hieu_luc'] = 0"),
    ('nhầm người trong kiểm cửa', 'user = frappe.session.user if user is None else user', "user = 'Administrator'"),
]
for name, old, new in mutants:
    assert old in src
    try:
        exec(compile(src.replace(old, new), q.__file__, 'exec'), q.__dict__)
        def kiem():
            for fn in (t.chua_hieu_luc, t.them_bot, t.bao_ve, t.boot):
                fn()
        thu(name, kiem, (AssertionError, ValueError, PermissionError))
    finally:
        q.__dict__.clear(); q.__dict__.update(base)

source = Path(crm.__file__).read_text()
node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'ho_so_goi')
node.decorator_list = []
for n in ast.walk(node):
    if isinstance(n, ast.If): n.test = ast.Constant(False)
saved = crm.ho_so_goi
try:
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), crm.__file__, 'exec'), crm.__dict__)
    thu('bỏ phạm vi cuộc gọi', t.ho_so_goi)
finally:
    crm.ho_so_goi = saved

saved = z._doc_kich_ban
try:
    def ghi_sai():
        z._dam_bao()
        return saved()
    z._doc_kich_ban = ghi_sai
    thu('đọc Zalo ghi cấu hình', t.zalo_chi_doc)
finally:
    z._doc_kich_ban = saved

with patch.object(crm, 'ds_chien_dich_hieu_qua', lambda: crm._ds_chien_dich('', '', 0, 0, 50)):
    thu('bỏ đã chốt', t.hieu_qua)

saved = g.goi_y_dat_truoc
try:
    def chan_guest():
        if not q.duoc_vao('MONDK'): raise PermissionError('Sai cửa')
        return saved()
    g.goi_y_dat_truoc = chan_guest
    thu('chặn Guest', t.guest, PermissionError)
finally:
    g.goi_y_dat_truoc = saved

saved = crm._kiem
try:
    def mo_ghi(vai, viec):
        if q.duoc_vao('CRMCD'): return
        return saved(vai, viec)
    crm._kiem = mo_ghi
    thu('quyền ô nới helper ghi', t.khong_mo_ghi)
finally:
    crm._kiem = saved

with patch.object(crm, '_tra_chien_dich_sau_ghi', lambda name: crm.doc_chien_dich(name)):
    thu('ghi hợp lệ trả qua cửa đọc bị thu', t.ghi_khong_qua_cua_doc, Exception)

# Ba đột biến cấu trúc được báo riêng, không tính là ca hành vi.
for name, code in [
    ('draft thành active', src.replace('    return None', '    return {}', 1)),
    ('ghi vai', src+'\ndef sai():\n    frappe.get_doc("User", "thu@example.invalid").save()\n'),
]:
    with patch.object(Path, 'read_text', return_value=code):
        thu('quét mã: '+name, t.khong_bat)
code = source.replace('kiem_doc_o("CRMCD",', 'kiem_doc_o(ma_o,')
thu('quét mã: mã ô client', lambda: t.kiem_ma_co_dinh(code))

from vagabond import meta_tru_the as mt
with patch.object(mt, '_kiem_doc_qc', lambda: None):
    thu('bỏ cửa Trừ thẻ', t.tru_the_ba_cua)

# Bỏ riêng từng cửa bộ chọn, giữ nguyên thân đọc để ca bắt truy vấn vượt cửa.
source = Path(crm.__file__).read_text()
for name in ('ds_sales', 'ds_ctkm_ma'):
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name)
    node.decorator_list = []
    node.body = [n for n in node.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                and isinstance(n.value.func, ast.Name) and n.value.func.id == 'kiem_doc_o')]
    saved = getattr(crm, name)
    try:
        exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), crm.__file__, 'exec'), crm.__dict__)
        thu('bỏ cửa bộ chọn '+name, t.tat_ca_cua)
    finally:
        setattr(crm, name, saved)

so = sum(ok for _, ok in KET_QUA)
print('Kết quả: %d/%d bắt được (14 hành vi, 3 quét mã).' % (so, len(KET_QUA)))


# Đột biến giao diện trong VM, không ghi mã hỏng vào repo.
import os
import subprocess
r = subprocess.run(['node', 'vagabond/khung/kiem_thu/gia_lap_trang.js', '--quyen-vao-b2a'],
                   env=dict(os.environ, B2A_BO_NUT='1'), capture_output=True, text=True)
assert r.returncode != 0 and 'data-crmhsdy' in r.stderr, r.stderr
print('BẮT nút: bỏ điều kiện Đồng ý nhận tin (1/1 hành vi app).')

raise SystemExit(0 if so == len(KET_QUA) else 1)
