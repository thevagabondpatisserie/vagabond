# -*- coding: utf-8 -*-
"""Bench: xác nhận trước khi giao chạy THẬT trên MariaDB. Vận đơn, đơn, hội thoại đều giả; Cài đặt đọc ghi ở
bản riêng; lịch chỉ xét vận đơn của ca (`chi`); không gửi ra ngoài, không đường ghi sổ."""

import json
from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import add_days, get_datetime, nowdate

from vagabond import hoi_truoc_giao as G
from vagabond import hop_thu_don as D
from vagabond import hop_thu_khach as H
from vagabond import so_don, theo_doi_giao, van_don
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _luu
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _la_nguoi, _nguoi


@ca("1142 thật: lịch hỏi đúng đơn hôm nay trước khung giờ 90 phút một lần, đơn khung sau và đơn ngày mai thì chưa, link không giá; khách bấm xin đổi thì Đơn hàng, Vận đơn cùng thấy; Sales bấm Đã sắp xếp; nhân viên giao hàng không bấm được")
def _():
	khoa = nen.ma_chu()
	hom_nay, mai = nowdate(), str(add_days(nowdate(), 1))
	luc = get_datetime(hom_nay + " 12:35:00")
	ma = "KT1142X" + khoa
	ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1142-" + khoa, "ma_khach_kenh": "k" + khoa,
		"ten_hien": "Khách Giả 1142", "khach_nhan_cuoi": frappe.utils.now_datetime()})).name
	_luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "ma_don": ma, "tong": 780000,
		"du_lieu": json.dumps({"khung_gio": "14h - 16h", "ngay": hom_nay}, ensure_ascii=False)}))

	def vd(so, **k):
		d = {"doctype": "Van Don", "ngay_giao": hom_nay, "tag_gio": "14h - 16h", "ma_don": ma + so, "khach": "Khách giả", "sdt": "0900001142", "sdt_dat": "0900001142",
			"dia_chi": "1 Đường Thử", "kenh": "Shipper nội bộ", "trang_thai": "Chờ giao", "tien_thu_ho": 780000}
		d.update(k)
		ten = _luu(frappe.get_doc(d)).name
		frappe.db.set_value("Van Don", ten, "creation", luc - timedelta(days=1), update_modified=False)
		return ten

	v1 = vd("", mon=[{"ten": "Bánh thử", "so_luong": 1, "gia": 780000, "ghi_chu": "Ít ngọt; thu 780.000đ"}])
	v2, v3 = vd("B"), vd("C", kenh="Khách tự lấy")
	ht2 = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "facebook", "khoa": "kiem1142b-" + khoa, "ma_khach_kenh": "kb" + khoa,
		"ten_hien": "Khách Giả 1142 B", "khach_nhan_cuoi": add_days(frappe.utils.now_datetime(), -60)})).name
	_luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht2, "trang_thai": "Đã lên đơn", "ma_don": ma + "D", "tong": 780000,
		"du_lieu": json.dumps({"khung_gio": "14h - 16h", "ngay": hom_nay}, ensure_ascii=False)}))
	v4 = vd("D")
	for so in ("E", "F", "L"):
		_luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "ma_don": ma + so, "tong": 780000,
			"du_lieu": json.dumps({"khung_gio": "14h - 16h", "ngay": hom_nay}, ensure_ascii=False)}))
	v5, v6 = vd("E"), vd("F")
	cua_ca, gui, viec = [v1, v2, v3], [], []

	def kenh_gia(h, chu, *a, **k):
		# Chỉ giả lời gọi ra kênh: gui_su_kien, gui_trong_khoa chạy thật để có dòng tin thật.
		gui.append((h.name, chu))

	with nen.singles_rieng(H.DT_CD), patch.object(H, "_gui_kenh", kenh_gia), patch.object(G, "_mau", lambda: ""), \
			patch.object(G, "now_datetime", lambda: luc), patch.object(theo_doi_giao, "now_datetime", lambda: luc), \
			patch.object(frappe, "enqueue", lambda m="", **k: viec.append((m, k.get("name")))):
		for o, v in (("bat", 1), ("zl_gui", 1), ("tin_tu_dong", json.dumps({"tin": {"hoi_giao": {"bat": 0}}}))):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		la("tin đang tắt", (G.quet(cua_ca, luc), gui), (0, []))
		frappe.db.set_single_value(H.DT_CD, "tin_tu_dong", json.dumps({"tin": {"hoi_giao": {"bat": 1}}}), update_modified=False)
		la("một đơn chat", khong_nem("quét", lambda: G.quet(cua_ca, luc)), 1)
		la("lượt sau không gửi thêm", (G.quet(cua_ca, luc), len(gui)), (0, 1))
		theo = frappe.db.get_value("Van Don", v1, "ma_theo_doi")
		la("đúng hội thoại, đúng khoá", (gui[0][0], frappe.db.get_value(H.DT_TIN, {"hoi_thoai": ht, "khoa_gui": "td:hg:%s:1" % v1}, ["chieu", "trang_thai"])), (ht, ("Ra", "Đã gửi")))
		dung("link theo dõi, không giá", ("delivery.thevagabondpatisserie.com/" + theo) in gui[0][1] and "780" not in gui[0][1])
		la("đơn khác không đụng", [frappe.db.get_value("Van Don", x, "xn_so_lan") or 0 for x in (v2, v3)], [0, 0])
		la("đơn không có kênh nhắn vào Cần gọi khách", [(x.get("xn") or {}).get("k") for x in van_don.danh_sach(hom_nay) if x.name == v2], ["khong_nhan"])
		som, thuong, sau = vd("S", tag_gio="8h - 10h"), vd("T"), vd("N", ngay_giao=mai, tag_gio="8h - 10h")
		G.quet([som, thuong, sau], get_datetime(hom_nay + " 06:50:00"))
		la("6h50 chỉ hỏi đơn khung 8h hôm nay", [bool(frappe.db.get_value("Van Don", x, "xn_loi")) for x in (som, thuong, sau)], [True, False, False])
		_giao_lai(vd("L"), ht, luc, gui)
		_dong_chat(v4, ht2, luc, gui)
		_tu_choi(v5, v6, luc)
		_don_qua(vd, luc)
		_whatsapp(vd, luc)
		tra = getattr(G.tra_loi, "__wrapped__", G.tra_loi)
		trang = theo_doi_giao.du_lieu(theo)
		dung("trang không có giá", "780" not in json.dumps(trang, ensure_ascii=False, default=str) and trang["xn"]["k"] == "")
		viec.clear()
		kq = khong_nem("khách bấm", lambda: tra(theo, "xin_doi", trang["xn"]["dau"], gio="Giao sau 17h"))
		la("trang mới", kq["trang"]["xn"]["k"], "xin_doi")
		la("báo Sales một việc", viec, [("vagabond.hoi_truoc_giao.bao_sales", v1)])
		khong_nem("việc nền báo", lambda: G.bao_sales(v1))
		dung("có dòng nội bộ trong khung chat", frappe.db.exists(H.DT_TIN, {"hoi_thoai": ht, "chieu": "Nội bộ", "noi_dung": ["like", "%Giao sau 17h%"]}))
		sales, giao = _nguoi("Sales User"), _nguoi("Shipper")

		def xem():
			r = [x for x in so_don.danh_sach(hom_nay, hom_nay)["rows"] if x.get("vd") == v1][0]
			d = [x for x in van_don.danh_sach(hom_nay) if x.name == v1][0]
			la("hai màn cùng một nội dung", (r["vdo"]["xn"], van_don.dau_chong_nham(v1)["xn"]), (d["xn"], d["xn"]))
			la("đúng yêu cầu", (d["xn"]["k"], d["xn"]["nd"], d["xn"]["chu"]), ("xin_doi", "Giờ giao mới: Giao sau 17h", "Khách xin đổi giờ giao"))
			return d["xn"]["luc"]

		moc = _la_nguoi(sales, xem)
		_la_nguoi(giao, lambda: _phai_chan(lambda: G.da_sap_xep(v1, moc)))
		la("Sales bấm", _la_nguoi(sales, lambda: G.da_sap_xep(v1, moc)), {"ok": 1})
		la("đã ghi", frappe.db.get_value("Van Don", v1, "xn_tt"), "Đã sắp xếp")


def _giao_lai(v, ht, luc, gui):
	"""Codex #1367: lượt đầu đã hỏi qua chat, hẹn giao lại thì khách nhận câu hỏi mới chứ không tính tin cũ."""
	truoc = len(gui)
	la("lượt đầu", (G.gui(v, luc, True, ""), len(gui) - truoc), ("gui", 1))
	frappe.db.set_value("Van Don", v, {"giao_lai": 1, "xn_tt": "", "xn_so_lan": 0, "xn_dau": "", "xn_hoi_luc": None}, update_modified=False)
	la("lượt giao lại có tin mới", (G.gui(v, luc, True, ""), len(gui) - truoc), ("gui", 2))
	la("hai khoá riêng", [frappe.db.get_value(H.DT_TIN, {"hoi_thoai": ht, "khoa_gui": "td:hg:%s:1" % x}, "trang_thai") for x in (v, v + ":L1")], ["Đã gửi"] * 2)


def _dong_chat(v4, ht2, luc, gui):
	"""Codex #1131: khung chat hết giờ nhắn, Zalo lỗi tạm. Lượt sau vẫn thử lại, KHÔNG coi là đã nhắn khách."""
	from vagabond import zalo

	truoc, zl = len(gui), []
	ts = [{"name": "ma_don", "type": "STRING", "maxLength": 60, "require": True}]

	def gui_mau(c, so, mau, data, vet):
		zl.append(so)
		return {"error": 0}

	with patch.object(zalo, "token", lambda c: "x"), patch.object(zalo, "doc_mau", lambda m: {"ok": 0, "loi": "tạm hỏng"}):
		la("hai lượt đều chờ", [G.gui(v4, luc, True, "M1") for _ in range(2)], ["cho", "cho"])
	la("chưa tính là đã hỏi", (frappe.db.get_value("Van Don", v4, "xn_tt") or "", frappe.db.get_value("Van Don", v4, "xn_so_lan") or 0), ("", 0))
	la("khung chat đóng thì khoá gửi còn trống", frappe.db.count(H.DT_TIN, {"hoi_thoai": ht2, "khoa_gui": ["like", "td:hg:%"]}), 0)
	with patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "tham_so": ts}), \
			patch.object(zalo, "token", lambda c: "x"), patch.object(zalo, "gui_mau", gui_mau):
		la("Zalo chạy lại thì gửi một tin", (G.gui(v4, luc, True, "M1"), G.gui(v4, luc, True, "M1"), len(zl), len(gui) - truoc), ("gui", "thoi", 1, 0))


def _don_qua(vd, luc):
	"""Codex #1151: đơn gốc không ghi số người đặt thì ô sdt là số người được tặng, không được nhắn Zalo tới đó."""
	from vagabond import zalo

	zl, ts = [], [{"name": "ma_don", "type": "STRING", "maxLength": 60, "require": True}]
	with patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "tham_so": ts}), \
			patch.object(zalo, "token", lambda c: "x"), patch.object(zalo, "gui_mau", lambda c, so, *a: zl.append(so) or {"error": 0}):
		for so, dat, kq in (("G", "", ("khong_kenh", [])), ("H", "0900001143", ("gui", ["84900001143"]))):
			o = {"bill_phone_number": dat, "shipping_address": {"full_name": "Người được tặng giả", "phone_number": "0900001144"}}
			v = vd(so, **dict(van_don._tu_pancake(o), tag_gio="14h - 16h"))
			la("đơn quà, số người đặt %r" % dat, (G.gui(v, luc, True, "M1"), zl), kq)
			if dat:
				_sales_chon(o, so)
			la("dấu nhắc", frappe.utils.cint((van_don.dau_chong_nham(v)["xn"] or {}).get("thieu_dat")), 0 if dat else 1)


def _sales_chon(o, so):
	"""Codex #1347: thẻ Tạo đơn ghi Sales tự chọn người nhận là người đặt thì vận đơn giữ người đặt, đọc bảng thật."""
	ma = "KIEM-1292-%s" % so
	o = dict(o, id=ma, shipping_address={"full_name": "Khách giả", "phone_number": o["bill_phone_number"], "full_address": "9 Đường Giả, bảo vệ 0900001144"})
	la("chưa có thẻ thì lấy số trong địa chỉ", van_don._tu_pancake(o)["sdt_nhan"], "0900001144")
	frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "trang_thai": "Đã lên đơn", "don_pancake": ma,
		"du_lieu": json.dumps({"nguoi_nhan_la_nguoi_dat": 1, "sales_chon": ["nguoi_nhan_la_nguoi_dat"]})}).insert(ignore_permissions=True)
	la("Sales đã chọn thì giữ người đặt", van_don._tu_pancake(o)["sdt_nhan"], o["bill_phone_number"])


def _whatsapp(vd, luc):
	"""Zalo báo số không dùng Zalo thì gửi mẫu WhatsApp có nút mở trang theo dõi; lượt sau không gửi lại."""
	from vagabond import whatsapp, zalo

	wa, ts = [], [{"name": "ma_don", "type": "STRING", "maxLength": 60, "require": True}]
	with patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "tham_so": ts}), patch.object(zalo, "token", lambda c: "x"), \
			patch.object(zalo, "gui_mau", lambda *a: {"error": -118}), patch.object(whatsapp, "cau_hinh", lambda c: {"phone_id": "1", "ngon_ngu": "vi"}), \
			patch("vagabond.lib.key", lambda *a: "x"), \
			patch.object(whatsapp, "gui_mau", lambda c, so, ten, tham, ngon, components=None: wa.append((so, ten, components)) or (True, "")):
		v = vd("W")
		la("gửi một lần", (G.gui(v, luc, True, "M1"), G.gui(v, luc, True, "M1"), [x[:2] for x in wa]), ("gui", "thoi", [("84900001142", "vgb_hoi_giao")]))
	x = frappe.db.get_value("Van Don", v, ["xn_tt", "xn_kenh", "ma_theo_doi"], as_dict=True)
	la("đã hỏi, ghi rõ đường gửi", (x.xn_tt, x.xn_kenh), ("Đã hỏi", "WhatsApp"))
	with patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "tham_so": ts}), patch.object(zalo, "token", lambda c: "x"), \
			patch.object(zalo, "gui_mau", lambda *a: {"error": -115}), patch.object(whatsapp, "cau_hinh", lambda c: {"phone_id": "1", "ngon_ngu": "vi"}), \
			patch("vagabond.lib.key", lambda *a: "x"), patch.object(whatsapp, "gui_mau", lambda c, so, *a, **k: wa.append((so,)) or (True, "")):
		v = vd("X")
		la("tài khoản Zalo hết tiền: lượt đầu chờ, gần 10 phút sau qua WhatsApp một lần",
			[G.gui(v, x, True, "M1") for x in (luc, luc + timedelta(minutes=5), luc + timedelta(minutes=10), luc + timedelta(minutes=15))] + [len(wa)], ["cho", "cho", "gui", "thoi", 2])
	la("nút mở đúng trang, tin không giá", (wa[0][2][1]["parameters"][0]["text"], "780" in json.dumps(wa[0][2])), (x.ma_theo_doi, False))


def _tu_choi(v5, v6, luc):
	"""Codex #1131 vòng 3, qua gui_su_kien và gui_trong_khoa thật: kênh từ chối chắc chắn thì sang Zalo, chưa rõ thì dừng."""
	from vagabond import zalo

	zl, ts = [], [{"name": "ma_don", "type": "STRING", "maxLength": 60, "require": True}]

	def kenh(loi):
		def ham(*a, **k):
			raise loi("kênh thử")
		return ham

	with patch.object(zalo, "doc_mau", lambda m: {"ok": 1, "tham_so": ts}), \
			patch.object(zalo, "token", lambda c: "x"), patch.object(zalo, "gui_mau", lambda c, so, *a: zl.append(so) or {"error": 0}):
		with patch.object(H, "_gui_kenh", kenh(H.LoiGui)):
			la("từ chối, chưa có Zalo", (G.gui(v5, luc, True, ""), frappe.db.get_value("Van Don", v5, "xn_tt") or ""), ("chan", ""))
			la("có Zalo thì gửi", (G.gui(v5, luc, True, "M1"), len(zl)), ("gui", 1))
		with patch.object(H, "_gui_kenh", kenh(H.LoiChuaRo)):
			la("chưa rõ thì dừng", (G.gui(v6, luc, True, "M1"), G.gui(v6, luc, True, "M1"), len(zl)), ("loi", "thoi", 1))


def _phai_chan(ham):
	try:
		ham()
	except Exception:
		frappe.local.message_log = []
		return dung("nhân viên giao hàng bị chặn", True)
	dung("nhân viên giao hàng phải bị chặn", False)
