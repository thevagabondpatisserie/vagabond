# -*- coding: utf-8 -*-
"""v1401 bench: soát đơn sót hoá đơn trên bảng thật của ERPNext, chỉ đọc bản ghi của ca (tham số chi).

Bắt điều bản giả không thấy: cột có thật, bộ lọc ô trống của số hoá đơn điện tử, dấu đã soát ghi được và tự hết
giá trị khi số tiền đổi."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import ban_hang, cua_don, soat_tu_don as S
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_bill_quay_cu_1229 import _bill
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh

QUA = add_days(today(), -1)


def _so_don(ma, **kw):
	d = frappe.get_doc(dict({"doctype": "Vagabond So Don", "name": ma, "ten_khach": "Khách Giả", "phai_tra": 500000, "da_tra": 0, "trang_thai": 3,
		"giao_luc": "%s 10:00:00" % QUA}, **kw))
	d.flags.name_set = True
	d.flags.ignore_mandatory = d.flags.ignore_links = d.flags.ignore_validate = True
	d.db_insert()
	_DA_TAO.append((d.doctype, d.name))
	return d.name


def _ma():
	return "VGB2612E9" + "".join(str(ord(c) % 10) for c in frappe.generate_hash(length=3))


@ca("v1401 bench: đơn đã giao không có tờ nào thì lộ ra, có tờ nháp mang mã đơn thì thôi; đơn huỷ không tính; không đọc đơn ngoài ca")
def _don():
	a, b, huy = _ma() + "1", _ma() + "2", _ma() + "3"
	for m, tt in ((a, 3), (b, 3), (huy, 6)):
		_so_don(m, trang_thai=tt)
	chi = {"don": [a, b, huy]}
	la("hai đơn", sorted((r["ma"], r["loai"]) for r in S.quet(chi)), sorted([(a, "giao_chua_hd"), (b, "giao_chua_hd")]))
	hd = _bill()
	frappe.db.set_value("Sales Invoice", hd.name, "custom_pancake_display_id", b)
	la("có tờ rồi thì thôi", [r["ma"] for r in S.quet(chi)], [a])
	S._ghi_dau("don:" + a, "đã có bill giả lập", chi=chi)
	con, xong = S.ket_qua(chi)
	la("đã soát", (con, [(r["ma"], r["ly_do_soat"]) for r in xong]), ([], [(a, "đã có bill giả lập")]))
	S._ghi_dau("don:" + a, "ghi lại lần hai", chi=chi)
	la("ghi lại không sinh dấu thứ hai", frappe.db.count(S.DT, {"khoa": "don:" + a}), 1)
	frappe.db.set_value("Vagabond So Don", a, "phai_tra", 600000)
	la("đổi tiền thì hiện lại", [r["ma"] for r in S.ket_qua(chi)[0]], [a])
	S._ghi_dau("don:" + a, "", bo=1)
	la("gỡ dấu", frappe.db.exists(S.DT, "don:" + a), None)


@ca("v1401 bench: tờ đã ghi sổ chưa có số hoá đơn điện tử và tờ xuất còn thiếu thông tin đều lộ ra; có số rồi thì thôi")
def _hoa_don():
	hd = _bill()
	hd.flags.vgb_thieu = []
	hd.submit()
	frappe.db.set_value("Sales Invoice", hd.name, {"posting_date": QUA, "custom_hddt_so": None})
	chi = {"hd": [hd.name]}
	la("chưa có số", [(r["nhom"], r["loai"]) for r in S.quet(chi)], [("hd", "chua_hddt")])
	frappe.db.set_value("Sales Invoice", hd.name, "custom_hddt_so", "")
	la("số là chuỗi rỗng cũng bắt", [r["loai"] for r in S.quet(chi)], ["chua_hddt"])
	frappe.db.set_value("Sales Invoice", hd.name, {"custom_hddt_so": "1", "vgb_thieu_khi_ghi": "chua_pt", "vgb_pt_thanh_toan": ""})
	la("còn thiếu phương thức", [(r["nhom"], r["loai"]) for r in S.quet(chi)], [("thieu", "thieu_sau")])
	frappe.db.set_value("Sales Invoice", hd.name, "vgb_pt_thanh_toan", "Tiền mặt")
	la("bổ sung xong thì hết", S.quet(chi), [])


@ca("v1401 bench: tiền về mang mã bill không còn bill nào thì lộ ra; bill quay lại thì hết")
def _tien():
	ma = "TCV" + "".join("ACDEFGHJKLMNPQRSTUVWXY3456789"[ord(c) % 29] for c in frappe.generate_hash(length=5))
	dung("mã chưa ai dùng", not frappe.db.exists("Sales Invoice", {"vgb_ma_tham_chieu": ma}))
	ref = "FTKT1391" + frappe.generate_hash(length=8).upper()
	gd = frappe.get_doc({"doctype": "Bank Transaction", "date": QUA, "bank_account": _tai_khoan_cong_ty_moi(_tk_ngan_hang(cong_ty())).name, "deposit": 96000,
		"withdrawal": 0, "currency": "VND", "description": "QR %s" % ma, "reference_number": ref, "transaction_id": ref})
	gd.insert(ignore_permissions=True)
	_DA_TAO.append((gd.doctype, gd.name))
	chi = {"tien": [gd.name]}
	la("lộ ra", [(r["ma"], r["loai"], flt(r["tien"])) for r in S.quet(chi)], [(gd.name, "tien_mat_bill", 96000.0)])
	hd = _bill()
	frappe.db.set_value("Sales Invoice", hd.name, "vgb_ma_tham_chieu", ma)
	la("có bill giữ mã thì hết", S.quet(chi), [])


@ca("v1401 bench: máy tự xử đơn sót: đơn đã giao chưa có tờ thì lập đúng một tờ nháp, chạy lại không lập thêm; không giao được, chưa giao, đã soát thì không đụng")
def _tu_xu():
	giao, hong, cho, soat, huy, noi_bo = (_ma() + str(i) for i in range(4, 10))
	for m, tt in ((giao, 3), (hong, 3), (cho, 1), (soat, 3), (huy, 3), (noi_bo, 3)):
		_so_don(m, trang_thai=tt)
	vd = frappe.get_doc({"doctype": "Van Don", "pancake_id": hong, "ma_don": hong, "trang_thai": "Không giao được", "ngay_giao": QUA})
	vd.flags.ignore_mandatory = vd.flags.ignore_links = vd.flags.ignore_validate = True
	vd.name = "VDKT" + frappe.generate_hash(length=8).upper()
	vd.db_insert()
	_DA_TAO.append((vd.doctype, vd.name))
	h1, h2 = _bill(), _bill()
	frappe.db.set_value("Sales Invoice", h1.name, {"custom_pancake_id": huy, "docstatus": 2})
	frappe.db.set_value("Sales Invoice", h2.name, {"custom_pancake_id": noi_bo, "custom_pancake_display_id": "WOOKT" + noi_bo[-4:]})
	chi = {"don": [giao, hong, cho, soat, huy, noi_bo]}
	S._ghi_dau("don:" + soat, "kế toán giữ lại", chi=chi)
	la("phân việc", {r["ma"]: (r["may"], bool(r["may_cho"])) for r in S.gan_viec_may(S.ket_qua(chi)[0])}, {giao: ("lap", False), hong: ("", True), cho: ("", True), huy: ("", True)})
	hang, khach, goi, loi = _banh(500000), _khach(), [], []

	def doc(m):
		goi.append(m)
		return {"id": m, "display_id": m, "status": 3, "bill_full_name": "Khách Giả", "bill_phone_number": "0900000001"}
	dong = [{"item_code": hang, "qty": 1, "rate": 500000, "price_list_rate": 500000}]
	with patch.object(cua_don, "doc", doc), patch.object(ban_hang, "_dong_hang", lambda o: ([dict(d) for d in dong], [])), \
			patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(cong_ty())), patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach), \
			patch.object(frappe, "log_error", lambda *a, **k: loi.append(str(a)[-900:])):
		ra = S.tu_xu(chi=chi)
		for t in frappe.get_all("Sales Invoice", filters={"custom_pancake_id": ["in", [giao, hong, cho, soat]]}, pluck="name"):
			_DA_TAO.append(("Sales Invoice", t))
		la("không lỗi nào", loi, [])
		la("chỉ hỏi đơn đã giao", goi, [giao])
		co = frappe.get_all("Sales Invoice", filters={"custom_pancake_id": ["in", [giao, hong, cho, soat]]}, fields=["name", "docstatus", "custom_pancake_id", "posting_date"])
		la("một tờ nháp, mang ngày giao", [(r.docstatus, r.custom_pancake_id, str(r.posting_date)) for r in co], [(0, giao, str(QUA))])
		la("trả đúng tờ để ghi sổ", list(ra), [co[0].name])
		S.tu_xu(chi=chi)
		la("chạy lại không lập thêm", frappe.db.count("Sales Invoice", {"custom_pancake_id": giao}), 1)


@ca("v1415 bench (Codex #1510): tờ máy ghi sổ khi người mua sai: còn sai thì còn nhắc, Sales sửa đúng trước lúc phát hành thì tự hết")
def _nguoi_mua_da_sua():
	hd = _bill()
	frappe.db.set_value("Sales Invoice", hd.name, {"docstatus": 1, "outstanding_amount": 0, "vgb_thieu_khi_ghi": "nguoi_mua", "vgb_xhd_ten": "Công ty TNHH Giả Lập Xanh",
		"vgb_xhd_mst": "0100000004", "vgb_xhd_dia_chi": "1 Đường Thử, TP Giả", "vgb_xhd_email": ""})
	chi = {"hd": [hd.name]}
	nhac = lambda: [r["ma"] for r in S.quet(chi) if r["nhom"] == "thieu"]  # noqa: E731
	la("còn sai", nhac(), [hd.name])
	ban_hang.luu_xhd(hd.name, ten="Công ty TNHH Giả Lập Xanh", mst="0100000003", dia_chi="1 Đường Thử, TP Giả")
	la("đã sửa", nhac(), [])
