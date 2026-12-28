"""Đột biến trong bộ nhớ, không ghi mã hỏng vào repo."""
from pathlib import Path
from unittest.mock import patch
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_goi_theo_bo_phan_900
assert thu_goi_theo_bo_phan_900.nd
from vagabond.khung.kiem_thu import thu_ngung_cap_bu_1132 as t
from vagabond import quyen_cap_ban_dau as q
source=Path(q.__file__).read_text(); original=dict(q.__dict__)
passed=0
for name,old,new,fn in [
    ('bỏ chặn helper', 'if dung:\n                return []', 'if False:\n                return []', t.helpers),
    ('bỏ vé một lần', 'if not pending:', 'if False:', t.mot_lan),
]:
    assert old in source
    try:
        exec(compile(source.replace(old,new),q.__file__,'exec'),q.__dict__)
        try:fn()
        except AssertionError:passed+=1;print('BẮT',name)
        else:print('SÓT',name)
    finally:q.__dict__.clear();q.__dict__.update(original)
from vagabond import vai_cua_hang as v
with patch.object(v, '_gan_vao_ho_so', v._gan_vao_ho_so.__wrapped__), patch.object(v, '_luu_lai_nguoi_dung', v._luu_lai_nguoi_dung.__wrapped__):
    try:t.helpers()
    except AssertionError:passed+=1;print('BẮT bỏ chốt ở helper thật')
    else:print('SÓT bỏ chốt ở helper thật')
read=Path.read_text
for name,old,new in [('trải profile dù không đổi', 'if doi:\n', 'if True:\n'), ('không cấp vé mới', 'int(dung and bool(getattr(frappe.local, \'_vgb_cap_khoa\', False)))', '0')]:
    def changed(p,*a,**kw):
        s=read(p,*a,**kw)
        return s.replace(old,new) if p.name=='nhan_su.py' else s
    with patch.object(Path,'read_text',changed):
        try:t.user_save()
        except AssertionError:passed+=1;print('BẮT',name)
        else:print('SÓT',name)
def them_cua(p,*a,**kw):
    s=read(p,*a,**kw)
    return s+"\nu.add_roles('Vai thử')\n" if p.name=='nguoi_dung.py' else s
with patch.object(Path,'read_text',them_cua):
    try:t.quet_nguon()
    except AssertionError:passed+=1;print('BẮT cửa cấp vai chưa khai')
    else:print('SÓT cửa cấp vai chưa khai')
print('%s/6 đột biến bắt được' % passed)
raise SystemExit(passed != 6)
