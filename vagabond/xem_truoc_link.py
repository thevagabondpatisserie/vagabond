# -*- coding: utf-8 -*-
"""Thẻ xem trước khi dán link vào Zalo, Messenger: ảnh, tiêu đề, câu mô tả của TỪNG loại link. Một nguồn.

Anh Việt 30/12/2026: "mấy link supplier với link hr hay link delivery là em phải sửa những cái này sao cho đẹp, hợp
với link đó nhé, dare to know là khẩu hiệu cho nhân viên nội bộ thôi, ai lại đi quảng cáo ra ngoài".

  - Link gửi ra ngoài: mỗi loại một dòng ở LOAI, ảnh 1200x630 trong public/images/xem_truoc/khach, cùng
    mẫu với hình link app (31/12/2026). Đổi hình thì ĐỔI TÊN TỆP: Zalo, Messenger giữ ảnh cũ theo địa chỉ ảnh.
    Năm tệp .jpg ở thư mục trên là địa chỉ ảnh của các link đã gửi trước v1288. 01/01/2027: ruột đã thay bằng hình mới để
    thẻ Zalo lưu sẵn cũng đổi theo. Hình cũ của link app là /files/og-vagabond-app.jpg, thay bằng bản vá v1334.
  - Link app nội bộ (tên miền app): mỗi loại việc một hình, tiêu đề là tên màn. Xem hinh_link_app.py.
  - Câu chữ là CHUNG cho mọi người nhận: ứng dụng nhắn tin lưu lại thẻ này nên không ghi tên công ty, tên khách, số tiền.

Thêm trang mới gửi người ngoài thì thêm dòng ở LOAI, rồi: trang trong templates/ đặt {{XEM_TRUOC}} vào <head>; trang
trong www/ đặt {{ vgb_xem_truoc or "" }} vào <head> và khai đường ở DUONG_KHACH.
"""

import html

TIEM = "The Vagabond Pâtisserie"
# Ảnh luôn lấy ở tên miền chính: mọi máy đọc link đều mở được, không theo tên miền đang mở trang.
GOC_ANH = "https://thevagabondpatisserie.com/assets/vagabond/images/xem_truoc/khach/"
DAU = "{{XEM_TRUOC}}"

# loại: (tệp ảnh, tiêu đề, mô tả)
LOAI = {
	"ncc": ("ncc.png", "Cổng hợp tác nhà cung cấp",
		"Quý công ty xem đơn mua hàng, đối chiếu công nợ và các khoản đã thanh toán. Đăng nhập bằng mã gửi qua email."),
	"bao_gia_in": ("bao-gia-in.png", "Yêu cầu báo giá in",
		"Quý đơn vị xem quy cách, tải file in và gửi báo giá ngay trên trang này."),
	"nhan_su": ("nhan-su.png", "Bức tranh nhân sự",
		"Dành cho Phòng Nhân sự: nhân viên mới, nghỉ việc, thay đổi và ngày phép. Đăng nhập bằng email được cấp."),
	"giao_hang": ("giao-hang.png", "Theo dõi giao hàng",
		"Quý khách xem đơn bánh đang ở bước nào và giờ giao dự kiến."),
	"don_hang": ("don-hang.png", "Quản lý đơn đặt hàng",
		"Quý khách xem bánh đã đặt, thanh toán và theo dõi đơn trên cùng một trang."),
	# v1288 (anh Việt 31/12/2026: "vẽ thumbnail cho chúng nó hết nhé, gửi đi cho đẹp"): trang khách trước đây chưa có thẻ.
	"dat_ban": ("dat-ban.png", "Đặt bàn",
		"Quý khách chọn ngày, giờ và chỗ ngồi tại The Vagabond."),
	"club": ("club.png", "The Vagabond Club",
		"Quý khách xem điểm tích luỹ, hạng thành viên và ưu đãi của mình."),
	"banh_si": ("banh-si.png", "Hợp tác bánh sỉ",
		"Bánh Pháp thủ công cho quán cà phê, khách sạn, nhà hàng. Quý đơn vị đăng ký hợp tác tại đây."),
	"bang_gia_si": ("bang-gia-si.png", "Bảng giá bánh sỉ",
		"Quý đơn vị xem bảng giá sỉ do The Vagabond gửi riêng."),
	"tra_the": ("tra-the.png", "Thanh toán bằng thẻ",
		"Quý khách thanh toán phiếu bằng thẻ trên cổng thanh toán của ngân hàng."),
	"xhd": ("xhd.png", "Thông tin xuất hoá đơn",
		"Quý khách điền thông tin để The Vagabond xuất hoá đơn điện tử."),
	"chinh_sach": ("chinh-sach.png", "Chính sách khách hàng",
		"Điều khoản, giao hàng, đổi trả và bảo mật thông tin tại The Vagabond."),
	"ung_tuyen": ("ung-tuyen.png", "Nộp hồ sơ ứng tuyển",
		"Xem vị trí đang tuyển và nộp hồ sơ vào The Vagabond."),
}

# Đường của trang khách -> loại. Trang đơn và /xhd là Web Page, Frappe tự dựng <head> từ metatags; trang trong www tự viết
# <head> nên lấy đoạn thẻ dựng sẵn ở biến vgb_xem_truoc. Hook ngu_canh đặt cả hai.
DUONG_KHACH = {
	"/don-hang": "don_hang", "/thanh-toan-don": "don_hang", "/tt": "don_hang", "/banh/xong": "don_hang", "/web_moi/banh/xong": "don_hang",
	"/dat-ban": "dat_ban", "/thanh-vien": "club", "/banh-si": "banh_si", "/web_moi/banh-si": "banh_si",
	"/bang-gia-si": "bang_gia_si", "/tra-the": "tra_the", "/xhd": "xhd", "/ung-tuyen": "ung_tuyen",
	"/chinh-sach-bao-mat": "chinh_sach", "/dieu-khoan": "chinh_sach", "/giao-hang-doi-tra": "chinh_sach",
	"/web_moi/chinh-sach-bao-mat": "chinh_sach", "/web_moi/dieu-khoan": "chinh_sach", "/web_moi/giao-hang-doi-tra": "chinh_sach",
}


def the(loai):
	"""THUẦN: các thẻ xem trước của một loại link, theo thứ tự."""
	anh, tua, mt = LOAI[loai]
	tua, anh = "%s · %s" % (tua, TIEM), GOC_ANH + anh
	return {
		"title": tua, "description": mt,
		"og:type": "website", "og:site_name": TIEM, "og:title": tua, "og:description": mt,
		"og:image": anh, "og:image:width": "1200", "og:image:height": "630",
		"twitter:card": "summary_large_image", "twitter:title": tua, "twitter:description": mt, "twitter:image": anh,
	}


def chen(trang, loai):
	"""THUẦN: đặt thẻ vào chỗ {{XEM_TRUOC}} đầu tiên của trang tự dựng (nằm trong <head>, trước mọi chữ người dùng gõ)."""
	return trang.replace(DAU, doan_the(loai), 1)


def doan_the(loai, ca_mo_ta=True):
	"""THUẦN: đoạn <meta> của một loại. ca_mo_ta=False thì bỏ thẻ description vì trang đã tự viết."""
	return doan(the(loai), ca_mo_ta)


def doan(tags, ca_mo_ta=True):
	"""THUẦN: bảng thẻ -> đoạn <meta>."""
	return "\n".join('<meta %s="%s" content="%s">' % ("property" if k.startswith("og:") else "name", k, html.escape(str(v), quote=True))
		for k, v in tags.items() if k != "title" and (ca_mo_ta or k != "description"))


def danh_dau(doan_meta):
	"""Đánh dấu là HTML để Jinja không thoát ký tự lần nữa."""
	try:
		from markupsafe import Markup
	except ImportError:  # máy kiểm thử không có Jinja
		Markup = str
	return Markup(doan_meta)


def loai_theo_duong(duong):
	"""THUẦN: đường trang khách -> loại thẻ; đường khác thì ""."""
	d = "/" + str(duong or "").split("?")[0].strip("/")
	return next((loai for x, loai in DUONG_KHACH.items() if d == x or d.startswith(x + "/")), "")


def la_trang_404(context):
	"""THUẦN: Frappe lưu đệm MỘT trang 404 cho mọi link hỏng, ở mọi tên miền: đặt thẻ vào đó là link hỏng nào cũng hiện
	hình của link hỏng đầu tiên (thấy trên site 31/12/2026)."""
	return str((context or {}).get("path") or "") == "404"


def ngu_canh(context=None):
	"""Hook update_website_context, chạy sau og_theo_ten_mien. Hỏng thì trang vẫn mở, chỉ mất thẻ đẹp."""
	try:
		import frappe
		loai = "" if context is None or la_trang_404(context) else loai_theo_duong(frappe.local.request.path)
		if loai:
			tags = context.get("metatags") or {}
			tags.update(the(loai))
			context["metatags"] = tags
			context["vgb_xem_truoc"] = danh_dau(doan_the(loai, ca_mo_ta=False))
	except Exception:
		pass
	return context
