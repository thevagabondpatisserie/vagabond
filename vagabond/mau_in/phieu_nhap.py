"""Số in trên mẫu Phiếu nhập kho (vagabond/mau_in/phieu_nhap_kho.html).

Thu mua (10/12/2026) xin bản in PNK CÓ SẴN số thực nhận sau khi kho đã xác
nhận nhập trên app, để lưu cùng hoá đơn, đối chiếu với nhà cung cấp. Bản in
lúc kiểm hàng thì giữ nguyên ô trống để ghi tay.

Cách chọn, không thêm nút hay mẫu in mới:
  - phiếu NHÁP (docstatus 0): ô SL thực nhận, HSD để trống như cũ;
  - phiếu ĐÃ NHẬP KHO (docstatus 1): điền số kho đã xác nhận (qty của dòng,
    tức số được ghi vào kho) và HSD của lô;
  - phiếu ĐÃ HUỶ (docstatus 2): để trống, số trên phiếu huỷ không còn là số
    kho nhận;
  - phiếu TRẢ HÀNG nhà cung cấp (is_return = 1, xem tra_ncc.py) cũng là
    Purchase Receipt, số lượng âm: để trống như cũ, không đóng dấu đã nhập
    kho (Codex #706).

Phần thuần (`dung_dong`) không chạm Frappe để ca kiểm chạy được trên CI.
"""

EPS = 1e-9


def _so(v):
	try:
		return float(v or 0)
	except (TypeError, ValueError):
		return 0.0


def _lay(r, k):
	if isinstance(r, dict):
		return r.get(k)
	return getattr(r, k, None)


def so_in(v):
	"""Số in trên phiếu: phần nghìn bằng dấu phẩy như bản cũ, giữ tới 3 số
	lẻ (2,5 kg không bị làm tròn thành 2). None in ra chuỗi rỗng."""
	if v is None:
		return ""
	x = round(_so(v), 3)
	if abs(x - round(x)) < EPS:
		return "{:,.0f}".format(x)
	return "{:,.3f}".format(x).rstrip("0").rstrip(".")


def dung_dong(docstatus, dong, sl_dat_po=None, han_dong=None, la_tra=False):
	"""Dựng số in cho từng dòng.

	docstatus: trạng thái phiếu.
	dong: danh sách dòng Purchase Receipt Item (dict hoặc đối tượng).
	sl_dat_po: {tên dòng: số đặt trên đơn mua} cho dòng có nối đơn mua.
	han_dong: {tên dòng: "dd-mm-yyyy"} HSD đã đọc của dòng.
	la_tra: phiếu trả hàng nhà cung cấp (is_return), không phải phiếu nhập.

	Trả về {"da_nhap": bool, "dong": [...], "tong_dat": số, "tong_nhan": số hoặc None}.
	Mỗi dòng: sl_dat, sl_nhan (None khi để trống), sl_dat_in, sl_nhan_in (chuỗi
	đã định dạng), hsd (chuỗi, "" khi trống),
	tra_lai (số bị từ chối, 0 khi không có).
	"""
	sl_dat_po = sl_dat_po or {}
	han_dong = han_dong or {}
	da_nhap = docstatus == 1 and not la_tra
	ra, tong_dat, tong_nhan = [], 0.0, 0.0
	for r in dong or []:
		ten = _lay(r, "name")
		qty = _so(_lay(r, "qty"))
		# Số đặt: lấy theo dòng đơn mua khi có, kể cả khi đơn ghi 0.
		sl_dat = _so(sl_dat_po[ten]) if ten in sl_dat_po and sl_dat_po[ten] is not None else qty
		tong_dat += sl_dat
		if da_nhap:
			tong_nhan += qty
			ra.append({
				"sl_dat": sl_dat,
				"sl_dat_in": so_in(sl_dat),
				"sl_nhan": qty,
				"sl_nhan_in": so_in(qty),
				"hsd": han_dong.get(ten) or "",
				"tra_lai": _so(_lay(r, "rejected_qty")),
				# Số đặt là số của CẢ dòng đơn mua, đơn giao nhiều đợt thì
				# đợt sau nhỏ hơn số đặt mà không phải thiếu: không ghi
				# "thiếu/dư" ở đây, chỉ ghi phần bị từ chối nếu có.
				"ghi_chu": ("Trả lại " + so_in(_lay(r, "rejected_qty"))) if _so(_lay(r, "rejected_qty")) > EPS else "",
			})
		else:
			ra.append({"sl_dat": sl_dat, "sl_dat_in": so_in(sl_dat), "sl_nhan": None,
				"sl_nhan_in": "", "hsd": "", "tra_lai": 0.0, "ghi_chu": ""})
	return {
		"da_nhap": da_nhap,
		"dong": ra,
		"tong_dat": tong_dat,
		"tong_nhan": tong_nhan if da_nhap else None,
		"tong_dat_in": so_in(tong_dat),
		"tong_nhan_in": so_in(tong_nhan) if da_nhap else "",
	}


def _ngay(d):
	if not d:
		return ""
	s = str(d)[:10]
	p = s.split("-")
	if len(p) == 3 and len(p[0]) == 4:
		return "%s-%s-%s" % (p[2], p[1], p[0])
	return s


def han_cua_dong(r, doc_lo, doc_goi):
	"""HSD của một dòng: lô ghi thẳng trên dòng, hoặc các lô trong gói lô
	(serial_and_batch_bundle của ERPNext v16). Nhiều lô khác hạn thì in đủ,
	cách nhau dấu phẩy. doc_lo(ten_lo) trả expiry_date; doc_goi(ten_goi)
	trả danh sách tên lô."""
	lo = []
	if _lay(r, "batch_no"):
		lo.append(_lay(r, "batch_no"))
	elif _lay(r, "serial_and_batch_bundle"):
		lo.extend(x for x in (doc_goi(_lay(r, "serial_and_batch_bundle")) or []) if x)
	han = []
	for x in lo:
		h = _ngay(doc_lo(x))
		if h and h not in han:
			han.append(h)
	return ", ".join(han)


def pnk_so_in(doc):
	"""Hàm Jinja cho mẫu in Phiếu nhập kho (khai trong hooks.jinja)."""
	import frappe

	dong = list(doc.items or [])
	sl_dat_po = {}
	for r in dong:
		if r.get("purchase_order_item"):
			sl_dat_po[r.name] = frappe.db.get_value("Purchase Order Item", r.purchase_order_item, "qty")
	la_tra = bool(doc.get("is_return"))
	han_dong = {}
	if doc.docstatus == 1 and not la_tra:
		def doc_lo(ten):
			return frappe.db.get_value("Batch", ten, "expiry_date")

		def doc_goi(ten):
			return [x.batch_no for x in frappe.get_all(
				"Serial and Batch Entry", filters={"parent": ten},
				fields=["batch_no"], order_by="idx asc", limit_page_length=0)]

		for r in dong:
			han_dong[r.name] = han_cua_dong(r, doc_lo, doc_goi)
	return dung_dong(doc.docstatus, dong, sl_dat_po, han_dong, la_tra=la_tra)
