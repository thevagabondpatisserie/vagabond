# -*- coding: utf-8 -*-
"""v803 (anh Việt 13/12/2026): tin Zalo cảm ơn báo điểm chỉ gửi NGƯỜI ĐẶT.

Sales báo: đơn hoàn thành thì khách nhận tin Zalo có Giá trị hoá đơn, mà nhiều
khi khách chỉ cho đúng một số là số người được tặng. Số đó nằm ở ô người đặt,
khách trên hoá đơn là người nhận, người nhận quà thấy số tiền.

Mỗi ca chốt một đường lỗi có thật:
  - đơn có người đặt và người nhận cùng số mà khác tên vẫn gửi tin cảm ơn;
  - dòng tin đã xếp chờ TRƯỚC bản này vẫn gửi (xét lúc gửi, không chỉ lúc xếp);
  - chặn oan đơn khách tự nhận ("Ms. Quỳnh" và "Quỳnh", tên đảo thứ tự);
  - chặn oan đơn tặng có số riêng của người nhận (số người đặt khác số người nhận);
  - tin hỏng Zalo rơi sang WhatsApp vẫn tới người nhận.
Dữ liệu giả, không có số thật.
"""

import datetime as dt
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import D, Moi, _cau, _hs  # noqa: E402

D8 = dt.date
SO_A = "0900000001"
SO_B = "0900000002"


@ca("v803 số trên đơn: số người nhận riêng là người đặt; cùng số khác tên là người nhận quà; thiếu tên hay số là chưa rõ")
def _thuan():
	f = zk.so_tren_don
	la("khách chỉ cho số người được tặng", f("Hoàng Minh", SO_A, "Lan", SO_A), zk.SO_NGUOI_NHAN)
	la("số dạng +84 vẫn là cùng số", f("Hoàng Minh", "+84 900 000 001", "Lan", SO_A), zk.SO_NGUOI_NHAN)
	la("xưng hô và dấu", f("Ms.Quỳnh", SO_A, "chị Quynh", SO_A), zk.SO_NGUOI_DAT)
	la("tên đảo thứ tự", f("Quynh Nguyen", SO_A, "Nguyễn Thị Quỳnh", SO_A), zk.SO_NGUOI_DAT)
	la("đ và d", f("Đào", SO_A, "dao", SO_A), zk.SO_NGUOI_DAT)
	la("số người nhận riêng", f("Hoàng Minh", SO_A, "Lan", SO_B), zk.SO_NGUOI_DAT)
	la("không có số người nhận", f("Hoàng Minh", SO_A, "Lan", ""), zk.SO_NGUOI_DAT)
	la("cùng số, thiếu tên người nhận", f("Hoàng Minh", SO_A, "", SO_A), zk.SO_CHUA_RO)
	la("cùng số, thiếu tên người đặt", f("", SO_A, "Lan", SO_A), zk.SO_CHUA_RO)
	la("tên chỉ có xưng hô", f("Anh", SO_A, "Lan", SO_A), zk.SO_CHUA_RO)
	la("thiếu số người đặt", f("Hoàng Minh", "", "Lan", SO_A), zk.SO_CHUA_RO)
	la("số cụt", f("A", "123", "B", "123"), zk.SO_CHUA_RO)
	# Codex #757 vòng 2: chữ trùng xưng hô ở CUỐI tên là tên thật, không bỏ.
	la("Ngọc Anh tặng Ngọc Chi", f("Ngọc Anh", SO_A, "Ngọc Chi", SO_A), zk.SO_NGUOI_NHAN)
	la("Lan Anh tặng Lan Em", f("Lan Anh", SO_A, "Lan Em", SO_A), zk.SO_NGUOI_NHAN)
	la("xưng hô đứng đầu nhiều chữ", f("Ms. Chị Quỳnh", SO_A, "Quỳnh", SO_A), zk.SO_NGUOI_DAT)
	# Tên một chữ nằm trong tên dài: có thể người tặng tên Anh, người nhận Lan Anh.
	la("Tuấn và Lan Tuấn là chưa rõ", f("Tuấn", SO_A, "Lan Tuấn", SO_A), zk.SO_CHUA_RO)
	la("tên một chữ trong tên dài", f("Quỳnh", SO_A, "Nguyễn Thị Quỳnh", SO_A), zk.SO_CHUA_RO)
	la("tên hai chữ trong tên dài", f("Quynh Nguyen", SO_A, "Nguyễn Thị Quỳnh", SO_A), zk.SO_NGUOI_DAT)


@ca("Codex #757 vòng 2: hàng chờ thật với Ngọc Anh tặng Ngọc Chi cùng một số: Bỏ qua, không gọi Zalo")
def _ngoc_anh():
	o = {"bill_full_name": "Ngọc Anh", "bill_phone_number": SO_A, "shipping_address": {"full_name": "Ngọc Chi", "phone_number": SO_A}}
	si = {"HD-NA": _si(vgb_so_tren_don=zk.so_tren_don_pancake(o))}
	m, wa, t = _hang_doi(si)
	la("không gọi Zalo", m.goi, [])
	la("bỏ qua", m.tt()[t["HD-NA"]], "Bỏ qua")
	la("không WhatsApp", wa, [])


@ca("v803 đơn Pancake: người đặt bill_*, người nhận shipping_address; đơn rỗng là chưa rõ")
def _don_pancake():
	g = zk.so_tren_don_pancake
	tang = {"bill_full_name": "Hoàng Minh", "bill_phone_number": SO_A,
		"shipping_address": {"full_name": "Lan", "phone_number": SO_A}}
	la("đơn tặng một số", g(tang), zk.SO_NGUOI_NHAN)
	la("đơn tặng có số người nhận riêng", g(dict(tang, shipping_address={"full_name": "Lan", "phone_number": SO_B})), zk.SO_NGUOI_DAT)
	la("khách tự nhận", g(dict(tang, shipping_address={"full_name": "Hoàng Minh", "phone_number": SO_A})), zk.SO_NGUOI_DAT)
	la("tên người đặt trống", g(dict(tang, bill_full_name="")), zk.SO_CHUA_RO)
	la("không có địa chỉ giao", g({"bill_full_name": "A", "bill_phone_number": SO_A}), zk.SO_NGUOI_DAT)
	la("đơn rỗng", (g(None), g({})), (zk.SO_CHUA_RO, zk.SO_CHUA_RO))


def _si(**k):
	d = D(docstatus=0, posting_date=D8(2026, 12, 12), posting_time="16:50:00", grand_total=785000,
		custom_pancake_id="P9", custom_pancake_display_id="90001")
	d.update(k)
	return d


def _hang_doi(si, zalo_tra=()):
	"""Chạy hàng chờ cảm ơn cho các hoá đơn giả, Zalo giả và WhatsApp giả. Trả (moi, tin WA)."""
	ten = sorted(si)
	rows = [D(name="T%d" % i, khach="K%d" % i, hoa_don=h, diem=0, khoa="sau_mua:" + h, trang_thai="Chờ gửi")
		for i, h in enumerate(ten)]
	hs = {"K%d" % i: _hs(sdt="8490000%04d" % i, ten="Khách %d" % i) for i in range(len(ten))}
	m = Moi(_cau("sau_mua"), rows, hs, list(zalo_tra), si=si)
	wa = []
	with um.patch.object(zk, "_gui_wa_cham_soc", lambda kh, ma, gt: wa.append(gt) or (True, "")):
		m.chay(zk.gui_hang_doi)
	return m, wa, {h: "T%d" % i for i, h in enumerate(ten)}


@ca("v803 cửa gửi chung: đơn giao chỉ gửi khi số là của người đặt; người nhận quà, chưa rõ, hoá đơn ghi sổ trước v803 (ô rỗng) đều Bỏ qua, không Zalo, không WhatsApp; bill quầy vẫn gửi")
def _gui():
	si = {
		"HD-QUA": _si(vgb_so_tren_don=zk.SO_NGUOI_NHAN),
		"HD-RO": _si(vgb_so_tren_don=zk.SO_CHUA_RO, custom_pancake_id="P2"),
		# Hoá đơn đã ghi sổ trước v803: đồng bộ trả về trước khi xét nên ô rỗng.
		"HD-CU": _si(docstatus=1, custom_pancake_id="P3"),
		"HD-DAT": _si(vgb_so_tren_don=zk.SO_NGUOI_DAT, custom_pancake_id="P4", custom_pancake_display_id="90004"),
		"HD-QUAY": _si(docstatus=1, custom_pancake_id="", custom_pancake_display_id=""),
	}
	m, wa, t = _hang_doi(si)
	la("chỉ gọi Zalo cho đơn của người đặt và bill quầy", sorted(g[3] for g in m.goi), ["sau_mua:HD-DAT", "sau_mua:HD-QUAY"])
	tt = m.tt()
	la("trạng thái", {h: tt[t[h]] for h in si},
		{"HD-QUA": "Bỏ qua", "HD-RO": "Bỏ qua", "HD-CU": "Bỏ qua", "HD-DAT": "Đã gửi", "HD-QUAY": "Đã gửi"})
	ly = {n: v.get("loi") for d, n, v in m.sv if v.get("trang_thai") == "Bỏ qua"}
	la("lý do từng dòng", (ly[t["HD-QUA"]], ly[t["HD-RO"]], ly[t["HD-CU"]]),
		(zk.LY_DO_SO[zk.SO_NGUOI_NHAN], zk.LY_DO_SO[zk.SO_CHUA_RO], zk.LY_DO_SO[""]))
	la("không rơi WhatsApp", wa, [])


@ca("v803 Zalo từ chối riêng khách: WhatsApp dự phòng chỉ nhận đơn của người đặt, không nhận đơn quà hay hoá đơn cũ")
def _wa():
	from vagabond.zalo_kich_ban import LOI_DUNG_LUOT

	loi = next(x for x in (-108, -118, -124, -1, -999) if x not in LOI_DUNG_LUOT)
	si = {"HD-CU": _si(docstatus=1, custom_pancake_id="P3"), "HD-QUA": _si(vgb_so_tren_don=zk.SO_NGUOI_NHAN, custom_pancake_id="P5"),
		"HD-DAT": _si(vgb_so_tren_don=zk.SO_NGUOI_DAT, custom_pancake_id="P4", custom_pancake_display_id="90004")}
	m, wa, t = _hang_doi(si, zalo_tra=[{"error": loi, "message": "khách chặn"}] * 3)
	la("WhatsApp chỉ một tin, của đơn người đặt", [g.get("ma_hoa_don") for g in wa], ["90004"])
	la("Zalo chỉ gọi cho đơn người đặt", [g[3] for g in m.goi], ["sau_mua:HD-DAT"])


@ca("v803 đọc đúng cột: _gia_tri_sau_mua xin cột vgb_so_tren_don của Sales Invoice; ô rỗng của đơn giao là bỏ")
def _cot():
	xin = []

	def gv(dt_, n, cot=None, as_dict=False, **k):
		xin.append((dt_, tuple(cot or ())))
		return _si()
	with um.patch.object(zk.frappe.db, "get_value", gv), um.patch.object(zk, "_diem_cua_don", lambda hd: (1, True)):
		gt, loi = zk._gia_tri_sau_mua({"hoa_don": "HD-T"}, _hs())
	la("bỏ", (gt, loi), (None, zk.LY_DO_SO[""]))
	dung("xin cột", any(d == "Sales Invoice" and "vgb_so_tren_don" in c for d, c in xin))


@ca("v803 nhịp đồng bộ Pancake thật (_upsert_hoa_don nạp từ nguồn): ghi Số trên đơn là của ai cho đơn tặng một số, đơn có số người nhận riêng, đơn thiếu tên người đặt")
def _dong_bo():
	import sys
	from types import SimpleNamespace as NS

	from vagabond.khung.kiem_thu.thu_su_co_290 import D as D2, nap

	def chay(don):
		d = D2(name="SI", docstatus=0, customer="KH", vgb_xhd_ten="Tên đã nhập", vgb_xhd_mst="MST", vgb_xhd_email="a@b.invalid", flags=D2())
		d.save = lambda: None
		d.set = lambda k, v: d.__setitem__(k, v)
		d.append = lambda *a: None

		def doc(dt_, loc, *a, **kw):
			return None if loc.get("docstatus") == 2 else D2(name="SI", docstatus=0)
		f = NS(db=NS(get_value=doc, exists=lambda *a: True), get_doc=lambda *a: d)
		g = dict(frappe=f, flt=lambda x: float(x or 0), cint=lambda x: int(x or 0),
			_dong_hang=lambda *a: ([{"item_code": "BANH", "qty": 1, "rate": 100}], []), _lech_pancake=lambda *a: 0,
			giu_khach_cua_don=lambda *a: True, _giam_tu_diem=lambda *a: 0, _giam_rieng=lambda *a: 0,
			_doan_thanh_toan=lambda *a: ("Tiền mặt", ""), _dien_dong_thanh_toan=lambda *a: None, _bu_dong_thanh_toan=lambda *a: None, _dien_the_pancake=lambda *a: None, nghi_cong_no=lambda *a: 0,
			_pt_don_web=lambda *a: ("", ""), XHD_MAC_DINH="Khách lẻ",
			TRUONG_XHD=("vgb_xhd_ten", "vgb_xhd_mst", "vgb_xhd_dia_chi", "vgb_xhd_email"))
		for h in ("nguoi_mua_con_trong", "gop_nguoi_mua_dong_bo", "giu_ten_dong", "_nhan_don_tang"):
			nap("ban_hang.py", h, g)
		with um.patch.dict(sys.modules, {"vagabond.khach_hang": NS(la_khach_gop=lambda x: False)}):
			nap("ban_hang.py", "_upsert_hoa_don", g)(dict({"id": "PK", "display_id": "90001"}, **don), "2026-12-12", "CT", "KH")
		return d.get("vgb_so_tren_don")

	tang = {"bill_full_name": "Hoàng Minh", "bill_phone_number": SO_A, "shipping_address": {"full_name": "Lan", "phone_number": SO_A}}
	la("đơn tặng một số", chay(tang), zk.SO_NGUOI_NHAN)
	la("số người nhận riêng", chay(dict(tang, shipping_address={"full_name": "Lan", "phone_number": SO_B})), zk.SO_NGUOI_DAT)
	la("tên người đặt trống", chay(dict(tang, bill_full_name="")), zk.SO_CHUA_RO)
