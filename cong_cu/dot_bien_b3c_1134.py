"""Bốn hồi quy B3c, chỉ thay mã trong bộ nhớ."""
from pathlib import Path
from unittest.mock import patch
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_ngung_cap_bu_1132 as b, thu_quyen_hieu_luc_1132 as a
from vagabond import quyen_hieu_luc as h, quyen_cap_ban_dau as c, quyen_hieu_luc_thuan as t
passed=0
for mod,old,new,fn in [
    (c,'        if not da_ngung_cap_bu():','        with khoa():\n            pass\n        if not da_ngung_cap_bu():',b.cap_khong_khoa),
    (h,"    if state.get('su_co') or loai == 'Khẩn cấp':\n        generation =", "    if False:\n        generation =",a.cuu_ho),
    (t,"if not n or n.get('bao_ve') or str(creation) != n['creation']:\n        return None", "if not n or n.get('bao_ve') or str(creation) != n['creation']:\n        return False",a.nguoi_ngoai_ban),
]:
    fn()
    source=Path(mod.__file__).read_text();assert old in source
    original=dict(mod.__dict__)
    try:
        exec(compile(source.replace(old,new),mod.__file__,'exec'),mod.__dict__)
        try:fn()
        except Exception:passed+=1;print('BẮT',mod.__name__)
        else:print('SÓT',mod.__name__)
    finally:mod.__dict__.clear();mod.__dict__.update(original)
read=Path.read_text
def bad(p,*args,**kw):
    s=read(p,*args,**kw)
    return s.replace('dung = da_ngung_cap_bu()', "frappe.db.sql('select get_lock(%s, 2)', ('thu',))\n\t\tdung = da_ngung_cap_bu()") if p.name=='nhan_su.py' else s
with patch.object(Path,'read_text',bad):
    try:b.khong_khoa_user()
    except AssertionError:passed+=1;print('BẮT User.save lấy khóa')
    else:print('SÓT User.save lấy khóa')
print('%d/4 đột biến bắt được'%passed)
raise SystemExit(passed!=4)
