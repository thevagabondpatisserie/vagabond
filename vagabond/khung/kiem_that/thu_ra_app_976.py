"""v976 Rà hồ sơ chờ giám đốc duyệt, trên ERPNext thật.

Cổng kế toán H10.5: `ra_app.duyet` không lập bút toán riêng, chỉ gọi cửa duyệt
giám đốc sẵn có. Ca này chứng minh trên ERPNext thật:
  - hồ sơ sạch, tiền đã ra: xếp Nên duyệt; bấm duyệt cả nhóm thì ghi sổ Nợ 331
    đúng hoá đơn, Có đúng tài khoản ngân hàng, đủ tiền (chính sách v727);
  - hồ sơ người nhận chưa khai tài khoản: Chưa nên duyệt, không duyệt, không có
    bút toán;
  - hồ sơ đổi tài khoản nhận sau khi rà: không duyệt theo bản cũ;
  - các phép đọc phiếu nhập, giá mua chạy đúng cột thật.

Cách ly: chỉ gọi duyệt với hồ sơ, nhà cung cấp, ngân hàng, sao kê GIẢ của ca
(cách dựng của ca v727). Thư báo nhà cung cấp bị chặn trong ca.
"""
import frappe
from frappe.utils import add_days, flt, today
from unittest.mock import patch

from vagabond import ho_so_tt as hs
from vagabond import ra_app as ra
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la, _DA_TAO
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu, _phieu
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _cho_giam_doc, _dem_that
from vagabond.ngan_hang import chuan_hoa_hoac_bao

DT = "Vagabond Ho So TT"


def _khai_tk(h, so):
	"""Khai tài khoản nhận GIẢ cho nhà cung cấp của ca, từ 60 ngày trước."""
	nh = chuan_hoa_hoac_bao("MB")
	b = _luu(frappe.get_doc({"doctype": "Bank Account", "account_name": "Nhận 976 " + frappe.generate_hash(length=8),
		"bank": nh, "party_type": "Supplier", "party": h.nha_cung_cap, "bank_account_no": so}))
	frappe.db.set_value("Bank Account", b.name, "modified", add_days(today(), -60), update_modified=False)
	frappe.db.set_value(DT, h.name, {"stk_nhan": so, "ngan_hang_nhan": nh, "ten_nhan": "NCC GIA 976"}, update_modified=False)


def _hang(*cua_ca):
	"""Chạy đúng `ra.ds()` nhưng chỉ cho nó đọc hồ sơ của ca, không rà hồ sơ thật đang chờ."""
	goc, thay = frappe.get_all, []

	def chi_cua_ca(dt, *a, **k):
		if dt == DT and k.get("filters") == {"trang_thai": hs.TT_CHO_GD}:
			thay.append(1)
			k["filters"] = dict(k["filters"], name=["in", [h.name for h in cua_ca]])
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", chi_cua_ca):
		rows = ra.ds()["rows"]
	la("đã giới hạn nguồn đọc", thay, [1])
	la("chỉ hồ sơ của ca", sorted(r["ma"] for r in rows), sorted(h.name for h in cua_ca))
	return {r["ma"]: r for r in rows}


def _duyet(ds, ca_nhom=1):
	# Màn duyệt khoá từng hồ sơ một giao dịch; trong ca thì commit, rollback phải nằm yên trong điểm lưu.
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}), \
			patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		return {r["ma"]: r for r in ra.duyet(frappe.as_json(ds), ca_nhom)["ket_qua"]}


def _bo(h):
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	return bo


@ca("v976 rà hồ sơ: duyệt cả nhóm ghi sổ đúng hồ sơ Nên duyệt (Nợ 331 đúng hoá đơn, Có đúng ngân hàng, đủ tiền); hồ sơ chưa khai tài khoản nhận không duyệt, không bút toán")
def _ca_nhom():
	tien = 3260000
	truoc = _dem_that()
	hd, h, g = _cho_giam_doc(tien)
	_khai_tk(h, "0009760001")
	hd2, h2, g2 = _cho_giam_doc(1540000)
	r = _hang(h, h2)
	la("hồ sơ sạch, lý do %s" % r[h.name]["ly"], r[h.name]["muc"], ra.DAT)
	la("thấy tiền đã ra", r[h.name]["tien_ra"], ra.TIEN_ROI)
	la("hồ sơ chưa khai tài khoản nhận", r[h2.name]["muc"], ra.CHAN)
	la("màn từng hồ sơ nói đúng kết quả của màn Rà", [ra.mot(x.name)["row"] for x in (h, h2)], [r[h.name], r[h2.name]])
	kq = _duyet([{"ma": h.name, "dau": r[h.name]["dau"]}, {"ma": h2.name, "dau": r[h2.name]["dau"]}])
	bo, bo2 = _bo(h), _bo(h2)
	la("kết quả %s" % kq, (kq[h.name]["ok"], kq[h2.name]["ok"]), (1, 0))
	la("hồ sơ Chưa nên duyệt giữ nguyên", frappe.db.get_value(DT, h2.name, "trang_thai"), hs.TT_CHO_GD)
	la("không có bút toán", bo2, [])
	la("duyệt rồi thì màn hồ sơ thôi hiện kết quả rà", ra.mot(h.name), {"row": None})
	la("ghi nhận theo v727", (kq[h.name]["da_tra"], frappe.db.get_value(DT, h.name, "trang_thai")), (1, hs.TT_DA_TRA))
	la("một bút toán", len(bo), 1)
	gl = frappe.get_all("GL Entry", filters={"voucher_type": bo[0]["doctype"], "voucher_no": bo[0]["name"], "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"])
	la("Nợ phải trả của đúng nhà cung cấp", [(x.account, flt(x.debit), x.party) for x in gl if flt(x.debit) > 0], [(hd.credit_to, flt(tien), hd.supplier)])
	la("Có đúng tài khoản ngân hàng của dòng sao kê", [(x.account, flt(x.credit)) for x in gl if flt(x.credit) > 0],
		[(frappe.db.get_value("Bank Account", g.bank_account, "account"), flt(tien))])
	la("hoá đơn hết nợ", flt(frappe.db.get_value("Purchase Invoice", hd.name, "outstanding_amount")), 0.0)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v976 rà hồ sơ: đổi tài khoản nhận sau khi rà thì không duyệt theo bản cũ")
def _doi_sau_ra():
	hd, h, g = _cho_giam_doc(2170000)
	_khai_tk(h, "0009760002")
	r = _hang(h)[h.name]
	la("lúc rà", r["muc"], ra.DAT)
	_khai_tk(h, "0009760003")
	kq = _duyet([{"ma": h.name, "dau": r["dau"]}])[h.name]
	la("không duyệt", kq["ok"], 0)
	dung("nói vừa thay đổi: %s" % kq["cau"], "vừa thay đổi" in kq["cau"])
	la("hồ sơ giữ nguyên", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_CHO_GD)
	la("không bút toán", _bo(h), [])


@ca("v976 rà hồ sơ: đọc phiếu nhập và giá lần mua trước bằng cột thật")
def _doc_that():
	p = khong_nem("phiếu nhập 40 x 100.000", lambda: nen.phieu_nhap_ao(40, 100000))
	if not p:
		return
	d = p.items[0]
	hds = []
	for sl, gia in ((10, 50000), (30, 110000)):
		pi = _phieu([("Món thử v976", sl, gia)], d.item_code, p.supplier)
		pi.items[0].update({"uom": d.uom, "conversion_factor": d.conversion_factor, "warehouse": d.warehouse,
			"purchase_receipt": p.name, "pr_detail": d.name})
		if not khong_nem("lưu hoá đơn", lambda: _luu(pi)):
			return
		khong_nem("ghi sổ hoá đơn", lambda: pi.submit())
		hds.append(pi.name)
	n = {x["hoa_don"]: x for x in ra.lc._nhap_cua(hds)}
	la("số lượng phiếu nhập", flt(n[hds[0]]["sl_nhap"]), flt(d.stock_qty))
	la("cộng hai hoá đơn bằng phiếu nhập", flt(n[hds[0]]["sl_moi_hd"]), flt(d.stock_qty))
	la("tiền hoá đơn hai", flt(n[hds[1]]["tien_hd"]), 3300000.0)
	ly, nhac = ra.lc.kiem_nhap(list(n.values()), dict(ra.lc.MAC_DINH))
	la("chỉ hoá đơn giá cao bị nêu", ([hds[1] in c for _m, c in ly], [hds[0] in c for c in nhac]), ([True], [True]))
	# Cả hai hoá đơn nằm chung một hồ sơ: tờ trước vẫn là mốc so giá của tờ sau.
	gia = [g for g in ra._gia_cua(hds) if g["sl"] == flt(30 * (d.conversion_factor or 1))]
	la("một món so được giá", len(gia), 1)
	la("gấp 2,2 lần lần mua trước", round(gia[0]["gia"] / gia[0]["gia_truoc"], 4), 2.2)


@ca("v1322 rà hồ sơ: lệch giá đã duyệt đọc từ hoá đơn mua thật, nói rõ ngày duyệt, vẫn Cần xem")
def _lech_gia_da_duyet():
	from vagabond.doi_chieu_mua import _ghi_chu_lech_gia
	p = khong_nem("phiếu nhập 10 x 60.000", lambda: nen.phieu_nhap_ao(10, 60000))
	if not p:
		return
	d = p.items[0]
	pi = _phieu([("Món thử v1322", 10, 66000)], d.item_code, p.supplier)
	pi.items[0].update({"uom": d.uom, "conversion_factor": d.conversion_factor, "warehouse": d.warehouse,
		"purchase_receipt": p.name, "pr_detail": d.name})
	pi.remarks = "Hoá đơn thử v1322"
	if not khong_nem("lưu hoá đơn", lambda: _luu(pi)):
		return
	cd = dict(ra.lc.MAC_DINH)
	ly, _n = ra.lc.kiem_nhap(ra.lc._nhap_cua([pi.name]), cd)
	la("chưa duyệt", [(m, c.startswith("Cao hơn")) for m, c in ly], [(ra.XEM, True)])
	_ghi_chu_lech_gia(pi, pi.items[0], {"rate": d.rate})
	khong_nem("lưu ghi chú", lambda: pi.save(ignore_permissions=True))
	khong_nem("ghi sổ", lambda: pi.submit())
	n = ra.lc._nhap_cua([pi.name])
	la("ngày duyệt", (n[0]["duyet"] or {}).get("ngay"), today())
	ly, _n = ra.lc.kiem_nhap(n, cd)
	la("đã duyệt vẫn Cần xem", [(m, "uyệt lệch giá ngày " in c and "Cao hơn phiếu nhập" in c) for m, c in ly], [(ra.XEM, True)])


@ca("v1025 rà hồ sơ: phiếu nhập ghi 0 đ thì so với giá lần mua trước bằng cột thật, không báo cao hơn phiếu nhập")
def _nhap_0d():
	p = khong_nem("phiếu nhập trước 10 x 70.000", lambda: nen.phieu_nhap_ao(10, 70000))
	if not p:
		return

	def hoa_don(pn, sl, gia):
		d = pn.items[0]
		pi = _phieu([("Món thử v1025", sl, gia)], d.item_code, pn.supplier)
		pi.items[0].update({"uom": d.uom, "conversion_factor": d.conversion_factor, "warehouse": d.warehouse,
			"purchase_receipt": pn.name, "pr_detail": d.name})
		_luu(pi)
		return pi

	truoc = khong_nem("hoá đơn trước", lambda: hoa_don(p, 10, 70000))
	if not truoc:
		return
	khong_nem("ghi sổ hoá đơn trước", lambda: truoc.submit())
	p0 = khong_nem("phiếu nhập chưa có giá", lambda: _phieu_nhap_0d(p.items[0].item_code, p.supplier))
	if not p0:
		return
	la("phiếu nhập mang giá 0", flt(p0.items[0].net_amount), 0.0)
	nay = khong_nem("hoá đơn nay", lambda: hoa_don(p0, 3, 70000))
	if not nay:
		return
	cd = dict(ra.lc.MAC_DINH)
	n = ra.lc._nhap_cua([nay.name])
	la("một dòng, chưa có giá", [ra.lc.nhap_chua_gia(x) for x in n], [True])
	la("cùng mã dòng với phép so giá", [g["dong"] for g in ra._gia_cua([nay.name])], [n[0]["dong"]])
	la("mốc là hoá đơn trước", (flt(n[0]["gia_truoc"] * flt(p.items[0].conversion_factor or 1)), str(n[0]["ngay_truoc"]), n[0]["ncc_khac_truoc"]), (70000.0, str(truoc.posting_date), 0))
	ly, nhac = ra.lc.kiem_nhap(n, cd)
	la("không báo Cần xem", ly, [])
	dung("nói bằng giá: %s" % nhac, len(nhac) == 1 and "bằng giá lần mua" in nhac[0])
	frappe.db.set_value("Purchase Receipt Item", p0.items[0].name, "is_free_item", 1, update_modified=False)
	ly, nhac = ra.lc.kiem_nhap(ra.lc._nhap_cua([nay.name]), cd)
	la("hàng hứa tặng mà hoá đơn tính tiền", [m for m, _c in ly], [ra.XEM])


@ca("v1133 hoá đơn đồ ăn, sửa chữa, dịch vụ ghi thẳng chi phí không bị nhắc phiếu nhập; hàng treo ở tài khoản chờ phiếu nhập thì vẫn nhắc")
def _khong_can_nhap():
	pi = _phieu([("Đồ ăn thử v1133", 10, 50000)])
	if not khong_nem("lưu hoá đơn", lambda: _luu(pi)):
		return
	cty = nen.cong_ty()

	def voi(loc):
		tk = frappe.db.get_value("Account", dict(loc, company=cty, is_group=0), "name")
		dung("có tài khoản %s" % loc, tk)
		frappe.db.set_value("Purchase Invoice Item", pi.items[0].name, "expense_account", tk, update_modified=False)
		return ra.lc.kiem_nhap(ra.lc._nhap_cua([pi.name]), dict(ra.lc.MAC_DINH))
	la("ghi thẳng chi phí", voi({"root_type": "Expense", "account_type": ["!=", ra.lc.LOAI_TK_CHO_NHAP]}), ([], []))
	ly, nhac = voi({"account_type": ra.lc.LOAI_TK_CHO_NHAP})
	la("hàng nhập kho chưa nối phiếu", (ly, len(nhac)), ([], 1))
	dung("nói đúng tờ: %s" % nhac, pi.name in nhac[0])


def _phieu_nhap_0d(mon, ncc):
	"""Phiếu nhập kho giá 0 như lúc đơn mua lập khi chưa biết giá."""
	cty = nen.cong_ty()
	doc = frappe.get_doc({"doctype": "Purchase Receipt", "company": cty, "supplier": ncc, "posting_date": today(),
		"items": [{"item_code": mon, "qty": 3, "rate": 0, "price_list_rate": 0, "warehouse": nen.mot_kho(cty), "allow_zero_valuation_rate": 1}]})
	doc.flags.ignore_pricing_rule = True
	doc.insert()
	_DA_TAO.append((doc.doctype, doc.name))
	doc.submit()
	return doc
