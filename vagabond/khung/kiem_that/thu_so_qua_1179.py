"""v1179 bench: quà giới hạn theo số món trên ERPNext thật (anh Việt 29/12/2026: "tính theo hộp"). Dữ liệu GIẢ, cách ly như ca 1161."""
import json
from unittest.mock import patch

import frappe

from vagabond import cua_don as C
from vagabond import khuyen_mai as K
from vagabond import qua_tang_don as q
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon
from vagabond.khung.kiem_that.thu_qua_tang_1161 import _canh, _ct, _dat, _hang, _that


def _mon_thu():
	return _mon("BASS-KIEM-1179-H", "Hộp Thử 1179", 100000), _mon("BPKG-KIEM-1179-K", "Khăn Thử 1179", 60000)


def _so(km):
	return {r.don: r.so_qua for r in frappe.get_all(q.LUOT, filters={"ctkm": km, "da_tra": 0}, fields=["don", "so_qua"])}


def _sua(don, hop, n):
	return _hang(C.sua(don["id"], {"items": [{"variation_id": hop, "quantity": n}]}))


@ca("v1179 bench: 10 hộp đầu tiên, mỗi hộp một khăn: đơn cuối nhận phần còn lại, đổi số hộp và huỷ đơn thì phần dư về cho đơn sau, tiền khách không đổi")
def _():
	that = _that()
	hop, khan = _mon_thu()
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], cach_thuc="Mua X tang Y", so_qua_toi_da=10, ten_qua_web="khăn thử 1179")
		a, b = _dat((hop, 4)), _dat((hop, 3))
		la("theo hộp", (_hang(a), _hang(b)), ([(hop, 4), (khan, 4)], [(hop, 3), (khan, 3)]))
		la("thẻ Tạo đơn: mua 5 còn 3", [(x["sl"], x["con"], x["con_mon"]) for x in q.cho_the({"mon": [{"ma": hop, "sl": 5, "gia": 100000}]})], [(3, None, 3)])
		c = _dat((hop, 5))
		la("đơn cuối nhận phần còn lại", (_hang(c), c["total_price_after_sub_discount"]), ([(hop, 5), (khan, 3)], 500000))
		la("đủ 10: đơn sau không có, web và màn mùa biết", (_hang(_dat((hop, 1))), q.ten_qua_het([km]), [(x["da_mon"], x["so_mon"], x["con"]) for x in q.tinh_trang([hop]) if x["ten"].endswith("kiểm 1161")]),
			([(hop, 1)], ["khăn thử 1179"], [(10, 10, 0)]))
		la("màn Khuyến mãi", [(x["da_tang"], x["dung_duoc"]) for x in K.ds_ctkm(tat_ca=1)["km"] if x["name"] == km], [(10, 0)])
		la("B thêm hộp lúc hết quà: giữ phần đang có", _sua(b, hop, 6), [(hop, 6), (khan, 3)])
		la("A bớt còn 1 hộp, B được phần dư", (_sua(a, hop, 1), _sua(b, hop, 6)), ([(hop, 1), (khan, 1)], [(hop, 6), (khan, 6)]))
		la("sổ", _so(km), {a["id"]: 1, b["id"]: 6, c["id"]: 3})
		C.sua(b["id"], {"status": 6})
		la("B huỷ, đơn mới lấy lại", (q.ten_qua_het([km]), _hang(_dat((hop, 9)))), ([], [(hop, 9), (khan, 6)]))
		frappe.db.set_value(q.KM, km, "so_qua_toi_da", 2, update_modified=False)
		la("hạ trần: đơn cũ không mất quà", _sua(c, hop, 5), [(hop, 5), (khan, 3)])
	la("chương trình, mùa thật giữ nguyên", _that(), that)


@ca("v1179 bench: đơn Pancake cũ đếm lại theo số hộp lúc đồng bộ, đơn giữ trước được trước, hoá đơn có đúng số khăn đang giữ")
def _():
	from vagabond import ban_hang as B

	hop, khan = _mon_thu()
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], cach_thuc="Mua X tang Y", so_qua_toi_da=5)
		cu = lambda ma, n, tt=1: {"id": ma, "status": tt, "items": [{"quantity": n, "variation_info": {"display_id": hop, "retail_price": 100000}}]}  # noqa: E731
		for ma, luc in (("KIEM1179B", "2026-12-26 10:00:00"), ("KIEM1179A", "2026-12-25 10:00:00")):
			q.ghi_luot(K._doc_ctkm(km), ma, "Pancake", "", "", 60000, luc=luc)
		q.soat_don_cu([cu("KIEM1179B", 3), cu("KIEM1179A", 4)])
		la("A trước", _so(km), {"KIEM1179A": 4, "KIEM1179B": 1})
		la("hoá đơn", [[(r["item_code"], r["qty"]) for r in B._dong_hang(cu(m, n))[0]] for m, n in (("KIEM1179A", 4), ("KIEM1179B", 3))], [[(hop, 4), (khan, 4)], [(hop, 3), (khan, 1)]])
		hd = lambda m, n: [(r["item_code"], r["qty"]) for r in B._dong_hang(cu(m, n))[0]]  # noqa: E731
		q.soat_don_cu([cu("KIEM1179A", 4, 6)])
		la("A huỷ, B chưa soát lại: hoá đơn B vẫn đúng số đang giữ", (hd("KIEM1179B", 3), _so(km)), ([(hop, 3), (khan, 1)], {"KIEM1179B": 1}))
		q.soat_don_cu([cu("KIEM1179B", 3, 3)])
		la("B đã giao: không ghi thêm khăn vào đơn đã đi", (_so(km), hd("KIEM1179B", 3)), ({"KIEM1179B": 1}, [(hop, 3), (khan, 1)]))
		q.soat_don_cu([cu("KIEM1179B", 3)])
		la("soát lại thì B đủ, hoá đơn theo sổ", (_so(km), hd("KIEM1179B", 3)), ({"KIEM1179B": 3}, [(hop, 3), (khan, 3)]))
		# v1210: Sales đã tự gõ 2 khăn rồi giảm đơn đúng tiền khăn, hoá đơn và vận đơn chỉ thêm khăn còn thiếu.
		from vagabond import van_don as V

		tay = dict(cu("KIEM1179B", 3), total_discount=120000)
		tay["items"].append({"quantity": 2, "variation_info": {"display_id": khan, "retail_price": 60000, "name": "Khăn Sales gõ"}})
		la("Sales gõ tay", ([(r["item_code"], r["qty"], r.get("is_free_item") or 0) for r in B._dong_hang(tay)[0]], [(m["ma_hang"], m["so_luong"], m["tang"]) for m in V._mon_tu_pancake(tay)]),
			([(hop, 3, 0), (khan, 2, 0), (khan, 1, 1)], [(hop, 3, 0), (khan, 2, 0), (khan, 1, 1)]))
		vd = frappe.get_doc({"doctype": "Van Don", "ngay_giao": "2027-01-25", "ma_don": "KIEM1179B", "pancake_id": "KIEM1179B", "khach": "Khách giả", "sdt": "0900001210", "dia_chi": "1 Đường Thử", "trang_thai": "Chờ giao"})
		vd.flags.ignore_permissions = vd.flags.ignore_mandatory = True
		vd.insert()
		V._ghi_mon(vd.name, V._mon_tu_pancake(cu("KIEM1179B", 3)))
		la("vận đơn ghi được, đọc lại không coi là đổi", ([(m.ma_hang, m.so_luong, m.tang) for m in frappe.get_doc("Van Don", vd.name).mon], V._mon_khac(vd.name, V._mon_tu_pancake(cu("KIEM1179B", 3)))),
			([(hop, 3, 0), (khan, 3, 1)], False))


@ca("v1179 bench: quầy tính và ghi đúng số khăn đã tặng, đơn đặt sau chỉ còn phần còn lại")
def _():
	hop, khan = _mon_thu()
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], cach_thuc="Mua X tang Y", so_qua_toi_da=3)
		gio = [{"item_code": hop, "qty": 2, "rate": 100000}, {"item_code": khan, "qty": 2, "rate": 60000}]
		kq = K.tinh(gio, ctkm=[km])
		la("bill", (kq["tong_giam"], [x["so_qua"] for x in kq["ap"]]), (120000, [2]))
		K.ghi_su_dung(kq)
		la("đơn đặt còn 1", _hang(_dat((hop, 2))), [(hop, 2), (khan, 1)])
		# Bill quầy ghi trước bản này: bản vá đọc lại số khăn từ món trên hoá đơn.
		from vagabond.patches import v1179_dem_theo_so_qua as V

		frappe.get_doc({"doctype": "Sales Invoice Item", "name": "KIEM1179-1", "parent": "HD-KIEM-1179-Q", "parenttype": "Sales Invoice", "parentfield": "items", "idx": 1, "item_code": hop, "qty": 2, "rate": 100000, "amount": 200000}).db_insert()
		frappe.get_doc({"doctype": "Sales Invoice Item", "name": "KIEM1179-2", "parent": "HD-KIEM-1179-Q", "parenttype": "Sales Invoice", "parentfield": "items", "idx": 2, "item_code": khan, "qty": 2, "rate": 60000, "amount": 120000}).db_insert()
		frappe.db.sql("update `tab%s` set so_qua = 0, hoa_don = 'HD-KIEM-1179-Q' where ctkm = %%s and ifnull(don, '') = ''" % q.LUOT, (km,))
		V.dien_so_qua()
		la("số khăn của bill cũ", _so(km).get(None, _so(km).get("")), 2)
		la("bill sau báo hết", ["tặng hết" in x["ly_do"] for x in K.tinh(gio, ctkm=[km])["bo"]], [True])


@ca("v1179 bench: bản vá đổi 150 lượt thành số món, bù khăn cho đơn đã đặt theo số hộp, tiền đơn không đổi; đơn đã ghi sổ, đã gửi, người đã khai khác thì giữ; chạy lại không đổi")
def _():
	from vagabond.patches import v1179_dem_theo_so_qua as V

	that = _that()
	hop, khan = _mon_thu()
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], so_lan_toi_da=9)
		a, b, so, gui = (_dat((hop, n)) for n in (3, 5, 2, 2))
		q.ghi_luot(K._doc_ctkm(km), "KIEM1179P", "Pancake", "", "", 60000)
		# Chương trình và lượt ngoài phạm vi ca, cũng chưa có số món: bản vá trong ca không được chạm.
		ngoai = _ct([(hop, 1)], [(khan, 1)], tu_them=0, ten="Ngoài phạm vi kiểm 1161")
		frappe.flags.vgb_chi_ctkm = [km]
		q.ghi_luot(K._doc_ctkm(ngoai), "KIEM1179N", "Pancake", "", "", 0, so_qua=0)
		so_ngoai = lambda: frappe.db.sql("select count(*), sum(so_qua), max(modified) from `tab%s` where ctkm != %%s" % q.LUOT, (km,))  # noqa: E731
		truoc = so_ngoai()
		la("Tặng món: chưa đổi cách thức thì bản vá thôi", V.ap(km, 9), None)
		K.luu_ctkm(json.dumps({"cach_thuc": "Mua X tang Y"}), km)
		C.sua(gui["id"], {"status": 2})
		frappe.get_doc({"doctype": "Sales Invoice", "name": "HD-KIEM-1179", "docstatus": 1, "custom_pancake_id": so["id"]}).db_insert()
		frappe.db.sql("update `tab%s` set so_qua = 0 where ctkm = %%s" % q.LUOT, (km,))
		cu_gui = q.qua_trong_don(C.doc(gui["id"])["items"])
		la("đã gửi đi thì không thêm khăn", cu_gui, {khan: 1})
		V.dien_so_qua()
		la("điền số món từ dòng quà trong đơn", _so(km), {a["id"]: 1, b["id"]: 1, so["id"]: 1, gui["id"]: cu_gui[khan], "KIEM1179P": 1})
		frappe.db.sql("update `tab%s` set so_qua = 0 where ctkm = %%s" % q.LUOT, (km,))
		with patch.object(V, "KHAN", km), patch.object(V, "SO_QUA", 9):
			V.execute()
			mot = (_so(km), frappe.db.count("Error Log", {"method": ["like", "v1179:%"]}))
			V.execute()
			la("execute chạy lại không đổi", (_so(km), frappe.db.count("Error Log", {"method": ["like", "v1179:%"]})), mot)
		la("trần", frappe.db.get_value(q.KM, km, ["so_lan_toi_da", "so_qua_toi_da"]), (0, 9))
		sau = [C.doc(x["id"]) for x in (a, b, so)]
		con_b = 9 - 3 - 1 - 1 - cu_gui[khan]
		la("khăn", [q.qua_trong_don(o["items"]) for o in sau], [{khan: 3}, {khan: min(5, con_b)}, {khan: 1}])
		la("tiền không đổi", [o["total_price_after_sub_discount"] for o in sau], [o["total_price_after_sub_discount"] for o in (a, b, so)])
		dung("không vượt trần", sum(_so(km).values()) <= 9)
		ra = V.bu_qua(km)
		la("xét lại: giữ nguyên, bỏ qua, lỗi", (ra["doi"], ra["nguyen"], ra["bo_qua"], ra["loi"]), (0, 2, 2, 0))
		la("lượt ngoài phạm vi giữ nguyên", so_ngoai(), truoc)
	la("chương trình, mùa thật giữ nguyên", _that(), that)


@ca("v1210 bench: đơn Pancake Sales đã tự gõ khăn rồi giảm đơn, ghi sổ thật: gõ đủ hay gõ thiếu thì kho đều trừ đúng 2 khăn, khách trả đúng tiền 2 hộp, sổ cái cân")
def _():
	from vagabond.khung.kiem_that import nen

	nen._boc_rieng(_pancake_ghi_so, ("Vagabond Settings", "Stock Settings"))()


def _pancake_ghi_so():
	from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry

	from vagabond import ban_hang as B
	from vagabond import hach_toan_kho as hk
	from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as H

	hop, khan = (H._mon_thu("KT1210-%s-%s" % (x, frappe.generate_hash(length=8))) for x in "HK")
	try:
		ct, kho, _tk621, _tk154, tk632 = H._nen("KT1210-")
		tk_tang = H._tk(ct, "64181", "Chi phí biếu tặng khách hàng", "Expense")
		for ma, gia in ((hop, 40000), (khan, 25000)):
			ph = make_stock_entry(item_code=ma, qty=10, company=ct, to_warehouse=kho, rate=gia, do_not_save=True)
			H._luu(ph)
			ph.submit()
		for ma, gia in ((hop, 108000), (khan, 60000)):
			frappe.db.set_value("Item", ma, {"standard_rate": gia, "is_sales_item": 1}, update_modified=False)
		with _canh():
			km = _ct([(hop, 1)], [(khan, 1)], cach_thuc="Mua X tang Y", so_qua_toi_da=10)
			for go in (2, 1, 0):  # số khăn Sales đã tự gõ, giảm đơn đúng bằng tiền số khăn đó
				ma = "KIEM1210%s" % go
				o = {"id": ma, "status": 1, "total_discount": 60000 * go, "items": [{"quantity": 2, "variation_info": {"display_id": hop, "retail_price": 108000}}]
					+ ([{"quantity": go, "variation_info": {"display_id": khan, "retail_price": 60000}}] if go else [])}
				q.ghi_luot(K._doc_ctkm(km), ma, "Pancake", "", "", 60000, so_qua=2)
				with patch.object(hk, "_tk_mon_tang", lambda cty: tk_tang):
					hd = H._hoa_don(ct, hop, 2)
					hd.set("items", [])
					for r in B._dong_hang(o)[0]:
						hd.append("items", r)
					hd.apply_discount_on, hd.discount_amount = "Grand Total", o["total_discount"]
					hd.save()
					hd.reload()
					hd.flags.ignore_permissions = True
					hd.submit()
				hd.reload()
				xuat, von = {}, {}
				for r in frappe.get_all("Stock Ledger Entry", filters={"voucher_type": "Sales Invoice", "voucher_no": hd.name, "is_cancelled": 0}, fields=["item_code", "actual_qty", "stock_value_difference"]):
					xuat[r.item_code] = xuat.get(r.item_code, 0) + r.actual_qty
					von[r.item_code] = von.get(r.item_code, 0) - r.stock_value_difference
				gl = H._gl("Sales Invoice", hd.name)
				la("Sales gõ %s: khách trả, phải thu, xuất kho" % go, (round(hd.grand_total), round(hd.outstanding_amount), xuat), (216000, 216000, {hop: -2, khan: -2}))
				la("Sales gõ %s: giá vốn vào 632 và biếu tặng, sổ cân" % go, (round(H._so(gl, tk632) + H._so(gl, tk_tang), 2), H._so(gl, tk_tang), round(sum(d.debit - d.credit for d in gl), 2)),
					(round(von[hop] + von[khan], 2), round(von[khan] * (2 - go) / 2, 2), 0))
	finally:
		H._tat()
