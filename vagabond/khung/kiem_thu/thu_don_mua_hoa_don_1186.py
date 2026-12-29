"""v1186: đơn mua nhận ra hoá đơn đã nối qua phiếu nhập (Thu mua báo 29/12/2026). Dữ liệu giả."""

import subprocess
from unittest.mock import patch

import frappe

from vagabond import don_mua_hoa_don as dh, lo_chi_tra_truoc as tt, mua_hang
from vagabond.khung.kiem_thu.nen import HOM_NAY, ca, don_mua, dung, la


def _d(dong, ton, tien, don="A"):
	return {"don": don, "dong": dong, "ton": ton, "tien": tien}


def _h(dong, ton, don="A"):
	return {"don": don, "dong": dong, "ton": ton}


@ca("v1186 phần trăm hoá đơn: theo số lượng từng dòng; nhiều hoá đơn cộng lại; dòng thừa không bù dòng thiếu; trả hàng trừ ra")
def _tinh():
	don = [_d("1", 10, 1000), _d("2", 4, 3000)]
	pt = lambda *hd: dh.tinh(don, hd)["A"]
	la("chưa có", pt(), 0.0)
	la("đủ cả hai", pt(_h("1", 10), _h("2", 4)), 100.0)
	la("chỉ dòng 1, cân theo tiền", pt(_h("1", 10)), 25.0)
	la("hai tờ cộng lại", pt(_h("1", 6), _h("1", 4), _h("2", 4)), 100.0)
	la("dòng 1 thừa không bù dòng 2", pt(_h("1", 100)), 25.0)
	la("trả hàng trừ ra", pt(_h("1", 10), _h("2", 4), _h("2", -4)), 25.0)
	la("trả nhiều hơn không xuống âm", pt(_h("1", -5)), 0.0)
	la("đơn toàn hàng tặng vẫn tính được", dh.tinh([_d("1", 2, 0), _d("2", 2, 0)], [_h("1", 2)])["A"], 50.0)
	la("dòng 0 đ trong đơn có tiền không kéo xuống", dh.tinh([_d("1", 2, 500), _d("2", 1, 0)], [_h("1", 2)])["A"], 100.0)
	la("đơn khác không lẫn", dh.tinh(don + [_d("1", 1, 9, "B")], [_h("1", 1, "B")]), {"A": 0.0, "B": 100.0})
	la("thiếu rất ít cũng không tròn thành đủ", dh.tinh([_d("1", 1, 100000000), _d("2", 1, 5000)], [_h("1", 1)])["A"], dh.CHUA_DU)
	dung("mốc chưa đủ nằm dưới mốc chặn", dh.CHUA_DU < 99.99)
	la("đơn không có số lượng", dh.tinh([_d("1", 0, 0)], [_h("1", 3)]), {"A": 0.0})
	la("lấy số lớn hơn", [dh.phan_tram(0, {"phan_tram": 100.0}), dh.phan_tram(40, {"phan_tram": 0}), dh.phan_tram(None, None)], [100.0, 40.0, 0.0])


@ca("v1186 xếp nhóm: nhận đủ, hoá đơn nối qua phiếu nhập thì là Xong; chưa nhận đủ thì vẫn chờ hàng")
def _nhom():
	d = don_mua(1, per_received=100, per_billed=0)
	bc = lambda pt: {"hom_nay": HOM_NAY, "hoa_don": {d["name"]: {"phan_tram": pt}}}
	la("đủ", mua_hang._xep_po(d, bc(100.0)), "xong")
	la("mới một phần", mua_hang._xep_po(d, bc(60.0)), "cho_hoa_don")
	la("đơn khác có hoá đơn không lây sang", mua_hang._xep_po(d, {"hom_nay": HOM_NAY, "hoa_don": {"DMH-KHAC": {"phan_tram": 100}}}), "cho_hoa_don")
	la("chưa nhận đủ", mua_hang._xep_po(dict(d, per_received=50), bc(100.0)), "nhan_mot_phan")


@ca("v1186 đọc theo đơn: tờ nháp để riêng, không tính phần trăm; một dòng hoá đơn không đếm hai lần; đơn lạ bỏ qua")
def _doc():
	o = lambda ten, hd, ds, don, dong, ton: frappe._dict(name=ten, hoa_don=hd, docstatus=ds, is_return=0, ton=ton, qty=ton, uom="Kg", pr_detail="PN-" + dong, don=don, dong=dong)
	thang = [o("a", "HD-1", 1, "A", "1", 5)]
	qua = [o("a", "HD-1", 1, "A", "1", 5), o("b", "HD-2", 1, "A", "1", 5), o("c", "HD-3", 0, "B", "9", 7), o("d", "HD-9", 1, "LA", "1", 1)]
	dong = [frappe._dict(name="1", parent="A", stock_qty=20, amount=100)]
	hoi = []

	def sql(cau, *a, **k):
		if "Quy Cach Doi Chieu" in cau:
			return []
		hoi.append(cau)
		return list(thang if "pii.purchase_order in" in cau else qua)
	with patch.object(frappe.db, "sql", sql), patch.object(frappe.db, "has_column", lambda *a: True, create=True), \
			patch.object(frappe, "get_all", lambda *a, **k: dong):
		la("kết quả", dh.doc(["A", "B", "A", None]), {
			"A": {"phan_tram": 50.0, "hoa_don": ["HD-1", "HD-2"], "hoa_don_nhap": []},
			"B": {"phan_tram": 0.0, "hoa_don": [], "hoa_don_nhap": ["HD-3"]}})
		la("hai câu hỏi hoá đơn cho cả tập", len(hoi), 2)
		dung("bỏ tờ đã bỏ và tờ đã huỷ", all("vgb_huy, 0) = 0" in c and "pi.docstatus < 2" in c for c in hoi))
	la("không có đơn thì không hỏi", dh.doc([]), {})


@ca("v1186 trả trước: đơn đã có hoá đơn qua phiếu nhập thì lô chi nhắc kiểm trả hai lần, không chặn")
def _tra_truoc():
	po = frappe._dict(name="A", docstatus=1, status="To Bill", grand_total=1000, rounded_total=0, advance_paid=0, per_billed=0, currency="VND", vgb_huy=0)
	with patch.object(frappe, "get_all", lambda *a, **k: [po]), patch.object(tt, "_phieu_khac", lambda *a: []), \
			patch.object(dh, "doc", lambda ds: {"A": {"phan_tram": 100.0}}):
		ds = tt._don(["A"], "PE-1")
	la("phần trăm thật", ds[0]["da_lap_hd"], 100.0)
	ly, _nhac = tt.kiem_don_mua(ds, 500)
	la("chỉ nhắc", [m for m, _c in ly], [tt.lc.XEM])
	dung("có câu trả hai lần", "tránh trả hai lần" in ly[0][1])


@ca("v1186 màn đơn mua: có hoá đơn, chờ Kế toán ghi sổ, chưa có gì đều nói rõ")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/don_mua_hoa_don_1186.cjs"], capture_output=True, text=True)
	dung("ca node: " + (r.stderr or r.stdout)[-900:], r.returncode == 0)


@ca("v1186 lập trả trước: đơn đủ hoá đơn đã ghi sổ thì chặn ở danh sách, ở chi tiết và lúc lập phiếu; hoá đơn nháp chỉ nhắc")
def _chan_tra_truoc():
	from vagabond import tra_truoc as tr

	class Dung(Exception):
		pass

	def nem(cau, *a, **k):
		raise Dung(cau)
	po = frappe._dict(name="A", docstatus=1, status="To Bill", supplier="", supplier_name="NCC gia", transaction_date="2026-12-01",
		grand_total=1000, advance_paid=0, per_billed=0, currency="VND")
	hoi = []

	def chay(hd):
		def doc(ds):
			hoi.append(list(ds))
			return {"A": hd} if hd else {}
		with patch.object(dh, "doc", doc), patch.object(tr, "_chan", lambda: None), patch.object(frappe, "throw", nem), \
				patch.object(frappe.db, "exists", lambda dt, *a: dt == tr.PO), patch.object(frappe, "get_doc", lambda *a: po), \
				patch.object(frappe, "get_all", lambda *a, **k: [po]):
			ds, mot = tr.ds_don_mua()["don"][0], tr.chi_tiet_don("A")
			try:
				tr.tao_phieu("A", 500, "", "")
				loi = ""
			except Dung as e:
				loi = str(e)
		la("danh sách và chi tiết cùng một câu", [ds[k] for k in ("lap_duoc", "vi_sao", "da_lap_hd", "tran", "nhac_hd")],
			[mot[k] for k in ("lap_duoc", "vi_sao", "da_lap_hd", "tran", "nhac_hd")])
		return mot, loi
	QUA = "Chưa chọn nguồn tiền để chi."
	x, loi = chay({"phan_tram": 100.0, "hoa_don": ["HD-1"], "hoa_don_nhap": []})
	la("đủ hoá đơn thì khoá", (x["lap_duoc"], x["tran"], x["nhac_hd"]), (0, 0.0, ""))
	dung("câu chặn lúc lập", "đã có hoá đơn cho toàn bộ giá trị" in loi and loi == x["vi_sao"])
	x, loi = chay({"phan_tram": 0.0, "hoa_don": [], "hoa_don_nhap": ["HD-2", "HD-3"]})
	la("hoá đơn nháp vẫn lập được", (x["lap_duoc"], x["tran"], loi), (1, 1000.0, QUA))
	dung("nhắc hoá đơn nháp", "2 hoá đơn chờ Kế toán ghi sổ" in x["nhac_hd"])
	x, loi = chay({"phan_tram": 60.0, "hoa_don": ["HD-1"], "hoa_don_nhap": []})
	la("mới một phần vẫn lập được", (x["lap_duoc"], loi), (1, QUA))
	dung("nhắc phần đã có hoá đơn", "60% giá trị" in x["nhac_hd"])
	x, loi = chay(None)
	la("chưa có hoá đơn thì không nhắc", (x["lap_duoc"], x["nhac_hd"], loi), (1, "", QUA))
	po.update(per_billed=100)
	la("ERPNext tự báo đủ thì vẫn chặn", chay(None)[0]["lap_duoc"], 0)
	la("mỗi lần chỉ hỏi đúng đơn đang xem", {tuple(h) for h in hoi}, {("A",)})


@ca("v1186 quy cách: phiếu nhập được xác nhận lại 500 g thành 1.000 g mỗi hộp thì hoá đơn 9 trên 18 hộp là 50%, không phải đủ")
def _quy_cach():
	cc = {"he_so_cu": 500, "he_so_moi": 1000, "uom": "Hộp"}
	r = lambda qty, hs, uom="Hộp": {"qty": qty, "ton": qty * hs, "uom": uom}
	la("đổi về quy cách lúc đặt", [dh.ve_quy_cach_goc(*x) for x in (
		(r(9, 1000), cc), (r(9, 500), cc), (r(-9, 1000), cc), (r(9000, 1, "Gram"), cc), (r(9, 1000), None))],
		[4500.0, 4500.0, -4500.0, 4500.0, 9000.0])

	def doc(*hd):
		qua = [frappe._dict(name="d%d" % i, hoa_don="HD-%d" % i, docstatus=1, is_return=int(q < 0), qty=q, ton=q * hs, uom="Hộp",
			pr_detail="PN-1", don="A", dong="1") for i, (q, hs) in enumerate(hd)]

		def sql(cau, *a, **k):
			if "Quy Cach Doi Chieu" in cau:
				return [frappe._dict(cc, dong_nhap="PN-1")]
			return [] if "pii.purchase_order in" in cau else qua
		with patch.object(frappe.db, "sql", sql), patch.object(frappe.db, "has_column", lambda *a: True, create=True), \
				patch.object(frappe, "get_all", lambda *a, **k: [frappe._dict(name="1", parent="A", stock_qty=9000, amount=5400000)]):
			return dh.doc(["A"])["A"]["phan_tram"]
	la("9 hộp", doc((9, 1000)), 50.0)
	la("đủ 18 hộp", doc((9, 1000), (9, 1000)), 100.0)
	la("đủ rồi trả lại 9", doc((18, 1000), (-9, 1000)), 50.0)
	la("hoá đơn cũ còn hệ số 500", doc((9, 500)), 50.0)
