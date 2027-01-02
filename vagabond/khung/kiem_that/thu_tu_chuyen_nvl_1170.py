"""v1170 chạy thật trong điểm lưu: lượt đêm tự chuyển nguyên liệu bếp thiếu (anh Việt 28/12/2026).

Cùng tiệm giả của v1134: một bánh ổ ăn 330 NVL giá 1.000 (4 ruột C1 ăn 200, 4 bánh khuôn C2 ăn
400, 2 bánh ổ ăn 60). Một chai NVL là 300. Phiếu chuyển là Stock Entry thật: đối chiếu tồn, sổ cái
hai kho, chi phí (cổng kế toán H10.5). Kho tổng, Lab trong ca là kho riêng của ca, không đọc kho thật.
"""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import hach_toan_kho as hk
from vagabond import kho_san_xuat as ksx
from vagabond import may_ghi_sx as M
from vagabond import tu_chuyen_nvl as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _bat, _gl, _hoa_don, _luu, _so
from vagabond.khung.kiem_that.thu_may_ghi_sx_1134 import _ban, _dung, _phieu_may, _sach_may, _so_lenh
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _ton

CHAI = 300


def _khai_chai(ma):
	"""Khai trên món: mua theo chai 300. Ghi thẳng dòng quy đổi, không qua hook đặt mã, đặt tên."""
	u = _luu(frappe.get_doc({"doctype": "UOM", "uom_name": "KT1170 chai " + frappe.generate_hash(length=6)})).name
	frappe.get_doc({"doctype": "UOM Conversion Detail", "parent": ma, "parenttype": "Item", "parentfield": "uoms",
		"uom": u, "conversion_factor": CHAI, "idx": 9}).db_insert()
	frappe.db.set_value("Item", ma, "purchase_uom", u, update_modified=False)
	frappe.clear_document_cache("Item", ma)


def _phieu_xin(w, kho_xuat, so):
	mr = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Material Transfer", "company": w.cty,
		"transaction_date": today(), "schedule_date": today(), "set_from_warehouse": kho_xuat, "set_warehouse": w.bep,
		"items": [{"item_code": w.nvl, "qty": so, "schedule_date": today(), "from_warehouse": kho_xuat, "warehouse": w.bep}]})
	mr.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Material Request", mr.name))
	mr.submit()
	return mr


def _phieu_chuyen(ma):
	return frappe.db.sql("""select s.name, s.vgb_may_ghi_sx may, sum(d.transfer_qty) sl from `tabStock Entry` s
		join `tabStock Entry Detail` d on d.parent = s.name
		where s.docstatus = 1 and s.purpose = 'Material Transfer' and d.item_code = %s group by s.name order by s.creation""",
		(ma,), as_dict=True)


def _dem(w, hd, tong=None, lab=None):
	"""Một lượt đêm, Kho tổng và Lab là kho của ca. Kho không có thì để tên không tồn tại."""
	_bat(M.O_TU)
	with patch.object(ksx, "KHO_GOC", tong or "KT1170 khong co"), patch.object(T, "_kho_nguon", lambda: [k for k in (tong, lab) if k]):
		return M.chay(chi_hd=[hd.name], dem={}, commit=False)


@ca("v1170 bếp thiếu 260, Kho tổng còn 1000 (chai 300): đi đúng một chai, nối phiếu xin đang chờ, Nợ kho bếp / Có Kho tổng 300.000, không chạm chi phí; bánh ghi đủ")
@_sach_may
def _nguyen_chai():
	w = _dung(nvl=400, tong=1000)
	_khai_chai(w.nvl)
	mr = _phieu_xin(w, w.tong, 100)
	hd = _ban(w, 2)
	kq = _dem(w, hd, tong=w.tong)
	la("ghi đủ 2: %r" % kq.get("chua"), (kq.get("da"), kq.get("chua")), ({(w.tp, w.kho_tp): 2.0}, {}))
	pc = _phieu_chuyen(w.nvl)
	la("một phiếu, một chai, mang dấu máy", [(float(p.sl), p.may) for p in pc], [(300.0, 1)])
	la("Kho tổng 1000 - 300, bếp 400 + 300 - 660", (_ton(w.nvl, w.tong), _ton(w.nvl, w.bep)), (700.0, 40.0))
	gl = _gl("Stock Entry", pc[0].name)
	tk_tong = frappe.db.get_value("Warehouse", w.tong, "account")
	la("Nợ kho bếp, Có Kho tổng", (_so(gl, w.tk_bep), _so(gl, tk_tong)), (300000.0, -300000.0))
	la("chỉ hai tài khoản kho", {d.account for d in gl}, {w.tk_bep, tk_tong})
	se = frappe.get_doc("Stock Entry", pc[0].name)
	la("100 nối phiếu xin, 200 dòng riêng", sorted((float(r.qty), r.get("material_request") or "") for r in se.items),
		[(100.0, mr.name), (200.0, "")])
	mr.reload()
	la("phiếu xin xong, kho không giao lần hai", (float(mr.per_ordered), mr.status), (100.0, "Transferred"))
	la("giá thành bánh đúng 2 x 330.000", _so(_gl("Stock Entry", _phieu_may(w.tp)[0]), w.tk_tp), 660000.0)
	r = M.cho_bao_cao(today(), today())
	la("báo cáo nêu phần chuyển", [(float(x["sl"]), x["tu"], x["den"]) for x in r["chuyen"] if x["ma"] == w.nvl], [(300.0, w.tong, w.bep)])
	dung("ghi chú nói máy chuyển", "Máy tự ghi đêm" in (se.remarks or "") and "Chuyển nguyên liệu" in (se.remarks or ""))


@ca("v1170 các kho cộng lại không đủ một bánh: không phiếu chuyển, không lệnh nào còn lại, tồn giữ nguyên, vẫn nêu lý do thiếu")
@_sach_may
def _khong_du():
	w = _dung(nvl=100, tong=150)
	_khai_chai(w.nvl)
	hd = _ban(w, 1)
	kq = _dem(w, hd, tong=w.tong)
	la("không ghi", kq.get("da"), {})
	dung("lý do: %r" % kq["chua"], "chưa đủ nguyên liệu" in kq["chua"][(w.tp, w.kho_tp)]["ly_do"])
	la("không để lại phiếu, lệnh", (_phieu_chuyen(w.nvl), _so_lenh(w)), ([], [0, 0, 0]))
	la("tồn giữ nguyên", (_ton(w.nvl, w.bep), _ton(w.nvl, w.tong)), (100.0, 150.0))


@ca("v1170 hàng ở Lab: chuyển đúng số thiếu 260, không theo chai; phiếu xin Kho tổng 100 đang chờ được đối trừ")
@_sach_may
def _lab():
	w = _dung(nvl=400, tong=1000)
	_khai_chai(w.nvl)
	mr = _phieu_xin(w, w.kho_tp, 100)  # xin kho khác, hàng lấy từ "Lab" của ca
	hd = _ban(w, 2)
	kq = _dem(w, hd, lab=w.tong)
	mr.reload()
	la("phiếu xin kho khác cũng xong", (float(mr.per_ordered), mr.status), (100.0, "Transferred"))
	la("ghi đủ 2: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): 2.0})
	la("tổng chuyển 260", sum(float(p.sl) for p in _phieu_chuyen(w.nvl)), 260.0)
	la("Lab còn 740, bếp hết", (_ton(w.nvl, w.tong), _ton(w.nvl, w.bep)), (740.0, 0.0))


@ca("v1170 món chưa khai quy cách ở Kho tổng: máy không tự chuyển, bánh chờ")
@_sach_may
def _chua_khai():
	w = _dung(nvl=100, tong=1000)
	hd = _ban(w, 1)
	with patch.object(T, "_quy_cach_cua", lambda cac: {m: T.quy_cach({"dvt": "Gram", "he_so": 1}, "Gram") for m in cac}):
		kq = _dem(w, hd, tong=w.tong)
	la("không ghi, không chuyển", (kq.get("da"), _phieu_chuyen(w.nvl), _ton(w.nvl, w.tong)), ({}, [], 1000.0))


def _nhap_lui(w, ma, kho, sl, ngay, gia=1000, gio="08:00:00"):
	from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry as nhap
	d = nhap(item_code=ma, qty=sl, company=w.cty, to_warehouse=kho, rate=gia, do_not_save=True)
	d.update({"set_posting_time": 1, "posting_date": ngay, "posting_time": gio})
	d.insert()
	nen._DA_TAO.append(("Stock Entry", d.name))
	d.submit()


def _dem_kho(w, kho, ma, sl, ngay, gio):
	"""Phiếu kiểm kê thật, ghi vào mốc bếp chốt đếm như phiếu Đếm hôm nay."""
	from vagabond.khung.kiem_that.gia_von_kiem_ke_547 import _phieu_kk
	return _phieu_kk(w.cty, kho, [{"item_code": ma, "qty": sl, "valuation_rate": 1000}], ngay=ngay, gio=gio)


def _ban_hom_qua(w, sl, gio="10:00:00"):
	"""Bánh bán hôm qua, đêm qua máy chưa ghi được: đêm nay ghi bù."""
	qua = add_days(today(), -1)
	for o in (hk.O_BAN_TU, hk.O_SX_TU, M.O_TU):
		_bat(o, add_days(today(), -5))
	hd = _hoa_don(w.ct, w.tp, sl)
	hd.update({"set_posting_time": 1, "posting_date": qua, "due_date": qua, "posting_time": gio})
	hd.save()
	hd.submit()
	hd.reload()
	la("hoá đơn hôm qua, chưa trừ kho", (str(hd.posting_date), hd.vgb_chua_tru_kho), (qua, 1))
	return hd


def _dem_bu(w, hd, tong=None):
	with patch.object(ksx, "KHO_GOC", tong or "KT1170 khong co"), patch.object(T, "_kho_nguon", lambda: [k for k in (tong,) if k]):
		return M.chay(chi_hd=[hd.name], dem={}, commit=False)


def _chay_lai_gia_von(w):
	"""Chạy thật việc tính lại giá trị kho mà ERPNext xếp hàng cho phiếu ghi lùi của ca."""
	from erpnext.stock.doctype.repost_item_valuation.repost_item_valuation import repost
	gioi_han, co = frappe.db.MAX_WRITES_PER_TRANSACTION, frappe.flags.get("through_repost_item_valuation")
	phieu = frappe.db.sql_list("select distinct voucher_no from `tabStock Ledger Entry` where item_code in %s", ((w.nvl, w.c1, w.c2, w.tp),))
	try:
		for ten in frappe.get_all("Repost Item Valuation", filters={"docstatus": 1, "status": ["in", ["Queued", "In Progress"]]},
				or_filters={"voucher_no": ["in", phieu], "item_code": ["in", [w.nvl, w.c1, w.c2, w.tp]]}, pluck="name", order_by="creation asc"):
			repost(frappe.get_doc("Repost Item Valuation", ten))
			la("tính lại xong", frappe.db.get_value("Repost Item Valuation", ten, "status"), "Completed")
	finally:
		frappe.db.MAX_WRITES_PER_TRANSACTION = gioi_han
		frappe.flags.through_repost_item_valuation = co


def _lech_dem(sr, ma):
	"""Số lần đếm làm sổ tăng giảm. Dòng sổ kho của phiếu kiểm kê không lô luôn ghi actual_qty 0, nên đọc
	chênh giá trị; mọi ca đếm `ma` đều ở giá 1.000."""
	return round(float(frappe.db.sql("""select sum(stock_value_difference) from `tabStock Ledger Entry`
		where voucher_no = %s and item_code = %s and is_cancelled = 0""", (sr.name, ma))[0][0] or 0) / 1000, 3)


@ca("v1170 CỔNG CHẶN phiếu trước lùi sổ, phiếu sau được cấp lại đúng số phiếu đó: tồn hiện tại vẫn gồm hàng về sau")
@_sach_may
def _cap_lai_so_phieu():
	from vagabond.lo_hang import lui_diem_luu
	w = _dung(nvl=500)
	qua = add_days(today(), -1)
	frappe.db.savepoint("vgb_1170_so_phieu")
	_nhap_lui(w, w.c1, w.bep, 5, qua)
	so_cu = nen._DA_TAO.pop()[1]
	lui_diem_luu("vgb_1170_so_phieu")
	_nhap_lui(w, w.nvl, w.bep, 100, qua)
	la("đúng số phiếu cũ", nen._DA_TAO[-1][1], so_cu)
	la("tồn 100 + 500", _ton(w.nvl, w.bep), 600.0)


@ca("v1170 CỔNG CHẶN bánh hôm qua chưa ghi, bếp đã đếm kho: phiếu ghi trước lần đếm, số đếm giữ nguyên, hàng về sau không bị trừ; 621 vẫn đủ 660.000, chênh lệch kiểm kê co về 0")
@_sach_may
def _khong_tru_hai_lan():
	w = _dung(nvl=500)  # 500 về hôm nay, sau lần đếm
	truoc, qua = add_days(today(), -3), add_days(today(), -1)
	_nhap_lui(w, w.nvl, w.bep, 1000, truoc)
	hd = _ban_hom_qua(w, 2)
	sr = _dem_kho(w, w.bep, w.nvl, 340, qua, "18:00:00")  # làm 2 bánh ăn 660, đếm còn 340
	la("lúc đếm: lệch 660 vì chưa ghi sản xuất", (_lech_dem(sr, w.nvl), _ton(w.nvl, w.bep)), (-660.0, 840.0))
	kq = _dem_bu(w, hd)
	la("ghi đủ 2: %r" % kq.get("chua"), (kq.get("da"), kq.get("hd")), ({(w.tp, w.kho_tp): 2.0}, 1))
	la("số đếm 340 cộng 500 mới về, không trừ lần hai", _ton(w.nvl, w.bep), 840.0)
	moc = {str(x) for m in (w.c1, w.c2, w.tp) for p in _phieu_may(m)
		for x in frappe.db.get_value("Stock Entry", p, ["posting_date", "posting_time"])}
	la("cả chuỗi ghi ngay trước lần đếm", moc, {qua, "17:59:59"})
	_chay_lai_gia_von(w)
	la("tồn sau khi tính lại", (_ton(w.nvl, w.bep), _ton(w.tp, w.kho_tp)), (840.0, 0.0))
	la("lần đếm hết lệch", _lech_dem(sr, w.nvl), 0.0)
	la("sổ cái phiếu đếm về 0", round(sum(abs(d.debit - d.credit) for d in _gl("Stock Reconciliation", sr.name)), 2), 0)
	la("nhập bánh đúng giá thành", _so(_gl("Stock Entry", _phieu_may(w.tp)[0]), w.tk_tp), 660000.0)
	gia_tri = frappe.db.get_value("Bin", {"item_code": w.nvl, "warehouse": w.bep}, "stock_value")
	la("giá trị tồn kho bếp", round(gia_tri, 2), 840000.0)
	hd.reload()
	la("hoá đơn trừ đủ", hd.vgb_chua_tru_kho, 0)
	la("chạy lại không ghi thêm", _dem_bu(w, hd).get("da"), {})


@ca("v1170 trước lần đếm sổ bếp thiếu 260: chuyển một chai từ Kho tổng cũng ghi trước lần đếm, số đếm bếp giữ nguyên")
@_sach_may
def _chuyen_truoc_dem():
	w = _dung(nvl=500, tong=1)
	_khai_chai(w.nvl)
	truoc, qua = add_days(today(), -3), add_days(today(), -1)
	_nhap_lui(w, w.nvl, w.bep, 400, truoc)
	_nhap_lui(w, w.nvl, w.tong, 1000, truoc)
	hd = _ban_hom_qua(w, 2)
	_dem_kho(w, w.bep, w.nvl, 40, qua, "18:00:00")
	kq = _dem_bu(w, hd, tong=w.tong)
	la("ghi đủ 2: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): 2.0})
	may = [p for p in _phieu_chuyen(w.nvl) if p.may]
	la("đi đúng một chai", [float(p.sl) for p in may], [300.0])
	la("ghi trước lần đếm", [str(x) for x in frappe.db.get_value("Stock Entry", may[0].name, ["posting_date", "posting_time"])],
		[qua, "17:59:59"])
	la("bếp 40 đếm được + 500 về sau; Kho tổng 1001 - 300", (_ton(w.nvl, w.bep), _ton(w.nvl, w.tong)), (540.0, 701.0))


@ca("v1170 hàng chỉ về SAU lần đếm: không ghi lùi được thì để chờ và nêu lý do, không trừ vào hàng mới về")
@_sach_may
def _hang_ve_sau():
	w = _dung(nvl=900)
	qua = add_days(today(), -1)
	_nhap_lui(w, w.nvl, w.bep, 100, add_days(today(), -3))
	hd = _ban_hom_qua(w, 1)
	_dem_kho(w, w.bep, w.nvl, 20, qua, "18:00:00")
	kq = _dem_bu(w, hd)
	la("không ghi, tồn giữ nguyên", (kq.get("da"), _ton(w.nvl, w.bep), _so_lenh(w)), ({}, 920.0, [0, 0, 0]))
	ly_do = kq["chua"][(w.tp, w.kho_tp)]["ly_do"]
	dung("nêu lý do: %s" % ly_do, "ghi trước lần đếm kho" in ly_do and "chưa đủ nguyên liệu" in ly_do)


@ca("v1170 CỔNG CHẶN hoá đơn hôm qua chưa làm được, hôm nay làm được: chỉ trừ bánh cho hoá đơn hôm nay, tờ cũ vẫn chờ, chạy lần hai không làm thêm")
@_sach_may
def _hai_hoa_don():
	w = _dung(nvl=700)  # về hôm nay, đủ hai bánh
	qua = add_days(today(), -1)
	_nhap_lui(w, w.nvl, w.bep, 100, add_days(today(), -3))
	cu = _ban_hom_qua(w, 1)
	_dem_kho(w, w.bep, w.nvl, 20, qua, "18:00:00")
	moi = _ban(w, 1)
	for lan in (1, 2):
		with patch.object(ksx, "KHO_GOC", "KT1170 khong co"), patch.object(T, "_kho_nguon", lambda: []):
			kq = M.chay(chi_hd=[cu.name, moi.name], dem={}, commit=False)
		cu.reload()
		moi.reload()
		la("lượt %d: tờ cũ chờ, tờ mới xong" % lan, (cu.vgb_chua_tru_kho, moi.vgb_chua_tru_kho), (1, 0))
		la("lượt %d: đã ghi" % lan, kq.get("da"), {(w.tp, w.kho_tp): 1.0} if lan == 1 else {})
		la("lượt %d: 20 + 700 - 330, một lệnh" % lan, (_ton(w.nvl, w.bep), _so_lenh(w)[0], _ton(w.tp, w.kho_tp)), (390.0, 1, 0.0))
	dung("tờ cũ nêu lý do", "ghi trước lần đếm kho" in kq["chua"][(w.tp, w.kho_tp)]["ly_do"])


def _mot_lan_dem(dem, gio, so):
	"""Sổ bếp 1.000 từ trước; hôm qua đếm còn `dem` lúc `gio`, bán `so` bánh lúc 15:00. Trả (w, kết quả, phiếu đếm)."""
	w = _dung(nvl=1)
	_nhap_lui(w, w.nvl, w.bep, 1000, add_days(today(), -3))
	hd = _ban_hom_qua(w, so, "15:00:00")
	sr = _dem_kho(w, w.bep, w.nvl, dem, add_days(today(), -1), gio)
	kq = _dem_bu(w, hd)
	_chay_lai_gia_von(w)
	return w, kq, sr


def _soat(w, kq, sr, da, ton, lech):
	la("đã ghi: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): da} if da else {})
	la("tồn bếp, lệch của lần đếm", (_ton(w.nvl, w.bep), _lech_dem(sr, w.nvl)), (ton, lech))
	gia = frappe.db.get_value("Bin", {"item_code": w.nvl, "warehouse": w.bep}, "stock_value")
	la("giá trị tồn bếp", round(gia, 2), ton * 1000)
	gl = _gl("Stock Reconciliation", sr.name)
	la("sổ cái phiếu đếm: kho theo phần lệch, cân", (_so(gl, w.tk_bep), round(sum(d.debit - d.credit for d in gl), 2)), (lech * 1000, 0))


@ca("v1170 đếm TRƯỚC khi làm bánh (08:00 đếm 900, 14:00 làm): trừ sau lần đếm, bếp còn 570, lần đếm giữ lệch 100")
@_sach_may
def _dem_truoc():
	_soat(*_mot_lan_dem(900, "08:00:00", 1), 1.0, 571.0, -100.0)


@ca("v1170 đếm SAU khi làm hai bánh, bán sau lúc đếm: số đếm 340 giữ nguyên, lần đếm hết lệch")
@_sach_may
def _dem_sau():
	_soat(*_mot_lan_dem(340, "12:00:00", 2), 2.0, 341.0, 0.0)


@ca("v1170 đếm GIỮA hai mẻ cùng ngày: một bánh ghi trước, một bánh ghi sau lần đếm")
@_sach_may
def _dem_giua():
	w, kq, sr = _mot_lan_dem(670, "12:00:00", 2)
	_soat(w, kq, sr, 2.0, 341.0, 0.0)
	la("hai phiếu bánh, hai mốc", sorted(str(frappe.db.get_value("Stock Entry", p, "posting_date")) for p in _phieu_may(w.tp)),
		[add_days(today(), -1), today()])


@ca("v1170 có sẵn một trong hai bánh khuôn: làm bánh chỉ tốn 180, đếm hụt 180 là làm trước; số đếm giữ nguyên, lượt hai không ghi thêm")
@_sach_may
def _co_san_btp():
	w = _dung(nvl=1)
	truoc, qua = add_days(today(), -3), add_days(today(), -1)
	_nhap_lui(w, w.nvl, w.bep, 1000, truoc)
	_nhap_lui(w, w.c2, w.bep, 1, truoc, gia=150000)
	hd = _ban_hom_qua(w, 1, "15:00:00")
	sr = _dem_kho(w, w.bep, w.nvl, 820, qua, "12:00:00")
	kq = _dem_bu(w, hd)
	_chay_lai_gia_von(w)
	_soat(w, kq, sr, 1.0, 821.0, 0.0)
	la("dùng hết bánh khuôn có sẵn, làm thêm đúng một", (_ton(w.c2, w.bep), _so_lenh(w)), (0.0, [1, 1, 1]))
	la("lượt hai", (_dem_bu(w, hd).get("da"), _ton(w.nvl, w.bep)), ({}, 821.0))


@ca("v1170 chỉ điểm bán đếm hụt cùng mã nguyên liệu: không liên quan kho bếp, trừ kho bếp như thường")
@_sach_may
def _diem_ban_hut():
	w = _dung(nvl=1)
	truoc, qua = add_days(today(), -3), add_days(today(), -1)
	_nhap_lui(w, w.nvl, w.bep, 1000, truoc)
	_nhap_lui(w, w.nvl, w.kho_tp, 400, truoc)
	hd = _ban_hom_qua(w, 1, "15:00:00")
	sr = _dem_kho(w, w.kho_tp, w.nvl, 70, qua, "12:00:00")  # hụt đúng 330 nhưng ở điểm bán
	kq = _dem_bu(w, hd)
	_chay_lai_gia_von(w)
	la("đã ghi: %r" % kq.get("chua"), kq.get("da"), {(w.tp, w.kho_tp): 1.0})
	la("bếp 1.001 - 330, điểm bán giữ 70", (_ton(w.nvl, w.bep), _ton(w.nvl, w.kho_tp)), (671.0, 70.0))
	la("lệch của điểm bán giữ nguyên", _lech_dem(sr, w.nvl), -330.0)
	la("ghi giờ hiện tại", str(frappe.db.get_value("Stock Entry", _phieu_may(w.tp)[0], "posting_date")), today())


@ca("v1170 đếm hụt nửa chừng: chưa rõ làm trước hay sau thì không ghi gì, nêu lý do để đối chiếu")
@_sach_may
def _chua_ro():
	w, kq, sr = _mot_lan_dem(835, "12:00:00", 1)
	_soat(w, kq, sr, 0, 836.0, -165.0)
	la("không lệnh nào", _so_lenh(w), [0, 0, 0])
	dung("lý do: %r" % kq["chua"], "chưa rõ bánh làm trước hay sau lần đếm" in kq["chua"][(w.tp, w.kho_tp)]["ly_do"])


@ca("v1170 ba bánh, đếm hụt một bánh rưỡi: một bánh ghi trước, một bánh ghi sau, bánh chưa rõ để chờ")
@_sach_may
def _chua_ro_mot_banh():
	w, kq, sr = _mot_lan_dem(505, "08:00:00", 3)
	_soat(w, kq, sr, 2.0, 176.0, -165.0)
	ly_do = kq["chua"][(w.tp, w.kho_tp)]["ly_do"]
	dung("nêu lý do: %s" % ly_do, "chưa rõ bánh làm trước hay sau" in ly_do)


@ca("v1170 điểm bán đã kiểm kê bánh sau khi bếp đếm: máy không ghi, nêu lý do cho kế toán")
@_sach_may
def _da_dem_banh():
	w = _dung(nvl=500)
	qua = add_days(today(), -1)
	_nhap_lui(w, w.nvl, w.bep, 1000, add_days(today(), -3))
	hd = _ban_hom_qua(w, 2)
	_dem_kho(w, w.bep, w.nvl, 340, qua, "18:00:00")
	_dem_kho(w, w.kho_tp, w.tp, 1, qua, "21:00:00")
	kq = _dem_bu(w, hd)
	la("không lập lệnh nào", (kq.get("da"), _so_lenh(w), _ton(w.nvl, w.bep)), ({}, [0, 0, 0], 840.0))
	dung("lý do: %r" % kq["chua"], M.LD_DEM_BANH in kq["chua"][(w.tp, w.kho_tp)]["ly_do"])


@ca("v1170 CỔNG CHẶN mã thay thế: đang xin mã chung thì không chuyển mã hãng (ERPNext chỉ đối trừ đúng mã); xin đích danh mã hãng 100 thì giao 60 rồi 40, chờ còn 40 rồi 0, chạy lại không giao thêm")
def _ma_thay_the():
	from vagabond.khung.kiem_that.thu_chuyen_con_hang_1063 import _dung as _dung_hang
	w = _dung_hang()  # "Lab" của ca có 400 mã hãng boh, thay được cho mã chung bo

	def xin(ma, so):
		w.nvl = ma
		return _phieu_xin(w, w.kho_tp, so)

	def bu(can):
		phieu = frappe._dict(items=[{"item_code": w.bo, "s_warehouse": w.bep, "transfer_qty": can}])
		with patch.object(ksx, "KHO_GOC", "KT1170 khong co"), patch.object(T, "_kho_nguon", lambda: [w.tong]):
			return T.bu(phieu, "Ca kiểm.")

	mr = xin(w.bo, 100)
	try:
		bu(100)
	except frappe.ValidationError as e:
		dung("nêu lý do: %s" % e, "đang có phiếu xin chờ giao" in str(e))
	else:
		dung("đang xin mã chung mà vẫn chuyển mã hãng", False)
	la("không phiếu nào, tồn giữ nguyên", (_phieu_chuyen(w.boh), _ton(w.boh, w.tong)), ([], 400.0))
	mr.reload()
	mr.cancel()
	mr = xin(w.boh, 100)
	for can, con, bep in ((60, 40.0, 60.0), (100, 0.0, 100.0)):
		la("một phiếu", len(bu(can)), 1)
		mr.reload()
		d = mr.items[0]
		la("còn chờ giao, tồn bếp", (float(d.stock_qty) - float(d.ordered_qty), _ton(w.boh, w.bep)), (con, bep))
	la("chạy lại không giao thêm", (bu(100), _ton(w.boh, w.tong)), ([], 300.0))
	la("phiếu xin xong", mr.status, "Transferred")


# Mọi ca đọc, ghi Cài đặt RIÊNG, không chạm Cài đặt của site thử (loại 15).
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
