# -*- coding: utf-8 -*-
"""v1337 (anh Việt 01/01/2027: "hoá đơn về tự gợi ý nối, mà khớp thì nối luôn") chạy THẬT
qua insert() và submit() của ERPNext.

1. Tên hàng đã có người gắn mã ở tờ khác: máy điền mã rồi nối đúng dòng phiếu, KHÔNG ghi sổ.
   Chưa ai gắn, hoặc đang nhớ hai món, thì để trống cho người chọn.
2. Phiếu nhập cách hoá đơn quá 30 ngày: không tự nối, nhưng vẫn được tích sẵn.
3. Ghi sổ tờ chưa nối: app nhắc đúng phiếu, tờ vẫn ghi sổ được, sổ cái không đổi.
4. Phiếu đủ số lượng mà hoá đơn rẻ hơn không còn bị đếm là thiếu hoá đơn.

Nhà cung cấp, kho, mã hàng, hoá đơn, ghi nhớ tên hàng đều do ca tự dựng, không đọc hay sửa bản
ghi thật; lượt nối nhận danh sách hoá đơn của ca. Khung nen.py lùi hết sau mỗi ca.
"""

import frappe
from frappe.utils import add_days, flt, today

from vagabond import chon_phieu_nhap as cp, doi_chieu_mua as dc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_nhan_du_1053 import _hd, _mon, _ncc, _noi_vao, _pn
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


def _nho(mst, ten, ma):
	return _luu(frappe.get_doc(dict(doctype="MInvoice NCC Map", supplier_mst=mst, ten_ncc=ten, item_code=ma)))


def _bo_ma(hd, ten, mst):
	"""Đưa hoá đơn về đúng dạng vừa dựng từ hoá đơn điện tử mà chưa tra ra mã."""
	d = hd.items[0]
	frappe.db.set_value("Purchase Invoice Item", d.name, {"item_code": None, "item_name": ten, "ten_hang_ncc": ten}, update_modified=False)
	frappe.db.set_value("Purchase Invoice", hd.name, {"tax_id": mst, "custom_minvoice_id": "KT1337-" + frappe.generate_hash(length=8)},
		update_modified=False)
	frappe.clear_document_cache("Purchase Invoice", hd.name)


@ca("v1337 thật: tên hàng đã gắn mã ở tờ khác thì máy điền mã và nối đúng dòng phiếu, không ghi sổ; chưa gắn hoặc nhớ hai món thì để trống")
def _dien_ma():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1337A")
	ngay = add_days(today(), -2)
	ncc, a, b = _ncc(), _mon(), _mon()
	mst, ten = "0312345699", "Hàng giả 1337 " + frappe.generate_hash(length=6)
	p = _pn(ct, ncc, kho, [(a, 10, 1000)], ngay)
	hd = _hd(ncc, [(a, 10, 1000)], ngay)
	_bo_ma(hd, ten, mst)
	la("chưa ai gắn: không nối, vẫn trống mã", (cp.tu_noi([hd.name]), _noi_vao(hd),
		frappe.db.get_value("Purchase Invoice Item", {"parent": hd.name}, "item_code") or ""), ([], [""], ""))
	_nho(mst, ten, a)
	kq = khong_nem("nối sau khi đã học", lambda: cp.tu_noi([hd.name]))
	la("nối", kq, [{"hd": hd.name, "phieu": [p.name]}])
	hd = frappe.get_doc("Purchase Invoice", hd.name)
	la("đúng mã, đúng dòng phiếu, giữ tên hãng", [(d.item_code, flt(d.qty), flt(d.rate), d.pr_detail, d.ten_hang_ncc) for d in hd.items],
		[(a, 10.0, 1000.0, p.items[0].name, ten)])
	la("vẫn nháp, không dòng sổ cái", (hd.docstatus, len(nen.so_cai_cua(hd)), flt(hd.total)), (0, 0, 10000.0))

	ten2 = ten + " hai món"
	_pn(ct, ncc, kho, [(b, 7, 1000)], ngay)
	h2 = _hd(ncc, [(b, 7, 1000)], ngay)
	_bo_ma(h2, ten2, mst)
	_nho(mst, ten2, a)
	_nho(mst + "-001", ten2, b)
	la("đang nhớ hai món: để người chọn", (khong_nem("không ném", lambda: cp.tu_noi([h2.name])), _noi_vao(h2),
		frappe.db.get_value("Purchase Invoice Item", {"parent": h2.name}, "item_code") or ""), ([], [""], ""))


@ca("v1337 thật: phiếu nhập cách hoá đơn 31 ngày không tự nối mà vẫn được tích sẵn; cách 30 ngày thì nối")
def _xa():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1337X")
	ngay = add_days(today(), -4)
	ncc, a = _ncc(), _mon()
	p = _pn(ct, ncc, kho, [(a, 10, 1000)], add_days(ngay, -31))
	hd = _hd(ncc, [(a, 10, 1000)], ngay)
	la("31 ngày: không nối", (cp.tu_noi([hd.name]), _noi_vao(hd)), ([], [""]))
	hop, kq = cp.cham([d for d in hd.items], cp.phieu_con_hang(ncc)[ncc], ngay)
	la("vẫn tích sẵn", (kq["phieu"], kq["kieu"]), ([p.name], "khop"))
	ncc, a = _ncc(), _mon()
	p = _pn(ct, ncc, kho, [(a, 10, 1000)], add_days(ngay, -30))
	hd = _hd(ncc, [(a, 10, 1000)], ngay)
	la("30 ngày: nối", [x["phieu"] for x in cp.tu_noi([hd.name])], [[p.name]])


@ca("v1337 thật: ghi sổ tờ chưa nối thì app ghi vết tên phiếu khớp, không chặn, sổ cái cân; tờ đã nối thì không nhắc")
def _nhac():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1337N")
	ngay = add_days(today(), -2)
	ncc, a = _ncc(), _mon()
	p = _pn(ct, ncc, kho, [(a, 10, 1000)], ngay)
	hd = _hd(ncc, [(a, 10, 1000)], ngay)
	hd.flags.ignore_permissions = True
	khong_nem("ghi sổ không bị chặn", hd.submit)
	vet = frappe.get_all("Comment", filters={"reference_doctype": "Purchase Invoice", "reference_name": hd.name, "comment_type": "Info"}, pluck="content")
	la("một vết có tên phiếu", len([x for x in vet if p.name in x and "chưa nối phiếu nhập" in x]), 1)
	gl = nen.so_cai_cua(hd)
	la("đã ghi sổ, sổ cái cân, Có phải trả 10.000", (frappe.db.get_value("Purchase Invoice", hd.name, "docstatus"),
		round(sum(flt(x.debit) - flt(x.credit) for x in gl), 2), round(sum(flt(x.credit) for x in gl if x.account == hd.credit_to), 2)), (1, 0.0, 10000.0))
	ncc, a = _ncc(), _mon()
	_pn(ct, ncc, kho, [(a, 10, 1000)], ngay)
	_pn(ct, ncc, kho, [(a, 10, 1000)], add_days(ngay, -9))
	hd = _hd(ncc, [(a, 10, 1000)], ngay)
	la("nối trước", len(cp.tu_noi([hd.name])), 1)
	hd.reload()
	hd.flags.ignore_permissions = True
	khong_nem("ghi sổ tờ đã nối", hd.submit)
	vet = frappe.get_all("Comment", filters={"reference_doctype": "Purchase Invoice", "reference_name": hd.name, "comment_type": "Info"}, pluck="content")
	la("đã nối thì không nhắc", [x for x in vet if "chưa nối phiếu nhập" in x], [])


@ca("v1337 thật: đủ số lượng mà hoá đơn rẻ hơn thì phiếu hết chờ hoá đơn; mới một phần thì hiện đúng phần trăm theo lượng")
def _dem_luong():
	ct = cong_ty()
	kho, _tk = _kho_rieng(ct, "1337L")
	ngay = add_days(today(), -2)
	ncc, a = _ncc(), _mon()
	p = _pn(ct, ncc, kho, [(a, 10, 1000)], ngay)

	def noi(so, gia):
		hd = _hd(ncc, [(a, so, gia)], ngay)
		la("nối %s" % so, dc._noi(hd, [p.name]), [])
		hd.save(ignore_permissions=True)
		hd.reload()
		return hd

	def ghi(hd):
		hd.flags.ignore_permissions = True
		khong_nem("ghi sổ %s" % hd.name, hd.submit)

	# Cài đặt mua hàng riêng của ca, trống: không giữ nguyên đơn giá, như khi Kế toán cho qua giá khác.
	with nen.singles_rieng("Buying Settings"):
		ghi(noi(4, 900))
		con = cp.phieu_con_hang(ncc).get(ncc) or []
		la("còn 6 trên 10", [(x["name"], cp.phan_da_hoa_don(x["dong"])) for x in con], [(p.name, 40.0)])
		# Màn chỉ gợi ý phiếu cho tờ còn nháp.
		h2 = _hd(ncc, [(a, 6, 900)], ngay)
		la("màn đối chiếu hiện cùng số", [x["da_hoa_don"] for x in dc.xem(h2.name)["goi_y"] if x["name"] == p.name], [40.0])
		la("nối nốt", dc._noi(h2, [p.name]), [])
		h2.save(ignore_permissions=True)
		h2.reload()
		ghi(h2)
		dung("ERPNext tính theo tiền nên vẫn dưới 100", flt(frappe.db.get_value("Purchase Receipt", p.name, "per_billed")) < 99.99)
		la("hết chờ hoá đơn", cp.phieu_con_hang(ncc), {})
