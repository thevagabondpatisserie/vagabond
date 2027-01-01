"""v1254 ca TÍCH HỢP: đơn event phân công giao ở màn Đơn hàng, vận đơn đi theo đơn suốt đời đơn.

Khách, món, đơn đều GIẢ, dựng qua đúng cửa của app, chạy trong điểm lưu. Không đường nào ở đây ghi sổ: ca chốt số
bút toán của đơn không đổi.
"""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import don_event as de, event_van_don as ev, so_don
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_event_1019 import _don, _item, _nem


def _vd(ten):
	return frappe.get_all("Van Don", filters={"don_event": ten}, fields=["name", "trang_thai", "ngay_giao", "gio_giao", "dia_chi", "khach", "tien_thu_ho", "shipper", "ma_don"])


def _doc(ten, tu, den):
	"""Chỉ đọc đơn giả của ca; đơn khác trên site không được mở."""
	mo, that = [], de._tien_don
	with patch.object(de, "_tien_don", side_effect=lambda d: mo.append(d.name) or that(d)):
		ra = so_don._doc_event(tu, den, [ten])
	la("không mở đơn ngoài ca", [x for x in mo if x != ten], [])
	return ra


def _hang(ten, tu, den):
	return [(r["tt"], bool(r.get("vd")), r["con"], len(r["mon"])) for r in _doc(ten, tu, den)]


@ca("v1254 thật: đơn event hiện ở Đơn hàng Madeleine, Phân công lập đúng một vận đơn không thu hộ; đổi ngày, chỗ, món thì vận đơn đổi theo; Sales huỷ vận đơn thì bấm lại mới mở; huỷ đơn thì huỷ vận đơn; không ghi sổ")
def _ca_doi():
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách giả 1254 " + frappe.generate_hash(length=6), "customer_type": "Company",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")}).insert(ignore_permissions=True).name
	ma, gl = _item("gom"), frappe.db.count("GL Entry")
	hom, tu = nowdate(), add_days(nowdate(), 10)
	with patch.object(de, "_bao_bep", side_effect=lambda *a, **k: None):
		r = de.luu(_don(kh, [{"ma": ma, "sl": 100}, {"ten": "Món riêng giả", "sl": 5}], gia=30000000))
		ten = r["ten"]
		la("chưa phân công: một dòng, còn thu đủ", (_hang(ten, hom, add_days(hom, 20)), _vd(ten)), ([("cho_tt", False, 30000000, 2)], []))
		k = khong_nem("phân công", lambda: ev.lap(ten))
		if not k:
			return
		khong_nem("bấm lại", lambda: ev.lap(ten))
		v = _vd(ten)
		la("một vận đơn đúng đơn", [(x.trang_thai, str(x.ngay_giao), str(x.gio_giao)[:16], x.dia_chi, flt(x.tien_thu_ho), x.ma_don) for x in v],
			[("Chờ giao", str(tu), "%s 08:00" % tu, "Địa điểm giả", 0.0, r["ma"])])
		la("màn thấy vận đơn", _hang(ten, hom, add_days(hom, 20)), [("cho_tt", True, 30000000, 2)])
		la("giờ trên màn", [x["gio"] for x in _doc(ten, hom, add_days(hom, 20))], ["08:00"])
		# Khách đổi ngày, chỗ, món: người giao đã phân công giữ nguyên, chuyến và toạ độ cũ gỡ.
		frappe.db.set_value("Van Don", v[0].name, {"shipper": "Administrator", "chuyen": "C1", "thu_tu": 3, "lat": 10.1, "lng": 106.1})
		moi = json.loads(_don(kh, [{"ma": ma, "sl": 120}], gia=30000000, ngay=str(add_days(hom, 12))))
		moi["dia_diem"] = "9 Đường Giả Mới"
		b = khong_nem("Sales lưu bản 2", lambda: de.luu(moi, ten=ten, ban_so=1))
		d = frappe.get_doc("Van Don", v[0].name)
		la("vận đơn theo bản 2", (str(d.ngay_giao), d.dia_chi, d.shipper, d.chuyen or "", d.thu_tu or 0, flt(d.lat), [(m.ma_hang, flt(m.so_luong)) for m in d.mon]),
			(str(add_days(hom, 12)), "9 Đường Giả Mới", "Administrator", "", 0, 0.0, [(ma, 120.0)]))
		la("chưa gọi xe thì không nhắc gì", (b or {}).get("nhac_giao"), "")
		# Sales tự huỷ vận đơn: lưu đơn không tự mở, bấm Phân công mới mở.
		frappe.db.set_value("Van Don", d.name, {"trang_thai": "Huỷ", "booking_id": "CHUYEN-GIA-1254", "kenh": "BE"})
		moi["dia_diem"] = "10 Đường Giả Mới"
		de.luu(moi, ten=ten, ban_so=2)
		la("không tự mở lại", _vd(ten)[0].trang_thai, "Huỷ")
		k = khong_nem("phân công lại", lambda: ev.lap(ten))
		dung("nhắc chuyến xe cũ, kèm mã chuyến", "CHUYEN-GIA-1254" in (k or {}).get("nhac", "") and "BE" in k["nhac"])
		la("mã chuyến cũ đã gỡ để gọi xe mới", frappe.db.get_value("Van Don", d.name, "booking_id") or "", "")
		v = _vd(ten)
		la("mở lại đúng tờ cũ, đúng địa chỉ mới, bỏ người cũ", [(x.name, x.trang_thai, x.dia_chi, x.shipper) for x in v], [(d.name, "Chờ giao", "10 Đường Giả Mới", None)])
		khong_nem("huỷ đơn", lambda: de.huy(ten, "Khách giả huỷ"))
	la("đơn huỷ thì vận đơn huỷ", (_vd(ten)[0].trang_thai, _hang(ten, hom, add_days(hom, 20))), ("Huỷ", [("da_huy", False, 30000000, 1)]))
	dung("đơn huỷ không phân công được", "đã huỷ" in _nem(lambda: ev.lap(ten)))
	la("không sinh bút toán nào", frappe.db.count("GL Entry"), gl)


@ca("v1254 thật: đồng bộ vận đơn hỏng một lần thì đơn vẫn lưu, màn đánh dấu lệch; bấm Phân công hoặc nhịp 5 phút đưa vận đơn về đúng đơn")
def _ca_hong_mot_lan():
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách giả 1254c " + frappe.generate_hash(length=6), "customer_type": "Company",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")}).insert(ignore_permissions=True).name
	ma, het = _item("hong"), add_days(nowdate(), 20)
	lech = lambda: [r.get("vd_lech", 0) for r in _doc(ten, nowdate(), het)]
	with patch.object(de, "_bao_bep", side_effect=lambda *a, **k: None):
		ten = de.luu(_don(kh, [{"ma": ma, "sl": 10}], gia=0))["ten"]
		vd = ev.lap(ten)["name"]
		la("vừa lập thì khớp", lech(), [0])
		moi = json.loads(_don(kh, [{"ma": ma, "sl": 1.5}], gia=0))
		for lan, (noi, lam) in enumerate((("11 Đường Giả", lambda: ev.lap(ten)), ("12 Đường Giả", lambda: ev.quet([ten]))), 1):
			moi["dia_diem"] = noi
			with patch.object(ev, "_ghi", side_effect=RuntimeError("giả lập hỏng")):
				b = de.luu(moi, ten=ten, ban_so=lan)
			dung("báo vận đơn chưa đổi, nói cách làm lại", "chưa đổi theo" in b["nhac_giao"])
			la("đơn mới đã lưu, vận đơn còn cũ, màn đánh dấu", (frappe.db.get_value(de.DT, ten, "dia_diem_giao"), frappe.db.get_value("Van Don", vd, "dia_chi") != noi, lech()), (noi, True, [1]))
			khong_nem("làm lại", lam)
			d = frappe.get_doc("Van Don", vd)
			la("vận đơn đúng đơn, hết dấu", (d.dia_chi, [(m.ma_hang, flt(m.so_luong)) for m in d.mon], lech()), (noi, [(ma, 1.5)], [0]))


@ca("v1254 thật: vận đơn đã giao thì sửa, huỷ đơn event không đổi vận đơn")
def _ca_da_giao():
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách giả 1254b " + frappe.generate_hash(length=6), "customer_type": "Company",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")}).insert(ignore_permissions=True).name
	ma = _item("giao")
	with patch.object(de, "_bao_bep", side_effect=lambda *a, **k: None):
		ten = de.luu(_don(kh, [{"ma": ma, "sl": 10}], gia=0))["ten"]
		vd = ev.lap(ten)["name"]
		frappe.db.set_value("Van Don", vd, "trang_thai", "Đã giao")
		moi = json.loads(_don(kh, [{"ma": ma, "sl": 11}], gia=0))
		moi["dia_diem"] = "Chỗ khác"
		de.luu(moi, ten=ten, ban_so=1)
		la("giữ nguyên bản đã giao", frappe.db.get_value("Van Don", vd, ["trang_thai", "dia_chi"]), ("Đã giao", "Địa điểm giả"))
		la("màn ghi đã giao", [x[0] for x in _hang(ten, nowdate(), add_days(nowdate(), 20))], ["da_giao"])
