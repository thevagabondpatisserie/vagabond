# -*- coding: utf-8 -*-
"""v777 Gợi ý cho Sales trong Chat tư vấn khách: phép THUẦN (không chạm Frappe).

Anh Việt 10/12/2026 (ảnh duyệt 2/3, 3/3 và prompt anh cùng Codex soạn): trợ lý tự xếp
loại chat (Hỏi mua, Chốt đơn, Khiếu nại, Hỏi thông tin, Khác), tóm tắt hai dòng và gợi ý
việc nên làm cho Sales; khách nhắn tới đâu, nháp đơn tự điền tới đó.

Luật giữ ở đây:
  - Loại chat chỉ là nhãn để Sales lọc và ưu tiên, KHÔNG thay trạng thái đơn hay bằng
    chứng khách đã chốt.
  - Gợi ý chỉ là việc NỘI BỘ trong danh sách cho phép (VIEC). Máy không tự gửi tin, tạo
    đơn, hoàn tiền hay ghi sổ; không chạy mã hay mở đường dẫn tuỳ ý mô hình trả về.
  - Ánh xạ rõ từ chủ đề cũ của trợ lý soạn câu (chu_de) sang loại chat: enum chu_de giữ
    nguyên để luật tự gửi (hop_thu_thuan.quyet_gui) không đổi.
"""

import datetime
import json
import re

LOAI_CHAT = ("Hỏi mua", "Chốt đơn", "Khiếu nại", "Hỏi thông tin", "Khác")
MA_LOAI = {"hoi_mua": "Hỏi mua", "chot_don": "Chốt đơn", "khieu_nai": "Khiếu nại",
	"hoi_thong_tin": "Hỏi thông tin", "khac": "Khác"}
GIAI_THICH_LOAI = {
	"Hỏi mua": "Khách hỏi món, giá, vị, cách đặt; chưa chốt.",
	"Chốt đơn": "Khách đã nói món, ngày nhận, muốn đặt.",
	"Khiếu nại": "Khách phàn nàn, xin hoàn tiền, đổi ngày giao. Trợ lý không tự gửi.",
	"Hỏi thông tin": "Hỏi giờ mở cửa, địa chỉ, phí giao, hoá đơn.",
	"Khác": "Chào hỏi, cảm ơn, tin không liên quan tới mua bánh.",
}
# Màu chip loại: đỏ cần xử cho khiếu nại; loại khác là nhãn trung tính (màu luôn kèm chữ).
MAU_LOAI = {"Khiếu nại": "do", "Chốt đơn": "xa", "Hỏi mua": "va", "Hỏi thông tin": "vi", "Khác": "xm"}

# Chủ đề của trợ lý soạn câu (hop_thu_tro_ly.LUAT_SALES_GUI_KHACH) -> loại chat.
LOAI_TU_CHU_DE = {
	"hoi_gia": "Hỏi mua", "hoi_vi": "Hỏi mua", "dat_don": "Chốt đơn", "khieu_nai": "Khiếu nại",
	"gio_giao": "Hỏi thông tin", "chao_hoi": "Khác", "khac": "Khác",
}

# Việc gợi ý được phép, và chữ trên nút. Không có việc nào tự gửi khách: nút chỉ mở đúng
# màn (Gửi món, Gửi form, Gửi QR đều còn bước xác nhận của Sales) hoặc chèn câu vào ô soạn.
VIEC = ("mo_tao_don", "gui_mon", "hoi_thieu", "cau_mau", "gui_form", "gui_qr")
CHU_VIEC = {
	"mo_tao_don": "Mở Tạo đơn",
	"gui_mon": "Gửi món",
	"hoi_thieu": "Chèn câu hỏi",
	"cau_mau": "Chèn câu mẫu",
	"gui_form": "Gửi form",
	"gui_qr": "Gửi QR",
}
TRAN_VIEC = 3
TRAN_MON_VIEC = 5
DAI_TOM_TAT = 240
DAI_CAU = 300

# Ô cần có để coi là khách đã nói đủ: tên, số, món, ngày; giao tận nơi thì thêm địa chỉ.
O_DU = ("ten", "sdt", "mon", "ngay")

LUAT_GOI_Y_THEM = """
NGOÀI các ô trên, thêm vào CÙNG khối JSON đó bốn khoá cho nhân viên Sales (chỉ Sales đọc, không gửi khách):
- loai: một trong hoi_mua (hỏi món, giá, vị, chưa chốt), chot_don (đã nói món và ngày, muốn đặt), khieu_nai (phàn nàn, xin hoàn tiền, đổi ngày giao đơn đã đặt), hoi_thong_tin (giờ mở cửa, địa chỉ, phí giao, hoá đơn), khac. Xếp theo tin MỚI NHẤT của khách; khách vừa khiếu nại thì luôn là khieu_nai.
- tom_tat: tối đa hai câu ngắn: khách cần gì, còn thiếu gì, tiệm đã hứa gì. Chỉ điều có trong hội thoại. Không chép số tài khoản, số thẻ.
- viec: tối đa 3 việc Sales nên làm tiếp, chọn trong:
  {"ma": "gui_mon", "mon": ["mã món"]} khi khách hỏi món hay giá (mã lấy đúng danh sách MÓN);
  {"ma": "hoi_thieu", "cau": "câu hỏi khách phần còn thiếu"} khi khách muốn đặt mà thiếu tên, số, ngày, địa chỉ; câu xưng em, gọi anh/chị;
  {"ma": "cau_mau", "ten": "tên câu mẫu"} khi một câu mẫu trong danh sách CÂU MẪU hợp;
  {"ma": "gui_form"} khi khách muốn tự điền thông tin đặt bánh;
  {"ma": "gui_qr"} khi khách đã có đơn và hỏi cách chuyển khoản.
Ví dụ đuôi khối: "loai": "chot_don", "tom_tat": "Chị đặt 2 Panettone làm quà, giao 24/12. Còn thiếu địa chỉ và số điện thoại.", "viec": [{"ma": "hoi_thieu", "cau": "Dạ chị cho em xin địa chỉ giao và số điện thoại người nhận ạ."}]
"""


def chu_loai(ma):
	"""THUẦN: mã loại mô hình trả (hoi_mua...) hoặc tên loại -> tên loại; lạ thì ""."""
	s = str(ma or "").strip()
	if s in LOAI_CHAT:
		return s
	return MA_LOAI.get(s.lower(), "")


def loai_tu_chu_de(chu_de):
	"""THUẦN: chủ đề của trợ lý soạn câu -> loại chat; chủ đề lạ là Khác."""
	return LOAI_TU_CHU_DE.get(str(chu_de or "").strip(), "Khác")


def _json(chu):
	s = str(chu or "").strip()
	m = re.search(r"\{.*\}", s, re.S)
	try:
		d = json.loads(m.group(0)) if m else {}
	except ValueError:
		d = {}
	return d if isinstance(d, dict) else {}


def doc_goi_y(chu, ma_mon=(), ten_cau_mau=(), co_so_tk=None):
	"""THUẦN: đọc phần Sales trong JSON mô hình trả. Chỉ giữ việc thuộc VIEC, mã món có
	trong ma_mon, câu mẫu có trong ten_cau_mau; câu có số tài khoản (co_so_tk trả khác rỗng)
	thì bỏ. Trả {loai, tom_tat, viec}."""
	d = _json(chu)
	ma_mon = set(ma_mon or ())
	ten_cau_mau = list(ten_cau_mau or ())
	kiem = co_so_tk or (lambda _s: "")

	def sach(v, n):
		v = re.sub(r"\s+", " ", str(v or "").strip()) if isinstance(v, (str, int, float)) else ""
		return "" if kiem(v) else v[:n]

	tom = sach(d.get("tom_tat"), DAI_TOM_TAT)
	viec, da = [], set()
	for x in d.get("viec") or []:
		if not isinstance(x, dict) or len(viec) >= TRAN_VIEC:
			continue
		ma = str(x.get("ma") or "").strip()
		if ma not in VIEC or ma == "mo_tao_don" or ma in da:
			continue
		v = {"ma": ma}
		if ma == "gui_mon":
			mon = [str(m) for m in (x.get("mon") or []) if str(m) in ma_mon][:TRAN_MON_VIEC]
			if not mon:
				continue
			v["mon"] = mon
		elif ma == "hoi_thieu":
			cau = sach(x.get("cau"), DAI_CAU)
			if len(cau) < 6:
				continue
			v["cau"] = cau
		elif ma == "cau_mau":
			ten = str(x.get("ten") or "").strip()
			if ten not in ten_cau_mau:
				continue
			v["ten"] = ten
		viec.append(v)
		da.add(ma)
	return {"loai": chu_loai(d.get("loai")), "tom_tat": tom, "viec": viec}


def du_thong_tin(dien):
	"""THUẦN: khách đã nói đủ để lên đơn chưa (theo ô trợ lý đọc được)."""
	dien = dien or {}
	if any(not dien.get(k) for k in O_DU):
		return False
	return bool(dien.get("tai_quay")) or bool(dien.get("dia_chi"))


def viec_cuoi(goi_y, dien, co_nhap_du=False):
	"""THUẦN: danh sách việc hiện cho Sales. Khách đã nói đủ (theo trợ lý) hoặc nháp đã đủ ô
	thì "Mở Tạo đơn" đứng đầu. Tối đa TRAN_VIEC việc, mỗi loại một lần."""
	viec = [v for v in (goi_y or {}).get("viec") or [] if isinstance(v, dict) and v.get("ma") in VIEC]
	if co_nhap_du or du_thong_tin(dien):
		viec = [{"ma": "mo_tao_don"}] + [v for v in viec if v["ma"] not in ("mo_tao_don", "hoi_thieu", "gui_form")]
	ra, da = [], set()
	for v in viec:
		if v["ma"] in da:
			continue
		da.add(v["ma"])
		ra.append(v)
	return ra[:TRAN_VIEC]


def chu_nut(v, ten_mon=None):
	"""THUẦN: chữ trên nút một việc. ten_mon: {mã: tên} để nút Gửi món nói rõ món."""
	ma = (v or {}).get("ma")
	if ma == "gui_mon":
		ten = [str((ten_mon or {}).get(m) or "") for m in v.get("mon") or []]
		ten = [x for x in ten if x]
		if len(ten) == 1:
			return "Gửi món " + ten[0][:40]
		if ten:
			return "Gửi %d món" % len(ten)
	if ma == "cau_mau" and v.get("ten"):
		return "Câu mẫu: " + str(v["ten"])[:30]
	return CHU_VIEC.get(ma, "")


def con_luot_tu_dong(da_dung, tran, de_danh):
	"""THUẦN: lượt tự đọc (không ai bấm) chỉ dùng tới tran - de_danh lượt mỗi ngày; phần để
	dành cho Sales bấm Điền từ chat tay."""
	return int(da_dung or 0) < max(0, int(tran) - int(de_danh))


def _dt(v):
	if isinstance(v, datetime.datetime):
		return v
	try:
		return datetime.datetime.fromisoformat(str(v or "").strip()[:26])
	except ValueError:
		return None


def moi_hon(moc_moi, moc_cu):
	"""THUẦN: kết quả theo tin lúc moc_moi được ghi đè kết quả theo moc_cu? Bằng nhau cũng
	ghi (chạy lại cùng tin không làm hỏng gì); moc_cu trống thì ghi. Kết quả về muộn của
	tin cũ hơn thì không ghi đè kết quả mới."""
	a, b = _dt(moc_moi), _dt(moc_cu)
	if a is None:
		return False
	return b is None or a >= b


def hen_doc(bay_gio, giay):
	"""THUẦN: lúc hẹn đọc lại = giây sau tin cuối (gom các tin rời khách gửi liên tiếp)."""
	return bay_gio + datetime.timedelta(seconds=int(giay))


def dien_sau_don(dien, co_tin_khach_sau_don):
	"""THUẦN: đơn trước đã lên mà khách chưa nhắn gì sau đó thì không có gì để điền cho
	nháp mới (không chép đơn cũ sang nháp mới)."""
	return dict(dien or {}) if co_tin_khach_sau_don else {}


def doc_luu(s):
	"""THUẦN: ô goi_y lưu JSON trên hội thoại -> dict (hỏng thì {})."""
	try:
		d = json.loads(s) if s else {}
	except (TypeError, ValueError):
		return {}
	return d if isinstance(d, dict) else {}
