"""v1172 chạy THẬT trên ERPNext: yêu cầu điều chuyển giao một phần, nhận thiếu, giao bù, xin kho khác,
thu lại; bấm lưu hai lần ra một phiếu; hàng đã kiểm kê không trừ hay cộng lần nữa; trả hàng theo dòng.

Đơn vị xin, số đã giao (ordered_qty), nối vượt số xin và phiếu Stopped mở lại đều là hành vi của
ERPNext, bản giả không trả lời được. Kho, mã, nhà cung cấp là bản ghi thử của ca.
"""
import functools
import json
import time
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, now_datetime, nowdate

from vagabond import lan_nhan, nhan_dieu_chuyen as ndc, nhan_hang, phieu_xin, tra_ncc, xuat_kho
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gia_von_kiem_ke_547 import _phieu_kk
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_kho_nhan_chuyen_838 import _goi, _pr_nhap
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_nhan_du_1053 import _ncc, _nem
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu, _nhap, _ton


def _giu_kho(ham):
	"""Ô Kho phụ trách trên User chỉ có trên site thật. Trong ca, người chạy giữ mọi kho thử."""
	@functools.wraps(ham)
	def chay(*a, **k):
		with patch.object(xuat_kho, "_kho_phu_trach", lambda *_a, **_k: frappe.get_all("Warehouse", filters={"warehouse_name": ["like", "KT639-%"]}, pluck="name")):
			return ham(*a, **k)
	return chay


def _mon(he_so=0):
	ma = _mon_thu("KT1172-" + uuid.uuid4().hex[:8])
	if he_so:
		it = frappe.get_doc("Item", ma)
		dvt = next(u for u in frappe.get_all("UOM", pluck="name", order_by="name") if u != it.stock_uom)
		it.append("uoms", {"uom": dvt, "conversion_factor": he_so})
		it.save(ignore_permissions=True)
		return ma, dvt
	return ma


def _xin(ct, tu, den, dong):
	"""dong: [(mã, số, đơn vị hay None, hệ số)] như màn Yêu cầu điều chuyển gửi."""
	mr = frappe.get_doc(dict(doctype="Material Request", material_request_type="Material Transfer", company=ct, transaction_date=nowdate(),
		schedule_date=nowdate(), set_from_warehouse=tu, set_warehouse=den, items=[dict(item_code=m, qty=sl, uom=dvt, conversion_factor=hs,
			schedule_date=nowdate(), from_warehouse=tu, warehouse=den) for m, sl, dvt, hs in dong]))
	_luu(mr)
	mr.submit()
	return mr.name


def _giao(tu, den, dong, yeu_cau=None, **k):
	kq = xuat_kho.luu_dieu_chuyen(kho_xuat=tu, kho_nhan=den, dong=json.dumps([{"ma": m, "sl": s} for m, s in dong]), yeu_cau=yeu_cau, **k)
	if ("Stock Entry", kq["name"]) not in nen._DA_TAO:
		nen._DA_TAO.append(("Stock Entry", kq["name"]))
	return kq


def _con(mr):
	return {d["ma"]: d["con"] for d in phieu_xin.dong_con(phieu=mr)}


def _tt(mr):
	return frappe.db.get_value("Material Request", mr, "status")


@ca("v1172 thật: xin 2 thùng (20 cái), kho giao 5 mà quên chọn phiếu: máy tự nối, còn thiếu 15 CÁI, phiếu vẫn ở danh sách soạn; giao đủ thì hết")
@_giu_kho
def _giao_mot_phan():
	ct = cong_ty()
	tong, bep, bep2 = _kho(ct, "TONG"), _kho(ct, "BEP"), _kho(ct, "BEP2")
	ma, dvt = _mon(10)
	_nhap(ct, ma, tong, 100)
	mr = khong_nem("gửi phiếu xin", lambda: _xin(ct, tong, bep, [(ma, 2, dvt, 10)]))
	if not mr:
		return
	la("chưa giao: còn 20 đơn vị kho", _con(mr), {ma: 20.0})
	khac = _giao(tong, bep2, [(ma, 1)])
	la("chuyển sang bếp khác không trừ phiếu này", (khac["noi"], _con(mr)), ([], {ma: 20.0}))
	kq = _giao(tong, bep, [(ma, 5)])
	la("máy báo đã nối phiếu nào", kq["noi"], [mr])
	la("còn thiếu theo đơn vị kho", _con(mr), {ma: 15.0})
	dung("trạng thái ERPNext sau khi giao một phần: %s" % _tt(mr), _tt(mr) in phieu_xin.TT_CON)
	la("danh sách soạn của kho xuất vẫn thấy", [(p["name"], p["mot_phan"], p["so_mon"]) for p in xuat_kho.yeu_cau_cho_chuyen(tong)], [(mr, 1, 1)])
	la("Việc cần làm của kho xuất vẫn thấy", [x["ma"] for x in phieu_xin.viec([tong], "khong-ai@vi-du.vn")], [mr])
	d = xuat_kho.dong_cua_yeu_cau(mr)["dong"][0]
	la("màn soạn điền 15, tồn 94", (d["sl"], d["ton"]), (15.0, 94.0))
	t = phieu_xin.tinh_trang(mr)
	la("màn phiếu: xin 20, giao 5, thiếu 15", [(x["xin"], x["da_giao"], x["con"]) for x in t["dong"]], [(20.0, 5.0, 15.0)])
	la("màn phiếu kể đúng phiếu chuyển", [c["name"] for c in t["chuyen"]], [kq["name"]])
	# Kho giao nguyên gói, dư số xin: phần dư không nối, phiếu xin hết chờ.
	du = _giao(tong, bep, [(ma, 30)], yeu_cau=mr)
	la("giao dư: hết chờ, hàng vào kho đủ", (_con(mr), _ton(ma, bep)), ({}, 35.0))
	la("phần dư là dòng không nối", sorted((flt(x.transfer_qty), bool(x.material_request_item)) for x in frappe.get_doc("Stock Entry", du["name"]).items),
		[(15.0, False), (15.0, True)])
	la("hết việc", (xuat_kho.yeu_cau_cho_chuyen(tong), phieu_xin.viec([tong], "khong-ai@vi-du.vn")), ([], []))


@ca("v1172 thật: kho nhận khai thiếu 4, máy lập phiếu trả thì phiếu xin chờ lại đúng 4; giao bù thì hết; huỷ phiếu giao bù thì chờ lại")
@_giu_kho
def _giao_bu():
	ct = cong_ty()
	tong, bep = _kho(ct, "TONG"), _kho(ct, "BEP")
	ma = _mon()
	_nhap(ct, ma, tong, 50)
	mr = _xin(ct, tong, bep, [(ma, 10, None, 1)])
	g = _giao(tong, bep, [(ma, 10)])["name"]
	la("giao đủ", _con(mr), {})
	r = khong_nem("nhận 6", lambda: ndc.xac_nhan(g, json.dumps([{"ma": ma, "nhan": 6}])))
	if not r:
		return
	tra = frappe.db.get_value("Stock Entry", g, "vgb_phieu_tra_thieu")
	dung("máy đã lập phiếu trả", bool(tra))
	if not tra:
		return
	nen._DA_TAO.append(("Stock Entry", tra))
	la("phiếu xin chờ lại 4", _con(mr), {ma: 4.0})
	b = khong_nem("giao bù 4 theo phiếu", lambda: _giao(tong, bep, [(ma, 4)], yeu_cau=mr))
	if not b:
		return
	la("giao bù xong hết chờ, kho nhận đủ 10", (_con(mr), _ton(ma, bep)), ({}, 10.0))
	la("giao bù nằm trên dòng yêu cầu", flt(frappe.db.get_value("Material Request Item", {"parent": mr}, phieu_xin.O_SL_BU)), 4.0)
	la("ERPNext vẫn giữ số đã giao bằng số xin", flt(frappe.db.get_value("Material Request Item", {"parent": mr}, "ordered_qty")), 10.0)
	frappe.get_doc("Stock Entry", b["name"]).cancel()
	la("huỷ phiếu giao bù: chờ lại 4", _con(mr), {ma: 4.0})


@ca("v1172 thật: kho xuất hết hàng, chuyển phần thiếu sang xin kho khác: phiếu gốc giảm đúng phần đó và đóng; huỷ phiếu mới thì phiếu gốc mở lại")
@_giu_kho
def _kho_khac():
	ct = cong_ty()
	tong, lab, bep = _kho(ct, "TONG"), _kho(ct, "LAB"), _kho(ct, "BEP")
	a, b = _mon(), _mon()
	_nhap(ct, a, tong, 3)
	_nhap(ct, a, lab, 50)
	_nhap(ct, b, lab, 5)
	mr = _xin(ct, tong, bep, [(a, 10, None, 1), (b, 8, None, 1)])
	_giao(tong, bep, [(a, 3)])
	with patch("vagabond.tu_chuyen_nvl._kho_nguon", lambda: [tong, lab]):
		t = {x["ma"]: x for x in phieu_xin.tinh_trang(mr)["dong"]}
		la("món thiếu, kho xuất hết: chỉ kho đang có", (t[a]["khac"], t[b]["khac"]), ([{"kho": lab, "ton": 50.0}], [{"kho": lab, "ton": 5.0}]))
		la("đã giao một phần mà kho hết hàng: không nhắc soạn nữa", phieu_xin.viec([tong], "khong-ai@vi-du.vn"), [])
	_nem("không cho xin lại chính kho đó", lambda: phieu_xin.xin_kho_khac(mr, tong), "Chọn một kho khác")
	_nem("quá số còn thiếu", lambda: phieu_xin.xin_kho_khac(mr, lab, json.dumps([{"ten": t[a]["ten"], "sl": 8}])), "chỉ còn 7")
	kq = khong_nem("xin Lab: 7 món A, 5 món B", lambda: phieu_xin.xin_kho_khac(mr, lab, json.dumps([{"ten": t[a]["ten"], "sl": 7}, {"ten": t[b]["ten"], "sl": 5}])))
	if not kq:
		return
	moi = kq["name"]
	nen._DA_TAO.append(("Material Request", moi))
	la("phiếu gốc còn 3 món B, vẫn mở", (_con(mr), _tt(mr) in phieu_xin.TT_CON), ({b: 3.0}, True))
	la("phiếu mới gửi Lab", (_con(moi), frappe.db.get_value("Material Request", moi, ["docstatus", "set_from_warehouse", "set_warehouse"])), ({a: 7.0, b: 5.0}, (1, lab, bep)))
	la("không nhu cầu nào nằm hai phiếu", sum(d["con"] for d in phieu_xin.dong_con(kho_nhan=bep, cac_ma=[a, b])), 15.0)
	khong_nem("kho báo không giao phần còn lại", lambda: phieu_xin.khong_giao(mr, "hết hàng"))
	la("phiếu gốc hết việc nên đóng", (_con(mr), _tt(mr)), ({}, "Stopped"))
	khong_nem("huỷ phiếu gửi Lab", lambda: frappe.get_doc("Material Request", moi).cancel())
	la("phần của Lab quay lại phiếu gốc, phiếu mở lại, phần đã báo không giao thì không", (_con(mr), _tt(mr) in phieu_xin.TT_CON), ({a: 7.0, b: 5.0}, True))


@ca("v1172 thật: thu lại, không giao: cần đúng người và có lý do; không ghi sổ kho; người ngoài không làm được; đã thu lại thì không thu lần hai")
@_giu_kho
def _thu_lai():
	ct = cong_ty()
	tong, bep = _kho(ct, "TONG"), _kho(ct, "BEP")
	ma = _mon()
	_nhap(ct, ma, tong, 50)
	mr = _xin(ct, tong, bep, [(ma, 10, None, 1)])
	n = frappe.db.count("Stock Ledger Entry", {"item_code": ma})
	_nem("không giao phải có lý do", lambda: phieu_xin.khong_giao(mr, " "), "lý do")
	with patch.object(phieu_xin, "_quyen_tren", lambda *a: (False, False)):
		_nem("người khác không thu lại được", lambda: phieu_xin.thu_lai(mr), "người lập phiếu")
		_nem("người khác không báo hộ kho được", lambda: phieu_xin.khong_giao(mr, "x"), "giữ kho xuất")
		_nem("người khác không chuyển kho được", lambda: phieu_xin.xin_kho_khac(mr, bep), "người lập phiếu")
	dong = phieu_xin.dong_con(phieu=mr)[0]["ten"]
	khong_nem("thu lại 4", lambda: phieu_xin.thu_lai(mr, json.dumps([{"ten": dong, "sl": 4}])))
	la("còn 6, phiếu vẫn mở", (_con(mr), _tt(mr)), ({ma: 6.0}, "Pending"))
	g = _giao(tong, bep, [(ma, 8)], yeu_cau=mr)["name"]
	la("giao 8: chỉ 6 nối phiếu", sorted((flt(x.transfer_qty), bool(x.material_request_item)) for x in frappe.get_doc("Stock Entry", g).items), [(2.0, False), (6.0, True)])
	la("hết chờ", _con(mr), {})
	_nem("không còn gì để thu lại", lambda: phieu_xin.thu_lai(mr), "không còn món nào")
	mr2 = _xin(ct, tong, bep, [(ma, 10, None, 1)])
	khong_nem("thu lại hết", lambda: phieu_xin.thu_lai(mr2))
	la("đóng phiếu, số đang chờ hết", (_tt(mr2), _con(mr2), phieu_xin.dong_con(kho_nhan=bep, cac_ma=[ma])), ("Stopped", {}, []))
	la("sổ kho chỉ có phiếu giao 8 (hai dòng, hai kho)", frappe.db.count("Stock Ledger Entry", {"item_code": ma}) - n, 4)
	_nem("cửa Đã nhận hàng cũ: không trừ kho lần hai", lambda: lan_nhan.nhan_theo_phieu(ma_lan_nhan="KT1172-" + uuid.uuid4().hex, phieu=mr, kho_xuat=tong,
		kho_nhan=bep, cong_ty=ct, dong=[{"item_code": ma, "qty": 1, "uom": frappe.db.get_value("Item", ma, "stock_uom"), "conversion_factor": 1}]), "Hàng chuyển về kho tôi")


@ca("v1172 thật: bấm lưu phiếu chuyển hai lần cùng mã lần gửi thì một phiếu, kho trừ một lần; nội dung khác thì báo; không gửi mã thì như cũ")
def _gui_hai_lan():
	ct = cong_ty()
	tong, bep = _kho(ct, "TONG"), _kho(ct, "BEP")
	ma, gui = _mon(), "KT1172" + uuid.uuid4().hex
	_nhap(ct, ma, tong, 50)
	a = _giao(tong, bep, [(ma, 5)], ma_gui=gui)
	b = khong_nem("gửi lại", lambda: _giao(tong, bep, [(ma, 5)], ma_gui=gui))
	la("cùng một phiếu, kho trừ một lần", (b and b["name"], _ton(ma, tong), _ton(ma, bep)), (a["name"], 45.0, 5.0))
	_nem("cùng mã mà số khác", lambda: _giao(tong, bep, [(ma, 6)], ma_gui=gui), a["name"])
	_giao(tong, bep, [(ma, 5)])
	la("không có mã thì lập phiếu mới", _ton(ma, bep), 10.0)


def _huy_nhap(ct, kho, dong):
	"""Phiếu huỷ còn nháp như app trước v1186 lập ra; từ v1186 luu_xuat_huy ghi sổ ngay."""
	d = xuat_kho._phieu_moi("huy", ct)
	d.update({"from_warehouse": kho, "vgb_ly_do_huy": "Hết hạn", "remarks": "Xuất huỷ - Hết hạn"})
	for m, sl in dong:
		d.append("items", {"item_code": m, "qty": sl, "s_warehouse": kho, "expense_account": xuat_kho._tk_chi_phi(ct)})
	_luu(d)
	return d.name


@ca("v1186 thật: phiếu xuất huỷ lưu xong là trừ kho, Nợ tài khoản hao hụt, Có tài khoản kho đúng giá trị; gửi lại không trừ lần hai; vượt tồn thì không để lại phiếu nháp; bảng tuần đọc đúng số tiền")
def _huy_ngay():
	ct = cong_ty()
	kho, ma, gui = _kho(ct, "HUYNGAY"), _mon(), "KT1186" + uuid.uuid4().hex
	_nhap(ct, ma, kho, 20)
	dong = json.dumps([{"ma": ma, "sl": 4}])
	with patch.object(xuat_kho, "_cong_ty", lambda: ct):
		h = xuat_kho.luu_xuat_huy(kho=kho, ly_do="Hết hạn", dong=dong, ma_gui=gui)
		nen._DA_TAO.append(("Stock Entry", h["name"]))
		la("đã ghi sổ, tồn trừ ngay", (h["trang_thai"], frappe.db.get_value("Stock Entry", h["name"], "docstatus"), _ton(ma, kho)), ("Đã ghi sổ", 1, 16.0))
		lai = xuat_kho.luu_xuat_huy(kho=kho, ly_do="Hết hạn", dong=dong, ma_gui=gui)
		la("gửi lại: cùng phiếu, không trừ nữa", (lai["name"], lai["trang_thai"], _ton(ma, kho)), (h["name"], "Đã ghi sổ", 16.0))
		_nem("vượt tồn", lambda: xuat_kho.luu_xuat_huy(kho=kho, ly_do="Hết hạn", dong=json.dumps([{"ma": ma, "sl": 17}])), "vượt quá tồn")
	la("không có phiếu nháp nào ở kho thử", frappe.db.count("Stock Entry", {"from_warehouse": kho, "docstatus": 0}), 0)
	no = frappe.get_doc("Stock Entry", h["name"]).items[0].expense_account
	gl = {x.account: flt(x.debit) - flt(x.credit) for x in frappe.get_all("GL Entry", filters={"voucher_no": h["name"], "is_cancelled": 0}, fields=["account", "debit", "credit"])}
	sle = flt(frappe.db.get_value("Stock Ledger Entry", {"voucher_no": h["name"], "is_cancelled": 0}, "stock_value_difference"))
	la("hai dòng sổ cái, Nợ chi phí bằng giá trị kho giảm", (len(gl), round(gl[no], 2), round(sum(gl.values()), 2)), (2, round(-sle, 2), 0.0))
	co = next(k for k in gl if k != no)
	la("Có đúng tài khoản loại kho, Nợ loại chi phí", (frappe.db.get_value("Account", co, "account_type"), frappe.db.get_value("Account", no, "root_type")), ("Stock", "Expense"))
	from vagabond import tai_chinh
	bang = [x for x in tai_chinh.dong_huy(nowdate(), nowdate()) if x["phieu"] == h["name"]]
	la("bảng hàng huỷ", [(x["kho"], x["ma"], flt(x["sl"]), round(flt(x["tien"]), 2)) for x in bang], [(kho, ma, 4.0, round(-sle, 2))])


@ca("v1172 thật: phiếu xuất huỷ có món đã kiểm kê sau lúc lập: hỏi trước, đồng ý thì chỉ trừ món chưa đếm; ghi Nợ tài khoản hao hụt đúng số tiền")
def _xuat_huy():
	ct = cong_ty()
	kho = _kho(ct, "HUY")
	a, b = _mon(), _mon()
	_nhap(ct, a, kho, 20)
	_nhap(ct, b, kho, 20)
	h = _huy_nhap(ct, kho, [(a, 4), (b, 3)])
	frappe.db.set_value("Stock Entry", h, "creation", frappe.utils.add_to_date(now_datetime(), minutes=-30), update_modified=False)
	time.sleep(1.2)
	_phieu_kk(ct, kho, [{"item_code": a, "qty": 16}])
	time.sleep(1.2)
	_nem("app cũ không biết hỏi thì báo tải lại", lambda: xuat_kho.ghi_so_xuat_huy(h), "Tải lại app")
	kq = xuat_kho.ghi_so_xuat_huy(h, 0)
	la("hỏi, chưa ghi gì", (kq.get("hoi"), len(kq.get("mon") or []), frappe.db.get_value("Stock Entry", h, "docstatus")), (1, 1, 0))
	khong_nem("đồng ý bỏ món đã đếm", lambda: xuat_kho.ghi_so_xuat_huy(h, 1))
	la("món đã đếm giữ số đếm, món kia trừ 3", (_ton(a, kho), _ton(b, kho)), (16.0, 17.0))
	tk = frappe.get_doc("Stock Entry", h).items[0].expense_account
	la("tài khoản chi phí", frappe.db.get_value("Account", tk, "root_type"), "Expense")
	la("sổ cái: Nợ chi phí 15.000", round(sum(flt(x.debit) - flt(x.credit) for x in frappe.get_all("GL Entry",
		filters={"voucher_no": h, "is_cancelled": 0, "account": tk}, fields=["debit", "credit"])), 2), 15000.0)


@ca("v1172 thật: hàng về, kiểm kê đã thấy dư, rồi mới nhận trên máy: hỏi giờ về; về trước thì tồn đúng số đếm, về sau thì cộng thêm")
def _gio_ve():
	ct = cong_ty()
	# Công ty chưa có dòng sổ kho nào thì ERPNext coi phiếu kiểm kê đầu tiên là số dư đầu kỳ.
	# Lập đủ kho trước phiếu đầu tiên: ERPNext nhớ bảng tài khoản kho theo lượt, kho lập sau không có trong đó.
	nen_kho, ve = _kho(ct, "NEN"), [_kho(ct, "VE"), _kho(ct, "VE")]
	_nhap(ct, _mon(), nen_kho, 1)
	for kho, tra_loi, mong in ((ve[0], "truoc", 10.0), (ve[1], "sau", 20.0)):
		ma = _mon()
		pr = _pr_nhap(ct, _ncc(), ma, kho, 10)
		_phieu_kk(ct, kho, [{"item_code": ma, "qty": 10, "valuation_rate": 1000}])
		time.sleep(1.2)
		g = _goi(pr, 10)

		def gui(gio):
			return nhan_hang.ghi_phieu_nhap(json.dumps(g["doc"]), json.dumps(g["dong"]), gio_ve=gio)
		hoi = gui("hoi")
		la("hỏi, chưa ghi", (bool(hoi.get("hoi_gio")), frappe.db.get_value("Purchase Receipt", pr.name, "docstatus"), _ton(ma, kho)), (True, 0, 10.0))
		kq = khong_nem("trả lời " + tra_loi, lambda: gui(tra_loi))
		la("tồn khi hàng về %s" % tra_loi, (bool(kq), _ton(ma, kho)), (True, mong))


@ca("v1172 thật: phiếu nhập hai dòng cùng món khác giá: trả đúng dòng, đúng tiền; trả quá dòng đó thì báo dù dòng kia còn")
def _tra_dong():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt
	ct, kho, ncc, ma = cong_ty(), None, _ncc(), _mon()
	kho = _kho(ct, "TRA")
	po = _luu(frappe.get_doc(dict(doctype="Purchase Order", company=ct, supplier=ncc, currency="VND", conversion_rate=1, transaction_date=nowdate(),
		schedule_date=add_days(nowdate(), 1), items=[dict(item_code=ma, qty=q, rate=r, warehouse=kho, schedule_date=add_days(nowdate(), 1)) for q, r in ((10, 1000), (4, 3000))])))
	po.submit()
	pr = _luu(make_purchase_receipt(po.name))
	pr.submit()
	d1, d2 = [x.name for x in pr.items]
	ly = tra_ncc.khoi_dong()["ly_do"][0]
	ly = ly if isinstance(ly, str) else ly.get("k") or ly.get("ten") or ly.get("ma")
	_nem("dòng hai chỉ có 4", lambda: tra_ncc.luu(phieu=pr.name, ly_do=ly, dong=json.dumps([{"dong": d2, "sl": 5}])), "vượt quá")
	kq = khong_nem("trả 2 của dòng hai", lambda: tra_ncc.luu(phieu=pr.name, ly_do=ly, dong=json.dumps([{"dong": d2, "sl": 2}])))
	if not kq:
		return
	nen._DA_TAO.append(("Purchase Receipt", kq["name"]))
	t = frappe.get_doc("Purchase Receipt", kq["name"])
	la("đúng dòng, đúng giá", [(x.purchase_receipt_item, flt(x.qty), flt(x.rate)) for x in t.items], [(d2, -2.0, 3000.0)])
	la("tồn", _ton(ma, kho), 12.0)
	cho = frappe.db.get_value("Company", ct, "stock_received_but_not_billed")
	la("sổ cái: Nợ hàng về chưa hoá đơn 6.000", round(sum(flt(x.debit) - flt(x.credit) for x in frappe.get_all("GL Entry",
		filters={"voucher_no": t.name, "is_cancelled": 0, "account": cho}, fields=["debit", "credit"])), 2), 6000.0)
	_nem("còn 2, trả 3 thì báo", lambda: tra_ncc.luu(phieu=pr.name, ly_do=ly, dong=json.dumps([{"dong": d2, "sl": 3}])), "vượt quá")
	khong_nem("dòng một vẫn trả được đủ 10", lambda: tra_ncc.luu(phieu=pr.name, ly_do=ly, dong=json.dumps([{"dong": d1, "sl": 10}])))


# _nhap và phiếu trả ghi Cài đặt kho qua make_stock_entry: đọc ghi sang bản riêng, Cài đặt thật giữ nguyên.
nen.cai_dat_rieng_cho_tep(__name__, "Stock Settings")
