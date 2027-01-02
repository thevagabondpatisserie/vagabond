"""v1134 ca TÍCH HỢP: khách đổi qua lại giữa giao tận nơi và tự lấy ở bước phân công, trên ERPNext thật.

Đối chiếu đơn nguồn tới số tiền phải trả lại, thu thêm; vận đơn theo đơn; không sinh bút toán, hoá đơn, phiếu thu
(H10.5: tiền chỉ ra khi Kế toán duyệt phiếu Chuyển lại tiền dư có sẵn). Dữ liệu giả, cách ly như thu_so_don_erp_965."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import don_erp as E
from vagabond import so_don
from vagabond import sua_don as SD
from vagabond import van_don as vd
from vagabond.khung.kiem_that.nen import ca, khong_nem, la
from vagabond.khung.kiem_that.thu_so_don_erp_965 import CUA_HANG, NGAY, _banh, _canh, _keo, _len, _p, _so_sach, _vd, nem

DIEM = [dict(CUA_HANG, ten_ngan="KT965")]


def _tat_ca_dong():
	with patch.object(so_don, "_ds_diem", lambda: DIEM):
		return (khong_nem("mở màn Đơn hàng Madeleine", lambda: so_don.danh_sach(NGAY, NGAY)) or {}).get("rows") or []


def _dong(ma):
	return next((r for r in _tat_ca_dong() if r.get("pancake_id") == ma), {})


def _tt(ma):
	v = _vd(ma)
	return v.cach_nhan, v.kenh, v.diem_pickup or "", v.trang_thai


@ca("v1134 thật: đơn hẹn tự lấy vào Cần phân công, gắn điểm mới sang Khách tự lấy; giao đổi sang tự lấy bỏ phí giao, ghi đúng số phải trả lại; đổi lại giao thì thu thêm, gỡ điểm; không chứng từ kế toán")
def _doi_qua_lai():
	ma = _banh(270000)
	with _canh():
		lay = _len(_p(ma, sdt="0900000966", tai_quay=1, dia_chi="", phi_giao=0, giam=0))
		giao = _len(_p(ma, giam=0))
		if not lay or not giao:
			return
		_keo()
		la("chưa trả tiền thì vẫn ở Chờ trả tiền", _dong(lay["ma"]).get("nhom"), "tra")
		khong_nem("khách hẹn tự lấy trả đủ", lambda: E.ghi_da_tra(lay["ma"], "chuyen_khoan", lay["tien"]["con"]))
		_keo()
		la("hẹn tự lấy: chưa tự xếp vào Khách tự lấy", (_tt(lay["ma"]), _dong(lay["ma"]).get("nhom"), _dong(lay["ma"]).get("tu_lay")),
			(("Tự lấy", "Khách tự lấy", "", "Chờ giao"), "gan", 1))
		khong_nem("gắn điểm lấy", lambda: vd.gan_shipper(_vd(lay["ma"]).name, diem="KT965"))
		_keo()
		la("gắn điểm xong mới sang Khách tự lấy, đồng bộ lại vẫn giữ", (_tt(lay["ma"]), _dong(lay["ma"]).get("nhom")), (("Tự lấy", "Khách tự lấy", "KT965", "Chờ khách lấy"), "lay"))
		khong_nem("bỏ điểm", lambda: vd.gan_shipper(_vd(lay["ma"]).name, bo_diem=1))
		la("bỏ điểm thì về Cần phân công, vẫn là hẹn tự lấy", (_dong(lay["ma"]).get("nhom"), _dong(lay["ma"]).get("tu_lay")), ("gan", 1))

		m = giao["ma"]
		khong_nem("khách trả đủ", lambda: E.ghi_da_tra(m, "chuyen_khoan", 570000))
		x = khong_nem("xem trước", lambda: SD.doi_tu_lay(m, "KT965", 1)) or {}
		la("đơn nguồn 2 bánh 270.000 cộng phí 30.000: bỏ phí, trả lại đúng 30.000", (x.get("tong_cu"), x.get("tong_moi"), x.get("da_tra"), x.get("chenh"), x.get("loi")),
			(570000, 540000, 570000, {"loai": "tra_du", "so": 30000}, []))
		la("xem trước chưa ghi gì", E.mo(m)["don"]["tien"]["tong"], 570000)
		nem("bản đã xem cũ thì không ghi", lambda: SD.doi_tu_lay(m, "KT965", 0, "2020-01-01 00:00:00"))
		nem("điểm lạ", lambda: SD.doi_tu_lay(m, "KHONGCO", 0))
		khong_nem("đổi sang tự lấy", lambda: SD.doi_tu_lay(m, "KT965", 0, x.get("phien_ban")))
		khong_nem("gắn điểm", lambda: vd.gan_shipper(_vd(m).name, diem="KT965"))
		_keo()
		d = E.mo(m)["don"]
		la("đơn: tự lấy, không phí giao, dấu trả lại, chưa có hoá đơn", (d["p"]["tu_lay"], d["tien"]["phi"], d["tien"]["tong"], d["tra_lai"]),
			(1, 0, 540000, {"so": 30000, "hoa_don": "", "hddt": "", "co_phieu": 0}))
		r = _dong(m)
		la("màn Đơn hàng Madeleine: ô Khách tự lấy, nhắc trả lại, không thu gì", (r.get("nhom"), r.get("tra_lai"), flt(r.get("thu"))), ("lay", 30000, 0.0))
		la("vận đơn theo", _tt(m), ("Tự lấy", "Khách tự lấy", "KT965", "Chờ khách lấy"))
		la("bấm lại không đổi gì", SD.doi_tu_lay(m, "KT965", 1), {"doi": 0})

		t = SD.mo_sua_don(m)
		p = dict(t["p"], tai_quay=0, dia_chi="2 Đường Mới, Phường Mẫu", phi_giao=45000)
		kq = khong_nem("đổi lại giao tận nơi", lambda: SD.cap_nhat_don(m, json.dumps(p, default=str), t["sua"]["phien_ban"])) or {}
		la("thu thêm đúng 15.000, mời gửi mã QR", (kq.get("tong"), kq.get("chenh"), kq.get("gui_qr")), (585000, {"loai": "thu_them", "so": 15000}, 1))
		_keo()
		r = _dong(m)
		la("vận đơn gỡ điểm, Chờ trả tiền, thu đúng phần thiếu", (_tt(m), _vd(m).dia_chi, flt(_vd(m).tien_thu_ho), r.get("nhom"), r.get("tra_lai")),
			(("Giao tận nơi", "Shipper nội bộ", "", "Chờ giao"), "2 Đường Mới, Phường Mẫu", 15000.0, "tra", None))
		khong_nem("khách trả thêm", lambda: E.ghi_da_tra(m, "chuyen_khoan", 585000))
		_keo()
		la("trả đủ thì về Cần phân công", _dong(m).get("nhom"), "gan")
		la("không bút toán, hoá đơn, phiếu thu", (_so_sach(m), _so_sach(lay["ma"])), ((0, 0, 0), (0, 0, 0)))


@ca("v1134 thật: đơn web có chip mã web, đơn tặng có số phiếu; mã nào khách đọc cũng tìm ra đúng đơn, đúng ngày; đơn tại bàn, đơn chưa trả ở quầy nói rõ; người ngoài không tìm được")
def _tim_ma():
	from vagabond import tim_ma_don as T
	from vagabond.don_quay import KENH, TT_CHO_TRA

	ma = _banh(270000)
	kem = _banh(0)
	frappe.db.set_value("Item", ma, "is_stock_item", 1, update_modified=False)
	frappe.db.set_value("Item", kem, "is_stock_item", 0, update_modified=False)

	def _them(dt, **o):
		d = frappe.get_doc(dict({"doctype": dt}, **o))
		d.db_insert()
		return d.name

	def _web(**o):
		w = frappe.new_doc("Vagabond Don Web")
		w.update(dict({"trang_thai": "Da nhan", "thanh_toan": "bank", "tien_banh": 270000, "ho_ten": "Khách Kiểm 1134"}, **o))
		w.flags.ignore_permissions = w.flags.ignore_mandatory = True
		return w.insert().name

	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		m = don["ma"]
		_keo()
		dw = _web(pancake_id=m, pancake_display_id=m, ngay_nhan=NGAY + " 09:00:00",
			snapshot=json.dumps({"mon": [{"ma": kem, "ten": "Dĩa kiểm", "sl": 5}, {"ma": ma, "ten": "Bánh kiểm", "sl": 2}]}))
		# Màn Đơn hàng lấy món theo vận đơn (v1160): vận đơn đủ dĩa như đơn thật, dĩa nằm trước để phép xếp có việc làm.
		_them("Van Don Mon", parent=_vd(m).name, parenttype="Van Don", parentfield="mon", idx=0, ma_hang=kem, ten="Dĩa kiểm", so_luong=5)
		hau = frappe.generate_hash(length=6)
		tang = _them("Vagabond Tang Qua VIP", name="TQV-1134-" + hau, ten_khach="Khách Kiểm 1134", don_pancake=m, don_pancake_id=m)
		ban = _them("Vagabond Goi Mon Ban", name="O2O-113401-" + hau, diem="KT965", ban="5", trang_thai="Moi")
		quay = _web(vgb_kenh=KENH, vgb_tt_quay=TT_CHO_TRA)

		with patch("vagabond.kiem_banh.TIEN_TO_THEM_TAY", (ma,)):
			r = next((x for x in _tat_ca_dong() if x.get("mo") == dw), {})
		la("mã chính và chip", (r.get("ma"), r.get("ma_nguon")), (m, [{"nhan": "Mã web", "ma": dw}, {"nhan": "Phiếu tặng", "ma": tang}]))
		la("bánh đứng trước dĩa", [x["ma"] for x in r.get("mon") or []], [ma, kem])

		# Gọi thẳng từng nguồn: T.tim nuốt lỗi của một nguồn để các nguồn khác vẫn trả lời.
		k = T.t.ma_tran
		for ham in (T._tim_web, T._tim_chat, T._tim_tang, T._tim_phieu_dat, T._tim_van_don, T._tim_tai_ban):
			khong_nem("đọc nguồn %s" % ham.__name__, lambda h=ham: h(k(dw)))
		gon = lambda q: [(x["ma"], x["ngay"]) for x in (khong_nem("tìm %s" % q, lambda: T.tim(q)) or {}).get("ds") or []]
		la("mã web có gạch, không gạch, mã VGB: một dòng, đúng ngày nhận", (gon(dw), gon(dw.replace("-", "").lower()), gon(m)), ([(dw, NGAY)],) * 3)
		la("số vận đơn", gon(_vd(m).name), [(_vd(m).ma_don, NGAY)])
		la("phiếu tặng", gon(tang), [(tang, NGAY)])
		x = (T.tim(ban).get("ds") or [{}])[0]
		la("đơn tại bàn: không có ngày để mở, nói rõ bàn", (x.get("ma"), x.get("ngay"), "bàn 5" in x.get("ghi_chu", "")), (ban, "", True))
		la("đơn quầy chưa trả tiền: nói rõ, không mở ngày", [(x["ngay"], "chưa trả tiền" in x["ghi_chu"]) for x in T.tim(quay)["ds"]], [("", True)])
		la("số điện thoại, chữ ngắn không đi tìm", (T.tim("0900000965"), T.tim("Lan")), ({"ds": []}, {"ds": []}))
		cu = frappe.session.user
		try:
			frappe.set_user("Guest")
			nem("người ngoài", lambda: T.tim(dw), frappe.PermissionError)
		finally:
			frappe.set_user(cu)
