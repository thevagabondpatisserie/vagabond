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
import unicodedata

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
	"hoi_gia": "Hỏi mua", "hoi_vi": "Hỏi mua", "dat_don": "Chốt đơn", "muon_dat": "Hỏi mua", "khieu_nai": "Khiếu nại",
	"gio_giao": "Hỏi thông tin", "chao_hoi": "Khác", "khac": "Khác",
	# v811 (#774 mục 7.3): chủ đề mới của trợ lý.
	"tu_van_chon": "Hỏi mua", "con_banh": "Hỏi mua", "bao_quan": "Hỏi thông tin", "thong_tin_quan": "Hỏi thông tin",
	"hoi_don": "Hỏi thông tin", "thanh_toan": "Chốt đơn",
}

# Việc gợi ý được phép, và chữ trên nút. Không có việc nào tự gửi khách: nút chỉ mở đúng
# màn (Gửi món, Gửi form, Gửi QR đều còn bước xác nhận của Sales) hoặc chèn câu vào ô soạn.
VIEC = ("lap_lai", "mo_tao_don", "gui_mon", "hoi_thieu", "cau_mau", "gui_form", "gui_qr", "huy_don", "hoan_don", "co_san")
# Việc máy chủ tự quyết theo dữ liệu, mô hình không được tự thêm.
VIEC_MAY = ("lap_lai", "mo_tao_don", "huy_don", "hoan_don", "co_san")
CHU_VIEC = {
	"lap_lai": "Dùng lại đơn trước",
	"mo_tao_don": "Mở Tạo đơn",
	"gui_mon": "Gửi món",
	"hoi_thieu": "Chèn câu hỏi",
	"cau_mau": "Chèn câu mẫu",
	"gui_form": "Gửi form",
	"gui_qr": "Gửi QR",
	"huy_don": "Huỷ đơn",
	"hoan_don": "Hoàn tiền",
	"co_san": "Gửi bánh có sẵn",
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
		if ma not in VIEC or ma in VIEC_MAY or ma in da:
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


# BL-12 (kiểm thử Sales 11/12): hội thoại Khiếu nại không gợi ý việc bán (dùng lại đơn, mở Tạo đơn, gửi món,
# form, QR); Sales xử lý khiếu nại trước, chỉ còn câu mẫu và câu hỏi.
VIEC_BAN = ("lap_lai", "mo_tao_don", "gui_mon", "gui_form", "gui_qr")


def viec_cuoi(goi_y, dien, co_nhap_du=False, lap_lai=False, loai=""):
	"""THUẦN: danh sách việc hiện cho Sales. Khách đã nói đủ (theo trợ lý) hoặc nháp đã đủ ô
	thì "Mở Tạo đơn" đứng đầu. Khách nói "lấy như lần trước" (lap_lai, máy chủ dò sau đơn
	trước) thì "Dùng lại đơn trước" đứng đầu: Sales bấm mới chép, máy không tự dùng lại.
	Tối đa TRAN_VIEC việc, mỗi loại một lần."""
	viec = [v for v in (goi_y or {}).get("viec") or [] if isinstance(v, dict) and v.get("ma") in VIEC and v.get("ma") not in VIEC_MAY]
	if co_nhap_du or du_thong_tin(dien):
		viec = [{"ma": "mo_tao_don"}] + [v for v in viec if v["ma"] not in ("hoi_thieu", "gui_form")]
	if lap_lai:
		viec = [{"ma": "lap_lai"}] + viec
	if loai == "Khiếu nại":
		viec = [v for v in viec if v["ma"] not in VIEC_BAN]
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


# BL-07: trợ lý đọc lại quá lâu (lịch chạy trễ, lỗi) thì mở khoá việc theo tin cũ để Sales không bị kẹt.
DANG_DOC_TOI_DA_GIAY = 600


def dang_doc(goi_y_cho, bay_gio, tin_khach_luc=None, goi_y_luc=None):
	"""THUẦN (BL-07, kiểm thử Sales 11/12): khách đã nhắn thêm, trợ lý sắp đọc lại hay đang đọc. Gợi ý cũ
	tạm khoá tới khi có gợi ý mới, nhưng không quá DANG_DOC_TOI_DA_GIAY.

	Hai dấu hiệu, dấu nào có cũng khoá:
	  - goi_y_cho: lượt đọc đang hẹn (chưa tới lượt quét);
	  - tin khách mới nhất (tin_khach_luc) mới hơn tin gợi ý đã đọc (goi_y_luc): lượt quét đã nhận
	    và xoá hẹn, việc nền đang đọc mà chưa ghi kết quả (Codex #736 vòng 2)."""
	if goi_y_cho and (bay_gio - goi_y_cho).total_seconds() <= DANG_DOC_TOI_DA_GIAY:
		return 1
	a, b = _dt(tin_khach_luc), _dt(goi_y_luc)
	if a is not None and (b is None or a > b) and (bay_gio - a).total_seconds() <= DANG_DOC_TOI_DA_GIAY:
		return 1
	return 0


CHO_KET_GIAY = 180


def goi_y_cu(tin_khach_luc, goi_y_luc, bay_gio, loi=None, cho_giay=CHO_KET_GIAY):
	"""THUẦN (v810, anh Việt 14/12/2026: Gợi ý treo "đang đọc tin mới" với tóm tắt của lượt cũ).
	Trả (an_cu, ly_do):
	  - an_cu = 1 khi khách đã nhắn mới hơn tin gợi ý đã đọc: KHÔNG hiện tóm tắt, việc của lượt cũ,
	    dù chờ bao lâu (trước đây quá 10 phút thì tóm tắt cũ hiện lại như của tin mới);
	  - ly_do: quá cho_giay mà chưa có gợi ý mới thì nói vì sao (loi: {"luc_tin", "ly_do"} doc_mot ghi
	    khi dừng sớm, chỉ dùng khi ghi cho đúng tin mới nhất), để Sales biết mà làm tay."""
	a, b = _dt(tin_khach_luc), _dt(goi_y_luc)
	if a is None or (b is not None and a <= b):
		return 0, ""
	if (bay_gio - a).total_seconds() <= cho_giay:
		return 1, ""
	loi = loi or {}
	c = _dt(loi.get("luc_tin"))
	if loi.get("ly_do") and c is not None and c >= a:
		return 1, "Trợ lý chưa đọc được tin mới: %s. Sales làm tay." % loi["ly_do"]
	return 1, "Trợ lý chưa đọc được tin mới (việc nền chậm hoặc lỗi). Sales làm tay."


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


# ---------------------------------------------------------------- căn cứ tự điền
# Anh Việt (#716, 10/12/2026): tự điền phải có căn cứ từ tin khách SAU đơn trước, kiểm ở máy
# chủ. Hội thoại cũ vẫn đưa trợ lý để tóm tắt, nhưng mỗi ô trợ lý trích phải tìm thấy trong
# chữ căn cứ; ô không có căn cứ thì bỏ (thà để trống cho Sales điền còn hơn chép đơn cũ).

_CHU_CHUNG_MON = frozenset(("banh", "cake", "the", "vagabond", "hop", "size", "co", "cai", "set", "mini", "lon", "nho",
	"vi", "loai", "kem", "va", "voi", "cua", "tiem", "patisserie"))


def bo_dau(s):
	"""THUẦN: chữ thường, bỏ dấu tiếng Việt, mọi ký tự khác chữ số thành dấu cách."""
	s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
	s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
	return " ".join(re.sub(r"[^0-9a-z]+", " ", s).split())


def chia_tin(tin, moc_don):
	"""THUẦN: (tin cũ, tin mới) theo lúc đơn trước lên. Chưa có đơn trước thì mọi tin là mới.
	tin: [{chieu, noi_dung, luc}], cũ trước."""
	moc = _dt(moc_don) if moc_don else None
	if moc is None:
		return [], list(tin or [])
	cu, moi = [], []
	for x in tin or []:
		lc = _dt(x.get("luc"))
		(moi if lc is not None and lc > moc else cu).append(x)
	return cu, moi


def tin_can_cu(tin, moc_don):
	"""THUẦN: các tin làm căn cứ cho tự điền. Có đơn trước: chỉ tin KHÁCH sau lúc đơn trước lên
	(tin tiệm sau đơn, như tin xác nhận đơn, nhắc lại đơn cũ nên không tính). Chưa có đơn:
	cả hội thoại (Sales có thể ghi lại điều khách nói qua điện thoại)."""
	cu, moi = chia_tin(tin, moc_don)
	if moc_don:
		moi = [x for x in moi if x.get("chieu") == "Vào"]
	return moi


def chu_can_cu(tin, moc_don):
	"""THUẦN: chữ của tin_can_cu, nối từng dòng."""
	return "\n".join(str(x.get("noi_dung") or "") for x in tin_can_cu(tin, moc_don))


def ngay_tin(tin, hom_nay=None):
	"""THUẦN: [(chữ, ngày gửi YYYY-MM-DD)] của từng tin căn cứ. Codex #716 vòng 4: "mai" tính từ
	ngày KHÁCH GỬI tin đó, không từ ngày máy xử lý (khách nhắn 23:59, trợ lý đọc sau nửa đêm,
	hay Sales bấm Điền từ chat hôm sau). Tin không rõ lúc gửi thì lấy hom_nay."""
	ra = []
	for x in tin or []:
		lc = _dt(x.get("luc"))
		ra.append((str(x.get("noi_dung") or ""), lc.date().isoformat() if lc else (str(hom_nay or "")[:10] or None)))
	return ra


def _so(s):
	d = re.sub(r"\D", "", str(s or ""))
	return d[-9:] if len(d) >= 9 else d


def _co_tu(gt, tu, ti_le):
	"""Tỉ lệ từ (đã bỏ dấu) của giá trị nằm trong căn cứ đạt ti_le."""
	ds = [w for w in bo_dau(gt).split() if len(w) >= 2 or w.isdigit()]
	if not ds:
		return False
	return sum(1 for w in ds if w in tu) >= ti_le * len(ds)


# Codex #716 vòng 2: ngày, giờ phải KHỚP GIÁ TRỊ trợ lý điền, không chỉ "có nhắc một mốc".
# Chữ số đọc bản bỏ dấu nhưng GIỮ dấu câu (24/12 là ngày, 14:30 là giờ). Chữ đọc bản CÓ DẤU vì bỏ dấu
# là lẫn: "tới" thành "toi" (tối), "một" thành "mot" (mốt). Cả câu không dấu thì mới đọc bản không dấu.
# "9-11h" là giờ, không phải ngày 9/11: bỏ cặp số đứng ngay trước h, g, giờ.
_RE_NGAY_SO = re.compile(r"(?<![\d/.:-])(\d{1,2})\s*[/.-]\s*(\d{1,2})(?:\s*[/.-]\s*\d{2,4})?(?![\d:])(?!\s*(?:h|g)(?![a-z]))(?!\s*gio\b)")
# Codex #716 vòng 3: "ngày 24/12" đã có tháng ở _RE_NGAY_SO, không thêm mốc "ngày 24" thiếu tháng.
_RE_NGAY_THU = re.compile(r"\bngay\s+(\d{1,2})(?:\s+thang\s+(\d{1,2}))?\b(?!\s*[/.-]\s*\d)")
_RE_THU_SO = re.compile(r"\bthu\s*([2-7])\b")
_NGAY_CHU = (
	("mai", "mai", ("cach", 1)), ("mốt", None, ("cach", 2)), ("hôm nay", "hom nay", ("cach", 0)),
	("bữa nay", "bua nay", ("cach", 0)), ("thứ hai", "thu hai", ("thu", 0)), ("thứ ba", "thu ba", ("thu", 1)),
	("thứ tư", "thu tu", ("thu", 2)), ("thứ năm", "thu nam", ("thu", 3)), ("thứ sáu", "thu sau", ("thu", 4)),
	("thứ bảy", "thu bay", ("thu", 5)), ("chủ nhật", "chu nhat", ("thu", 6)), ("cn", "cn", ("thu", 6)),
	("cuối tuần", "cuoi tuan", ("thu", 5, 6)), ("đầu tuần", "dau tuan", ("thu", 0, 1)),
	("tuần sau", "tuan sau", ("khoang", 1, 14)), ("tuần tới", "tuan toi", ("khoang", 1, 14)),
	("tuần này", "tuan nay", ("khoang", 0, 6)), ("noel", "noel", ("le", (12, 24), (12, 25))),
	("giáng sinh", "giang sinh", ("le", (12, 24), (12, 25))),
)
_RE_GIO_SO = re.compile(r"(?<![\d/.])(\d{1,2})\s*(?:h|g|gio|:)(?![a-z])")
_GIO_CHU = (("sáng", "sang", 0, 11), ("trưa", "trua", 11, 13), ("chiều", "chieu", 13, 17), ("tối", "toi", 17, 23))


def _hai_ban(chu):
	"""(bản có dấu chữ thường, bản bỏ dấu giữ dấu câu, cả câu không dấu?)."""
	thuong = unicodedata.normalize("NFC", str(chu or "")).lower()
	kd = "".join(ch for ch in unicodedata.normalize("NFD", thuong.replace("đ", "d")) if unicodedata.category(ch) != "Mn")
	return thuong, kd, kd == thuong


def _co_chu(tu_dau, tu_kd, thuong, kd, khong_dau):
	"""Chữ có trong câu: tìm bản có dấu; câu không dấu thì tìm bản không dấu (nếu chữ có bản đó)."""
	if re.search(r"(?<!\w)%s(?!\w)" % re.escape(tu_dau), thuong):
		return True
	return bool(khong_dau and tu_kd and re.search(r"\b%s\b" % re.escape(tu_kd), kd))


def ngay_khop(ngay, chu, hom_nay=None):
	"""THUẦN: ngày trợ lý điền (YYYY-MM-DD) khớp điều khách viết. Khách ghi ngày bằng số thì phải
	trùng ngày (và tháng nếu có); ghi chữ (mai, thứ bảy, noel...) thì tính từ hom_nay. Không có gì
	xác nhận được thì False: thà bỏ ô còn hơn lấy ngày đơn cũ."""
	try:
		d = datetime.date.fromisoformat(str(ngay or "")[:10])
	except ValueError:
		return False
	thuong, kd, khong_dau = _hai_ban(chu)
	so = [(int(a), int(b)) for a, b in _RE_NGAY_SO.findall(kd) if 1 <= int(b) <= 12]
	so += [(int(a), int(b) if b else None) for a, b in _RE_NGAY_THU.findall(kd)]
	if so:
		return any(a == d.day and (b is None or b == d.month) for a, b in so)
	try:
		hn = datetime.date.fromisoformat(str(hom_nay or "")[:10])
	except ValueError:
		hn = None
	cach = (d - hn).days if hn else None
	luat = [l for tu_dau, tu_kd, l in _NGAY_CHU if _co_chu(tu_dau, tu_kd, thuong, kd, khong_dau)]
	luat += [("thu", int(x) - 2) for x in _RE_THU_SO.findall(bo_dau(thuong))]
	if not luat:
		return False
	if hn is None:
		return True
	for l in luat:
		if l[0] == "cach" and cach == l[1]:
			return True
		if l[0] == "thu" and cach is not None and 0 <= cach <= 13 and d.weekday() in l[1:]:
			return True
		if l[0] == "khoang" and cach is not None and l[1] <= cach <= l[2]:
			return True
		if l[0] == "le" and (d.month, d.day) in l[1:] and cach is not None and 0 <= cach <= 30:
			return True
	return False


def gio_khop(khung, chu):
	"""THUẦN: khung giờ trợ lý điền ("13h - 15h") khớp giờ khách viết. Giờ bằng số phải rơi vào
	khung (2h đọc cả 2h và 14h); chỉ có buổi (sáng, trưa, chiều, tối) thì khung phải thuộc buổi đó."""
	g = [int(x) for x in re.findall(r"\d{1,2}", str(khung or ""))]
	if not g:
		return False
	dau, cuoi = g[0], (g[1] if len(g) > 1 else g[0] + 2)
	thuong, kd, khong_dau = _hai_ban(chu)
	so = []
	for m in _RE_GIO_SO.finditer(kd):
		h = int(m.group(1))
		# Buổi ghi ngay sau giờ thì giữ ràng buộc đó: "9h tối" là 21h, "9h sáng" là 9h (cùng loại góp ý
		# Codex #716 vòng 3: không nới mốc khách đã ghi rõ).
		sau = _hai_ban(thuong[m.end():m.end() + 14])
		buoi = [b for tu_dau, tu_kd, b, _c in _GIO_CHU if _co_chu(tu_dau, tu_kd, *sau)]
		if h >= 12 or (buoi and buoi[0] < 11):
			so.append((h,))
		elif buoi:
			so.append((h + 12,) if buoi[0] >= 13 else (h, h + 12))
		else:
			so.append((h, h + 12))
	if so:
		return any(dau <= c <= cuoi for ds in so for c in ds)
	buoi = [(a, b) for tu_dau, tu_kd, a, b in _GIO_CHU if _co_chu(tu_dau, tu_kd, thuong, kd, khong_dau)]
	return any(a <= dau <= b for a, b in buoi)


_RE_TAI_QUAY = re.compile(r"\b(tu|toi|ghe|qua|den|ra)\s+(lay|nhan)\b|\blay\s+tai\b|\bnhan\s+tai\b|\btai\s+(tiem|quay|cua hang)\b")
_RE_GIAO = re.compile(r"\b(giao|ship|gui\s+(toi|den|ve)|chuyen\s+toi)\b")
_RE_LAP_LAI = re.compile(r"\b(nhu|giong|y nhu|theo)\s+(lan|don|hom|bua|dot)\s+(truoc|cu|roi|ky truoc|hom truoc)\b|"
	r"\bnhu\s+cu\b|\bdia chi cu\b|\bnhu\s+moi\s+lan\b|\blay\s+lai\s+(don|nhu|giong)\b|\bdat\s+lai\s+(don|nhu|giong)\b")


# BL-03 (kiểm thử Sales 11/12): "không giao địa chỉ cũ", "đừng lấy như lần trước" là phủ định, không phải lặp lại.
# Codex #736: xét từ phủ định trên chữ CÒN DẤU, vì bỏ dấu thì "dùng", "đúng" trùng "đừng". Chữ không dấu chỉ nhận
# những từ không lẫn được ("khong", "ko", "k"). Dấu câu ngắt vế: phủ định ở vế trước không tính.
_TU_PHU_DINH = frozenset(("không", "khong", "ko", "k", "hông", "hổng", "đừng", "chẳng", "chả", "khỏi"))
_TU_TRUOC_TOI_DA = 2


def _co_phu_dinh_truoc(tu, i):
	"""THUẦN: trong vế câu chứa từ thứ i, có từ phủ định đứng ngay trước (cách tối đa _TU_TRUOC_TOI_DA từ)."""
	for k in range(i - 1, max(-1, i - 2 - _TU_TRUOC_TOI_DA), -1):
		if tu[k] is None:
			return False
		if tu[k] in _TU_PHU_DINH:
			return True
	return False


def muon_lap_lai(chu):
	"""THUẦN: khách nói kiểu "lấy như lần trước", "địa chỉ cũ", "đặt lại như đơn trước".
	Cụm có từ phủ định đứng trước trong cùng vế (không, đừng, chẳng...) không tính."""
	tu, khop, vi_tri = [], [], []
	for x in re.findall(r"\w+|[,.!?;:]", unicodedata.normalize("NFC", str(chu or "").lower()), re.UNICODE):
		if not re.match(r"\w", x, re.UNICODE):
			tu.append(None)
			continue
		for w in bo_dau(x).split():
			vi_tri.append((len(" ".join(khop)) + (1 if khop else 0), len(tu)))
			khop.append(w)
			tu.append(x)
	chuoi = " ".join(khop)
	dau = dict(vi_tri)
	for m in _RE_LAP_LAI.finditer(chuoi):
		i = dau.get(m.start())
		if i is None or not _co_phu_dinh_truoc(tu, i):
			return True
	return False


def _mon_co_can_cu(ten, ma, tu, chu_so):
	"""Món có căn cứ: mã món, hoặc một từ riêng (không phải từ chung như bánh, hộp) của tên món
	nằm trong căn cứ."""
	if ma and bo_dau(ma) and bo_dau(ma) in chu_so:
		return True
	rieng = [w for w in bo_dau(ten).split() if len(w) >= 3 and not w.isdigit() and w not in _CHU_CHUNG_MON]
	return any(w in tu for w in rieng)


def loc_can_cu(dien, chu, ten_mon=None, goi_y_mon=None, chua_khop=None, hom_nay=None, tin_ngay=None):
	"""THUẦN: chỉ giữ ô trợ lý trích có căn cứ trong `chu` (chu_can_cu). Kiểm TỪNG ô, không lấy
	một tin mới để xác nhận thay mọi ô. ten_mon: {mã: tên}. Ngày, giờ phải khớp giá trị (ngay_khop,
	gio_khop; "mai", "thứ bảy" tính từ ngày gửi từng tin trong tin_ngay, không có thì từ hom_nay).
	Trả (dien, goi_y_mon, chua_khop).
	Ô lạ (không có luật kiểm) bị bỏ."""
	dien = dict(dien or {})
	chu_so = bo_dau(chu)
	tu = set(chu_so.split())
	so = re.sub(r"\D", "", str(chu or ""))
	ra = {}
	for k in ("ten", "ten_nhan"):
		if dien.get(k) and _co_tu(dien[k], tu, 1.0):
			ra[k] = dien[k]
	for k in ("sdt", "sdt_nhan"):
		v = _so(dien.get(k))
		if len(v) >= 9 and v in so:
			ra[k] = dien[k]
	if dien.get("dia_chi") and _co_tu(dien["dia_chi"], tu, 0.7):
		ra["dia_chi"] = dien["dia_chi"]
	for k in ("loi_chuc", "ghi_chu"):
		if dien.get(k) and _co_tu(dien[k], tu, 0.6):
			ra[k] = dien[k]
	# tin_ngay (ngay_tin): đối chiếu ngày theo TỪNG tin với ngày gửi tin đó; không có thì cả chữ theo hom_nay.
	if dien.get("ngay") and (any(ngay_khop(dien["ngay"], c, n) for c, n in tin_ngay) if tin_ngay
			else ngay_khop(dien["ngay"], chu, hom_nay)):
		ra["ngay"] = dien["ngay"]
	if dien.get("khung_gio") and gio_khop(dien["khung_gio"], chu):
		ra["khung_gio"] = dien["khung_gio"]
	if "tai_quay" in dien:
		if int(dien["tai_quay"] or 0) and _RE_TAI_QUAY.search(chu_so):
			ra["tai_quay"] = 1
		elif not int(dien["tai_quay"] or 0) and (_RE_GIAO.search(chu_so) or ra.get("dia_chi")):
			ra["tai_quay"] = 0
	mon = [m for m in dien.get("mon") or [] if isinstance(m, dict)
		and _mon_co_can_cu((ten_mon or {}).get(m.get("ma")) or m.get("ten") or "", m.get("ma"), tu, chu_so)]
	if mon:
		ra["mon"] = mon
	gy = [g for g in goi_y_mon or [] if isinstance(g, dict) and _co_tu(g.get("ten"), tu, 0.5)]
	# chua_khop là danh sách TÊN món (chuỗi) như xu_ly_dien trả.
	ck = [g for g in chua_khop or [] if isinstance(g, str) and _co_tu(g, tu, 0.5)]
	return ra, gy, ck


O_LAP_LAI = ("ten", "sdt", "tai_quay", "dia_chi", "nguoi_nhan_la_nguoi_dat", "ten_nhan", "sdt_nhan")


def lay_lai_don(p):
	"""THUẦN: phần của đơn trước được chép khi Sales bấm "Dùng lại đơn trước": người đặt, người
	nhận, địa chỉ, món (mã, số lượng). Không chép ngày, khung giờ, lời chúc, ghi chú, phí giao."""
	p = p or {}
	ra = {k: p[k] for k in O_LAP_LAI if p.get(k) not in (None, "")}
	if int(p.get("tai_quay") or 0):
		ra.pop("dia_chi", None)
	if int(p.get("nguoi_nhan_la_nguoi_dat") or 0) or int(p.get("tai_quay") or 0):
		ra.pop("ten_nhan", None)
		ra.pop("sdt_nhan", None)
	mon = []
	for m in p.get("mon") or []:
		if isinstance(m, dict) and m.get("ma"):
			mon.append({"ma": str(m["ma"]), "sl": max(1, min(99, int(m.get("sl") or 1)))})
	if mon:
		ra["mon"] = mon
	return ra


# ---------------------------------------------------------------- khách hỏi bánh có sẵn
# v1226 (anh Việt 30/12/2026): khách hỏi "hôm nay bánh nào có sẵn" thì máy tra Kiểm bánh ngay, không chờ trợ lý đọc.
# Xét trên chữ bỏ dấu. Nhận câu hỏi CHUNG (loại nào, gì, còn bánh không); hỏi đích danh một món thì trợ lý lo.
_SAN = r"(co san|san khong|dang co|hien co|con san|hien tai|bay gio|gio nay|hom nay|hnay|bua nay|nay|chieu nay|toi nay|sang nay|trua nay|giao lien|giao ngay|ship lien|ship ngay|lay lien|lay ngay|mua lien|trong ngay|kip)"
_BANH = r"(banh|mau|loai|o banh|dong)"
_KEM = r"(\s+(kem|sinh nhat|snhat|sn|lanh|o|nho|noel|giang sinh|mua|size|sz|\d+\s*cm|\d+))*"
_KHONG = r"(khong|ko|k|kg|hong|hok|hem|kh)"
_RE_CO_SAN = tuple(re.compile(x) for x in (
	r"\b%s\b.*\b%s%s\s+(nao|gi)\b" % (_SAN, _BANH, _KEM),
	r"\b%s%s\s+(nao|gi)\b.*\b%s\b" % (_BANH, _KEM, _SAN),
	r"\b(co|con)\s+san\s+(%s%s\s+)?(nao|gi)\b" % (_BANH, _KEM),
	r"\bcon\s+(%s)%s\s+(nao|gi)\b" % (_BANH, _KEM),
	r"\bcon\s+banh%s\s+%s\b" % (_KEM, _KHONG),
	r"\bbanh%s\s+(co\s+)?san\b.*\b(hom nay|hnay|nay|lien|ngay)\b" % _KEM,
	r"\b(hom nay|hnay|nay)\b.*\bbanh%s\s+(co\s+)?san\b" % _KEM,
	r"\b(xin|gui|xem|cho)\b.*\b(mau|menu|banh)\b.*\b(co san|dang co|hien co)\b",
	r"\b(co|con)\s+banh%s\s+(co\s+)?san\b" % _KEM,
	r"\b(hom nay|hnay|nay)\b.*\b(co|con)\s+banh%s\s+%s\b" % (_KEM, _KHONG),
	r"\b(co|con)\s+banh%s\s+%s\b.*\b(hom nay|hnay)\b" % (_KEM, _KHONG),
	r"\b(hom nay|hnay|nay)\b.*\bcon\s+banh\s+(size|sz|nho)\b",
	r"\b(co|con)\s+san\s+banh%s\s*(giao|ship|khong|ko|k|kg|$)" % _KEM,
	r"\bbanh\s+(minh\s+|ben minh\s+)?co\s+san\s+(giao|ship)\b",
	r"\b(any|what|which)\b.*\b(cake|cakes)\b.*\b(available|today|in stock)\b",
))
# "bánh này", "bánh đó": khách trỏ một mẫu trong ảnh, không phải hỏi chung.
_RE_TRO = re.compile(r"\b(banh|mau|loai|o)\s+(nay|do|kia|ay)\b")
_RE_HOM_NAY = re.compile(r"\b(hom nay|hnay|bua nay|chieu nay|toi nay|sang nay|trua nay|bay gio|giao lien|ship lien|lay lien)\b")
_RE_NGAY_KHAC = re.compile(r"\b(ngay mai|mai|mot|ngay kia|tuan sau|thang sau|thu (hai|ba|tu|nam|sau|bay|[2-7])|chu nhat|cn|ngay \d{1,2}|\d{1,2} \d{1,2} \d{4}|tomorrow)\b")


def hoi_co_san(chu):
	"""THUẦN: tin này hỏi chung hôm nay tiệm có sẵn bánh gì. Hỏi cho ngày khác thì không (trừ khi có nói hôm nay)."""
	s = bo_dau(chu)
	if not s or len(s) > 400:
		return False
	if not _RE_HOM_NAY.search(s) and (_RE_NGAY_KHAC.search(s) or re.search(r"\b\d{1,2}\s*[/.-]\s*\d{1,2}\b", str(chu or ""))):
		return False
	s = _RE_TRO.sub(" ", s)
	return any(r.search(s) for r in _RE_CO_SAN)


def co_hoi_co_san(tin):
	"""THUẦN: trong các tin khách chưa được trả lời có câu hỏi bánh có sẵn. Khách hay ngắt một câu thành nhiều tin
	ngắn nên xét cả đoạn ghép; tin sau nói rõ ngày khác thì thôi."""
	tin = [str(x or "") for x in tin or []]
	ghep = " ".join(tin)
	if len(ghep) <= 160:
		return hoi_co_san(ghep)
	return any(hoi_co_san(x) for x in tin)


def co_hoi(chu):
	"""THUẦN: các cỡ bánh (cm) khách nhắc: "size 16", "16cm", "12-14cm"."""
	s = str(chu or "").lower()
	ra = set()
	for m in re.finditer(r"(?:\b(?:size|sz|cỡ|co)\s*)(\d{2})(?:\s*-\s*(\d{2}))?|\b(\d{2})(?:\s*-\s*(\d{2}))?\s*(?:cm|phân)", s):
		so = [int(x) for x in m.groups() if x]
		ra.update(range(so[0], so[-1] + 1) if len(so) > 1 and so[-1] - so[0] <= 10 else so)
	return {x for x in ra if 8 <= x <= 40}


TU_DONG_GIAY = 15


def chua_tra_loi(tin):
	"""THUẦN: chữ khách nhắn sau câu trả lời gần nhất của người. tin: [{chieu, nguon, noi_dung, luc}] cũ trước.
	Trợ lý, hệ thống gửi thì chưa tính là Sales đã trả lời; tin từ trang bật ra trong TU_DONG_GIAY giây sau tin khách
	là câu chào tự động của Facebook, Pancake."""
	ra, khach = [], None
	for x in tin or []:
		if x.get("chieu") == "Vào":
			khach = _dt(x.get("luc"))
			if str(x.get("noi_dung") or "").strip():
				ra.append(str(x["noi_dung"]))
			continue
		luc = _dt(x.get("luc"))
		if x.get("nguon") == "Trang hoặc Pancake" and khach and luc and (luc - khach).total_seconds() <= TU_DONG_GIAY:
			continue
		if x.get("nguon") in ("Sales", "Trang hoặc Pancake"):
			ra = []
	return ra
