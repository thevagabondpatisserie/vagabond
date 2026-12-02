"""Trang từng bánh /mon/<mã hàng> (v672): trang đích của bánh đưa lên Google
Merchant Center. Máy chủ dựng sẵn tên, ảnh, giá, tình trạng và dữ liệu có cấu
trúc Product để Google đọc được mà không cần chạy JavaScript.

Chỉ bánh đang có trong tệp /google-merchant.xml mới có trang (cùng một nguồn
google_merchant.mon_dua_google); mã khác trả 404, không lộ hàng nội bộ.
"""
import frappe

from vagabond import don_web, google_merchant as gm, noi_dung_web, trang_khach

no_cache = 1


def get_context(context):
	frappe.local.no_cache = 1
	context.no_cache = 1
	ma = frappe.form_dict.get("ma")
	m = gm.tim(gm.mon_dua_google(), ma)
	if not m:
		raise frappe.PageDoesNotExistError
	e = trang_khach._e
	context.ten = e(m["ten"])
	context.mo_ta = e(m["mo_ta"])
	# v706: title sửa "Buche" thành "Bûche"; mô tả cho Google lấy ô riêng nếu đã điền.
	context.tieu_de = e(gm.tieu_de_trang(m))
	context.mo_ta_ngan = e(gm.mo_ta_trang(m))
	context.anh = e(m["anh"])
	context.gia = e(gm.chu_gia(m["gia"]))
	context.tinh_trang = e(gm.chu_tinh_trang(m))
	context.con = m["con"]
	context.nhom = e(gm.TEN_NGUON.get(m["nguon"], ""))
	context.duong = e(gm.duong_mon(m["ma"]))
	context.json_ld = gm.json_ld(m)
	# v706: các lớp bánh, dị ứng, bảo quản Marketing nhập ở thẻ Bánh (Biên tập web).
	# Bản ghi nhớ dựng trước bản này chưa có các khoá đó nên đọc bằng get.
	context.tang = [e(x) for x in m.get("tang") or []]
	context.nhan_tang = e(gm.nhan_tang(m))
	context.di_ung = e(m.get("di_ung") or "")
	context.bao_quan = e(m.get("bao_quan") or "")
	context.chan_trang = trang_khach.chan_trang_html(
		don_web.PHAP_NHAN, don_web.lien_he(), noi_dung_web.chinh_sach_dang_hien())
	return context
