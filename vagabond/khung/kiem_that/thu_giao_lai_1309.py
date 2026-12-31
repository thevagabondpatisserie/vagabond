"""v1309 ca TÍCH HỢP: đơn không giao được thì chuông cho Sales, Sales hẹn giao lại; người giao nhờ kiểm lại số phải thu.

Đơn GIẢ trong sổ đơn ERP mười năm sau, một nhịp đồng bộ Vận đơn thật. Không ra mạng, không commit; việc nền chỉ được ghi lại."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt

from vagabond import chong_nham, van_don as vd
from vagabond import don_erp as E
from vagabond import hop_thu_don as D
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _bi_chan, _la_nguoi, _nguoi
from vagabond.khung.kiem_that.thu_so_don_erp_965 import NGAY, _banh, _canh, _keo, _len, _p, _so_sach, _vd, nem

NGAY_LAI = str(add_days(NGAY, 1))


def _viec():
	"""Ghi lại việc nền được xếp, không chạy."""
	ds = []
	return ds, patch.object(frappe, "enqueue", lambda ham, **k: ds.append((ham, k)))


def _vd_giao(d, giao, **k):
	v = _vd(d["ma"])
	frappe.db.set_value("Van Don", v.name, dict({"trang_thai": "Đang giao", "shipper": giao, "chuyen": "CH-1309", "thu_tu": 3}, **k), update_modified=False)
	return v.name


@ca("v1309 không giao được: Sales nhận chuông mở thẳng vận đơn; hẹn giao lại đổi lịch ở đơn và đơn chat, vận đơn về hàng chờ như mới, qua một nhịp đồng bộ vẫn đúng; tiền giữ nguyên, không chứng từ")
def _giao_lai():
	giao, sales = _nguoi("Shipper"), _nguoi("Sales User")
	with _canh():
		d = _len(_p(_banh(200000)))
		if not d:
			return
		_keo()
		x = _vd_giao(d, giao, booking_id="XE-1309", kenh="Ahamove", roi_bep_luc=NGAY + " 09:00:00", kiem_hop_luc=NGAY + " 08:50:00", xn_so_lan=2, tg_tt="Đã gửi")
		thu, so = flt(_vd(d["ma"]).tien_thu_ho), _so_sach(d["ma"])
		nem("đang giao thì chưa hẹn lại", lambda: vd.hen_giao_lai(x, NGAY_LAI, "13h - 15h"))
		viec, bat = _viec()
		with bat:
			_la_nguoi(giao, lambda: khong_nem("báo không giao được", lambda: vd.giao_loi(x, "Khách không nghe máy")))
			_la_nguoi(giao, lambda: vd.giao_loi(x, "Khách không nghe máy"))
		chuong = [k for h, k in viec if h == "vagabond.chuong_chat.bao_ca"]
		la("một chuông, mở thẳng vận đơn, không nêu tên khách", [(k["duong"], "Khách Kiểm" in k["than"], k["enqueue_after_commit"]) for k in chuong], [("/bep?vd=" + x, False, True)])
		la("màn mời hẹn lại: Sales có, người giao không", [_la_nguoi(u, lambda: vd.dau_chong_nham(x)["hen_lai"]) for u in (sales, giao)], [1, 0])
		_bi_chan("người giao không tự hẹn lại", lambda: _la_nguoi(giao, lambda: vd.hen_giao_lai(x, NGAY_LAI, "13h - 15h")))
		nem("khung lạ", lambda: vd.hen_giao_lai(x, NGAY_LAI, "13 giờ"))
		_la_nguoi(sales, lambda: khong_nem("hẹn giao lại", lambda: vd.hen_giao_lai(x, NGAY_LAI, "13h - 15h")))
		o = lambda: (lambda v: (v.name, v.trang_thai, str(v.ngay_giao), v.tag_gio, v.shipper or "", v.kenh, v.chuyen or "", v.thu_tu, v.booking_id or "", v.ly_do_loi or "", v.roi_bep_luc, v.kiem_hop_luc, v.xn_so_lan, v.tg_tt or "", v.giao_lai, flt(v.tien_thu_ho)))(_vd(d["ma"]))  # noqa: E731
		mong = (x, "Chờ giao", NGAY_LAI, "13h - 15h", "", "Shipper nội bộ", "", 0, "", "", None, None, 0, "", 1, thu)
		la("vận đơn về hàng chờ", o(), mong)
		p = E.mo(d["ma"])["don"]["p"]
		la("lịch ở đơn", (p["ngay"], p["khung_gio"]), (NGAY_LAI, "13h - 15h"))
		q = json.loads(frappe.db.get_value(D.DT, {"don_pancake": d["ma"]}, "du_lieu"))
		la("lịch ở đơn trên thẻ", (q["ngay"], q["khung_gio"]), (NGAY_LAI, "13h - 15h"))
		_keo()
		with patch("vagabond.khung.kiem_that.thu_so_don_erp_965.NGAY", NGAY_LAI):
			_keo()
		la("nhịp đồng bộ hai ngày không kéo về lịch cũ, không đẻ vận đơn thứ hai", (o(), frappe.db.count("Van Don", {"pancake_id": d["ma"]})), (mong, 1))
		vet = " ".join(frappe.get_all("Comment", filters={"reference_doctype": "Van Don", "reference_name": x}, pluck="content"))
		dung("giữ vết lý do, chuyến xe cũ", "Khách không nghe máy" in vet and "XE-1309" in vet)
		la("không đẻ chứng từ", _so_sach(d["ma"]), so)
		nem("bấm hẹn lần hai: vận đơn đã ở hàng chờ", lambda: vd.hen_giao_lai(x, NGAY_LAI, "15h - 17h"))


@ca("v1309 người giao nhờ kiểm lại tiền: chuông một lần; Sales ghi khách đã trả thì số phải thu đổi, người giao được báo; báo số đúng cũng tới người giao; người giao đơn khác không bấm được")
def _kiem_tien():
	giao, khac, sales = _nguoi("Shipper"), _nguoi("Shipper"), _nguoi("Sales User")
	with _canh():
		d = _len(_p(_banh(200000)))
		if not d:
			return
		_keo()
		x = _vd_giao(d, giao)
		thu, so = flt(_vd(d["ma"]).tien_thu_ho), _so_sach(d["ma"])
		tt = lambda: (chong_nham.tien(_vd(d["ma"]).ban_chup, _vd(d["ma"]).tien_thu_ho) or {}).get("tt")  # noqa: E731
		viec, bat = _viec()
		toi = lambda ham: [k for h, k in viec if h == ham]  # noqa: E731
		with bat:
			_bi_chan("đơn của người khác", lambda: _la_nguoi(khac, lambda: vd.nho_kiem_tien(x)))
			_la_nguoi(giao, lambda: (vd.nho_kiem_tien(x), vd.nho_kiem_tien(x)))
			la("chờ Sales, một chuông", (tt(), len(toi("vagabond.chuong_chat.bao_ca"))), ("cho", 1))
			_la_nguoi(sales, lambda: vd.da_kiem_tien(x))
			la("Sales báo số đúng", (tt(), [k["nguoi"] for k in toi("vagabond.thong_bao.gui")]), ("dung", [giao]))
			_la_nguoi(giao, lambda: vd.nho_kiem_tien(x))
			khong_nem("ghi khách đã trả", lambda: E.ghi_da_tra(d["ma"], "tien_mat", 100000))
			la("số mới, báo lại người giao một lần", (tt(), flt(_vd(d["ma"]).tien_thu_ho), len(toi("vagabond.thong_bao.gui"))), ("doi", thu - 100000, 2))
			_keo()
			la("nhịp đồng bộ không báo thêm", len(toi("vagabond.thong_bao.gui")), 2)
		la("không đẻ chứng từ", _so_sach(d["ma"]), so)
