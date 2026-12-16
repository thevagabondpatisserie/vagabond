"""v839 (Thu mua báo 16/12/2026): Việc cần làm thư hoá đơn và việc nhắc người mới, ca tích hợp THẬT.

Tầng khung chốt cửa sổ 14 ngày, tên nhà cung cấp, khoá dòng bằng bản giả. Tầng này hỏi điều bản giả
không trả lời được: ô Select của doctype thật nhận trạng thái mới "Đã xử lý tay" (doctype đã đồng bộ),
câu `select ... for update` trên bảng thật chạy được, lọc `creation >=` và `name in` của Frappe thật
trả đúng dòng, bấm đóng lần hai không ghi đè, và lọc phiếu onboard theo người đề xuất đọc đúng ô thật.

Dữ liệu giả (nhà cung cấp, số hoá đơn, đường dẫn), mã thư ngẫu nhiên, điểm lưu của nen.py. Ca chỉ đọc
và sửa các dòng do chính ca tạo (chi_ma); phép kiểm cuối chứng minh dòng thư có sẵn trên site giữ nguyên.
"""

import uuid

import frappe

from vagabond import hoa_don_thu as hdt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


def _thu(trang_thai, so_ngay, ncc="CÔNG TY TNHH KT839 MẪU", so="00839"):
	tag = uuid.uuid4().hex[:8]
	d = frappe.get_doc({"doctype": hdt.DT, "tieu_de": "%s GỬI HÓA ĐƠN ĐIỆN TỬ SỐ %s CHO CÔNG TY MUA MẪU" % (ncc, so),
		"nguoi_gui": "hoadon@kt839.example.com", "uid": "kt839-" + tag, "message_id": "<kt839-%s@example.com>" % tag,
		"trang_thai": trang_thai, "duong_dan": "https://tracuu.example.com/hd?ma=KT839" + tag,
		"gui_luc": frappe.utils.add_days(frappe.utils.now_datetime(), -so_ngay)})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((hdt.DT, d.name))
	# Ngày tạo là mốc cửa sổ khi lọc; đặt lùi đúng số ngày của ca.
	frappe.db.set_value(hdt.DT, d.name, "creation", frappe.utils.add_days(frappe.utils.now_datetime(), -so_ngay), update_modified=False)
	return d.name


@ca("v839 thư hoá đơn trên Việc cần làm: đúng cửa sổ 14 ngày, thẻ có tên NCC và số HĐ, nút đóng ghi trạng thái mới trên doctype thật, bấm lần hai không ghi đè")
def _thu_hoa_don():
	that = {r.name: (r.trang_thai, r.ghi_chu) for r in frappe.get_all(hdt.DT, fields=["name", "trang_thai", "ghi_chu"], limit_page_length=0)}
	moi = _thu(hdt.TT_LINK, 2)
	cu = _thu(hdt.TT_LINK, 40)
	cho = _thu(hdt.TT_CHO, 5)
	ma = [moi, cu, cho]
	ra = {d["ma"]: d for d in hdt.viec({"Purchase Manager"}, chi_ma=ma)}
	la("thư 2 ngày và chờ khớp 5 ngày là việc; thư 40 ngày không", sorted(ra), sorted([moi, cho]))
	la("thẻ có tên NCC và số HĐ", ra[moi]["tieu"], "CÔNG TY TNHH KT839 MẪU · HĐ 00839")
	la("vai bếp không có việc", hdt.viec({"Manufacturing User"}, chi_ma=ma), [])
	x = hdt.xem(moi)
	dung("màn thư có đường dẫn và nút đóng", x["duong_dan"] and x["dong_duoc"] == 1)
	kq = hdt.dong(moi, "da_dinh")
	la("đóng: trạng thái mới lưu được", (kq.get("trang_thai"), frappe.db.get_value(hdt.DT, moi, "trang_thai")), (hdt.TT_DONG, hdt.TT_DONG))
	ghi = frappe.db.get_value(hdt.DT, moi, "ghi_chu")
	kq = hdt.dong(moi, "khong_can", "bấm lại")
	la("bấm lần hai: đã xử lý, ghi chú giữ nguyên", (kq.get("da_xu_ly"), frappe.db.get_value(hdt.DT, moi, "ghi_chu")), (1, ghi))
	dung("thư đã đóng rời Việc cần làm", moi not in {d["ma"] for d in hdt.viec({"Purchase Manager"}, chi_ma=ma)})
	try:
		hdt.dong(cho, "khong_can", "")
		chan = False
	except frappe.ValidationError:
		chan = True
	dung("Không cần mà trống lý do bị chặn", chan and frappe.db.get_value(hdt.DT, cho, "trang_thai") == hdt.TT_CHO)
	sau = {r.name: (r.trang_thai, r.ghi_chu) for r in frappe.get_all(hdt.DT, filters={"name": ["in", list(that) or [""]]},
		fields=["name", "trang_thai", "ghi_chu"], limit_page_length=0)}
	# Không in dòng thật ra log CI (repo công khai): chỉ so bằng nhau và đếm.
	dung("dòng thư thật trên site giữ nguyên (%d dòng)" % len(that), sau == that)
