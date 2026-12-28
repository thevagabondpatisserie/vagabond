"""Màn áp dụng và dấu khởi tạo, không gọi site."""
from unittest.mock import patch
from types import SimpleNamespace
from vagabond.khung.kiem_thu.nen import ca

@ca('v1134 migrate chỉ khởi tạo khi thiếu dấu và không có lịch sử')
def dau():
    import frappe
    from vagabond import quyen_hieu_luc as q
    for flag, history, busy, co_bang in ((False,False,False,True),(True,False,False,True),(False,True,False,True),(False,False,True,True),(False,False,False,False)):
        def sql(s,*a):
            if 'get_lock' in s:return [[not busy]]
            if 'tabSingles' in s:return [['{hỏng']] if flag else []
            return [['lần cũ']] if history else []
        with patch.object(frappe.db,'sql',sql), patch.object(frappe.db,'table_exists',lambda dt:co_bang,create=True), patch.object(frappe.db,'set_single_value',create=True) as write, patch.object(frappe.db,'after_commit',SimpleNamespace(add=lambda f:None),create=True), patch.object(frappe.db,'after_rollback',SimpleNamespace(add=lambda f:None),create=True):
            q.khoi_tao_dau()
            assert write.call_count == int(co_bang and not(flag or history or busy))
            if write.called:
                import json
                assert json.loads(write.call_args.args[2])=={'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]}

@ca('v1134 xem trước trả gọn, không lộ ảnh chụp hoặc nguồn phân công')
def gon():
    from vagabond import quyen_hieu_luc as q
    from vagabond.khung.kiem_thu.thu_quyen_hieu_luc_1132 import may
    with may():
        p=q.xem_truoc()
        assert not {'du_lieu','dich','trang_thai'} & set(p)
        assert p['so_muc']==1 and p['ten_muc']['CRMCD']

@ca('v1134 hành vi màn áp dụng trên app ghép')
def man():
    import subprocess
    r=subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_ap_dung_1134.cjs'],capture_output=True,text=True)
    assert r.returncode==0,r.stdout+r.stderr

@ca('v1134 AP được đọc trạng thái nhưng cờ áp dụng tắt; người ngoài bị chặn')
def doc():
    from vagabond import quyen_hieu_luc as q, quyen_bo_phan as b
    from vagabond.khung.kiem_thu.thu_quyen_hieu_luc_1132 import may
    with may(), patch.object(b,'_gd',return_value=False):
        assert not q.trang_thai()['duoc_ap_dung']
        try:q.xem_truoc()
        except Exception:pass
        else:raise AssertionError('AP mở sheet áp dụng')
    with patch.object(b,'_quyen',side_effect=PermissionError):
        for fn in (q.trang_thai,q.lich_su):
            try:fn()
            except PermissionError:pass
            else:raise AssertionError('Bỏ cửa đọc')
