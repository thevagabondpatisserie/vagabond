# -*- coding: utf-8 -*-
"""Banner chủ đề ở đầu thư, mỗi loại thư một tấm (anh Việt duyệt 22/12/2026).

Vì sao có tệp này
-----------------
Mọi thư trước đây cùng một dải logo, người nhận mở ra mới biết là đơn mua hay
là phiếu thanh toán. Anh Việt muốn nhìn đầu thư là biết ngay việc gì, giống
email ngân hàng. Màu theo NGƯỜI NHẬN: xanh lá đậm cho nhà cung cấp, xanh đêm
cho khách doanh nghiệp, cam đất cho khách lẻ, đen cho hồ sơ nhân sự, robin egg
cho nhân viên, cam đỏ cho thông báo chung.

Banner là ẢNH vì Gmail bỏ phông riêng. Luôn kèm bgcolor và alt để hộp thư chặn
ảnh vẫn đọc được chủ đề. Ảnh nằm ở public/images/thu/banner-<mã>.png.

SỔ BANNER là một nguồn: thêm loại thư mới thì thêm một dòng ở đây, thêm ảnh,
và truyền banner="<mã>" cho thu_khung.khung. Ca `thu_banner_email_952` chặn thư
gửi đi mà quên banner.

Phần thuần ở trên; chỉ `gan_thu_desk` chạm hệ.
"""

import re
from html import escape

# ------------------------------------------------------------- phần thuần

RONG, CAO = 600, 262

# Phông chữ của thư, trùng mau_chuan.PHONG_THU (ca kiểm chốt). Khai ở đây vì
# mau_chuan kéo theo Frappe; thu_khung lấy lại từ tệp này.
PHONG = "Arial,Helvetica,sans-serif"

# nhóm người nhận: (màu nền khi ảnh chưa tải, màu chữ thay ảnh)
NHOM = {
	"ncc": ("#084E33", "#FFFFFF"),
	"dn": ("#23245C", "#FFFFFF"),
	"le": ("#B55526", "#FFFFFF"),
	"ns": ("#231F20", "#FFFFFF"),
	"nv": ("#4FDBF2", "#1A1A1A"),
	"tb": ("#F36E3E", "#1A1A1A"),
}

BANNER = {
	"don_mua_hang": ("ncc", "Đơn mua hàng"),
	"yeu_cau_bao_gia": ("ncc", "Yêu cầu báo giá"),
	"thanh_toan_cong_no": ("ncc", "Thanh toán công nợ"),
	"doi_chieu_cong_no": ("ncc", "Đối chiếu công nợ"),
	"dang_nhap_cong_ncc": ("ncc", "Đăng nhập cổng nhà cung cấp"),
	"bang_bao_gia": ("dn", "Bảng báo giá"),
	"hop_dong": ("dn", "Hợp đồng mua bán"),
	"phieu_thanh_toan": ("dn", "Phiếu thanh toán"),
	"da_nhan_thanh_toan": ("dn", "Đã nhận thanh toán"),
	"hoa_don_dien_tu": ("dn", "Hoá đơn điện tử"),
	"dat_ban_thanh_cong": ("le", "Đặt bàn thành công"),
	"dat_ban_hen_lai": ("le", "Đặt bàn hẹn dịp khác"),
	"ma_uu_dai": ("le", "Mã ưu đãi"),
	"onboard_nhan_su": ("ns", "Onboard nhân sự mới"),
	"ket_qua_thu_viec": ("ns", "Kết quả thử việc"),
	"du_lieu_tinh_luong": ("ns", "Dữ liệu tính lương"),
	"ban_giao_tai_san": ("ns", "Bàn giao tài sản"),
	"loi_moi_vao_app": ("nv", "Lời mời vào app"),
	"tai_khoan_san_sang": ("nv", "Tài khoản đã sẵn sàng"),
	"ho_so_nhan_su": ("nv", "Hồ sơ nhân sự"),
	"thong_bao_noi_bo": ("tb", "Thông báo nội bộ"),
	"dat_lai_mat_khau": ("tb", "Đặt lại mật khẩu"),
}

# Thư soạn bằng nút Email của ERPNext không qua thu_khung: chọn banner theo
# loại chứng từ. Chỉ những loại khai ở đây mới bị đụng tới.
THEO_CHUNG_TU = {
	"Purchase Order": "don_mua_hang",
	"Request for Quotation": "yeu_cau_bao_gia",
	"Quotation": "bang_bao_gia",
}

DAU_VET = "/images/thu/banner-"


def tep(ma):
	"""Tên tệp ảnh của một banner. Mã lạ thì báo lỗi ngay, không đoán."""
	if ma not in BANNER:
		raise ValueError("Chưa có banner thư tên %s." % ma)
	return "banner-%s.png" % ma


def mau(ma):
	"""(màu nền, màu chữ) khi ảnh chưa tải."""
	return NHOM[BANNER[ma][0]]


def anh(ma, goc=""):
	"""Thẻ ảnh banner, co theo màn hình."""
	return (
		'<img src="%s/assets/vagabond/images/thu/%s" width="%d" height="%d" alt="%s - The Vagabond Pâtisserie" '
		'style="display:block;width:100%%;max-width:%dpx;height:auto;border:0;'
		'font-family:%s;font-size:20px;line-height:1.4;font-weight:bold;color:%s">'
	) % (escape(goc or "", quote=True), tep(ma), RONG, CAO, escape(BANNER[ma][1], quote=True), RONG, PHONG, mau(ma)[1])


def gan_dau(noi_dung, ma, goc=""):
	"""Đặt banner lên trên một thân thư có sẵn. Đã có banner thì trả nguyên."""
	s = str(noi_dung or "")
	if DAU_VET in s:
		return s
	if not re.search(r"<[a-zA-Z/!]", s):
		# Chữ thường: gắn HTML vào là mất xuống dòng, nên đổi sang HTML trước.
		s = escape(s, quote=False).replace("\n", "<br>")
	return (
		'<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" border="0" '
		'style="width:100%%;max-width:%dpx;margin:0 0 24px"><tr><td bgcolor="%s">%s</td></tr></table>%s'
	) % (RONG, mau(ma)[0], anh(ma, goc), s)


def banner_cho(thu):
	"""Mã banner cho một thư soạn trên Desk, hoặc chuỗi rỗng nếu không đụng tới."""
	if str(thu.get("sent_or_received") or "") != "Sent":
		return ""
	if str(thu.get("communication_medium") or "") != "Email":
		return ""
	if str(thu.get("communication_type") or "Communication") != "Communication":
		return ""
	return THEO_CHUNG_TU.get(str(thu.get("reference_doctype") or ""), "")


# ------------------------------------------------------------- chạm hệ

def gan_thu_desk(doc, method=None):
	"""Communication before_insert: gắn banner vào thư gửi từ nút Email.

	Hỏng gì cũng CHO THƯ ĐI như cũ: thà thiếu banner còn hơn chặn đơn mua
	(16/08/2026 một hook làm cả tiệm không gửi được thư bốn ngày).
	"""
	ma = banner_cho(doc)
	if not ma:
		return
	try:
		from vagabond.thu_khung import goc_anh

		goc = goc_anh()
		# Không có địa chỉ gốc thì ảnh thành ô vỡ: gửi thư như cũ.
		if not goc:
			return
		doc.content = gan_dau(doc.get("content"), ma, goc)
	except Exception:
		import frappe

		frappe.log_error(frappe.get_traceback(), "thu_banner: khong gan duoc banner")
