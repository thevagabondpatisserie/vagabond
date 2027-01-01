"""v1347 ca TÍCH HỢP (Loan Anh báo 01/01/2027): cửa hàng khách hẹn lấy và điểm phân công, lịch sử thanh toán, biên nhận.

Chỉ đọc và đổi nơi lấy: tổng đơn, số đã trả giữ nguyên, không bút toán, hoá đơn, phiếu thu. Dữ liệu giả, cách ly như
thu_so_don_erp_965."""

from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import frappe

from vagabond import don_erp as E
from vagabond import so_don
from vagabond import sua_don as SD
from vagabond import van_don as vd
from vagabond.khung.kiem_that.nen import ca, khong_nem, la
from vagabond.khung.kiem_that.thu_so_don_erp_965 import CUA_HANG, NGAY, _banh, _canh, _keo, _len, _p, _so_sach, _vd

HAI = [dict(CUA_HANG, ten_ngan="KT965"), {"ma": "KT966", "ten": "Tiệm Kiểm 966", "ten_ngan": "KT966", "ngan": "KT966", "nhan": "Nhận tại Tiệm Kiểm 966", "dia_chi": "66 Đường Mẫu"}]


@contextmanager
def _hai_tiem():
	with _canh(), ExitStack() as st:
		st.enter_context(patch("vagabond.pickup.ds", lambda *a, **k: HAI))
		st.enter_context(patch.object(so_don, "_ds_diem", lambda: HAI))
		yield


def _dong(ma):
	return next((r for r in (khong_nem("mở màn Đơn hàng", lambda: so_don.danh_sach(NGAY, NGAY)) or {}).get("rows") or [] if r.get("pancake_id") == ma), {})


@ca("v1347 thật: phân công khác nơi khách hẹn thì báo lệch; khách đổi cửa hàng thì đơn, vận đơn, biên nhận theo, tiền giữ nguyên; không chứng từ kế toán")
def _doi_noi():
	banh = _banh(270000)
	with _hai_tiem():
		d = _len(_p(banh, tai_quay=1, dia_chi="", phi_giao=0, giam=0))
		if not d:
			return
		ma = d["ma"]
		_keo()
		la("bảng phân công biết nơi khách hẹn", (next(x for x in vd.danh_sach(NGAY) if x.name == _vd(ma).name).get("diem_hen"), vd.dau_chong_nham(_vd(ma).name)["diem_hen"]), ("KT965", "KT965"))
		khong_nem("phân công nhầm", lambda: vd.gan_shipper(_vd(ma).name, diem="KT966"))
		_keo()
		la("giữ điểm đã chọn, báo lệch", (_vd(ma).diem_pickup, _dong(ma)["vdo"].get("lech_diem")), ("KT966", {"ma": "KT965", "don": "KT965", "gan": "KT966"}))
		khong_nem("phân công lại cho đúng", lambda: vd.gan_shipper(_vd(ma).name, diem="KT965"))
		la("hết lệch", _dong(ma)["vdo"].get("lech_diem"), None)
		x = khong_nem("khách đổi cửa hàng, xem trước", lambda: SD.doi_tu_lay(ma, "KT966", 1)) or {}
		la("tiền giữ nguyên", (x.get("doi"), x.get("tong_cu"), x.get("tong_moi"), x.get("loi")), (1, 540000, 540000, []))
		khong_nem("đổi", lambda: SD.doi_tu_lay(ma, "KT966", 0, x.get("phien_ban")))
		_keo()
		la("đơn, vận đơn, dòng đơn cùng một nơi", (E.mo(ma)["don"]["p"]["cua_hang"], _vd(ma).diem_pickup, _dong(ma).get("diem"), _dong(ma)["vdo"].get("lech_diem")), ("KT966", "KT966", "KT966", None))
		la("bấm lại không đổi gì", SD.doi_tu_lay(ma, "KT966", 1), {"doi": 0})
		cu = {"tu_lay": 1, "diem_lay_ten": "Tên trên web", "dia_chi": "9 Đường Giả"}
		la("biên nhận chỉ tới nơi mới; chưa đổi thì giữ tên trên web", (E.diem_lay_moi(ma, cu)["diem_lay_ten"], E.diem_lay_moi(ma, dict(cu, dia_chi="66 Đường Mẫu"))["diem_lay_ten"]), ("66 Đường Mẫu", "Tên trên web"))
		la("không chứng từ", _so_sach(ma), (0, 0, 0))


@ca("v1347 thật: lịch sử thanh toán đọc đúng vết Ghi đã trả, tổng bằng Đã trả; chỉ đọc nên không đổi đơn")
def _lich_su():
	banh = _banh(270000)
	with _hai_tiem():
		d = _len(_p(banh, phi_giao=0, giam=0))
		if not d:
			return
		ma = d["ma"]
		la("chưa trả", d["lan_tra"], [])
		khong_nem("lần một", lambda: E.ghi_da_tra(ma, "tien_mat", 100000))
		khong_nem("lần hai", lambda: E.ghi_da_tra(ma, "tien_mat", 250000))
		x = khong_nem("quẹt thẻ", lambda: E.ghi_da_tra(ma, "the", 90000)) or {}
		la("từng lần", sorted((k["cach"], k["tien"], bool(k["luc"])) for k in x["lan_tra"]), [("Quẹt thẻ", 90000, True), ("Tiền mặt", 100000, True), ("Tiền mặt", 150000, True)])
		la("bằng Đã trả", (sum(k["tien"] for k in x["lan_tra"]), x["tien"]["da_tra"]), (340000, 340000))
		sua = frappe.db.get_value("Vagabond So Don", ma, "modified")
		E.mo(ma)
		la("mở xem không đổi đơn", frappe.db.get_value("Vagabond So Don", ma, "modified"), sua)
		la("không chứng từ", _so_sach(ma), (0, 0, 0))
