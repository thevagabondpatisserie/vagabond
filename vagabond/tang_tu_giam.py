# -*- coding: utf-8 -*-
"""Đơn Sales giảm hết tiền vì tặng bánh thì máy nhận là Hàng tặng ngay lúc lên đơn (v1272). THUẦN.

Anh Việt 31/12/2026: "Anh muốn tất cả phải ghi sổ được trong ngày". Sales lên đơn trong Chat tư vấn khách, giảm
hết tiền kèm lý do "Bánh giveaway" thay vì chọn Hàng tặng. Hoá đơn thành 0 đ, không phương thức, máy báo chưa
nhận ra tiền khách trả và đơn không bao giờ ghi sổ được.

Chỉ đọc đúng dòng "Giảm N đ: lý do" mà app tự ghi vào ghi chú đơn (hop_thu_thuan.ghi_chu_don), và chỉ khi khách
không còn phải trả đồng nào. Điểm, mã ưu đãi, chuyển khoản không đi qua dòng này nên không bị nhận nhầm."""
import re

DONG_GIAM = re.compile(r"^\s*Giảm ([\d.]+) đ:\s*(.*?)\s*$")

# (mã lý do của hang_tang.LY_DO_SAN, các chữ nhận ra). Dòng đứng trước được xét trước.
CHU = (
	("M2", ("giveaway", "give away", "minigame", "mini game")),
	("M1", ("kol", "koc")),
	("M3", ("chụp hình", "chụp ảnh", "quay phim", "quay clip")),
	("T2", ("tài trợ",)),
	("D1", ("giao trễ",)),
	("D2", ("sót món", "sót đơn", "thiếu món")),
	("D3", ("bánh hỏng", "sai mẫu")),
	("V1", ("sinh nhật khách",)),
	("V3", ("cảm ơn khách", "cám ơn khách")),
)
CAN_TEN_NHAN = ("V", "D", "N")


def ly_do_giam(note):
	"""(số tiền giảm, lý do) ở dòng máy ghi; không có thì (0, "")."""
	for d in str(note or "").splitlines():
		m = DONG_GIAM.match(d)
		if m:
			return int(m.group(1).replace(".", "") or 0), m.group(2)
	return 0, ""


def nhan(note, con_phai_tra, da_tra=0, ten_khach=""):
	"""{"ma": mã lý do hoặc "", "them": phần điền kèm} khi đơn này là đơn tặng, không phải thì None.

	Không nhận ra lý do thì ma = K2 (Khác) và luôn cần Giám đốc xem; lý do quá ngắn thì để trống cho người khai."""
	giam, ly = ly_do_giam(note)
	if giam <= 0 or not ly or float(con_phai_tra or 0) > 0.5 or float(da_tra or 0) > 0.5:
		return None
	thuong = " ".join(ly.lower().split())
	for ma, chu in CHU:
		if any(re.search(r"(?<!\w)%s(?!\w)" % re.escape(c), thuong) for c in chu):
			ten = " ".join(str(ten_khach or "").split())
			return {"ma": ma, "them": ten if ma[0] in CAN_TEN_NHAN else ("%s, %s" % (ly, ten) if ten else ly)}
	return {"ma": "K2" if len(ly) >= 10 else "", "them": ly}
