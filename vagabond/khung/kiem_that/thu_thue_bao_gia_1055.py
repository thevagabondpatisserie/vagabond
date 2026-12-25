"""v1055: báo giá, hợp đồng tự đổi 8% và 10% theo ngày giao, trên ERPNext thật.

Đi đúng đường app: moi, luu, đổi trạng thái, tạo hợp đồng, PDF, điều chỉnh, hoá
đơn. Đối chiếu tổng báo giá với giá trị hợp đồng và dòng hoá đơn lập từ hợp
đồng. Khách, báo giá, hợp đồng là của ca, dữ liệu bịa; ca không gửi thư.
"""
import datetime
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import bao_gia as bg, hop_dong_dieu_chinh as dc, hop_dong_hoa_don as hh, hop_dong_pdf as hp, thue_ban_ra as tb
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

HAN = datetime.date(2026, 12, 31)


def _han(d=HAN):
	return patch.object(tb, "han_8", lambda: d)


def _ngay(d):
	return patch.object(bg, "nowdate", lambda: d)


def _khach():
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách mẫu 1055 " + nen.chu_thu(),
		"customer_group": nen._mot("Customer Group", {"is_group": 0}), "territory": nen._mot("Territory", {"is_group": 0})})
	kh.insert(ignore_permissions=True)
	nen._DA_TAO.append((kh.doctype, kh.name))
	return kh.name


def _luu(khach, gom=0, **k):
	d = bg.moi()
	d.update({"ten": "Báo giá thử 1055", "khach_hang": khach, "ten_khach": "Khách mẫu 1055", "gia_da_gom_vat": gom,
		"dong": [{"ten_mon": "Bánh thử", "so_luong": 1, "don_gia": 1000000, "thue_pt": d["thue_pt"], "thue_goc": d["thue_goc"]},
			{"ten_mon": "Phí dựng quầy", "loai": "Phí", "so_luong": 1, "don_gia": 500000, "thue_pt": 10}]})
	d.update(k)
	r = bg.luu(frappe.as_json(d))
	nen._DA_TAO.append((bg.DT, r["name"]))
	return r


def _so_to(r):
	return [d["thue_pt"] for d in r["dong"]], r["tong_cong"]


@ca("v1055 báo giá thật: lưu theo ngày giao, dời ngày qua lại, đọc lại từ cơ sở dữ liệu vẫn đúng")
def _luu_doi():
	with _han(), _ngay("2026-12-25"):
		kh = _khach()
		r = _luu(kh, ngay_giao="2027-01-05")
		la("giao 05/01", _so_to(r), ([10, 10], 1650000))
		la("đọc lại", _so_to(bg.chi_tiet(r["name"])), ([10, 10], 1650000))
		r = bg.luu(frappe.as_json(dict(bg.chi_tiet(r["name"]), ngay_giao="2026-12-30")))
		la("dời về 30/12", _so_to(bg.chi_tiet(r["name"])), ([8, 10], 1630000))
		la("giá gồm VAT, giao 05/01", _so_to(_luu(kh, gom=1, ngay_giao="2027-01-05")), ([10, 10], 1500000))
		la("bản in khớp số lưu", bg.xem_truoc(r["name"])["html"].count("1.630.000") > 0, True)


@ca("v1055 báo giá Nháp nằm qua năm: gửi khách ngày 03/01 thì lưu 10%; tờ gửi từ tháng 12 giữ nguyên")
def _qua_nam():
	with _han():
		kh = _khach()
		with _ngay("2026-12-28"):
			nhap, gui = _luu(kh)["name"], _luu(kh)["name"]
			bg.doi_trang_thai(gui, "Đã gửi khách")
		with _ngay("2027-01-03"):
			bg.doi_trang_thai(nhap, "Đã gửi khách")
			la("nháp gửi năm mới", flt(frappe.db.get_value(bg.DT, nhap, "tong_cong")), 1650000.0)
			la("dòng cũng lưu", frappe.get_all("Bao Gia Dong", filters={"parent": nhap}, pluck="thue_pt", order_by="idx asc"), [10.0, 10.0])
			la("tờ gửi tháng 12", _so_to(bg.chi_tiet(gui)), ([8, 10], 1630000))


@ca("v1055 nhân bản, mở vòng mới, lưu mẫu rồi lập từ mẫu: mức gốc không mất")
def _chep():
	with _han():
		kh = _khach()
		with _ngay("2026-12-28"):
			r = _luu(kh, ngay_giao="2027-01-05")
			ban = bg.nhan_ban(r["name"])
			nen._DA_TAO.append((bg.DT, ban))
			la("nhân bản: bỏ ngày giao, tính theo hôm nay", (bg.chi_tiet(ban)["ngay_giao"], _so_to(bg.chi_tiet(ban))), ("", ([8, 10], 1630000)))
			vong = bg.tao_phien_ban(r["name"], "Khách đổi số lượng")["name"]
			nen._DA_TAO.append((bg.DT, vong))
			la("vòng mới giữ ngày giao", _so_to(bg.chi_tiet(vong)), ([10, 10], 1650000))
			mau = bg.mau_luu(r["name"], "Mẫu thử 1055")["name"]
			nen._DA_TAO.append((bg.DT, mau))
			la("lập từ mẫu trong tháng 12", [d["thue_pt"] for d in bg.tu_mau(mau)["dong"]], [8, 10])
		with _ngay("2027-01-03"):
			m = bg.tu_mau(mau)
			la("lập từ mẫu năm 2027", ([d["thue_pt"] for d in m["dong"]], m["thue_pt"]), ([10, 10], 10))


def _hop_dong(kh, gom=0, giao=None, su_kien=None):
	r = _luu(kh, gom=gom, ngay_giao=giao)
	bg.doi_trang_thai(r["name"], "Khách duyệt")
	# Số tờ riêng cho từng báo giá: số tự sinh theo ngày và khách nên trùng nhau trong một ca.
	hd = bg.tao_hop_dong(r["name"], so_hop_dong="THU-1055-" + r["name"], ngay_ky="2026-12-28", ngay_su_kien=su_kien)
	nen._DA_TAO.append((hh.DT_HD, hd))
	return r["name"], hd


@ca("v1055 lên hợp đồng: giá trị, đặt cọc, PDF, hoá đơn cùng một mức thuế; báo giá khách cầm giữ nguyên")
def _len_hop_dong():
	with _han(), _ngay("2026-12-28"):
		kh = _khach()
		to, hd = _hop_dong(kh, su_kien="2027-01-05")
		d = frappe.get_doc(hh.DT_HD, hd)
		la("giá trị, cọc", (flt(d.gia_tri), flt(d.dat_coc_tien)), (1650000.0, 825000.0))
		la("báo giá nguyên", flt(frappe.db.get_value(bg.DT, to, "tong_cong")), 1630000.0)
		ct = hp.chi_tiet(hd)
		la("bảng hàng hợp đồng", ([x["thue_pt"] for x in ct["dong_bao_gia"]], ct["tom_tat_thue"]["tong_cong"]), ([10, 10], 1650000))
		pl = hp._khoi_phu_luc(hd, "SO-THU")
		dung("Phụ lục 01 cùng tổng với hợp đồng, đúng số báo giá", "1.650.000" in pl and "1.630.000" not in pl and to in pl)
		for ngay, mong in (("2026-12-28", [8, 10]), ("2027-01-05", [10, 10])):
			with patch.object(hh, "nowdate", lambda n=ngay: n):
				la("dòng hoá đơn lập ngày " + ngay, [x["thue_pt"] for x in hh.dong_tu_hop_dong(hd)["dong"]], mong)
		to, hd = _hop_dong(kh, giao="2027-01-05")
		la("không chọn ngày sự kiện thì lấy ngày giao của báo giá",
			(str(frappe.db.get_value(hh.DT_HD, hd, "ngay_su_kien")), flt(frappe.db.get_value(hh.DT_HD, hd, "gia_tri"))), ("2027-01-05", 1650000.0))
		to, hd = _hop_dong(kh, gom=1, su_kien="2027-01-05")
		ct = hp.chi_tiet(hd)
		la("giá gồm VAT: khách trả nguyên, tách 10%", (flt(ct["gia_tri"]), ct["tom_tat_thue"]["theo_muc"][0]["thue_pt"], ct["tom_tat_thue"]["tong_cong"]),
			(1500000.0, 10, 1500000))
		g = bg.goi_y_hop_dong(to)
		la("gợi ý cho màn", (g["tu_10"], g["tong_truoc"], g["tong_sau"]), ("2027-01-01", 1500000, 1500000))


@ca("v1055 điều chỉnh hợp đồng dời ngày giao qua 01/01: máy nhắc tổng mới, không tự sửa tiền, PDF vẫn khớp giá trị")
def _dieu_chinh():
	with _han(), _ngay("2026-12-28"):
		_to, hd = _hop_dong(_khach(), su_kien="2026-12-30")
		# Không đi qua mo_thuong_thao: hàm đó đọc cột custom_hop_dong chỉ có trên site thật.
		frappe.db.set_value(hh.DT_HD, hd, "trang_thai", dc.TT_THUONG_THAO)
		r = dc.cap_nhat_so_lieu(hd, frappe.as_json({"ngay_su_kien": "2027-01-05"}))
		dung("nhắc tổng mới: %s" % r["nhac"], "1.650.000" in r["nhac"] and "1.630.000" in r["nhac"])
		la("tiền do người sửa", flt(frappe.db.get_value(hh.DT_HD, hd, "gia_tri")), 1630000.0)
		la("PDF khớp giá trị đang ghi", hp.chi_tiet(hd)["tom_tat_thue"]["tong_cong"], 1630000)
		la("sửa giá trị xong thì thôi nhắc", dc.cap_nhat_so_lieu(hd, frappe.as_json({"gia_tri": 1650000, "ngay_su_kien": "2027-01-05"}))["nhac"], "")
		la("PDF theo tổng mới", hp.chi_tiet(hd)["tom_tat_thue"]["tong_cong"], 1650000)


@ca("v1055 lưu thẳng trên Desk: sửa ngày giao và chọn Đã gửi khách một lần thì thuế, tổng đúng; tờ đã gửi không đổi số")
def _luu_desk():
	with _han(), _ngay("2026-12-25"):
		ten = _luu(_khach())["name"]
		la("trước khi sửa", _so_to(bg.chi_tiet(ten)), ([8, 10], 1630000))
		d = frappe.get_doc(bg.DT, ten)
		d.update({"ngay_giao": "2027-01-05", "trang_thai": "Đã gửi khách"})
		d.save()
		la("đọc lại sau khi lưu Desk", _so_to(bg.chi_tiet(ten)), ([10, 10], 1650000))
		dung("bản in ra tổng mới", "1.650.000" in bg._html(ten))
		d = frappe.get_doc(bg.DT, ten)
		d.ngay_giao = "2026-12-30"
		d.save()
		la("khách đã cầm: giữ nguyên", _so_to(bg.chi_tiet(ten)), ([10, 10], 1650000))


@ca("v1055 sổ cái: hợp đồng giao 05/01/2027, hoá đơn lập 28/12 ghi thuế 8%, lập 05/01 ghi 10%, đúng 131, 5111, 33311")
def _so_cai():
	from vagabond.khung.kiem_that.thu_thue_ky_hieu_1020 import _ban, _ghi, _so

	with _han(), _ngay("2026-12-25"):
		r = _luu(_khach(), ngay_giao="2027-01-05", dong=[{"ten_mon": "Bánh thử", "so_luong": 1, "don_gia": 1000000, "thue_pt": 8}])
		la("báo giá 10%", _so_to(r), ([10], 1100000))
		bg.doi_trang_thai(r["name"], "Khách duyệt")
		hd = bg.tao_hop_dong(r["name"], so_hop_dong="THU-1055-" + r["name"], ngay_ky="2026-12-25")
		nen._DA_TAO.append((hh.DT_HD, hd))
		for ngay, mong in (("2026-12-28", (1080000, 1000000, 80000)), ("2027-01-05", (1100000, 1000000, 100000))):
			with patch.object(hh, "nowdate", lambda n=ngay: n):
				dong = hh.dong_tu_hop_dong(hd)["dong"]
			si, _tk = _ban(ngay, (1000000,), (None,), gom=0)
			si.set("taxes", [])
			hh._dat_thue(si, dong)
			si.save(ignore_permissions=True)
			si.reload()
			tk = si.taxes[0].account_head
			dung("tài khoản thuế đầu ra: " + tk, tk.startswith("33311") or "33311" in (frappe.db.get_value("Account", tk, "account_number") or ""))
			la("131, 5111, 33311 lập ngày " + ngay, _so(_ghi(si), tk), mong)
