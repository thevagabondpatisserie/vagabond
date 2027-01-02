# -*- coding: utf-8 -*-
"""Hết ngày là ghi sổ và xuất hoá đơn, còn thiếu gì thì nhắc sau (v1401).

Anh Việt 02/01/2027: "tất cả các phép kiểm dù dưới hình thức nào không được phép chặn việc xuất hóa đơn. Cứ xuất
rồi sau đấy nếu như mà có sai thì tự hủy hoặc là đi xuất bù. Dù sót phương thức thanh toán, sót bất cứ cái gì đều
có thể xuất được hóa đơn hết." (QT-34). Đây là chính sách tự động cho đường ghi sổ này (H10.5).

Cách làm: nơi ghi sổ đặt `doc.flags.vgb_thieu = []`. Phép kiểm nào trước đây ném lỗi thì nay ghi mã thiếu vào danh
sách đó rồi cho đi tiếp. Lúc ghi sổ mã thiếu nằm lại ở ô `vgb_thieu_khi_ghi`, soat_tu_don đọc ô này để nhắc.
Không đặt cờ thì mọi phép kiểm y như cũ: trong ngày, lúc lưu đơn, nhân viên vẫn được nhắc điền cho đủ.

Sổ cái khi thiếu: toàn bộ tiền nằm ở phải thu khách hàng (131), KHÔNG tự sinh chứng từ thu tiền, vì chưa biết
tiền vào đâu. Kế toán gắn tiền sau. Đơn hàng tặng chưa duyệt, phiếu tạm tính, đơn 0 đồng chưa có giá không đi đường này.
"""

O = "vgb_thieu_khi_ghi"

THIEU = {
	"chua_pt": "chưa có phương thức thanh toán",
	"pt_sai_nguon": "phương thức không hợp với nguồn đơn",
	"thieu_nguon": "chưa có nguồn đơn",
	"chua_ve_tien": "chưa khớp được tiền chuyển khoản",
	"thieu_ma": "mã tham chiếu còn trống hoặc sai dạng",
	"thieu_khach_no": "bán công nợ chưa chọn khách",
	"lech_dong": "các dòng thanh toán không cộng đủ tổng đơn",
	"thieu_so_du": "số dư trả trước của khách không đủ",
	"nguoi_mua": "thông tin người mua trên hoá đơn sai, tờ đã xuất bỏ phần sai",
}
# KHONG_VE_TIEN: thiếu mấy thứ này không làm lung lay việc tiền đã về đâu.
# KHONG_GHI: những tờ máy vẫn không tự ghi sổ. Còn lại hết ngày là đi.
KHONG_VE_TIEN = {"nguoi_mua", "thieu_nguon"}
KHONG_GHI = {"tam_tinh", "tang_cho_duyet", "tang_tu_choi", "tang_chua_khai", "don_0_dong"}


def den_luc(gio, gio_chuoi, ngay_ban, hom_nay):
	"""THUẦN: đơn đã tới lúc phải xuất dù thiếu chưa: đơn ngày trước, hoặc hôm nay từ giờ chuỗi cuối ngày."""
	ngay_ban, hom_nay = str(ngay_ban or "")[:10], str(hom_nay)[:10]
	return ngay_ban < hom_nay or (ngay_ban == hom_nay and str(gio) >= str(gio_chuoi or "23:00"))


def mst_sai_so_kiem(mst):
	"""THUẦN: mã số thuế 10 hay 13 số có số kiểm tra (số thứ mười) không khớp chín số đầu. m-invoice từ chối các mã này
	nên tờ nằm kẹt (ba tờ ngày 31/12/2026). Mã 12 số là số định danh, không có số kiểm tra: không xét."""
	so = "".join(c for c in str(mst or "") if c in "0123456789")
	if len(so) not in (10, 13):
		return False
	con = sum(int(a) * b for a, b in zip(so[:9], (31, 29, 23, 19, 17, 13, 7, 5, 3))) % 11
	return con > 0 and int(so[9]) != 10 - con


def tien_chua_chac(doc):
	"""Tờ đang đi đường không chặn và có điều thiếu dính tới tiền: không tự sinh chứng từ thu."""
	return bool(set(ds_thieu(doc) or ()) - KHONG_VE_TIEN)


def ds_thieu(doc):
	"""Danh sách đang gom của tờ này; None khi tờ không đi đường không chặn."""
	co = getattr(doc, "flags", None)
	t = co.get("vgb_thieu") if hasattr(co, "get") else getattr(co, "vgb_thieu", None)
	return t if isinstance(t, list) else None


def them(doc, ma):
	t = ds_thieu(doc)
	if t is None:
		return False
	if ma not in t:
		t.append(ma)
	return True


def qua(doc, ma, ham, *a, **k):
	"""Chạy một phép kiểm. Đường thường: lỗi ném như cũ. Đường không chặn: ghi mã thiếu, trả None.

	Chỉ nuốt lỗi NGHIỆP VỤ. Lỗi máy (khoá dòng, mất kết nối) vẫn ném để nhịp sau làm lại. Lùi điểm lưu để phép
	kiểm dở dang không để lại gì."""
	if ds_thieu(doc) is None:
		return ham(*a, **k)
	import frappe

	frappe.db.savepoint("qua_phep_kiem")
	try:
		return ham(*a, **k)
	except (frappe.ValidationError, ValueError):
		frappe.db.rollback(save_point="qua_phep_kiem")
		frappe.local.message_log = []
		them(doc, ma)
		return None


def cau(cac_ma):
	"""THUẦN: câu người đọc hiểu, từ danh sách mã hoặc chuỗi lưu trong ô."""
	ds = cac_ma.split(",") if isinstance(cac_ma, str) else list(cac_ma or [])
	return ", ".join(THIEU.get(m, m) for m in ds if m)


def con_thieu(r, khach_le="", tien_ve=0, ma_dung=None, mua_dung=None):
	"""THUẦN: các mã còn thiếu THẬT của tờ đã ghi sổ: người đã bổ sung, tiền đã về thì tự hết nhắc.

	ma_dung: hàm (phương thức, mã) cho biết mã đã đúng dạng chưa; có chữ trong ô chưa đủ để coi là đã sửa.
	mua_dung: hàm (tờ) cho biết thông tin người mua trên tờ bây giờ đã đúng chưa (v1415). Không đưa vào thì coi là chưa."""
	du, ma = float(r.get("outstanding_amount") or 0) <= 0, (r.get("vgb_ma_tham_chieu") or "").strip()
	xong = {
		"chua_pt": bool((r.get("vgb_pt_thanh_toan") or "").strip()),
		"thieu_ma": ma_dung(r.get("vgb_pt_thanh_toan"), ma) if ma_dung else bool(ma),
		"thieu_khach_no": bool((r.get("vgb_khach_no") or "").strip()) or (r.get("customer") or "") not in ("", khach_le),
		"chua_ve_tien": bool((r.get("vgb_gd_sepay") or "").strip()) or float(tien_ve or 0) >= float(r.get("grand_total") or 0) - 1,
		"nguoi_mua": bool(mua_dung and mua_dung(r)),
		"thieu_nguon": bool((r.get("custom_nguon") or "").strip()),
	}
	return [m for m in str(r.get(O) or "").split(",") if m and not xong.get(m) and not (du and m not in KHONG_VE_TIEN)]


def ghi_dau(doc, method=None):
	"""Hook before_submit, sau mọi phép kiểm: để lại mã thiếu trên tờ. Ô không nhận giá trị từ ngoài gửi vào."""
	t = ds_thieu(doc)
	doc.set(O, ",".join(t) if t else None)
	if t:
		dong = "Hết ngày máy xuất hoá đơn khi %s." % cau(t)
		cu = (doc.get("vgb_ghi_chu_doi_soat") or "").strip()
		doc.set("vgb_ghi_chu_doi_soat", (cu + " | " + dong) if cu else dong)
