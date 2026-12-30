# -*- coding: utf-8 -*-
"""Thẻ xem trước khi dán link vào Zalo, Messenger: ảnh, tiêu đề, câu mô tả của TỪNG loại link. Một nguồn.

Anh Việt 30/12/2026: "mấy link supplier với link hr hay link delivery là em phải sửa những cái này sao cho đẹp, hợp
với link đó nhé, dare to know là khẩu hiệu cho nhân viên nội bộ thôi, ai lại đi quảng cáo ra ngoài".

  - Link gửi ra ngoài: mỗi loại một dòng ở LOAI, ảnh 1200x630 trong public/images/xem_truoc, cùng bộ với banner email.
  - Link app nội bộ (tên miền app): giữ ảnh "Dare to Know", tiêu đề là tên màn. Xem lib.og_theo_ten_mien.
  - Câu chữ là CHUNG cho mọi người nhận: ứng dụng nhắn tin lưu lại thẻ này nên không ghi tên công ty, tên khách, số tiền.

Thêm trang mới trên tên miền gửi người ngoài thì thêm dòng ở LOAI và đặt {{XEM_TRUOC}} vào <head> của mẫu trang.
"""

import html

TIEM = "The Vagabond Pâtisserie"
# Ảnh luôn lấy ở tên miền chính: mọi máy đọc link đều mở được, không theo tên miền đang mở trang.
GOC_ANH = "https://thevagabondpatisserie.com/assets/vagabond/images/xem_truoc/"
DAU = "{{XEM_TRUOC}}"

# loại: (tệp ảnh, tiêu đề, mô tả)
LOAI = {
	"ncc": ("ncc.jpg", "Cổng hợp tác nhà cung cấp",
		"Quý công ty xem đơn mua hàng, đối chiếu công nợ và các khoản đã thanh toán. Đăng nhập bằng mã gửi qua email."),
	"bao_gia_in": ("bao-gia-in.jpg", "Yêu cầu báo giá in",
		"Quý đơn vị xem quy cách, tải file in và gửi báo giá ngay trên trang này."),
	"nhan_su": ("nhan-su.jpg", "Bức tranh nhân sự",
		"Dành cho Phòng Nhân sự: nhân viên mới, nghỉ việc, thay đổi và ngày phép. Đăng nhập bằng email được cấp."),
	"giao_hang": ("giao-hang.jpg", "Theo dõi giao hàng",
		"Quý khách xem đơn bánh đang ở bước nào và giờ giao dự kiến."),
	"don_hang": ("don-hang.jpg", "Quản lý đơn đặt hàng",
		"Quý khách xem bánh đã đặt, thanh toán và theo dõi đơn trên cùng một trang."),
}

# Trang đơn của khách là Web Page (trang/tt.html), Frappe tự dựng <head>: thay thẻ bằng hook ngu_canh.
DUONG_DON = ("/don-hang", "/thanh-toan-don", "/tt")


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
	dong = "\n".join('<meta %s="%s" content="%s">' % ("property" if k.startswith("og:") else "name", k, html.escape(v, quote=True))
		for k, v in the(loai).items() if k != "title")
	return trang.replace(DAU, dong, 1)


def la_trang_don(duong):
	"""THUẦN: đường này là trang đơn, trang thanh toán của khách."""
	d = "/" + str(duong or "").split("?")[0].strip("/")
	return any(d == x or d.startswith(x + "/") for x in DUONG_DON)


def ngu_canh(context=None):
	"""Hook update_website_context, chạy sau og_theo_ten_mien. Hỏng thì trang vẫn mở, chỉ mất thẻ đẹp."""
	try:
		import frappe
		if context is not None and la_trang_don(frappe.local.request.path):
			tags = context.get("metatags") or {}
			tags.update(the("don_hang"))
			context["metatags"] = tags
	except Exception:
		pass
	return context
