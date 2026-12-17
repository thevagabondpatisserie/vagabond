"""Trang bảng giá sỉ cho quán mới (v890, anh Việt duyệt ảnh 17/12/2026).

Quán bấm Nhận bảng giá trên /banh-si thì nhận tin Zalo có link
/bang-gia-si?k=<mã>. Mã là chuỗi khó đoán gắn với đúng phiếu đăng ký
(gia_si.ma_xem); mã sai thì trang như không có bảng. Trang chỉ đọc, không ghi
gì, không cho máy tìm kiếm lập chỉ mục. Tải PDF là lệnh in của trình duyệt."""
import frappe

no_cache = 1


def get_context(context):
	from vagabond import gia_si

	context.no_cache = 1
	context.no_breadcrumbs = 1
	k = str((frappe.form_dict or {}).get("k") or "").strip()
	try:
		du = gia_si.trang_bang_gia(k)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bang_gia_si: trang")
		du = None
	context.du = du
	context.bang = (du or {}).get("bang")
	context.ten_quan = (du or {}).get("ten_quan") or ""
	# Bảng hẹp trên điện thoại: chỉ số, đơn vị đồng ghi ở tiêu đề.
	context.gia = lambda x: gia_si.vnd(x)[:-2]
	# Chữ liên kết Zalo theo nhãn nut_zalo (Marketing sửa được, như trang Trả thẻ); đọc hỏng thì "Zalo".
	try:
		from vagabond import noi_dung_web
		context.nut_zalo = noi_dung_web.nhan_cong_khai().get("nut_zalo")
	except Exception:
		context.nut_zalo = None
	return context
