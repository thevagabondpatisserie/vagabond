# -*- coding: utf-8 -*-
"""Ghi Error Log giãn: cùng tiêu đề tối đa một dòng trong N giờ (v904, 18/12/2026).

Màn Hôm nay của giám đốc đếm 141 dòng "mo_hinh_ai: het so du Anthropic" trong 24 giờ dù
mã chỉ định ghi 6 giờ một lần: cờ giãn để trong bộ nhớ đệm (cache) không giữ được giữa
các tiến trình. Ở đây đọc chính bảng Error Log, như don_web._bao_cau_hinh_thieu: dòng cùng
tiêu đề đã có trong N giờ qua thì thôi ghi, nên giãn đúng cả khi máy khởi động lại.

Chỉ dùng cho lời báo CẤU HÌNH hay TÌNH TRẠNG chung (hết số dư, chưa có nhóm nhận tin,
M-Invoice từ chối). Lỗi của TỪNG chứng từ (một đơn không đẩy được) vẫn ghi riêng từng dòng.
"""

GIO_MAC_DINH = 6
# Đầu tiêu đề của mọi lời ghi qua ghi(). Màn Hôm nay của giám đốc (suc_khoe_thuan.gom_loi_lap)
# coi MỘT dòng mang đầu tiêu đề này là lỗi còn đang lặp: dòng đã giãn thì không đếm đủ 5 dòng
# mà lỗi vẫn chưa hết (Codex #869). Thêm nơi gọi ghi() thì thêm đầu tiêu đề vào đây; ca
# thu_loi_gian_904 chặn nơi gọi nào quên.
TIEN_TO_GIAN = (
	"mo_hinh_ai: het so du Anthropic",
	"chu_ky_cqt: M-Invoice từ chối tải XML",
	"Zalo: chưa có nhóm nhận",
	"kenh_zalo: tin don hang lot tien",
	"hop_thu_khach: chưa lấy được tên khách",
	"pancake_tin: chưa lấy được tin",
	"pancake_tin: lỗi xử lý tin",
	"doi_chieu_tin:",
	"ban_hang: lech tong don Pancake",
	"ban_hang tu ghi so",
	"Don web: chua gui duoc su kien Meta",
	"Vagabond: Pancake chan the don web",
	"chi_phi_ai: có lượt gọi chưa ghi vào sổ",
	"Zalo giám đốc: chưa",
	"thong_bao: gui that bai",
	"zalo_phat_hanh: khong doc duoc ban tin",
	"van_don: đơn cũ không đọc được từ sổ đơn",
)
# Ô method của Error Log là Data 140 ký tự: so và ghi cùng một chuỗi đã cắt.
DAI_TIEU_DE = 140


def la_dong_gian(tieu_de):
	"""THUẦN: dòng Error Log này do ghi() để lại (một dòng thay cho cả loạt lỗi lặp)."""
	t = str(tieu_de or "").strip()
	return any(t.startswith(x) for x in TIEN_TO_GIAN)


def cat_tieu_de(tieu_de):
	"""THUẦN: tiêu đề đúng như sẽ nằm trong ô method."""
	return str(tieu_de or "").strip()[:DAI_TIEU_DE] or "Error"


def ghi(tieu_de, noi_dung, gio=GIO_MAC_DINH, fr=None):
	"""Ghi một dòng Error Log nếu trong `gio` giờ qua chưa có dòng cùng tiêu đề.
	Trả True khi đã ghi. Không bao giờ ném lỗi ra người gọi.

	fr: mô-đun frappe của nơi gọi (để ca kiểm thay frappe của mô-đun đó thì lời báo vẫn
	đi đúng chỗ). Bỏ trống thì dùng frappe thật."""
	if fr is None:
		import frappe as fr

	td = cat_tieu_de(tieu_de)
	try:
		from frappe.utils import add_to_date, now_datetime

		if fr.db.exists("Error Log", {"method": td, "creation": [">=", add_to_date(now_datetime(), hours=-gio)]}):
			return False
	except Exception:
		# Không đọc được bảng: thà ghi thừa một dòng còn hơn mất lời báo.
		pass
	try:
		fr.log_error(title=td, message=noi_dung)
		return True
	except Exception:
		return False
