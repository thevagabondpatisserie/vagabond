# -*- coding: utf-8 -*-
"""Bench v1338: Tin Zalo nhà cung cấp chạy THẬT trên Frappe và MariaDB: ba bảng mới, quyền, đơn mua, hoá đơn, uỷ nhiệm chi, báo giá nháp.
Người dùng, nhà cung cấp, đơn, hoá đơn, phiếu chi, tin đều do ca tạo; Cài đặt ở bản riêng; Pancake và AI là giả, không gọi ra ngoài."""

import json
import time
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import zalo_gd_thuan as G, zalo_tm as Z, zalo_tm_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cong_ncc_1060 import _don, _ncc
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _ho_so_ncc, _hoa_don_mua, _tk_ngan_hang, _unc_gia
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu
from vagabond.khung.kiem_that.thu_zalo_gd_1192 import _nguoi, _thu


def _tep(ten, pe):
	return _luu(frappe.get_doc({"doctype": "File", "file_name": "UNC-%s-%s.txt" % (ten, frappe.generate_hash(length=6)), "content": "UNC thu %s %s" % (ten, pe), "is_private": 1,
		"attached_to_doctype": "Payment Entry", "attached_to_name": pe}))


def _tra(hd, tien):
	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

	pe = get_payment_entry("Purchase Invoice", hd.name, party_amount=tien, bank_account=frappe.db.get_value("Bank Account", _tk_ngan_hang(hd.company), "account"))
	pe.reference_no, pe.reference_date = "KT1338-" + frappe.generate_hash(length=6), nowdate()
	# Phiếu chi qua ngân hàng phải đính uỷ nhiệm chi trước thì mới ghi sổ được.
	_luu(pe)
	f = _tep("A", pe.name)
	pe.submit()
	return pe, f


@ca("1338 Tin Zalo nhà cung cấp: khai, đọc, đơn mua, hoá đơn, uỷ nhiệm chi, báo giá nháp, gửi chứng từ trên bảng thật; nhà này không thấy của nhà kia; không ghi sổ")
def _():
	bay = int(time.time())
	trang, bi_mat = "pzl_6%d" % bay, "gia rieng gia %s" % nen.chu_thu()
	giay = lambda g: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))  # noqa: E731
	chu, qt = _nguoi("Thu Mua Giả", "Purchase Manager", "Purchase User"), _nguoi("Quản Trị Giả", "System Manager")
	a, b = _ncc("Bơ Zalo")[0], _ncc("Bột Zalo")[0]
	po_a, po_b = _don(a, hen=3), _don(b, hen=3)
	mon = po_a.items[0].item_code
	h1, h2, h3 = _hoa_don_mua(1000000, a), _hoa_don_mua(2000000, a), _hoa_don_mua(5000000, b)
	pe, f1 = _tra(h1, 1000000)
	frappe.db.set_value("Payment Entry", pe.name, "vgb_chi_unc", json.dumps([f1.file_url]))
	# Hồ sơ trả chung cho hai nhà: tệp của nó không được đưa cho nhà nào xem.
	hs = _ho_so_ncc([h2])
	f2 = _unc_gia(hs)
	frappe.db.set_value("Vagabond Ho So TT", hs.name, "trang_thai", "Da thanh toan", update_modified=False)
	la("hồ sơ một nhà thì có tệp", Z._tep_unc(a, {h2.name: []})[h2.name], [f2.file_url])
	d = frappe.copy_doc(hs.dong[0])
	d.update({"parent": hs.name, "parenttype": hs.doctype, "parentfield": "dong", "hoa_don": h3.name, "idx": 2, "docstatus": 0, "name": frappe.generate_hash(length=10)})
	d.db_insert()

	tu = {"id": "pzl_g_%d1" % bay, "name": "Nhóm Bơ Giả", "is_group": True}
	hoi = {"id": tu["id"], "type": "INBOX", "updated_at": giay(bay), "customers": [], "from": tu}
	tin = [{"id": "t%d" % bay, "type": "INBOX", "original_message": "%s don %s" % (bi_mat, po_a.name), "from": {"id": "pzl_u_%d2" % bay, "name": "Người Giả"}, "inserted_at": giay(bay - 200)}]
	gui, chat = [], G.ten_dong(chu, hoi["id"])

	def goi(pt, duong, tok, params=None, than=None, phien="v1", tep=None):
		la("mã truy cập mở đúng", tok, "ma-gia-1338")
		if pt == "POST":
			gui.append(tep["file"] if tep else than)
			return {"id": "x%d" % len(gui)}
		return {"conversations": [hoi]} if duong.endswith("/conversations") else {"messages": list(tin)}

	tra = json.dumps({"viec": [{"loai": "giao", "dong": 1, "tom_tat": "giao tre", "ngay": add_days(nowdate(), 9)}, {"loai": "gia", "dong": 1, "tom_tat": "gia"}, {"loai": "tien", "dong": 1, "tom_tat": "tien"}]})
	so_cai = frappe.db.count("GL Entry", {"party": ["in", [a, b]]})
	with nen.singles_rieng(Z.DT) as ban_do, patch.object(frappe.db, "commit", lambda *x, **k: None), patch.object(frappe.db, "rollback", lambda *x, **k: None), \
			patch.object(Z.PT, "_goi", goi), patch.object(Z, "_khong_trung", lambda t: None), patch.object(Z, "_ai", lambda *x: tra), \
			patch("frappe.utils.pdf.get_pdf", lambda html, *x, **k: b"%PDF-1.4 thu"):
		try:
			d = frappe.get_doc(Z.DT)
			d.name = ban_do[Z.DT]
			d.update_single(d.get_valid_dict())
			frappe.set_user(chu)
			la("mời khai", Z.cho_man(), {"khai": 1})
			khong_nem("khai và bật", lambda: Z.luu(trang, "ma-gia-1338", 1))
			la("chưa chọn chat thì không đọc gì", khong_nem("lượt trống", Z._mot_luot), 0)
			k = khong_nem("khung", lambda: Z.khung(1)) or {"ds": [{}]}
			la("khung có nhóm", (k["ds"][0].get("k"), k["ds"][0].get("nhom")), (chat, 1))
			khong_nem("chọn chat", lambda: Z.luu_chat(json.dumps([{"k": chat, "ncc": a}])))
			frappe.db.set_value(Z.DT_CHAT, chat, {"tu": bay - 1000}, update_modified=False)
			khong_nem("một lượt", Z._mot_luot)
			la("chưa gửi gì", gui, [])
			tho = json.dumps([frappe.db.sql("select * from `tab%s` where chu = %%s" % t, chu, as_dict=True) for t in (Z.DT_CHAT, Z.DT_VIEC)], ensure_ascii=False, default=str)
			la("bảng chỉ có bản mã", (bi_mat in tho, "Nhóm Bơ" in tho), (False, False))
			ds = {x["loai"]: x["ma"] for x in Z.cho_man()["ds"]}
			la("ba việc", sorted(ds), ["gia", "giao", "tien"])
			la("việc cần làm", [x["nhom"] for x in Z.viec_can_lam(chu)], ["3 việc từ Zalo nhà cung cấp"])

			x = khong_nem("xem giao", lambda: Z.xem(ds["giao"])) or {"don": []}
			la("chỉ đơn của nhà này, chọn sẵn đúng đơn", ([p["ma"] for p in x["don"]], x.get("chon"), x.get("ngay")), ([po_a.name], po_a.name, add_days(nowdate(), 9)))
			dung("đơn nhà khác bị từ chối", _thu(lambda: Z.lam(ds["giao"], "hen", po_b.name, add_days(nowdate(), 9))) != "qua")
			khong_nem("hẹn lại", lambda: Z.lam(ds["giao"], "hen", po_a.name, add_days(nowdate(), 9)))
			la("đơn có ngày hẹn mới", (str(frappe.db.get_value("Purchase Order", po_a.name, "vgb_hen_lai")), frappe.db.get_value("Purchase Order", po_b.name, "vgb_hen_lai")), (add_days(nowdate(), 9), None))

			x = khong_nem("xem tiền", lambda: Z.xem(ds["tien"])) or {"hd": []}
			hd = {y["ma"]: y for y in x["hd"]}
			la("chỉ hoá đơn của nhà này", sorted(hd), sorted([h1.name, h2.name]))
			la("đã trả, còn nợ, số tệp", [(hd[h]["tt"] == "xong", flt(hd[h]["con"]), hd[h]["unc"]) for h in (h1.name, h2.name)], [(True, 0.0, 1), (False, 2000000.0, 0)])
			la("ngày và tiền trả", [(t["ngay"], flt(t["tien"])) for t in hd[h1.name]["tra"]], [(nowdate(), 1000000.0)])
			la("hoá đơn nhà khác không ra tệp", (Z._tep_cua_hd(a, h3.name), Z._tep_cua_hd(a, h2.name)), ([], []))
			khong_nem("mở tệp", lambda: Z.tep_unc(ds["tien"], h1.name, 0))
			la("đúng tệp", frappe.local.response.get("filecontent"), ("UNC thu A %s" % pe.name).encode())
			dung("mở tệp nhà khác", _thu(lambda: Z.tep_unc(ds["tien"], h3.name, 0)) != "qua")

			g = khong_nem("so giá", lambda: Z.so_gia(ds["gia"], json.dumps([{"viet": "bo", "ma": mon, "dvt": "x", "gia": 1500, "gia_viet": "1.5k"}]))) or {"mon": [{}]}
			la("mã, đơn vị kho, giá", (g["mon"][0].get("ma"), g["mon"][0].get("dvt"), g["mon"][0].get("gia"), g["mon"][0].get("he_so")), (mon, po_a.items[0].stock_uom, 1500.0, 1.0))
			s1 = khong_nem("lưu báo giá", lambda: Z.luu_gia(ds["gia"], json.dumps(g["mon"]))) or {}
			s2 = khong_nem("lưu lần hai", lambda: Z.luu_gia(ds["gia"], json.dumps(g["mon"]))) or {}
			nen._DA_TAO.append(("Supplier Quotation", s1.get("ma")))
			la("một báo giá nháp", (s2.get("ma"), s2.get("da_co"), frappe.db.get_value("Supplier Quotation", s1.get("ma"), ["docstatus", "supplier"])), (s1.get("ma"), 1, (0, a)))

			to = {y["kieu"]: y for y in (khong_nem("chứng từ nên gửi", Z.ds_gui) or {"ds": []})["ds"]}
			la("đơn và uỷ nhiệm chi của đúng nhà, không có hồ sơ trả chung", {k: v["ma"] for k, v in to.items()}, {Z.DON: po_a.name, Z.UNC: h1.name})
			la("không lộ đường dẫn tệp", "tep" in to.get(Z.UNC, {}), False)
			for k in (Z.UNC, Z.DON):
				la("gửi %s" % k, (khong_nem("gửi", lambda k=k: Z.gui_tep(to[k]["k"])) or {}).get("tt"), T.DA_GUI)
			la("tệp, tin tệp, câu", (gui[0][1], gui[1].get("content_ids"), "1.000.000 đ" in gui[2]["message"], gui[3][1][:4], po_a.name in gui[5]["message"]), (("UNC thu A %s" % pe.name).encode(), ["x1"], True, b"%PDF", True))
			Z.gui_tep(to[Z.UNC]["k"])
			la("bấm lại không đi nữa, không hiện lại", (len(gui), Z.ds_gui()), (6, {"ds": []}))

			frappe.set_user(qt)
			la("quản trị: màn trống", Z.cho_man(), None)
			for viec, ham in (("xem", lambda: Z.xem(ds["tien"])), ("gửi", lambda: Z.gui(ds["tien"], "chào")), ("API", lambda: frappe.get_doc(Z.DT_VIEC, ds["tien"]).check_permission("read")),
					("Desk", lambda: frappe.get_list(Z.DT_CHAT, limit_page_length=1)), ("cài đặt", lambda: frappe.get_doc(Z.DT).check_permission("read"))):
				la("quản trị %s" % viec, _thu(ham), "chan")
			la("không ghi sổ", frappe.db.count("GL Entry", {"party": ["in", [a, b]]}), so_cai)
		finally:
			frappe.set_user("Administrator")
			for t in (Z.DT_VIEC, Z.DT_CHAT):
				frappe.db.delete(t, {"chu": chu})
			frappe.db.sql("delete from `__Auth` where doctype = %s and name = %s and name != %s", (Z.DT, ban_do[Z.DT], Z.DT))
