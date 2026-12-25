"""v1035 (anh Việt chọn 24/12/2026): ba việc máy làm thay, trên ERPNext thật.

Cổng kế toán H10.5: bút toán sinh lúc đính uỷ nhiệm chi phải là Nợ 331 của đúng
hoá đơn, Có đúng tài khoản ngân hàng của dòng sao kê, đủ tiền; đính tờ thứ hai
không sinh lần hai; giám đốc CHƯA duyệt thì đính bao nhiêu tờ cũng không ghi sổ.
Đơn mua 0 đ được điền giá không ghi sổ gì, và người lập để lại 0 thì giữ 0.

Cách ly như thu_tu_ghi_nhan_727: nhà cung cấp, tài khoản ngân hàng, sao kê, món
đều là bản GIẢ của ca, hoàn nguyên bởi điểm lưu; thư báo bị chặn trong ca.
"""
from unittest.mock import patch

import frappe
from frappe.utils import flt, today

from vagabond import ho_so_tt as hs
from vagabond import tin_ho_so_tt as th
from vagabond import tra_tien_app as tt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import DT, _cho_giam_doc, _dem_that, _duyet, _luu, _ncc_gia


def _to(ten):
	return _luu(frappe.get_doc({"doctype": "File", "file_name": ten, "content": "UNC gia lap 1035 " + ten, "is_private": 1})).name


def _dinh(h, ten):
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}):
		kq = tt.dinh_unc(h.name, tep=frappe.as_json([_to(ten)]))
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo if (b["doctype"], b["name"]) not in _DA_TAO)
	return kq, bo


@ca("v1035 đính uỷ nhiệm chi sau khi giám đốc duyệt: Nợ 331 đúng hoá đơn, Có đúng ngân hàng, đủ tiền; tờ thứ hai không sinh bút toán lần hai")
def _dinh_sau():
	tien = 3270000
	truoc = _dem_that()
	hd, h, g = _cho_giam_doc(tien, unc=False)
	kq, bo = _duyet(h)
	la("duyệt lúc chưa có uỷ nhiệm chi: chưa ghi nhận", ((kq.get("tu_ghi_nhan") or {}).get("ok"), bo), (0, []))
	la("hồ sơ ở Đã duyệt", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_DUYET)
	kq, bo = _dinh(h, "unc-1035-a.txt")
	la("đính xong tự ghi nhận", (kq.get("tu_ghi_nhan") or {}).get("ok"), 1)
	la("hồ sơ Đã thanh toán", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
	la("một bút toán", len(bo), 1)
	gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"])
	tk_nh = frappe.db.get_value("Bank Account", g.bank_account, "account")
	la("Nợ đúng tài khoản phải trả của hoá đơn", [(r.account, flt(r.debit), r.party) for r in gl if flt(r.debit)],
		[(hd.credit_to, float(tien), hd.supplier)])
	la("Có đúng tài khoản ngân hàng của dòng sao kê", [(r.account, flt(r.credit)) for r in gl if flt(r.credit)], [(tk_nh, float(tien))])
	la("hoá đơn hết nợ", flt(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
	g.reload()
	la("sao kê đã đối chiếu, không còn tiền chưa phân bổ", (g.status, flt(g.unallocated_amount)), ("Reconciled", 0.0))
	kq2, bo2 = _dinh(h, "unc-1035-b.txt")
	la("tờ thứ hai: không thử, không bút toán mới", (kq2.get("tu_ghi_nhan"), [b["name"] for b in bo2]), (None, [bo[0]["name"]]))
	la("cả hai tờ đều nằm trên hồ sơ", len(kq2["tep"]), 2)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1035 đính uỷ nhiệm chi KHÔNG ghi sổ khi giám đốc chưa duyệt, hoặc sao kê lệch tiền; tờ vẫn được lưu")
def _khong_ghi():
	hd, h, g = _cho_giam_doc(3270000, unc=False)
	kq, bo = _dinh(h, "unc-1035-c.txt")
	la("chưa duyệt: không thử, không bút toán", (kq.get("tu_ghi_nhan"), bo, len(kq["tep"])), (None, [], 1))
	la("chưa duyệt: hồ sơ đứng yên", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_CHO_GD)
	hd, h, g = _cho_giam_doc(3270000, unc=False, tien_sao_ke=3260000)
	_duyet(h)
	kq, bo = _dinh(h, "unc-1035-d.txt")
	la("lệch tiền: không ghi nhận, tờ còn", ((kq.get("tu_ghi_nhan") or {}).get("ok"), bo, len(kq["tep"])), (0, [], 1))
	la("lệch tiền: giữ Đã duyệt", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_DUYET)
	la("lệch tiền: hoá đơn còn nợ đủ", flt(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 3270000.0)


@ca("v1035 tin gộp giám đốc: lấy kết quả rà thật, một tin, không đổi trạng thái hồ sơ nào")
def _tin_gop():
	_hd, h, _g = _cho_giam_doc(1510000)
	phat = []
	from vagabond import ra_app
	doc = frappe.get_doc(DT, h.name)
	that = frappe.get_all
	# Chỉ rà hồ sơ của ca, không đọc hồ sơ thật khi ca chạy trên site.
	def chi_cua_ca(dt, *a, **k):
		if dt == DT and (k.get("filters") or {}) == {"trang_thai": hs.TT_CHO_GD}:
			return [h.name] if k.get("pluck") else [frappe._dict(name=h.name, ten_ncc=doc.ten_ncc, tong_tien=doc.tong_tien)]
		return that(dt, *a, **k)
	with patch.object(frappe, "get_all", side_effect=chi_cua_ca):
		rows = ra_app.ra_het()
		with patch.object(th, "_phat", side_effect=phat.append):
			th.tin_gop_giam_doc()
	la("rà đúng hồ sơ của ca", [r["ma"] for r in rows], [h.name])
	la("một tin, một hồ sơ", [p["tieu_de"] for p in phat], ["1 hồ sơ thanh toán chờ giám đốc duyệt"])
	dung("có số tiền", any("1.510.000" in d for d in phat[0]["dong"]))
	la("hồ sơ đứng yên", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_CHO_GD)
	dung("còn hồ sơ chờ thì tin còn đáng gửi", th.con_ho_so_cho_gd("cho-giam-doc"))


def _mon():
	for t in ("Gram", "Kg"):
		if not frappe.db.exists("UOM", t):
			_luu(frappe.get_doc({"doctype": "UOM", "uom_name": t}))
	ma = "NVLT-KIEM-1035-" + nen.chu_thu(6)
	return _luu(frappe.get_doc({"doctype": "Item", "item_code": ma, "item_name": "Bột thử " + nen.chu_thu(6),
		"item_group": nen._mot("Item Group", {"is_group": 0}), "stock_uom": "Gram", "is_stock_item": 1, "is_purchase_item": 1,
		"uoms": [{"uom": "Gram", "conversion_factor": 1}, {"uom": "Kg", "conversion_factor": 1000}]})).name


def _don(ncc, dong, thue=()):
	d = frappe.new_doc("Purchase Order")
	for x in thue:
		d.append("taxes", x)
	d.company, d.supplier, d.transaction_date, d.schedule_date = cong_ty(), ncc, today(), today()
	for x in dong:
		d.append("items", dict({"qty": 2, "warehouse": nen.mot_kho(cong_ty()), "schedule_date": today()}, **x))
	return _luu(d)


@ca("v1035 đơn mua 0 đ: điền giá hoá đơn gần nhất theo đúng đơn vị, tổng tiền đúng, không tự tạo giá trong bảng; người lập để lại 0 thì giữ 0")
def _don_mua():
	ncc, ma, moi = _ncc_gia(), _mon(), _mon()
	hd = frappe.new_doc("Purchase Invoice")
	hd.company, hd.supplier, hd.posting_date, hd.set_posting_time = cong_ty(), ncc, today(), 1
	hd.bill_no, hd.bill_date = "KIEM1035-" + frappe.generate_hash(length=6), today()
	hd.append("items", {"item_code": ma, "qty": 3, "uom": "Kg", "conversion_factor": 1000, "rate": 42000})
	_luu(hd)
	hd.submit()
	gia_truoc = frappe.db.count("Item Price", {"item_code": ["in", [ma, moi]]})
	so_cai = frappe.db.count("GL Entry")
	po = _don(ncc, [{"item_code": ma, "uom": "Kg", "conversion_factor": 1000, "rate": 0}, {"item_code": moi, "uom": "Gram", "rate": 0},
		{"item_code": ma, "uom": "Kg", "conversion_factor": 1000, "rate": 45000}])
	po.reload()
	la("giá sau lưu: điền, chưa từng mua thì 0, giá người gõ giữ", [flt(r.rate) for r in po.items], [42000.0, 0.0, 45000.0])
	la("tổng trước thuế", flt(po.net_total), 174000.0)
	la("không tự thêm giá vào bảng giá", frappe.db.count("Item Price", {"item_code": ["in", [ma, moi]]}), gia_truoc)
	la("đơn mua không ghi sổ", frappe.db.count("GL Entry"), so_cai)
	la("có vết trên đơn, một dòng", frappe.db.count("Comment", {"reference_doctype": "Purchase Order", "reference_name": po.name,
		"content": ["like", "%giá tạm theo lần mua trước%"]}), 1)
	po.items[0].rate = 0
	po.items[0].price_list_rate = 0
	po.save(ignore_permissions=True)
	po.reload()
	la("người lập đặt lại 0 (hàng mẫu): không điền lại", flt(po.items[0].rate), 0.0)
	la("vết không nhân đôi", frappe.db.count("Comment", {"reference_doctype": "Purchase Order", "reference_name": po.name,
		"content": ["like", "%giá tạm theo lần mua trước%"]}), 1)
	po.append("items", {"item_code": ma, "uom": "Gram", "conversion_factor": 1, "qty": 500, "warehouse": nen.mot_kho(cong_ty()),
		"schedule_date": po.items[0].schedule_date})
	po.save(ignore_permissions=True)
	po.reload()
	la("dòng thêm sau, theo Gram: điền", flt(po.items[-1].rate), 42.0)
	# Codex #1008: thuế đã gồm trong giá thì giá trước thuế không được đi vào ô giá; thuế cộng ngoài thì tiền hàng giữ đủ.
	cha = frappe.db.get_value("Account", {"company": cong_ty(), "is_group": 1, "root_type": "Liability", "parent_account": ["is", "set"]}, "name")
	tk = _luu(frappe.get_doc({"doctype": "Account", "company": cong_ty(), "parent_account": cha, "is_group": 0, "account_type": "Tax",
		"account_name": "Thuế thử 1035 " + frappe.generate_hash(length=6)})).name
	for gom, gia in ((1, 0.0), (0, 42000.0)):
		po = _don(ncc, [{"item_code": ma, "uom": "Kg", "conversion_factor": 1000, "rate": 0}], thue=[{"charge_type": "On Net Total",
			"account_head": tk, "description": "Thuế thử", "rate": 8, "included_in_print_rate": gom, "category": "Total", "add_deduct_tax": "Add"}])
		po.reload()
		la("thuế đã gồm trong giá = %d: giá dòng và tiền hàng trước thuế" % gom, (flt(po.items[0].rate), flt(po.net_total)), (gia, gia * 2))
