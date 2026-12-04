"""v622: form nộp hồ sơ của mục Tuyển dụng trên web. Có CSRF cho cả nhân viên
đang đăng nhập, không cache phiên (khuôn trang /dat-ban)."""
import frappe
no_cache = 1

def get_context(context):
    context.no_cache = 1
    context.csrf_token = frappe.sessions.get_csrf_token()
    # v715: mô tả riêng của trang cho Google (sổ nhãn seo_mt_*, Marketing sửa được).
    try:
        from vagabond import noi_dung_web
        context.seo_mo_ta = noi_dung_web.nhan_cong_khai().get("seo_mt_ung_tuyen") or ""
    except Exception:
        context.seo_mo_ta = ""
