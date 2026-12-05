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
        nhan = noi_dung_web.nhan_cong_khai()
        context.seo_mo_ta = nhan.get("seo_mt_ung_tuyen") or ""
        # v722 Codex #660: chữ liên kết Zalo hỗ trợ theo nhãn nut_zalo (Marketing sửa được).
        context.nut_zalo = nhan.get("nut_zalo")
    except Exception:
        context.seo_mo_ta = ""
        context.nut_zalo = None
    # v715 (anh Việt 04/12/2026): cho Google lập chỉ mục trang này; canonical về đúng một địa chỉ,
    # không kèm chuỗi hỏi, để các link có tham số không thành trang trùng.
    try:
        from vagabond.ten_mien import cong_tac_mien_chinh, mien_cong_khai
        context.seo_url = "https://" + mien_cong_khai(cong_tac_mien_chinh()) + "/ung-tuyen"
    except Exception:
        context.seo_url = "https://thevagabondpatisserie.com/ung-tuyen"
