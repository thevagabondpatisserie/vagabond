"""Năm đột biến quyền B1, chỉ sửa mô đun trong RAM, khôi phục sau từng lượt.

PYTHONPATH=/tmp/chanreq python3 -B -m vagabond.khung.kiem_thu.dot_bien_quyen_bo_phan_1128
"""
import ast
from pathlib import Path

from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_quyen_bo_phan_1128 as test
from vagabond import quyen_bo_phan_thuan as t


def thay_ham(module, name, old, new):
    source = Path(module.__file__).read_text()
    tree = ast.parse(source)
    n = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    lines = source.splitlines(True)
    chunk = ''.join(lines[n.lineno-1:n.end_lineno])
    assert chunk.count(old) == 1, (name, old)
    env = dict(module.__dict__)
    exec(compile(chunk.replace(old, new), '<dot-bien-b1>', 'exec'), env)
    return env[name]


def main():
    q, _, _ = test.nap_dich_vu()
    probes = [test.cua_dich_vu, test.bot_thang, test.cap_rieng, test.phien_ban, test.khong_ghi_vai, test.bao_ve_giu_nguyen, test.kiem_nhiem_bao_ve, test.soan_tu_tang]
    for probe in probes:
        probe()
    mutants = [
        ('bỏ kiểm ô bảo vệ hiệu dụng', q, '_kiem_hieu_dung', thay_ham(q, '_kiem_hieu_dung', '(truoc ^ sau) & t.O_GIAM_DOC if not gd else set()', 'set()'), test.kiem_nhiem_bao_ve),
        ('bỏ kiểm tự tăng hiệu dụng', q, '_kiem_hieu_dung', thay_ham(q, '_kiem_hieu_dung', 'sau - truoc if u == frappe.session.user else set()', 'set()'), test.soan_tu_tang),
        ('người bảo vệ bị đổi', t, 'tinh_de_xuat', thay_ham(t, 'tinh_de_xuat', "if set(nguoi.get('vai', ())) & VAI_BAO_VE:", 'if False:'), test.bao_ve_giu_nguyen),
        ('bỏ cửa quyền', q, '_quyen', lambda: None, test.cua_dich_vu),
        ('ngoại lệ bớt thua', t, 'tinh_de_xuat', thay_ham(t,'tinh_de_xuat','((co | them) - bot - THEO_NGUOI)', '((co - bot | them) - THEO_NGUOI)'), test.bot_thang),
        ('cấp áp chung mọi bộ phận', t, 'phan_cong', thay_ham(t,'phan_cong', "cap_chuan(x.get('cap'))", "cap_chuan(nguoi.get('cap'))"), test.cap_rieng),
        ('bỏ kiểm phiên bản', q, '_ban', lambda *a: None, test.dich_vu),
    ]
    bat = []
    for label, module, key, fn, probe in mutants:
        old = getattr(module,key)
        try:
            setattr(module,key,fn)
            try:probe()
            except AssertionError:bat.append(label)
        finally:
            setattr(module,key,old)
    # Đột biến ghi vai nằm trong một bản source tạm ở RAM: cùng phép quét ca khung.
    source=Path(q.__file__).read_text()+'\ndef _loi_ghi_vai():\n    frappe.get_doc("User", "thu@example.invalid").add_roles("System Manager")\n'
    try:test.quet_khong_ghi_vai(source)
    except AssertionError:bat.append('ghi vai')
    for probe in probes:probe()
    print('Bắt %d/8 đột biến: %s. Mã gốc đã được kiểm lại.' % (len(bat), ', '.join(bat)))
    return 0 if len(bat)==8 else 1


if __name__ == '__main__':
    raise SystemExit(main())
