"""v780 ca TÍCH HỢP: Sửa đơn chat đã lên ERP (anh Việt chọn 1A, 10/12/2026).

Đi đúng cửa của app trên ERPNext thật:
  1. Lập phiếu đặt chat bằng `don_chat_erp.lap_phieu_dat` (như ca v747), mã trong không
     gian riêng của ca (VGB0001D...., không bao giờ là mã thật).
  2. `sua_don._tinh_trang` trên phiếu thật: còn sửa được (chưa giao, chưa xuất hoá đơn,
     chưa có lệnh sản xuất, không vận đơn).
  3. `sua_don._cap_nhat_erp`: đổi số lượng món cũ, thêm món mới, đổi ngày nhận, khung giờ,
     lời chúc qua cửa Update Items của ERPNext. Phiếu vẫn đã ghi sổ, cùng tên, cùng mã VGB;
     tổng phiếu bằng tổng thẻ Tạo đơn (hop_thu_thuan.tinh_tong), giảm giá giữ nguyên; dòng
     món cũ sửa tại chỗ (cùng tên dòng); chưa có bút toán (phiếu đặt không ghi sổ cái).
  4. Hai lần cùng bản sửa cho cùng tổng (chạy lại không cộng dồn).

Cổng kế toán: phiếu đặt không sinh bút toán; tiền đã trả vẫn đọc từ phiếu thu của đơn
(don_chat_erp.tom_tat), không có đường ghi sổ mới. Dữ liệu giả, cách ly (H8 loại 15):
khách, món, mẫu thuế không mặc định đều của riêng ca; mọi chứng từ trong điểm lưu và lùi lại.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import don_chat_erp as dce
from vagabond import hop_thu_thuan as t
from vagabond import sua_don as sd
from vagabond import sua_don_thuan as S
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _ban_nhap, _khach, _mau_thue, _mop_ck
from vagabond.khung.kiem_that.thu_ma_don_vgb_778 import _ma_ca_vgb


class _DonGia(frappe._dict):
	"""Dòng đơn chat của ca (không ghi bảng Vagabond Don Hop Thu thật)."""

	def as_dict(self):
		return dict(self)


@ca("v780 Sửa đơn ERP: Update Items đổi số lượng, thêm món, đổi ngày giờ, lời chúc trên phiếu đặt đã ghi sổ; cùng phiếu, cùng mã, dòng cũ sửa tại chỗ; tổng bằng tổng thẻ, giữ giảm giá; không bút toán; sửa lại cùng bản không cộng dồn")
def _sua_erp():
	ct = nen.cong_ty()
	_mop_ck()
	ma = _mon(None)
	ma2 = _mon(None)
	phi = _mon(None)
	nap = _mau_thue(ct)
	khach = _khach()
	p = _ban_nhap(ma)
	with patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", nap), patch.object(dce, "_ma_moi", _ma_ca_vgb), \
			patch("vagabond.ban_hang._item_phi_giao", lambda: phi):
		so = khong_nem("lập phiếu đặt", lambda: dce.lap_phieu_dat("KT780-" + frappe.generate_hash(length=12), p, khach,
			"Sales Kiểm", "Facebook", {"nhan": "Điểm kiểm"}))
	if not so:
		return
	nen._DA_TAO.append(("Sales Order", so.name))
	so.reload()
	dong_cu = {d.item_code: d.name for d in so.items}
	d = _DonGia(name="DHT-KT780", ma_don=so.vgb_cht_ma, phieu_dat=so.name, don_pancake="", trang_thai="Đã lên đơn")
	n, tt = sd._tinh_trang(d, p)
	la("phiếu mới lập còn sửa được", (n, S.ly_do_khoa(n, tt)), ("ERP", ""))

	p2 = dict(p, ngay=str(add_days(today(), 4)), khung_gio="15h - 17h", loi_chuc="Chúc mừng kiểm 780",
		mon=[{"ma": ma, "sl": 3, "gia": 27000, "ten": "Món kiểm"}, {"ma": ma2, "sl": 1, "gia": 15000, "ten": "Món kiểm 2"}])
	mong = t.tinh_tong(p2["mon"], p2["phi_giao"], p2["mien_phi"], p2["giam"], 0)["tong"]
	with patch("vagabond.ban_hang._item_phi_giao", lambda: phi):
		tong = khong_nem("cập nhật phiếu đặt", lambda: sd._cap_nhat_erp(d, p2))
	so.reload()
	la("tổng trả về = tổng thẻ = tổng phiếu", (tong, flt(so.rounded_total) or flt(so.grand_total)), (mong, float(mong)))
	la("vẫn đã ghi sổ, cùng mã", (so.docstatus, so.vgb_cht_ma), (1, d.ma_don))
	la("dòng: món cũ sửa tại chỗ, món mới thêm, phí giao giữ",
		sorted((x.item_code, flt(x.qty), flt(x.rate), x.name == dong_cu.get(x.item_code)) for x in so.items),
		sorted([(ma, 3.0, 27000.0, True), (ma2, 1.0, 15000.0, False), (phi, 1.0, 30000.0, True)]))
	la("giảm giá giữ nguyên", flt(so.discount_amount), 4000.0)
	la("ngày nhận, khung giờ, lời chúc", (str(so.delivery_date), so.vgb_cht_khung, so.vgb_cht_loi_chuc),
		(p2["ngay"], "15h - 17h", "Chúc mừng kiểm 780"))
	dung("mọi dòng nhận ngày giao mới", all(str(x.delivery_date) == p2["ngay"] for x in so.items))
	la("không bút toán", frappe.db.count("GL Entry", {"voucher_no": so.name}), 0)
	with patch("vagabond.ban_hang._item_phi_giao", lambda: phi):
		lai = khong_nem("cập nhật lại cùng bản", lambda: sd._cap_nhat_erp(d, p2))
	so.reload()
	la("sửa lại cùng bản: tổng không cộng dồn, số dòng giữ", (lai, len(so.items)), (mong, 3))
	tt = dce.tom_tat(so.name)
	la("tiền của đơn đọc từ phiếu thu, chưa trả", (tt["da_chuyen"], tt["con_lai"]), (0, float(mong)))
