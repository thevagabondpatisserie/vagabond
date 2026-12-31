# -*- coding: utf-8 -*-
"""Đơn đặt trước là hàng tặng ngay từ lúc lên đơn (v1297, anh Việt 31/12/2026: "chưa có nút để đánh dấu là Hàng tặng ở màn
lên đơn"). THUẦN: chỉ đọc danh sách lý do của hang_tang, không đọc cơ sở dữ liệu.

Đơn trong sổ đơn ERP mang ô hang_tang {"ma": mã lý do, "them": người nhận hay phần điền kèm}. Có ô đó thì đơn không thu đồng
nào (so_don_erp_thuan.tinh_tien), hoá đơn nháp vào luồng Hàng tặng với đúng lý do (ban_hang). KHÔNG duyệt thay ai:
quản lý, giám đốc duyệt như mọi đơn tặng rồi mới ghi sổ."""


def loi_ly_do(ma, them=""):
	"""Câu nói còn thiếu gì, "" là đủ. Cùng một phép với khối Hàng tặng ở Doanh số."""
	from vagabond import hang_tang

	return hang_tang.soan_ly_do(ma, them)[2]


def cau_ly_do(ma, them=""):
	from vagabond import hang_tang

	return hang_tang.soan_ly_do(ma, them)[1]


def sach(v):
	"""Ô hang_tang của đơn: {"ma","them"} khi đủ lý do, None khi bỏ dấu tặng. Thiếu lý do thì ném ValueError."""
	if not v:
		return None
	if not isinstance(v, dict):
		raise ValueError("Lý do tặng không đọc được.")
	ma, them = str(v.get("ma") or "").strip().upper(), " ".join(str(v.get("them") or "").split())[:140]
	loi = loi_ly_do(ma, them)
	if loi:
		raise ValueError(loi)
	return {"ma": ma, "them": them}


def cho_hoa_don(o, pt_dang_co="", do_may=0, co_dong=False):
	"""Ba ô Hàng tặng cho hoá đơn nháp của đơn, None khi không phải việc của máy: đơn không tặng, khách lỡ trả tiền,
	hoặc người đã tự chọn phương thức trên hoá đơn."""
	from vagabond import hang_tang

	g = (o or {}).get("hang_tang")
	if not isinstance(g, dict) or float((o or {}).get("prepaid") or 0) > 0.5 or co_dong:
		return None
	if str(pt_dang_co or "").strip() and not do_may:
		return None
	loai, ly, loi = hang_tang.soan_ly_do(g.get("ma"), g.get("them"))
	return None if loi else {"vgb_tang_loai": loai, "vgb_tang_ly_do": ly, "vgb_tang_ma_ly_do": g["ma"]}


def ds_ly_do():
	"""Danh sách loại và lý do cho thẻ Tạo đơn, cùng nguồn với màn Doanh số."""
	from vagabond import hang_tang as H

	return {"loai": [{"k": k, "ten": H.CHIP_LOAI.get(k, ten), "can_anh": 1 if H.can_anh(k) else 0} for k, ten in H.LOAI_TANG],
		"ly_do": [{"ma": m, "loai": lo, "nhan": nhan, "can": can, "nhan_can": H.NHAN_CAN.get(can, "")} for m, lo, nhan, can in H.LY_DO_SAN]}
