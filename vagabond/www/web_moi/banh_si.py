"""Trang Bánh sỉ (/banh-si) bản Vue, v630.

Như các trang khách khác: có mã CSRF cho nhân viên đang đăng nhập (thiếu là
Frappe chặn 400 khi gửi), không cache phiên (trang đọc cookie khách sỉ). Tên
tệp gạch dưới vì Frappe tìm mô đun theo luật gạch dưới (bài học v529).
"""
import frappe

no_cache = 1


def get_context(context):
	context.no_cache = 1
	context.csrf_token = frappe.sessions.get_csrf_token()
	# v715: in sẵn màn hợp tác công khai cho máy không chạy JS (công tắc ở Cài đặt). Khách sỉ
	# đang đăng nhập (có cookie phiên sỉ) thì không in, trang mở thẳng màn đặt hàng như cũ.
	# v715 (anh Việt 04/12/2026): cho Google lập chỉ mục trang Bánh sỉ; canonical về đúng một địa chỉ.
	try:
		from vagabond.ten_mien import cong_tac_mien_chinh, mien_cong_khai

		context.seo_url = "https://" + mien_cong_khai(cong_tac_mien_chinh()) + "/banh-si"
	except Exception:
		context.seo_url = "https://thevagabondpatisserie.com/banh-si"
	# Không in sẵn thì vẫn có một dòng H1 cho máy đọc (ẩn kiểu máy đọc màn hình đọc được, như v712).
	h1 = ('<h1 style="position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);'
		'clip-path:inset(50%);white-space:nowrap;border:0">Bánh sỉ cho quán cà phê, khách sạn, nhà hàng</h1>')
	context.in_san = h1
	try:
		from vagabond import in_san_web
		from vagabond.banh_si import COOKIE

		if not frappe.request.cookies.get(COOKIE):
			context.in_san = in_san_web.trang("/banh-si") or h1
	except Exception:
		context.in_san = h1
