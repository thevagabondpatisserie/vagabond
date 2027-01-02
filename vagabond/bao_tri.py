# -*- coding: utf-8 -*-
"""Thiết bị và bảo trì: sổ tủ đông, tủ mát, máy lạnh của Kho (v838, anh Việt chọn hướng B 16/12/2026).

Vì sao có tệp này
-----------------
Kho nhận thêm việc vệ sinh định kỳ và gọi thợ sửa tủ đông, tủ mát, máy lạnh. Tủ đông vừa
phải thay block cả chục triệu vì quá bẩn: không ai nhớ lần vệ sinh trước là bao giờ. Đề xuất
và so sánh ba hướng ở docs/nghiep-vu/bao-tri-thiet-bi-de-xuat-16-12-2026.md (PR #804, Codex
rà đạt); anh Việt chọn hướng B: sổ thiết bị gọn của riêng app, không dùng Asset Maintenance.

Hai doctype nhỏ:
- `Vagabond Thiet Bi`: mỗi máy một dòng (tên, loại, điểm, bộ phận dùng, chỗ đặt, chu kỳ
  vệ sinh, thợ quen, tài sản kế toán nếu có).
- `Vagabond Bao Tri`: nhật ký, mỗi lần Vệ sinh, Báo hỏng, Đã sửa một dòng.

MỘT nguồn sự thật: hạn vệ sinh và trạng thái máy luôn TÍNH từ nhật ký (trang_thai_may), không
cất ở dòng máy. Lần vệ sinh trước khi có sổ (Kho khai lúc thêm máy) là mốc dự phòng.

Chi phí sửa chỉ là con số Kho ghi để xem chi phí năm của từng máy; tiền trả thợ vẫn đi Đề nghị
chi như cũ (liên kết, không ghi sổ mới). Tệp này KHÔNG tạo bút toán nào.

Nhắc: viec_tu_dong (việc "bao_tri_thiet_bi", tắt sẵn), Việc cần làm (loại bao_tri), tin Zalo
(5 mã: tin sáng Kho, máy hỏng/quá hạn cho Kho, Cửa hàng, Bếp, quá lâu lên Ban giám đốc).

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import json
import re

from vagabond import so_xe

# ------------------------------------------------------------ phần thuần

DT_MAY = "Vagabond Thiet Bi"
DT_HD = "Vagabond Huong Dan May"
DT_GHI = "Vagabond Bao Tri"

# "Máy lạnh" là dàn lạnh trong phòng. Dàn nóng ngoài trời khai thành một máy riêng, tem QR riêng,
# chu kỳ riêng (anh Việt chọn tách dàn nóng 16/12/2026): mỗi máy vẫn một chu kỳ, không thêm cột.
# v889 (anh Việt 17/12/2026: "có lò nướng, có tủ lạnh, nhiều nhóm khác nhau, dụng cụ làm bánh"):
# loại máy xếp theo NHÓM để lọc. Loại ngoài danh sách thì Kho gõ tên loại mới và chọn nhóm; loại
# đã gõ hiện lại trong hộp chọn lần sau (cai_dat đọc từ sổ), không cần màn cài đặt riêng.
NHOM_MAY = (
	("Tủ lạnh, tủ đông", ("Tủ đông", "Tủ mát", "Tủ trưng bày bánh", "Tủ ủ bột", "Kho lạnh")),
	("Máy lạnh", ("Máy lạnh", "Dàn nóng")),
	("Lò nướng", ("Lò đối lưu", "Lò tầng", "Lò vi sóng")),
	("Máy bếp", ("Máy trộn bột", "Máy cán bột", "Máy đánh kem", "Bếp từ, bếp gas", "Máy rửa chén")),
	("Pha chế", ("Máy pha cà phê", "Máy xay cà phê", "Máy làm đá", "Máy xay sinh tố")),
	("Dụng cụ làm bánh", ("Cân điện tử", "Nhiệt kế", "Máy đánh trứng cầm tay")),
	# v889 bàn giao tài sản (anh Việt 17/12/2026: camera giao nhân viên Marketing): máy giao tận tay
	# một người. Không nhắc vệ sinh (chu kỳ 0), tem nhỏ.
	("Thiết bị văn phòng", ("Máy ảnh", "Ống kính", "Máy quay", "Micro", "Máy tính xách tay", "Điện thoại", "Máy tính bảng")),
	# v1344 (nhóm mới, anh Việt chọn 01/01/2027): xe của tiệm giao nhân viên giữ. Không nhắc vệ sinh; hạn là nhớt, kiểm tra, giấy tờ (so_xe.py).
	(so_xe.NHOM_XE, so_xe.LOAI_XE),
	("Khác", ("Khác",)),
)
NHOM_TEN = tuple(n for n, _ in NHOM_MAY)
LOAI_MAY = tuple(l for _, ls in NHOM_MAY for l in ls)
NHOM_KHAC = "Khác"
# Nhóm có hàng trong máy: báo hỏng thì hỏi trong tủ còn hàng không (cứu hàng).
NHOM_CO_HANG = ("Tủ lạnh, tủ đông",)
# Chu kỳ mặc định khi thêm máy (số em khuyên, anh Việt chốt tách dàn nóng 90 ngày 16/12/2026).
# Kho sửa được từng máy. 0 là "không nhắc lịch" (máy chỉ ghi báo hỏng, sửa). Loại không có số
# riêng thì lấy số của nhóm.
CHU_KY_MAC_DINH = {"Tủ đông": 30, "Tủ mát": 30, "Máy lạnh": 60, "Dàn nóng": 90, "Khác": 90, "Máy pha cà phê": 30,
	"Máy làm đá": 30, "Cân điện tử": 90, "Nhiệt kế": 90}
CHU_KY_NHOM = {"Tủ lạnh, tủ đông": 30, "Máy lạnh": 60, "Lò nướng": 30, "Máy bếp": 30, "Pha chế": 30,
	"Dụng cụ làm bánh": 90, "Thiết bị văn phòng": 0, so_xe.NHOM_XE: 0, "Khác": 90}
CHU_KY_TOI_DA = 365
TOI_DA_LOAI = 40
TOI_DA_TEM = 80

# Các bước vệ sinh theo loại máy, không có thì theo nhóm (anh Việt chọn ý 7, 17/12/2026). Chữ để
# đọc, không bắt tích từng bước; vẫn bắt ảnh trước và sau.
BUOC_NHOM = {
	"Tủ lạnh, tủ đông": ("Chuyển hàng sang tủ khác, ngắt điện.", "Xả đá, lau khô lòng tủ.", "Vệ sinh dàn lạnh, quạt.",
		"Lau gioăng cửa, kiểm gioăng rách, hở.", "Quét bụi dàn ngưng phía sau hoặc dưới tủ.", "Cắm điện, chờ đủ lạnh rồi xếp hàng lại."),
	"Máy lạnh": ("Tắt máy, ngắt aptomat.", "Tháo lưới lọc, rửa nước, phơi khô.", "Xịt rửa dàn lạnh (gọi thợ nếu cần bơm rửa).",
		"Lau mặt nạ, kiểm ống nước xả không nghẹt.", "Lắp lại, chạy thử 10 phút."),
	"Lò nướng": ("Tắt lò, chờ nguội dưới 40 độ, ngắt điện.", "Tháo khay, giá, ngâm nước ấm có xà phòng.",
		"Lau lòng lò, cửa kính bằng khăn và dung dịch tẩy dầu, không xịt vào quạt.", "Lau gioăng cửa, kiểm gioăng rách, hở.",
		"Lắp lại, chạy không tải 10 phút cho bay mùi."),
	"Máy bếp": ("Ngắt điện.", "Tháo cối, que đánh, phần tiếp xúc bột, rửa sạch, lau khô.", "Lau thân máy, chỗ bám bột.",
		"Kiểm dây điện, tiếng kêu lạ.", "Lắp lại, chạy thử không tải."),
	"Pha chế": ("Tắt máy theo hướng dẫn của máy.", "Vệ sinh phần tiếp xúc đồ uống (họng pha, vòi, cối).",
		"Xả cặn, thay lọc nước nếu tới hạn.", "Lau thân máy, khay hứng.", "Chạy thử một lần, đổ bỏ."),
	"Dụng cụ làm bánh": ("Lau sạch, khô.", "Kiểm cân bằng quả cân mẫu hoặc vật đã biết khối lượng.",
		"Nhiệt kế: kiểm trong nước đá (0 độ) và nước sôi (100 độ).", "Hỏng, lệch thì Báo hỏng."),
	"Thiết bị văn phòng": ("Tắt máy, tháo pin.", "Lau thân máy, ống kính bằng khăn mềm, không xịt nước.",
		"Kiểm pin, sạc, thẻ nhớ, phụ kiện còn đủ.", "Chép dữ liệu về kho lưu trữ của công ty.", "Hỏng, thiếu thì Báo hỏng."),
	so_xe.NHOM_XE: ("Thử phanh trước, phanh sau.", "Bấm đèn, xi nhan, còi.", "Nhìn lốp: đủ hơi, không mòn hết gai.",
		"Rửa xe, lau khô ổ khoá, phanh.", "Thấy chảy dầu, kêu lạ, phanh yếu thì Báo hỏng, không chạy tiếp."),
	"Khác": ("Ngắt điện nếu là máy điện.", "Lau sạch bề mặt, chỗ bám bẩn.", "Kiểm dây điện, ổ cắm, tiếng kêu lạ.",
		"Hỏng, cần thay thì Báo hỏng."),
}
BUOC_LOAI = {
	"Dàn nóng": ("Ngắt aptomat.", "Quét bụi, lá cây quanh dàn.", "Xịt rửa lá tản nhiệt từ trong ra ngoài, không xịt vào bo mạch.",
		"Kiểm quạt, chân đế chắc chắn.", "Bật lại, nghe tiếng chạy."),
	"Máy làm đá": ("Ngắt điện, bỏ đá cũ.", "Rửa khay, khoang chứa đá bằng dung dịch vệ sinh của máy.", "Thay lọc nước nếu tới hạn.",
		"Lau khô, chạy lại, bỏ mẻ đá đầu."),
}

# v889: bộ phận dùng máy là Department của Nhân sự (bo_phan_chung). Máy khai trước v889 giữ giá trị
# cũ trong ô bo_phan_cu tới khi Kho chọn lại; tin vẫn đi theo giá trị cũ (Codex #846).
BO_PHAN_CU = ("Cửa hàng", "Bếp", "Kho")
CU_SANG_NHOM = {"Cửa hàng": "Bán hàng", "Bếp": "Bếp", "Kho": "Kho"}
NHOM_SANG_MA_TIN = {"Bán hàng": "bh_bao_tri", "Bếp": "bep_bao_tri", "Kho": "kho_bao_tri"}
# Hay hỏng: hỏng từ 3 lần trong 90 ngày (anh Việt chọn ý 3, 17/12/2026).
HAY_HONG_LAN = 3
HAY_HONG_NGAY = 90
CON_HANG = "Còn hàng, cần chuyển"
KHONG_CON_HANG = "Không còn hàng"
GHI_VS = "Vệ sinh"
GHI_HONG = "Báo hỏng"
GHI_SUA = "Đã sửa"
LOAI_GHI = (GHI_VS, GHI_HONG, GHI_SUA, so_xe.GHI_DUONG, so_xe.GHI_KM)

LOI_HONG = ("Không lạnh", "Đóng tuyết dày", "Chảy nước", "Kêu to", "Không lên điện", "Khác")
LOI_HONG_XE = ("Phanh yếu", "Xì lốp, thủng lốp", "Khó nổ máy", "Chảy dầu", "Kêu lạ", "Đèn, còi hỏng", "Khác")

TT_HONG = "Đang hỏng"
TT_QUA_HAN = "Quá hạn"
TT_SAP = "Sắp tới hạn"
TT_DUNG = "Đúng hạn"
TT_KHONG_NHAC = "Không nhắc lịch"
TT_NGUNG = "Ngưng dùng"
# v1294: dòng máy tự sinh lúc hàng về (thiet_bi_mua), còn thiếu ảnh tem, điểm đặt hoặc bộ phận dùng.
TT_CHO_TEM = "Chờ chụp tem"
TRANG_THAI = (TT_HONG, TT_CHO_TEM, TT_QUA_HAN, TT_SAP, TT_DUNG, TT_KHONG_NHAC, TT_NGUNG)
# Màu chip từng dòng (luật màn 2b điều 3): đỏ cần xử, vàng chờ, xanh xong, xám ngưng.
MAU_TT = {TT_HONG: "r", TT_CHO_TEM: "w", TT_QUA_HAN: "r", TT_SAP: "w", TT_DUNG: "g", TT_KHONG_NHAC: "n", TT_NGUNG: "n"}
# Trạng thái "cần làm": hiện ở Việc cần làm và chip Cần làm của màn.
CAN_LAM = (TT_HONG, TT_CHO_TEM, TT_QUA_HAN, TT_SAP)
SAP_TOI_NGAY = 7

TOI_DA_TEN = 80
TOI_DA_CHU = 500

# Mã tin Zalo (kenh_zalo.TIN). Bậc 1 tới nhóm bộ phận dùng máy, bậc 2 tới Ban giám đốc.
TIN_SANG = "kho_bao_tri_sang"
TIN_BGD = "bgd_bao_tri_qua_han"


def _gon(s, dai=None):
	t = " ".join(str(s or "").split())
	return t[:dai] if dai else t


def ngay(v):
	"""Chuỗi, date hoặc datetime ra date; rỗng hay hỏng thì None. THUẦN."""
	if v is None or v == "":
		return None
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", str(v).strip())
	if not m:
		return None
	try:
		return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
	except ValueError:
		return None


def doc_chu_ky(v):
	"""Số ngày chu kỳ người gõ. Trả (số, lỗi). 0 là "không nhắc lịch", giá trị người dùng
	đã chọn, không bị thay bằng mặc định (luật 14). Ô trống thì (None, "") để nơi gọi
	lấy mặc định theo loại máy. THUẦN."""
	if v is None:
		return None, ""
	t = str(v).strip().lower().replace("ngày", "").strip()
	if t == "":
		return None, ""
	if not t.isdigit():
		return None, "Chu kỳ vệ sinh ghi số ngày, ví dụ 30."
	n = int(t)
	if n > CHU_KY_TOI_DA:
		return None, "Chu kỳ vệ sinh tối đa %d ngày." % CHU_KY_TOI_DA
	return n, ""


def doc_gia_tri(v):
	"""Giá trị tài sản người gõ: số nguyên đồng hoặc None khi trống; trả (số, lỗi). THUẦN."""
	try:
		n = doc_tien(v)
	except ValueError:
		return None, "Giá trị ghi số tiền, ví dụ 38.000.000."
	if n is not None and n > 10 ** 11:
		return None, "Giá trị quá lớn, kiểm lại số."
	return n, ""


def doc_tien(v):
	"""Tiền sửa người gõ ("1.200.000", "1200000 đ") ra số nguyên đồng, hoặc None khi ô
	trống. Có chữ lạ thì ValueError. THUẦN."""
	if v is None:
		return None
	if isinstance(v, (int, float)):
		if v < 0:
			raise ValueError("Chi phí sửa không âm.")
		return int(round(v))
	t = str(v).strip().lower()
	if not t:
		return None
	t = re.sub(r"(vnđ|vnd|đ|₫)$", "", t).strip().replace(".", "").replace(",", "").replace(" ", "")
	if not t.isdigit():
		raise ValueError("Chi phí sửa chỉ gồm chữ số, ví dụ 1.200.000.")
	return int(t)


def anh_hop_le(u):
	"""Ảnh là tệp công khai đã tải lên chính site (/files/...). Không nhận đường ngoài,
	tệp riêng, đường có ký tự lạ. THUẦN."""
	u = str(u or "").strip()
	if not u:
		return True
	return bool(re.match(r"^/files/[A-Za-z0-9._\-() ]{1,180}$", u)) and ".." not in u and not u.lower().endswith(".svg")


def nhom_cua(loai, nhom_khai=None):
	"""Nhóm của một loại máy: loại có trong danh sách thì nhóm cố định; loại Kho gõ thêm thì nhóm
	Kho đã chọn (hợp lệ), không thì Khác. THUẦN."""
	for n, ls in NHOM_MAY:
		if loai in ls:
			return n
	return nhom_khai if nhom_khai in NHOM_TEN else NHOM_KHAC


def chu_ky_mac_dinh(loai, nhom):
	"""Chu kỳ mặc định: số riêng của loại, không có thì số của nhóm. THUẦN."""
	if loai in CHU_KY_MAC_DINH:
		return CHU_KY_MAC_DINH[loai]
	return CHU_KY_NHOM.get(nhom, 90)


def buoc_ve_sinh(loai, nhom):
	"""Các bước vệ sinh cho một máy. THUẦN."""
	return list(BUOC_LOAI.get(loai) or BUOC_NHOM.get(nhom) or ())


def nhom_tin_may(nhom_bo_phan, bo_phan_cu):
	"""Nhóm Zalo nhận tin của một máy. nhom_bo_phan: nhóm của Department máy đang gắn (None khi
	máy chưa chọn bộ phận Nhân sự). Chưa có thì đi theo giá trị cũ Cửa hàng/Bếp/Kho; không có gì
	thì Kho (Kho luôn nhận tin máy). THUẦN."""
	if nhom_bo_phan in NHOM_SANG_MA_TIN:
		return nhom_bo_phan
	return CU_SANG_NHOM.get(bo_phan_cu or "", "Kho")


def bo_phan_nang(cu, ds):
	"""Bản vá v889: máy khai trước 17/12 có bo_phan_dung là chữ cũ (Cửa hàng/Bếp/Kho). Tìm đúng MỘT
	Department có tên ngắn trùng chữ cũ (không dấu, không hoa thường) thì trả mã; không có hoặc hơn
	một thì None (để trống, Kho chọn lại; tin vẫn đi theo bo_phan_cu). ds: [{ma, ten}]. THUẦN."""
	from vagabond.bo_phan_chung import _khong_dau
	if cu not in BO_PHAN_CU:
		return None
	trung = [x["ma"] for x in (ds or []) if _khong_dau(x.get("ten")) == _khong_dau(cu)]
	return trung[0] if len(trung) == 1 else None


def ma_tin_nhom(nhom):
	"""Mã tin Zalo bậc 1 theo nhóm nhận tin. THUẦN."""
	return NHOM_SANG_MA_TIN.get(nhom) or NHOM_SANG_MA_TIN["Kho"]


def chuan_may(d, diem_co, bo_phan_co=None):
	"""Đọc phiếu khai máy màn gửi lên. diem_co: {mã điểm: tên}; bo_phan_co: {mã Department: dòng}
	do đường lưu đọc qua bo_phan_chung (Codex P1 #846: phép này THUẦN, không tự đọc Frappe).
	Trả (máy sạch, lỗi)."""
	d = d or {}
	loi = []
	ten = _gon(d.get("ten_may"), TOI_DA_TEN)
	if len(ten) < 3:
		loi.append("Gõ tên máy, ví dụ Tủ đông đứng 2 cánh.")
	loai = _gon(d.get("loai"), TOI_DA_LOAI + 1)
	nhom_khai = _gon(d.get("nhom"))
	if not loai:
		loi.append("Chọn loại máy.")
	elif len(loai) > TOI_DA_LOAI:
		loi.append("Tên loại máy tối đa %d chữ." % TOI_DA_LOAI)
	elif loai not in LOAI_MAY and nhom_khai not in NHOM_TEN:
		loi.append("Loại máy mới: chọn nhóm của loại này.")
	nhom = nhom_cua(loai, nhom_khai)
	diem = _gon(d.get("diem"))
	if diem not in (diem_co or {}):
		loi.append("Chọn điểm đặt máy.")
	bp = _gon(d.get("bo_phan_dung"))
	if bp not in (bo_phan_co or {}):
		loi.append("Chọn bộ phận dùng máy trong danh sách bộ phận của Nhân sự.")
	ck, l = doc_chu_ky(d.get("chu_ky_ngay"))
	if l:
		loi.append(l)
	elif ck is None:
		ck = chu_ky_mac_dinh(loai, nhom)
	truoc = d.get("lan_ve_sinh_truoc")
	ln = ngay(truoc)
	if truoc not in (None, "") and ln is None:
		loi.append("Ngày vệ sinh lần trước không đọc được.")
	anh = _gon(d.get("anh"), 300)
	if not anh_hop_le(anh):
		loi.append("Ảnh máy phải chụp và tải trong app.")
	anh_tem = _gon(d.get("anh_tem"), 300)
	if not anh_hop_le(anh_tem):
		loi.append("Ảnh tem phải chụp và tải trong app.")
	gt, l = doc_gia_tri(d.get("gia_tri"))
	if l:
		loi.append(l)
	bh_v = d.get("bao_hanh_toi")
	bh = ngay(bh_v)
	if bh_v not in (None, "") and bh is None:
		loi.append("Ngày bảo hành tới không đọc được.")
	sach = {
		"ten_may": ten, "loai": loai, "nhom": nhom, "diem": diem, "ten_diem": (diem_co or {}).get(diem, ""),
		"bo_phan_dung": bp, "anh_tem": anh_tem, "bao_hanh_toi": bh.isoformat() if bh else None, "gia_tri": gt or 0,
		"hang": _gon(d.get("hang"), TOI_DA_TEM), "model": _gon(d.get("model"), TOI_DA_TEM),
		"cong_suat": _gon(d.get("cong_suat"), TOI_DA_TEM), "so_seri": _gon(d.get("so_seri"), TOI_DA_TEM), "cho_dat": _gon(d.get("cho_dat"), 140), "chu_ky_ngay": ck,
		"lan_ve_sinh_truoc": ln.isoformat() if ln else None, "tho": _gon(d.get("tho"), 140) or None,
		"tai_san": _gon(d.get("tai_san"), 140) or None, "anh": anh,
		"ngung": 1 if d.get("ngung") in (1, "1", True, "true") else 0,
		"ghi_chu": str(d.get("ghi_chu") or "").strip()[:TOI_DA_CHU],
	}
	xe, l = chuan_o_xe(d if nhom == so_xe.NHOM_XE else {})
	sach.update(xe)
	return sach, loi + l


def chuan_o_xe(d):
	"""Các ô chỉ có ở nhóm Xe giao hàng; máy khác thì để trống hết. Trả (sạch, lỗi). THUẦN."""
	sach, loi = {"bien_so": " ".join(str(d.get("bien_so") or "").upper().split())[:20]}, []
	for k, ten, tran, le in (("dung_tich_binh", "Dung tích bình xăng", 100, True), ("km_nhot", "Thay nhớt mỗi bao nhiêu km", 20000, False)):
		try:
			sach[k] = so_xe.doc_so(d.get(k) or None, tran, le) or 0
		except ValueError as e:
			sach[k] = 0
			loi.append("%s: %s." % (ten, e))
	try:
		n = so_xe.doc_km(d.get("km_dau"))
		sach["km_dau"] = "" if n is None else str(n)
	except ValueError as e:
		sach["km_dau"] = ""
		loi.append("Số km hiện tại: %s." % e)
	for k, ten in (("han_bao_hiem", "Hạn bảo hiểm"), ("han_kiem_dinh", "Hạn kiểm định")):
		n = ngay(d.get(k))
		if d.get(k) and n is None:
			loi.append("%s không đọc được." % ten)
		sach[k] = n.isoformat() if n else None
	for k in so_xe.ANH_GIAY:
		sach[k] = str(d.get(k) or "").strip()[:300]
		if sach[k] and not sach[k].startswith("/private/files/"):
			loi.append("Ảnh giấy tờ xe phải chụp trong app.")
	sach["chu_xe"] = str(d.get("chu_xe") or "").strip()[:140]
	sach["noi_giu_ca_vet"] = str(d.get("noi_giu_ca_vet") or "").strip()[:140]
	return sach, loi


def chuan_ghi(loai, d, hom_nay):
	"""Đọc một lần ghi nhật ký. Trả (dòng sạch, lỗi). THUẦN.

	Vệ sinh: bắt buộc ảnh trước và ảnh sau (luật ảnh của Công việc của ca); ngày làm không
	ở tương lai, không quá 30 ngày trước (ghi bù). Báo hỏng: chọn ít nhất một lỗi hoặc ghi
	rõ. Đã sửa: tiền là số không âm hoặc để trống."""
	d = d or {}
	loi = []
	if loai not in LOAI_GHI:
		return None, ["Không có loại ghi %s." % (loai or "")]
	hn = ngay(hom_nay)
	nl = ngay(d.get("ngay")) if d.get("ngay") not in (None, "") else hn
	if nl is None:
		loi.append("Ngày làm không đọc được.")
	elif hn and (nl > hn or (hn - nl).days > 30):
		loi.append("Ngày làm phải từ 30 ngày trước tới hôm nay.")
	sach = {"loai_ghi": loai, "ngay": nl.isoformat() if nl else None,
		"ghi_chu": str(d.get("ghi_chu") or "").strip()[:TOI_DA_CHU]}
	if loai == GHI_VS:
		for k, ten in (("anh_truoc", "ảnh trước"), ("anh_sau", "ảnh sau")):
			v = _gon(d.get(k), 300)
			if not v:
				loi.append("Chụp %s khi vệ sinh." % ten)
			elif not anh_hop_le(v):
				loi.append("Ảnh %s phải chụp trong app." % ten.replace("ảnh ", ""))
			sach[k] = v
	if loai == GHI_HONG:
		ds = [x for x in LOI_HONG + LOI_HONG_XE[:-1] if x in (d.get("loi") or [])]
		if not ds and not sach["ghi_chu"]:
			loi.append("Chọn máy bị gì, hoặc ghi rõ ở ô Ghi thêm.")
		sach["loi"] = ", ".join(ds)
		sach["can_chuyen_hang"] = 1 if d.get("con_hang") == CON_HANG else 0
	if loai in (so_xe.GHI_DUONG, so_xe.GHI_KM):
		try:
			sach["so_km"] = so_xe.doc_km(d.get("so_km"))
		except ValueError as e:
			sach["so_km"] = None
			loi.append("Số km: %s." % e)
		if loai == so_xe.GHI_KM and sach["so_km"] is None and not loi:
			loi.append("Chụp đồng hồ hoặc gõ số km.")
		if loai == so_xe.GHI_DUONG:
			hm = so_xe.ds_hang_muc(d.get("hang_muc"))
			if not hm:
				loi.append("Chọn hạng mục đã làm, ví dụ Thay nhớt.")
			sach["hang_muc"] = ", ".join(hm)
	if loai in (GHI_HONG, GHI_SUA, so_xe.GHI_DUONG, so_xe.GHI_KM):
		v = _gon(d.get("anh"), 300)
		if not anh_hop_le(v):
			loi.append("Ảnh phải chụp trong app.")
		sach["anh"] = v
	if loai in (GHI_SUA, so_xe.GHI_DUONG):
		try:
			sach["so_tien"] = doc_tien(d.get("so_tien"))
		except ValueError as e:
			loi.append(str(e))
			sach["so_tien"] = None
		sach["de_nghi_chi"] = _gon(d.get("de_nghi_chi"), 140) or None
		sach["tho"] = _gon(d.get("tho"), 140) or None
	return sach, loi


def dang_hong(hong_luc, sua_luc):
	"""Máy còn hỏng: có lần báo hỏng sau lần Đã sửa gần nhất. THUẦN (chuỗi ISO so được)."""
	if not hong_luc:
		return False
	return not sua_luc or str(hong_luc) > str(sua_luc)


def han_ve_sinh(moc, chu_ky):
	"""Hạn vệ sinh kế tiếp = mốc + chu kỳ. Chu kỳ 0 hoặc thiếu mốc thì None. THUẦN."""
	m = ngay(moc)
	if m is None or not chu_ky:
		return None
	return m + datetime.timedelta(days=int(chu_ky))


def cho_tem(m):
	"""THUẦN: máy mua về chưa đủ hồ sơ. Máy Kho tự khai (không có phiếu nhập) không bao giờ rơi vào đây."""
	return bool(m.get("phieu_nhap") and not (m.get("diem") and m.get("bo_phan_dung") and (m.get("anh_tem") or m.get("so_seri"))))


def trang_thai_may(may, hom_nay):
	"""MỘT nguồn trạng thái của một máy. THUẦN.

	may: {ngung, chu_ky_ngay, vs_cuoi (ngày Vệ sinh cuối trong nhật ký), lan_ve_sinh_truoc,
	ngay_khai, hong_luc, sua_luc}. Mốc tính hạn là lần vệ sinh cuối trong nhật ký; chưa có thì
	lần vệ sinh trước khi có sổ Kho khai; chưa khai thì ngày thêm máy (máy mới coi như sạch).

	Trả {tt, han (date|None), con_ngay (int|None, âm là trễ), moc}."""
	hn = ngay(hom_nay)
	moc = ngay(may.get("vs_cuoi")) or ngay(may.get("lan_ve_sinh_truoc")) or ngay(may.get("ngay_khai"))
	ck = may.get("chu_ky_ngay")
	han = han_ve_sinh(moc, ck)
	con = (han - hn).days if (han and hn) else None
	if may.get("ngung"):
		tt = TT_NGUNG
	elif dang_hong(may.get("hong_luc"), may.get("sua_luc")):
		tt = TT_HONG
	elif may.get("cho_tem"):
		tt = TT_CHO_TEM
	elif han is None:
		tt = TT_KHONG_NHAC
	elif con < 0:
		tt = TT_QUA_HAN
	elif con <= SAP_TOI_NGAY:
		tt = TT_SAP
	else:
		tt = TT_DUNG
	return {"tt": tt, "han": han, "con_ngay": con, "moc": moc}


def trang_thai_xe(t, muc, may):
	"""Xe giao hàng: hạn và trạng thái theo mục gần nhất của so_xe.tinh_han. Xe đang hỏng, ngưng, chờ tem giữ nguyên.
	Sửa thẳng vào t, trả câu hạn; không phải xe thì trả "". THUẦN."""
	if not muc or t["tt"] in (TT_NGUNG, TT_HONG, TT_CHO_TEM):
		return ""
	m = muc[0]
	t.update({"tt": {so_xe.QUA: TT_QUA_HAN, so_xe.SAP: TT_SAP}.get(m["tt"], TT_DUNG), "han": ngay(m["han"]), "con_ngay": m["con_ngay"],
		"moc": ngay(m["goc"])})
	return m["cau"]


def cau_han(t):
	"""Câu ngắn về hạn cho dòng danh sách và tin Zalo. THUẦN."""
	con = t.get("con_ngay")
	if t.get("tt") == TT_NGUNG:
		return "đã ngưng dùng"
	if t.get("tt") == TT_CHO_TEM:
		return "mới về, chờ chụp tem"
	if con is None:
		return "không nhắc lịch vệ sinh"
	if con < 0:
		return "vệ sinh trễ %d ngày" % (-con)
	if con == 0:
		return "hạn vệ sinh hôm nay"
	return "còn %d ngày tới hạn vệ sinh" % con


def bac_nhac(con_ngay, h1, h2):
	"""Máy quá hạn bao lâu thì nhắc bậc nào: 0 chưa, 1 nhóm bộ phận dùng máy, 2 Ban giám đốc.
	h1, h2 là số giờ của Cài đặt tự động hoá (mặc định 24, 72). Trễ tính theo ngày trọn:
	trễ N ngày là N*24 giờ. THUẦN."""
	if con_ngay is None or con_ngay >= 0:
		return 0
	gio = -con_ngay * 24
	if h2 and gio >= int(h2):
		return 2
	if h1 and gio >= int(h1):
		return 1
	return 0


def thoi_gian_dung(su_kien, bay, so_ngay=HAY_HONG_NGAY):
	"""Số lần hỏng và giờ máy đứng trong so_ngay ngày tới bay. THUẦN.

	su_kien: [(loai_ghi, lúc datetime)] chỉ Báo hỏng và Đã sửa, thứ tự bất kỳ. Một lần hỏng bắt đầu
	ở Báo hỏng đầu tiên khi máy đang tốt (báo lại khi đang hỏng không tính thêm lần) và hết ở Đã
	sửa kế tiếp; chưa sửa thì tính tới bay. Lần hỏng bắt đầu trong cửa sổ mới được đếm.
	Trả {lan, gio, gio_gan, hay_hong}."""
	moc = bay - datetime.timedelta(days=so_ngay)
	dot, mo = [], None
	for loai, luc in sorted([x for x in su_kien if x[1]], key=lambda x: x[1]):
		if loai == GHI_HONG and mo is None:
			mo = luc
		elif loai == GHI_SUA and mo is not None:
			dot.append((mo, luc))
			mo = None
	if mo is not None:
		dot.append((mo, bay))
	trong = [(a, b) for a, b in dot if a >= moc]
	gio = lambda a, b: max(0, int(round((b - a).total_seconds() / 3600.0)))
	return {"lan": len(trong), "gio": sum(gio(a, b) for a, b in trong), "gio_gan": gio(*trong[-1]) if trong else 0,
		"hay_hong": 1 if len(trong) >= HAY_HONG_LAN else 0}


def con_bao_hanh(bao_hanh_toi, hom_nay):
	"""Còn bảo hành tới hết ngày bao_hanh_toi. THUẦN."""
	b, h = ngay(bao_hanh_toi), ngay(hom_nay)
	return bool(b and h and b >= h)


def chuan_tem(chu, hom_nay=None):
	"""Câu trả lời của AI đọc tem thành các ô của form. Đầu vào không tin được: chỉ nhận chuỗi
	ngắn, ngày bảo hành dạng YYYY-MM-DD hợp lệ và không quá 15 năm. Không đọc được gì thì {}. THUẦN."""
	from vagabond.doc_so_cong_thuc import lay_json
	v = lay_json(chu) or {}
	ra = {}
	for k, dai in (("ten_may", TOI_DA_TEN), ("hang", TOI_DA_TEM), ("model", TOI_DA_TEM), ("cong_suat", TOI_DA_TEM), ("so_seri", TOI_DA_TEM), ("bien_so", 20)):
		x = v.get(k)
		if isinstance(x, (str, int, float)) and not isinstance(x, bool):
			t = _gon(re.sub(r"[<>{}\[\]`]", "", str(x)), dai)
			if t and t.lower() not in ("null", "none", "không rõ", "khong ro"):
				ra[k] = t
	b = ngay(v.get("bao_hanh_toi")) if isinstance(v.get("bao_hanh_toi"), str) else None
	nam = (ngay(hom_nay) or datetime.date.today()).year
	if b and 2000 <= b.year <= nam + 15:
		ra["bao_hanh_toi"] = b.isoformat()
	return ra


def dong_tin_sang(ds):
	"""Các dòng tin sáng nhóm Kho từ danh sách máy đã tính trạng thái. THUẦN.

	Thứ tự: đang hỏng, quá hạn (trễ nhiều trước), sắp tới hạn (gần trước). Không có số tiền
	(tin bộ phận Kho, kenh_zalo.khong_duoc_tien)."""
	hong = [m for m in ds if m["tt"] == TT_HONG]
	qua = sorted([m for m in ds if m["tt"] == TT_QUA_HAN], key=lambda m: m["con_ngay"])
	sap = sorted([m for m in ds if m["tt"] == TT_SAP], key=lambda m: m["con_ngay"])
	ra = []
	for m in hong:
		ra.append("Đang hỏng: %s, %s" % (m["ten_may"], m.get("ten_diem") or ""))
	for m in ds:
		if m["tt"] == TT_CHO_TEM:
			ra.append("Mới về, chờ chụp tem: %s (%s)" % (m["ten_may"], m["name"]))
	for m in qua + sap:
		ra.append("%s, %s: %s" % (m["ten_may"], m.get("ten_diem") or "", cau_han(m)))
	return ra


def chi_phi_nam(ghi, hom_nay):
	"""Tổng tiền các lần Đã sửa trong năm dương lịch của hom_nay, và số lần. THUẦN."""
	hn = ngay(hom_nay)
	tong, lan = 0, 0
	for g in ghi or []:
		if g.get("loai_ghi") != GHI_SUA:
			continue
		n = ngay(g.get("ngay"))
		if n and hn and n.year == hn.year:
			lan += 1
			tong += int(g.get("so_tien") or 0)
	return tong, lan


def doc_json(s):
	if isinstance(s, dict):
		return s
	try:
		v = json.loads(s or "{}")
	except (TypeError, ValueError):
		return {}
	return v if isinstance(v, dict) else {}


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt, getdate, now_datetime, nowdate  # noqa: E402

VAI_KHO = {"Stock User", "Stock Manager", "Kiểm kê viên", "Nhan hang dieu chuyen"}
VAI_QUAN_LY = {"Sales Manager", "VGB - Quản lý cửa hàng", "Manufacturing Manager"}
VAI_GD = {"System Manager", "AP Giám đốc", "Giám đốc"}
# Khai máy, ghi Vệ sinh, Đã sửa: Kho, quản lý cửa hàng, quản lý bếp, giám đốc.
# Báo hỏng: mọi tài khoản nhân viên (quét tem QR trên máy).
VAI_SUA = VAI_KHO | VAI_QUAN_LY | VAI_GD
MA_VIEC = "bao_tri_thiet_bi"


def _vai():
	return set(frappe.get_roles())


def sua_duoc(vai=None):
	return bool(VAI_SUA & (vai if vai is not None else _vai()))


def _kiem_dang_nhap():
	u = frappe.session.user
	if not u or u == "Guest" or frappe.db.get_value("User", u, "user_type") != "System User":
		frappe.throw("Đăng nhập tài khoản nhân viên để mở Thiết bị và bảo trì.", frappe.PermissionError)


def _kiem_sua():
	_kiem_dang_nhap()
	if not sua_duoc():
		frappe.throw("Chỉ Kho, quản lý cửa hàng, quản lý bếp hoặc giám đốc ghi được việc này.", frappe.PermissionError)


def _diem():
	"""Điểm làm đang hoạt động (cùng danh mục Chấm công): {mã: tên}."""
	from vagabond import cham_cong
	return {d["ma"]: d.get("ten") or d["ma"] for d in cham_cong._cd()["diem"] if d.get("hoat_dong", 1)}


def _ten(user):
	if not user:
		return ""
	return frappe.db.get_value("User", user, "full_name") or user


def _kiem_anh_co(urls):
	"""Ảnh phải là tệp đã tải lên site (bảng File), không chỉ đúng dạng đường dẫn."""
	for u in urls:
		if u and not frappe.db.exists("File", {"file_url": u, "is_private": 0}):
			frappe.throw("Không thấy ảnh vừa chụp trên máy chủ. Chụp lại rồi lưu.")


def _kiem_lien_ket(tho=None, tai_san=None, de_nghi_chi=None):
	"""Mã danh mục người chọn được kiểm lại ở đường ghi (luật 12)."""
	if tho and not frappe.db.exists("Supplier", tho):
		frappe.throw("Không thấy thợ (nhà cung cấp) %s. Chọn lại trong danh sách." % tho)
	if tai_san and not frappe.db.exists("Asset", tai_san):
		frappe.throw("Không thấy tài sản %s. Chọn lại trong danh sách." % tai_san)
	if de_nghi_chi and not frappe.db.exists("Vagabond De Nghi Chi", de_nghi_chi):
		frappe.throw("Không thấy đề nghị chi %s. Chọn lại trong danh sách." % de_nghi_chi)


def _tong_hop_ghi(ten_may=None):
	"""Theo từng máy: ngày Vệ sinh cuối, lúc Báo hỏng cuối, lúc Đã sửa cuối. Một câu SQL cho
	cả sổ (không LIMIT): mỗi máy một dòng."""
	dk, ts = "", ()
	if ten_may is not None:
		dk, ts = " where thiet_bi in %s", (tuple(ten_may),)
	rows = frappe.db.sql("""select thiet_bi,
			max(case when loai_ghi=%%s then ngay end) as vs_cuoi,
			max(case when loai_ghi=%%s then luc end) as hong_luc,
			max(case when loai_ghi=%%s then luc end) as sua_luc
		from `tab%s`%s group by thiet_bi""" % (DT_GHI, dk), (GHI_VS, GHI_HONG, GHI_SUA) + ts, as_dict=True)
	return {r.thiet_bi: r for r in rows}


def _su_kien_hong(ten_may, bay):
	"""Báo hỏng, Đã sửa trong HAY_HONG_NGAY + 30 ngày (lần hỏng mở từ trước cửa sổ vẫn đóng đúng):
	{máy: [(loại, lúc)]}. Một câu SQL cho cả sổ, không LIMIT."""
	tu = bay - datetime.timedelta(days=HAY_HONG_NGAY + 30)
	dk, ts = "", ()
	if ten_may is not None:
		dk, ts = " and thiet_bi in %s", (tuple(ten_may),)
	rows = frappe.db.sql("""select thiet_bi, loai_ghi, luc from `tab%s`
		where loai_ghi in (%%s, %%s) and luc >= %%s%s""" % (DT_GHI, dk), (GHI_HONG, GHI_SUA, tu) + ts, as_dict=True)
	ra = {}
	for r in rows:
		ra.setdefault(r.thiet_bi, []).append((r.loai_ghi, frappe.utils.get_datetime(r.luc)))
	return ra


def _dong_may(m, tong, hom_nay, bp=None, sk=None, bay=None, giu=None, xe=None):
	g = tong.get(m.name) or {}
	giu = (giu or {}).get(m.name) or {}
	bp = bp or {}
	dong_bp = bp.get(m.bo_phan_dung) or {}
	vao = {"ngung": cint(m.ngung), "chu_ky_ngay": cint(m.chu_ky_ngay), "vs_cuoi": g.get("vs_cuoi"),
		"lan_ve_sinh_truoc": m.lan_ve_sinh_truoc, "ngay_khai": m.creation,
		"hong_luc": str(g.get("hong_luc") or ""), "sua_luc": str(g.get("sua_luc") or ""), "cho_tem": cho_tem(m)}
	t = trang_thai_may(vao, hom_nay)
	nhom = m.get("nhom") if m.get("nhom") in NHOM_TEN else nhom_cua(m.loai)
	cau = trang_thai_xe(t, (xe or {}).get(m.name), vao) or cau_han(t)
	dung = thoi_gian_dung((sk or {}).get(m.name) or [], bay or now_datetime())
	return {
		"name": m.name, "ten_may": m.ten_may, "loai": m.loai, "nhom": nhom, "diem": m.diem or "", "ten_diem": m.ten_diem or m.diem or "",
		"ma_hang": m.get("ma_hang") or "", "don_mua": m.get("don_mua") or "",
		"bo_phan_dung": m.bo_phan_dung or "", "bo_phan_cu": m.get("bo_phan_cu") or "",
		"ten_bo_phan": dong_bp.get("ten") or m.get("bo_phan_cu") or "",
		"nhom_tin": nhom_tin_may(dong_bp.get("nhom_tin"), m.get("bo_phan_cu")),
		"hang": m.get("hang") or "", "model": m.get("model") or "", "so_seri": m.get("so_seri") or "",
		"cong_suat": m.get("cong_suat") or "", "bao_hanh_toi": str(m.get("bao_hanh_toi") or ""), "anh_tem": m.get("anh_tem") or "",
		"lan_hong_90": dung["lan"], "gio_dung_90": dung["gio"], "gio_dung_gan": dung["gio_gan"], "hay_hong": dung["hay_hong"],
		"cho_dat": m.cho_dat or "", "chu_ky_ngay": cint(m.chu_ky_ngay),
		"anh": m.anh or "", "ngung": cint(m.ngung), "tt": t["tt"], "mau": MAU_TT[t["tt"]],
		"han": t["han"].isoformat() if t["han"] else "", "con_ngay": t["con_ngay"],
		"moc": t["moc"].isoformat() if t["moc"] else "", "cau_han": cau, "bien_so": m.get("bien_so") or "",
		"hong_luc": str(g.get("hong_luc") or "")[:16],
		# v889 bàn giao tài sản: người đang giữ, người đang chờ nhận (tai_san_ban_giao là nguồn).
		"gia_tri": flt(m.get("gia_tri")), "nguoi_giu": giu.get("ho_ten") or "", "giu_nv": giu.get("nhan_vien") or "",
		"giu_tt": giu.get("trang_thai") or "",
	}


TRUONG_MAY = ["name", "ten_may", "loai", "nhom", "diem", "ten_diem", "bo_phan_dung", "bo_phan_cu", "cho_dat", "chu_ky_ngay", "anh",
	"anh_tem", "hang", "model", "cong_suat", "so_seri", "bao_hanh_toi", "gia_tri", "ngung", "ma_hang", "don_mua", "phieu_nhap", "lan_ve_sinh_truoc", "creation", "tho", "tai_san", "ghi_chu", "bien_so"]


def tinh_ca_so(hom_nay=None, ten_may=None):
	"""Mọi máy (hoặc đúng danh sách máy) kèm trạng thái tính từ nhật ký."""
	hom_nay = hom_nay or nowdate()
	if ten_may is not None and not list(ten_may):
		return []  # danh sách rỗng là "không máy nào", không phải "cả sổ"
	loc = {"name": ["in", list(ten_may)]} if ten_may is not None else {}
	may = frappe.get_all(DT_MAY, filters=loc, fields=TRUONG_MAY, order_by="ten_may asc", limit_page_length=0)
	tong = _tong_hop_ghi(ten_may)
	from vagabond import bo_phan_chung
	bp = {x["ma"]: x for x in bo_phan_chung.ds_bo_phan(ca_ngung=True)}
	bay = now_datetime()
	sk = _su_kien_hong(ten_may, bay)
	from vagabond import tai_san_ban_giao
	giu = tai_san_ban_giao.dang_mo_theo_may(ten_may)
	xe = [m.name for m in may if m.nhom == so_xe.NHOM_XE]
	xe = {k: v["muc"] for k, v in so_xe.han_ca_doi(hom_nay, xe, True).items()} if xe else {}
	return [_dong_may(m, tong, hom_nay, bp, sk, bay, giu, xe) for m in may]


def cong_tac_bat():
	"""Công tắc ở Cài đặt tự động hoá (tắt sẵn). Tắt thì không nhắc Zalo, không có dòng Việc cần làm."""
	try:
		from vagabond import viec_tu_dong as vtd
		c = vtd.cau_hinh().get(MA_VIEC) or {}
		return bool(c.get("bat")), c
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_tri: đọc công tắc")
		return False, {}


# ------------------------------------------------------------ cửa cho màn

@frappe.whitelist()
def cai_dat():
	_kiem_dang_nhap()
	bat, _c = cong_tac_bat()
	from vagabond import bo_phan_chung
	return {"diem": [{"ma": k, "ten": v} for k, v in _diem().items()],
		"nhom": _nhom_co_loai_them(), "loai": list(LOAI_MAY), "nhom_co_hang": list(NHOM_CO_HANG),
		"chu_ky": CHU_KY_MAC_DINH, "chu_ky_nhom": CHU_KY_NHOM,
		"buoc": {k: list(v) for k, v in BUOC_LOAI.items()}, "buoc_nhom": {k: list(v) for k, v in BUOC_NHOM.items()},
		"bo_phan": [dict(x, mo_ta="Nhóm Zalo nhận tin: " + x["nhom_tin"]) for x in bo_phan_chung.ds_bo_phan()],
		"loi_hong": list(LOI_HONG), "loi_hong_xe": list(LOI_HONG_XE), "nhom_xe": so_xe.NHOM_XE, "hang_muc_xe": list(so_xe.HANG_MUC), "km_nhot": so_xe.KM_NHOT, "con_hang": [CON_HANG, KHONG_CON_HANG],
		"trang_thai": list(TRANG_THAI), "sua": 1 if sua_duoc() else 0, "nhac_bat": 1 if bat else 0,
		"sap_toi": SAP_TOI_NGAY, "hom_nay": nowdate(),
		# v889 bàn giao tài sản: ba cỡ tem khổ 62mm (máy in Brother của bếp), cỡ mặc định theo nhóm.
		"co_tem": [dict(c) for c in tai_san_ban_giao_mod().CO_TEM], "tem_theo_nhom": dict(tai_san_ban_giao_mod().TEM_THEO_NHOM)}


def tai_san_ban_giao_mod():
	from vagabond import tai_san_ban_giao
	return tai_san_ban_giao


def _nhom_co_loai_them():
	"""Nhóm máy kèm loại: loại có sẵn, rồi loại Kho đã gõ thêm (đọc từ sổ, mỗi loại một lần)."""
	ra = [{"ten": n, "loai": list(ls)} for n, ls in NHOM_MAY]
	theo = {x["ten"]: x for x in ra}
	for r in frappe.db.sql("select distinct loai, nhom from `tab%s` where ifnull(loai, '')!=''" % DT_MAY, as_dict=True):
		if r.loai in LOAI_MAY:
			continue
		n = theo.get(r.nhom) or theo[NHOM_KHAC]
		if r.loai not in n["loai"]:
			n["loai"].append(r.loai)
	return ra



@frappe.whitelist()
def danh_sach():
	"""Mọi máy kèm trạng thái. Sổ chỉ vài chục máy: trả cả sổ, màn lọc và đếm chip trên cả sổ."""
	_kiem_dang_nhap()
	return {"ds": tinh_ca_so(), "hom_nay": nowdate()}


@frappe.whitelist()
def chi_tiet(name):
	_kiem_dang_nhap()
	from vagabond import thiet_bi_mua
	if not name or not frappe.db.exists(DT_MAY, name):
		frappe.throw("Không thấy máy %s." % (name or ""))
	d = tinh_ca_so(ten_may=[name])[0]
	m = frappe.db.get_value(DT_MAY, name, ["tho", "tai_san", "ghi_chu", "lan_ve_sinh_truoc", "ma_hang", "nha_cung_cap",
		"don_mua", "phieu_nhap", "ngay_mua", "thue_suat", "ngung_theo", "dung_tich_binh", "km_dau", "km_nhot", "han_bao_hiem", "han_kiem_dinh"], as_dict=True)
	from vagabond.huong_dan_may import buoc_ve_sinh_cua
	hd = huong_dan_cua([name])[name]
	ghi = frappe.get_all(DT_GHI, filters={"thiet_bi": name}, fields=["name", "loai_ghi", "ngay", "luc", "ho_ten",
		"anh_truoc", "anh_sau", "anh", "loi", "ghi_chu", "so_tien", "de_nghi_chi", "tho", "can_chuyen_hang"],
		order_by="luc desc", limit_page_length=0)
	xe = so_xe.chi_tiet_xe(name) if d["nhom"] == so_xe.NHOM_XE else None
	if xe is not None and "lich_su" not in xe:
		# Người không giữ xe: chỉ thấy máy hỏng gì để khỏi báo trùng. Tiền, hoá đơn, người làm thì không.
		ghi = [g if g.loai_ghi == GHI_HONG else frappe._dict({k: g.get(k) for k in ("name", "loai_ghi", "ngay", "luc")}) for g in ghi]
	tong, lan = chi_phi_nam(ghi, nowdate())
	d.update({k: str(m.get(k) or "") for k in ("dung_tich_binh", "km_dau", "km_nhot", "han_bao_hiem", "han_kiem_dinh")})
	d.update({"tho": m.tho or "", "ten_tho": frappe.db.get_value("Supplier", m.tho, "supplier_name") if m.tho else "",
		"tai_san": m.tai_san or "", "ghi_chu": m.ghi_chu or "",
		"lan_ve_sinh_truoc": str(m.lan_ve_sinh_truoc or ""), "chi_phi_nam": tong, "lan_sua_nam": lan,
		"nam": getdate(nowdate()).year, "sua": 1 if sua_duoc() else 0, "huong_dan": hd["bai"], "huong_dan_ban": hd["ban"],
		# Các bước ở phiếu Đã vệ sinh và bài vệ sinh của hướng dẫn máy là một.
		"buoc": buoc_ve_sinh_cua(hd["bai"]) or buoc_ve_sinh(d["loai"], d["nhom"]),
		"con_bao_hanh": 1 if con_bao_hanh(d["bao_hanh_toi"], nowdate()) else 0,
		"mua": thiet_bi_mua.nguon_mua(m), "ngung_theo": m.ngung_theo or "",
		"ban_giao": _ban_giao_cua(name), "co_tem": tai_san_ban_giao_mod().co_tem_cua(d["nhom"])["k"],
		"xe": xe,
		"ghi": [dict(g, luc=str(g.luc or "")[:16], ngay=str(g.ngay or ""), so_tien=flt(g.so_tien)) for g in ghi]})
	return d


def huong_dan_cua(ds_may, khoa_dong=False):
	"""{mã máy: {bai, ban}}. Chi tiết máy và màn Nhận tài sản cùng đọc ở đây (người gọi tự kiểm quyền). Máy cùng hãng,
	model và loại dùng chung một bản; chưa ai sửa thì bài soạn sẵn. khoa_dong: đọc có khoá, lấy đúng bản người khác vừa
	ghi chứ không phải ảnh chụp cũ của phiên (luật 1)."""
	from vagabond import huong_dan_may as hd
	if not ds_may:
		return {}
	ds = frappe.get_all(DT_MAY, filters={"name": ["in", list(ds_may)]}, fields=["name", "ten_may", "hang", "model", "loai", "nhom"], limit_page_length=0)
	khoa = {m.name: hd.khoa_cua(m) for m in ds}
	sua = {r.name: r.bai for r in frappe.db.sql("select name, bai from `tab%s` where name in %%s%s" % (DT_HD, " for update" if khoa_dong else ""),
		(sorted({hd.ma_cua(k) for k in khoa.values()}) or [""],), as_dict=True)}
	ra = {}
	for m in ds:
		cu = sua.get(hd.ma_cua(khoa[m.name]))
		bai = hd.doc_bai(cu) if cu else hd.bai_san(m, buoc_ve_sinh(m.loai, nhom_cua(m.loai, m.nhom)), [l for l in LOAI_MAY if l != NHOM_KHAC])
		ra[m.name] = {"bai": bai, "ban": hd.ban_cua(bai, khoa[m.name])}
	return ra


@frappe.whitelist(methods=["POST"])
def luu_huong_dan(name=None, du_lieu=None, ban=None):
	"""Kho sửa hướng dẫn, áp cho mọi máy cùng hãng, model và loại. ban: bản lúc mở màn, khác bản đang có thì không ghi đè."""
	_kiem_sua()
	from vagabond import huong_dan_may as hd
	m = frappe.db.get_value(DT_MAY, name, ["name", "hang", "model", "loai"], as_dict=True) if name else None
	if not m:
		frappe.throw("Không thấy máy %s." % (name or ""))
	# Hai người sửa ở hai máy cùng model cũng phải đi nối nhau (luật 1).
	frappe.db.sql("select name from `tab%s` where name=%%s or (hang=%%s and model=%%s) order by name for update" % DT_MAY, (name, m.hang or "", m.model or ""))
	# Ai đó vừa đổi hãng, model, loại lúc mình chờ khoá thì bài đang cầm là của loại cũ.
	if frappe.db.get_value(DT_MAY, name, ["name", "hang", "model", "loai"], as_dict=True, for_update=True) != m:
		frappe.throw("Máy này vừa được sửa thông tin. Mở lại máy rồi sửa hướng dẫn.")
	if str(ban or "") != huong_dan_cua([name], khoa_dong=True)[name]["ban"]:
		frappe.throw("Có người vừa sửa hướng dẫn hoặc thông tin máy này. Mở lại máy để xem bản mới rồi sửa tiếp.")
	tho = frappe.parse_json(du_lieu)
	loi = hd.loi_bai(tho)
	if loi:
		frappe.throw("Chưa lưu được:<br>" + "<br>".join(frappe.utils.escape_html(x) for x in loi))
	bai = hd.chuan_bai(tho)
	anh = [a for x in bai for b in x["buoc"] for a in (b["anh"], b["anh_ban"]) if a]
	if not all(anh_hop_le(a) for a in anh):
		frappe.throw("Ảnh phải chụp và tải trong app.")
	_kiem_anh_co(anh)
	khoa = hd.khoa_cua(m)
	ma = hd.ma_cua(khoa)
	co = frappe.db.exists(DT_HD, ma)
	doc = frappe.get_doc(DT_HD, ma) if co else frappe.get_doc({"doctype": DT_HD, "name": ma})
	doc.update({"khoa": khoa, "hang": m.hang, "model": m.model, "loai": m.loai, "bai": frappe.as_json(bai)})
	doc.flags.vgb_bao_tri = True
	doc.save(ignore_permissions=True) if co else doc.insert(ignore_permissions=True)
	return chi_tiet(name)


def _ban_giao_cua(name):
	from vagabond import tai_san_ban_giao
	return tai_san_ban_giao.cho_chi_tiet_may(name)


@frappe.whitelist(methods=["POST"])
def luu_may(du_lieu=None, name=None):
	"""Thêm máy hoặc sửa máy. Kho, quản lý, giám đốc."""
	_kiem_sua()
	from vagabond import bo_phan_chung
	p, loi = chuan_may(doc_json(du_lieu), _diem(), bo_phan_chung.ma_hop_le())
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi))
	_kiem_lien_ket(tho=p["tho"], tai_san=p["tai_san"])
	_kiem_anh_co([p["anh"], p["anh_tem"]])
	if p["bien_so"] and not p["ngung"]:
		trung = frappe.db.get_value(DT_MAY, {"bien_so": p["bien_so"], "ngung": 0, "name": ["!=", name or ""]}, "ten_may")
		if trung:
			frappe.throw("Biển số %s đã khai cho %s." % (p["bien_so"], trung))
	if name:
		if not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_MAY, (name,)):
			frappe.throw("Không thấy máy %s." % name)
		doc = frappe.get_doc(DT_MAY, name)
	else:
		doc = frappe.new_doc(DT_MAY)
	for k in so_xe.ANH_GIAY:
		if p[k] and p[k] != doc.get(k):
			so_xe.kiem_anh(p[k])
	doc.update(p)
	if not p["ngung"]:
		doc.ngung_theo = None
	doc.flags.vgb_bao_tri = True
	if doc.is_new():
		doc.insert(ignore_permissions=True)
	else:
		doc.save(ignore_permissions=True)
	return chi_tiet(doc.name)


VIEC_AI_TEM = "doc_tem_may"
TRAN_TEM_THANG = 300
BYTE_TEM_TOI_DA = 4 * 1024 * 1024
HE_THONG_TEM = ("Bạn chép thông tin trên tem nhãn của thiết bị (tủ, lò, máy) thành JSON. Chỉ chép chữ và số thấy trên ảnh, "
	"không đoán. Ô nào không thấy thì để chuỗi rỗng.")
HOI_TEM = ("Ảnh là tem nhãn dán trên một thiết bị của tiệm bánh. Trả về DUY NHẤT một khối JSON, không chữ nào khác:\n"
	'{"ten_may": "<tên thiết bị bằng tiếng Việt ngắn gọn, ví dụ Tủ đông đứng 2 cánh, nếu tem có>", "hang": "<hãng>", '
	'"model": "<model>", "cong_suat": "<công suất kèm đơn vị, ví dụ 350 W, 1.5 HP>", "so_seri": "<số seri, với xe máy là số khung>", "bien_so": "<biển số nếu là ảnh xe>", '
	'"bao_hanh_toi": "<ngày hết bảo hành dạng YYYY-MM-DD nếu tem ghi rõ ngày, không thì rỗng>"}')


def _luot_ai(viec, tran):
	"""Giữ một lượt đọc ảnh trong tháng; quá trần thì False (chặn vòng lặp hỏng đốt tiền)."""
	k = "vgb:%s:%s" % (viec, nowdate()[:7])
	n = frappe.cache().incrby(k, 1)
	frappe.cache().expire(k, 40 * 86400)
	return int(n or 0) <= tran


def ai_doc_anh(ten, he_thong, hoi, viec, tran):
	"""Một chỗ gọi AI rẻ (mo_hinh_ai.MO_HINH_DOC_ANH) đọc một ảnh đã có trên site: tem máy, hoá đơn xăng, đồng hồ km.
	ten: mã File, nơi gọi đã kiểm quyền. Trả chữ thô, nơi gọi tự lọc. KHÔNG ghi gì."""
	from vagabond import doc_so_cong_thuc as dsc
	b = frappe.get_doc("File", ten).get_content(encodings=[])
	if isinstance(b, str):
		b = b.encode("latin-1")
	k = dsc.loai_anh(b or b"")
	if not k or len(b) > BYTE_TEM_TOI_DA:
		frappe.throw("Ảnh phải là JPEG, PNG hoặc WebP dưới 4 MB. Chụp lại.")
	if not _luot_ai(viec, tran):
		frappe.throw("Đã dùng đủ %d lượt đọc ảnh trong tháng. Gõ tay các ô, hoặc báo quản trị hệ thống." % tran)
	try:
		import requests
	except ImportError:
		frappe.throw("Máy chủ thiếu thư viện gọi AI. Gõ tay các ô.")
	from vagabond import mo_hinh_ai, tro_ly_loi
	khoa = dsc._khoa()
	if not khoa:
		frappe.throw("Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý). Gõ tay các ô, hoặc báo quản trị hệ thống.")
	import base64
	noi = [{"type": "image", "source": {"type": "base64", "media_type": k, "data": base64.b64encode(b).decode()}},
		{"type": "text", "text": hoi}]
	r, mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_DOC_ANH,
		lambda m: mo_hinh_ai.than_yeu_cau(m, he_thong, noi, 800, 0), 45, viec=viec)
	if r.status_code >= 400:
		try:
			than = r.json()
		except Exception:
			than = getattr(r, "text", "")[:2000]
		frappe.throw(tro_ly_loi.loi_mo_hinh(r.status_code, than, mo_hinh))
	return mo_hinh_ai.doc_chu(r.json())


@frappe.whitelist(methods=["POST"])
def doc_tem(anh=None):
	"""Đọc tem máy vừa chụp, trả các ô để màn điền vào ô đang trống. KHÔNG ghi gì: chỉ ghi khi người
	bấm Lưu máy (luu_may kiểm lại mọi ô)."""
	_kiem_sua()
	u = _gon(anh, 300)
	if not u or not anh_hop_le(u):
		frappe.throw("Ảnh tem phải chụp và tải trong app.")
	ten = frappe.db.get_value("File", {"file_url": u, "is_private": 0}, "name")
	if not ten:
		frappe.throw("Không thấy ảnh tem vừa chụp trên máy chủ. Chụp lại.")
	return chuan_tem(ai_doc_anh(ten, HE_THONG_TEM, HOI_TEM, VIEC_AI_TEM, TRAN_TEM_THANG), nowdate())


def _ghi_trung(may, loai, nguoi, bay):
	"""Bấm hai lần: cùng người, cùng loại, cùng máy trong 2 phút thì là lần bấm trước."""
	tu = bay - datetime.timedelta(minutes=2)
	return frappe.db.get_value(DT_GHI, {"thiet_bi": may, "loai_ghi": loai, "nguoi": nguoi, "luc": [">=", tu]}, "name")


@frappe.whitelist(methods=["POST"])
def ghi(name, loai=None, du_lieu=None):
	"""Ghi nhật ký: Vệ sinh, Báo hỏng (mọi nhân viên), Đã sửa. Khoá dòng máy trước khi đọc
	trạng thái, hai người bấm cùng lúc không cùng đi qua."""
	_kiem_dang_nhap()
	if loai == so_xe.GHI_KM:
		if not sua_duoc() and (so_xe.nguoi_giu([name]).get(name) or {}).get("user") != frappe.session.user:
			frappe.throw("Chỉ người đang giữ xe hoặc Kho ghi số km.", frappe.PermissionError)
	elif loai != GHI_HONG:
		_kiem_sua()
	if not name or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_MAY, (name,)):
		frappe.throw("Không thấy máy %s." % (name or ""))
	m = frappe.get_doc(DT_MAY, name)
	nguoi, bay = frappe.session.user, now_datetime()
	# Bấm hai lần (mạng chậm): đọc SAU khoá dòng máy, lần sau trả kết quả lần trước, kể cả
	# Đã sửa (lần đầu đã làm máy hết hỏng, không báo lỗi "không có báo hỏng").
	if _ghi_trung(name, loai, nguoi, bay):
		return chi_tiet(name)
	p, loi = chuan_ghi(loai, doc_json(du_lieu), nowdate())
	if loai in (so_xe.GHI_DUONG, so_xe.GHI_KM) and m.nhom != so_xe.NHOM_XE:
		loi = ["Loại ghi này chỉ dành cho nhóm %s." % so_xe.NHOM_XE]
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi))
	if cint(m.ngung):
		frappe.throw("Máy đã ngưng dùng. Mở Sửa máy, bỏ Ngưng dùng rồi ghi.")
	trang = tinh_ca_so(ten_may=[name])[0]
	if loai == GHI_SUA and trang["tt"] != TT_HONG:
		frappe.throw("Máy không có báo hỏng nào đang chờ sửa. Tải lại màn.")
	_kiem_anh_co([p.get("anh_truoc"), p.get("anh_sau"), p.get("anh")])
	_kiem_lien_ket(tho=p.get("tho"), de_nghi_chi=p.get("de_nghi_chi"))
	doc = frappe.new_doc(DT_GHI)
	doc.update(p)
	doc.update({"thiet_bi": name, "ten_may": m.ten_may, "diem": m.diem, "luc": bay, "nguoi": nguoi, "ho_ten": _ten(nguoi)})
	doc.flags.vgb_bao_tri = True
	doc.insert(ignore_permissions=True)
	if loai == GHI_HONG:
		_bao_hong(m, doc)
	return chi_tiet(name)


def _link(name):
	from vagabond import viec_tu_dong as vtd
	return vtd._url("/thiet-bi-va-bao-tri?mo=%s" % name)


def _bao_hong(m, g):
	"""Máy hỏng: tin Zalo ngay cho Kho và nhóm bộ phận dùng máy. Mỗi lần báo một khoá.
	Mỗi nhánh ghi mã tin bằng chữ (ca thu_tin_zalo_604 dò nơi phát)."""
	from vagabond import kenh_zalo
	d = tinh_ca_so(ten_may=[m.name])[0]
	dong = ["%s, %s%s" % (m.ten_may, m.ten_diem or m.diem, (", " + m.cho_dat) if m.cho_dat else ""),
		"Bị gì: %s" % ("; ".join([x for x in (g.loi, g.ghi_chu) if x]) or "chưa ghi"),
		"Người báo: %s" % g.ho_ten]
	if cint(g.get("can_chuyen_hang")):
		dong.append("Trong tủ còn hàng: bộ phận %s chuyển hàng sang tủ khác ngay. Hàng hư lập phiếu xuất huỷ, lý do Tủ hỏng."
			% (d["ten_bo_phan"] or "dùng máy"))
	if con_bao_hanh(d["bao_hanh_toi"], nowdate()):
		dong.append("Còn bảo hành tới %s: gọi hãng trước khi gọi thợ (%s%s)." % (getdate(d["bao_hanh_toi"]).strftime("%d/%m/%Y"),
			" ".join([x for x in (d["hang"], d["model"]) if x]) or "xem tem máy", (", số seri " + d["so_seri"]) if d["so_seri"] else ""))
	dong.append("Kho gọi thợ, sửa xong mở máy bấm Đã sửa.")
	tieu = "Máy hỏng: %s" % m.ten_may
	khoa = "bt_hong:%s" % g.name
	kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m.name), khoa=khoa, nguon=m.name,
		ma_tin="kho_bao_tri")
	ma = ma_tin_nhom(d["nhom_tin"])
	if ma == "bh_bao_tri":
		kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m.name), khoa=khoa + ":bh", nguon=m.name,
			ma_tin="bh_bao_tri")
	elif ma == "bep_bao_tri":
		kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m.name), khoa=khoa + ":bep", nguon=m.name,
			ma_tin="bep_bao_tri")


TT_DNC = {"Nhap": "Nháp", "Cho duyet": "Chờ duyệt", "Cho giam doc": "Chờ giám đốc", "Cho ke toan": "Chờ kế toán",
	"Hoan tat": "Hoàn tất", "Da chi": "Đã chi", "Bi tra lai": "Bị trả lại", "Vao luong": "Cộng vào lương"}


@frappe.whitelist()
def ds_de_nghi_chi(tim=None):
	"""Đề nghị chi để liên kết khi ghi Đã sửa: phiếu chính người đang ghi lập trong 90 ngày,
	chưa huỷ. Không đọc phiếu của người khác."""
	_kiem_sua()
	from frappe.utils import add_days
	loc = {"nguoi_tao": frappe.session.user, "creation": [">=", add_days(nowdate(), -90)], "trang_thai": ["!=", "Da huy"]}
	from vagabond import tim_kiem
	loc = tim_kiem.them_loc(loc, "Vagabond De Nghi Chi", _gon(tim, 60), ["name", "ten_khoan_chi"], 500)
	rows = frappe.get_all("Vagabond De Nghi Chi", filters=loc,
		fields=["name", "ten_khoan_chi", "tong_tien", "trang_thai", "creation"], order_by="creation desc", limit_page_length=0)
	return [{"name": r.name, "ten": r.ten_khoan_chi or r.name, "tien": flt(r.tong_tien), "tt": TT_DNC.get(r.trang_thai, r.trang_thai or ""),
		"ngay": str(r.creation)[:10]} for r in rows]


@frappe.whitelist()
def ds_tho(tim=None):
	"""Thợ quen: nhà cung cấp đang dùng, tìm theo tên.

	Không LIMIT (Codex #804): hộp chọn trên app chỉ lọc danh sách đã nhận, nên phải tải đủ mọi nhà
	cung cấp đang dùng thì gõ tên thợ nằm sau 50 tên đầu mới tìm thấy. Hai cột, vài trăm dòng."""
	_kiem_sua()
	tim = _gon(tim, 60)
	from vagabond import tim_kiem
	# Một phép tìm chung (v583): gõ có dấu, không dấu đều ra.
	loc = tim_kiem.them_loc({"disabled": 0}, "Supplier", tim, ["name", "supplier_name"], 500)
	rows = frappe.get_all("Supplier", filters=loc, fields=["name", "supplier_name"], order_by="supplier_name asc",
		limit_page_length=0)
	return [{"name": r.name, "ten": r.supplier_name or r.name} for r in rows]


# ------------------------------------------------------------ Việc cần làm, nhắc

def viec(vai, ten_may=None):
	"""Dòng Việc cần làm loại bao_tri: máy đang hỏng, quá hạn, sắp tới hạn. Chỉ khi công tắc
	bật. Ai thấy loại này do ma trận viec_can_lam quyết."""
	bat, _c = cong_tac_bat()
	if not bat:
		return []
	from vagabond import viec_tu_dong as vtd
	ra = []
	for m in tinh_ca_so(ten_may=ten_may):
		if m["tt"] not in CAN_LAM:
			continue
		phu = "%s · %s" % (m["ten_diem"] or m["name"], ("báo hỏng " + m["hong_luc"][5:16]) if m["tt"] == TT_HONG else m["cau_han"])
		d = vtd.dong_viec("bao_tri", m["name"], "Bảo trì máy", phu, (m["moc"] if m["tt"] == TT_CHO_TEM else m["han"]) or m["hong_luc"][:10], m["tt"] not in (TT_SAP, TT_CHO_TEM))
		if m["tt"] == TT_SAP:
			d["tt"] = "sap_han"
		elif m["tt"] == TT_HONG:
			d["tt"] = "dang_hong"
		elif m["tt"] == TT_CHO_TEM:
			d["tt"] = "cho_tem"
		d["tieu_de"] = m["ten_may"]
		ra.append(d)
	return ra


def lam_nhac(c, bay, ten_may=None):
	"""Nhịp 15 phút (viec_tu_dong.HANH_DONG). Giờ chạy (06:00): MỘT tin sáng cho nhóm Kho
	liệt kê máy hỏng, quá hạn, sắp tới hạn. Mỗi lượt: máy quá hạn quá h1 giờ nhắc nhóm bộ phận
	dùng máy, quá h2 giờ nhắc Ban giám đốc; mỗi máy mỗi hạn nhắc một lần mỗi bậc.
	ten_may: chỉ xét đúng các máy này (ca bench truyền máy của ca, luật #592)."""
	from vagabond import kenh_zalo, viec_tu_dong as vtd
	ds = tinh_ca_so(getdate(bay), ten_may)
	ngay_s = getdate(bay).isoformat()
	if vtd.den_gio(c.get("gio"), bay):
		dong = dong_tin_sang(ds)
		khoa = "bt_sang:%s" % ngay_s
		if dong and vtd._chua_bao(khoa):
			kenh_zalo.bao_hoac_ghi_loi("viec", "kho", "Vệ sinh, sửa máy hôm nay (%d máy)" % len(dong),
				dong[:15] + (["và %d máy nữa" % (len(dong) - 15)] if len(dong) > 15 else []) +
				["Vệ sinh xong mở máy, chụp ảnh trước, sau, bấm Đã vệ sinh."],
				link=vtd._url("/thiet-bi-va-bao-tri"), khoa=khoa, ma_tin="kho_bao_tri_sang")
			vtd._da_bao(khoa)
	h1, h2 = cint(c.get("han")), cint(c.get("han2"))
	for m in ds:
		# Xe giao hàng nhắc thẳng người giữ xe (so_xe.nhac), không báo nhóm kiểu quá hạn vệ sinh.
		if m["tt"] != TT_QUA_HAN or m["nhom"] == so_xe.NHOM_XE:
			continue
		bac = bac_nhac(m["con_ngay"], h1, h2)
		dong = ["%s, %s: %s (hạn %s)." % (m["ten_may"], m["ten_diem"], m["cau_han"], getdate(m["han"]).strftime("%d/%m")),
			"Nhắc Kho vệ sinh ngay; vệ sinh xong mở máy bấm Đã vệ sinh."]
		if bac >= 2:
			khoa = "bt_bgd:%s:%s" % (m["name"], m["han"])
			if vtd._chua_bao(khoa):
				kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", "Máy quá hạn vệ sinh %d ngày" % (-m["con_ngay"]), dong,
					link=_link(m["name"]), khoa=khoa, nguon=m["name"], ma_tin="bgd_bao_tri_qua_han")
				vtd._da_bao(khoa)
		if bac >= 1:
			khoa = "bt_bp:%s:%s" % (m["name"], m["han"])
			if vtd._chua_bao(khoa):
				ma = ma_tin_nhom(m["nhom_tin"])
				tieu = "Máy quá hạn vệ sinh: %s" % m["ten_may"]
				if ma == "bh_bao_tri":
					kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m["name"]), khoa=khoa,
						nguon=m["name"], ma_tin="bh_bao_tri")
				elif ma == "bep_bao_tri":
					kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m["name"]), khoa=khoa,
						nguon=m["name"], ma_tin="bep_bao_tri")
				else:
					kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m["name"]), khoa=khoa,
						nguon=m["name"], ma_tin="kho_bao_tri")
				vtd._da_bao(khoa)


def tinh_hinh():
	"""Cột Gần nhất ở Cài đặt tự động hoá."""
	ds = tinh_ca_so()
	if not ds:
		return "Chưa khai máy nào ở màn Thiết bị và bảo trì", "x"
	can = [m for m in ds if m["tt"] in (TT_HONG, TT_QUA_HAN)]
	sap = [m for m in ds if m["tt"] == TT_SAP]
	if can:
		return "%d máy hỏng hoặc quá hạn, %d sắp tới hạn" % (len(can), len(sap)), "r"
	return ("%d máy sắp tới hạn" % len(sap)) if sap else ("%d máy, đều đúng hạn" % len(ds)), ("y" if sap else "g")
