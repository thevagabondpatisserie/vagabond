# -*- coding: utf-8 -*-
"""Trợ lý hiểu cách gõ khác của cùng một chữ (anh Việt 08/12/2026).

Anh hỏi trợ lý "gởi mail cho nhân sự onboard ở đâu" và nhận "chưa có tài
liệu", trong khi sổ tay có sẵn mục "Đề xuất onboard người mới và gửi Phòng
Nhân sự". Sổ tay không thiếu: bộ chọn mục cần mục sát nhất phủ 4 trên 5 chữ
chính của câu hỏi, mà "gởi" bỏ dấu thành "goi" (không phải "gui") và "mail"
khác "email", nên mục chỉ phủ 3.

Ca dưới chạy ĐÚNG câu đó trên sổ tay THẬT, và chốt hai điều ngược lại: đổi
"gởi" không được làm hỏng "gọi" (gọi xe) hay "gói" (gói chức vụ), và câu
ngoài lề vẫn bị chặn.

Toàn phép thuần, không Frappe, không requests.
"""

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_so_tay_554 import _so_tay_that
from vagabond.khung.kiem_thu.thu_tro_ly import T

# Câu THẬT anh Việt hỏi trên site, và mục phải đứng đầu.
CAU_BIEN_THE = (
	("gởi mail cho nhân sự onboard ở đâu", "Đề xuất onboard người mới và gửi Phòng Nhân sự"),
	("Gởi e-mail onboard cho Adecco", "Đề xuất onboard người mới và gửi Phòng Nhân sự"),
	("mời tài khoản Phòng Nhân sự ở đâu", "Mời nhân viên và tài khoản Phòng Nhân sự"),
	("link đăng ký chấm công cho nhân viên mới", "Mời nhân viên và tài khoản Phòng Nhân sự"),
)


@ca("tro ly 08/12: gởi la gửi, mail la email; goi, gói, gọi giu nguyen")
def _bien_the():
	tk = T["tu_khoa"]
	la("gởi mail = gửi email", tk("gởi mail"), tk("gửi email"))
	la("GỞI viet hoa", tk("GỞI MAIL"), tk("gửi email"))
	la("e-mail", tk("e-mail"), {"email"})
	dung("gọi xe khong thanh gửi", "gui" not in tk("gọi xe") and "goi" in tk("gọi xe"))
	dung("gói chức vụ khong thanh gửi", "gui" not in tk("gói chức vụ"))
	la("gởi nam trong chu dai hon thi khong doi", tk("agởi"), {"agoi"})


@ca("tro ly 08/12: cau that 'gởi mail ... onboard' ra muc onboard o dau")
def _cau_that():
	st = _so_tay_that()
	for cau, ten in CAU_BIEN_THE:
		ra = T["chon_muc"](cau, st)
		dung("co tu lieu: " + cau, bool(ra))
		if ra:
			la("muc dau: " + cau, ra[0]["ten"], ten)


@ca("tro ly 08/12: doi bien the khong mo cua cho cau ngoai le")
def _ngoai_le():
	st = _so_tay_that()
	for cau in ("gởi mail cho bạn gái", "giá vàng hôm nay bao nhiêu"):
		la("chan: " + cau, T["chon_muc"](cau, st), [])
