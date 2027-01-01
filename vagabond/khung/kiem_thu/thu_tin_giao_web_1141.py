# -*- coding: utf-8 -*-
"""v1141 Tin Zalo đang giao kèm link cho đơn web (anh Việt 28/12/2026). Tin tốn phí và tới máy khách thật, nên ca giữ
chủ yếu những lúc KHÔNG được gửi. Dữ liệu giả cùng dạng, không gọi Zalo."""

import datetime as dt
import json
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tin_tu_dong_757 import MoiTd, _don, _kho
from vagabond.khung.kiem_thu.thu_tin_giao_tu_gui_1136 import dung_cot

import frappe

GIO = dt.datetime(2026, 12, 22, 8, 30)
THAM_SO = [{"name": n, "type": "STRING", "maxLength": 30, "require": True} for n in ("ten_khach", "ma_don", "khung_gio", "ma_theo_doi")]


def _kho_web(don=None, vd=None, tin=None):
	k = _kho(tin)
	k.bang["Vagabond Don Web"] = {"DW-1": dict({"name": "DW-1", "trang_thai": "Da nhan", "tu_lay": 0, "ho_ten": "Khách Giả", "dien_thoai": "0900000001",
		"snapshot": json.dumps({"nguoi_dat": {"ho_ten": "Khách Đặt Giả"}, "nguoi_nhan": {"ho_ten": "Người Nhận Giả", "dien_thoai": "0900000002"}}),
		"pancake_id": "P-9", "pancake_display_id": "90001", "vgb_kenh": ""}, **(don or {}))}
	k.bang["Van Don"] = {"VD-9": dict({"name": "VD-9", "ma_don": "90001", "pancake_id": "P-9", "ngay_giao": "2026-12-22", "trang_thai": "Đang giao",
		"kenh": "Shipper nội bộ", "shipper": "giao@thu.vn", "diem_pickup": "", "la_dieu_chuyen": 0, "tag_gio": "9h - 11h", "ma_theo_doi": ""}, **(vd or {}))}
	return k


def _chay(k, gio=GIO, mau="700001", tra=None, info=None, giua=None, lan=1, wa=None):
	"""Chạy nhịp quét `lan` lần. giua: sửa kho giữa lúc quét đọc danh sách và lúc gửi khoá đơn. Trả (số gửi, các tin).
	wa: thay kenh_khach.gui_du_phong, mặc định WhatsApp từ chối."""
	import vagabond.lib as lib
	from vagabond import kenh_khach, tin_giao_web as t, zalo

	goi = []

	def gui_mau(c, so, m, data, dau):
		goi.append((so, m, data, dau, k.bang["Vagabond Don Web"]["DW-1"].get("vgb_zgh")))
		if isinstance(tra, Exception):
			raise tra
		return tra or {"error": 0}

	def doc_mau(m):
		if giua:
			giua(k)
		return info or {"ok": 1, "trang_thai": "ENABLE", "tham_so": THAM_SO}
	with MoiTd(k), um.patch.object(frappe, "get_all", dung_cot(frappe.get_all)), um.patch.object(t, "_bay_gio", lambda: gio), um.patch.object(lib, "cfg", lambda: {t.O_MAU: mau}), \
			um.patch.object(zalo, "gui_mau", gui_mau), um.patch.object(zalo, "doc_mau", doc_mau), \
			um.patch.object(kenh_khach, "gui_du_phong", wa or (lambda *a: (False, "Mẫu chưa duyệt"))):
		return sum(t.quet() for _ in range(lan)), goi


@ca("v1141 đơn web đã phân công: một tin cho đúng số người đặt, đủ khung giờ, link đúng đơn; quét lại không gửi lần hai; đi BE cũng gửi")
def _gui():
	k = _kho_web()
	so, goi = _chay(k, lan=3)
	la("một tin", (so, len(goi)), (1, 1))
	sdt, mau, d, dau, luc_goi = goi[0]
	la("số người đặt, mẫu, dấu", (sdt, mau, dau), ("84900000001", "700001", "vgb-gh-DW-1"))
	la("đã ghi Đang gửi trước khi gọi Zalo", luc_goi, "Dang gui")
	la("chữ", (d["ten_khach"], d["ma_don"], d["khung_gio"]), ("Khách Đặt Giả", "90001", "9h - 11h, 22/12/2026"))
	la("đuôi link là mã theo dõi của Vận đơn", d["ma_theo_doi"], k.bang["Van Don"]["VD-9"]["ma_theo_doi"])
	dung("mã theo dõi có thật", len(d["ma_theo_doi"]) == 10)
	la("ghi Đã gửi", k.bang["Vagabond Don Web"]["DW-1"]["vgb_zgh"], "Da gui")
	la("BE", _chay(_kho_web(vd={"kenh": "BE", "shipper": None}))[0], 1)
	la("đơn đã ghi sổ", _chay(_kho_web({"trang_thai": "Da ghi so"}))[0], 1)


@ca("v1141 không gửi: chưa khai mẫu, mẫu chưa duyệt, ngoài giờ, chưa tới lượt, đơn huỷ, tự lấy, đơn quầy, chưa phân công, xe chở ra quầy")
def _khong_gui():
	def khong(ten, don=None, vd=None, **k):
		la(ten, _chay(_kho_web(don, vd), **k), (0, []))
	khong("chưa khai mẫu", mau="")
	khong("Zalo chưa duyệt mẫu", info={"ok": 1, "trang_thai": "PENDING_REVIEW", "tham_so": THAM_SO})
	khong("không đọc được mẫu", info={"ok": 0, "loi": "mất mạng"})
	khong("5h59", vd={"tag_gio": "6h - 8h"}, gio=GIO.replace(hour=5, minute=59))
	khong("22h", vd={"tag_gio": "21h - 23h"}, gio=GIO.replace(hour=22, minute=0))
	khong("sớm hơn một tiếng trước khung", gio=GIO.replace(hour=7, minute=59))
	khong("đơn huỷ", {"trang_thai": "Da huy"})
	khong("Pancake chưa nhận", {"trang_thai": "Cho doi soat"})
	khong("tự lấy", {"tu_lay": 1}, vd={"kenh": "Khách tự lấy", "trang_thai": "Chờ khách lấy", "shipper": None})
	khong("tự lấy, vận đơn bị ghi Đang giao", {"tu_lay": 1}, vd={"kenh": "Khách tự lấy"})
	khong("tự lấy, vận đơn trống kênh", {"tu_lay": 1}, vd={"kenh": ""})
	khong("đơn giao ngay của quầy", {"vgb_kenh": "WEBORDER"})
	khong("chưa có người giao", vd={"shipper": None})
	khong("Chờ giao", vd={"trang_thai": "Chờ giao"})
	khong("ngày mai", vd={"ngay_giao": "2026-12-23"})
	khong("xe chở ra quầy", vd={"diem_pickup": "Q3"})
	khong("số sai", {"dien_thoai": "123"})
	khong("khách hẹn 11h, mới 8h30", vd={"ghi_chu": "Nhận 11h", "ghi_chu_in": ""})
	la("tới 10h thì gửi", _chay(_kho_web(vd={"ghi_chu": "Nhận 11h", "ghi_chu_in": ""}), gio=GIO.replace(hour=10, minute=0))[0], 1)


@ca("v1283 đơn web hẹn tự lấy rồi đổi sang giao tận nơi: đi BE hay nhân viên tiệm đều nhận link; đổi lại tự lấy giữa lúc quét thì không gửi")
def _doi_sang_giao():
	la("BE", _chay(_kho_web({"tu_lay": 1}, {"kenh": "BE", "shipper": None}), lan=2)[0], 1)
	la("nhân viên tiệm", _chay(_kho_web({"tu_lay": 1}), lan=2)[0], 1)

	def doi_lai(k):
		k.bang["Van Don"]["VD-9"]["kenh"] = "Khách tự lấy"
	la("đổi lại tự lấy trước khi khoá đơn", _chay(_kho_web({"tu_lay": 1}), giua=doi_lai), (0, []))


@ca("v1141 Codex #1134: đơn web từ khung chat chỉ bỏ Zalo khi tin chat đã tới khách; đang chờ thì đợi; tin chat tắt, hỏng, bị chặn, nhóm chat thì đi Zalo; không trùng hai đường")
def _hai_duong():
	bat, tat = ({"dang_giao": {"bat": b}, "goi_xe": {"bat": b}} for b in (1, 0))

	def thu(ten, muon, tin=bat, dong=None, ht=None, don=None, vd=None):
		k = _kho_web(tin=tin, vd=vd)
		_don(k, "DON-9", "P-9", "90001")
		k.bang["Vagabond Don Hop Thu"]["DON-9"].update(don or {})
		k.bang["Vagabond Hoi Thoai"]["HT-1"].update(ht or {})
		if dong:
			k.bang["Vagabond Tin Nhan"]["T-9"] = dict({"name": "T-9", "hoi_thoai": "HT-1", "khoa_gui": "td:dg:VD-9", "chieu": "Ra", "luc": GIO}, **dong)
		la(ten, (_chay(k, lan=2)[0], k.bang["Vagabond Don Web"]["DW-1"].get("vgb_zgh") or ""), muon)
	thu("tin chat tắt: đi Zalo", (1, "Da gui"), tin=tat)
	thu("chỉ tin gọi xe tắt, đơn đi BE: đi Zalo", (1, "Da gui"), tin={"dang_giao": {"bat": 1}, "goi_xe": {"bat": 0}}, vd={"kenh": "BE", "shipper": None})
	thu("tin chat bật, chưa có dòng: đợi", (0, ""))
	thu("đang gửi trong chat: đợi", (0, ""), dong={"trang_thai": "Đang gửi"})
	thu("chat đã gửi: bỏ", (0, "Bo qua"), dong={"trang_thai": "Đã gửi"})
	thu("chat đã gửi link lúc gọi xe, sau đổi người của tiệm: bỏ", (0, "Bo qua"), dong={"trang_thai": "Đã gửi", "khoa_gui": "td:gx:VD-9:bk"})
	thu("chat đã gửi rồi mới tắt tin: vẫn bỏ", (0, "Bo qua"), tin=tat, dong={"trang_thai": "Đã gửi"})
	thu("chat chưa rõ: không gửi trùng", (0, "Bo qua"), dong={"trang_thai": "Chưa rõ"})
	thu("lượt chat chết giữa chừng: không gửi trùng", (0, "Bo qua"), dong={"trang_thai": "Đang gửi", "luc": GIO - dt.timedelta(hours=1)})
	thu("kênh từ chối: đi Zalo", (1, "Da gui"), dong={"trang_thai": "Lỗi"})
	thu("bị chặn trước lúc gửi: đi Zalo", (1, "Da gui"), dong={"trang_thai": "Đã nhận", "chieu": "Nội bộ"})
	thu("nhóm chat: máy không gửi vào nhóm nên đi Zalo", (1, "Da gui"), ht={"ma_khach_kenh": "pzl_g_1"})
	thu("v1144 chat Zalo riêng: máy không gửi vào đó nên đi Zalo", (1, "Da gui"), ht={"kenh": "zalo_rieng", "chu_rieng": "chu@thu.vn"})
	thu("đơn chat đã huỷ: không gửi", (0, ""), don={"huy_luc": GIO})
	thu("huỷ khi chat tắt", (0, ""), tin=tat, don={"huy_luc": GIO})
	thu("huỷ khi chat lỗi", (0, ""), don={"huy_luc": GIO}, dong={"trang_thai": "Lỗi"})
	thu("huỷ khi là nhóm chat", (0, ""), don={"huy_luc": GIO}, ht={"ma_khach_kenh": "pzl_g_1"})
	thu("đơn Tạm khi chat tắt", (0, ""), tin=tat, don={"tam": 1})
	thu("tin chat của Vận đơn khác không tính: đợi", (0, ""), dong={"trang_thai": "Đã gửi", "khoa_gui": "td:dg:VD-99"})


@ca("v1141 Codex #1134 chiều ngược: Zalo đã gửi hay đang gửi thì cả lưới lẫn việc nền của chat không gửi thêm; Zalo lỗi thì chat vẫn gửi")
def _chat_nhin_zalo():
	from vagabond import tin_tu_dong as td
	from vagabond.khung.kiem_thu.thu_tin_giao_tu_gui_1136 import _quet, _them, _kho_giao

	for zgh, xep, con in (("Da gui", 0, False), ("Dang gui", 0, False), ("Chua ro", 0, False), ("Loi", 1, True), ("", 1, True)):
		k = _kho_giao({"dang_giao": {"bat": 1}, "goi_xe": {"bat": 1}})
		_them(k, 1)
		k.bang["Vagabond Don Web"] = {"DW-1": {"name": "DW-1", "pancake_id": "P-1", "vgb_zgh": zgh}}
		la("lưới chat khi Zalo %r" % zgh, _quet(k)[0], xep)
		with MoiTd(k):
			la("ngay trước lúc gửi khi Zalo %r" % zgh, td._con_giao("dang_giao", "VD-1", "DON-1", "td:dg:VD-1"), con)
			dung("tin Bánh sắp tới là tin khác, vẫn gửi", td._con_giao("sap_toi", "VD-1", "DON-1", "td:st:VD-1"))


@ca("v1146 Codex #1141: đơn web chờ Sales xác nhận mà chưa ghi được đơn chat thì chưa gửi link giao, giữ trống để xét lại; xác nhận xong gửi đúng một lần")
def _cho_xac_nhan():
	k = _kho_web({"vgb_cho_xn": "Cho xac nhan"})
	la("đang chờ xác nhận", (_chay(k, lan=2), k.bang["Vagabond Don Web"]["DW-1"].get("vgb_zgh") or ""), ((0, []), ""))
	k.bang["Vagabond Don Web"]["DW-1"]["vgb_cho_xn"] = "Da xac nhan"
	so, goi = _chay(k, lan=2)
	la("xác nhận xong", (so, len(goi)), (1, 1))


@ca("v1141 đổi ý giữa lúc quét và lúc gửi: huỷ đơn, rút phân công, lượt khác vừa gửi thì thôi")
def _doi_y():
	for ten, bang, ma, doi in (("huỷ đơn", "Vagabond Don Web", "DW-1", {"trang_thai": "Da huy"}), ("lượt khác đang gửi", "Vagabond Don Web", "DW-1", {"vgb_zgh": "Dang gui"}),
			("rút phân công", "Van Don", "VD-9", {"trang_thai": "Chờ giao", "shipper": None}), ("vận đơn huỷ", "Van Don", "VD-9", {"trang_thai": "Huỷ"})):
		la(ten, _chay(_kho_web(), giua=lambda k: k.bang[bang][ma].update(doi)), (0, []))


@ca("v1141 Zalo từ chối hay lỗi giữa chừng: ghi Lỗi kèm lý do, không tự gửi lại; lượt Đang gửi chết 45 phút hay mất phản hồi thì ghi Chưa rõ; mẫu đòi ô lạ thì không gọi Zalo")
def _loi():
	k = _kho_web()
	so, goi = _chay(k, tra={"error": -108, "message": "Phone number invalid"}, lan=2)
	d = k.bang["Vagabond Don Web"]["DW-1"]
	la("từ chối: gọi một lần, Lỗi", (so, len(goi), d["vgb_zgh"]), (0, 1, "Loi"))
	dung("lý do có mã", "-108" in d["vgb_zgh_loi"])
	k = _kho_web()
	so, goi = _chay(k, tra=RuntimeError("giả lập"), lan=2)
	la("nổ lúc gọi: không gửi lại", (so, len(goi), k.bang["Vagabond Don Web"]["DW-1"]["vgb_zgh"]), (0, 1, "Chua ro"))
	k = _kho_web()
	so, goi = _chay(k, tra={"error": -147}, lan=2)
	d = k.bang["Vagabond Don Web"]["DW-1"]
	la("hết hạn mức: Zalo nói rõ chưa gửi nên nhịp sau thử lại, có lý do", (so, len(goi), d["vgb_zgh"], "-147" in d["vgb_zgh_loi"]), (0, 2, "", True))
	la("hết hạn mức rồi thông: khách vẫn nhận tin", (_chay(k)[0], d["vgb_zgh"], d["vgb_zgh_loi"]), (1, "Da gui", ""))
	k = _kho_web()
	so, goi = _chay(k, tra={"error": -1}, lan=2)
	la("mất mạng không rõ đã gửi chưa: không gửi lại", (so, len(goi), k.bang["Vagabond Don Web"]["DW-1"]["vgb_zgh"]), (0, 1, "Chua ro"))
	k = _kho_web()
	k.bang["Vagabond Don Web"]["DW-2"] = dict(k.bang["Vagabond Don Web"]["DW-1"], name="DW-2", pancake_id="P-8")
	k.bang["Van Don"]["VD-8"] = dict(k.bang["Van Don"]["VD-9"], name="VD-8", pancake_id="P-8", ma_don="90002")
	la("lỗi chung thì dừng lượt, không gọi cho đơn sau", len(_chay(k, tra={"error": -147})[1]), 1)
	k = _kho_web({"vgb_zgh": "Dang gui", "vgb_zgh_luc": GIO - dt.timedelta(minutes=45)})
	la("lượt chết", (_chay(k), k.bang["Vagabond Don Web"]["DW-1"]["vgb_zgh"]), ((0, []), "Chua ro"))
	k = _kho_web({"vgb_zgh": "Dang gui", "vgb_zgh_luc": GIO - dt.timedelta(minutes=5)})
	la("đang gửi 5 phút: để yên", (_chay(k), k.bang["Vagabond Don Web"]["DW-1"]["vgb_zgh"]), ((0, []), "Dang gui"))
	k = _kho_web()
	la("ô lạ", (_chay(k, info={"ok": 1, "trang_thai": "ENABLE", "tham_so": [{"name": "o_la", "type": "STRING", "require": True}]}),
		k.bang["Vagabond Don Web"]["DW-1"]["vgb_zgh"]), ((0, []), "Loi"))


@ca("v1141 nối đủ dây: lịch 5 phút, ô dựng sau nhóm thu hộ quầy, neo đúng ô có thật")
def _day():
	import os

	from vagabond import thu_ho_quay, tin_giao_web as t, tin_xac_nhan_don as x

	goc = os.path.dirname(os.path.abspath(t.__file__))
	doc = lambda f: open(os.path.join(goc, f), encoding="utf-8").read()  # noqa: E731
	dung("lịch", '"vagabond.tin_giao_web.quet"' in doc("hooks.py"))
	tt = doc("truong_tu_them.py")
	dung("thứ tự dựng ô", tt.index("tin_giao_web.TRUONG_MOI") > tt.index("thu_ho_quay.TRUONG_MOI"))
	la("neo đơn web", t.TRUONG_MOI[t.DT][0]["insert_after"], thu_ho_quay.TRUONG_MOI[t.DT][-1]["fieldname"])
	la("neo Cài đặt", t.TRUONG_MOI["Vagabond Settings"][0]["insert_after"], x.TRUONG_MOI["Vagabond Settings"][0]["fieldname"])


@ca("v1141 QA #1128: tắt chat, Zalo mất phản hồi hay lượt gửi chết, rồi bật lại chat: chat không gửi thêm; Zalo từ chối chắc chắn thì chat gửi")
def _mat_phan_hoi():
	from vagabond import tin_tu_dong as td
	from vagabond.khung.kiem_thu.thu_tin_giao_tu_gui_1136 import _kho_giao, _quet, _them
	from vagabond.khung.kiem_thu.thu_tin_tu_dong_757 import BAY_GIO

	bat, tat = ({"dang_giao": {"bat": b}, "goi_xe": {"bat": b}} for b in (1, 0))
	for ten, tra, dau, con in (("trả -1", {"error": -1}, {}, False), ("nổ lúc gọi", RuntimeError("giả lập"), {}, False),
			("lượt treo", None, {"vgb_zgh": "Dang gui", "vgb_zgh_luc": BAY_GIO - dt.timedelta(hours=1)}, False), ("bị từ chối", {"error": -108}, {}, True)):
		k = _kho_giao(tat)
		_them(k, 1)
		k.bang["Van Don"]["VD-1"]["tag_gio"] = "%dh - %dh" % (BAY_GIO.hour, BAY_GIO.hour + 2)
		k.bang["Vagabond Don Web"] = {"DW-1": dict({"name": "DW-1", "trang_thai": "Da nhan", "tu_lay": 0, "dien_thoai": "0900000001", "snapshot": "{}",
			"pancake_id": "P-1", "pancake_display_id": "90001", "vgb_kenh": ""}, **dau)}
		_chay(k, gio=BAY_GIO, tra=tra)
		k.cd["tin_tu_dong"] = json.dumps({"tin": bat})
		la(ten + ": lưới chat", _quet(k)[0], int(con))
		with MoiTd(k):
			la(ten + ": ngay trước lúc gửi", td._con_giao("dang_giao", "VD-1", "DON-1", "td:dg:VD-1"), con)


@ca("v1247 Zalo từ chối riêng số khách thì gửi link qua WhatsApp đúng một lần; lỗi cả lượt hay Zalo mất phản hồi thì không; WhatsApp từ chối ghi Lỗi, đứt mạng ghi Chưa rõ")
def _whatsapp():
	from vagabond import whatsapp

	def thu(tra, kq):
		goi = []

		def wa(c, so, loai, gt):
			goi.append((so, loai, gt, k.bang["Vagabond Don Web"]["DW-1"]["vgb_zgh"]))
			if isinstance(kq, Exception):
				raise kq
			return kq
		k = _kho_web()
		n, z = _chay(k, tra=tra, lan=3, wa=wa)
		return n, len(z), goi, k.bang["Vagabond Don Web"]["DW-1"], k
	n, z, goi, d, k = thu({"error": -118, "message": "Zalo account not existed"}, (True, ""))
	la("một tin WhatsApp, Đã gửi", (n, z, len(goi), d["vgb_zgh"]), (1, 1, 1, "Da gui"))
	so, loai, gt, luc_goi = goi[0]
	la("số người đặt, đúng loại, còn ghi Đang gửi", (so, loai, luc_goi), ("84900000001", "dang_giao", "Dang gui"))
	la("ô điền", (gt["ten_khach"], gt["ma_don"], gt["khung_gio"], gt["ma_theo_doi"]),
		("Khách Đặt Giả", "90001", "9h - 11h, 22/12/2026", k.bang["Van Don"]["VD-9"]["ma_theo_doi"]))
	dung("ghi rõ đi WhatsApp", "đã gửi qua WhatsApp" in d["vgb_zgh_loi"])
	n, z, goi, d, _k = thu({"error": -118}, (False, "Mẫu chưa duyệt"))
	la("WhatsApp từ chối: Lỗi, không thử lại", (n, z, len(goi), d["vgb_zgh"], "WhatsApp: Mẫu chưa duyệt" in d["vgb_zgh_loi"]), (0, 1, 1, "Loi", True))
	for ten, kq in (("đứt mạng", (False, whatsapp.LOI_MANG)), ("nổ giữa chừng", RuntimeError("giả lập"))):
		n, z, goi, d, _k = thu({"error": -118}, kq)
		la("WhatsApp " + ten + ": Chưa rõ, không thử lại", (n, z, len(goi), d["vgb_zgh"]), (0, 1, 1, "Chua ro"))
	for ten, tra in (("hết hạn mức", {"error": -147}), ("Zalo mất phản hồi", {"error": -1}), ("nổ lúc gọi Zalo", RuntimeError("giả lập")), ("Zalo đã gửi", {"error": 0})):
		la(ten + ": không gọi WhatsApp", thu(tra, (True, ""))[2], [])


@ca("v1247 mẫu WhatsApp đang giao: ba ô chữ, nút mang mã theo dõi, không có giá; thiếu mã theo dõi thì không gửi; đứt mạng trả đúng câu LOI_MANG")
def _mau_wa():
	from vagabond import kenh_khach as kk, whatsapp as w

	gt = {"ten_khach": "Khách Giả", "ma_don": "90001", "khung_gio": "9h - 11h, 22/12/2026", "ma_theo_doi": "k7m2xq9pab"}
	ten, comp = kk.tham_so_wa("dang_giao", gt)
	la("mẫu và ô", (ten, [p["text"] for p in comp[0]["parameters"]]), ("vgb_dang_giao", ["Khách Giả", "90001", "9h - 11h, 22/12/2026"]))
	la("nút", (comp[1]["sub_type"], comp[1]["parameters"][0]["text"]), ("url", "k7m2xq9pab"))
	la("thiếu mã", kk.tham_so_wa("dang_giao", dict(gt, ma_theo_doi=""))[0], "")
	hong = um.Mock()
	hong.request.side_effect = OSError("giả lập đứt mạng")
	with um.patch.object(w, "requests", hong), um.patch.object(w, "frappe", um.Mock(flags={})), um.patch.object(w, "key", lambda c, o: "x"):
		la("đứt mạng", w.gui_mau({"wa_phone_id": "123456789012345"}, "84900000001", "vgb_dang_giao", None, components=comp), (False, w.LOI_MANG))


@ca("v1247 đơn Sales lên từ khung chat: chat chắc chắn không gửi được mới đi Zalo tới số người đặt, đúng một lần; chat gửi được, chờ, chưa rõ, tắt tin, huỷ, Pancake thường thì không")
def _don_chat_du_phong():
	from vagabond import tin_tu_dong as td

	bat, tat = ({"dang_giao": {"bat": b}, "goi_xe": {"bat": b}} for b in (1, 0))
	chan = {"trang_thai": "Đã nhận", "chieu": "Nội bộ"}

	def dung_kho(tin=bat, dong=None, ht=None, don=None, vd=None):
		k = _kho_web(tin=tin, vd=dict({"khach": "Khách Chat Giả", "sdt": "0900000008", "sdt_dat": "0900000007"}, **(vd or {})))
		k.bang["Vagabond Don Web"] = {}
		_don(k, "DON-9", "P-9", "CHT2612D0109", {"khung_gio": "9h - 11h"})
		k.bang["Vagabond Don Hop Thu"]["DON-9"].update(don or {})
		k.bang["Vagabond Hoi Thoai"]["HT-1"].update(ht or {})
		if dong:
			k.bang["Vagabond Tin Nhan"]["T-9"] = dict({"name": "T-9", "hoi_thoai": "HT-1", "khoa_gui": "td:dg:VD-9", "chieu": "Ra", "luc": GIO}, **dong)
		return k

	def chay(k, lan=3, tra=None, wa=None, giua=None, gio=GIO):
		import vagabond.lib as lib
		from vagabond import kenh_khach, tin_giao_web as t, zalo

		goi = []

		def gui_mau(c, so, m, data, dau):
			goi.append((so, data, dau, k.bang["Van Don"]["VD-9"].get("tg_tt")))
			if isinstance(tra, Exception):
				raise tra
			return tra or {"error": 0}

		def doc_mau(m):
			if giua:
				giua(k)
			return {"ok": 1, "trang_thai": "ENABLE", "tham_so": THAM_SO}
		with MoiTd(k), um.patch.object(frappe, "get_all", dung_cot(frappe.get_all)), um.patch.object(t, "_bay_gio", lambda: gio), um.patch.object(lib, "cfg", lambda: {t.O_MAU: "700001"}), \
				um.patch.object(zalo, "gui_mau", gui_mau), um.patch.object(zalo, "doc_mau", doc_mau), \
				um.patch.object(kenh_khach, "gui_du_phong", wa or (lambda *a: (False, "Mẫu chưa duyệt"))):
			return sum(t.quet() for _ in range(lan)), goi, k.bang["Van Don"]["VD-9"].get("tg_tt") or ""

	k = dung_kho(dong=chan)
	n, goi, tt = chay(k)
	la("khung chat hết hạn: một tin", (n, len(goi), tt), (1, 1, "Da gui"))
	so, d, dau, luc_goi = goi[0]
	la("số người đặt, không phải số người nhận", (so, dau, luc_goi), ("84900000007", "vgb-gh-VD-9", "Dang gui"))
	la("ô mẫu", (d["ten_khach"], d["ma_don"], d["khung_gio"], d["ma_theo_doi"]),
		("Khách Chat Giả", "CHT2612D0109", "9h - 11h, 22/12/2026", k.bang["Van Don"]["VD-9"]["ma_theo_doi"]))
	ghi = [x["noi_dung"] for x in k.bang["Vagabond Tin Nhan"].values() if x.get("khoa_gui") == "td:zl:VD-9"]
	la("Sales thấy một dòng trong khung chat", (len(ghi), "qua Zalo" in ghi[0]), (1, True))
	with MoiTd(k):
		la("sau đó đổi sang gọi xe: chat không gửi thêm", td._con_giao("dang_giao", "VD-9", "DON-9", "td:dg:VD-9"), False)

	def gui(ten, **o):
		n, goi, tt = chay(dung_kho(**o))
		la(ten, (n, len(goi), tt), (1, 1, "Da gui"))

	def khong(ten, muon="", lan=3, giua=None, **o):
		n, goi, tt = chay(dung_kho(**o), giua=giua, lan=lan)
		la(ten, (n, goi, tt), (0, [], muon))
	gui("kênh từ chối", dong={"trang_thai": "Lỗi"})
	gui("nhóm chat", ht={"ma_khach_kenh": "pzl_g_1"})
	gui("đơn không gắn khung chat", don={"hoi_thoai": ""})
	gui("đơn không có mã Pancake", dong=chan, vd={"pancake_id": "", "ma_don": "CHT2612D0109"})
	khong("chat chưa tới lượt: đợi")
	khong("chat đã gửi", dong={"trang_thai": "Đã gửi"})
	khong("chat đang gửi", dong={"trang_thai": "Đang gửi"})
	khong("chat chưa rõ", dong={"trang_thai": "Chưa rõ"})
	khong("tắt tin ở Cài đặt trợ lý", tin=tat, dong=chan)
	khong("đơn huỷ", dong=chan, don={"huy_luc": GIO})
	khong("đơn Tạm", dong=chan, don={"tam": 1})
	khong("chưa phân công", dong=chan, vd={"trang_thai": "Chờ giao", "shipper": None})
	khong("xe chở ra quầy", dong=chan, vd={"diem_pickup": "Q3"})
	khong("thiếu số người đặt, chỉ có số người nhận", "Bo qua", dong=chan, vd={"sdt_dat": ""})
	khong("đơn chat hẹn 14h dù Vận đơn ghi 9h: chưa tới lượt", dong=chan, don={"du_lieu": json.dumps({"khung_gio": "14h - 16h"})})
	khong("Vận đơn ghi 9h, đơn chat hẹn 14h, chat chưa có dòng: đợi", don={"du_lieu": json.dumps({"khung_gio": "14h - 16h"})})
	khong("huỷ ngay trước lúc gửi", dong=chan, giua=lambda k: k.bang["Vagabond Don Hop Thu"]["DON-9"].update(huy_luc=GIO))
	khong("rút phân công ngay trước lúc gửi", dong=chan, giua=lambda k: k.bang["Van Don"]["VD-9"].update(shipper=None))
	khong("lượt khác vừa gửi", "Dang gui", lan=1, dong=chan, giua=lambda k: k.bang["Van Don"]["VD-9"].update(tg_tt="Dang gui", tg_luc=GIO))
	la("22h thì Zalo không nhận tin mẫu", chay(dung_kho(dong=chan, don={"du_lieu": json.dumps({"khung_gio": "21h - 23h"})}), gio=GIO.replace(hour=22))[:2], (0, []))
	k = dung_kho(dong=chan)
	k.bang["Vagabond Don Hop Thu"] = {}
	la("đơn Pancake không từ khung chat (anh chốt 28/12)", chay(k)[:2], (0, []))
	for ten, o in (("đơn web chờ Sales xác nhận", {"vgb_cho_xn": "Cho xac nhan"}), ("đơn web đã báo Lỗi", {"vgb_zgh": "Loi"}), ("đơn web đã huỷ", {"trang_thai": "Da huy"})):
		k = dung_kho(dong=chan)
		k.bang["Vagabond Don Web"] = _kho_web(o).bang["Vagabond Don Web"]
		la(ten + ": đường đơn web lo, không đi vòng qua đơn chat", chay(k)[:2], (0, []))
	for ten, tra, wa, muon in (("mất phản hồi", {"error": -1}, None, (0, 1, "Chua ro")), ("nổ lúc gọi", RuntimeError("giả lập"), None, (0, 1, "Chua ro")),
			("hết hạn mức: nhịp sau thử lại", {"error": -147}, None, (0, 3, "")), ("không dùng Zalo, WhatsApp gửi được", {"error": -118}, lambda *a: (True, ""), (1, 1, "Da gui")),
			("cả hai từ chối", {"error": -118}, None, (0, 1, "Loi"))):
		k = dung_kho(dong=chan)
		n, goi, tt = chay(k, tra=tra, wa=wa)
		la(ten, (n, len(goi), tt), muon)
	k = dung_kho(vd={"tg_tt": "Dang gui", "tg_luc": GIO - dt.timedelta(minutes=45)}, dong=chan)
	la("lượt chết giữa chừng: Chưa rõ, không gửi lại", chay(k), (0, [], "Chua ro"))


@ca("v1247 chat nhìn dấu Zalo trên Vận đơn: đã gửi, đang gửi, chưa rõ thì lưới chat và việc nền đều thôi; Lỗi thì chat vẫn gửi")
def _chat_nhin_van_don():
	from vagabond import tin_tu_dong as td
	from vagabond.khung.kiem_thu.thu_tin_giao_tu_gui_1136 import _kho_giao, _quet, _them

	for tg, xep in (("Da gui", 0), ("Dang gui", 0), ("Chua ro", 0), ("Loi", 1), ("", 1)):
		k = _kho_giao({"dang_giao": {"bat": 1}, "goi_xe": {"bat": 1}})
		_them(k, 1, tg_tt=tg)
		la("lưới chat khi %r" % tg, _quet(k)[0], xep)
		with MoiTd(k):
			la("ngay trước lúc gửi khi %r" % tg, td._con_giao("dang_giao", "VD-1", "DON-1", "td:dg:VD-1"), bool(xep))


@ca("v1247 đơn web lên từ form trong khung chat đi Zalo: nút mang mã theo dõi của Vận đơn, không phải mã trang đơn hàng (trang đó có giá tiền)")
def _nut_don_web_tu_chat():
	k = _kho_web(tin={"dang_giao": {"bat": 1}})
	_don(k, "DON-9", "P-9", "CHT2612D0109", {"khung_gio": "9h - 11h"})
	k.bang["Vagabond Tin Nhan"]["T-9"] = {"name": "T-9", "hoi_thoai": "HT-1", "khoa_gui": "td:dg:VD-9", "chieu": "Nội bộ", "luc": GIO, "trang_thai": "Đã nhận"}
	n, goi = _chay(k)
	ma = goi[0][2]["ma_theo_doi"]
	la("mã theo dõi", (n, ma, len(ma)), (1, k.bang["Van Don"]["VD-9"]["ma_theo_doi"], 10))
