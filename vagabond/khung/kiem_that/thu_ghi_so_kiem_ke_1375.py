"""v1375 trên ERPNext THẬT: phiếu kiểm kê ghi sổ muộn vào sổ đúng mốc đếm; âm kho thì kể đủ món và ghi được các món còn lại;
phiếu trên 100 dòng vào sổ thật rồi mới báo Đã ghi sổ; bản vá trả phiếu báo nhầm về Chờ duyệt.

Kho, món, phiếu đều do ca tạo.
"""
import unittest.mock as um

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import kiem_ke
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.tat_lo_545 import _tk_lech, _ton
from vagabond.khung.kiem_that.thu_dem_hang_ngay_628 import _chay_hang_doi_dang_lai
from vagabond.khung.kiem_that.thu_kho_dich_512 import _mon

# Trong hai ngày còn hiệu lực khoá kiểm kê, để ca chứng minh phiếu chờ duyệt không khoá hàng về sau mốc.
NGAY = lambda: add_days(nowdate(), -2)  # noqa: E731


def _se(cty, kho, ma, so, ngay, gio, gia=400):
	"""so > 0 nhập, so < 0 xuất, đúng ngày giờ cho trước."""
	tk, cc = _tk_lech(cty)
	se = frappe.new_doc("Stock Entry")
	se.company, se.set_posting_time, se.posting_date, se.posting_time = cty, 1, ngay, gio
	se.purpose = se.stock_entry_type = "Material Receipt" if so > 0 else "Material Issue"
	d = {"item_code": ma, "qty": abs(so), "expense_account": tk, "cost_center": cc}
	d.update({"t_warehouse": kho, "basic_rate": gia} if so > 0 else {"s_warehouse": kho})
	se.append("items", d)
	se.flags.ignore_permissions = True
	se.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Stock Entry", se.name))
	se.submit()
	return se


def _moi_so(cty, kho, ngay):
	"""Site trắng chưa có dòng sổ kho nào thì ERPNext coi phiếu kiểm kê là tồn đầu kỳ và đòi tài khoản khác."""
	_se(cty, kho, _mon("NVLT-KT1375M"), 1, ngay, "00:10:00")


def _nhap(cty, kho, ngay, ma, so):
	"""Phiếu điều chỉnh còn nháp, như khi việc nộp chạy nền hỏng."""
	tk, cc = _tk_lech(cty)
	sr = frappe.get_doc({"doctype": "Stock Reconciliation", "company": cty, "purpose": "Stock Reconciliation", "set_posting_time": 1,
		"posting_date": ngay, "posting_time": "12:00:00", "expense_account": tk, "cost_center": cc,
		"items": [{"item_code": ma, "warehouse": kho, "qty": so, "valuation_rate": 400}]})
	sr.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Stock Reconciliation", sr.name))
	return sr.name


def _kk(kho, ngay, dong):
	doc = frappe.get_doc({"doctype": "Phieu Kiem Ke", "kho": kho, "ngay_kiem": ngay, "pham_vi": "Tất cả", "trang_thai": "Đang kiểm",
		"items": [{"item_code": m, "item_name": m, "dvt": "Gram", "so_luong": s, "da_dem": 1, "vgb_ly_do_lech": "lech_don_vi"} for m, s in dong]})
	doc.insert()
	nen._DA_TAO.append(("Phieu Kiem Ke", doc.name))
	doc.trang_thai = "Chờ duyệt"
	doc.save()
	doc.reload()
	return doc


def _vao(cty, dong, **k):
	tk, cc = _tk_lech(cty)
	# 12:00 là giờ màn cũ gửi lên (giờ bấm nút), phải bị bỏ qua.
	return dict({"purpose": "Stock Reconciliation", "posting_time": "12:00:00", "expense_account": tk, "cost_center": cc,
		"items": [{"item_code": m, "valuation_rate": 400} for m, _s in dong]}, **k)


def _gl(sr):
	return {r.account: round(flt(r.n) - flt(r.c), 2) for r in frappe.db.sql("""select account, sum(debit) n, sum(credit) c
		from `tabGL Entry` where voucher_no=%s and is_cancelled=0 group by account""", sr, as_dict=True)}


@ca("v1375 thật: đếm hôm sau cho ngày trước, có phiếu xuất 23:30 đã nằm trong số đếm: vào sổ cuối ngày, không âm, Nợ Có đúng số lệch")
def _cuoi_ngay():
	cty, ngay = cong_ty(), NGAY()
	kho, tk_kho = _kho_rieng(cty, "KK1375A")
	ma = _mon("NVLT-KT1375A")
	_se(cty, kho, ma, 100, ngay, "08:00:00")
	_se(cty, kho, ma, -60, ngay, "23:30:00")
	_se(cty, kho, ma, -30, add_days(ngay, 1), "09:00:00")
	doc = _kk(kho, ngay, [(ma, 42)])
	kq = khong_nem("ghi sổ được", lambda: kiem_ke.ghi_so(doc.name, _vao(cty, [(ma, 42)])))
	if not kq:
		return
	nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	_chay_hang_doi_dang_lai(kq["name"])
	sr = frappe.get_doc("Stock Reconciliation", kq["name"])
	la("mốc cuối ngày kiểm", (str(sr.posting_date), str(sr.posting_time)[:8]), (str(ngay), "23:59:59"))
	la("tồn máy tại mốc là 40", flt(sr.items[0].current_qty), 40.0)
	la("tồn nay = 42 đếm trừ 30 xuất hôm sau", _ton(ma, kho), 12.0)
	tk, _cc = _tk_lech(cty)
	gl = _gl(sr.name)
	la("Nợ đúng tài khoản kho, Có đúng tài khoản chênh lệch, 2 x 400", gl, {tk_kho: 800.0, tk: -800.0})


@ca("v1375 thật: âm kho thì kể đủ hai món, không sót phiếu dở; lập phiếu hàng về rồi thì ghi được; hoặc ghi món còn lại trước")
def _am_kho():
	cty, ngay = cong_ty(), NGAY()
	kho = _kho_rieng(cty, "KK1375B")[0]
	a, b, c = (_mon("NVLT-KT1375B%d" % i) for i in range(3))
	sau = add_days(ngay, 1)
	for m in (a, b, c):
		_se(cty, kho, m, 20, ngay, "08:00:00")
	for m in (a, b):
		_se(cty, kho, m, -4, sau, "09:00:00")
	dong = [(a, 0), (b, 1), (c, 15)]
	doc = _kk(kho, ngay, dong)
	loi = None
	try:
		kiem_ke.ghi_so(doc.name, _vao(cty, dong))
	except frappe.ValidationError as e:
		loi = e
	la("giữ nguyên lớp lỗi lõi", type(loi).__name__, "NegativeStockError")
	dung("kể cả hai món", a in str(loi) and b in str(loi) and c not in str(loi))
	dung("không sót phiếu điều chỉnh", not frappe.db.exists("Stock Reconciliation Item", {"item_code": ["in", [a, b, c]]}))
	la("phiếu vẫn chờ duyệt", frappe.db.get_value("Phieu Kiem Ke", doc.name, "trang_thai"), "Chờ duyệt")
	# Hàng của món a về sau mốc đếm: phiếu đang chờ duyệt không được khoá phiếu nhập này.
	dung("lập được phiếu hàng về", khong_nem("nhập bù", lambda: _se(cty, kho, a, 10, sau, "07:00:00")))
	kq = khong_nem("ghi các món còn lại", lambda: kiem_ke.ghi_so(doc.name, _vao(cty, dong, bo_mon_am=1)))
	if not kq:
		return
	nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	_chay_hang_doi_dang_lai(kq["name"])
	la("phiếu điều chỉnh có a và c, không có b", sorted(r.item_code for r in frappe.get_doc("Stock Reconciliation", kq["name"]).items), sorted([a, c]))
	la("tồn a, b, c", (_ton(a, kho), _ton(b, kho), _ton(c, kho)), (6.0, 16.0, 15.0))
	doc.reload()
	rb = [r for r in doc.items if r.item_code == b][0]
	la("b về chưa đếm, còn số đếm", (doc.trang_thai, rb.da_dem, (rb.ghi_chu or "")[:5]), ("Đã ghi sổ", 0, "Đếm 1"))
	tk, _cc = _tk_lech(cty)
	la("Nợ tài khoản chênh lệch: thiếu a 20, c 5, giá 400", _gl(kq["name"]).get(tk), 10000.0)


@ca("v1375 thật: phiếu 101 món báo Đã ghi sổ thì phiếu điều chỉnh đã nộp, tồn đổi thật")
def _tren_100():
	cty, ngay = cong_ty(), NGAY()
	kho = _kho_rieng(cty, "KK1375C")[0]
	_moi_so(cty, kho, ngay)
	dong = [(_mon("NVLT-KT1375C%03d" % i), 1) for i in range(101)]
	doc = _kk(kho, ngay, dong)
	kq = khong_nem("ghi sổ", lambda: kiem_ke.ghi_so(doc.name, _vao(cty, dong)))
	if not kq:
		return
	nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	la("đã nộp", frappe.db.get_value("Stock Reconciliation", kq["name"], "docstatus"), 1)
	la("đủ 101 dòng sổ kho", frappe.db.count("Stock Ledger Entry", {"voucher_no": kq["name"], "is_cancelled": 0}), 101)
	la("tồn món cuối", _ton(dong[-1][0], kho), 1.0)


@ca("v1375 thật: bản vá trả phiếu đếm có phiếu điều chỉnh còn nháp về Chờ duyệt, phiếu đã nộp giữ nguyên, ghi sổ lại được")
def _ban_va():
	from vagabond.patches import v1375_phieu_dem_chua_vao_so as bv

	cty, ngay = cong_ty(), NGAY()
	kho = _kho_rieng(cty, "KK1375D")[0]
	_moi_so(cty, kho, ngay)
	a, b = _mon("NVLT-KT1375D1"), _mon("NVLT-KT1375D2")
	tot = _kk(kho, ngay, [(b, 7)])
	kq = kiem_ke.ghi_so(tot.name, _vao(cty, [(b, 7)]))
	nen._DA_TAO.append(("Stock Reconciliation", kq["name"]))
	hong, ngoai = _kk(kho, ngay, [(a, 9)]), _kk(kho, ngay, [(a, 3)])
	nhap, nhap_ngoai = _nhap(cty, kho, ngay, a, 9), _nhap(cty, kho, ngay, a, 3)
	frappe.db.set_value("Phieu Kiem Ke", hong.name, {"trang_thai": "Đã ghi sổ", "stock_reconciliation": nhap})
	frappe.db.set_value("Phieu Kiem Ke", ngoai.name, {"trang_thai": "Đã ghi sổ", "stock_reconciliation": nhap_ngoai})
	pkk = lambda d: frappe.db.get_value("Phieu Kiem Ke", d.name, ["trang_thai", "stock_reconciliation"])
	huy = lambda n: frappe.db.get_value("Stock Reconciliation", n, ["docstatus", "vgb_huy"])
	# Thiếu ô huỷ mềm thì không khoá được phiếu nháp cũ: bản vá phải đứng yên, không gỡ liên kết.
	co = frappe.db.has_column
	with um.patch.object(frappe.db, "has_column", lambda dt, o: False if (dt, o) == ("Stock Reconciliation", "vgb_huy") else co(dt, o)):
		bv.execute([hong.name, tot.name])
	la("thiếu ô huỷ: giữ nguyên liên kết", pkk(hong), ("Đã ghi sổ", nhap))
	for lan in (1, 2):
		bv.execute([hong.name, tot.name])
		la("lượt %d: phiếu hỏng" % lan, pkk(hong), ("Chờ duyệt", None))
		la("lượt %d: phiếu tốt" % lan, pkk(tot), ("Đã ghi sổ", kq["name"]))
		la("lượt %d: phiếu nháp cũ bị đánh dấu bỏ" % lan, huy(nhap), (0, 1))
		la("lượt %d: phiếu ngoài phạm vi và nháp của nó giữ nguyên" % lan, (pkk(ngoai), huy(nhap_ngoai)), (("Đã ghi sổ", nhap_ngoai), (0, 0)))
	moi = khong_nem("ghi sổ lại", lambda: kiem_ke.ghi_so(hong.name, _vao(cty, [(a, 9)])))
	if not moi:
		return
	nen._DA_TAO.append(("Stock Reconciliation", moi["name"]))
	la("tồn đúng số đếm, một lần", _ton(a, kho), 9.0)
	gl = _gl(moi["name"])
	loi = ""
	try:
		frappe.get_doc("Stock Reconciliation", nhap).submit()
	except frappe.ValidationError as e:
		loi = str(e)
	dung("nộp nháp cũ bị chặn vì đã huỷ", "đã huỷ nên không ghi sổ được" in loi)
	la("nháp cũ không sinh dòng sổ nào", (frappe.db.count("Stock Ledger Entry", {"voucher_no": nhap}), frappe.db.count("GL Entry", {"voucher_no": nhap})), (0, 0))
	la("tồn và sổ cái không đổi", (_ton(a, kho), _gl(moi["name"])), (9.0, gl))
