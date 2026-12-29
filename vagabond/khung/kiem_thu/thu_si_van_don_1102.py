# -*- coding: utf-8 -*-
"""v1102: đơn sỉ web có vận đơn, phân công ngay ở màn Đơn hàng.

Anh Việt 27/12/2026: "Xem phần đơn sỉ không qua vận đơn". Phần thuần ở đây; ghi thật trên
ERPNext ở kiem_that/thu_si_van_don_1102.py; ba màn chạy thật trong hanh_vi/ (banh_si_630.mjs,
banh_si_app_630.js, mot_man_don_hang_1090.js).
"""

import sys
import types

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la, nem

gia_lap()
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si, si_van_don as sv, so_don_thuan as t  # noqa: E402


@ca("v1102 nơi giao khách sỉ gửi: gọn chữ, số +84 về 0; trang cũ không gửi thì rỗng; địa chỉ quá ngắn, số sai bị chặn")
def _chuan():
	la("gọn", sv.chuan_giao({"dia_chi": "  12   Đường Thử, Phường Mẫu ", "nguoi_nhan": " Quầy  bar ", "sdt_nhan": "+84 900 000 110"}),
		{"dia_chi": "12 Đường Thử, Phường Mẫu", "nguoi_nhan": "Quầy bar", "sdt_nhan": "0900000110"})
	la("trang cũ, ô trống, sai dạng", [sv.chuan_giao(x) for x in (None, {}, {"dia_chi": "  "}, "x", {"nguoi_nhan": "A"})], [{}] * 5)
	# v1188: ô Phường giao tách riêng, máy chủ ghép tên phường; mã lạ bỏ qua; đã ghi phường thì không ghép hai lần.
	la("có mã phường", sv.chuan_giao({"dia_chi": "12 Đường Thử", "phuong": "84_VN12901"}), {"dia_chi": "12 Đường Thử, Phường Sài Gòn", "nguoi_nhan": "", "sdt_nhan": "", "phuong": "Phường Sài Gòn"})
	la("mã lạ, ghi sẵn phường, số nhà ngắn", [sv.chuan_giao({"dia_chi": a, "phuong": b})["dia_chi"] for a, b in (("12 Đường Thử", "x"), ("12 Đường Thử, P. Sài Gòn", "84_VN12901"), ("5 D2", "84_VN12901"))],
		["12 Đường Thử", "12 Đường Thử, P. Sài Gòn", "5 D2, Phường Sài Gòn"])
	nem("chỉ chọn phường, số nhà cụt", lambda: sv.chuan_giao({"dia_chi": "12", "phuong": "84_VN12901"}), ValueError)
	nem("ghép xong quá dài", lambda: sv.chuan_giao({"dia_chi": "a" * 495, "phuong": "84_VN12901"}), ValueError)
	from vagabond.phuong_giao import tach_dia_chi

	la("tách địa chỉ đã lưu", [tach_dia_chi(x) for x in ("12 Đường Thử, Phường Sài Gòn, TP. Hồ Chí Minh", "9 Tân Sơn, Phường Tân Sơn", "5 Đường Thử, Quận 7, Phường Tân Mỹ")],
		[("12 Đường Thử", "84_VN12901"), ("9 Tân Sơn", "84_VN12961"), ("5 Đường Thử, Quận 7", "84_VN12920")])
	# Codex #1199: quận viết tắt hay viết trống thì phường trong dòng là phường CŨ, không gán mã phường mới trùng tên.
	for x in ("5 Đường Thử, Phường Tân Phú, Q.7, TP.HCM", "5 Đường Thử, P. Tân Phú, Q7", "5 Đường Thử, Phường Tân Phú, q 7, TP. Hồ Chí Minh", "5 Đường Thử, Q.7, Phường Tân Phú, TP.HCM",
			"5 Đường Thử, Q.7, Phường Tân Phú", "5 Đường Thử, Phường Tân Phú, Tân Phú, TP.HCM", "5 Đường Thử, Phường Tân Phú, Thủ Đức", "5 Đường Thử, P. Tân Phú, Q. Tân Phú", "5 Đường Thử, P. Tân Phú, D7, HCMC"):
		la("giữ nguyên: " + x, tach_dia_chi(x), (x, ""))
	la("quận khớp phường nối cuối dòng", tach_dia_chi("5 Đường Thử, Q.7, Phường Tân Mỹ")[1] != "", True)
	la("không chắc thì giữ nguyên cả dòng", [tach_dia_chi(x) for x in ("5 Đường Thử, Phường Tân Phú, Quận 7", "12 Đường Thử, Phường Mẫu", "Phường Sài Gòn", None)],
		[("5 Đường Thử, Phường Tân Phú, Quận 7", ""), ("12 Đường Thử, Phường Mẫu", ""), ("Phường Sài Gòn", ""), ("", "")])
	nem("quá ngắn", lambda: sv.chuan_giao({"dia_chi": "Q1"}), ValueError)
	nem("quá dài", lambda: sv.chuan_giao({"dia_chi": "a" * 501}), ValueError)
	nem("số sai", lambda: sv.chuan_giao({"dia_chi": "12 Đường Thử", "sdt_nhan": "123"}), ValueError)


@ca("v1102 đơn sỉ mang nơi giao khi khách gửi; trang cũ không gửi thì đơn vẫn đặt được như trước")
def _don():
	gia = {"M1": {"ten": "Bánh Thử", "gia": 27000, "dvt": "Cái"}}
	raw = {"ngay": "2026-12-18", "dong": [{"ma": "M1", "sl": 3}]}
	la("trang cũ", "giao" in banh_si.chuan_don(raw, gia, "2026-12-10"), False)
	la("trang mới", banh_si.chuan_don(dict(raw, giao={"dia_chi": "12 Đường Thử"}), gia, "2026-12-10")["giao"],
		{"dia_chi": "12 Đường Thử", "nguoi_nhan": "", "sdt_nhan": ""})


@ca("v1102 khi nào máy lập, đổi ngày, huỷ vận đơn: chỉ đơn đã chốt ngày và đủ điều kiện tiền; đơn đã giao không đụng; Sales tự huỷ thì không tự lập lại")
def _viec():
	def v(lich, tt, vd=None, ngay="2026-12-18"):
		return sv.viec_dong_bo({"lich": lich, "trang_thai": tt, "ngay_hen": ngay}, vd)

	def vd(tt="Chờ giao", ngay="2026-12-18"):
		return {"trang_thai": tt, "ngay_giao": ngay}

	la("đủ điều kiện thì lập", v("da_chot", "cho_giao"), "lap")
	la("chưa đủ thì chưa lập", [v(a, b) for a, b in (("cho_xep", "cho_giao"), ("cho_khach", "cho_giao"), ("da_chot", "cho_tt"),
		("da_chot", "da_giao"), ("da_chot", "da_huy"))], [""] * 5)
	la("có rồi, không đổi gì", v("da_chot", "cho_giao", vd()), "")
	la("dời ngày", v("da_chot", "cho_giao", vd(ngay="2026-12-17")), "ngay")
	la("đơn huỷ", v("da_chot", "da_huy", vd("Đang giao")), "huy")
	la("đang giao mà khách chưa đồng ý ngày mới, hoặc tiền bị rút: tạm dừng", [v(a, b, vd("Đang giao", "2026-12-17")) for a, b in (
		("cho_khach", "cho_giao"), ("cho_xep", "cho_giao"), ("da_chot", "cho_tt"))], ["dung"] * 3)
	la("có hoá đơn, bánh đang trên đường: không dừng", v("da_chot", "da_giao", vd("Đang giao")), "")
	dung = dict(vd("Huỷ"), ly_do_loi=sv.TAM_DUNG)
	la("tạm dừng: chờ thì giữ, đủ điều kiện thì tự mở, đơn huỷ thì thôi", [v("cho_khach", "cho_giao", dung), v("da_chot", "cho_tt", dung),
		v("da_chot", "cho_giao", dung), v("da_chot", "da_giao", dung), v("da_chot", "da_huy", dung)], ["", "", "mo_lai", "mo_lai", ""])
	la("đã giao thì để yên, dù dời ngày hay huỷ", [v("da_chot", x, vd("Đã giao", "2026-12-17")) for x in ("cho_giao", "da_huy", "da_giao")], [""] * 3)
	la("Sales tự huỷ vận đơn: máy không tự mở lại", v("da_chot", "cho_giao", vd("Huỷ")), "")


def _si(ten, tt="cho_giao", **k):
	return dict({"nguon": "si", "ma": "BSI" + ten, "mo": ten, "tt": tt, "nhan_tt": "Chờ giao", "khach": "Quán Thử", "gio": "", "dia_chi": "", "sdt": ""}, **k)


def _vd(ten, tt, nhan):
	return {"name": "VD-" + ten, "don_si": ten, "dong": _si(ten, tt, nhan_tt=nhan, vd="VD-" + ten, vdo={"name": "VD-" + ten, "trang_thai": nhan},
		dia_chi="12 Đường Thử", sdt="0900000110")}


@ca("v1102 màn Đơn hàng ghép vận đơn vào đúng đơn sỉ, không ra hai dòng; giao rồi chưa xuất hoá đơn thì vào Cần xử lý; xuất hoá đơn trước khi tới quán thì vẫn theo người giao")
def _gop():
	def mot(don, *vd):
		ra = t.gop_si([don], list(vd))
		la("một dòng", len(ra), 1)
		return ra[0]

	r = mot(_si("S1"), _vd("S1", "cho_giao", "Chờ giao"))
	la("mang vận đơn và địa chỉ", (r["ma"], r["vd"], r["vdo"]["name"], r["dia_chi"], r["sdt"], r["tt"]),
		("BSIS1", "VD-S1", "VD-S1", "12 Đường Thử", "0900000110", "cho_giao"))
	r = mot(_si("S1"), _vd("S1", "da_giao", "Đã giao"))
	la("giao rồi, chưa hoá đơn", (r["tt"], r["nhan_tt"], r["cho_hoa_don"], t.nhom_viec(r)), ("can_xu", "Đã giao, chưa xuất hoá đơn", 1, "xu"))
	r = mot(_si("S1", "da_giao"), _vd("S1", "da_giao", "Đã giao"))
	la("giao rồi, có hoá đơn", (r["tt"], r.get("cho_hoa_don"), t.nhom_viec(r)), ("da_giao", None, "xong"))
	r = mot(_si("S1", "da_giao"), _vd("S1", "cho_giao", "Chờ giao"))
	la("có hoá đơn, bánh chưa tới quán: vẫn cần phân công", t.nhom_viec(r), "gan")
	r = mot(_si("S1", "da_huy"), _vd("S1", "cho_giao", "Chờ giao"))
	la("đơn huỷ giữ Đã huỷ", (r["tt"], r.get("vd")), ("da_huy", None))
	r = mot(_si("S1"), _vd("S1", "da_huy", "Huỷ"))
	la("vận đơn Sales huỷ: đơn về Cần phân công, không thành đơn huỷ", (r["tt"], r.get("vdo")), ("cho_giao", None))
	r = mot(_si("S1", "da_giao", chua_toi=1), _vd("S1", "da_huy", "Huỷ"))
	la("có hoá đơn, vận đơn bị huỷ: bánh chưa tới quán, phân công lại", (r["tt"], r["nhan_tt"], t.nhom_viec(r)), ("cho_giao", "Chờ giao", "gan"))
	la("đơn cũ có hoá đơn, chưa từng có vận đơn: vẫn xong", t.nhom_viec(mot(_si("S1", "da_giao"))), "xong")
	r = mot(_si("S1"), _vd("S1", "can_xu", "Không giao được"))
	la("không giao được", (r["tt"], t.nhom_viec(r)), ("can_xu", "xu"))
	ra = t.gop_si([], [_vd("S9", "cho_giao", "Chờ giao")])
	la("người xem không có quyền đơn sỉ vẫn thấy vận đơn, không mất", [x["vd"] for x in ra], ["VD-S9"])
	la("không có gì", t.gop_si(None, None), [])
