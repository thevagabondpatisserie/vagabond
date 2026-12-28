"""Đột biến phần nền B3a trong bộ nhớ; không ghi nguồn hỏng vào repo."""
from pathlib import Path
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond import quyen_hieu_luc_thuan as t
from vagabond.khung.kiem_thu import thu_quyen_hieu_luc_1132 as test

src = Path(t.__file__).read_text()
base = dict(t.__dict__)
mutants = [
    ('bỏ danh tính', "str(creation) == n['creation']", 'True', test.danh_tinh),
    ('khóa ô ngoài đợt', "if ma_o not in snapshot['pham_vi']:\n        return None", "if ma_o not in snapshot['pham_vi']:\n        return False", test.pham_vi),
    ('bỏ kiểm nội dung', 'ma_xem(obj) != dau', 'False', test.toan_ven),
    ('bỏ so đầu vào', 'if da_xem != ma_xem(tinh_lai):', 'if False:', test.xac_nhan),
    ('trải lại profile', 'if not da_tung_bat or moi:', 'if True:', test.profile),
    ('giữ bảo vệ cũ', "not n.get('bao_ve')", 'True', test.mat_vai),
]
passed = 0
for name, old, new, fn in mutants:
    assert old in src
    try:
        exec(compile(src.replace(old,new),t.__file__,'exec'),t.__dict__)
        try:
            fn()
        except AssertionError:
            passed += 1
            print('BẮT',name)
        else:
            print('SÓT',name)
    finally:
        t.__dict__.clear();t.__dict__.update(base)
from vagabond import quyen_hieu_luc as h
service = Path(h.__file__).read_text()
original = dict(h.__dict__)
for name, old, new, fn in [
    ('bỏ cửa giám đốc', "or not b1._gd()", "or False", test.chan_ap_dung),
    ('bỏ mã xem', "kiem_xem_truoc(ma_xem,value,phien_ban,the_he)", "pass", test.dich_vu_lech),
    ('bỏ khóa', "if not frappe.db.sql('select get_lock(%s, 10)', (name,))[0][0]:", "if False:", test.khoa_va_loi),
    ('tắt mất dấu', "state['da_tung_bat'] or loai == 'Áp dụng'", "loai == 'Áp dụng'", test.dich_vu),
]:
    assert old in service
    try:
        exec(compile(service.replace(old,new),h.__file__,'exec'),h.__dict__)
        try: fn()
        except AssertionError:
            passed += 1; print('BẮT', name)
        else: print('SÓT',name)
    finally:
        h.__dict__.clear();h.__dict__.update(original)
print('%d/10 đột biến bắt được' % passed)
raise SystemExit(passed != 10)
