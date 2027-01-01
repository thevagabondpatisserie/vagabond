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


def theo_hoa_don(o, si, thu_tien_mat):
	"""THUẦN: người đổi cách trả của hoá đơn ở Doanh số thì đơn đổi theo, để Vận đơn, link thanh toán và trang của khách
	cùng một số còn phải thu (Codex #1347). Trả (hang_tang mới của đơn, ba ô cách trả của thẻ Tạo đơn), None khi không đổi gì:
	cách trả do máy đoán, bill tạm tính, đơn khách đã trả tiền mà ghi tặng, lý do chưa đủ."""
	from vagabond import hang_tang

	si, cu = si or {}, (o or {}).get("hang_tang") or None
	pt = str(si.get("vgb_pt_thanh_toan") or "").strip()
	if not pt or int(si.get("vgb_pt_do_may") or 0) or int(si.get("vgb_tam_tinh") or 0) or int(si.get("vgb_huy") or 0):
		return None
	if pt != hang_tang.PT_TANG:
		return (None, {"thanh_toan": "tien_mat" if thu_tien_mat else "chuyen_khoan", "tang_ma": "", "tang_them": ""}) if cu else None
	if float((o or {}).get("prepaid") or 0) > 0.5:
		return None
	ma, ly = si.get("vgb_tang_ma_ly_do"), str(si.get("vgb_tang_ly_do") or "").strip()
	dau = str((hang_tang.ly_do_theo_ma(ma) or {}).get("nhan") or "") + ": "
	try:
		moi = sach({"ma": ma, "them": ly[len(dau):] if ly.startswith(dau) else ""})
	except ValueError:
		return None
	return None if moi == cu else (moi, {"thanh_toan": "hang_tang", "tang_ma": moi["ma"], "tang_them": moi["them"]})


def ds_ly_do():
	"""Danh sách loại và lý do cho thẻ Tạo đơn, cùng nguồn với màn Doanh số."""
	from vagabond import hang_tang as H

	return {"loai": [{"k": k, "ten": H.CHIP_LOAI.get(k, ten), "can_anh": 1 if H.can_anh(k) else 0} for k, ten in H.LOAI_TANG],
		"ly_do": [{"ma": m, "loai": lo, "nhan": nhan, "can": can, "nhan_can": H.NHAN_CAN.get(can, "")} for m, lo, nhan, can in H.LY_DO_SAN]}
