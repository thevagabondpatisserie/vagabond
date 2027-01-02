# -*- coding: utf-8 -*-
"""Khách tự dùng điểm trên link của đơn chat (anh Việt 27/12/2026). Phần THUẦN; phần chạm hệ ở diem_don.py.

Đơn trong sổ đơn ERP mang ba ô riêng, tách với ô giảm giá của Sales (total_discount) để Sales sửa giảm giá không xoá mất:
  giam_diem   số tiền khách được giảm từ điểm (so_don_erp_thuan.tinh_tien trừ vào tổng);
  diem_tru    số điểm đang giữ trong sổ điểm cho đơn này;
  diem_khach  hồ sơ khách bị trừ điểm.
Luật điểm như trang đặt bánh (v652, anh Việt 12/11/2026): tối đa 50% tiền bánh sau ưu đãi khác, không trừ phí giao,
tiền bánh còn lại không dưới mức tối thiểu."""

import math

from vagabond import so_don_erp_thuan as S

TIEN_TRA_TOI_THIEU = 10000  # OnePay không nhận dưới mức này: phần còn lại hoặc bằng 0, hoặc từ mức này trở lên


def tien_banh(o):
	"""Tiền bánh sau mọi giảm giá khác, chưa trừ điểm, chưa có phí giao và phụ thu."""
	giam = sum(S.so(x.get("total_discount")) for x in o.get("items") or []) + S.so(o.get("total_discount"))
	return max(0, int(round(S.so(o.get("total_price")) - giam)))


def dang_dung(o):
	"""(số điểm đang giữ, số tiền đã giảm)."""
	return int(S.so((o or {}).get("diem_tru"))), int(S.so((o or {}).get("giam_diem")))


def duoc_dung(o, so_du, con, c):
	"""(điểm, tiền) nhiều nhất khách dùng được cho đơn chưa dùng điểm. con: số khách còn phải trả. c: diem_otp._cd()."""
	from vagabond.diem_otp import tien_tu_diem, tran_dung_duoc

	con, qd = int(S.so(con)), S.so(c["quy_doi"])
	if con <= 0 or qd <= 0:
		return 0, 0
	tien = min(int(tien_tu_diem(tran_dung_duoc(tien_banh(o), so_du, qd, c["tran_pt"], c["bill_toi_thieu"]), qd)), con)
	if 0 < con - tien < TIEN_TRA_TOI_THIEU:
		tien = con - TIEN_TRA_TOI_THIEU
	diem = int(tien / qd) if tien > 0 else 0
	return (diem, int(tien_tu_diem(diem, qd))) if diem > 0 else (0, 0)


def con_giu(cu, moi, c):
	"""(điểm, tiền) đơn còn được giữ sau khi đổi từ cu sang moi (moi đã qua tinh_tien với số điểm đang giữ).
	Đơn huỷ: trả hết. Tiền bánh giảm: hạ về đúng mức tối đa. Khách đã trả nhiều hơn số phải trả (chuyển khoản theo mã QR
	cũ, hay Sales bớt món): trả lại đúng phần điểm thừa, để tiền khách chuyển nằm trọn trong đơn, không phải hoàn tiền."""
	from vagabond.diem_otp import tran_dung_duoc

	diem, tien = dang_dung(moi)
	if diem <= 0 or tien <= 0 or moi.get("status") in S.DA_HUY:
		return 0, 0
	gia, banh, muc = tien / diem, tien_banh(moi), tien
	if banh < tien_banh(cu):
		# Chỉ xét lại mức tối đa khi tiền bánh giảm: đổi cài đặt điểm không được làm đơn khách đã trả đủ thành thiếu tiền.
		n = tran_dung_duoc(banh, diem, gia, c["tran_pt"], c["bill_toi_thieu"])
		muc = tien if n >= diem else int(n * gia)
	du = int(S.so(moi.get("prepaid"))) - (banh + int(S.so(moi.get("shipping_fee"))) + int(S.so(moi.get("surcharge"))) - muc)
	muc = max(0, muc - max(0, du))
	return (diem if muc == tien else min(diem, int(math.ceil(muc / gia)))) if muc else 0, muc


def sau_sua(cu, tong, c):
	"""Số tiền điểm còn giảm nếu lưu bản đang sửa. tong: hop_thu_thuan.tinh_tong của bản đó, chưa trừ điểm."""
	return con_giu(cu, dict(cu, items=[], total_price=tong["tien_mon"], total_discount=tong["giam"], shipping_fee=tong["phi_khach"]), c)[1]


def dat(o, diem, tien, khach):
	"""Ghi ba ô điểm rồi tính lại tổng của đơn. Sửa thẳng o."""
	o.update({"diem_tru": int(diem), "giam_diem": int(tien), "diem_khach": khach if diem else ""})
	return S.tinh_tien(o)


def duoi_so(sdt):
	"""Ba số cuối để khách nhận ra số của mình, không lộ số."""
	so = "".join(x for x in str(sdt or "") if x.isdigit())
	return so[-3:] if len(so) >= 9 else ""


CAU = {
	"can_xac_thuc": "Quý khách vui lòng xác thực số điện thoại đặt bánh trước khi dùng điểm.",
	"da_doi": "Đơn hàng vừa có thay đổi. Quý khách vui lòng xem lại số tiền trên trang.",
	"khong": "Đơn hàng này hiện chưa dùng điểm được. Quý khách vui lòng tải lại trang.",
}
