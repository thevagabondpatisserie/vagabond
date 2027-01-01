"""Nhà cung cấp giao DƯ quá mức cho phép: Kho không bị chặn, Thu mua duyệt phần dư.

Anh Việt chọn trên thẻ ngày 25/12/2026: "Trọn cụm, Thu mua duyệt phần dư".

Vì sao có tệp này
-----------------
Trước đây app chặn hẳn khi số thực nhận vượt số đặt quá dung sai. Kho đành gõ đúng
số đặt cho qua, phần dư nằm trong kho mà không có trên sổ. Vài tuần sau hoá đơn về
ghi đủ số giao thật, Thu mua không nối được vì phiếu nhập thiếu, và không ai còn
nhớ hôm đó giao dư bao nhiêu.

Nay Kho gõ đúng số đếm được:
  - Dư trong dung sai: nhận luôn vào phiếu, ghi vết (như cũ).
  - Dư quá dung sai: phiếu nhập lấy đúng phần đặt, vào kho ngay. Phần dư máy soạn
    thành một ĐƠN MUA NHÁP cùng giá, cùng nhà cung cấp, để Thu mua bấm một nút:
      Nhập kho phần dư        đơn được xác nhận, phiếu nhập được ghi sổ, hàng vào kho.
      Trả nhà cung cấp        đơn nháp bị huỷ kèm lý do, hàng không vào sổ.

v1385: Thu mua xác nhận đơn phần dư ở bất kỳ nút nào (app, Desk) cũng là duyệt, máy nhập kho luôn.
Không có đường nào tự ghi phần dư vào kho mà không có người ở phân hệ Thu mua bấm.
Đơn gốc giữ nguyên số đặt, không ai sửa số cũ.
"""

import json

import frappe
from frappe.utils import cint, flt, nowdate

from vagabond import kho_sap, thue_don_mua
from vagabond.thue_ban_ra import TRUONG_GOC

EPS = 0.0001
O_TU_DON = "vgb_du_tu_don"
O_TU_PHIEU = "vgb_du_tu_phieu"
O_HSD = "vgb_du_hsd"

# Data chứ không phải Link: ô Link làm ERPNext chặn huỷ phiếu nhập gốc hay đơn gốc
# khi đơn phần dư đã xác nhận, trong khi hai bên là hai lô hàng riêng.
TRUONG_MOI = {
	"Purchase Order": [
		{"fieldname": O_TU_DON, "label": "Hàng giao dư của đơn", "fieldtype": "Data", "insert_after": "schedule_date",
			"read_only": 1, "no_copy": 1, "allow_on_submit": 1,
			"description": "Máy soạn đơn này cho phần nhà cung cấp giao dư. Thu mua duyệt trên app, màn Đơn mua hàng."},
		{"fieldname": O_TU_PHIEU, "label": "Giao cùng phiếu nhập", "fieldtype": "Data", "insert_after": O_TU_DON,
			"read_only": 1, "no_copy": 1, "allow_on_submit": 1},
		{"fieldname": O_HSD, "label": "Hạn dùng phần giao dư", "fieldtype": "Small Text", "insert_after": O_TU_PHIEU,
			"read_only": 1, "no_copy": 1, "hidden": 1},
	],
}

# Ô đầu phiếu và ô dòng chép từ đơn gốc. Liệt kê thẳng thay vì chép cả đơn: đơn gốc
# còn mang trạng thái nhận hàng, trạng thái gửi thư, lịch trả tiền của riêng nó.
O_DAU = ("supplier", "company", "currency", "conversion_rate", "buying_price_list", "price_list_currency",
	"plc_conversion_rate", "set_warehouse", "tax_category", "taxes_and_charges", "cost_center", "project",
	"supplier_address", "contact_person", "billing_address", "shipping_address",
	# v1058: đơn gốc đã chọn thuế suất (kể cả KCT) thì phần dư theo đúng lựa chọn đó.
	thue_don_mua.O_CHON, thue_don_mua.O_GOM)
O_DONG = ("item_code", "item_name", "description", "uom", "stock_uom", "conversion_factor", "rate",
	"warehouse", "cost_center", "project", "expense_account", "item_tax_template", "vgb_hang_mua", "vgb_dac_diem", "vgb_giao_cho",
	thue_don_mua.O_DONG)
O_ANH = ("custom_hinh_nhan_hang_1", "custom_hinh_nhan_hang_2", "custom_scan_bien_ban")


# ----------------------------------------------------------------- THUẦN


def chia(dat, da_nhan, sl, ty_le):
	"""Chia số vừa đếm của một dòng đơn mua: (vào phiếu, phần dư chờ duyệt, kq). THUẦN.

	Trong dung sai thì vào phiếu hết. Quá dung sai thì phiếu lấy đúng phần còn phải
	nhận, KHÔNG lấy thêm phần dung sai: để số trên phiếu khớp số đặt, còn phần dư là
	một con số duy nhất cho Thu mua quyết."""
	kq = kho_sap.soat_nhan_thua(dat, da_nhan, sl, ty_le)
	if not kq["qua"] or kq["trong_dung_sai"]:
		return flt(sl), 0.0, kq
	con = max(0.0, flt(dat) - flt(da_nhan))
	if con <= EPS:
		con = 0.0
	return con, flt(sl) - con, kq


# -------------------------------------------------------------- chạm hệ


def co_o(dt, o):
	"""Ô mới đã có trong bảng chưa: giữa lúc cập nhật site thì coi như chưa có."""
	try:
		return bool(frappe.db.has_column(dt, o))
	except Exception:
		return False


def phieu_het_don(ds_phieu):
	"""Tập phiếu nhập nháp mà MỌI dòng đều thuộc đơn mua đã đóng hoặc đã huỷ: không còn hàng để chờ.

	Tính lúc đọc, không đánh dấu lên phiếu: mở lại đơn là phiếu tự hiện lại, còn phiếu gộp
	nhiều đơn vẫn hiện khi còn một đơn sống. Dòng không có đơn mua thì coi như còn chờ."""
	ds_phieu = [x for x in ds_phieu or [] if x]
	if not ds_phieu:
		return set()
	dong = frappe.get_all("Purchase Receipt Item", filters={"parent": ["in", ds_phieu], "parenttype": "Purchase Receipt"},
		fields=["parent", "purchase_order"], limit_page_length=0)
	don = sorted({d["purchase_order"] for d in dong if d.get("purchase_order")})
	het = {p["name"] for p in frappe.get_all("Purchase Order", filters={"name": ["in", don]}, fields=["name", "docstatus", "status"],
		limit_page_length=0) if cint(p["docstatus"]) == 2 or p["status"] in ("Closed", "Cancelled")} if don else set()
	song = {d["parent"] for d in dong if d.get("purchase_order") not in het}
	return {d["parent"] for d in dong} - song


def _o_phieu(phieu, them=()):
	"""Các ô cần đọc của phiếu nhập gốc. Ba ô ảnh nhận hàng tạo trên Desk, không nằm trong
	mã, nên site cài mới không có: chỉ đọc ô có thật."""
	o = list(them) + [x for x in O_ANH if co_o("Purchase Receipt", x)]
	return (frappe.db.get_value("Purchase Receipt", phieu, o, as_dict=True) or {}) if o else {}


def khoa_dong_don(ten_dong):
	"""{dòng đơn mua: {don, dat, da_nhan, cf, ten, dvt}}, đọc dưới khoá của đơn mua.

	Hai người cùng nhận một đơn thì người sau thấy số người trước vừa nhận."""
	ten_dong = sorted({x for x in ten_dong if x})
	if not ten_dong:
		return {}
	don = sorted(set(frappe.get_all("Purchase Order Item", filters={"name": ["in", ten_dong]},
		pluck="parent", limit_page_length=0)))
	for d in don:
		frappe.db.sql("select name from `tabPurchase Order` where name = %s for update", d)
	return {r.name: {"don": r.parent, "dat": flt(r.qty), "da_nhan": flt(r.received_qty), "cf": flt(r.conversion_factor) or 1.0,
			"ten": r.item_name or r.item_code, "dvt": r.uom or ""}
		for r in frappe.db.sql("""select name, parent, qty, received_qty, conversion_factor, item_name, item_code, uom
			from `tabPurchase Order Item` where name in %s for update""", (tuple(ten_dong),), as_dict=True)}


def soan_don(don_goc, phan, phieu):
	"""Soạn đơn mua NHÁP cho phần dư của một đơn gốc. Gọi trong cùng giao dịch với
	phiếu nhập, sau khi phiếu đã ghi sổ: phiếu hỏng thì đơn nháp cũng không có.

	phan: {tên dòng đơn gốc: {"sl", "hsd"}}, số lượng theo đơn vị trên đơn gốc."""
	goc = frappe.get_doc("Purchase Order", don_goc)
	po = frappe.new_doc("Purchase Order")
	for o in O_DAU:
		if po.meta.has_field(o) and goc.get(o) is not None:
			po.set(o, goc.get(o))
	# Ô bắt buộc khai thêm trên Desk (kênh đặt hàng...) thì theo đơn gốc.
	for f in po.meta.get("fields", {"reqd": 1}):
		if f.fieldtype not in ("Table", "Table MultiSelect") and po.get(f.fieldname) in (None, "") and goc.get(f.fieldname):
			po.set(f.fieldname, goc.get(f.fieldname))
	po.transaction_date = po.schedule_date = nowdate()
	po.ignore_pricing_rule = 1
	po.set(O_TU_DON, goc.name)
	po.set(O_TU_PHIEU, phieu)
	hsd = []
	for r in goc.items:
		p = phan.get(r.name)
		if not p or flt(p["sl"]) <= EPS:
			continue
		d = {o: r.get(o) for o in O_DONG if r.get(o) not in (None, "")}
		# KHÔNG mang liên kết phiếu xin mua: phần dư không ai xin, để lại là phiếu xin
		# bị tính mua hai lần.
		d.update(qty=flt(p["sl"]), price_list_rate=flt(r.rate), schedule_date=nowdate())
		po.append("items", d)
		hsd.append(p.get("hsd") or "")
	for t in goc.get("taxes") or []:
		# Khoản tiền cố định (phí giao) là của cả chuyến, đơn gốc đã mang; chỉ chép thuế
		# tính theo phần trăm tiền hàng. Mang cả mức gốc (v1054): đơn cần hàng năm sau là
		# 10% gốc 8%, hàng tới sớm trong tháng 12 thì phần dư phải trở lại 8%.
		if t.charge_type == "On Net Total":
			po.append("taxes", {o: t.get(o) for o in ("category", "add_deduct_tax", "charge_type", "account_head",
				"description", "rate", TRUONG_GOC, "cost_center", "included_in_print_rate") if t.get(o) is not None})
	po.flags.vgb_dan_xong = tuple(r.item_code for r in po.items)
	# Giá đã theo đơn gốc, kể cả món tặng 0 đ: không điền lại theo lần mua trước.
	po.flags.vgb_gia_da_xem = 1
	po.flags.ignore_permissions = True
	po.insert()
	frappe.db.set_value("Purchase Order", po.name, O_HSD,
		json.dumps({r.name: h for r, h in zip(po.items, hsd) if h}), update_modified=False)
	from vagabond import nhan_hang, tin_kho

	nhan_hang._ghi_vet("Purchase Order", goc.name, "Nhà cung cấp giao dư ở phiếu %s: máy soạn đơn %s chờ Thu mua duyệt"
		% (phieu, po.name))
	tin_kho.bao_hang_giao_du(po)
	return po.name


def soan_cac_don(phan, dong_don, phieu):
	"""Phần dư của một phiếu nhập, gom theo đơn gốc. Trả (tên các đơn, danh sách món dư)."""
	theo, mon = {}, []
	for khoa, p in phan.items():
		d = dong_don[khoa]
		theo.setdefault(d["don"], {})[khoa] = p
		mon.append({"ten": d["ten"], "sl": flt(p["sl"]), "dvt": d["dvt"]})
	return [soan_don(don, theo[don], phieu) for don in sorted(theo)], mon


def don_du_cua_phieu(phieu):
	"""Các đơn phần dư máy đã soạn cho một phiếu nhập (gửi lại sau khi mất phản hồi)."""
	return frappe.get_all("Purchase Order", filters={O_TU_PHIEU: phieu}, pluck="name", order_by="name asc", limit_page_length=0)


def cho_duyet(ncc=None, cong_ty=None):
	"""Đơn phần dư đang chờ Thu mua: màn Đối chiếu, Việc cần làm cùng đọc ở đây."""
	if not co_o("Purchase Order", O_TU_PHIEU):
		return []
	loc = {"docstatus": 0, O_TU_PHIEU: ["!=", ""]}
	if co_o("Purchase Order", "vgb_huy"):
		loc["vgb_huy"] = 0
	if ncc:
		loc["supplier"] = ncc
	if cong_ty is not None:
		loc["company"] = cong_ty
	o = ["name", "supplier", "supplier_name", "transaction_date", "grand_total", O_TU_PHIEU + " as tu_phieu"]
	xep = {"order_by": "transaction_date asc, name asc", "limit_page_length": 0}
	ra = frappe.get_all("Purchase Order", filters=loc, fields=o, **xep)
	# v1385: đơn đã xác nhận mà phần dư chưa vào kho (máy nhập hỏng, hoặc xác nhận trước bản này) vẫn là việc chờ.
	return ra + [x for x in frappe.get_all("Purchase Order", filters=dict(loc, docstatus=1, status=["not in", ("Closed", "Completed")], per_received=["<", 0.01]), fields=o, **xep)]


def thong_tin(doc):
	"""Khối "Hàng giao dư" trên màn Đơn mua hàng, None nếu đơn thường."""
	phieu = (doc.get(O_TU_PHIEU) or "").strip()
	if not phieu:
		return None
	from vagabond.quyen_phan_he import duoc_thu_mua

	p = _o_phieu(phieu, ("posting_date", "docstatus"))
	return {
		"tu_don": doc.get(O_TU_DON) or "", "tu_phieu": phieu, "ngay": str(p.get("posting_date") or ""),
		"duyet_duoc": 1 if duoc_thu_mua() else 0,
		"cho": 1 if not cint(doc.get("vgb_huy")) and (cint(doc.docstatus) == 0 or chua_nhap(doc)) else 0,
		# Đơn đã xác nhận thì chỉ còn nút Nhập kho: trả nhà cung cấp là đóng đơn ở Huỷ phần chưa giao.
		"da_xn": 1 if cint(doc.docstatus) == 1 else 0,
		"tra": 1 if cint(doc.get("vgb_huy")) else 0,
		"anh": [p.get(o) for o in O_ANH if p.get(o)],
		"anh_mon": {r.name: r.image for r in frappe.get_all("Item", filters={"name": ["in", [x.item_code for x in doc.get("items") or []] or [""]]},
			fields=["name", "image"], limit_page_length=0) if r.image},
	}


def _mo_don(don):
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua("duyệt hàng giao dư")
	po = frappe.get_doc("Purchase Order", str(don or "").strip(), for_update=True)
	if not (po.get(O_TU_PHIEU) or "").strip():
		frappe.throw("Đơn %s là đơn mua thường, không phải phần giao dư." % po.name)
	return po


def _phieu_cua_don(don):
	# Đọc dưới khoá: người thứ hai bấm phải thấy phiếu người trước vừa ghi.
	return frappe.db.get_value("Purchase Receipt Item", {"purchase_order": don, "docstatus": 1}, "parent", for_update=True) or ""


def chua_nhap(po):
	"""Đơn phần dư đã xác nhận, còn mở, mà chưa nhập kho được gì. THUẦN."""
	return cint(po.get("docstatus")) == 1 and po.get("status") not in ("Closed", "Completed") and flt(po.get("per_received")) < 0.01


def _bo_phieu_nhap_tay(don):
	"""Phiếu nhập nháp Thu mua lập tay cho đơn phần dư: bỏ (huỷ mềm) trước khi máy nhập, để hàng không vào kho hai lần."""
	from vagabond import chung_tu

	for ten in sorted(set(frappe.get_all("Purchase Receipt Item", filters={"purchase_order": don, "docstatus": 0}, pluck="parent", limit_page_length=0))):
		pr = frappe.get_doc("Purchase Receipt", ten, for_update=True)
		if cint(pr.docstatus) or cint(pr.get("vgb_huy")):
			continue
		if any(r.get("purchase_order") != don for r in pr.items):
			frappe.throw("Phần giao dư đang nằm chung phiếu nhập nháp %s với hàng khác. Nhờ Kho đếm rồi ghi sổ phiếu đó." % ten)
		chung_tu.danh_dau_huy(pr, "Máy nhập kho phần giao dư bằng phiếu khác", chot=False)


def _kiem_goc(po):
	goc = po.get(O_TU_PHIEU)
	if cint(frappe.db.get_value("Purchase Receipt", goc, "docstatus")) != 1:
		frappe.throw("Phiếu nhập %s của chuyến giao này đã huỷ. Bấm Trả nhà cung cấp để bỏ phần dư này; "
			"Kho nhận lại chuyến hàng thì máy soạn phần dư mới." % goc)
	return goc


def khi_xac_nhan_don(doc, method=None):
	"""Hook Purchase Order on_submit, v1385 (anh Việt chọn 02/01/2027: Thu mua duyệt phần giao dư là máy nhập luôn).

	Trước đây chỉ nút Nhập kho phần dư mới ghi phiếu nhập. Xác nhận đơn ở nút thường hay trên Desk thì phần dư không vào
	kho, rồi có người lập phiếu nháp tay và nằm mãi. Người xác nhận phải là Thu mua, như nút kia. Nhập hỏng thì đơn vẫn
	xác nhận, khối Hàng giao dư giữ nút để bấm lại."""
	from vagabond import kenh_zalo, nhan_hang
	from vagabond.quyen_phan_he import duoc_thu_mua

	if not str(doc.get(O_TU_PHIEU) or "").strip() or doc.flags.get("vgb_dang_duyet_du") or not duoc_thu_mua():
		return
	moc = "xn_du_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(moc)
	try:
		pr = _nhap_kho(doc, _kiem_goc(doc))
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point=moc)
		frappe.log_error(frappe.get_traceback(), "nhan_du: nhập phần dư lúc xác nhận đơn %s" % doc.name)
		frappe.msgprint("Đơn đã xác nhận nhưng phần giao dư chưa vào kho. Mở đơn, bấm Nhập kho phần dư.", indicator="orange")
		return
	nhan_hang._ghi_vet("Purchase Order", doc.name, "Xác nhận đơn phần giao dư, máy nhập kho phiếu %s" % pr.name)


@frappe.whitelist(methods=["POST"])
def duyet(don, ly_do_vuot=None):
	"""Thu mua đồng ý giữ phần giao dư: xác nhận đơn và ghi sổ phiếu nhập trong một lần.

	Hai người cùng bấm, hay bấm lại sau khi rớt mạng, thì người sau nhận lại đúng
	phiếu đã ghi, không nhập kho lần hai."""
	po = _mo_don(don)
	if cint(po.get("vgb_huy")):
		frappe.throw("Phần giao dư này đã chọn Trả nhà cung cấp nên không nhập kho được nữa.")
	da_xn = po.docstatus == 1
	if da_xn:
		co = _phieu_cua_don(po.name)
		if co or not chua_nhap(po):
			return {"don": po.name, "phieu": co, "da_duyet": 1}
	elif po.docstatus != 0:
		frappe.throw("Đơn %s đã huỷ, không nhập kho được." % po.name)
	goc = _kiem_goc(po)
	moc = "duyet_du_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(moc)
	try:
		if not da_xn:
			from vagabond import nen_dat

			nen_dat.dat_ly_do(po, ly_do_vuot)
			po.flags.ignore_permissions = True
			po.flags.vgb_dang_duyet_du = 1
			po.submit()
		pr = _nhap_kho(po, goc)
	except Exception:
		frappe.db.rollback(save_point=moc)
		raise
	from vagabond import nhan_hang

	nhan_hang._ghi_vet("Purchase Order", po.name, "Thu mua duyệt phần giao dư, nhập kho phiếu %s" % pr.name)
	frappe.db.commit()
	return {"don": po.name, "phieu": pr.name}


def _nhap_kho(po, phieu_goc):
	"""Phiếu nhập của đơn phần dư, ghi sổ ngay: hàng đã nằm trong kho từ hôm giao."""
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	from vagabond import nhan_hang

	_bo_phieu_nhap_tay(po.name)
	try:
		hsd = json.loads(po.get(O_HSD) or "{}")
	except ValueError:
		hsd = {}
	pr = make_purchase_receipt(po.name)
	pr.posting_date = nowdate()
	pr.set_posting_time = 1
	# v1172: món đã kiểm kê sau chuyến giao thì số đếm đã gồm phần dư. Ghi phiếu đúng giờ nhận
	# chuyến hàng: ERPNext giữ nguyên số đếm phía sau, công nợ và giá vốn vẫn vào đủ.
	from vagabond import moc_dem

	goc = frappe.db.get_value("Purchase Receipt", phieu_goc, ["posting_date", "posting_time"], as_dict=True)
	dem = moc_dem.dem_sau([(r.item_code, r.warehouse) for r in pr.items], "%s %s" % (goc.posting_date, goc.posting_time)) if goc else {}
	if dem:
		pr.posting_date, pr.posting_time = goc.posting_date, goc.posting_time
	for o, v in _o_phieu(phieu_goc).items():
		pr.set(o, v)
	canh = []
	for r in pr.items:
		r.received_qty = r.qty
		r.rejected_qty = 0
		han = hsd.get(r.get("purchase_order_item")) or ""
		if cint(frappe.db.get_value("Item", r.item_code, "has_batch_no")):
			r.serial_and_batch_bundle = None
			han, _luu_y = nhan_hang._lo_nhan_thuc_te(r, han)
		cau = nhan_hang._han_nhan_cua_dong(r, han)
		if cau and cau not in canh:
			canh.append(cau)
		if flt(r.rate) <= 0:
			r.allow_zero_valuation_rate = 1
	ghi = ["Phần giao dư của phiếu %s, Thu mua duyệt." % phieu_goc] + (
		["Ghi theo giờ nhận hàng vì đã kiểm kê sau đó: %s." % ", ".join(sorted({m for m, _k in dem}))] if dem else []) + ["Kiểm tra HSD: " + c for c in canh]
	pr.remarks = ((pr.get("remarks") or "") + " | " + " | ".join(ghi)).strip(" |")
	pr.flags.ignore_permissions = True
	pr.flags.vgb_nhap_ngay = True
	pr.insert()
	pr.submit()
	return pr


@frappe.whitelist(methods=["POST"])
def tra_ncc(don, ly_do=None):
	"""Thu mua không giữ phần giao dư: huỷ đơn nháp kèm lý do, báo Kho giao trả."""
	po = _mo_don(don)
	if cint(po.get("vgb_huy")):
		return {"don": po.name, "da_tra": 1}
	if chua_nhap(po):
		frappe.throw("Đơn phần giao dư này đã xác nhận. Muốn trả thì bấm Huỷ phần chưa giao trên đơn.")
	if po.docstatus != 0:
		frappe.throw("Phần giao dư này đã nhập kho rồi. Muốn trả thì lập phiếu ở màn Trả hàng nhà cung cấp.")
	ly = " ".join(str(ly_do or "").split())[:200]
	if not ly:
		frappe.throw("Chọn hoặc gõ lý do trả, để Kho và nhà cung cấp biết.")
	from vagabond import chung_tu, tin_kho

	tin_kho.bao_tra_hang_giao_du(po, ly)
	chung_tu.danh_dau_huy(po, "Trả nhà cung cấp phần giao dư: %s" % ly)
	return {"don": po.name}
