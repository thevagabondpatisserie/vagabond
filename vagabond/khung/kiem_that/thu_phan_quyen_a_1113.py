"""Vai thật trên ERPNext, chỉ tài khoản giả; ngữ cảnh giao việc không đọc dữ liệu tiệm."""
import uuid
from unittest.mock import patch

import frappe

from vagabond import nhan_su
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _user(tag):
    email = 'quyen-a-' + tag + '@example.invalid'
    u = frappe.get_doc({'doctype': 'User', 'email': email, 'first_name': 'Người thử quyền',
                       'user_type': 'Website User', 'send_welcome_email': 0})
    u.insert(ignore_permissions=True)
    nen._DA_TAO.append(('User', email))
    return u


@ca('v1113 tài khoản giả đổi vai, mở lại đọc vai thật; không lấy quyền của tài khoản trước')
def quyen_phien():
    a = _user(uuid.uuid4().hex[:10])
    b = _user(uuid.uuid4().hex[:10])
    truoc_b = sorted(frappe.get_roles(b.name))
    goc = frappe.session.user
    # Chỉ cách ly ngữ cảnh ngoài vai. get_roles, User.add_roles/remove_roles và API chạy thật.
    with patch.object(nhan_su, '_co_atelier', return_value=False), \
            patch.object(nhan_su, '_cham_cong', return_value={}), \
            patch.object(nhan_su, '_ho_so_nv', return_value=None), \
            patch.object(nhan_su, '_co_tai_chinh', return_value=False), \
            patch.object(nhan_su, '_co_brief', return_value=0), \
            patch.object(nhan_su, '_co_ke_hoach_mkt', return_value=0), \
            patch.object(nhan_su, '_co_tim_si', return_value=0):
        try:
            frappe.set_user(a.name)
            cu = nhan_su.o_duoc_vao()
            la('đúng người gọi', cu['user'], a.name)
            dung('nhân viên mới chấm công', 'NSCC' in cu['ma'])
            dung('chưa có vai bán hàng không có POS', 'POS' not in cu['ma'])
            frappe.set_user(goc)
            a.add_roles('Sales User')
            frappe.clear_cache(user=a.name)
            frappe.set_user(a.name)
            moi = nhan_su.o_duoc_vao()
            dung('đọc vai mới thật', 'Sales User' in frappe.get_roles())
            dung('mở lại có POS', 'POS' in moi['ma'])
            frappe.set_user(b.name)
            khac = nhan_su.o_duoc_vao()
            la('đổi người không lộ quyền', khac['user'], b.name)
            dung('người khác không có POS', 'POS' not in khac['ma'])
            frappe.set_user(goc)
            a.remove_roles('Sales User')
            frappe.clear_cache(user=a.name)
            frappe.set_user(a.name)
            la('gỡ vai trả về đúng ô cũ', nhan_su.o_duoc_vao()['ma'], cu['ma'])
            la('tài khoản đối chứng giữ nguyên vai', sorted(frappe.get_roles(b.name)), truoc_b)
        finally:
            frappe.set_user(goc)


@ca('v1113 cùng vai nhưng khác người được giao: ô và cửa Brief, Kế hoạch, Tài chính theo người thật')
def quyen_theo_nguoi(vai=None):
    from contextlib import ExitStack
    from vagabond import brief_thiet_ke as brief, ke_hoach_marketing as kh, tai_chinh as tc
    from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _nem
    a, b = _user(uuid.uuid4().hex[:10]), _user(uuid.uuid4().hex[:10])
    goc = frappe.session.user
    if vai:
        a.add_roles(vai)
        b.add_roles(vai)
        frappe.clear_cache(user=a.name)
        frappe.clear_cache(user=b.name)
    la('hai tài khoản cùng vai', sorted(frappe.get_roles(a.name)), sorted(frappe.get_roles(b.name)))

    def fixture(dt, **data):
        # Chỉ dựng dữ liệu đầu vào giả, không chạy luồng gửi tin/giao việc thật.
        name = 'QA1113-' + uuid.uuid4().hex
        d = frappe.get_doc(dict(doctype=dt, name=name, owner=b.name, docstatus=0,
                               creation=frappe.utils.now_datetime(), modified=frappe.utils.now_datetime(),
                               modified_by=b.name, **data))
        d.db_insert()
        nen._DA_TAO.append((dt, name))
        return name

    hn = frappe.utils.nowdate()
    bm = fixture(brief.DT, ten='Brief giả quyền người', loai=brief.L_MXH, han=hn,
                 trang_thai=brief.TT_CHO_NHAN, nguoi_lam=a.name, nguoi_giao=b.name, co='[]', nhat_ky='[]')
    km = fixture(kh.DT, ten='Kế hoạch giả quyền người', ngay=hn, mau='trong',
                 trang_thai=kh.TT_CHAY, nguoi_lap=b.name, nhat_ky='[]')
    fixture(kh.DT_VIEC, parent=km, parenttype=kh.DT, parentfield='viec', idx=1,
            ten='Việc giả', han=hn, nguoi=a.name, xong=0)
    with ExitStack() as stack:
        stack.enter_context(nen.singles_rieng(tc.DT_CAI))
        frappe.db.set_single_value(tc.DT_CAI, 'nguoi_xem', a.name)
        # Cách ly nguồn ngoài phạm vi; các phép quyền theo người và cửa màn chạy thật.
        for name, value in [('_co_atelier', False), ('_cham_cong', {}), ('_ho_so_nv', None)]:
            stack.enter_context(patch.object(nhan_su, name, return_value=value))
        for name, value in [('_cac_nguon', []), ('_cac_moc', []), ('_sepay_so_bao', {})]:
            stack.enter_context(patch.object(tc, name, return_value=value))
        try:
            for user, allowed in [(a.name, True), (b.name, False)]:
                frappe.set_user(user)
                la('brief theo người', brief.co_brief(), 2 if allowed else (1 if vai else 0))
                la('kế hoạch theo người', kh.co_ke_hoach(), 2 if allowed else (1 if vai else 0))
                la('tài chính theo người', bool(tc.co_quyen()), allowed)
                ma = nhan_su.o_duoc_vao()['ma']
                for code in ('BRIEF', 'KHMKT', 'TCTQ'):
                    la('ô ' + code, code in ma, allowed)
                if allowed:
                    la('cửa brief thật', brief.chi_tiet(bm)['name'], bm)
                    la('cửa kế hoạch thật', kh.chi_tiet(km)['name'], km)
                    la('cửa tài chính thật', tc.cai_dat()['la_giam_doc'], 0)
                else:
                    if vai:
                        # Nền cho Sales Manager soạn/xem màn; PR A chỉ thay ô hiện.
                        la('cửa brief của vai soạn giữ nguyên', brief.chi_tiet(bm)['name'], bm)
                        la('cửa kế hoạch của vai lập giữ nguyên', kh.chi_tiet(km)['name'], km)
                    else:
                        _nem('chặn brief người khác', lambda: brief.chi_tiet(bm), frappe.PermissionError)
                        _nem('chặn kế hoạch người khác', lambda: kh.chi_tiet(km), frappe.PermissionError)
                    _nem('chặn tài chính người khác', tc.cai_dat, frappe.PermissionError)
        finally:
            frappe.set_user(goc)
    # Framework nen rollback điểm lưu, kể cả ca ném lỗi; mọi bản ghi được đăng ký ở trên.


@ca('v1113 Sales Manager: chưa được giao không thấy Brief/Kế hoạch, được giao thấy; cửa màn giữ như nền')
def sales_manager_theo_nguoi():
    quyen_theo_nguoi('Sales Manager')
