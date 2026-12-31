# -*- coding: utf-8 -*-
"""Hướng dẫn máy: Cách dùng, Vệ sinh, Quy trình của từng thiết bị (anh Việt 31/12/2026).

Anh Việt: "trên cái thiết bị có phần hướng dẫn sử dụng không thì em làm luôn. Khi mà Kiên nhận trên app thì sẽ
đọc hướng dẫn sử dụng, vệ sinh, quy trình máy". Hiện ở màn Nhận tài sản và chi tiết máy.

Thứ tự lấy chữ của MỖI phần: chữ Kho đã sửa cho đúng máy đó, rồi bài soạn sẵn theo model, rồi bước vệ sinh theo
loại máy (bao_tri.buoc_ve_sinh, một nguồn). Phần nào không có chữ thì không hiện. Cả tệp THUẦN.
"""

PHAN = (("dung", "Cách dùng", "hd_dung"), ("ve_sinh", "Vệ sinh", "hd_ve_sinh"), ("quy_trinh", "Quy trình", "hd_quy_trinh"))
TOI_DA_BUOC = 15
TOI_DA_CHU = 300

# Bài soạn sẵn theo model. "khop": mọi chữ phải có trong hãng + model + tên máy (không phân biệt hoa thường).
# Cân đếm ALC: tên phím và cách lấy mẫu theo hướng dẫn của hai nơi bán cân này (canducphat.com, cantudongviet.com, đọc
# 31/12/2026) và tờ Counting Scale Quick Guide của Shinko Denshi (tránh gió, rung; về 0 trước lần đếm sau). Phần Vệ
# sinh và Quy trình tiệm tự soạn, chưa có tờ của hãng cho đúng model: có sách kèm máy thì đối chiếu rồi sửa trên app.
BAI = (
	{"khop": ("vibra", "alc"),
		"dung": (
			"Đặt cân trên mặt bàn phẳng, chắc, tránh quạt gió và chỗ rung.",
			"Bật cân, để trống mặt cân, chờ màn hình về 0. Chưa về 0 thì bấm ZERO.",
			"Đựng bằng khay, thùng: đặt khay trống lên, bấm TARE để trừ bì.",
			"Lấy mẫu: đếm tay 10 món đặt lên cân, gõ 10, bấm SMPL.",
			"Đặt hết hàng lên, đọc số lượng trên màn hình.",
			"Đổi sang món khác, hoặc tắt cân bật lại: lấy mẫu lại từ đầu. Gõ nhầm thì bấm CE.",
		),
		"ve_sinh": (
			"Tắt cân, rút điện trước khi lau.",
			"Lau mặt cân, bàn phím bằng khăn mềm hơi ẩm, rồi lau khô.",
			"Không xịt nước, không dùng cồn mạnh, không để bột, nước lọt vào khe dưới mặt cân.",
			"Đặt lại mặt cân cho khít, bật lên xem có về 0 không.",
		),
		"quy_trinh": (
			"Đầu ca: bật cân, bấm ZERO, cân thử một vật đã biết khối lượng. Lệch thì bấm Báo hỏng trên app.",
			"Nhận hàng: lấy mẫu, đếm, so với phiếu giao, rồi nhập số đếm được vào phiếu nhập trên app.",
			"Không đặt quá 30 kg kể cả khay. Đặt hàng nhẹ tay, không ném, không đè tay lên mặt cân.",
			"Không để hàng nằm trên cân khi không dùng. Muốn dời cân thì nhấc phần thân, không nhấc mặt cân.",
			"Cuối ca: bỏ hết hàng xuống, lau sạch, tắt cân.",
		)},
)


def _gon(s):
	return " ".join(str(s or "").split())


def tach_buoc(chu):
	"""Ô chữ mỗi dòng một bước ra danh sách bước. THUẦN."""
	ra = [_gon(x)[:TOI_DA_CHU] for x in str(chu or "").splitlines()]
	return [x for x in ra if x][:TOI_DA_BUOC]


def bai_cua(may):
	"""Bài soạn sẵn hợp với máy, không có thì {}. THUẦN."""
	chu = _gon(" ".join(str(may.get(k) or "") for k in ("hang", "model", "ten_may"))).lower()
	return next((b for b in BAI if all(k in chu for k in b["khop"])), {})


def huong_dan(may, buoc_vs=()):
	"""Ba phần hướng dẫn của một máy: [{k, ten, buoc, rieng}], bỏ phần trống. rieng=1 là Kho đã sửa. THUẦN."""
	bai, ra = bai_cua(may), []
	for k, ten, o in PHAN:
		rieng = tach_buoc(may.get(o))
		buoc = rieng or list(bai.get(k) or (buoc_vs if k == "ve_sinh" else ()))
		if buoc:
			ra.append({"k": k, "ten": ten, "buoc": buoc, "rieng": 1 if rieng else 0})
	return ra


def chuan_sua(d, may, buoc_vs=()):
	"""Chữ màn Sửa hướng dẫn gửi lên ra ô cần ghi. Phần không gửi thì không đụng; trống hoặc giống bài soạn sẵn thì
	ghi rỗng để máy tiếp tục theo bài soạn sẵn. THUẦN."""
	mau = {x["k"]: x["buoc"] for x in huong_dan({k: may.get(k) for k in ("hang", "model", "ten_may")}, buoc_vs)}
	ra = {}
	for k, _ten, o in PHAN:
		if (d or {}).get(k) is None:
			continue
		buoc = tach_buoc(d[k])
		ra[o] = "" if buoc == mau.get(k) else "\n".join(buoc)
	return ra
