# -*- coding: utf-8 -*-
"""Tin nhắn Facebook, Instagram của Sonneto trong Madeleine (anh Việt 29/12/2026).

Sonneto là hai kênh riêng, có công tắc Nhận, Trả lời riêng, để Sales luôn biết khách đang nhắn thương hiệu nào.
Gói tin của mọi Trang về chung một cửa (hop_thu_khach.meta); mã Trang, mã Instagram của Sonneto ghi ở Cài đặt lúc bấm
Đăng ký nhận tin Trang Sonneto nên tin tách đúng kênh ngay từ cửa. Trả lời luôn đi bằng mã của Trang Sonneto.

Trợ lý và các tin máy tự gửi đều soạn cho The Vagabond, nên máy KHÔNG tự đọc, KHÔNG soạn, KHÔNG tự gửi gì ở hai kênh
này: Sales trả lời. Nút Điền từ chat vẫn dùng được khi Sales tự bấm, vì nút đó chỉ chép ngày, địa chỉ, món vào đơn, không nói gì với khách.
Tệp này THUẦN, không chạm Frappe.
"""

FB, IG = "facebook_so", "instagram_so"
KENH = (FB, IG)
# Hai chip hiệu trong Madeleine, cùng chuỗi với HTK_HIEU của màn: Vagabond là mọi kênh trừ Sonneto.
LOC_HIEU = {"vgb": "!" + "|".join(KENH), "so": "|".join(KENH)}
_GOC = {FB: "facebook", IG: "instagram"}
O_TRANG, O_IG = "so_fb_trang", "so_ig_trang"
O_KENH = {FB: ("fbso_nhan", "fbso_gui"), IG: ("igso_nhan", "igso_gui")}
CHU_MAY = "Máy không tự gửi tin vào chat Sonneto."


def la(kenh):
	return kenh in _GOC


def goc(kenh):
	"""Nền tảng của kênh: Facebook Sonneto dùng đúng luật của Facebook (khuôn tin, giới hạn, tệp)."""
	return _GOC.get(kenh, kenh)


def bang_ma(trang, ig):
	"""{mã trong gói tin: kênh}. Ô trống thì không có dòng."""
	return {str(ma).strip(): kenh for ma, kenh in ((trang, FB), (ig, IG)) if str(ma or "").strip()}


def kenh_cua(kenh, ma_kenh, bang):
	"""Kênh thật của một gói: mã Trang là của Sonneto thì sang kênh Sonneto cùng nền tảng, còn lại giữ nguyên."""
	so = (bang or {}).get(str(ma_kenh or ""))
	return so if so and _GOC[so] == kenh else kenh
