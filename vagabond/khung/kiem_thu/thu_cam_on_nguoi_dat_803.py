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


@ca("v803 cùng số, khác tên là số người nhận quà; cùng người (xưng hô, dấu, đảo tên) thì không")
def _thuan():
	f = zk.so_nguoi_nhan_qua
	la("khách chỉ cho số người được tặng", f("Hoàng Minh", SO_A, "Lan", SO_A), True)
	la("số dạng +84 vẫn là cùng số", f("Hoàng Minh", "+84 900 000 001", "Lan", SO_A), True)
	la("xưng hô và dấu", f("Ms.Quỳnh", SO_A, "chị Quynh", SO_A), False)
	la("tên đảo thứ tự", f("Quynh Nguyen", SO_A, "Nguyễn Thị Quỳnh", SO_A), False)
	la("đ và d", f("Đào", SO_A, "dao", SO_A), False)
	la("số người nhận riêng", f("Hoàng Minh", SO_A, "Lan", SO_B), False)
	la("thiếu số người nhận", f("Hoàng Minh", SO_A, "Lan", ""), False)
	la("thiếu tên người nhận", f("Hoàng Minh", SO_A, "", SO_A), False)
	la("tên chỉ có xưng hô thì không đủ căn cứ", f("Anh", SO_A, "Lan", SO_A), False)
	la("số cụt", f("A", "123", "B", "123"), False)


@ca("v803 đơn Pancake: người đặt bill_*, người nhận shipping_address; đơn rỗng thì 0")
def _don_pancake():
	g = zk.so_nguoi_nhan_cua_don
	tang = {"bill_full_name": "Hoàng Minh", "bill_phone_number": SO_A,
		"shipping_address": {"full_name": "Lan", "phone_number": SO_A}}
	la("đơn tặng một số", g(tang), 1)
	la("đơn tặng có số người nhận riêng", g(dict(tang, shipping_address={"full_name": "Lan", "phone_number": SO_B})), 0)
	la("khách tự nhận", g(dict(tang, shipping_address={"full_name": "Hoàng Minh", "phone_number": SO_A})), 0)
	la("không có địa chỉ giao", g({"bill_full_name": "A", "bill_phone_number": SO_A}), 0)
	la("đơn rỗng", (g(None), g({})), (0, 0))


def _si(**k):
	d = D(docstatus=0, posting_date=D8(2026, 12, 12), posting_time="16:50:00", grand_total=785000,
		custom_pancake_id="P9", custom_pancake_display_id="90001")
	d.update(k)
	return d


@ca("v803 lúc gửi: hoá đơn có cờ số người nhận thì Bỏ qua kèm lý do, không gọi Zalo, không rơi WhatsApp; đơn thường vẫn gửi")
def _gui():
	si = {"HD-T": _si(vgb_so_nguoi_nhan=1), "HD-M": _si(custom_pancake_id="P8", custom_pancake_display_id="90002")}
	rows = [D(name="T1", khach="K1", hoa_don="HD-T", diem=0, khoa="sau_mua:HD-T", trang_thai="Chờ gửi"),
		D(name="T2", khach="K2", hoa_don="HD-M", diem=0, khoa="sau_mua:HD-M", trang_thai="Chờ gửi")]
	m = Moi(_cau("sau_mua"), rows, {"K1": _hs(sdt="84900000001", ten="Lan"), "K2": _hs(sdt="84900000002", ten="Minh")}, [], si=si)
	wa = []
	with um.patch.object(zk, "_gui_wa_cham_soc", lambda *a: wa.append(a) or (True, "")):
		m.chay(zk.gui_hang_doi)
	la("chỉ gọi Zalo cho đơn thường", [g[3] for g in m.goi], ["sau_mua:HD-M"])
	la("trạng thái", m.tt(), {"T1": "Bỏ qua", "T2": "Đã gửi"})
	ly = [v.get("loi") for d, n, v in m.sv if n == "T1" and v.get("trang_thai") == "Bỏ qua"]
	la("lý do ghi trên dòng", ly, [zk.LY_DO_NGUOI_NHAN])
	dung("lý do nói người nhận quà", "người nhận quà" in zk.LY_DO_NGUOI_NHAN)
	la("không rơi WhatsApp", wa, [])


@ca("v803 đọc cờ đúng tên cột: _gia_tri_sau_mua xin cột vgb_so_nguoi_nhan của Sales Invoice")
def _cot():
	xin = []

	def gv(dt_, n, cot=None, as_dict=False, **k):
		xin.append((dt_, tuple(cot or ())))
		return _si(vgb_so_nguoi_nhan=1)
	with um.patch.object(zk.frappe.db, "get_value", gv), um.patch.object(zk, "_diem_cua_don", lambda hd: (1, True)):
		gt, loi = zk._gia_tri_sau_mua({"hoa_don": "HD-T"}, _hs())
	la("bỏ", (gt, loi), (None, zk.LY_DO_NGUOI_NHAN))
	dung("xin cột cờ", any(d == "Sales Invoice" and "vgb_so_nguoi_nhan" in c for d, c in xin))


@ca("v803 nhịp đồng bộ Pancake thật (_upsert_hoa_don nạp từ nguồn): đơn tặng một số bật cờ trên hoá đơn; đơn có số người nhận riêng thì tắt")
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
			_doan_thanh_toan=lambda *a: ("Tiền mặt", ""), _dien_dong_thanh_toan=lambda *a: None, nghi_cong_no=lambda *a: 0,
			_pt_don_web=lambda *a: ("", ""), XHD_MAC_DINH="Khách lẻ",
			TRUONG_XHD=("vgb_xhd_ten", "vgb_xhd_mst", "vgb_xhd_dia_chi", "vgb_xhd_email"))
		for h in ("nguoi_mua_con_trong", "gop_nguoi_mua_dong_bo", "giu_ten_dong"):
			nap("ban_hang.py", h, g)
		with um.patch.dict(sys.modules, {"vagabond.khach_hang": NS(la_khach_gop=lambda x: False)}):
			nap("ban_hang.py", "_upsert_hoa_don", g)(dict({"id": "PK", "display_id": "90001"}, **don), "2026-12-12", "CT", "KH")
		return d.get("vgb_so_nguoi_nhan")

	tang = {"bill_full_name": "Hoàng Minh", "bill_phone_number": SO_A, "shipping_address": {"full_name": "Lan", "phone_number": SO_A}}
	la("đơn tặng một số", chay(tang), 1)
	la("số người nhận riêng", chay(dict(tang, shipping_address={"full_name": "Lan", "phone_number": SO_B})), 0)
