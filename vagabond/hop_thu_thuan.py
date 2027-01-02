# -*- coding: utf-8 -*-
"""v729 Chat tư vấn khách đa kênh: phần THUẦN (không chạm Frappe, không gọi mạng).

Anh Việt giao 06/12/2026, duyệt đủ bản vẽ 07/12/2026: Sales trả lời khách
Facebook, Instagram, Zalo OA, WhatsApp ngay trong app, hồ sơ khách gộp một
nơi, trợ lý soạn câu trả lời, lên đơn ngay cạnh hội thoại. Thay Pancake dần,
giữ Pancake qua Noel.

Điều kiện cứng của anh: KHÔNG được để Trang Facebook bị khoá. Nên:
  - chỉ dùng API chính thức (Messenger Platform, Instagram Messaging,
    WhatsApp Cloud API, Zalo OA Open API), không giả lập trình duyệt;
  - chỉ nhắn trong cửa sổ cho phép của từng kênh (`cua_so`), hết giờ thì
    màn hình bảo Sales gọi điện hoặc nhắn Zalo;
  - KHÔNG BAO GIỜ gửi số tài khoản ngân hàng vào chat (Trang cũ bị khoá vì
    nghi vấn rửa tiền). `so_tai_khoan_trong` chặn ở cửa gửi, kể cả câu
    Sales tự gõ; khách trả tiền bằng mã QR hoặc link thanh toán của đơn.

Mọi hàm ở đây nhận dữ liệu thô, trả dữ liệu thô để ca kiểm tầng khung gọi
thẳng. Phần chạm hệ ở hop_thu.py, hop_thu_don.py, hop_thu_tro_ly.py.
"""

import hashlib
import re
import unicodedata

from vagabond import form_qc_ten as FQ, hang_tang_don, kenh_sonneto as SO, pancake_tin_thuan as P, trich_tin
from vagabond.so_don_erp_thuan import la_ma as la_so_don

KENH = ("facebook", "instagram", SO.FB, SO.IG, "tiktok", "zalo", "zalo_cn", "zalo_rieng", "whatsapp", FQ.KENH)
TEN_KENH = {"facebook": "Facebook", "instagram": "Instagram", SO.FB: "Facebook Sonneto", SO.IG: "Instagram Sonneto", "tiktok": "TikTok", "zalo": "Zalo", "zalo_cn": "Zalo cá nhân", "zalo_rieng": "Zalo riêng", "whatsapp": "WhatsApp", FQ.KENH: FQ.TEN}

# Cửa sổ được nhắn tính từ tin cuối của KHÁCH (giờ).
# - Messenger, Instagram: 24 giờ (chuẩn của Meta). Ngoài 24 giờ phải có thẻ
#   tin (HUMAN_AGENT cần Meta xét duyệt), nên hệ thống không gửi.
# - WhatsApp: 24 giờ phiên chăm sóc; ngoài đó chỉ gửi được tin mẫu.
# - TikTok: 48 giờ, tối đa 10 tin liền nhau khi khách chưa trả lời (v979, qua Pancake).
# - Zalo OA: tin tư vấn gửi được trong 7 ngày sau tương tác của khách, trong
#   48 giờ đầu không tính phí (bảng giá gói Tăng trưởng).
# - Form quảng cáo: không nhắn được, 30 ngày là hạn nằm ở Chưa trả lời để Sales gọi (v1411).
# - Zalo cá nhân: Zalo không đặt hạn; 30 ngày để khách cũ không nằm mãi ở Chưa trả lời (v1066).
CUA_SO_GIO = {"facebook": 24, "instagram": 24, SO.FB: 24, SO.IG: 24, "tiktok": 48, "whatsapp": 24, "zalo": 168, "zalo_cn": 720, "zalo_rieng": 720, FQ.KENH: 720}
MIEN_PHI_GIO = {"facebook": 24, "instagram": 24, SO.FB: 24, SO.IG: 24, "tiktok": 48, "whatsapp": 24, "zalo": 48, "zalo_cn": 720, "zalo_rieng": 720, FQ.KENH: 720}


def may_im(kenh):
	"""THUẦN: kênh mà trợ lý không đọc, không soạn, máy không tự gửi gì: hai kênh Sonneto và Form quảng cáo. MỘT nơi trả lời."""
	return SO.la(kenh) or kenh == FQ.KENH


GIAI_DOAN = ("Mới hỏi", "Tư vấn", "Lên đơn", "Thanh toán", "Đã nhận")
GIAI_THICH_GIAI_DOAN = {
	"Mới hỏi": "Khách vừa nhắn, chưa ai tư vấn.",
	"Tư vấn": "Sales đang trả lời câu hỏi về món, giá, ngày giao.",
	"Lên đơn": "Đang lập đơn cho khách, chưa gửi mã thanh toán.",
	"Thanh toán": "Đã gửi mã QR hoặc link, chờ khách trả tiền.",
	"Đã nhận": "Khách đã trả đủ tiền đơn hoặc đã nhận bánh; lần hỏi này xong.",
}

# Chip trạng thái của một dòng hội thoại: (mã, chữ, màu). Màu theo chuẩn 2b:
# đỏ cần xử, vàng chờ, xanh xong, xám hết hạn.
TT_CHUA_TRA_LOI = "chua_tra_loi"
TT_DA_DOC = "da_doc"
TT_HUA = "hua_nhan_lai"
TT_CHO_TT = "cho_thanh_toan"
TT_HET_GIO = "het_gio"
TT_DA_TRA_LOI = "da_tra_loi"
# Trợ lý tự trả lời mà chưa nhân viên nào mở xem (anh Việt 02/01/2027): không được trông như Sales đã trả lời.
TT_MAY = "may_tra_loi"
# v1219: khách hỏi dở đã có câu nhắn lại soạn sẵn. Chỉ là chip lọc, dòng vẫn mang trạng thái chính.
TT_NHAC = "nen_nhan_lai"
TT_DONG = {
	TT_CHUA_TRA_LOI: ("Chưa trả lời", "do"),
	TT_DA_DOC: ("Đã đọc", "va"),
	TT_HUA: ("Hứa nhắn lại", "va"),
	TT_CHO_TT: ("Chờ thanh toán", "va"),
	TT_HET_GIO: ("Hết giờ nhắn", "xm"),
	TT_DA_TRA_LOI: ("Đã trả lời", "xa"),
	TT_MAY: ("Máy đã trả lời", "ai"),
}
# Chip lọc hàng một, theo thứ tự trên màn. "cua_toi": Sales phụ trách là mình (người trả lời đầu tiên tự
# thành Sales phụ trách, cap_sau_gui); v751 đưa lên thứ hai như các hộp chat khác (anh Việt 08/12).
LOC_TT = ("", "cua_toi", TT_CHUA_TRA_LOI, TT_DA_DOC, TT_MAY, TT_NHAC, TT_CHO_TT, TT_HUA, TT_HET_GIO)
TEN_LOC_TT = {"": "Tất cả", TT_CHUA_TRA_LOI: "Chưa trả lời", TT_DA_DOC: "Đã đọc, chưa trả lời", "cua_toi": "Của tôi", TT_HUA: "Hứa nhắn lại",
	TT_MAY: "Máy đã trả lời", TT_NHAC: "Nên nhắn lại", TT_CHO_TT: "Chờ thanh toán", TT_HET_GIO: "Hết giờ nhắn"}
# v1116 (anh Việt chọn 27/12/2026 "Đọc xong là rời danh sách"): khách ở Chưa trả lời khi còn tin CHƯA AI ĐỌC. Mở đọc rồi mà
# chưa trả lời thì sang Đã đọc, chưa trả lời để cuối ca lướt lại, không mất khách. MỘT nguồn cho danh sách, số trang chủ,
# chuông Chat khách (chuong_chat), nút Khách chờ tiếp theo (khach_cho) và Cần làm hôm nay.
DK_CHUA_DOC = "h.cho_tra_loi = 1 and ifnull(h.so_chua_doc, 0) > 0"
DK_DA_DOC = "h.cho_tra_loi = 1 and ifnull(h.so_chua_doc, 0) = 0 and ifnull(h.hua_nhan_lai, 0) = 0"
# Khách nhắn tiếp thì về Chưa trả lời, không đếm ở đây nữa. Cùng luật với con_may() của từng dòng.
DK_MAY = "h.may_dap = 1 and ifnull(h.cho_tra_loi, 0) = 0"
# Chip khoảng ngày (theo tin cuối): số ngày, 0 là mọi lúc.
LOC_NGAY = (1, 7, 30, 0)
TEN_LOC_NGAY = {1: "Hôm nay", 7: "7 ngày", 30: "30 ngày", 0: "Mọi lúc"}

LOAI_TIN = ("Chữ", "Ảnh", "Tệp", "Nhãn dán", "Vị trí", "Khác", "Thẻ món")
CHIEU = ("Vào", "Ra", "Nội bộ")

# Ba chế độ của trợ lý (anh Việt chọn Duyệt từng tin lúc mới bật).
CHE_DO = ("duyet_tung_tin", "duyet_quan_trong", "tu_dong")
TEN_CHE_DO = {
	"duyet_tung_tin": "Duyệt từng tin",
	"duyet_quan_trong": "Duyệt tin quan trọng",
	"tu_dong": "Tự động",
}
GIAI_THICH_CHE_DO = {
	"duyet_tung_tin": "Trợ lý soạn sẵn, Sales bấm Gửi mới tới khách. Nên dùng mùa Noel và lúc mới bật.",
	"duyet_quan_trong": "Trợ lý tự trả lời câu hỏi thường gặp (giá, vị, giờ giao). Tin quan trọng chờ Sales duyệt.",
	"tu_dong": "Trợ lý tự trả lời mọi tin trong giờ làm việc. Việc ngoài quy định chuyển cho Sales.",
}
CHE_DO_MAC_DINH = "duyet_tung_tin"
# Chủ đề trợ lý tự trả lời được ở chế độ Duyệt tin quan trọng.
CHU_DE_THUONG = ("hoi_gia", "hoi_vi", "gio_giao", "chao_hoi")

# Nhóm tin quan trọng: luôn chờ Sales duyệt dù chế độ nào. (mã, chip, giải thích)
NHOM_QUAN_TRONG = (
	("nhan_don", "Nhận đơn", "Khách chốt đơn, đổi ngày, đổi món."),
	("khieu_nai", "Khiếu nại", "Khách chê bánh, giao trễ, giao sai."),
	("hoan_tien", "Hoàn tiền", "Khách xin huỷ đơn hoặc trả lại tiền."),
	("don_lon", "Đơn trên 3 triệu", "Trong tin có số tiền từ 3.000.000 đ."),
	("giam_gia", "Giảm giá", "Câu trả lời có nhắc giảm giá, tặng kèm."),
	("tieng_anh", "Tiếng Anh", "Khách viết tiếng Anh."),
	("doanh_nghiep", "Quà doanh nghiệp", "Công ty đặt quà, xin hoá đơn VAT."),
)
MA_QUAN_TRONG = tuple(x[0] for x in NHOM_QUAN_TRONG)
# Bốn nhóm bật sẵn (bản vẽ 6 anh duyệt). Giảm giá luôn bật, không tắt được.
QUAN_TRONG_MAC_DINH = ("nhan_don", "khieu_nai", "hoan_tien", "don_lon", "giam_gia")
QUAN_TRONG_LUON = ("giam_gia",)
DON_LON = 3000000

GIO_LAM_MAC_DINH = ("08:00", "21:00")
CAU_HEN_MAC_DINH = ("Dạ The Vagabond đã nhận tin của mình. Ngoài giờ làm việc nên sáng mai từ 8 giờ "
	"Sales sẽ trả lời mình ngay ạ. Cảm ơn mình đã nhắn The Vagabond ❤️")

# Hình thức thanh toán của thẻ Tạo đơn (giá trị lưu, chữ chip, giải thích).
THANH_TOAN = (
	("chuyen_khoan", "Chuyển khoản QR", "Gửi link của đơn. Trên link khách vẫn chọn trả thẻ được."),
	("the", "Thẻ qua link", "Gửi link của đơn. Trên link khách vẫn chọn chuyển khoản được."),
	("tien_mat", "Tiền mặt", "Khách trả khi nhận bánh."),
	("hang_tang", "Hàng tặng", "The Vagabond tặng, khách không trả tiền. Hoá đơn vẫn xuất nguyên giá, ghi là hàng tặng; giám đốc duyệt rồi máy mới ghi sổ."),
)
TANG = "hang_tang"  # v1297: đơn tặng, không thu đồng nào ở mọi đường (tin, link, vận đơn)
MA_THANH_TOAN = tuple(x[0] for x in THANH_TOAN)
TEN_TRA = {x[0]: x[1] for x in THANH_TOAN}


# ---------------------------------------------------------------- chữ

def bo_dau(s):
	"""Chữ thường bỏ dấu tiếng Việt (đ thành d), để so khớp từ khoá."""
	s = unicodedata.normalize("NFD", str(s or "").lower())
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return s.replace("đ", "d")


def _co_tu(chu_bo_dau, tu_khoa):
	"""Có từ khoá đứng riêng (không nằm giữa một từ khác)."""
	for t in tu_khoa:
		if re.search(r"(?<![a-z0-9])" + re.escape(t) + r"(?![a-z0-9])", chu_bo_dau):
			return True
	return False


# ---------------------------------------------------------------- số tài khoản

_URL = re.compile(r"(?i)\bhttps?://\S+|\bwww\.\S+")
# Link ảnh QR do trang ngoài dựng từ số tài khoản (VietQR, SePay...) chở luôn số
# tài khoản trong đường dẫn: chặn như gõ số tài khoản. Link trang QR của đơn
# (order.thevagabondpatisserie.com/tt?m=...) chỉ mang mã băm, không chặn.
_URL_LO_TK = re.compile(r"(?i)(vietqr|sepay|payos|casso|qrcode|qr\.|/qr/|[?&](acc|account|accountno|stk|bank)=)")
_CUM_SO = re.compile(r"\d(?:[\d .\-]*\d)?")
_TIEN = re.compile(r"^\d{1,3}(?:[.,]\d{3})+$")
_SAU_TIEN = re.compile(r"^\s*(?:đ|d\b|vnd|vnđ|k\b|nghin|ngan|tr\b|trieu|dong)", re.I)
TU_KHOA_TK = ("stk", "tk", "ck", "so tk", "so tai khoan", "tai khoan", "tk ngan hang", "account number", "acc no",
	"a/c", "bank account", "chuyen vao", "ck vao", "chuyen khoan vao", "so the")
NGAN_HANG = ("vietcombank", "vcb", "techcombank", "tcb", "mbbank", "mb bank", "acb", "vietinbank", "bidv",
	"agribank", "tpbank", "vpbank", "sacombank", "shinhan", "hdbank", "ocb", "vib", "msb", "eximbank",
	"seabank", "lpbank", "momo", "zalopay", "timo", "cake by vpbank", "nam a bank", "abbank", "pvcombank")
DAU_SO_DI_DONG = frozenset(
	"32 33 34 35 36 37 38 39 52 55 56 58 59 70 76 77 78 79 "
	"81 82 83 84 85 86 87 88 89 90 91 92 93 94 96 97 98 99".split())


def _la_so_dien_thoai(so):
	"""Chuỗi chữ số trông như số di động Việt Nam (cùng bảng đầu số với lib.sdt)."""
	if so.startswith("84") and len(so) == 11:
		so = "0" + so[2:]
	return len(so) == 10 and so[0] == "0" and so[1:3] in DAU_SO_DI_DONG


def so_tai_khoan_trong(chu):
	"""Cụm chữ số trông như số tài khoản ngân hàng trong một câu, hoặc "".

	Chặn khi:
	  - có cụm từ 8 tới 19 chữ số (cho phép cách bằng dấu cách, chấm, gạch)
	    mà không phải số điện thoại và không phải số tiền; hoặc
	  - câu có từ khoá tài khoản hay tên ngân hàng VÀ có cụm từ 6 chữ số.
	Bỏ qua đường dẫn (link thanh toán, link món) và số tiền viết kiểu
	1.250.000 đ, 680k, 12 triệu.
	"""
	for u in _URL.findall(str(chu or "")):
		if _URL_LO_TK.search(u):
			return u
	s = _URL.sub(" ", str(chu or ""))
	tho = bo_dau(s)
	co_tu_khoa = _co_tu(tho, TU_KHOA_TK) or _co_tu(tho, NGAN_HANG)
	for m in _CUM_SO.finditer(s):
		cum = m.group(0).strip(" .-")
		so = re.sub(r"\D", "", cum)
		if len(so) < 6:
			continue
		# Số tiền (1.250.000 hay 680k, dưới một tỷ) và ngày kiểu 2026-12-24 không phải số tài khoản.
		if (_TIEN.match(cum.replace(" ", "")) and len(so) <= 9) or _SAU_TIEN.match(s[m.end():m.end() + 8]):
			continue
		if re.match(r"^\d{4}-\d{1,2}-\d{1,2}$", cum):
			continue
		if _la_so_dien_thoai(so) and not co_tu_khoa:
			continue
		if 8 <= len(so) <= 19:
			return cum
		if co_tu_khoa:
			return cum
	return ""


# ---------------------------------------------------------------- cửa sổ nhắn

def khoa_hoi_thoai(kenh, ma_kenh, ma_khach):
	"""Khoá duy nhất của hội thoại. MỘT nơi ghép. Mã khách TikTok dài tới gần trăm ký tự và phân biệt
	hoa thường (ô khoá chỉ 140 ký tự, cơ sở dữ liệu không phân biệt), nên dùng bản băm."""
	if kenh == "tiktok":
		ma_khach = hashlib.sha256(str(ma_khach).encode("utf-8")).hexdigest()[:40]
	return "%s:%s:%s" % (kenh, ma_kenh, ma_khach)


def khoa_tin(kenh, ma):
	"""Khoá duy nhất của một tin. MỘT nơi ghép. Mã tin Instagram dài hơn 140 ký tự của ô Mã tin
	(23/12/2026: tin Instagram đầu tiên không ghi được), nên khoá dài thì dùng bản băm."""
	khoa = "%s:%s" % (kenh, ma)
	return khoa if len(khoa) <= 140 else "%s:bam:%s" % (kenh, hashlib.sha256(str(ma).encode("utf-8")).hexdigest())


def cua_so(kenh, khach_nhan_cuoi, bay_gio):
	"""Cửa sổ được nhắn của một hội thoại. THUẦN.

	khach_nhan_cuoi, bay_gio là số giây (epoch). Khách chưa nhắn lần nào thì
	không mở cửa sổ. Trả {mo, con_giay, mien_phi, con_gio_chu}.
	"""
	gio = CUA_SO_GIO.get(kenh)
	if not gio or not khach_nhan_cuoi:
		return {"mo": 0, "con_giay": 0, "mien_phi": 0, "chu": "Hết giờ nhắn"}
	con = int(khach_nhan_cuoi + gio * 3600 - bay_gio)
	if con <= 0:
		return {"mo": 0, "con_giay": 0, "mien_phi": 0, "chu": "Hết giờ nhắn"}
	mien_phi = 1 if bay_gio - khach_nhan_cuoi < MIEN_PHI_GIO.get(kenh, gio) * 3600 else 0
	return {"mo": 1, "con_giay": con, "mien_phi": mien_phi, "chu": chu_con_lai(con)}


def chu_con_lai(giay):
	"""'Còn 23 giờ', 'Còn 40 phút', 'Còn 3 ngày'."""
	giay = int(giay or 0)
	if giay <= 0:
		return "Hết giờ nhắn"
	if giay >= 2 * 86400:
		return "Còn %d ngày" % (giay // 86400)
	if giay >= 3600:
		return "Còn %d giờ" % (giay // 3600)
	return "Còn %d phút" % max(1, giay // 60)


def trang_thai_dong(ht, bay_gio):
	"""Chip chính của một dòng hội thoại. ht: dict có cho_tra_loi, hua_nhan_lai,
	giai_doan, han_nhan (epoch hết cửa sổ). Ưu tiên: hết giờ (không nhắn được
	nữa) > chưa trả lời (còn tin chưa ai đọc) > hứa nhắn lại > đã đọc mà chưa
	trả lời > chờ thanh toán > đã trả lời."""
	ht = ht or {}
	het = not ht.get("han_nhan") or int(ht.get("han_nhan")) <= bay_gio
	if het and (ht.get("cho_tra_loi") or ht.get("hua_nhan_lai")):
		return TT_HET_GIO
	if ht.get("cho_tra_loi") and int(ht.get("so_chua_doc") or 0) > 0:
		return TT_CHUA_TRA_LOI
	if ht.get("hua_nhan_lai"):
		return TT_HUA
	if ht.get("cho_tra_loi"):
		return TT_DA_DOC
	if ht.get("giai_doan") == "Thanh toán":
		return TT_CHO_TT
	if het:
		return TT_HET_GIO
	return TT_MAY if con_may(ht) else TT_DA_TRA_LOI


def con_may(ht):
	"""THUẦN: khách mới chỉ có trợ lý tự trả lời, chưa nhân viên nào mở xem. Cùng luật với DK_MAY."""
	return 1 if int(ht.get("may_dap") or 0) and not int(ht.get("cho_tra_loi") or 0) else 0


# Thứ tự danh sách Chat tư vấn khách: tin mới nhất luôn trên cùng (anh Việt 24/12/2026, v1003). Trước đó
# khiếu nại chờ trả lời đứng đầu, khiếu nại từ hôm qua che mất tin khách vừa nhắn. Không thêm khoá xếp nào
# trước tin_cuoi_luc; khiếu nại đã có nhãn đỏ và chip Loại chat.
THU_TU_DS = "h.tin_cuoi_luc desc, h.name desc"


# MỘT câu cho mọi truy vấn danh sách, số đếm: chat riêng chỉ chủ thấy. Một tham số: người đang xem.
DK_RIENG = "(h.kenh != '%s' or (h.chu_rieng = %%s and h.chu_rieng != ''))" % P.RIENG


# Khách đợi từ lúc nào: tin đầu tiên chưa được trả lời. MỘT câu cho nút Khách chờ tiếp theo và cách xếp Đợi lâu nhất.
# tin: tên bảng tin nhắn.
# v1372 (khách sót đơn 30/12/2026): thẻ, câu chào do Facebook, Zalo, Pancake tự bật ra thì lưu với tên này ở ô người gửi.
# Tin đó không phải tiệm trả lời: khách vẫn ở Chưa trả lời, chuông vẫn nhắc.
TU_BAT = "Tin tự động của trang"
CHU_TU_BAT = "[Thẻ tự động của trang, không phải Sales trả lời]"
TU_BAT_GIAY = 5
DK_TIEM_DAP = "r.chieu = 'Ra' and r.trang_thai in ('Đã gửi', 'Đang gửi') and ifnull(r.nguoi_gui, '') != '" + TU_BAT + "'"
_CHAO_TU_DONG = re.compile(r"(xin )?chào\b.{0,80}(chúng tôi có thể giúp gì cho bạn|bạn có thắc mắc nào cần trao đổi thêm với chúng tôi)", re.I | re.S)


def la_tu_bat(kenh, loai, noi_dung, tep, giay):
	"""THUẦN: tin chiều Ra từ trang có phải do máy của kênh tự bật, không phải người của tiệm trả lời.
	giay: số giây sau tin khách gần nhất, None khi không rõ. Thẻ rỗng (Facebook xin địa chỉ giao), thẻ báo đã thanh toán, câu chào
	mặc định thì nhận ra bằng nội dung. Facebook, Instagram đáp trong TU_BAT_GIAY giây thì không kịp là người gõ. Nhận nhầm chỉ làm khách
	nằm lại danh sách chờ; bỏ sót thì mất khách, nên nghiêng về phía giữ lại."""
	chu = str(noi_dung or "").strip()
	if (loai or "Chữ") == "Chữ" and not chu and not tep:
		return True
	if chu.startswith("[Thẻ món] Payment confirmed") or _CHAO_TU_DONG.match(chu):
		return True
	return str(kenh or "").startswith(("facebook", "instagram")) and giay is not None and 0 <= giay <= TU_BAT_GIAY


CHO_TU = """ifnull((select min(m.luc) from `tab%(tin)s` m where m.hoi_thoai = h.name and m.chieu = 'Vào'
			and m.luc > ifnull((select max(r.luc) from `tab%(tin)s` r where r.hoi_thoai = h.name and """ + DK_TIEM_DAP + """), '2000-01-01')), h.khach_nhan_cuoi)"""
SDT_CO, SDT_KHONG = "co", "khong"
CHUA_CO_NGUOI = "_chua_co"


def thu_tu(xep, bang_tin):
	"""THUẦN: (mệnh đề order by, số tham số bay_gio). "doi" là khách đang chờ lên đầu, đợi lâu nhất trước; còn lại tin mới
	nhất trước. Khách hết giờ nhắn không trả lời được nữa nên không đứng đầu hàng chờ."""
	if xep != "doi":
		return THU_TU_DS, 0
	cho = "(h.cho_tra_loi = 1 and h.han_nhan > %s)"
	return "%s desc, case when %s then %s end asc, %s" % (cho, cho, CHO_TU % {"tin": bang_tin}, THU_TU_DS), 2


def _dk_nhieu(cot, v, hop_le=None, trong=None):
	"""THUẦN: mệnh đề của một bộ lọc chọn nhiều hoặc loại trừ (bo_loc_luu.tri). trong: giá trị đại diện cho ô để trống."""
	from vagabond.bo_loc_thuan import tri

	tru, ds = tri(v)
	if not ds:
		return "", []
	if hop_le is not None and any(x not in hop_le for x in ds):
		raise ValueError("giá trị lọc lạ")
	if len(ds) == 1 and not tru and ds[0] != trong:
		return cot + " = %s", ds
	return "ifnull(%s, '') %s in %%s" % (cot, "not" if tru else ""), [tuple("" if x == trong else x for x in ds)]


def _dk_tt(tt, nguoi, bay_gio_sql):
	"""THUẦN: mệnh đề của bộ lọc Trạng thái, chọn được nhiều và loại trừ. Mỗi mã là một điều kiện riêng nên nối bằng or."""
	from vagabond.bo_loc_thuan import tri

	mot = {
		TT_CHUA_TRA_LOI: (DK_CHUA_DOC + " and h.han_nhan > %s", [bay_gio_sql]),
		TT_DA_DOC: (DK_DA_DOC + " and h.han_nhan > %s", [bay_gio_sql]),
		TT_HUA: ("h.hua_nhan_lai = 1", []),
		TT_NHAC: ("h.cho_nhac = 1", []),
		TT_MAY: (DK_MAY, []),
		TT_CHO_TT: ("h.giai_doan = 'Thanh toán'", []),
		TT_HET_GIO: ("(h.han_nhan is null or h.han_nhan <= %s) and (h.cho_tra_loi = 1 or h.hua_nhan_lai = 1)", [bay_gio_sql]),
		"cua_toi": ("h.sales = %s", [nguoi or ""]),
	}
	tru, ds = tri(tt)
	if not ds or any(x not in mot for x in ds):
		raise ValueError("bộ lọc lạ")
	if len(ds) == 1 and not tru:
		return mot[ds[0]]
	c = " or ".join("(%s)" % mot[x][0] for x in ds)
	# ifnull: hội thoại chưa có hạn nhắn hay chưa có người phụ trách cho ra NULL, loại trừ thì vẫn phải còn trong danh sách.
	return ("not ifnull((%s), 0)" if tru else "(%s)") % c, [v for x in ds for v in mot[x][1]]


def dk_loc(tt, kenh, so_ngay, tim, nguoi, bay_gio_sql, giai_doan="", loai="", sdt="", sales="", don=()):
	"""Mệnh đề WHERE (chuỗi, tham số) cho danh sách hội thoại. THUẦN.

	Mọi bộ lọc chạy trong SQL để số đếm và danh sách khớp nhau trên ĐỦ dữ
	liệu (sổ mẫu lỗi loại 2), không lọc sau khi đã cắt trang.
	nguoi: người đang xem. Chat Zalo riêng chỉ ra khi nguoi đúng là chủ; nguoi rỗng thì loại hẳn (v1144).
	bay_gio_sql: chuỗi 'YYYY-MM-DD HH:MM:SS' giờ của site.
	don: mã các hội thoại của đơn đang tìm (tim_tin.ht_theo_don), chỉ có nghĩa khi đang tìm.
	"""
	dk, ts = ["ifnull(h.luu_tru, 0) = 0", DK_RIENG], [nguoi or ""]
	if kenh:
		c, p = _dk_nhieu("h.kenh", kenh, KENH)
		dk.extend([c] if c else [])
		ts.extend(p)
	if so_ngay:
		# v1060 (anh Việt duyệt 25/12/2026): khách chưa được trả lời mà còn giờ nhắn thì luôn nằm trong danh sách, dù tin cuối
		# đã quá khoảng ngày đang chọn (Zalo 7 ngày, TikTok 48 giờ). Đặt ở đây nên danh sách và mọi số đếm cùng một luật.
		dk.append("(h.tin_cuoi_luc >= date_sub(%s, interval %s day) or (h.cho_tra_loi = 1 and h.han_nhan > %s) or h.cho_nhac = 1)")
		ts.extend([bay_gio_sql, int(so_ngay), bay_gio_sql])
	if tt:
		c, p = _dk_tt(tt, nguoi, bay_gio_sql)
		dk.append(c)
		ts.extend(p)
	if giai_doan:
		if giai_doan not in GIAI_DOAN:
			raise ValueError("giai đoạn lạ")
		dk.append("h.giai_doan = %s")
		ts.append(giai_doan)
	if loai:
		# v777 chip loại chat (goi_y_sales_thuan.LOAI_CHAT).
		from vagabond.goi_y_sales_thuan import LOAI_CHAT

		c, p = _dk_nhieu("h.loai_chat", loai, LOAI_CHAT)
		dk.extend([c] if c else [])
		ts.extend(p)
	if sdt:
		if sdt not in (SDT_CO, SDT_KHONG):
			raise ValueError("bộ lọc số điện thoại lạ")
		# Số Sales ghi trong chat, hoặc số của hồ sơ khách đã nối.
		dk.append(("" if sdt == SDT_CO else "not ") + "(ifnull(h.sdt, '') != '' or exists (select 1 from `tabCustomer` c where c.name = h.khach"
			" and ifnull(c.mobile_no, '') != ''))")
	if sales:
		c, p = _dk_nhieu("h.sales", sales, trong=CHUA_CO_NGUOI)
		dk.extend([c] if c else [])
		ts.extend(p)
	tim = str(tim or "").strip()
	if tim:
		so, c = re.sub(r"\D", "", tim), []
		if len(so) >= 4 and re.match(r"^[\d\s+.\-]+$", tim):
			c.append("h.sdt like %s")
			ts.append("%" + so[-9:] + "%")
		else:
			for t in tim.split()[:5]:
				c.append("(h.ten_hien like %s or h.tin_cuoi like %s)")
				ts.extend(["%" + t + "%", "%" + t + "%"])
		c = " and ".join(c)
		if don:
			c = "((%s) or h.name in (%s))" % (c, ", ".join(["%s"] * len(don)))
			ts.extend(don)
		dk.append(c)
	return " and ".join(dk), ts


# ---------------------------------------------------------------- đọc sự kiện

def _loai_tep(t):
	t = str(t or "").lower()
	if t in ("image", "photo", "gif"):
		return "Ảnh"
	if t == "sticker":
		return "Nhãn dán"
	if t in ("location",):
		return "Vị trí"
	if t in ("file", "video", "audio", "document", "voice"):
		return "Tệp"
	return "Khác"


def _chu_tep(loai):
	return {"Ảnh": "[Ảnh]", "Nhãn dán": "[Nhãn dán]", "Vị trí": "[Vị trí]", "Tệp": "[Tệp đính kèm]"}.get(loai, "[Tin khác]")


def _tin(kenh, ma_kenh, ma_khach, ma_tin, chieu, luc_ms, noi_dung="", loai="Chữ", tep="", ten="", quang_cao="",
		tu_app="", nguoi_gui="", trich=None):
	return {
		"kenh": kenh, "ma_kenh": str(ma_kenh or ""), "ma_khach": str(ma_khach or ""),
		"ma_tin": str(ma_tin or ""), "chieu": chieu, "luc_ms": int(luc_ms or 0),
		"noi_dung": str(noi_dung or "")[:4000], "loai": loai, "tep": str(tep or "")[:1000],
		"ten": str(ten or "")[:140], "quang_cao": str(quang_cao or "")[:140], "tu_app": str(tu_app or ""),
		"nguoi_gui": str(nguoi_gui or "")[:140], "trich": trich or {},
	}


def _chu_nut(tieu_de, payload):
	"""Khách bấm nút của tin: nút "Đặt qua tin nhắn" của thẻ món (v764) mang tên món trong payload
	thì hiện "Đặt qua tin nhắn: <tên món>"; nút khác hiện chữ trên nút."""
	payload = str(payload or "")
	if payload.startswith(TIEN_TO_DAT):
		return payload
	return str(tieu_de or "") or payload or "[Khách bấm nút]"


def doc_meta(goi, bang_so=None):
	"""Gói sự kiện Messenger hoặc Instagram -> danh sách tin. THUẦN.
	bang_so: mã Trang, mã Instagram của Sonneto (kenh_sonneto.bang_ma); một gói có thể mang tin của hai Trang.

	object "page" là Messenger, "instagram" là Instagram, cùng dạng
	entry[].messaging[]. Tin vọng (is_echo) là tin Trang gửi đi, có thể từ
	Pancake hay từ chính hệ thống: ghi chiều Ra để lịch sử đủ, trùng mã tin
	thì cửa ghi bỏ qua. Sự kiện đã xem do da_xem.py đọc.

	v1070: cuộc chat đang do ứng dụng khác giữ (Pancake, theo Định tuyến cuộc trò chuyện của Meta) thì tin khách
	về ở entry[].standby[], cùng dạng. Không đọc là sót khách (26/12/2026). Tin về cả hai ngả thì cửa ghi bỏ trùng.
	"""
	goi = goi if isinstance(goi, dict) else {}
	vat = goi.get("object")
	nen = {"page": "facebook", "instagram": "instagram"}.get(vat)
	if not nen:
		return []
	ra = []
	for e in goi.get("entry") or []:
		ma_kenh = str(e.get("id") or "")
		kenh = SO.kenh_cua(nen, ma_kenh, bang_so)
		for m in (e.get("messaging") or []) + (e.get("standby") or []):
			gui = str((m.get("sender") or {}).get("id") or "")
			nhan = str((m.get("recipient") or {}).get("id") or "")
			luc = m.get("timestamp") or 0
			ref = m.get("referral") or {}
			msg = m.get("message") or {}
			qc = str(ref.get("ad_id") or (msg.get("referral") or {}).get("ad_id") or ref.get("ref") or "")
			if msg:
				if msg.get("is_deleted"):
					continue
				echo = bool(msg.get("is_echo"))
				ma_khach = nhan if echo else gui
				chieu = "Ra" if echo else "Vào"
				chu = msg.get("text") or ""
				tep_ds = msg.get("attachments") or []
				tr = trich_tin.cua_meta(kenh, msg)
				# v764: tin vọng của băng chuyền thẻ món: ghi đúng chữ của dòng đã gửi để khớp, không ra "[Tin khác]".
				the = chu_tin_vong_the(tep_ds) if echo and not chu else ""
				if the:
					ra.append(_tin(kenh, ma_kenh or nhan, ma_khach, msg.get("mid"), chieu, luc, the, "Thẻ món", "",
						quang_cao=qc, tu_app=msg.get("app_id") or ""))
					continue
				if chu or not tep_ds:
					ra.append(_tin(kenh, ma_kenh or (gui if echo else nhan), ma_khach, msg.get("mid"), chieu, luc, chu,
						"Chữ", "", quang_cao=qc, tu_app=msg.get("app_id") or "", trich=tr))
				for i, t in enumerate(tep_ds):
					loai = _loai_tep(t.get("type"))
					ra.append(_tin(kenh, ma_kenh or (gui if echo else nhan), ma_khach,
						"%s#%d" % (msg.get("mid"), i) if (chu or i) else msg.get("mid"), chieu, luc, _chu_tep(loai),
						loai, ((t.get("payload") or {}).get("url") or ""), quang_cao=qc, tu_app=msg.get("app_id") or "",
						trich=tr if not (chu or i) else None))
			elif m.get("postback"):
				pb = m["postback"]
				ra.append(_tin(kenh, ma_kenh or nhan, gui, pb.get("mid") or "pb:%s:%s" % (gui, luc), "Vào", luc,
					_chu_nut(pb.get("title"), pb.get("payload")), quang_cao=qc))
	return [t for t in ra if t["ma_khach"] and t["ma_tin"]]


def doc_whatsapp(goi):
	"""Gói sự kiện WhatsApp Cloud API -> danh sách tin vào. THUẦN.
	Tin trạng thái bỏ qua (đã đọc: da_xem.py)."""
	ra = []
	for e in (goi or {}).get("entry") or []:
		for ch in e.get("changes") or []:
			v = ch.get("value") or {}
			ma_kenh = str((v.get("metadata") or {}).get("phone_number_id") or "")
			ten = {}
			for c in v.get("contacts") or []:
				ten[str(c.get("wa_id") or "")] = ((c.get("profile") or {}).get("name") or "")
			for m in v.get("messages") or []:
				t = m.get("type")
				so = str(m.get("from") or "")
				luc = int(m.get("timestamp") or 0) * 1000
				if t == "text":
					chu, loai = (m.get("text") or {}).get("body") or "", "Chữ"
				elif t == "button":
					chu, loai = (m.get("button") or {}).get("text") or "", "Chữ"
				elif t == "interactive":
					it = m.get("interactive") or {}
					br = it.get("button_reply") or {}
					chu = _chu_nut(br.get("title"), br.get("id")) if br else ((it.get("list_reply") or {}).get("title") or "")
					loai = "Chữ"
				else:
					loai = _loai_tep(t)
					chu = ((m.get(t) or {}).get("caption") if isinstance(m.get(t), dict) else "") or _chu_tep(loai)
				ra.append(_tin("whatsapp", ma_kenh, so, m.get("id"), "Vào", luc, chu, loai, ten=ten.get(so, ""),
					trich=trich_tin.theo_ma("whatsapp", (m.get("context") or {}).get("id"))))
	return [t for t in ra if t["ma_khach"] and t["ma_tin"]]


def doc_zalo(goi):
	"""Sự kiện Zalo OA -> danh sách tin (0 hoặc 1). THUẦN.

	user_send_* là khách nhắn OA (chiều Vào); oa_send_* là OA nhắn khách, kể
	cả nhắn từ trang quản lý OA hay từ hệ thống (chiều Ra). Sự kiện khác (quan
	tâm, đã xem) do zalo_oa.py lo.
	"""
	goi = goi if isinstance(goi, dict) else {}
	ten_sk = str(goi.get("event_name") or "")
	if ten_sk.startswith("user_send_"):
		chieu, ma_khach, ma_kenh = "Vào", (goi.get("sender") or {}).get("id"), (goi.get("recipient") or {}).get("id")
	elif ten_sk.startswith("oa_send_"):
		chieu, ma_khach, ma_kenh = "Ra", (goi.get("recipient") or {}).get("id"), (goi.get("sender") or {}).get("id")
	else:
		return []
	msg = goi.get("message") or {}
	kieu = ten_sk.split("_send_", 1)[1]
	tep_ds = msg.get("attachments") or []
	if kieu == "text" or (msg.get("text") and not tep_ds):
		chu, loai, tep = msg.get("text") or "", "Chữ", ""
	else:
		t0 = tep_ds[0] if tep_ds else {}
		loai = _loai_tep(t0.get("type") or kieu)
		tep = ((t0.get("payload") or {}).get("url") or (t0.get("payload") or {}).get("thumbnail") or "")
		chu = msg.get("text") or _chu_tep(loai)
	try:
		luc = int(goi.get("timestamp") or 0)
	except (TypeError, ValueError):
		luc = 0
	t = _tin("zalo", ma_kenh, ma_khach, msg.get("msg_id"), chieu, luc, chu, loai, tep,
		trich=trich_tin.theo_ma("zalo", msg.get("quote_msg_id")))
	return [t] if t["ma_khach"] and t["ma_tin"] else []


def la_may_gui(nguon, nguoi):
	"""THUẦN: trợ lý tự gửi, không nhân viên nào bấm. Sales bấm gửi câu trợ lý soạn thì có nguoi, tính là Sales trả lời."""
	return nguon == "Trợ lý" and not nguoi


def ai_gui(nguon, nguoi):
	"""THUẦN: chữ đứng đầu dòng xem trước của tin Ra. Người bấm thì "Bạn", máy tự gửi thì nói rõ là máy."""
	return "Madeleine" if la_may_gui(nguon, nguoi) else "Tự động" if nguon == "Hệ thống" and not nguoi else "Bạn"


def xem_truoc(chieu, noi_dung, loai="Chữ", ai="Bạn"):
	"""Dòng xem trước trong danh sách: tin Ra có chữ 'Bạn:', 'Madeleine:' hay 'Tự động:' đứng đầu (ai_gui)."""
	chu = " ".join(str(noi_dung or "").split())
	if not chu:
		chu = _chu_tep(loai)
	return ((ai + ": " if chieu == "Ra" else "") + chu)[:140]


def tim_sdt(chu):
	"""Số di động Việt Nam đầu tiên khách gõ trong tin (dạng 0xxxxxxxxx) hoặc "".
	Dùng để gợi ý nối hồ sơ khách; Sales vẫn phải bấm xác nhận."""
	for m in _CUM_SO.finditer(str(chu or "")):
		so = re.sub(r"\D", "", m.group(0))
		if so.startswith("84") and len(so) == 11:
			so = "0" + so[2:]
		if _la_so_dien_thoai(so):
			return so
	return ""


# ---------------------------------------------------------------- trợ lý

def la_tieng_anh(chu):
	"""Tin viết tiếng Anh: không có chữ có dấu tiếng Việt và có từ tiếng Anh thường gặp."""
	s = str(chu or "")
	if not s.strip():
		return False
	if any(unicodedata.normalize("NFD", c) != c or c in "đĐ" for c in s):
		return False
	tu = set(re.findall(r"[a-z']+", s.lower()))
	return len(tu & {"the", "do", "you", "is", "can", "i", "a", "deliver", "price", "how", "much", "what",
		"please", "cake", "order", "want", "have", "hi", "hello", "thanks", "thank", "would", "like"}) >= 2


TU_NHAN_DON = ("chot don", "len don", "dat banh", "dat don", "xac nhan don", "doi ngay", "doi mon", "dat coc",
	"chot", "lay 2", "lay 1", "lay 3", "dat 1", "dat 2")
TU_KHIEU_NAI = ("khieu nai", "that vong", "khong hai long", "giao tre", "tre qua", "giao sai", "sai mon", "bi hu",
	"bi be", "bi mop", "hu roi", "chan qua", "te qua", "do qua", "bi chua", "co toc", "co vat la")
TU_HOAN_TIEN = ("hoan tien", "tra tien lai", "tra lai tien", "huy don", "refund", "cancel")
TU_DOANH_NGHIEP = ("cong ty", "doanh nghiep", "hoa don do", "xuat hoa don", "vat", "qua tang nhan vien",
	"so luong lon", "dat si", "corporate", "company", "invoice")
TU_GIAM_GIA = ("giam gia", "giam", "khuyen mai", "tang kem", "uu dai", "voucher", "discount", "freeship",
	"mien phi giao", "%")


def _co_so_tien_lon(chu, nguong=DON_LON):
	for m in re.finditer(r"(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(trieu|tr\b|k\b|d\b|đ|vnd)?", bo_dau(chu)):
		so = int(re.sub(r"\D", "", m.group(1)) or 0)
		don_vi = (m.group(2) or "").strip()
		if don_vi in ("trieu", "tr"):
			so *= 1000000
		elif don_vi == "k":
			so *= 1000
		if so >= nguong:
			return True
	return False


def nhom_quan_trong(tin_khach, tra_loi):
	"""Các nhóm tin quan trọng (mã trong MA_QUAN_TRONG) mà cặp tin này dính. THUẦN."""
	k, t = bo_dau(tin_khach), bo_dau(tra_loi)
	ra = []
	if _co_tu(k, TU_NHAN_DON):
		ra.append("nhan_don")
	if _co_tu(k, TU_KHIEU_NAI):
		ra.append("khieu_nai")
	if _co_tu(k, TU_HOAN_TIEN):
		ra.append("hoan_tien")
	if _co_so_tien_lon(tin_khach) or _co_so_tien_lon(tra_loi):
		ra.append("don_lon")
	if _co_tu(t, TU_GIAM_GIA) or "%" in str(tra_loi or ""):
		ra.append("giam_gia")
	if la_tieng_anh(tin_khach):
		ra.append("tieng_anh")
	if _co_tu(k, TU_DOANH_NGHIEP):
		ra.append("doanh_nghiep")
	return ra


def trong_gio(hhmm, tu, den):
	"""hhmm 'HH:MM' nằm trong [tu, den). den nhỏ hơn tu là ca qua đêm."""
	def phut(s):
		m = re.match(r"^(\d{1,2}):(\d{2})$", str(s or "").strip())
		return int(m.group(1)) * 60 + int(m.group(2)) if m else None
	p, a, b = phut(hhmm), phut(tu), phut(den)
	if p is None or a is None or b is None or a == b:
		return True
	return a <= p < b if a < b else (p >= a or p < b)


def gio_hop_le(s):
	"""'HH:MM' từ 00:00 tới 23:59."""
	m = re.match(r"^(\d{2}):(\d{2})$", str(s or ""))
	return bool(m) and int(m.group(1)) < 24 and int(m.group(2)) < 60


# v810 (#774): tên chủ đề để ghi lý do chờ duyệt cho Sales đọc.
TEN_CHU_DE = {"hoi_gia": "Hỏi giá", "hoi_vi": "Hỏi vị", "gio_giao": "Giờ giao", "chao_hoi": "Chào hỏi",
	"dat_don": "Chốt đơn", "muon_dat": "Muốn đặt", "khieu_nai": "Khiếu nại", "khac": "Câu khác",
	# v811 (#774 mục 7.3): chủ đề mới. Ba chủ đề đầu mở tự gửi được (CHU_DE_MO_DUOC) khi anh Việt
	# hoặc quản lý Sales duyệt sau bộ đề; ba chủ đề sau chỉ để xếp loại và ghi lý do.
	"tu_van_chon": "Tư vấn chọn bánh", "bao_quan": "Bảo quản", "thong_tin_quan": "Thông tin quán",
	"thanh_toan": "Thanh toán", "hoi_don": "Hỏi đơn đã đặt", "con_banh": "Còn bánh"}
CHU_DE_MO_DUOC = ("tu_van_chon", "bao_quan", "thong_tin_quan")
# Chủ đề luôn chờ duyệt ở mọi chế độ: số tài khoản, QR (lộ tiền), hỏi đơn đã đặt (lộ đơn nhầm người).
CHU_DE_LUON_CHO = ("thanh_toan", "hoi_don")
# Chủ đề mới chỉ tự gửi khi đã mở (ô "Chủ đề tự gửi thêm"), ở CẢ Tự động lẫn Duyệt tin quan trọng
# (Codex #774: chưa qua bộ đề thì chưa tự gửi). Còn bánh không mở được: luôn chờ.
CHU_DE_MOI = CHU_DE_MO_DUOC + ("con_banh",)


def quyet_va_ly_do(che_do, kenh_tu_dong, nhom, nhom_bat, can_nguoi, chu_de, trong_gio_lam, muon_dat_ok=False,
		chu_de_them=()):
	"""Câu trợ lý soạn: ('cho_duyet' | 'tu_gui' | 'hen', lý do cho Sales đọc). THUẦN, MỘT nguồn
	quyết cho trợ lý (quyet_gui gọi lại hàm này).

	- Duyệt từng tin, hoặc kênh chưa bật tự gửi: luôn chờ duyệt.
	- Ngoài giờ: 'hen' (gửi câu hẹn, câu soạn chờ Sales).
	- Trợ lý tự báo cần người, hay dính nhóm quan trọng đang bật: chờ duyệt.
	- Duyệt tin quan trọng: chỉ tự gửi câu hỏi thường gặp (CHU_DE_THUONG), và v810 (#774)
	  câu "muốn đặt" khi máy chủ đã kiểm muon_dat_ok (muon_dat_hop_le): khi đó nhóm Nhận đơn
	  không chặn, vì câu trả lời chỉ hỏi thông tin, không nhận đơn. v811: thêm chủ đề trong
	  chu_de_them (ô "Chủ đề tự gửi thêm", chỉ nhận chủ đề thuộc CHU_DE_MO_DUOC).
	- v811: chủ đề mới (CHU_DE_MOI) chưa mở thì chờ duyệt ở mọi chế độ.
	- Tự động: tự gửi mọi câu còn lại.
	"""
	if che_do not in CHE_DO:
		return "cho_duyet", "Chưa chọn chế độ trợ lý"
	if che_do == "duyet_tung_tin":
		return "cho_duyet", "Chế độ Duyệt từng tin"
	if not kenh_tu_dong:
		return "cho_duyet", "Kênh này chưa bật tự gửi"
	if not trong_gio_lam:
		return "hen", "Ngoài giờ trợ lý làm việc"
	if can_nguoi:
		return "cho_duyet", "Trợ lý báo cần Sales xem"
	if chu_de in CHU_DE_LUON_CHO:
		return "cho_duyet", "Chủ đề %s luôn chờ Sales duyệt" % TEN_CHU_DE[chu_de]
	nhom = set(nhom or ())
	md = chu_de == "muon_dat"
	if md and not muon_dat_ok:
		return "cho_duyet", "Khách đã nói món, ngày hoặc chốt đơn"
	if md:
		nhom.discard("nhan_don")
	dinh = [x for x in MA_QUAN_TRONG if x in nhom and x in (set(nhom_bat or ()) | set(QUAN_TRONG_LUON))]
	if dinh:
		ten = dict((a, b) for a, b, _ in NHOM_QUAN_TRONG)
		return "cho_duyet", "Nhóm " + ", ".join(ten[x] for x in dinh)
	them = set(x for x in (chu_de_them or ()) if x in CHU_DE_MO_DUOC)
	if chu_de in CHU_DE_MOI and chu_de not in them:
		return "cho_duyet", "Chủ đề %s chưa mở tự gửi (quản lý Sales mở sau khi chạy bộ đề)" % TEN_CHU_DE[chu_de]
	if che_do == "duyet_quan_trong" and chu_de not in CHU_DE_THUONG and chu_de not in them and not md:
		return "cho_duyet", "Chủ đề %s chỉ tự gửi ở chế độ Tự động" % TEN_CHU_DE.get(chu_de, TEN_CHU_DE["khac"])
	return "tu_gui", ""


def quyet_gui(che_do, kenh_tu_dong, nhom, nhom_bat, can_nguoi, chu_de, trong_gio_lam, muon_dat_ok=False):
	"""Như quyet_va_ly_do, chỉ trả quyết định. THUẦN."""
	return quyet_va_ly_do(che_do, kenh_tu_dong, nhom, nhom_bat, can_nguoi, chu_de, trong_gio_lam, muon_dat_ok)[0]


def doc_chu_de_them(gia_tri):
	"""THUẦN: ô "Chủ đề tự gửi thêm" (JSON danh sách) -> chỉ giữ chủ đề thuộc CHU_DE_MO_DUOC."""
	import json

	try:
		ds = json.loads(gia_tri) if isinstance(gia_tri, str) and gia_tri.strip() else (gia_tri or [])
	except ValueError:
		ds = []
	return [x for x in CHU_DE_MO_DUOC if x in (ds if isinstance(ds, list) else [])]


# ---------------------------------------------------------------- v810 (#774) câu "muốn đặt"
# Khách mới nói muốn đặt mà chưa có món, ngày, số lượng: trợ lý được tự hỏi thông tin và gửi
# link đặt trước. Xét trên MỌI tin khách của yêu cầu đang xử lý (sau đơn trước), không chỉ câu
# cuối (Codex #774): khách đã nói món, ngày ở tin trước rồi mới nhắn "muốn đặt" là chốt đơn.
TU_CHOT = ("chot don", "len don", "xac nhan don", "doi ngay", "doi mon", "dat coc", "chot", "lay 1", "lay 2",
	"lay 3", "dat 1", "dat 2", "coc", "chuyen khoan", "thanh toan")
_NGAY_TIN = re.compile(r"(?<![a-z0-9])(\d{1,2}\s*[/\-.]\s*\d{1,2}|ngay\s*\d{1,2}|mai|hom nay|toi nay|sang nay|chieu nay|"
	r"thu\s*(2|3|4|5|6|7|hai|ba|tu|nam|sau|bay)|chu nhat|cn|tuan sau|tuan nay|noel|giang sinh)(?![a-z0-9])")
_SO_LUONG = re.compile(r"(?<![a-z0-9])\d+\s*(cai|chiec|hop|banh|phan|set|o|size|nguoi|ng)(?![a-z0-9])")
# Câu trả lời đường muốn đặt chỉ hỏi thông tin: chữ nhận đơn, tổng tiền, QR thì phải chờ duyệt.
TU_XAC_NHAN = ("da len don", "len don", "nhan don", "chot don", "da chot", "xac nhan don", "ma qr", "qr", "chuyen khoan",
	"tong tien", "tong cong", "dat coc", "coc", "con banh", "giu cho", "giu slot", "da giu")
# Codex #775: chữ món ngắn ("flan", "su kem") cũng là khách đã nói món. Nhận MỌI chữ từ 2 chữ cái
# trong tên món, chỉ trừ chữ chung khách hay gõ khi chưa chọn món (bánh, đặt, xưng hô, cỡ). Lệch về
# phía an toàn: nhận nhầm thì câu chỉ chờ Sales duyệt.
_CHU_CHUNG = frozenset(("banh", "cake", "cakes", "the", "vagabond", "patisserie", "hop", "cai", "chiec", "size", "vi", "cho",
	"voi", "va", "la", "co", "anh", "chi", "minh", "dat", "muon", "mua", "nha", "shop", "tiem", "oi", "ah", "da",
	"de", "an", "ngon", "dep", "loai", "mon", "gi", "nao", "khong", "ko", "nhe", "nhu"))


def _tu_rieng_mon(ten_mon):
	"""Chữ riêng của các món (bỏ dấu, từ 2 chữ cái, không phải chữ chung), để nhận ra khách đã nhắc món."""
	ra = set()
	for ten in ten_mon or ():
		for w in re.findall(r"[a-z]+", bo_dau(ten)):
			if len(w) >= 2 and w not in _CHU_CHUNG:
				ra.add(w)
	return ra


def muon_dat_hop_le(tin_khach_yeu_cau, tra_loi, ten_mon=()):
	"""THUẦN: câu "muốn đặt" được tự gửi khi CẢ yêu cầu chưa có món, ngày, số lượng, chữ chốt,
	và câu trả lời không xác nhận nhận đơn, không có số tiền. tin_khach_yeu_cau: chữ mọi tin khách
	sau đơn trước (cũ trước)."""
	rieng = _tu_rieng_mon(ten_mon)
	for chu in tin_khach_yeu_cau or ():
		k = bo_dau(chu)
		# "mốt" (ngày kia) xét trên chữ có dấu: bỏ dấu thì trùng "một" ("muốn đặt một cái").
		if _co_tu(k, TU_CHOT) or _NGAY_TIN.search(k) or _SO_LUONG.search(k) or re.search(r"(?<!\w)mốt(?!\w)", str(chu or "").lower()):
			return False
		if rieng & set(re.findall(r"[a-z]+", k)):
			return False
	t = bo_dau(tra_loi)
	if _co_tu(t, TU_XAC_NHAN) or re.search(r"\d", t):
		return False
	return True


# ---------------------------------------------------------------- v810 (#774) xưng hô khách mới

def doc_xung_tra_loi(chu):
	"""THUẦN: khách trả lời câu hỏi xưng hô (máy thôi hỏi từ v1093, còn đọc cho cuộc chat đã lỡ hỏi) -> "Anh", "Chị" hoặc "" (không rõ). Chữ có dấu nhận ở
	mọi câu; chữ không dấu ("a", "c", "chi") chỉ nhận khi tin ngắn (tối đa 4 chữ) vì "chi" có thể là "chỉ"."""
	s = str(chu or "").lower()
	tu = re.findall(r"\w+", s)
	co_anh = "anh" in tu
	co_chi = "chị" in tu
	if len(tu) <= 4:
		# Chỉ chữ khách gõ KHÔNG dấu: "ạ" bỏ dấu thành "a" nhưng là tiếng dạ, không phải "anh".
		k = [x for x in tu if x == bo_dau(x)]
		co_anh = co_anh or any(x in ("a", "anh", "nam") for x in k)
		co_chi = co_chi or any(x in ("c", "chi", "nu") for x in k)
	if co_anh and not co_chi:
		return "Anh"
	if co_chi and not co_anh:
		return "Chị"
	return ""


# ---------------------------------------------------------------- v810 (#774) lượt hiển thị
GIO_IM_LUOT = 24


def dau_luot(luc_ds, gio_im=GIO_IM_LUOT):
	"""THUẦN: chỉ số tin mở đầu lượt hiện tại = tin ngay sau quãng im lặng dài hơn gio_im giờ
	cuối cùng (0 nếu không có). luc_ds: thời điểm các tin, cũ trước. Chỉ dùng để trợ lý tóm tắt,
	trả lời theo lượt mới; tin trước lượt vẫn đưa kèm để nhớ món, ngày, địa chỉ khách đã nói
	(Codex #774: không cắt yêu cầu đang dở)."""
	moc = [_thoi_diem(x) for x in luc_ds or ()]
	bd = 0
	for i in range(1, len(moc)):
		a, b = moc[i - 1], moc[i]
		if a is not None and b is not None and (b - a).total_seconds() > gio_im * 3600:
			bd = i
	return bd


def chia_luot(tin, gio_im=GIO_IM_LUOT):
	"""THUẦN: (tin trước lượt, tin lượt hiện tại). tin: [{chieu, noi_dung, luc}], cũ trước."""
	tin = list(tin or [])
	i = dau_luot([x.get("luc") for x in tin], gio_im)
	return tin[:i], tin[i:]


def hoi_thoai_theo_luot(tin, dai=800):
	"""THUẦN: hội thoại gửi trợ lý, tách phần trước lượt (chỉ để nhớ) khỏi lượt hiện tại."""
	cu, moi = chia_luot(tin)
	if not cu:
		return dong_hoi_thoai(moi, dai)
	return ("TRƯỚC LƯỢT NÀY (khách im hơn %d giờ rồi mới nhắn lại; chỉ dùng để nhớ món, ngày, địa chỉ khách đã nói nếu khách "
		"đang nói tiếp, KHÔNG tóm tắt lại, KHÔNG trả lời lại các câu ở đây):\n%s\n\nLƯỢT HIỆN TẠI:\n%s") % (
		GIO_IM_LUOT, dong_hoi_thoai(cu, dai), dong_hoi_thoai(moi, dai))


# ---------------------------------------------------------------- v810 (#774) nhật ký trợ lý

def nhat_ky(buoc, ly_do, tin_khach="", luc_tin=None, luc=None):
	"""THUẦN: một dòng trạng thái trợ lý ghi lên hội thoại (JSON ở ô tl_trang_thai)."""
	return {"buoc": buoc, "ly_do": str(ly_do or "")[:200], "tin": tin_khach or "", "luc_tin": str(luc_tin or ""),
		"luc": str(luc or "")}


CHU_BUOC = {"cho_duyet": "Chờ Sales duyệt", "tu_gui": "Đã tự gửi", "hen": "Đã gửi câu hẹn ngoài giờ",
	"khong_soan": "Không soạn", "cho_sales": "Chờ Sales", "loi": "Lỗi", "khong_gui": "Chưa tự gửi được"}


def chu_nhat_ky(nk, luc_khach_cuoi=None, bay_gio=None, tro_ly_bat=1, cho_giay=180, cho_tra_loi=1):
	"""THUẦN: dòng chữ cho Sales đọc về lượt trợ lý gần nhất, hoặc "" khi không có gì đáng báo.
	- trợ lý chưa có trạng thái cho tin khách mới nhất: đang soạn (dưới cho_giay) hoặc chưa soạn được;
	- có trạng thái: bước, lý do, và trễ bao lâu so với tin khách (khi trên 2 phút).
	cho_tra_loi=0 (Sales đã trả lời tin mới nhất): không báo trợ lý chưa soạn."""
	if not tro_ly_bat:
		return ""
	nk = nk or {}
	kc = _thoi_diem(luc_khach_cuoi)
	tt = _thoi_diem(nk.get("luc_tin"))
	if kc is not None and (tt is None or tt < kc):
		if not cho_tra_loi:
			return ""
		bg = _thoi_diem(bay_gio)
		if bg is not None and (bg - kc).total_seconds() <= cho_giay:
			return "Trợ lý đang soạn câu trả lời."
		return "Trợ lý chưa soạn cho tin mới nhất (việc nền chậm hoặc lỗi). Sales trả lời tay."
	if not nk.get("buoc"):
		return ""
	chu = "Trợ lý: " + CHU_BUOC.get(nk["buoc"], nk["buoc"])
	if nk.get("ly_do"):
		chu += " (" + nk["ly_do"] + ")"
	lc = _thoi_diem(nk.get("luc"))
	if nk["buoc"] in ("tu_gui", "hen") and lc is not None and tt is not None:
		tre = int((lc - tt).total_seconds() // 60)
		if tre >= 2:
			chu += ", trễ %d phút so với tin khách" % tre
	return chu + "."


def cau_con_dung(du_thao, tra_loi_cuoi):
	"""THUẦN (v1335): câu soạn còn đáng bày cho Sales. Đo 01/01/2027: 1.546 trong 1.714 câu chờ duyệt thuộc tin đã
	trả lời xong mà vẫn nằm dưới khung chat, có khách chồng tới 23 câu. Câu nhắn lại khách (nhac_lai) giữ nguyên; câu
	trả lời thì chỉ giữ câu mới nhất soạn sau lần trả lời cuối. Chỉ lọc lúc bày, không đổi trạng thái câu nào: Sales
	đang sửa dở câu cũ vẫn gửi được. Câu mới nhất đã bị bỏ thì không lôi câu cũ hơn ra thay.
	du_thao: [{luc, nhac_lai, trang_thai}], mới trước."""
	moc, ra, da = _thoi_diem(tra_loi_cuoi), [], False
	for d in du_thao or []:
		bo = d.get("trang_thai") == "Đã bỏ"
		if d.get("nhac_lai"):
			ra += [] if bo else [d]
			continue
		luc = _thoi_diem(d.get("luc"))
		if da or (moc is not None and luc is not None and luc <= moc):
			continue
		da = True
		ra += [] if bo else [d]
	return ra


def cap_sau_gui(nhan_cuoi_truoc, h_moi, chu, bay_gio, nguoi, nguon="Sales"):
	"""Phần ghi lên hội thoại sau khi kênh nhận tin. THUẦN.

	nhan_cuoi_truoc: mốc khách nhắn cuối đọc TRƯỚC khi gọi kênh; h_moi: hội
	thoại đọc lại trong khoá SAU khi gọi kênh. Khách nhắn thêm trong lúc chờ
	kênh (mốc đổi) thì giữ nguyên Chưa trả lời, số chưa đọc và tin cuối của
	khách; tin cuối chỉ ghi khi không lùi thời gian (Codex #671).
	nguon "Hệ thống" (v757, Codex #694): tin máy tự gửi (câu hẹn ngoài giờ,
	tin theo sự kiện) không phải câu trả lời: giữ Chưa trả lời, số chưa đọc, giai
	đoạn và Sales phụ trách, chỉ cập nhật tin cuối.
	Trợ lý tự trả lời: bật may_dap tới khi nhân viên mở khách ra xem hoặc tự trả lời."""
	h_moi, thong_bao, may = h_moi or {}, nguon == "Hệ thống", la_may_gui(nguon, nguoi)
	cap = {}
	khach_nhan_them = (h_moi.get("khach_nhan_cuoi") or None) != (nhan_cuoi_truoc or None)
	cuoi = h_moi.get("tin_cuoi_luc")
	if not khach_nhan_them and (not cuoi or cuoi <= bay_gio):
		cap.update({"tin_cuoi": xem_truoc("Ra", chu, ai=ai_gui(nguon, nguoi)), "tin_cuoi_luc": bay_gio, "tin_cuoi_chieu": "Ra"})
		if not thong_bao:
			cap.update({"cho_tra_loi": 0, "so_chua_doc": 0})
			if may:
				cap["may_dap"] = 1
	if thong_bao:
		return cap
	if not may:
		cap["may_dap"] = 0
	if h_moi.get("giai_doan") == "Mới hỏi":
		cap["giai_doan"] = "Tư vấn"
	if not h_moi.get("sales") and nguoi and nguoi != "Guest":
		cap["sales"] = nguoi
	return cap


CAN_TRA_CHUNG = "xem lại tin khách trước khi trả lời"


def _can_tra(v):
	"""Điều Sales phải tra. Codex #1405: nội dung không bày được (có dãy số giống số tài khoản, sai kiểu) thì thay
	bằng lời nhắc chung, KHÔNG thành rỗng: chữ này còn là cờ chặn tự gửi."""
	if not v or (isinstance(v, str) and not v.strip()):
		return ""
	if not isinstance(v, str) or so_tai_khoan_trong(v):
		return CAN_TRA_CHUNG
	return " ".join(v.split())[:120]


def doc_tra_loi_tro_ly(chu):
	"""Đọc câu trả lời JSON của mô hình. Hỏng định dạng thì coi như cần người.
	Trả {tra_loi, chu_de, can_nguoi, dua_tren, giai_doan}."""
	import json

	s = str(chu or "").strip()
	m = re.search(r"\{.*\}", s, re.S)
	try:
		d = json.loads(m.group(0)) if m else {}
	except ValueError:
		d = {}
	if not isinstance(d, dict):
		d = {}
	gd = str(d.get("giai_doan") or "")
	return {
		"tra_loi": str(d.get("tra_loi") or "").strip()[:2000],
		"chu_de": str(d.get("chu_de") or "khac"),
		"can_nguoi": 1 if (d.get("can_nguoi") or not d.get("tra_loi")) else 0,
		"dua_tren": str(d.get("dua_tren") or "")[:300],
		# v1335: điều Sales phải tra trước khi trả lời (skill trả lời khách); có số tài khoản thì thay lời nhắc chung.
		"can_tra": _can_tra(d.get("can_tra")),
		"giai_doan": gd if gd in GIAI_DOAN else "",
		# v810 (#774): mã món trợ lý muốn gửi kèm thẻ (Gửi món); máy chủ kiểm lại từng mã.
		"mon": chon_mon_tro_ly(d.get("mon")),
	}


TRAN_MON_TRO_LY = 3
# #774 mục 3.3, 3.5: thẻ món chỉ đi theo câu tư vấn món (giá, vị, cỡ). Câu "muốn đặt" chỉ hỏi ngày,
# món và gửi link; chào hỏi, giờ giao, khiếu nại, đặt đơn không kèm thẻ dù mô hình trả mã.
CHU_DE_KEM_THE = ("hoi_gia", "hoi_vi", "khac", "tu_van_chon")


def mon_theo_chu_de(chu_de, ma_ds):
	"""THUẦN: mã món được kèm thẻ theo chủ đề câu soạn."""
	return list(ma_ds or []) if chu_de in CHU_DE_KEM_THE else []


def chon_mon_tro_ly(ds):
	"""THUẦN: mã món trợ lý trả: chuỗi, bỏ rỗng, bỏ trùng, tối đa TRAN_MON_TRO_LY."""
	ra = []
	for m in ds if isinstance(ds, list) else []:
		m = str(m or "").strip()[:140]
		if m and m not in ra:
			ra.append(m)
	return ra[:TRAN_MON_TRO_LY]


# ---------------------------------------------------------------- đơn

def tinh_tong(mon, phi_giao=0, mien_phi=0, giam=0, diem=0):
	"""Số tiền của thẻ Tạo đơn. MỘT nơi tính cho cả màn hình và lúc lên đơn.
	mon: [{gia, sl}]. Giảm và điểm không vượt tiền món."""
	tien_mon = sum(max(0, int(float(x.get("gia") or 0))) * max(0, int(x.get("sl") or 0)) for x in (mon or []))
	phi = 0 if int(mien_phi or 0) else max(0, int(float(phi_giao or 0)))
	giam = max(0, min(int(float(giam or 0)), tien_mon))
	diem = max(0, min(int(float(diem or 0)), tien_mon - giam))
	return {"tien_mon": tien_mon, "phi_khach": phi, "giam": giam, "diem": diem,
		"tong": tien_mon - giam - diem + phi}


def tong_don(p, diem=0):
	"""Số tiền của cả một bản nháp hay đơn: giảm Sales gõ cộng giảm theo combo. Mọi nơi có p thì gọi hàm này."""
	from vagabond import combo_don

	p = p or {}
	giam = max(0, int(float(p.get("giam") or 0))) + combo_don.giam_cua(p)
	return tinh_tong(p.get("mon"), p.get("phi_giao"), p.get("mien_phi"), giam, diem)


def o_thieu(p):
	"""THUẦN (v751, anh Việt 08/12): mọi chỗ còn thiếu của bản nháp đơn, mỗi chỗ kèm mã ô
	để màn Tạo đơn viền đỏ đúng ô đó. MỘT nguồn: thieu_de_len_don chỉ lấy câu từ đây."""
	p = p or {}
	ra = []
	if not str(p.get("ten") or "").strip():
		ra.append(("ten", "Chưa có tên người đặt."))
	if not _la_so_dien_thoai(re.sub(r"\D", "", str(p.get("sdt") or ""))):
		ra.append(("sdt", "Số điện thoại người đặt chưa đúng dạng."))
	if not [x for x in (p.get("mon") or []) if int(x.get("sl") or 0) > 0]:
		ra.append(("mon", "Chưa chọn món."))
	from vagabond import combo_don

	ra += [("mon", c) for c in combo_don.cau_loi(p)]
	if not str(p.get("cua_hang") or "").strip():
		ra.append(("cua_hang", "Chưa chọn cửa hàng làm và giao bánh."))
	if not p.get("tai_quay"):
		if len(str(p.get("dia_chi") or "").strip()) < 8:
			ra.append(("dia_chi", "Chưa có địa chỉ giao."))
		if not p.get("nguoi_nhan_la_nguoi_dat"):
			if not str(p.get("ten_nhan") or "").strip():
				ra.append(("ten_nhan", "Chưa có tên người nhận."))
			if not _la_so_dien_thoai(re.sub(r"\D", "", str(p.get("sdt_nhan") or ""))):
				ra.append(("sdt_nhan", "Số điện thoại người nhận chưa đúng dạng."))
	if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(p.get("ngay") or "")):
		ra.append(("ngay", "Chưa chọn ngày nhận."))
	if not str(p.get("khung_gio") or "").strip():
		ra.append(("khung_gio", "Chưa chọn khung giờ nhận."))
	if p.get("thanh_toan") not in MA_THANH_TOAN:
		ra.append(("thanh_toan", "Chưa chọn cách thanh toán."))
	if p.get("thanh_toan") == TANG:
		loi = hang_tang_don.loi_ly_do(p.get("tang_ma"), p.get("tang_them"))
		if loi:
			ra.append(("tang_them" if p.get("tang_ma") else "tang_ma", loi))
	if int(float(p.get("giam") or 0)) > 0 and not str(p.get("ly_do_giam") or "").strip():
		ra.append(("ly_do_giam", "Giảm giá phải có lý do."))
	if not str(p.get("sales") or "").strip():
		ra.append(("sales", "Chưa chọn Sales chốt đơn."))
	return ra


def thieu_de_len_don(p):
	"""Mọi chỗ còn thiếu của bản nháp đơn, trả một lượt để Sales sửa một lần."""
	return [cau for _o, cau in o_thieu(p)]


def _khung(khung_gio):
	"""'13h - 15h' -> (13, 15); không đọc được thì None."""
	m = re.match(r"^\s*(\d{1,2})h\s*-\s*(\d{1,2})h", str(khung_gio or ""))
	return (int(m.group(1)), int(m.group(2))) if m else None


def moc_da_qua(p, bay_gio):
	"""THUẦN (v975): ngày hay khung giờ nhận đã qua, cùng dạng với o_thieu. Chỉ dùng cho đơn đang lập:
	sửa đơn cũ giữ nguyên ngày của nó."""
	ngay, hom_nay = str((p or {}).get("ngay") or "")[:10], bay_gio.strftime("%Y-%m-%d")
	if not re.match(r"^\d{4}-\d{2}-\d{2}$", ngay):
		return []
	if ngay < hom_nay:
		return [("ngay", "Ngày nhận %s đã qua." % "/".join(reversed(ngay.split("-"))))]
	k = _khung(p.get("khung_gio"))
	if ngay == hom_nay and k and bay_gio.hour >= k[1]:
		return [("khung_gio", "Khung giờ %s hôm nay đã qua." % p["khung_gio"])]
	return []


GIO_GAP = 3


RE_NGAY = re.compile(r"(?<![\d/.,-])(ngày\s+)?(\d{1,2})/(\d{1,2})(?:/(\d{4}|\d{2}))?(?![\d/])", re.I)
CHU_NGAY = ((re.compile(r"\b(?:hôm nay|(?:sáng|trưa|chiều|tối) nay)\b", re.I), 0), (re.compile(r"\b(?:ngày|sáng|trưa|chiều|tối) mai\b", re.I), 1),
	(re.compile(r"\b(?:ngày|sáng|trưa|chiều|tối) (?:mốt|kia)\b", re.I), 2))
RE_LAM_QUA = re.compile(r"\b(?:(?:quà|để|gửi|mua|đem|mang) tặng|làm quà)\b", re.I)


def ngay_khach_nhan(tin):
	"""THUẦN (v1309): các ngày khách nhắc trong tin của khách, cũ trước mới sau. tin: [(chữ, lúc gửi)].
	Chỉ nhận cách viết rõ: 24/12, ngày mai, chiều nay. "Mai" đứng một mình có thể là tên người, "1/2" có thể là nửa cái, nên bỏ qua
	(trừ khi có chữ ngày đứng trước). Ngày xa quá 90 ngày sau tin thì không phải ngày nhận bánh."""
	import datetime

	ra = []
	for chu, luc in tin or []:
		goc = _thoi_diem(luc)
		if goc is None:
			continue
		chu, co = unicodedata.normalize("NFC", str(chu or "")), []
		for re_c, cong in CHU_NGAY:
			co += [(m.start(), goc.date() + datetime.timedelta(days=cong)) for m in re_c.finditer(chu)]
		for m in RE_NGAY.finditer(chu):
			ng, th, nam = int(m.group(2)), int(m.group(3)), m.group(4)
			if not m.group(1) and ng < 10 and th < 10 and "0" not in (m.group(2) + m.group(3)) and not nam and ng < th:
				continue
			for n in ([int(nam) + (2000 if len(nam) == 2 else 0)] if nam else [goc.year, goc.year + 1]):
				try:
					d = datetime.date(n, th, ng)
				except ValueError:
					continue
				if 0 <= (d - goc.date()).days <= 90:
					co.append((m.start(), d))
					break
		ra += [d.isoformat() for _vt, d in sorted(co)]
	return ra


def _nhac_nham(p, cong_ty, ngay_khach):
	"""Năm chỗ hay nhầm trên thẻ Tạo đơn (anh Việt 31/12/2026). Chỉ nhắc."""
	ra, giao = [], not p.get("tai_quay")
	tang, qua = p.get("thanh_toan") == TANG, "Quà tặng" in (p.get("the") or [])
	so = lambda v: re.sub(r"\D", "", str(v or ""))[-9:]  # noqa: E731
	tu_nhan = p.get("nguoi_nhan_la_nguoi_dat") or not (so(p.get("sdt_nhan")) and so(p.get("sdt_nhan")) != so(p.get("sdt")))
	if giao and qua and tu_nhan:
		ra.append("Đơn có thẻ Quà tặng mà chưa có số người nhận, đang ghi số người đặt %s. Hỏi khách tên, số của người nhận." % (p.get("sdt") or ""))
	if giao and p.get("thanh_toan") == "tien_mat" and (qua or RE_LAM_QUA.search(unicodedata.normalize("NFC", str(p.get("ghi_chu") or "")))):
		ra.append("Đơn là quà mà cách trả là Tiền mặt: nhân viên giao hàng sẽ thu tiền của người nhận. Khách trả trước thì chọn Chuyển khoản QR.")
	if giao and not tang and int(float(p.get("phi_giao") or 0)) == 0 and not p.get("mien_phi"):
		ra.append("Giao tận nơi mà phí giao đang 0 đ và chưa bật Miễn phí giao. Kiểm lại phí.")
	ngay = str(p.get("ngay") or "")[:10]
	if ngay_khach and ngay and ngay not in ngay_khach:
		ra.append("Khách nhắn ngày %s, thẻ đang ghi nhận ngày %s. Kiểm lại ngày." % tuple("/".join(reversed(x.split("-")[1:])) for x in (ngay_khach[-1], ngay)))
	if p.get("vat") and len(cong_ty or []) > 1:
		ra.append("Khách có %d công ty, hoá đơn đang ghi: %s, %s, email %s. Đọc lại với khách." % (len(cong_ty), p.get("ten_cty") or "chưa có tên",
			"MST " + str(p["mst"]) if p.get("mst") else "không có mã số thuế", p.get("email_hd") or "chưa có"))
	return ra


def nhac_don(p, bay_gio, don_trung, con_ban, cong_ty=None, ngay_khach=None):
	"""THUẦN (v975): những điều Sales cần đọc lại trước khi tạo đơn. Không chặn.
	don_trung: [{ma, tien}] đơn còn hiệu lực cùng số điện thoại, cùng ngày nhận.
	con_ban: {mã món: số Bán được ở Kiểm bánh hôm nay}; món không có trong bảng thì không nhắc.
	cong_ty: các công ty hay xuất hoá đơn của khách. ngay_khach: các ngày khách nhắc trong chat (ngay_khach_nhan)."""
	p, ra = p or {}, []
	if don_trung:
		ra.append("Số %s đã có đơn nhận cùng ngày: %s. Kiểm lại có phải lên trùng không." % (p.get("sdt") or "",
			", ".join(x["ma"] + (" (%s đ)" % "{:,}".format(int(x["tien"])).replace(",", ".") if x.get("tien") else "") for x in don_trung[:5])))
	ra += _nhac_nham(p, cong_ty, ngay_khach)
	k = _khung(p.get("khung_gio"))
	if str(p.get("ngay") or "")[:10] != bay_gio.strftime("%Y-%m-%d"):
		return ra
	if k and k[0] * 60 - (bay_gio.hour * 60 + bay_gio.minute) < GIO_GAP * 60:
		ra.append("Đơn gấp: nhận %s hôm nay, bây giờ là %s. Hỏi cửa hàng làm kịp chưa." % (p["khung_gio"], bay_gio.strftime("%H:%M")))
	can = {}
	for x in p.get("mon") or []:
		c = can.setdefault(x.get("ma"), [x.get("ten") or x.get("ma"), 0])
		c[1] += int(x.get("sl") or 0)
	for ma, (ten, sl) in can.items():
		if ma in con_ban and con_ban[ma] < sl:
			ra.append("%s: Kiểm bánh hôm nay còn bán được %d, đơn cần %d." % (ten, max(0, con_ban[ma]), sl))
	return ra


# ---------------------------------------------------------------- v754 Điền từ chat
#
# Anh Việt 08/12/2026 (góp ý thẻ Tạo đơn): trợ lý đọc hội thoại, điền sẵn các ô của bản nháp.
# Ô do trợ lý điền có viền vàng "AI điền, kiểm lại" tới khi Sales sửa hoặc bấm Đã kiểm.
# Trợ lý KHÔNG tự bấm Tạo đơn; mọi giá trị đi qua cùng cửa làm sạch (chuan_nhap) khi lưu nháp.

SALES_CHON = ("tai_quay", "nguoi_nhan_la_nguoi_dat")
O_AI = ("ten", "sdt", "tai_quay", "dia_chi", "ten_nhan", "sdt_nhan", "ngay", "khung_gio", "mon", "loi_chuc", "ghi_chu")

LUAT_DIEN_DON = """Bạn đọc hội thoại giữa khách và tiệm bánh The Vagabond Pâtisserie để điền sẵn phiếu đặt bánh cho nhân viên Sales kiểm lại.
Chỉ lấy điều khách hoặc tiệm đã nói rõ trong hội thoại. Không đoán, không bịa. Điều chưa nói thì để chuỗi rỗng, false hoặc danh sách rỗng.
- ten: tên người đặt khách tự xưng hoặc đã cho (không lấy tên tài khoản mạng xã hội nếu khách không xác nhận).
- sdt: số điện thoại người đặt.
- tai_quay: true nếu khách tự tới cửa hàng lấy, false nếu giao tận nơi, null nếu chưa rõ.
- dia_chi: địa chỉ giao đầy đủ như khách viết.
- nguoi_nhan_khac: true nếu người nhận bánh là người khác người đặt; khi đó điền ten_nhan, sdt_nhan.
- ngay: ngày nhận bánh dạng YYYY-MM-DD. Mỗi tin có thời điểm gửi ở đầu dòng trong ngoặc vuông: quy "mai", "thứ bảy này", "24/12" về ngày dương lịch theo thời điểm của CHÍNH tin nói ngày đó, không theo dòng Hôm nay (khách có thể nhắn từ hôm trước).
- gio: giờ nhận khách nói, dạng HH:MM (ví dụ 14:00).
- mon: các món khách chốt đặt. ma lấy ĐÚNG mã trong danh sách MÓN; không chắc món nào thì để ma rỗng và ghi tên khách nói vào ten. sl là số lượng.
- loi_chuc: chữ khách muốn ghi trên bánh hoặc cờ.
- ghi_chu: yêu cầu khác cho tiệm (ít ngọt, nến, dao...). Không chép số tài khoản, số thẻ.
Trả về đúng MỘT khối JSON, không thêm chữ nào khác:
{"ten": "", "sdt": "", "tai_quay": null, "dia_chi": "", "nguoi_nhan_khac": false, "ten_nhan": "", "sdt_nhan": "", "ngay": "", "gio": "", "mon": [{"ma": "", "ten": "", "sl": 1}], "loi_chuc": "", "ghi_chu": ""}
"""


THU_VN = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")


def _thoi_diem(luc):
	import datetime

	if isinstance(luc, datetime.datetime):
		return luc
	if isinstance(luc, datetime.date):
		return datetime.datetime(luc.year, luc.month, luc.day)
	try:
		return datetime.datetime.fromisoformat(str(luc or "").strip()[:19])
	except ValueError:
		return None


def nhan_ngay(luc, co_gio=True):
	"""THUẦN: "Thứ Ba 09/12/2026 10:05" (co_gio=False thì bỏ giờ); không đọc được thì ""."""
	d = _thoi_diem(luc)
	if d is None:
		return ""
	return "%s %s" % (THU_VN[d.weekday()], d.strftime("%d/%m/%Y %H:%M" if co_gio else "%d/%m/%Y"))


def dong_hoi_thoai(tin, dai=800):
	"""THUẦN: hội thoại cho trợ lý, mỗi tin một dòng mang thời điểm gửi để quy "mai", "thứ bảy này"
	theo đúng ngày khách nhắn (Codex #691). tin: [{chieu, noi_dung, luc}], cũ trước."""
	ra = []
	for x in tin or []:
		chu = str(x.get("noi_dung") or "").strip()
		if not chu:
			continue
		nh = nhan_ngay(x.get("luc"))
		ra.append("%s%s: %s" % ("[%s] " % nh if nh else "", "Khách" if x.get("chieu") == "Vào" else "Tiệm", chu[:dai]))
	return "\n".join(ra)


def khung_cua_gio(gio, khung):
	"""THUẦN: khung giờ giao chứa giờ khách nói ("14:30", "14h", "9h30" ra "13h - 15h"); ngoài mọi khung thì ""."""
	m = re.match(r"^\s*(\d{1,2})\s*(?:[:hg]\s*(\d{0,2}))?\s*$", str(gio or "").lower())
	if not m:
		return ""
	gio_, phut = int(m.group(1)), int(m.group(2) or 0)
	if gio_ > 23 or phut > 59:
		return ""
	for k in khung or ():
		a = re.match(r"^\s*(\d+)h\s*-\s*(\d+)h\s*$", str(k))
		if a and int(a.group(1)) <= gio_ < int(a.group(2)):
			return k
	return ""


def sdt_viet_nam(s):
	"""THUẦN: số di động Việt Nam 10 số bắt đầu bằng 0 (đổi +84, 84 về 0; cùng bảng đầu số với _la_so_dien_thoai),
	không đúng thì "". """
	so = re.sub(r"\D", "", str(s or ""))
	if so.startswith("84") and len(so) == 11:
		so = "0" + so[2:]
	return so if _la_so_dien_thoai(so) else ""


def doc_ai_dien(chu, ma_mon, khung, hom_nay, tran_ngay=180, chua_sl=None):
	"""THUẦN: đọc JSON trích đơn của mô hình và làm sạch. Giá trị nào không đúng dạng thì bỏ, không
	điền sai vào nháp. ma_mon: tập mã món đang bán; khung: các khung giờ giao; hom_nay: "YYYY-MM-DD".
	Trả (dien, chua_khop): dien chỉ có ô đọc được; chua_khop là tên món khách nói mà chưa khớp mã.
	chua_sl: danh sách truyền vào để nhận thêm (tên, số lượng) của từng món chưa khớp (v759)."""
	import datetime
	import json

	s = str(chu or "").strip()
	m = re.search(r"\{.*\}", s, re.S)
	try:
		d = json.loads(m.group(0)) if m else {}
	except ValueError:
		d = {}
	if not isinstance(d, dict):
		d = {}

	def chu_(v, n):
		v = str(v or "").strip() if isinstance(v, (str, int, float)) else ""
		return "" if so_tai_khoan_trong(v) else v[:n]

	dien, chua = {}, []
	ten = chu_(d.get("ten"), 140)
	if len(ten) >= 2:
		dien["ten"] = ten
	sdt = sdt_viet_nam(d.get("sdt"))
	if sdt:
		dien["sdt"] = sdt
	if isinstance(d.get("tai_quay"), bool):
		dien["tai_quay"] = 1 if d["tai_quay"] else 0
	dc = chu_(d.get("dia_chi"), 500)
	if len(dc) >= 8 and not dien.get("tai_quay"):
		dien["dia_chi"] = dc
	if d.get("nguoi_nhan_khac") is True:
		tn, sn = chu_(d.get("ten_nhan"), 140), sdt_viet_nam(d.get("sdt_nhan"))
		if len(tn) >= 2:
			dien["ten_nhan"] = tn
		if sn:
			dien["sdt_nhan"] = sn
	try:
		ng = datetime.date.fromisoformat(str(d.get("ngay") or "").strip())
		hn = datetime.date.fromisoformat(str(hom_nay)[:10])
		if hn <= ng <= hn + datetime.timedelta(days=tran_ngay):
			dien["ngay"] = ng.isoformat()
	except ValueError:
		pass
	kg = khung_cua_gio(d.get("gio"), khung)
	if kg:
		dien["khung_gio"] = kg
	mon, thu_tu = {}, []
	for x in d.get("mon") if isinstance(d.get("mon"), list) else []:
		if not isinstance(x, dict):
			continue
		ma = str(x.get("ma") or "").strip()
		try:
			sl = int(float(x.get("sl") or 1))
		except (TypeError, ValueError):
			sl = 1
		sl = max(1, min(sl, 99))
		if ma in (ma_mon or ()):
			if ma not in mon:
				thu_tu.append(ma)
				mon[ma] = 0
			mon[ma] = min(99, mon[ma] + sl)
		else:
			ten_mon = chu_(x.get("ten") or ma, 80)
			if ten_mon:
				chua.append(ten_mon)
				if chua_sl is not None:
					chua_sl.append((ten_mon, sl))
	if thu_tu:
		dien["mon"] = [{"ma": ma, "sl": mon[ma]} for ma in thu_tu]
	lc = chu_(d.get("loi_chuc"), 200)
	if lc:
		dien["loi_chuc"] = lc
	gc = chu_(d.get("ghi_chu"), 500)
	if gc:
		dien["ghi_chu"] = gc
	return dien, chua[:10]


DAU_NHAP = "Mã nháp chat tư vấn: "


def ghi_chu_don(p, ma_nhap, ten_sales, nguon_chu, ten_cua_hang=""):
	"""Ghi chú nội bộ của đơn Pancake. Dòng đầu mang mã nháp để lần bấm sau
	tìm lại đơn đã vào Pancake mà phản hồi rơi giữa đường (một nháp một đơn)."""
	p = p or {}
	dong = [DAU_NHAP + str(ma_nhap)]
	if ten_cua_hang:
		dong.append(("Nhận tại quầy: %s" if p.get("tai_quay") else "Cửa hàng làm và giao: %s") % ten_cua_hang)
	if ten_sales:
		dong.append("Sales chốt đơn: %s" % ten_sales)
	if nguon_chu:
		dong.append("Nguồn: %s" % nguon_chu)
	tt = dict((a, b) for a, b, _ in THANH_TOAN).get(p.get("thanh_toan"), "")
	if tt:
		dong.append("Thanh toán: %s" % tt)
	if p.get("thanh_toan") == TANG:
		ly_do = hang_tang_don.cau_ly_do(p.get("tang_ma"), p.get("tang_them"))
		dong.append("Không thu tiền khách." + (" Lý do tặng: %s" % ly_do if ly_do else ""))
	if int(float(p.get("giam") or 0)) > 0:
		dong.append("Giảm %s đ: %s" % ("{:,}".format(int(float(p.get("giam")))).replace(",", "."), str(p.get("ly_do_giam") or "").strip()))
	from vagabond import combo_don

	dong += combo_don.dong_ghi_chu(p)
	if p.get("vat"):
		dong.append("Khách lấy hoá đơn VAT")
	the = [str(x).strip() for x in (p.get("the") or []) if str(x).strip()][:10]
	if the:
		dong.append("Thẻ: %s" % ", ".join(the))
	if str(p.get("ghi_chu") or "").strip():
		dong.append(str(p.get("ghi_chu")).strip())
	return "\n".join(dong)


def than_don_pancake(p, hang, shop_id, ma_nhap, ten_sales="", nguon_chu="", moc_pancake=None, nguon_tk="",
		phi_doi_tac=None, cua_hang=None):
	"""Thân đơn gửi Pancake POS (cùng dạng đơn web, don_hang.tao_don). THUẦN.

	hang: [{variation_id (UUID), quantity}] đã đổi mã. shipping_fee là tiền
	tiệm THU của khách, partner_fee là tiền tiệm TRẢ bên giao: gửi cả hai
	(bài học đơn 91429 ngày 06/08/2026).
	"""
	p = p or {}
	ten = str(p.get("ten") or "").strip()
	sdt = re.sub(r"\D", "", str(p.get("sdt") or ""))
	tai_quay = bool(p.get("tai_quay"))
	if p.get("nguoi_nhan_la_nguoi_dat"):
		ten_nhan, sdt_nhan = ten, sdt
	else:
		ten_nhan = str(p.get("ten_nhan") or "").strip() or ten
		sdt_nhan = re.sub(r"\D", "", str(p.get("sdt_nhan") or "")) or sdt
	ch = cua_hang or {}
	# Nhận tại quầy: địa chỉ đơn là địa chỉ cửa hàng, như đơn web tự đến lấy.
	dia_chi = str(ch.get("dia_chi") or "").strip() if tai_quay else str(p.get("dia_chi") or "").strip()
	tong = tong_don(p, p.get("diem"))
	body = {
		"shop_id": int(shop_id),
		"bill_full_name": ten,
		"bill_phone_number": sdt,
		"shipping_address": {"full_name": ten_nhan, "phone_number": sdt_nhan, "address": dia_chi, "full_address": dia_chi},
		"items": [{"variation_id": h["variation_id"], "quantity": int(h["quantity"])} for h in (hang or [])],
		"note": ghi_chu_don(p, ma_nhap, ten_sales, nguon_chu, ch.get("nhan") or ""),
		"note_print": str(p.get("loi_chuc") or "").strip(),
		"shipping_fee": 0 if tai_quay else tong["phi_khach"],
		"partner_fee": 0 if tai_quay else int(float(p.get("phi_giao") or 0) if phi_doi_tac is None else phi_doi_tac),
		"received_at_shop": tai_quay,
		"status": 0,
	}
	if p.get("mien_phi") and not tai_quay:
		body["is_free_shipping"] = True
	# Đơn Tạm chưa điền lý do tặng: chưa ghi dấu lên đơn, Sửa đơn điền đủ thì ghi, còn thiếu thì chưa Xác nhận được (Codex #1347).
	if p.get("thanh_toan") == TANG and not hang_tang_don.loi_ly_do(p.get("tang_ma"), p.get("tang_them")):
		body["hang_tang"] = {"ma": p.get("tang_ma"), "them": p.get("tang_them")}
	if moc_pancake:
		body["estimate_delivery_date"] = moc_pancake
	# Thẻ ghi vào ghi chú đơn, không gửi ô tags: thẻ đơn Pancake là danh mục
	# riêng có mã, gửi chữ lạ có thể bị Pancake từ chối cả đơn.
	nguon_tk = str(nguon_tk or "").strip()
	if nguon_tk:
		try:
			body["account"] = int(nguon_tk)
		except ValueError:
			body["account_name"] = nguon_tk
	return body


def moc_giao(ngay, khung_gio):
	"""'2026-12-24T13:00' từ ngày và khung '13h - 15h' (giờ Việt Nam)."""
	if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(ngay or "")):
		return ""
	m = re.match(r"^(\d{1,2})h", str(khung_gio or ""))
	return "%sT%02d:00" % (ngay, int(m.group(1)) if m else 0)


def tim_don_cua_nhap(ds_don, ma_nhap):
	"""Đơn Pancake mang dấu của bản nháp (dòng 'Mã nháp chat tư vấn: DHT-...' trong
	ghi chú), bỏ đơn đã huỷ. Trả (pancake_id, display_id) hoặc (None, None)."""
	dau = DAU_NHAP + str(ma_nhap)
	for d in ds_don or []:
		if not isinstance(d, dict):
			continue
		if dau not in [x.strip() for x in str(d.get("note") or "").splitlines()]:
			continue
		try:
			tt = int(d.get("status") or 0)
		except (TypeError, ValueError):
			tt = 0
		if tt in (6, 7):
			continue
		ma = d.get("id") or d.get("system_id")
		if ma:
			return str(ma), str(d.get("display_id") or ma)
	return None, None


def _toa_do(v):
	try:
		x = float(v)
	except (TypeError, ValueError):
		return None
	return x if -180 <= x <= 180 else None


def chuan_nhap(d, ma_mon_hop_le, sales_hop_le, cua_hang_hop_le=None):
	"""Làm sạch bản nháp đơn từ màn hình. Mã món, Sales, cách thanh toán không
	có trong danh mục thì bỏ hoặc trả lỗi; giá món KHÔNG nhận từ màn hình (máy
	chủ đọc lại giá niêm yết). Trả (bản sạch, danh sách lỗi)."""
	d = d if isinstance(d, dict) else {}
	loi = []
	mon = []
	for x in d.get("mon") or []:
		ma = str((x or {}).get("ma") or "").strip()
		try:
			sl = int(x.get("sl") or 0)
		except (TypeError, ValueError):
			sl = 0
		if not ma or sl <= 0:
			continue
		if ma not in ma_mon_hop_le:
			loi.append("Món %s không có trong danh mục đang bán." % ma)
			continue
		mon.append({"ma": ma, "sl": min(sl, 999)})
	sales = str(d.get("sales") or "").strip()
	if sales and sales not in sales_hop_le:
		loi.append("Sales chốt đơn không phải tài khoản Sales đang dùng.")
		sales = ""
	tt = d.get("thanh_toan") if d.get("thanh_toan") in MA_THANH_TOAN else ""

	def so(v):
		try:
			return max(0, int(float(v or 0)))
		except (TypeError, ValueError):
			return 0

	def chu(v, n=300):
		return str(v or "").strip()[:n]

	sach = {
		"ten": chu(d.get("ten"), 140), "sdt": re.sub(r"\D", "", str(d.get("sdt") or ""))[:15],
		# v1082: tên máy tự điền và nguồn của nó (ho_so, kenh); ô tên còn y như vậy thì lần mở sau được cập nhật.
		"ten_may": chu(d.get("ten_may"), 140), "ten_tu": d.get("ten_tu") if d.get("ten_tu") in ("ho_so", "kenh") else "",
		"dia_chi": chu(d.get("dia_chi"), 500), "ma_dia_chi": chu(d.get("ma_dia_chi"), 40),
		# v751: phường, tỉnh tách riêng để Vận đơn xếp tuyến theo phường; địa chỉ cũ để đối chiếu.
		"phuong": chu(d.get("phuong"), 140), "tinh": chu(d.get("tinh"), 140), "dia_chi_cu": chu(d.get("dia_chi_cu"), 500),
		"lat": _toa_do(d.get("lat")), "lng": _toa_do(d.get("lng")),
		"nguoi_nhan_la_nguoi_dat": 1 if d.get("nguoi_nhan_la_nguoi_dat") else 0,
		"ten_nhan": chu(d.get("ten_nhan"), 140), "sdt_nhan": re.sub(r"\D", "", str(d.get("sdt_nhan") or ""))[:15],
		"cua_hang": chu(d.get("cua_hang"), 40), "mon": mon, "tai_quay": 1 if d.get("tai_quay") else 0,
		"ngay": chu(d.get("ngay"), 10), "khung_gio": chu(d.get("khung_gio"), 20), "thanh_toan": tt,
		# Nhận tại quầy thì không có phí giao: chuẩn hoá MỘT lần ở đây để màn hình,
		# bản nháp và đơn Pancake cùng một tổng (Codex #671).
		"phi_giao": 0 if d.get("tai_quay") else so(d.get("phi_giao")),
		"phi_nguon": "" if d.get("tai_quay") else chu(d.get("phi_nguon"), 120),
		"mien_phi": 1 if d.get("mien_phi") and not d.get("tai_quay") else 0,
		# Hàng tặng xuất nguyên giá nên không mang giảm giá (anh Việt 31/12/2026).
		"giam": 0 if tt == TANG else so(d.get("giam")),
		"tang_ma": chu(d.get("tang_ma"), 4).upper() if tt == TANG else "", "tang_them": chu(d.get("tang_them"), 140) if tt == TANG else "",
		"ly_do_giam": chu(d.get("ly_do_giam"), 200),
		"diem": 0, "vat": 1 if d.get("vat") else 0, "mst": re.sub(r"\D", "", str(d.get("mst") or ""))[:14],
		"ten_cty": chu(d.get("ten_cty"), 200), "dia_chi_cty": chu(d.get("dia_chi_cty"), 300),
		"email_hd": chu(d.get("email_hd"), 140), "sales": sales, "loi_chuc": chu(d.get("loi_chuc"), 200),
		"ghi_chu": chu(d.get("ghi_chu"), 500), "the": [chu(x, 40) for x in (d.get("the") or []) if chu(x, 40)][:10],
		# v754: ô do trợ lý điền (Điền từ chat), còn viền vàng tới khi Sales sửa hoặc bấm Đã kiểm.
		"ai_dien": [k for k in O_AI if k in (d.get("ai_dien") if isinstance(d.get("ai_dien"), list) else [])],
		# v754: lựa chọn Sales đã bấm (Giao tận nơi/Nhận tại quầy, người nhận) để Điền từ chat không đổi lại.
		"sales_chon": [k for k in SALES_CHON if k in (d.get("sales_chon") if isinstance(d.get("sales_chon"), list) else [])],
		# v777 tự điền sau tin khách: ô Sales đã sửa hay xoá (máy không điền lại), tin đã áp,
		# các thay đổi "cũ -> mới" Sales đã bỏ qua.
		"sales_sua": [k for k in O_AI if k in (d.get("sales_sua") if isinstance(d.get("sales_sua"), list) else [])],
		"ai_tin": chu(d.get("ai_tin"), 140),
		# v1161: món quà Sales đã lỡ thêm tay và máy đã đổi sang 0 đ; thêm lần nữa là khách mua thêm.
		"qua_da": [chu(x, 140) for x in (d.get("qua_da") if isinstance(d.get("qua_da"), list) else []) if chu(x, 140)][-20:],
		# Số món đã đổi sang quà của từng mã: không giữ được quà thì món trở lại phần tính tiền.
		"qua_tay": [{"ma": chu(x.get("ma"), 140), "sl": min(so(x.get("sl")), 999)} for x in (d.get("qua_tay") if isinstance(d.get("qua_tay"), list) else [])
			if isinstance(x, dict) and chu(x.get("ma"), 140) and so(x.get("sl"))][-20:],
		"ai_bo": [chu(x, 300) for x in (d.get("ai_bo") if isinstance(d.get("ai_bo"), list) else []) if chu(x, 300)][-30:],
	}
	if cua_hang_hop_le is not None and sach["cua_hang"] and sach["cua_hang"] not in cua_hang_hop_le:
		loi.append("Cửa hàng đã chọn không còn nhận đơn. Chọn lại cửa hàng.")
		sach["cua_hang"] = ""
	if sach["vat"]:
		from vagabond import hoa_don_vat

		loi_hd = hoa_don_vat.loi_nguoi_mua(sach["mst"], sach["ten_cty"])
		if loi_hd:
			loi.append(loi_hd)
	from vagabond import combo_don

	combo = combo_don.sach(d.get("combo"))
	if combo:
		sach["combo"] = combo
	return sach, loi


# v739 (anh Việt 08/12/2026, nối tin Instagram): Trang phải đăng ký ứng dụng thì Meta
# mới gửi tin Messenger, Instagram về. Instagram chỉ cần Trang đăng ký một trường bất kỳ;
# trường tin Instagram khai ở mục Webhooks của ứng dụng trên Meta.
# v1070: thêm standby, tin của cuộc chat đang do ứng dụng khác (Pancake) giữ.
TRUONG_TRANG = "messages,messaging_postbacks,message_echoes,standby,message_reads"


def loi_giu_chat(tra):
	"""THUẦN: Meta từ chối gửi vì cuộc chat đang do ứng dụng khác giữ thì trả câu chỉ chỗ trả lời, còn lại trả ""."""
	loi = (tra or {}).get("error") if isinstance(tra, dict) else None
	chu = str(loi.get("message") or "") if isinstance(loi, dict) else ""
	return "Cuộc chat này Pancake còn giữ nên app chưa gửi được. Trả lời khách này trên Pancake." if "thread owner" in chu.lower() else ""


QUYEN_NHAN_TIN = "pages_messaging, pages_manage_metadata, instagram_basic, instagram_manage_messages"


def ket_qua_dang_ky_trang(j):
	"""THUẦN: (đạt, câu cho người bấm) từ trả lời của POST /{trang}/subscribed_apps.
	j None: chưa gọi được Meta (mất mạng, hết giờ)."""
	if j is None:
		return False, "Chưa gọi được Meta (mất kết nối). Bấm lại sau ít phút."
	j = j if isinstance(j, dict) else {}
	loi = j.get("error")
	if not isinstance(loi, dict):
		if j.get("success") is True:
			return True, ""
		return False, "Meta chưa xác nhận đăng ký. Bấm lại sau ít phút."
	try:
		ma = int(loi.get("code"))
	except (TypeError, ValueError):
		ma = None
	if ma in (190, 102, 463, 467):
		return False, ("Token Facebook hết hạn hoặc bị thu hồi. Quản trị hệ thống tạo token mới cho người dùng "
			"hệ thống Vagabond ERP, dán vào Cài đặt lõi và API, mục Đăng bài mạng xã hội.")
	if ma in (10, 200, 283, 299, 3):
		return False, ("Token Facebook thiếu quyền nhắn tin. Quản trị hệ thống tạo lại token cho người dùng hệ thống "
			"Vagabond ERP, tích thêm " + QUYEN_NHAN_TIN + ", dán vào Cài đặt lõi và API.")
	tin = str(loi.get("error_user_msg") or loi.get("message") or "").strip()
	return False, ("Meta chưa nhận đăng ký: %s" % tin[:200]) if tin else "Meta chưa nhận đăng ký. Bấm lại sau ít phút."


# v743 (anh Việt 08/12/2026): bật kênh và khai khoá Meta làm ngay trên màn Trợ lý trả
# lời khách, mục Kết nối kênh, thay cho trang Desk (anh không mở được Desk).
O_KET_NOI_BAT = ("bat", "fb_nhan", "fb_gui", "ig_nhan", "ig_gui", "fbso_nhan", "fbso_gui", "igso_nhan", "igso_gui", "tt_nhan", "tt_gui", "zl_nhan", "zl_gui", "zcn_nhan", "zcn_gui", "zcr_nhan", "zcr_gui", "wa_nhan", "wa_gui", FQ.O_BAT)
# v1144: các ô chủ Zalo riêng tự khai được dù không phải quản trị.
O_RIENG = ("zcr_nhan", "zcr_gui", "zcr_chu", "pc_zcr_trang", "pc_zcr_ma")
O_KET_NOI_KHOA = ("meta_verify_token", "meta_app_secret", "pc_fb_ma", "pc_ig_ma", "pc_tt_ma", "pc_zcn_ma", "pc_zcr_ma")
TEN_KHOA = {"meta_verify_token": "Verify token Messenger", "meta_app_secret": "App Secret của ứng dụng Meta",
	"pc_fb_ma": "Mã truy cập trang Facebook trên Pancake", "pc_ig_ma": "Mã truy cập trang Instagram trên Pancake",
	"pc_tt_ma": "Mã truy cập trang TikTok trên Pancake", "pc_zcn_ma": "Mã truy cập trang Zalo cá nhân trên Pancake",
	"pc_zcr_ma": "Mã truy cập trang Zalo riêng trên Pancake"}
# Mã truy cập trang của Pancake là chuỗi JWT, dài hơn khoá Meta.
TRAN_KHOA = {o: 2000 for o in P.O_MA}


def loi_hai_cong_tac_don(c):
	"""v964: "Mọi đơn thành đơn đặt trước ERP" (đơn vẫn qua Pancake) và "Lên đơn chat vào ERP" (đơn
	chat không qua Pancake) là hai đường khác nhau, bật cả hai thì đơn chat không có vận đơn."""
	if str(c.get("don_ve_erp") or 0) == "1" and str(c.get("len_don_erp") or 0) == "1":
		return ["Chỉ bật một trong hai: Mọi đơn thành đơn đặt trước ERP, hoặc Lên đơn chat vào ERP."]
	return []


def kiem_ket_noi(d):
	"""THUẦN: lọc gói Lưu kết nối gửi lên -> (ô cần ghi, danh sách lỗi).

	Công tắc chỉ nhận 0 hoặc 1. Khoá để trống là GIỮ khoá cũ (khoá không bao giờ
	gửi xuống máy nên ô luôn trống khi mở); muốn gỡ thì gửi tên ô trong xoa_khoa.
	Ô lạ thì báo lỗi, không lặng lẽ bỏ qua."""
	d = d if isinstance(d, dict) else {}
	ra, loi = {}, []
	for k, v in d.items():
		if k == "xoa_khoa":
			continue
		if k in O_KET_NOI_BAT:
			if v in (0, 1, "0", "1", True, False):
				ra[k] = 1 if v in (1, "1", True) else 0
			else:
				loi.append("Công tắc %s chỉ nhận bật hoặc tắt." % k)
		elif k == "zcr_chu":
			# Tài khoản có thật, có vai Sales hay không thì chat_rieng.giu_cai_dat kiểm lúc lưu.
			if v is not None and not isinstance(v, str):
				loi.append("Chủ Zalo riêng không hợp lệ.")
			else:
				ra[k] = (v or "").strip()
		elif k in O_KET_NOI_KHOA:
			chu = "" if v is None else str(v).strip()
			if not chu:
				continue
			tran = TRAN_KHOA.get(k, 200)
			if len(chu) > tran or re.search(r"\s", chu):
				loi.append("%s không được có dấu cách và dài tối đa %d ký tự." % (TEN_KHOA[k], tran))
				continue
			ra[k] = chu
		elif k in P.O_NGUON:
			if v in P.NGUON:
				ra[k] = v
			else:
				loi.append("Nguồn tin chỉ chọn Meta hoặc Pancake.")
		elif k in P.O_TRANG:
			chu = "" if v is None else str(v).strip()
			if chu and P.loi_trang(k, chu):
				loi.append(P.loi_trang(k, chu))
			else:
				ra[k] = chu
		else:
			loi.append("Ô %s không sửa ở đây được." % k)
	for k in d.get("xoa_khoa") or []:
		if k in O_KET_NOI_KHOA:
			if k in ra:
				loi.append("%s: vừa gõ khoá mới vừa chọn gỡ, chọn một." % TEN_KHOA[k])
			else:
				ra[k] = ""
		else:
			loi.append("Không gỡ được khoá ở ô %s." % k)
	return ra, loi


# ---------------------------------------------------------------- v757 tiền và xem lại đơn đã đặt
# Góp ý 09/12 (quầy): khách đã chuyển khoản mà thẻ Tạo đơn vẫn "đã gửi mã QR", chip
# hội thoại vẫn Thanh toán; và không xem lại được đơn đã đặt ngay trên màn chat.
# Tiền của đơn Pancake đọc theo dòng sao kê mang nội dung chuyển khoản của mã QR
# (Pancake có lúc không tự đánh dấu đơn đã trả); đơn ERP đọc phiếu thu (tom_tat).

TIEN = {
	"da_tra": ("Đã trả tiền", "xa"),
	"cho_tra": ("Chờ khách trả", "va"),
	"chua_gui": ("Chưa gửi mã trả", "va"),
	"khi_nhan": ("Trả khi nhận", "vi"),
	"tang": ("Hàng tặng, không thu", "xa"),
	"da_huy": ("Đã huỷ", "xm"),
}


def tt_tien(thanh_toan, da_tra, co_link=False, huy=False):
	"""THUẦN: trạng thái tiền của MỘT đơn đã lên, cho chip trên thẻ và bảng xem lại đơn.
	Trả {ma, chu, mau}."""
	if huy:
		ma = "da_huy"
	elif da_tra:
		ma = "da_tra"
	elif thanh_toan == TANG:
		ma = "tang"
	elif thanh_toan == "tien_mat":
		ma = "khi_nhan"
	else:
		ma = "cho_tra" if co_link else "chua_gui"
	return {"ma": ma, "chu": TIEN[ma][0], "mau": TIEN[ma][1]}


def _chu_so(x):
	return re.sub(r"[^0-9A-Z]", "", str(x or "").upper())


def mau_loc_ck(nd):
	"""THUẦN: mẫu LIKE lọc trước dòng sao kê cho nội dung đã chuẩn hoá: % giữa từng ký tự,
	để mô tả có dấu cách, gạch chèn giữa mã vẫn lọt qua; khop_sao_ke quyết định sau."""
	return "%" + "%".join(_chu_so(nd)) + "%"


def xep_mon_chua_khop(ten, sl, ds, tran=4):
	"""THUẦN (v759, anh Việt 09/12): khách nhắc món mà trợ lý chưa chọn được mã (vd. "Panettone").
	ds: món đang bán tìm theo tên đó. Một món khớp thì thêm luôn; nhiều món thì để Sales chọn một
	trong tối đa `tran` món; không món nào thì báo chưa khớp như cũ.
	Trả ("them", {ma, sl}) | ("chon", {ten, sl, ds}) | ("khong", ten)."""
	ds = [m for m in ds or [] if isinstance(m, dict) and m.get("ma")]
	if len(ds) == 1:
		return "them", {"ma": ds[0]["ma"], "sl": sl}
	if ds:
		return "chon", {"ten": ten, "sl": sl, "ds": ds[:tran]}
	return "khong", ten


def khop_sao_ke(noi_dung, so_tien, dong):
	"""THUẦN: dòng sao kê có phải tiền khách trả cho mã QR này: nội dung chuyển khoản
	(bỏ dấu cách, gạch, viết hoa) nằm trong mô tả hay số tham chiếu, và tiền vào ít nhất
	bằng số của mã. Nội dung rỗng hay ngắn hơn 8 ký tự thì không khớp (tránh khớp nhầm)."""
	nd = _chu_so(noi_dung)
	if len(nd) < 8:
		return False
	if float((dong or {}).get("deposit") or 0) < float(so_tien or 0) or float(so_tien or 0) <= 0:
		return False
	return nd in _chu_so((dong or {}).get("description")) or nd in _chu_so((dong or {}).get("reference_number"))


def ht_da_tra_het(ds_tien):
	"""THUẦN: hội thoại ở giai đoạn Thanh toán chuyển sang Đã nhận khi MỌI đơn trả
	online (chuyển khoản, thẻ) đã gửi mã trong hội thoại đều đã trả, và có ít nhất một
	đơn như vậy. ds_tien: [{ma}] của tt_tien; đơn huỷ và đơn trả khi nhận không tính."""
	tinh = [x for x in ds_tien or [] if x.get("ma") in ("da_tra", "cho_tra", "chua_gui")]
	return bool(tinh) and all(x["ma"] == "da_tra" for x in tinh)


def ve_don(d, p, tien, ten_cua_hang=None):
	"""THUẦN: một đơn đã lên cho bảng xem lại (thẻ Tạo đơn, tab Thông tin). d: dòng
	Don Hop Thu (name, ma_don, tong, gui_luc, phieu_dat, link_tt); p: du_lieu đã thêm
	giá món; tien: tt_tien. Không trả mã nội bộ nào ngoài mã đơn khách thấy."""
	p = p or {}
	tai_quay = 1 if p.get("tai_quay") else 0
	ch = (ten_cua_hang or {}).get(str(p.get("cua_hang") or "").strip().upper(), "")
	nhan_khac = not p.get("nguoi_nhan_la_nguoi_dat") and not tai_quay and (p.get("ten_nhan") or p.get("sdt_nhan"))
	tt = dict((a, b) for a, b, _ in THANH_TOAN).get(p.get("thanh_toan"), "")
	mon = [{"ten": str(m.get("ten") or m.get("ma") or ""), "sl": int(m.get("sl") or 0), "gia": int(m.get("gia") or 0),
		"anh": m.get("anh") or ""} for m in p.get("mon") or [] if isinstance(m, dict)]
	# Codex #693: phí khách trả, giảm giá lấy từ MỘT nơi tính tinh_tong (như lúc lên đơn), không đọc phí gốc.
	phi_goc = 0 if tai_quay else int(float(p.get("phi_giao") or 0))
	tg = tong_don(dict(p, mon=mon, phi_giao=phi_goc))
	return {
		"name": d.get("name"), "ma_don": str(d.get("ma_don") or ""), "tong": int(d.get("tong") or 0),
		"gui_luc": str(d.get("gui_luc") or ""), "noi_len": "ERP" if d.get("phieu_dat") or la_so_don(d.get("ma_don")) else "Pancake",
		"ten": str(p.get("ten") or ""), "sdt": str(p.get("sdt") or ""), "ngay": str(p.get("ngay") or "")[:10],
		"khung_gio": str(p.get("khung_gio") or ""), "tai_quay": tai_quay,
		"cua_hang": ("Khách nhận tại " if tai_quay else "Làm và giao từ ") + ch if ch else "",
		"dia_chi": "" if tai_quay else str(p.get("dia_chi") or ""),
		"nguoi_nhan": (str(p.get("ten_nhan") or "") + (" · " + str(p.get("sdt_nhan")) if p.get("sdt_nhan") else "")) if nhan_khac else "",
		"mon": mon, "phi_giao": tg["phi_khach"], "mien_phi": 1 if phi_goc > 0 and not tg["phi_khach"] else 0,
		"giam": tg["giam"], "loi_chuc": str(p.get("loi_chuc") or ""),
		"ghi_chu": str(p.get("ghi_chu") or ""), "thanh_toan": tt, "tien": tien,
		# v1082: tab Thông tin cũng có nút Gửi QR, Gửi link thẻ như thẻ Tạo đơn (một dòng đơn dùng chung).
		"tam": 1 if d.get("tam") else 0,
		"xac_nhan_luc": str(d.get("xac_nhan_luc") or ""), "xn_dang": d.get("xn_dang") or 0,
		"da_gui_ma": 1 if d.get("link_tt") else 0, "phieu_dat": 1 if d.get("phieu_dat") else 0,
		"the": 1 if (d.get("phieu_dat") or p.get("don_web") or la_so_don(d.get("ma_don"))) and p.get("thanh_toan") == "the" else 0,
		# v780: nút Sửa đơn trên bảng xem lại; máy chủ kiểm lại mọi điều kiện khi mở và khi cập nhật.
		"sua_duoc": 0 if (tien or {}).get("ma") == "da_huy" or p.get("don_web") else 1,
		# v1149: đơn còn sống thì có nút Huỷ đơn; đơn đã huỷ mà còn giữ tiền khách thì có nút Hoàn tiền.
		"huy_duoc": 0 if (tien or {}).get("ma") == "da_huy" else 1, "cho_hoan": 1 if d.get("cho_hoan") else 0,
		"so_lan_sua": len([x for x in p.get("sua") or [] if isinstance(x, dict)]),
	}


# ---------------------------------------------------------------- v764 thẻ món

# Anh Việt duyệt 09/12/2026: nút Gửi món gửi thẻ có ảnh, tên, giá, hai dòng mô tả và HAI nút
# "Xem và đặt trên web", "Đặt qua tin nhắn". Mỗi kênh một khuôn tin chính thức:
#   - Messenger, Instagram: băng chuyền (generic template), tối đa 10 thẻ;
#   - Zalo OA (tin tư vấn, không có băng chuyền): mỗi món một tin ảnh kèm chữ, rồi một tin có nút;
#   - WhatsApp: mỗi món một tin có ảnh, link web trong thân tin và nút trả lời "Đặt qua tin nhắn"
#     (WhatsApp không cho một tin vừa có nút link vừa có nút trả lời).
# Khách bấm "Đặt qua tin nhắn" thì chat hiện "Đặt qua tin nhắn: <tên món>" (doc_meta, doc_whatsapp
# đọc payload; Zalo tự gửi chữ của nút), Sales lên đơn luôn.
TRAN_THE = 10
NUT_WEB = "Xem và đặt trên web"
NUT_DAT = "Đặt qua tin nhắn"
TIEN_TO_DAT = NUT_DAT + ": "
TRAN_TIEU_DE = 80      # Messenger: tiêu đề và dòng phụ của thẻ tối đa 80 ký tự.
TRAN_NUT_ZALO = 5      # Zalo: tối đa 5 nút một tin.
TRAN_NUT_TEN = 20      # Messenger, WhatsApp: chữ trên nút tối đa 20 ký tự.
CHAN_THE = "The Vagabond Pâtisserie"


def chu_tien(n):
	"""30000 -> "30.000 đ". THUẦN."""
	try:
		n = int(round(float(n or 0)))
	except (TypeError, ValueError):
		n = 0
	return "{:,}".format(n).replace(",", ".") + " đ"


def _cat(chu, dai):
	chu = " ".join(str(chu or "").split())
	return chu if len(chu) <= dai else chu[:dai - 3].rstrip(" ,;:.") + "..."


def tieu_de_the(m):
	"""Dòng đầu của thẻ: "Tên · 30.000 đ", tối đa 80 ký tự (tên dài thì cắt tên, giữ giá)."""
	gia = " · " + chu_tien(m.get("gia"))
	return _cat(m.get("ten") or m.get("ma") or "", TRAN_TIEU_DE - len(gia)) + gia


def phu_the(m):
	"""Hai dòng mô tả dưới tên (tối đa 80 ký tự). Món chưa có mô tả thì rỗng."""
	return _cat(m.get("mo_ta"), TRAN_TIEU_DE)


def tom_tat_the(tieu_de):
	"""Chữ lưu trong sổ tin và dòng xem trước của thẻ món: "[Thẻ món] A · 30.000 đ; B · ...".
	MỘT nguồn cho dòng mình gửi và tin vọng Meta gửi lại (doc_meta), để tin vọng khớp dòng đã có."""
	return ("[Thẻ món] " + "; ".join(str(x or "") for x in tieu_de if x))[:4000]


def chon_mon_hop_le(ma_ds):
	"""Danh sách mã Sales tick: bỏ rỗng, bỏ trùng, giữ thứ tự. Trả (ds, lỗi)."""
	if isinstance(ma_ds, str):
		ma_ds = [ma_ds]
	ra = []
	for m in ma_ds or []:
		m = str(m or "").strip()
		if m and m not in ra:
			ra.append(m)
	if not ra:
		return [], "Chưa chọn món nào."
	if len(ra) > TRAN_THE:
		return [], "Mỗi lần gửi tối đa %d món." % TRAN_THE
	return ra, ""


def the_hien(m):
	"""Dữ liệu một thẻ để app vẽ lại trong khung chat (lưu ở ô the_mon của tin)."""
	return {"ma": m.get("ma") or "", "ten": m.get("ten") or "", "gia": int(m.get("gia") or 0), "anh": m.get("anh") or "",
		"mo_ta": phu_the(m), "link": m.get("link") or ""}


def _payload_dat(ten):
	return TIEN_TO_DAT + _cat(ten, 200)


def _vua(kenh, chu):
	"""Tin chữ còn trong trần của kênh. Instagram đếm byte (chữ có dấu tốn 2, 3 byte), kênh khác đếm ký tự. THUẦN."""
	return len(chu.encode("utf-8")) <= 1000 if SO.goc(kenh) == "instagram" else len(chu) <= 2000


def chu_menu_banh(nhom, link, kenh=""):
	"""v1082 (anh Việt 26/12/2026: khách hỏi bánh thì gửi được luôn menu bánh đang có, không gửi từng món).
	Một tin chữ: mỗi loại bánh một dòng, các cỡ và giá nằm chung dòng, cuối tin là link xem ảnh. Không ghi số
	còn lại cho khách. Dài quá trần của kênh thì cắt theo dòng và nói còn mấy loại. Không có bánh thì "". THUẦN."""
	dong = []
	for g in nhom or []:
		co = ["%s%s đ" % (("%dcm " % int(s["cm"])) if s.get("cm") else "", "{:,.0f}".format(int(s.get("gia") or 0)).replace(",", "."))
			for s in g.get("sizes") or [] if int(s.get("gia") or 0) > 0 and int(s.get("con") or 0) > 0]
		if co:
			dong.append("- %s: %s" % (" ".join(str(g.get("ten") or "").split()), ", ".join(co)))
	if not dong:
		return ""
	for n in range(len(dong), 0, -1):
		giua = dong[:n] + (["- Và %d loại khác" % (len(dong) - n)] if n < len(dong) else [])
		chu = "Dạ hôm nay The Vagabond đang có sẵn:\n%s\n\nXem ảnh và đặt bánh tại: %s" % ("\n".join(giua), link)
		if _vua(kenh, chu):
			return chu
	return ""


def goi_the_mon(kenh, mon, chu_kem=""):
	"""Các tin phải gửi cho một lần Gửi món. THUẦN.

	mon: [{ma, ten, gia, anh (https hoặc rỗng), mo_ta, link}]. Trả danh sách tin theo thứ tự gửi,
	mỗi tin {"vai", "loai", "chu" (lưu sổ), "the" (thẻ để app vẽ), "msg" (thân tin đúng khuôn của kênh)}.
	"vai" là phần đuôi khoá gửi của tin, cố định theo vai tin (câu kèm, băng chuyền, món thứ i, tin nút)
	chứ không theo số thứ tự, để xoá câu kèm rồi gửi lại thì thẻ không mượn khoá của câu kèm đã tới (Codex #702).
	Câu gửi kèm rỗng thì không có tin chữ đầu (Messenger, Instagram, WhatsApp) hoặc tin nút dùng câu mặc định (Zalo).
	"""
	kenh, chu_kem = SO.goc(kenh), str(chu_kem or "").strip()
	ra = []
	if kenh in ("facebook", "instagram"):
		if chu_kem:
			ra.append({"vai": "chu", "loai": "Chữ", "chu": chu_kem, "the": [], "msg": {"text": chu_kem}})
		el = []
		for m in mon:
			e = {"title": tieu_de_the(m)}
			if phu_the(m):
				e["subtitle"] = phu_the(m)
			if m.get("anh"):
				e["image_url"] = m["anh"]
			nut = []
			if m.get("link"):
				nut.append({"type": "web_url", "url": m["link"], "title": NUT_WEB})
				if kenh == "facebook":
					e["default_action"] = {"type": "web_url", "url": m["link"]}
			nut.append({"type": "postback", "title": NUT_DAT, "payload": _payload_dat(m.get("ten"))})
			e["buttons"] = nut
			el.append(e)
		ra.append({"vai": "the", "loai": "Thẻ món", "chu": tom_tat_the([tieu_de_the(m) for m in mon]), "the": [the_hien(m) for m in mon],
			"msg": {"attachment": {"type": "template", "payload": {"template_type": "generic",
				"image_aspect_ratio": "horizontal", "elements": el}}}})
		return ra
	if kenh == "zalo":
		for i, m in enumerate(mon):
			chu = tieu_de_the(m) + ("\n" + phu_the(m) if phu_the(m) else "")
			if m.get("anh"):
				msg = {"text": chu, "attachment": {"type": "template", "payload": {"template_type": "media",
					"elements": [{"media_type": "image", "url": m["anh"]}]}}}
			else:
				msg = {"text": chu}
			# Chữ lưu sổ là đúng chữ đã gửi: tin vọng oa_send_* của Zalo mang chữ này, khớp dòng đã có.
			ra.append({"vai": "mon:%d" % i, "loai": "Thẻ món", "chu": chu, "the": [the_hien(m)], "msg": msg})
		co_link = [m for m in mon if m.get("link")][:TRAN_NUT_ZALO - 1]
		nut = [{"title": _cat("Xem " + (m.get("ten") or "") + " trên web", 100), "type": "oa.open.url",
			"payload": {"url": m["link"]}} for m in co_link]
		nut.append({"title": NUT_DAT, "type": "oa.query.show", "payload": _payload_dat(", ".join(m.get("ten") or "" for m in mon))})
		chu = chu_kem or "Dạ The Vagabond gửi %d món ạ." % len(mon)
		ra.append({"vai": "nut", "loai": "Chữ", "chu": chu, "the": [], "msg": {"text": chu, "attachment": {"type": "template",
			"payload": {"buttons": nut}}}})
		return ra
	if kenh == "whatsapp":
		if chu_kem:
			ra.append({"vai": "chu", "loai": "Chữ", "chu": chu_kem, "the": [], "msg": {"type": "text", "text": {"body": chu_kem}}})
		for i, m in enumerate(mon):
			than = "*" + tieu_de_the(m) + "*" + ("\n" + phu_the(m) if phu_the(m) else "")
			if m.get("link"):
				than += "\n" + NUT_WEB + ": " + m["link"]
			it = {"type": "button", "body": {"text": than[:1024]}, "footer": {"text": CHAN_THE},
				"action": {"buttons": [{"type": "reply", "reply": {"id": _payload_dat(m.get("ten")), "title": NUT_DAT}}]}}
			if m.get("anh"):
				it["header"] = {"type": "image", "image": {"link": m["anh"]}}
			ra.append({"vai": "mon:%d" % i, "loai": "Thẻ món", "chu": tom_tat_the([tieu_de_the(m)]), "the": [the_hien(m)],
				"msg": {"type": "interactive", "interactive": it}})
		return ra
	return []


def chu_tin_vong_the(tep):
	"""Tin vọng Meta gửi lại khi Trang gửi băng chuyền: đọc tiêu đề các thẻ để chữ khớp
	tom_tat_the của dòng đã ghi. Không đọc được thì rỗng."""
	for x in tep or []:
		if str(x.get("type") or "") != "template":
			continue
		el = ((x.get("payload") or {}).get("elements") or [])
		tieu = [str(e.get("title") or "") for e in el if isinstance(e, dict)]
		if tieu:
			return tom_tat_the(tieu)
	return ""


def chon_tu_noi(ds):
	"""v771: danh sách mã khách trùng số -> mã khách để tự nối khi CHỈ một hồ
	sơ khớp; không có hoặc từ hai hồ sơ trở lên thì "" (Sales chọn). THUẦN."""
	ds = [x for x in dict.fromkeys(ds or []) if x]
	return ds[0] if len(ds) == 1 else ""


# v771 Codex #710: ký tự người gõ chen vào số điện thoại trên hồ sơ khách.
KY_TU_SO_TRANG_TRI = (" ", ".", "-", "+", "(", ")")


def dang_so_luu(s9):
	"""Các dạng một số (chín chữ số, không số 0 đầu) có thể được lưu trên hồ sơ
	sau khi bỏ ký tự trang trí: 9 số, 0 + 9 số, 84 + 9 số. THUẦN."""
	s9 = str(s9 or "").strip()
	return (s9, "0" + s9, "84" + s9) if s9 else ()


def duoc_tu_noi(hang):
	"""Codex #710: hội thoại còn được máy tự nối không: chưa có khách và Sales
	chưa bấm Bỏ nối. `hang` là dòng đọc sau khoá (None: không có). THUẦN."""
	if not hang:
		return False
	return not (hang.get("khach") or int(hang.get("khong_tu_noi") or 0))


# v811 (#774 mục 7.2): chủ đề câu mẫu ưu tiên theo loại chat của hội thoại (đoán trước khi gọi AI).
_CHU_DE_THEO_LOAI = {"Hỏi mua": "tu_van_chon", "Chốt đơn": "dat_don", "Khiếu nại": "khieu_nai",
	"Hỏi thông tin": "gio_giao"}


def chu_de_tu_loai(loai_chat):
	"""THUẦN: loại chat -> chủ đề câu mẫu nên đưa trước; không rõ thì None."""
	return _CHU_DE_THEO_LOAI.get(str(loai_chat or ""))


def ten_tu_hoi_thoai(tra, ma_khach):
	"""THUẦN (v1229): hồ sơ khách từ câu trả lời /me/conversations?user_id=...&fields=participants của Meta, cùng dạng với hồ
	sơ đọc thẳng. Chỉ nhận đúng người mang mã ma_khach, không lấy nhầm tên Trang; không thấy thì {}."""
	for ht in (tra or {}).get("data") or []:
		for n in ((ht.get("participants") or {}).get("data")) or []:
			if str(n.get("id") or "") == str(ma_khach) and (n.get("name") or n.get("username")):
				return {"name": n.get("name") or "", "username": n.get("username") or ""}
	return {}
