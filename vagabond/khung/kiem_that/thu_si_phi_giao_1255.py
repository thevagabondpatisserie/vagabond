"""v1255 ca TÍCH HỢP: phí giao đơn sỉ dưới 3 triệu đi từ lúc quán đặt tới hoá đơn và sổ cái.

Khách, món, đơn, địa chỉ, tiền đều GIẢ, dựng qua đúng cửa của app; mọi thứ lùi về điểm lưu. Chỉ giả
phiên đăng nhập của khách, tin Zalo và câu trả lời của hãng giao. Đường ghi sổ không đổi: người bán vẫn
bấm Giao hàng và xuất hoá đơn; ca đối chiếu số tiền, chiều Nợ Có và tài khoản (H10.5).
"""

from unittest import mock

import frappe
from frappe.utils import add_days, flt, today

from vagabond import banh_si as bs, dat_banh, giao_hang, si_phi_giao as sp, si_van_don as sv
from vagabond.khung.kiem_that.nen import _DA_TAO, _boc_rieng, _mot, ca, dung, khong_nem, la, singles_rieng
from vagabond.khung.kiem_that.thu_banh_si_630 import _chot, _dong_giu, _lap, _nen
from vagabond.khung.kiem_that import thu_si_xuat_thieu_1255 as thieu
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _sach
from vagabond.khung.kiem_that.thu_si_van_don_1102 import _ds, _la_nguoi, _nem
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _nguoi
from vagabond.phi_giao import MA_PHI_GIAO

GIAO = {"dia_chi": "12 Đường Thử, Phường Mẫu"}


def _dat(kh, ma, sl, lan, phi_hang, cho_tu_choi=False, **them):
	"""Quán bấm Gửi đơn. phi_hang: số hãng báo, None là hãng hỏng. Trả (kết quả, phiếu đặt, số lần hỏi hãng).
	Không ra đơn là ca ĐỎ, trừ ca cố ý thử đơn bị trả lại (cho_tu_choi): app từ chối bằng kết quả chứ không ném lỗi."""
	hoi = []

	def bao(**k):
		hoi.append(k)
		return {"ok": 1, "total_fee": phi_hang, "km_thang": 9} if phi_hang else {"ok": 0, "ly_do": "loi_thu"}

	du = dict({"ngay": str(add_days(today(), 3)), "dong": [{"ma": ma, "sl": sl}], "giao": GIAO}, **them)
	with mock.patch.object(bs, "_khach_phien", lambda: (kh, "")), mock.patch.object(bs, "_bao_don_moi", lambda *a: None), \
			mock.patch.object(giao_hang, "phi_giao", bao), mock.patch.object(sp, "nguong", lambda: 3000000):
		r = khong_nem("quán đặt", lambda: bs.dat(du, "12551255-1111-4111-8111-%012d" % lan)) or {}
	if not r.get("ma"):
		dung("quán đặt phải ra đơn, app trả: %s" % r, cho_tu_choi)
		return r, None, hoi
	so = frappe.get_doc("Sales Order", frappe.db.get_value("Sales Order", {"vgb_si_ma": r["ma"]}, "name"))
	_DA_TAO.append(("Sales Order", so.name))
	return r, so, hoi


def _tong(so):
	return flt(so.rounded_total) or flt(so.grand_total)


def _phieu_thu(cty, kh, so, tien, so_ct):
	"""Phiếu thu nháp của ca cho đúng phiếu đặt, vào quỹ tiền mặt: không đụng tài khoản ngân hàng của site."""
	pe = frappe.get_doc({"doctype": "Payment Entry", "payment_type": "Receive", "company": cty, "party_type": "Customer", "party": kh.name,
		"paid_amount": tien, "received_amount": tien, "posting_date": today(), "reference_no": so_ct, "reference_date": today(),
		"vgb_phieu_dat": so.name, "vgb_quay": bs._quay(), "paid_to": _mot("Account", {"company": cty, "account_type": "Cash", "is_group": 0, "disabled": 0}),
		"references": [{"reference_doctype": "Sales Order", "reference_name": so.name, "allocated_amount": tien}]})
	pe.setup_party_account_field()
	pe.set_missing_values()
	pe.insert(ignore_permissions=True)
	_DA_TAO.append((pe.doctype, pe.name))
	return pe


@ca("v1255 thật: đơn công nợ dưới mức: phí thành một dòng, vận đơn và giữ chỗ chỉ có bánh; hoá đơn, Nợ 131, Có doanh thu và thuế gồm đúng phí; đủ mức thì không có dòng phí")
def _cong_no():
	cty, ma, kho, kh = _nen(1, "Khách sỉ kiểm 1255 A")
	r, so, hoi = _dat(kh, ma, 3, 1, 45000, cho_tu_choi=True, phi_giao=30000)
	la("phí khác số quán thấy: chưa có đơn nào", ({k: r[k] for k in ("ok", "ly_do", "phi")}, so, frappe.db.count("Sales Order", {"customer": kh.name})), ({"ok": 0, "ly_do": "phi_doi", "phi": 45000}, None, 0))
	r, so, hoi = _dat(kh, ma, 3, 1, 45000, phi_giao=45000)
	if not so:
		return
	la("dòng phiếu đặt", [(d.item_code, flt(d.qty), flt(d.rate)) for d in so.items], [(ma, 3.0, 27000.0), (MA_PHI_GIAO, 1.0, 45000.0)])
	la("tổng gồm phí, thuế nằm trong giá", (_tong(so), all(t.included_in_print_rate for t in so.taxes)), (126000.0, True))
	la("kết quả cho quán", [r[k] for k in ("tong", "tien_hang", "phi_giao", "phi_tt", "so_cai")], [126000.0, 81000.0, 45000.0, "co_phi", 3])
	la("danh sách món chỉ có bánh", [d["ma"] for d in r["dong"]], [ma])
	_r, lai, hoi2 = _dat(kh, ma, 3, 1, 99000, phi_giao=99000)
	la("bấm gửi lại: đúng đơn cũ, không hỏi hãng", (lai.name, len(hoi2)), (so.name, 0))
	_chot(so)
	v = _ds(so)
	la("vận đơn chỉ có bánh, không thu hộ", ([m.ma_hang for m in frappe.get_all("Van Don Mon", filters={"parent": v[0].name}, fields=["ma_hang"])], flt(v[0].tien_thu_ho)), ([ma], 0.0))
	ngay_lam = str(add_days(today(), 2))
	dung("Kiểm bánh giữ chỗ dòng bánh", so.items[0].name in _dong_giu(so, ngay_lam))
	dung("Kiểm bánh không đếm dòng phí", MA_PHI_GIAO not in dat_banh.dem_giu_cho(ngay_lam))
	g = khong_nem("giao hàng", lambda: bs.giao_hang(so.name, kho))
	if not g:
		return
	_DA_TAO.extend([("Delivery Note", g["phieu_giao"]), ("Sales Invoice", g["hoa_don"])])
	la("kho chỉ trừ bánh", [(s.item_code, flt(s.actual_qty)) for s in frappe.get_all("Stock Ledger Entry", filters={"voucher_no": g["phieu_giao"], "is_cancelled": 0},
		fields=["item_code", "actual_qty"])], [(ma, -3.0)])
	si = frappe.get_doc("Sales Invoice", g["hoa_don"])
	la("hoá đơn có dòng phí riêng", [(d.item_code, flt(d.qty), flt(d.rate)) for d in si.items], [(ma, 3.0, 27000.0), (MA_PHI_GIAO, 1.0, 45000.0)])
	gl = frappe.get_all("GL Entry", filters={"voucher_no": si.name, "is_cancelled": 0}, fields=["account", "party", "debit", "credit"])
	la("Nợ phải thu đúng khách, đúng số", [(e.account, e.party, flt(e.debit)) for e in gl if flt(e.debit)], [(si.debit_to, kh.name, 126000.0)])
	thue = {d.account_head for d in si.taxes}
	co_thue = sum(flt(e.credit) for e in gl if e.account in thue)
	co_dt = [e for e in gl if flt(e.credit) and e.account not in thue]
	la("Có thuế đúng số", co_thue, flt(si.total_taxes_and_charges))
	la("Có doanh thu đúng phần còn lại", sum(flt(e.credit) for e in co_dt), 126000.0 - co_thue)
	la("doanh thu vào tài khoản thu nhập", {frappe.db.get_value("Account", e.account, "root_type") for e in co_dt}, {"Income"})
	la("gợi ý giá sỉ không lấy phí giao", [x.item_code for x in bs._lich_su_gia(kh.name)], [ma])
	_nem("giao rồi không đổi phí", lambda: sp.dat_phi(so.name, 0), "không đổi phí giao")
	_r, du, hoi = _dat(kh, ma, 112, 2, 45000, phi_giao=None)
	la("đủ mức: không dòng phí, không hỏi hãng", ([d.item_code for d in du.items], _r["phi_tt"], _tong(du), hoi), ([ma], "mien_phi", 3024000.0, []))


@ca("v1255 thật: hãng không báo được thì đơn vẫn nhận, Sales điền, đổi, bỏ phí; mã QR và tổng theo số mới; đơn đặt trước luật này giữ nguyên")
def _sales():
	cty, ma, kho, kh = _nen(0, "Khách sỉ kiểm 1255 B")
	r, so, _h = _dat(kh, ma, 3, 3, None, phi_giao=None)
	if not so:
		return
	la("nhận đơn, chưa rõ phí", (r["phi_tt"], r["tong"], (r.get("qr") or {}).get("so_tien")), ("chua_ro", 81000.0, 81000.0))
	sales, bep = _nguoi("Sales User"), _nguoi("Manufacturing User")
	_la_nguoi(bep, lambda: _nem("Bếp không điền phí", lambda: sp.dat_phi(so.name, 45000), "Sales"))
	for phi, tong in ((45000, 126000.0), (60000, 141000.0), (0, 81000.0), ("45.000", 126000.0)):
		_la_nguoi(sales, lambda: khong_nem("đổi phí %s" % phi, lambda: sp.dat_phi(so.name, phi)))
		so.reload()
		x = bs.xem_don(so.name)
		la("phí %s" % phi, (_tong(so), x["con_lai"], x["qr"]["so_tien"], len(so.items), x["phi_tt"]), (tong, tong, tong, 2 if tong > 81000 else 1, "co_phi" if tong > 81000 else "mien_phi"))
	with mock.patch.object(bs, "_khach_phien", lambda: (kh, "")):
		x, q = bs.trang_thai_don(so.vgb_si_ma), bs.qr_don(so.vgb_si_ma)
	la("trang quán đang mở: tổng, phí, mã QR theo số Sales vừa điền", (x["trang_thai"], x["tong"], x["con_lai"], x["phi_tt"], q["phi_giao"], q["qr"]["so_tien"]),
		("cho_tt", 126000.0, 126000.0, "co_phi", 45000.0, 126000.0))
	la("bánh không đổi", [(d.item_code, flt(d.qty), flt(d.rate)) for d in so.items][0], (ma, 3.0, 27000.0))
	la("không ghi sổ", frappe.db.count("GL Entry", {"voucher_no": so.name}), 0)
	_nem("số âm", lambda: sp.dat_phi(so.name, -1), "từ 0")
	# Phiếu thu nháp của ca, không đụng bản đồ tài khoản nhận tiền của site.
	_phieu_thu(cty, kh, so, 126000, "KT1255-THU")
	la("tiền về đủ gồm phí", bs.tom_tat(so.name)["con_lai"], 0.0)
	_nem("không hạ dưới số đã nhận", lambda: sp.dat_phi(so.name, 0), "đã chuyển")
	kq = khong_nem("tăng phí sau khi có tiền", lambda: sp.dat_phi(so.name, 50000)) or {}
	la("còn thiếu đúng phần tăng", (kq["don"]["trang_thai"], kq["don"]["con_lai"]), ("cho_tt", 5000.0))
	dung("nhắc gửi lại mã QR", "5.000" in kq["nhac"])
	cu = _lap(kh, ma, 2)
	la("đơn trước luật: không có tình trạng phí", bs.tom_tat(cu.name)["phi_tt"], "")
	_nem("đơn trước luật giữ nguyên", lambda: sp.dat_phi(cu.name, 45000), "giữ nguyên")


@ca("v1256 thật: hãng không báo được phí: Sales điền rồi xuất hoá đơn thì hoá đơn, sổ cái gồm phí, kho chỉ trừ bánh; chưa điền vẫn xuất được, chỉ nhắc")
def _chua_ro_roi_giao():
	cty, ma, kho, kh = _nen(1, "Khách sỉ kiểm 1256 D")
	for lan, phi, tong in ((4, 60000, 141000.0), (5, None, 81000.0)):
		r, so, _h = _dat(kh, ma, 3, lan, None, phi_giao=None)
		if not so:
			return
		la("chưa rõ phí", (r["phi_tt"], r["tong"]), ("chua_ro", 81000.0))
		_chot(so)
		if phi:
			khong_nem("Sales điền phí", lambda: sp.dat_phi(so.name, phi))
		g = khong_nem("giao hàng", lambda: bs.giao_hang(so.name, kho))
		if not g:
			return
		_DA_TAO.extend([("Delivery Note", g["phieu_giao"]), ("Sales Invoice", g["hoa_don"])])
		si = frappe.get_doc("Sales Invoice", g["hoa_don"])
		la("hoá đơn đúng tổng, một tờ", (_tong(si), len({d.parent for d in frappe.get_all("Sales Invoice Item", filters={"sales_order": so.name, "docstatus": 1}, fields=["parent"])})), (tong, 1))
		la("Nợ phải thu", sum(flt(e.debit) for e in frappe.get_all("GL Entry", filters={"voucher_no": si.name, "is_cancelled": 0, "account": si.debit_to}, fields=["debit"])), tong)
		la("kho chỉ trừ bánh", [(x.item_code, flt(x.actual_qty)) for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_no": g["phieu_giao"], "is_cancelled": 0},
			fields=["item_code", "actual_qty"])], [(ma, -3.0)])


@ca("v1261 thật: đơn trả trước đã thu đủ tiền bánh, Sales mới điền phí: mã QR chỉ còn phần phí, chưa thu đủ thì chưa giao; thu đủ thì một hoá đơn, cấn đúng hai phiếu thu, hết nợ")
def _tra_truoc_dien_phi_sau():
	cty, ma, kho, kh = _nen(0, "Khách sỉ kiểm 1261 F")
	r, so, _h = _dat(kh, ma, 3, 7, None, phi_giao=None)
	if not so:
		return
	_chot(so)
	p1 = _phieu_thu(cty, kh, so, 81000, "KT1261-BANH")
	khong_nem("ghi sổ phiếu thu tiền bánh", p1.submit)
	la("đủ tiền bánh, chưa rõ phí", [bs.tom_tat(so.name)[k] for k in ("trang_thai", "con_lai", "phi_tt")], ["cho_giao", 0.0, "chua_ro"])
	khong_nem("Sales điền phí", lambda: sp.dat_phi(so.name, 60000))
	x = bs.xem_don(so.name)
	la("chỉ còn thu phần phí", (x["trang_thai"], x["tong"], x["con_lai"], x["qr"]["so_tien"]), ("cho_tt", 141000.0, 60000.0, 60000.0))
	_nem("còn thiếu phí thì chưa giao", lambda: bs.giao_hang(so.name, kho), "còn phải thu")
	p2 = _phieu_thu(cty, kh, so, 60000, "KT1261-PHI")
	_nem("phiếu thu phí còn nháp thì chưa giao", lambda: bs.giao_hang(so.name, kho), "chờ kế toán")
	la("chưa có phiếu giao, hoá đơn nào", (frappe.db.count("Delivery Note Item", {"against_sales_order": so.name}), frappe.db.count("Sales Invoice Item", {"sales_order": so.name})), (0, 0))
	khong_nem("ghi sổ phiếu thu phí", p2.submit)
	g = khong_nem("giao hàng", lambda: bs.giao_hang(so.name, kho))
	if not g:
		return
	_DA_TAO.extend([("Delivery Note", g["phieu_giao"]), ("Sales Invoice", g["hoa_don"])])
	si = frappe.get_doc("Sales Invoice", g["hoa_don"])
	la("một hoá đơn gồm phí, hết nợ", (_tong(si), flt(si.total_advance), flt(si.outstanding_amount), len(set(frappe.get_all("Sales Invoice Item",
		filters={"sales_order": so.name, "docstatus": 1}, pluck="parent")))), (141000.0, 141000.0, 0.0, 1))
	la("cấn đúng hai phiếu của đơn", sorted((a.reference_name, flt(a.allocated_amount)) for a in si.advances), sorted([(p1.name, 81000.0), (p2.name, 60000.0)]))
	la("Nợ phải thu", sum(flt(e.debit) for e in frappe.get_all("GL Entry", filters={"voucher_no": si.name, "is_cancelled": 0, "account": si.debit_to}, fields=["debit"])), 141000.0)
	la("kho chỉ trừ bánh", [(e.item_code, flt(e.actual_qty)) for e in frappe.get_all("Stock Ledger Entry", filters={"voucher_no": g["phieu_giao"], "is_cancelled": 0},
		fields=["item_code", "actual_qty"])], [(ma, -3.0)])


@ca("v1261 thật: đơn có phí giao mà kho thiếu bánh: hoá đơn lập thẳng gồm phí, giữ kho đã chọn, chỉ bánh bị trừ và chờ trừ bù")
@lambda ham: _boc_rieng(ham, ("Vagabond Settings", "Stock Settings"))  # đổi ngày bật bán trừ kho: chạy trên Cài đặt riêng
@_sach
def _thieu_kho():
	with mock.patch.object(thieu, "_lap", lambda kh, ma, sl: _dat(kh, ma, sl, 6, 60000, phi_giao=60000)[1]):
		ct, kho_diem, kho, tk632, ma, kh, so = thieu._dung_don("Khách sỉ kiểm 1261 E", 1, 3)
	if not so:
		return
	ton_diem = thieu._ton(ma, kho_diem)
	with mock.patch.object(frappe, "enqueue", lambda *a, **k: None):
		thieu._nhap_ton(ct, ma, kho, 1)
		g = thieu._giao(so, kho)
	if not g:
		return
	_DA_TAO.append(("Sales Invoice", g["hoa_don"]))
	si = frappe.get_doc("Sales Invoice", g["hoa_don"])
	la("hoá đơn thẳng, đúng kho, gồm phí", (g["phieu_giao"], si.vgb_kho_xuat, _tong(si), [(d.item_code, flt(d.qty), flt(d.rate)) for d in si.items]),
		("", kho, 141000.0, [(ma, 3.0, 27000.0), (MA_PHI_GIAO, 1.0, 60000.0)]))
	la("Nợ phải thu gồm phí", thieu._so(thieu._gl("Sales Invoice", si.name), si.debit_to), 141000.0)
	la("chỉ bánh chờ hàng, không có dòng phí", ([d["ma"] for d in thieu.tb.tt_hoa_don(si.name)["dong"]], len(g["cho_hang"])), ([ma], 1))
	la("kho chỉ trừ bánh, kho điểm bán không đụng", ([(d.item_code, flt(d.actual_qty)) for b in thieu._bu(si.name) for d in frappe.get_all("Stock Ledger Entry",
		filters={"voucher_no": b.name, "is_cancelled": 0}, fields=["item_code", "actual_qty"])], thieu._ton(ma, kho_diem)), ([(ma, -1.0)], ton_diem))


@ca("v1255 thật: báo phí dùng toạ độ đã lưu trong sổ của quán; bản vá ghi sẵn 3.000.000, không đè số 0 người đã chọn")
def _cai_dat():
	from vagabond.patches import phi_giao_si_1255

	cty, ma, kho, kh = _nen(1, "Khách sỉ kiểm 1255 C")
	d = sv.nho_dia_chi(kh.name, GIAO)
	d.db_set({"lat": 10.8, "lng": 106.7})
	la("gõ khác dấu vẫn đúng dòng", sv.noi_bao_phi(kh.name, {"dia_chi": "12 duong thu, phuong mau"}), {"dia_chi": "12 duong thu, phuong mau", "lat": 10.8, "lng": 106.7})
	la("địa chỉ mới chưa có toạ độ", sv.noi_bao_phi(kh.name, {"dia_chi": "99 Đường Khác"})["lat"], 0.0)
	with singles_rieng("Vagabond Settings"):
		la("chưa lưu", (sp._doc_o(), sp.nguong()), (None, 3000000))
		phi_giao_si_1255.execute()
		la("bản vá ghi sẵn", (sp._doc_o(), sp.nguong()), ("3000000", 3000000))
		frappe.db.set_single_value("Vagabond Settings", sp.O_CAI_DAT, 0)
		phi_giao_si_1255.execute()
		la("số 0 giữ nguyên: mọi đơn miễn phí", sp.nguong(), 0)
