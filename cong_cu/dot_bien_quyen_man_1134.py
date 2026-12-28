"""Đột biến dấu migrate, không sửa tệp sản phẩm."""
from pathlib import Path
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond import quyen_hieu_luc as q
from vagabond.khung.kiem_thu.thu_quyen_man_1134 import dau
source=Path(q.__file__).read_text();original=dict(q.__dict__)
old="if frappe.db.sql('select name from `tabVagabond Lan Quyen` limit 1 for update'):"
assert old in source
dau()
try:
    exec(compile(source.replace(old,'if False:'),q.__file__,'exec'),q.__dict__)
    try:dau()
    except AssertionError:print('1/1 bắt bỏ kiểm lịch sử khi khởi tạo dấu')
    else:raise RuntimeError('Đột biến sống')
finally:q.__dict__.clear();q.__dict__.update(original)

import os
import subprocess
import tempfile
app=Path('vagabond/public/js/app_bep.js').read_text()
mutants=[('bỏ cờ áp dụng',"(s.duoc_ap_dung ? qbNut", "(true ? qbNut"),
         ('đổi khóa khi gửi lại', 'khoa_bam:key}', 'khoa_bam:qhKhoa()}'),
         ('bỏ chặn trả lời muộn', "return QH.hop === hop && document.getElementById('qhTrang') === host && document.getElementById('qhXem');", "return document.getElementById('qhXem');")]
for label,old,new in mutants:
    assert old in app,label
    with tempfile.TemporaryDirectory(prefix='vgb-qh-') as d:
        f=Path(d)/'app.js';f.write_text(app.replace(old,new))
        r=subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_ap_dung_1134.cjs'],env=dict(os.environ,NGUON_APP=str(f)),capture_output=True,text=True)
        assert r.returncode!=0,label+' sống'
        print('BẮT',label)
print('4/4 đột biến bắt được')
