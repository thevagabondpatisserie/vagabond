"""Ngừng cấp bù và vé cấp ban đầu, dùng cùng khóa với áp dụng B3a."""
from contextlib import contextmanager
from functools import wraps
import frappe

TRUONG = 'custom_vgb_cho_cap_quyen'
TRUONG_MOI = {'User': [{'fieldname': TRUONG, 'label': 'Chờ cấp quyền ban đầu',
    'fieldtype': 'Check', 'hidden': 1, 'read_only': 1, 'default': '0', 'no_copy': 1}]}
CAU = 'Tài khoản này chưa có quyền, mở Người dùng để xếp gói'


@contextmanager
def khoa():
    """Không rollback giao dịch HR/migrate. Current read sau khóa tránh read view cũ."""
    from vagabond import quyen_hieu_luc as h, quyen_bo_phan as b
    if getattr(frappe.local, '_vgb_cap_khoa', False):
        yield h.da_ngung_cap_bu()
        return
    name = 'vgb_b1_' + b.TEN
    if not frappe.db.sql('select get_lock(%s, 2)', (name,))[0][0]:
        frappe.log_error(title='Bỏ cấp bù lần này', message='Khóa quyền đang bận; không cấp bù.')
        yield True
        return
    frappe.local._vgb_cap_khoa = True
    def nha():
        try:
            frappe.db.sql('select release_lock(%s)', (name,))
        finally:
            frappe.local._vgb_cap_khoa = False
            h._xoa_nho()
    frappe.db.after_commit.add(nha)
    frappe.db.after_rollback.add(nha)
    h._xoa_nho()
    # doc_dau chỉ đọc một SQL và nhớ đến cuối giao dịch đang giữ khóa.
    h.doc_dau(current=True)
    yield h.da_ngung_cap_bu()


def dung_cap_bu(fn):
    @wraps(fn)
    def goi(*args, **kwargs):
        with khoa() as dung:
            if dung:
                return []
            return fn(*args, **kwargs)
    return goi


def huy_dau(email):
    from vagabond.quyen_hieu_luc import da_ngung_cap_bu
    if da_ngung_cap_bu() and frappe.get_meta('User').has_field(TRUONG):
        frappe.db.set_value('User', email, TRUONG, 0, update_modified=False)


def cap_mot_lan(fn):
    @wraps(fn)
    def goi(email, bo_phan):
        with khoa() as dung:
            if not dung:
                return fn(email, bo_phan)
            # Khóa bận cũng không được cấp lần đầu dựa vào trạng thái cũ.
            if not getattr(frappe.local, '_vgb_cap_khoa', False):
                return '', CAU
            from vagabond import nguoi_dung as nd
            if not email or not frappe.db.exists('User', email):
                return '', ''
            pending = frappe.db.get_value('User', email, TRUONG, for_update=True)
            if not pending:
                return '', '' if nd._goi_da_luu(email) or nd._vai_cua(email) & nd.VAI_QUAN_LY else CAU
            result = fn(email, bo_phan)
            if result[0] or nd._goi_da_luu(email) or nd._vai_cua(email) & nd.VAI_QUAN_LY:
                huy_dau(email)
            return result
    return goi
