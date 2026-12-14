# -*- coding: utf-8 -*-
"""v808 cách thanh toán "Trả tại cửa hàng" trên trang đặt bánh web (anh Việt chốt 14/12/2026).

Bẫy thật trước bản này: quầy hướng dẫn khách đặt web để được ưu đãi đơn đầu, khách
trả tiền mặt hoặc quẹt thẻ ở quầy, nhưng trang chỉ có ba cách trả trước nên quầy
chọn Thẻ ATM nội địa; đơn hiện "Thanh toán qua OnePay". Anh chọn: thêm MỘT cách
"Trả tại cửa hàng", cho cả đơn giao và tự lấy, chỉ khi ô Mã giới thiệu là số nhân
viên thật. Ca chốt:

  - Máy chủ chỉ nhận "quay" khi số giới thiệu là nhân viên; không thì về chuyển khoản.
  - Biên nhận: trạng thái tai_quay, số quầy phải thu, không mã QR, không nút thẻ;
    quầy thu xong (thu_ho_quay) thì Đã thanh toán.
  - Số quầy phải thu là đúng số online của đơn (một phép).
  - Sổ đơn điểm bán coi đơn Trả tại cửa hàng là chờ thanh toán tới khi quầy thu.
  - Trang cũ (trang_khach) hiện cùng câu, không mã QR.
  - Quét sao kê tự khớp không quét đơn Trả tại cửa hàng.
"""

import sys
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import thanh_toan_web_thuan as ttt  # noqa: E402
from vagabond import thu_ho_quay as q  # noqa: E402

SNAP = {"phi": {"trang_thai": "tu_lay"}, "uu_dai": {"giam": 50000}}


def _don(**k):
	d = {"name": "DW-2612-00808", "trang_thai": "Da nhan", "thanh_toan": "quay", "tien_banh": 650000,
		"trang_thai_phi": "tu_lay", "vgb_tt_trang_thai": "", "vgb_tt_da_thu": 0, "vgb_kenh": None}
	d.update(k)
	return d


@ca("v808 máy chủ nhận Trả tại cửa hàng chỉ khi Mã giới thiệu là nhân viên; không thì về chuyển khoản; cách khác giữ nguyên")
def _():
	la("có nhân viên", ttt.chuan_pt_don_moi("quay", nv_gioi_thieu=True), "quay")
	la("có nhân viên, chữ hoa, khoảng trắng", ttt.chuan_pt_don_moi(" QUAY ", nv_gioi_thieu=True), "quay")
	la("không có nhân viên", ttt.chuan_pt_don_moi("quay"), "bank")
	la("không có nhân viên, cổng thẻ tắt", ttt.chuan_pt_don_moi("quay", the_dung=False), "bank")
	la("có nhân viên vẫn không mở lại tiền mặt khi nhận (v675)", ttt.chuan_pt_don_moi("cash", nv_gioi_thieu=True), "bank")
	la("ba cách trả trước không đổi", [ttt.chuan_pt_don_moi(x, nv_gioi_thieu=True) for x in ("bank", "card", "atm")],
		["bank", "card", "atm"])
	la("nhãn", ttt.nhan_pt("quay"), "Trả tại cửa hàng")


@ca("v808 gioi_thieu.so_la_nhan_vien (đơn web gọi khi khách chọn Trả tại cửa hàng): đúng số ở ô Mã giới thiệu qua ten_theo_sdt; công tắc tắt hay không thấy là không")
def _():
	from vagabond import gioi_thieu

	goi = []

	def gia(so):
		goi.append(so)
		return "Thu" if so == "0900000808" else ""

	with patch.object(gioi_thieu, "ten_theo_sdt", side_effect=gia):
		la("số nhân viên, có dấu cách", gioi_thieu.so_la_nhan_vien("0900 000 808"), True)
		la("số lạ", gioi_thieu.so_la_nhan_vien("0911111111"), False)
		la("ô trống không hỏi máy", gioi_thieu.so_la_nhan_vien(""), False)
		la("số quá ngắn không hỏi máy", gioi_thieu.so_la_nhan_vien("12345"), False)
	la("chỉ hỏi hai số hợp lệ", goi, ["0900000808", "0911111111"])
	with patch.object(gioi_thieu, "bat", return_value=False):
		la("công tắc giới thiệu tắt", gioi_thieu.so_la_nhan_vien("0900000808"), False)


@ca("v808 biên nhận Trả tại cửa hàng: chờ quầy thu đúng số online, không mã QR, không thẻ; quầy thu xong là Đã thanh toán; huỷ giữ huỷ")
def _():
	tien = ttt.tien_ban_ghi(_don(), SNAP)
	k = ttt.khoi_bien_nhan("quay", tien, "", 0, "", False)
	la("trạng thái, số", (k["trang_thai"], k["con"], k["con_chu"]), ("tai_quay", 600000, "600.000 đ"))
	la("số quầy phải thu là MỘT phép với màn Thu tiền đơn web", float(k["con"]), q.con_phai_thu(_don(), SNAP))
	dung("không có mã QR, không có thẻ", not any(x in k for x in ("ck", "the", "the_tat")))
	thu = _don(**{q.O_SO: 600000, q.O_PT: "Tiền mặt", q.O_QUAY: "TCV"})
	b = q.khoi_bien_nhan(k, thu)
	la("quầy đã thu", (b["trang_thai"], b["con"], b["cach_thu"]), ("da_thu", 0, "Tiền mặt tại cửa hàng"))
	la("huỷ", ttt.khoi_bien_nhan("quay", tien, "", 0, "", True)["trang_thai"], "huy")
	la("tiền mặt khi nhận (đơn cũ) không đổi", ttt.khoi_bien_nhan("cash", tien, "", 0, "", False)["trang_thai"], "tien_mat")


@ca("v808 thanh_toan_web.khoi_thanh_toan: đơn Trả tại cửa hàng không dựng mã VietQR hay link OnePay; quét sao kê không quét cách này")
def _():
	import json

	from vagabond import thanh_toan_web as tw

	d = _don(snapshot=json.dumps(SNAP))
	with patch.object(tw, "_tk", side_effect=AssertionError("không được dựng tài khoản nhận")):
		k = tw.khoi_thanh_toan(d, SNAP)
	la("trạng thái", k["trang_thai"], "tai_quay")
	dung("không ck, không thẻ", not any(x in k for x in ("ck", "the")))
	dung("quét sao kê bỏ qua", "quay" not in tw.QUET_CACH)


@ca("v808 sổ đơn điểm bán: Trả tại cửa hàng là chờ thanh toán tới khi quầy thu; tiền mặt khi nhận (đơn cũ) vẫn chờ giao")
def _():
	from vagabond import so_don_thuan as t

	la("chưa thu", t.tt_web("Da nhan", "", "quay"), "cho_tt")
	la("quầy đã thu", t.tt_web("Da nhan", "Da thu", "quay"), "cho_giao")
	la("đơn cũ tiền mặt", t.tt_web("Da nhan", "", "cash"), "cho_giao")


@ca("v808 trang cũ (trang_khach): khối Trả tại cửa hàng có số tiền, không mã QR, không nút thẻ")
def _():
	from vagabond import trang_khach

	html = trang_khach.khoi_thanh_toan_html({"trang_thai": "tai_quay", "con_chu": "600.000 đ"})
	dung("có câu và số", "600.000 đ" in html and "TRẢ TẠI CỬA HÀNG" in html)
	dung("không QR, không thẻ", "bn-tt-qr" not in html and "nut chinh" not in html)


if __name__ == "__main__":
	sys.exit(0)
