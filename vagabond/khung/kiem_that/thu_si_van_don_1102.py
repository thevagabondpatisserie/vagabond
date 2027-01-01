"""v1102 ca TÍCH HỢP: đơn sỉ web sinh đúng một vận đơn, địa chỉ quán lưu một lần.

Khách, món, đơn, địa chỉ đều GIẢ, dựng qua đúng cửa của app; mọi thứ lùi về điểm lưu. Hàm nhịp
quet() đọc toàn hệ thống nên ca không gọi, chỉ gọi dong_bo trên đơn của ca.
"""

from unittest import mock

import frappe
from frappe.utils import add_days, flt, today

from vagabond import banh_si as bs, si_van_don as sv, so_don, van_don
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _chot, _lap, _nen
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _la_nguoi, _nguoi

DC = "12 Đường Thử, Phường Mẫu"


def _ds(so):
	return frappe.get_all("Van Don", filters={"don_si": so.name}, fields=["name", "ma_don", "khach", "ngay_giao", "trang_thai", "kenh",
		"shipper", "dia_chi", "sdt", "nguoi_nhan", "tien_thu_ho", "hoa_don", "pancake_id", "chuyen"])


def _ngay(n):
	return str(add_days(today(), n))


def _nem(nhan, ham, chua):
	try:
		ham()
	except frappe.ValidationError as e:
		frappe.local.message_log = []
		return dung(nhan + ": " + str(e), chua in str(e))
	dung(nhan + ": phải bị chặn", False)


@ca("v1102 thật: chốt ngày thì đơn sỉ công nợ có đúng một vận đơn; chạy lại không sinh đôi; dời ngày, giao, xuất hoá đơn không lẫn nhau")
def _tron_vong():
	cty, ma, kho, kh = _nen(1, "Khách sỉ kiểm 1102 A")
	frappe.db.set_value("Customer", kh.name, "vgb_si_sdt", "0900000110")
	so = _lap(kh, ma, 3)
	if not so:
		return
	la("chưa chốt ngày: chưa có vận đơn", (khong_nem("đồng bộ", lambda: sv.dong_bo(so.name))["name"], _ds(so)), ("", []))
	_nem("bấm phân công khi chưa chốt ngày", lambda: sv.lap(so.name), "chưa chốt ngày giao")
	_chot(so)
	ds = _ds(so)
	la("một vận đơn", len(ds), 1)
	if len(ds) != 1:
		return
	v = ds[0]
	la("đúng đơn, đúng ngày, không thu hộ, không nối hoá đơn", (v.ma_don, v.khach, str(v.ngay_giao), v.trang_thai, flt(v.tien_thu_ho), v.hoa_don or "",
		v.pancake_id or "", v.dia_chi or "", v.sdt), (so.vgb_si_ma, "Khách sỉ kiểm 1102 A", _ngay(3), "Chờ giao", 0.0, "", "", "", "0900000110"))
	la("đủ món", [(m.ma_hang, flt(m.so_luong)) for m in frappe.get_all("Van Don Mon", filters={"parent": v.name}, fields=["ma_hang", "so_luong"])], [(ma, 3.0)])
	khong_nem("chạy lại", lambda: (sv.dong_bo(so.name), sv.lap(so.name), _chot(so)))
	la("vẫn một vận đơn", [x.name for x in _ds(so)], [v.name])

	giao, sales = _nguoi("Shipper"), _nguoi("Sales User")

	def dong(n):
		return [r for r in khong_nem("màn Đơn hàng Madeleine", lambda: so_don.danh_sach(_ngay(n), _ngay(n)))["rows"] if so.name == r.get("mo") or r.get("vd") == v.name]

	def sales_lam():
		r = dong(3)
		la("màn Đơn hàng Madeleine: một dòng, cần phân công, có vận đơn", [(x["nguon"], x["nhom"], x["vd"]) for x in r], [("si", "gan", v.name)])
		khong_nem("phân công", lambda: van_don.gan_shipper(v.name, giao))
		la("phân công xong", [x["nhom"] for x in dong(3)], ["dang"])

	_la_nguoi(sales, sales_lam)
	_la_nguoi(giao, lambda: la("nhân viên giao hàng thấy đơn của mình", [d["name"] for d in van_don.danh_sach(_ngay(3))], [v.name]))
	_la_nguoi(giao, lambda: _nem("nhân viên giao hàng không lập được vận đơn đơn sỉ", lambda: sv.lap(so.name), "mở cho Sales"))

	# Khách đã đồng ý trước ngày này nên đơn vẫn là đã chốt; chưa đồng ý thì xem ca _cho_khach.
	frappe.db.set_value("Sales Order", so.name, "vgb_si_ngay_dong_y", _ngay(4))
	khong_nem("dời ngày", lambda: bs.xep_lich(so.name, _ngay(4)))
	v4 = _ds(so)[0]
	la("vận đơn đổi ngày, giữ người giao", (str(v4.ngay_giao), v4.shipper, len(_ds(so))), (_ngay(4), giao, 1))
	khong_nem("dời lại", lambda: _chot(so))

	khong_nem("giao xong", lambda: van_don.giao_xong(v.name))
	la("giao xong không tự sinh phiếu giao, hoá đơn", (frappe.db.count("Delivery Note Item", {"against_sales_order": so.name}),
		frappe.db.count("Sales Invoice Item", {"sales_order": so.name}), bs.tom_tat(so.name)["trang_thai"]), (0, 0, "cho_giao"))
	la("nhắc còn thiếu hoá đơn", [(x["nhom"], x.get("cho_hoa_don")) for x in dong(3)], [("xu", 1)])
	kq = khong_nem("xuất hoá đơn", lambda: bs.giao_hang(so.name, kho))
	if not kq:
		return
	_DA_TAO.extend([("Delivery Note", kq["phieu_giao"]), ("Sales Invoice", kq["hoa_don"])])
	la("có hoá đơn thì xong", [x["nhom"] for x in dong(3)], ["xong"])
	khong_nem("đồng bộ sau khi giao", lambda: sv.dong_bo(so.name))
	la("vận đơn đã giao giữ nguyên", [(x.name, x.trang_thai) for x in _ds(so)], [(v.name, "Đã giao")])


@ca("v1102 thật: dời đơn đang giao sang ngày khách chưa đồng ý thì không ai giao, phân công, gọi xe được; khách đồng ý thì tự mở lại đúng ngày mới")
def _cho_khach():
	cty, ma, kho, kh = _nen(1, "Khách sỉ kiểm 1102 E")
	so = _lap(kh, ma, 3)
	if not so:
		return
	_chot(so)
	v = _ds(so)[0]
	giao = _nguoi("Shipper")
	khong_nem("phân công", lambda: van_don.gan_shipper(v.name, giao))
	# Ngày khách muốn khác ngày Sales chốt: đơn chờ khách đồng ý.
	kq = khong_nem("dời sang ngày khác", lambda: bs.xep_lich(so.name, _ngay(5)))
	la("chờ khách, vận đơn tạm dừng", (bs.tom_tat(so.name)["lich"], _ds(so)[0].trang_thai), ("cho_khach", "Huỷ"))
	dung("nhắc Sales báo người giao", "báo lại để dừng giao" in (kq or {}).get("nhac", ""))
	_la_nguoi(giao, lambda: _nem("người giao không hoàn tất được", lambda: van_don.giao_xong(v.name), "trạng thái Huỷ"))
	_nem("không phân công được", lambda: van_don.gan_shipper(v.name, giao), "không đổi người giao được")
	_nem("không gọi xe được", lambda: van_don.book_xe(v.name, "Ahamove"), "không gọi xe được")
	_nem("không báo giao lỗi được", lambda: van_don.giao_loi(v.name, "thử"), "không báo giao lỗi được")
	_nem("bấm Phân công cũng không mở được", lambda: sv.lap(so.name), "chờ khách đồng ý")
	khong_nem("nhịp chạy lại", lambda: sv.dong_bo(so.name))
	la("vẫn tạm dừng, màn đơn sỉ nói rõ", (_ds(so)[0].trang_thai, sv.cua_don(so.name)["nhan"]), ("Huỷ", "Tạm dừng tới khi đơn đủ điều kiện giao"))
	frappe.db.set_value("Sales Order", so.name, "vgb_si_ngay_dong_y", _ngay(5))
	khong_nem("khách đồng ý", lambda: sv.dong_bo(so.name))
	x = _ds(so)
	la("tự mở lại đúng ngày mới, chờ phân công", [(a.name, a.trang_thai, str(a.ngay_giao), a.shipper or "") for a in x], [(v.name, "Chờ giao", _ngay(5), "")])


@ca("v1102 thật: xuất hoá đơn lúc bánh rời kho rồi huỷ vận đơn: đơn vẫn Cần phân công và phân công lại được")
def _hoa_don_truoc():
	cty, ma, kho, kh = _nen(1, "Khách sỉ kiểm 1102 F")
	so = _lap(kh, ma, 3)
	if not so:
		return
	_chot(so)
	v = _ds(so)[0]
	kq = khong_nem("xuất hoá đơn", lambda: bs.giao_hang(so.name, kho))
	if not kq:
		return
	_DA_TAO.extend([("Delivery Note", kq["phieu_giao"]), ("Sales Invoice", kq["hoa_don"])])

	def nhom():
		return [r["nhom"] for r in khong_nem("màn Đơn hàng Madeleine", lambda: so_don.danh_sach(_ngay(3), _ngay(3)))["rows"] if r.get("mo") == so.name]

	khong_nem("đồng bộ", lambda: sv.dong_bo(so.name))
	la("có hoá đơn, bánh chưa tới: không bị dừng", (_ds(so)[0].trang_thai, nhom()), ("Chờ giao", ["gan"]))
	frappe.db.set_value("Van Don", v.name, {"booking_id": "KT1102F", "kenh": "Ahamove"})
	khong_nem("Sales huỷ vận đơn", lambda: van_don.huy_van_don(v.name))
	la("vẫn cần phân công", nhom(), ["gan"])
	khong_nem("bấm Phân công", lambda: sv.lap(so.name))
	la("mở lại, gỡ chuyến xe cũ", [(a.name, a.trang_thai) for a in _ds(so)] + [frappe.db.get_value("Van Don", v.name, "booking_id") or ""],
		[(v.name, "Chờ giao"), ""])
	khong_nem("giao xong", lambda: van_don.giao_xong(v.name))
	la("xong", nhom(), ["xong"])


@ca("v1102 thật: trả trước chưa đủ tiền thì chưa có vận đơn; huỷ đơn thì vận đơn huỷ; Sales tự huỷ vận đơn thì máy không mở lại, bấm Phân công mới mở")
def _tien_huy():
	cty, ma, kho, kh = _nen(0, "Khách sỉ kiểm 1102 B")
	tt = _lap(kh, ma, 2)
	if not tt:
		return
	_chot(tt)
	la("trả trước, chưa có tiền", (bs.tom_tat(tt.name)["trang_thai"], _ds(tt)), ("cho_tt", []))
	_nem("bấm phân công khi chưa đủ tiền", lambda: sv.lap(tt.name), "chưa nhận đủ tiền")

	frappe.db.set_value("Customer", kh.name, "vgb_si_cuoi_ky", 1)
	kh.vgb_si_cuoi_ky = 1
	so = _lap(kh, ma, 1)
	_chot(so)
	v = _ds(so)[0]
	frappe.db.set_value("Van Don", v.name, "trang_thai", "Huỷ")
	khong_nem("nhịp chạy lại", lambda: sv.dong_bo(so.name))
	la("máy không tự mở lại", _ds(so)[0].trang_thai, "Huỷ")
	khong_nem("Sales bấm phân công", lambda: sv.lap(so.name))
	la("mở lại chính vận đơn đó", [(x.name, x.trang_thai) for x in _ds(so)], [(v.name, "Chờ giao")])
	frappe.db.set_value("Van Don", v.name, {"booking_id": "KT1102", "kenh": "Ahamove"})
	kq = khong_nem("huỷ đơn", lambda: bs.huy_don(so.name, "Quán báo nghỉ ngày đó"))
	la("vận đơn huỷ theo", _ds(so)[0].trang_thai, "Huỷ")
	dung("nhắc huỷ chuyến xe đã gọi", "Đã gọi xe Ahamove" in (kq or {}).get("nhac", ""))
	_nem("đơn đã huỷ không phân công được", lambda: sv.lap(so.name), "đã huỷ")


@ca("v1102 thật: quán điền địa chỉ lúc đặt thì vào sổ và vào đơn, lần sau tự điền; Sales đổi thì vận đơn đổi theo; địa chỉ của quán khác bị chặn")
def _dia_chi():
	cty, ma, kho, kh = _nen(1, "Khách sỉ kiểm 1102 C")
	from vagabond.so_dia_chi import DT_DC

	def dat(giao, lan):
		du = {"ngay": _ngay(3), "dong": [{"ma": ma, "sl": 1}]}
		if giao is not None:
			du["giao"] = giao
		# Chỉ giả phiên đăng nhập của khách và tin Zalo; cả đường đặt chạy thật.
		with mock.patch.object(bs, "_khach_phien", lambda: (kh, "")), mock.patch.object(bs, "_bao_don_moi", lambda *a: None):
			r = khong_nem("khách đặt", lambda: bs.dat(du, "11111111-1111-4111-8111-%012d" % lan))
		so = frappe.get_doc("Sales Order", frappe.db.get_value("Sales Order", {"vgb_si_ma": r["ma"]}, "name"))
		_DA_TAO.append(("Sales Order", so.name))
		return so

	so = dat({"dia_chi": DC, "nguoi_nhan": "Quầy bar", "sdt_nhan": "0900 000 111"}, 1)
	la("vào sổ của quán", [(a.dia_chi, a.nguoi_nhan, a.sdt_nhan, a.mac_dinh, a.phuong) for a in frappe.get_all(DT_DC, filters={"khach": kh.name},
		fields=["dia_chi", "nguoi_nhan", "sdt_nhan", "mac_dinh", "phuong"])], [(DC, "Quầy bar", "0900000111", 1, "Phường Mẫu")])
	la("lần sau tự điền; phường không có trong bảng thì giữ cả dòng", sv.giao_mac_dinh(kh.name), {"dia_chi": DC, "nguoi_nhan": "Quầy bar", "sdt_nhan": "0900000111", "duong": DC, "phuong_ma": ""})
	_chot(so)
	v = _ds(so)[0]
	la("vận đơn đủ nơi giao", (v.dia_chi, v.nguoi_nhan, v.sdt), (DC, "Quầy bar", "0900000111"))
	hai = dat({"dia_chi": "12 duong thu, phuong mau", "nguoi_nhan": "", "sdt_nhan": ""}, 2)
	la("cùng địa chỉ gõ khác dấu: không thêm dòng; quán xoá người nhận thì xoá theo", [(a.dia_chi, a.nguoi_nhan or "", a.so_lan) for a in frappe.get_all(DT_DC,
		filters={"khach": kh.name}, fields=["dia_chi", "nguoi_nhan", "so_lan"])], [(DC, "", 2)])
	la("trang cũ không gửi địa chỉ thì lấy theo sổ", sv.giao_cua_don(kh.name, sv._du_lieu(dat(None, 3).name))["dia_chi"], DC)

	moi = sv.nho_dia_chi(kh.name, {"dia_chi": "34 Đường Mới, Phường Hai"})
	la("một địa chỉ mặc định", frappe.db.count(DT_DC, {"khach": kh.name, "mac_dinh": 1}), 1)
	la("đổi mặc định không đổi đơn đã đặt", sv.giao_cua_don(kh.name, sv._du_lieu(so.name))["dia_chi"], DC)
	sales = _nguoi("Sales User")
	_la_nguoi(sales, lambda: khong_nem("Sales đổi nơi giao", lambda: sv.dat_dia_chi(so.name, moi.name)))
	la("vận đơn và đơn đổi theo", (_ds(so)[0].dia_chi, sv.giao_cua_don(kh.name, sv._du_lieu(so.name))["dia_chi"]), ("34 Đường Mới, Phường Hai",) * 2)
	la("màn Đơn sỉ web thấy nơi giao và vận đơn", (lambda x: (x["giao"]["dia_chi"], x["van_don"]["name"]))(bs.xem_don(so.name)), ("34 Đường Mới, Phường Hai", v.name))
	from vagabond.khung.kiem_that.thu_banh_si_630 import _khach

	la_khach = _khach("Khách sỉ kiểm 1102 D", 1)
	la_dc = sv.nho_dia_chi(la_khach.name, {"dia_chi": "56 Đường Người Khác"})
	_nem("địa chỉ của quán khác", lambda: sv.dat_dia_chi(so.name, la_dc.name), "không thuộc quán")
	la("chưa đổi gì", _ds(so)[0].dia_chi, "34 Đường Mới, Phường Hai")
	dat_boi = {"nguoi_dat": {"sdt": "0900000222", "ten": "Người đặt thử"}}
	la("gọi ai khi tới nơi: người nhận, rồi người đặt đơn", [sv._o_noi_giao(kh.name, g, dat_boi)["sdt"] for g in ({"sdt_nhan": "0900000333"}, {})],
		["0900000333", "0900000222"])
	bep = _nguoi("Manufacturing User")
	_la_nguoi(bep, lambda: _nem("Bếp không đổi được địa chỉ", lambda: sv.dat_dia_chi(so.name, moi.name), "mở cho Sales"))
	la("đơn thứ hai giữ địa chỉ của nó", sv.giao_cua_don(kh.name, sv._du_lieu(hai.name))["dia_chi"], DC)
	# v1188: ô Phường giao tách riêng. Tên phường vào địa chỉ đơn, vận đơn và sổ địa chỉ; lần sau điền lại đúng hai ô;
	# gửi lại đúng dòng đã lưu thì sổ không thêm dòng.
	ba = dat({"dia_chi": "78 Đường Thử", "phuong": "84_VN12901", "nguoi_nhan": "", "sdt_nhan": ""}, 4)
	moi_dc = "78 Đường Thử, Phường Sài Gòn"
	la("đơn mang phường đã chọn", [sv.giao_cua_don(kh.name, sv._du_lieu(ba.name))[k] for k in ("dia_chi", "phuong")], [moi_dc, "Phường Sài Gòn"])
	_chot(ba)
	la("vận đơn mang phường", (lambda v: (v.dia_chi, frappe.db.get_value("Van Don", v.name, "phuong")))(_ds(ba)[0]), (moi_dc, "Phường Sài Gòn"))
	la("lần sau điền hai ô", [sv.giao_mac_dinh(kh.name)[k] for k in ("dia_chi", "duong", "phuong_ma")], [moi_dc, "78 Đường Thử", "84_VN12901"])
	so_dong = frappe.db.count(DT_DC, {"khach": kh.name})
	dat({"dia_chi": moi_dc}, 5)
	la("không sửa gì: sổ không thêm dòng", frappe.db.count(DT_DC, {"khach": kh.name}), so_dong)
