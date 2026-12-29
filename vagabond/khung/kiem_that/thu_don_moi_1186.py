"""v1186 ca TÍCH HỢP: giờ đặt, nhãn Chưa xem, ai mở đơn đầu tiên ở màn Đơn hàng, tìm nhiều mã, trên ERPNext thật.

Mở đơn chỉ ghi một dòng View Log, không chạm đơn, không chứng từ kế toán. Dữ liệu giả, cách ly như thu_so_don_erp_965:
Cài đặt riêng của ca, không đọc bản ghi thật."""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, now_datetime

from vagabond import so_don
from vagabond import tim_ma_don as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_khach_tu_lay_1134 import _tat_ca_dong
from vagabond.khung.kiem_that.thu_so_don_erp_965 import NGAY, C, _banh, _canh, _keo, _len, _p, _so_sach, _vd, nem

CD = "Vagabond Settings"
SALES = ["All", "Sales User"]


def _vai(*vai):
	return patch.object(frappe, "get_roles", lambda *a, **k: list(vai))


def _web(ma, **o):
	w = frappe.new_doc("Vagabond Don Web")
	w.update(dict({"trang_thai": "Da nhan", "thanh_toan": "bank", "tien_banh": 270000, "ho_ten": "Khách Kiểm 1186", "ngay_nhan": NGAY + " 09:00:00",
		"snapshot": frappe.as_json({"mon": [{"ma": ma, "ten": "Bánh kiểm", "sl": 2}]})}, **o))
	w.flags.ignore_permissions = w.flags.ignore_mandatory = True
	return w.insert().name


def _xem(*khoa):
	return frappe.get_all("View Log", filters={"reference_name": ["in", [k.split(":", 1)[1] for k in khoa]]}, fields=["reference_doctype", "reference_name", "viewed_by"])


def _nhan_moi(V, dw, m, ma):
	dong = lambda: {r["mo"] if r["nguon"] == "web" else r.get("pancake_id"): r for r in _tat_ca_dong()}
	co = lambda k: (dong().get(k) or {}).get("moi")
	la("chưa có mốc thì chưa đơn nào là Chưa xem", (co(dw), co(m)), (None, None))
	khong_nem("bản vá", V.execute)
	dung("bản vá ghi mốc", bool(so_don.moc_don_moi()))
	# Lùi mốc về hôm qua: phép so tới phút, ca chạy vắt qua phút kế tiếp thì vẫn đúng.
	cu = str(add_days(now_datetime(), -1))[:16]
	frappe.db.set_single_value(CD, so_don.O_MOC_DON_MOI, cu, update_modified=False)
	khong_nem("bản vá chạy lại", V.execute)
	la("chạy lại không đổi mốc", so_don.moc_don_moi(), cu)

	d = dong()
	w, s = d.get(dw) or {}, d.get(m) or {}
	la("đơn web mới, đơn Sales tự lên", (w.get("moi"), s.get("moi")), (1, None))
	la("lúc đặt lấy từ chứng từ gốc", (w.get("dat"), s.get("dat")),
		tuple(str(frappe.db.get_value(dt, n, "creation"))[:16] for dt, n in (("Vagabond Don Web", dw), (C.DT, m))))
	la("nơi ghi đã mở: chứng từ gốc đứng đầu", ((w.get("xem") or [""])[0], (s.get("xem") or [""])[0], "vd:" + _vd(m).name in (s.get("xem") or [])), ("web:" + dw, "so:" + m, True))

	# Trong ngày của ca không món nào có công thức hay mã bánh: mọi món là đồ kèm, kể cả khi danh mục bếp làm rỗng.
	la("ngày chỉ có đồ kèm vẫn nhận ra đồ kèm", {x.get("kem") for r in d.values() for x in r["mon"] if x.get("ma") == ma}, {1})
	with patch("vagabond.don_ve_erp.mon_bep_lam", side_effect=ValueError("hỏng")):
		la("đọc danh mục hỏng thì không đoán", {x.get("kem") for r in dong().values() for x in r["mon"] if x.get("ma") == ma}, {None})
	with patch("vagabond.kiem_banh.TIEN_TO_THEM_TAY", (ma,)):
		frappe.db.set_value("Item", ma, "is_stock_item", 1, update_modified=False)
		la("là bánh thì không phải đồ kèm", {x.get("kem") for r in dong().values() for x in r["mon"] if x.get("ma") == ma}, {None})

	k = "web:" + dw
	with _vai("All", "Sales User", "Giám đốc"):
		la("giám đốc xem: không tính", so_don.da_mo(k), {"ghi": 0})
	with _vai("All", "Accounts User"):
		la("Kế toán xem: không tính", so_don.da_mo(k), {"ghi": 0})
	la("chưa ghi gì, nhãn còn", (_xem(k), co(dw)), ([], 1))
	cu_nguoi = frappe.session.user
	try:
		frappe.set_user("Guest")
		nem("người ngoài", lambda: so_don.da_mo(k), frappe.PermissionError)
	finally:
		frappe.set_user(cu_nguoi)
	with _vai(*SALES):
		nem("mã lạ", lambda: so_don.da_mo("web:KHONG-CO-1186"))
		nem("loại chứng từ lạ", lambda: so_don.da_mo("user:Administrator"))
		la("Sales mở, mở lần hai", (so_don.da_mo(k), so_don.da_mo(k)), ({"ghi": 1}, {"ghi": 1}))
	la("đúng một dòng", [(x.reference_doctype, x.viewed_by) for x in _xem(k)], [("Vagabond Don Web", cu_nguoi)])
	w = dong().get(dw) or {}
	la("nhãn tắt cho mọi người, có tên người mở", (w.get("moi"), bool((w.get("mo_dau") or {}).get("ten"))), (None, True))
	la("không bút toán, hoá đơn, phiếu thu", _so_sach(m), (0, 0, 0))


@ca("v1186 thật: mốc ghi một lần; đơn web mới vào là Chưa xem, đơn Sales tự lên thì không; Sales mở mới tắt nhãn và ghi đúng một dòng, giám đốc, Kế toán xem thì còn; người ngoài, mã lạ bị chặn; không chứng từ kế toán")
def _moi():
	from vagabond.patches import v1186_moc_don_moi as V

	ma = _banh(270000)
	with _canh():
		don = _len(_p(ma, giam=0))
		if not don:
			return
		m = don["ma"]
		_keo()
		dw = _web(ma)
		with nen.singles_rieng(CD):
			_nhan_moi(V, dw, m, ma)

		r = khong_nem("tìm ba mã", lambda: T.tim("%s, %s DW-9912-99999" % (dw, m))) or {}
		la("ra đủ hai đơn, nói đúng mã không có", (sorted(x["ma"] for x in r.get("ds") or []), r.get("thieu")), (sorted([dw, m]), ["DW-9912-99999"]))
		la("một mã vẫn như cũ", T.tim(dw).get("thieu"), None)
