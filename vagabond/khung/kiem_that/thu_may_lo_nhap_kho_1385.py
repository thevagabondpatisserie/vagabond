"""v1420 (anh Việt chọn 02/01/2027 "Máy lo giấy tờ, Kho đếm một lần") chạy THẬT trên ERPNext.

1. Phiếu nháp lập sẵn là chờ hàng; hoá đơn đúng món về thì thành cần đếm, kèm số để điền. Máy không tự ghi sổ.
2. Xác nhận đơn phần giao dư ở nút thường thì phần dư vào kho đúng một lần, sổ cái Nợ kho, Có hàng về chưa có hoá đơn.
3. Đơn phần dư đã xác nhận mà chưa vào kho: bấm Nhập kho phần dư được, phiếu nháp lập tay bị bỏ, không nhập hai lần.
4. Phiếu chuyển quá 48 giờ máy tự đóng: sổ kho không đổi, khai thiếu sau đó vẫn ra phiếu trả.

Nhà cung cấp, kho, mã hàng đều do ca dựng. Hàm lịch nhận danh sách phiếu của ca."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, flt, now_datetime, today

from vagabond import chung_tu, don_mua_cho, hang_ve, nhan_dieu_chuyen as ndc, nhan_du, nhan_hang, tin_kho, viec_he_thong
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_kho_nhan_chuyen_838 import _goi, _pr_nhap
from vagabond.khung.kiem_that.thu_nhan_du_1053 import _gl, _hd, _mon, _ncc, _nem, _nhan_du_qua_phieu, _so_sle
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _chuyen, _goc, _luu, _nen, _nhap, _phieu_tra_cua, _ton, _xac_nhan


def _phieu_nhap_cua(don, ds=1):
	return sorted(set(frappe.get_all("Purchase Receipt Item", filters={"purchase_order": don, "docstatus": ds}, pluck="parent", limit_page_length=0)))


@ca("v1420 thật: phiếu lập sẵn là chờ hàng; hoá đơn về thì cần đếm đúng một phiếu, điền sẵn số; ghi sổ rồi hoá đơn đó không báo nhầm phiếu kia")
def _phan_loai():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1385A")
	ncc, ma = _ncc(), _mon()
	p1, p2 = _pr_nhap(ct, ncc, ma, kho, 10), _pr_nhap(ct, ncc, ma, kho, 10)
	hai = [p1.name, p2.name]

	def nhom():
		v = hang_ve.phan_loai(hai)
		return [v[x]["nhom"] for x in hai if x in v]
	# Phiếu nháp của nhà cung cấp ngoài ca (đứng thay phiếu thật trên site) không được đọc tới.
	ngoai = _ncc()
	pn = _pr_nhap(ct, ngoai, ma, kho, 10)
	nen._DA_TAO.remove(("Supplier", ngoai))
	la("phiếu ngoài ca không bị đọc", (pn.name in hang_ve.phieu_song(), set(hai) <= set(hang_ve.phieu_song()), hang_ve.phan_loai([pn.name])), (False, True, {}))
	don = p1.items[0].purchase_order
	la("chưa có dấu hiệu: cả hai chờ hàng", nhom(), ["cho", "cho"])
	la("đơn không mang tiếng Kho đang nhận", don_mua_cho.tinh_trang(don)["dang_nhan"], 0)
	hd = _hd(ncc, [(ma, 8, 1000)], today())
	v = hang_ve.phan_loai(hai)
	dem = [x for x in hai if v[x]["nhom"] == "dem"]
	la("một hoá đơn báo đúng một phiếu", len(dem), 1)
	pr = p1 if dem == [p1.name] else p2
	kia = p2 if pr is p1 else p1
	la("số trên hoá đơn để điền sẵn, đúng dòng", (v[pr.name]["hd"], v[pr.name]["sl"]), (hd.name, {pr.items[0].name: 8.0}))
	dung("số trên ô Nhập kho đếm phiếu này, không đếm phiếu kia", pr.name in nhan_hang.phieu_cho_nhan() and kia.name not in nhan_hang.phieu_cho_nhan())
	la("đơn của phiếu đó nay là Kho đang nhận", don_mua_cho.tinh_trang(pr.items[0].purchase_order)["dang_nhan"], 1)
	la("máy chỉ phân loại, không ghi sổ", (frappe.db.get_value("Purchase Receipt", pr.name, "docstatus"), _so_sle(ma)), (0, 0))
	tin = []
	with patch.object(tin_kho.kenh_zalo, "bao", lambda *a, **k: tin.append(k) or "T"), patch.object(hang_ve, "_nguoi_dem", lambda p: ["kho@gia.invalid"]):
		la("báo Kho một tin", hang_ve.bao_can_dem(hai), 1)
	la("chỉ trong app, đúng phiếu", (tin[0]["chi_app"], tin[0]["nguon"]), (1, pr.name))
	o = viec_he_thong.O_CHUA_VE
	frappe.db.set_value("Purchase Receipt", pr.name, o, today(), update_modified=False)
	dung("Kho bấm Hàng chưa về: thôi đếm phiếu đó hôm nay", hang_ve.phan_loai([pr.name])[pr.name]["nhom"] == "cho")
	frappe.db.set_value("Purchase Receipt", pr.name, o, None, update_modified=False)
	pr.reload()
	g = _goi(pr, 8)
	if not khong_nem("Kho đếm rồi ghi sổ", lambda: nhan_hang.ghi_phieu_nhap(json.dumps(g["doc"]), json.dumps(g["dong"]))):
		return
	la("kho tăng đúng số đếm", _ton(ma, kho), 8.0)
	la("phiếu đã ghi sổ ra khỏi danh sách; hoá đơn đó không báo nhầm phiếu kia", (nhom(), hang_ve.phan_loai([kia.name])[kia.name]["nhom"]), (["cho"], "cho"))


@ca("v1420 thật: xác nhận đơn phần giao dư ở nút thường thì phần dư vào kho đúng một lần, sổ cái đúng tài khoản")
def _xac_nhan_thuong():
	ct, kho, tk, ma, _pr, ra = _nhan_du_qua_phieu()
	cho = frappe.db.get_value("Company", ct, "stock_received_but_not_billed")
	nen._DA_TAO.append(("Purchase Order", ra["don_du"][0]))
	du = frappe.get_doc("Purchase Order", ra["don_du"][0])
	la("chưa xác nhận: kho 10", _ton(ma, kho), 10.0)
	khong_nem("xác nhận bằng nút thường", du.submit)
	ph = _phieu_nhap_cua(du.name)
	nen._DA_TAO += [("Purchase Receipt", x) for x in ph]
	la("một phiếu nhập, kho 15", (len(ph), _ton(ma, kho)), (1, 15.0))
	la("Nợ kho 5.000, Có hàng về chưa có hoá đơn 5.000", (_gl(ph[0], tk), _gl(ph[0], cho)), (5000.0, -5000.0))
	n = _so_sle(ma)
	la("bấm thêm Nhập kho phần dư: trả phiếu cũ, sổ kho không đổi", (nhan_du.duyet(du.name)["phieu"], _so_sle(ma), _ton(ma, kho)), (ph[0], n, 15.0))
	la("hết chờ duyệt", nhan_du.cho_duyet(du.supplier), [])


@ca("v1420 thật: nhập phần dư hỏng hay người khác Thu mua xác nhận thì kho không đổi, việc còn treo; bấm Nhập kho thì bỏ phiếu nháp tay, nhập một lần")
def _xac_nhan_roi_moi_nhap():
	from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt

	_ct, kho, _tk, ma, _pr, ra = _nhan_du_qua_phieu()
	nen._DA_TAO.append(("Purchase Order", ra["don_du"][0]))
	du = frappe.get_doc("Purchase Order", ra["don_du"][0])
	du.flags.ignore_permissions = True

	def hong(*a, **k):
		raise frappe.ValidationError("nhập hỏng giả")
	with patch.object(nhan_du, "_nhap_kho", hong):
		khong_nem("máy nhập hỏng thì đơn vẫn xác nhận được", du.submit)
	la("đơn đã xác nhận, kho chưa đổi", (frappe.db.get_value("Purchase Order", du.name, "docstatus"), _ton(ma, kho), _phieu_nhap_cua(du.name)), (1, 10.0, []))
	la("vẫn là việc chờ của Thu mua", [x["name"] for x in nhan_du.cho_duyet(du.supplier)], [du.name])
	du.reload()
	t = nhan_du.thong_tin(du)
	la("màn đơn còn nút nhập, không còn nút trả", (t["cho"], t["da_xn"]), (1, 1))
	_nem("đã xác nhận thì không trả ở đây", lambda: nhan_du.tra_ncc(du.name, "Giao nhầm"), "đã xác nhận")
	tay = _luu(make_purchase_receipt(du.name))
	la("phiếu nháp của phần dư là việc Thu mua, không phải việc đếm", hang_ve.phan_loai([tay.name])[tay.name]["nhom"], "du")
	with patch("vagabond.quyen_phan_he.duoc_thu_mua", lambda *a: False):
		_nem("không phải Thu mua thì không nhập được", lambda: nhan_du.duyet(du.name), "không có quyền")
	# Site kiểm mới cài không có ô Huỷ trên phiếu nhập (site thật có): khi đó chỉ xem máy có gọi bỏ đúng phiếu.
	co, goi, that = nhan_du.co_o("Purchase Receipt", "vgb_huy"), [], chung_tu.danh_dau_huy
	with patch.object(chung_tu, "danh_dau_huy", lambda d, *a, **k: goi.append(d.name) or (that(d, *a, **k) if co else None)):
		r = khong_nem("bấm Nhập kho phần dư", lambda: nhan_du.duyet(du.name))
	if not r:
		return
	nen._DA_TAO.append(("Purchase Receipt", r["phieu"]))
	la("kho 15, đúng một phiếu ghi sổ", (_ton(ma, kho), _phieu_nhap_cua(du.name)), (15.0, [r["phieu"]]))
	la("bỏ đúng phiếu nháp lập tay", goi, [tay.name])
	if co:
		la("phiếu nháp lập tay đã bỏ", (frappe.db.get_value("Purchase Receipt", tay.name, ["docstatus", "vgb_huy"]), hang_ve.phan_loai([tay.name])), ((0, 1), {}))
	n = _so_sle(ma)
	la("bấm lần hai không nhập thêm", (nhan_du.duyet(du.name)["phieu"], _so_sle(ma)), (r["phieu"], n))


@ca("v1420 thật: người ngoài Thu mua xác nhận đơn phần dư thì máy không tự nhập kho")
def _khong_phai_thu_mua():
	_ct, kho, _tk, ma, _pr, ra = _nhan_du_qua_phieu()
	nen._DA_TAO.append(("Purchase Order", ra["don_du"][0]))
	du = frappe.get_doc("Purchase Order", ra["don_du"][0])
	du.flags.ignore_permissions = True
	with patch("vagabond.quyen_phan_he.duoc_thu_mua", lambda *a: False):
		khong_nem("xác nhận", du.submit)
	la("kho giữ 10, chưa có phiếu nhập", (_ton(ma, kho), _phieu_nhap_cua(du.name)), (10.0, []))


@ca("v1420 thật: phiếu chuyển quá 48 giờ máy tự đóng, sổ kho không đổi; khai thiếu sau đó vẫn ra phiếu trả; người đã khai thì máy không đè")
def _tu_dong():
	ct, di, nhan, a, b = _nen()
	try:
		_nhap(ct, a, di, 10)
		_nhap(ct, b, di, 10)
		p1, p2 = _chuyen(ct, [(a, 10)], di, nhan), _chuyen(ct, [(b, 10)], di, nhan)
		bg, hai = now_datetime(), [p1.name, p2.name]

		def chay(gio):
			return ndc.tu_dong(hai, add_to_date(bg, hours=gio))
		la("kho không phải bấm Đã nhận thì máy không đụng", (chay(49), _goc(p1.name).vgb_nhan_tt or ""), (0, ""))
		with patch.object(ndc, "phai_bam_nhan", lambda k: k == nhan):
			_xac_nhan(nhan, p2.name, [{"ma": b, "nhan": 10}])
			n = _so_sle(a)
			la("chưa đủ 48 giờ", chay(47), 0)
			with patch.object(ndc, "_lay_khoa", lambda *k: False):
				la("có người đang khai thì máy nhường", chay(49), 0)
			la("quá 48 giờ: đóng đúng phiếu chưa ai khai", (chay(49), _goc(p1.name).vgb_nhan_tt, _goc(p2.name).vgb_nhan_tt), (1, "Máy tự đóng", "Đã nhận đủ"))
			la("chạy lại không làm gì, sổ kho không đổi", (chay(50), _so_sle(a), _ton(a, nhan)), (0, n, 10.0))
			la("không ghi số thực nhận thay người", flt(frappe.db.get_value("Stock Entry Detail", {"parent": p1.name}, "vgb_sl_nhan")), 0.0)
			r = khong_nem("đếm thấy thiếu thì vẫn khai được", lambda: _xac_nhan(nhan, p1.name, [{"ma": a, "nhan": 9}]))
			if not r:
				return
			tra = _phieu_tra_cua(p1.name)
			nen._DA_TAO += [("Stock Entry", x["name"]) for x in tra]
			la("một phiếu trả, kho nhận 9, kho giao 1", (len(tra), _ton(a, nhan), _ton(a, di), _goc(p1.name).vgb_nhan_tt), (1, 9.0, 1.0, "Nhận thiếu"))
	finally:
		frappe.clear_document_cache("Stock Settings")
