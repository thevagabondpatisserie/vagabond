# -*- coding: utf-8 -*-
"""Mốc kiểm kê: chứng từ vào sổ SAU lần đếm mà hàng đã đi hoặc đã về TRƯỚC lần đếm.

Số đếm đã phản ánh lượng hàng đó, nên ghi thêm vào hôm nay là tính hai lần. Cả tiệm chỉ có một
chỗ trả lời câu "món này ở kho này đã đếm sau lúc đó chưa" là tệp này. Nơi dùng:
trừ bù hoá đơn (tru_kho_bu), hoá đơn đổi ngày (hach_toan_kho), ghi sổ xuất huỷ (xuat_kho),
duyệt phần giao dư (nhan_du), nhận hàng nhập máy muộn (nhan_hang). Máy ghi sản xuất ban đêm có phép riêng vì phải tách một mẻ
thành hai phần quanh lần đếm (may_ghi_sx).

Đọc cả hai nguồn: sổ kho của Stock Reconciliation, và Phiếu kiểm kê đã ghi sổ. Chỉ đọc sổ kho
thì sót món đếm KHỚP sổ, vì ERPNext bỏ dòng không đổi khỏi phiếu điều chỉnh.
"""

import datetime

import frappe


def _gio(v):
	"""Thời điểm từ datetime, date hoặc chuỗi "ngày giờ" của MariaDB (giờ có thể một chữ số). THUẦN."""
	if isinstance(v, datetime.datetime):
		return v
	ngay, _, gio = str(v).strip().replace("T", " ").partition(" ")
	phan = (gio.split(".")[0] or "0:0:0").split(":") + ["0", "0"]
	return datetime.datetime.strptime(ngay, "%Y-%m-%d") + datetime.timedelta(
		hours=int(phan[0]), minutes=int(phan[1]), seconds=int(phan[2]))


def da_nam_trong_dem(luc_di, cac_lan):
	"""Lần đếm đầu tiên SAU lúc hàng đi, về; None nếu chưa đếm lại. THUẦN. Đếm đúng lúc đó tính là trước."""
	sau = sorted(x for x in cac_lan or [] if x > luc_di)
	return sau[0] if sau else None


def cac_lan_dem(cap, tu):
	"""{(mã, kho): [thời điểm đếm]} của các lần kiểm kê còn hiệu lực từ `tu`."""
	cap = {(m, k) for m, k in cap or [] if m and k}
	if not cap:
		return {}
	gt = {"ma": tuple(sorted({m for m, _k in cap})), "kho": tuple(sorted({k for _m, k in cap})), "tu": _gio(tu)}
	ra = {}

	def them(ma, kho, luc):
		if luc and (ma, kho) in cap:
			luc = _gio(luc)
			if luc >= gt["tu"] and luc not in ra.setdefault((ma, kho), []):
				ra[(ma, kho)].append(luc)
	for r in frappe.db.sql("""select item_code, warehouse, posting_datetime from `tabStock Ledger Entry`
			where voucher_type = 'Stock Reconciliation' and is_cancelled = 0 and item_code in %(ma)s
				and warehouse in %(kho)s and posting_datetime >= %(tu)s""", gt):
		them(*r)
	# Giờ của phiếu kiểm kê là giờ phiếu điều chỉnh; phiếu khớp sổ hết thì không có phiếu điều
	# chỉnh, lấy giờ máy chụp tồn. Phiếu điều chỉnh đã huỷ thì lần đếm không còn hiệu lực.
	if frappe.db.exists("DocType", "Phieu Kiem Ke"):
		for r in frappe.db.sql("""select d.item_code, p.kho, if(s.name is null, p.vgb_chup_luc, timestamp(s.posting_date, s.posting_time))
				from `tabPhieu Kiem Ke` p join `tabChi Tiet Kiem Ke` d on d.parent = p.name and d.parenttype = 'Phieu Kiem Ke'
				left join `tabStock Reconciliation` s on s.name = p.stock_reconciliation
				where p.trang_thai = 'Đã ghi sổ' and d.da_dem = 1 and p.kho in %(kho)s and d.item_code in %(ma)s
					and p.ngay_kiem >= date(%(tu)s) and ifnull(s.docstatus, 1) = 1""", gt):
			them(*r)
	return {k: sorted(v) for k, v in ra.items()}


def cac_lan_hut(cap, tu):
	"""{(mã, kho): [(thời điểm, số đếm THIẾU so với sổ)]} từ phiếu điều chỉnh kiểm kê đã ghi sổ từ `tu`. Lần đếm khớp, dư thì không có."""
	cap, ra = {(m, k) for m, k in cap or [] if m and k}, {}
	if not cap:
		return ra
	for m, k, luc, hut in frappe.db.sql("""select i.item_code, i.warehouse, timestamp(s.posting_date, s.posting_time), sum(ifnull(i.current_qty, 0) - i.qty)
			from `tabStock Reconciliation Item` i join `tabStock Reconciliation` s on s.name = i.parent
			where s.docstatus = 1 and timestamp(s.posting_date, s.posting_time) >= %(tu)s and i.item_code in %(ma)s and i.warehouse in %(kho)s
			group by s.name, i.item_code, i.warehouse""",
			{"tu": _gio(tu), "ma": tuple(sorted({m for m, _k in cap})), "kho": tuple(sorted({k for _m, k in cap}))}):
		if (m, k) in cap and luc and float(hut or 0) > 0:
			ra.setdefault((m, k), []).append((_gio(luc), float(hut)))
	return ra


def dem_sau(cap, luc_di):
	"""{(mã, kho): lần đếm đầu tiên sau `luc_di`}: những món mà lượng hàng đi, về lúc đó đã nằm trong số đếm."""
	luc = _gio(luc_di)
	ra = {}
	for k, ds in cac_lan_dem(cap, luc).items():
		x = da_nam_trong_dem(luc, ds)
		if x:
			ra[k] = x
	return ra


def lan_dem_thua(nhan, dem):
	"""{(mã, kho): lần đếm đầu tiên thấy DƯ từ nửa số vừa nhận trở lên}. THUẦN.

	nhan: {(mã, kho): số nhận theo đơn vị kho}; dem: [(mã, kho, thời điểm, dư)]. Kho đếm khớp sổ
	hay chỉ dư vài lẻ thì chuyến hàng chưa nằm trong kho lúc đếm: không hỏi, để khỏi hỏi oan mỗi
	sáng ở kho đếm hằng ngày."""
	ra = {}
	for ma, kho, luc, du in sorted(dem or [], key=lambda x: x[2]):
		can = (nhan or {}).get((ma, kho)) or 0
		if can > 0 and du >= can / 2 and (ma, kho) not in ra:
			ra[(ma, kho)] = luc
	return ra


def dem_thua_gan_day(nhan, tu):
	"""lan_dem_thua đọc từ phiếu điều chỉnh kiểm kê đã ghi sổ từ `tu`."""
	nhan = {k: v for k, v in (nhan or {}).items() if k[0] and k[1] and v > 0}
	if not nhan:
		return {}
	ds = frappe.db.sql("""select i.item_code, i.warehouse, timestamp(s.posting_date, s.posting_time), i.qty - ifnull(i.current_qty, 0)
		from `tabStock Reconciliation Item` i join `tabStock Reconciliation` s on s.name = i.parent
		where s.docstatus = 1 and s.posting_date >= %(tu)s and i.item_code in %(ma)s and i.warehouse in %(kho)s""",
		{"tu": str(tu)[:10], "ma": tuple(sorted({m for m, _k in nhan})), "kho": tuple(sorted({k for _m, k in nhan}))})
	return lan_dem_thua(nhan, [(m, k, _gio(luc), float(du or 0)) for m, k, luc, du in ds if luc])


def luc_ban(hd):
	"""Lúc khách mua. Hoá đơn đổi ngày thì lấy ngày bán gốc, kèm giờ lập nếu lập đúng ngày đó.

	Không biết giờ (hoá đơn nhập lại từ ngày khác) thì tính cuối ngày bán: chỉ lần đếm của
	ngày sau mới coi là đã gồm, không đoán trong ngày."""
	from vagabond.ngay_ban import ngay_dem

	ngay = ngay_dem(hd)
	if ngay == str(hd.get("posting_date") or "")[:10] and hd.get("posting_time") is not None:
		return _gio("%s %s" % (ngay, hd.get("posting_time")))
	lap = _gio(hd.get("creation")) if hd.get("creation") else None
	if lap and str(lap)[:10] == ngay:
		return lap
	return _gio(ngay) + datetime.timedelta(hours=23, minutes=59, seconds=59)


def gio_vn(luc):
	return _gio(luc).strftime("%H:%M %d/%m")
