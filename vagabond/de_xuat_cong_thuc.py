# -*- coding: utf-8 -*-
"""Phiếu Đề xuất công thức: bếp gửi, Khải lên mã (v656, anh Việt 13/11/2026).

Vì sao có tệp này
-----------------
Khải nhắn 13/11: công thức bánh mới (ví dụ 73 Pinkpom bưởi) đi qua file Excel
"VGB recipe": Lab đưa nháp, Hân hoặc Linh ghi thành phần, Khải hỏi lại Linh cái
nào cấp 1, cấp 2 hay vào thẳng thành phẩm, rồi Khải tự tạo mã BTP và gõ tay công
thức lên ERP. Màn Danh mục công thức chỉ chọn được mã đã có, không có chỗ bếp
xác nhận cấp, không ghi gram theo size, không báo Khải.

Anh Việt duyệt ảnh 13/11 (hướng A, phương án A cả ba ý):
1. Một phiếu nhiều cột size. Bếp chọn cho từng thành phần nó VÀO ĐÂU: ruột bánh
   (cấp 1), khuôn bánh (cấp 2) hay thành phẩm (trang trí); Khải chỉ kiểm.
2. Khải bấm Tạo mã và công thức: máy tạo mã BTP mới, mã cấp 1, cấp 2 từng size,
   công thức nháp từng cấp; Khải xem lại rồi Ghi sổ.
3. Bốn ý thêm (tham khảo SAP, FlexiBake, meez, Apicbase): gõ tên mới thì báo mã
   gần giống; giá vốn dự kiến và % giá bán ngay trên phiếu, cho cả bếp, Lab, Khải,
   anh; nhập một size, máy gợi ý size khác theo diện tích khuôn; sửa công thức
   đang dùng cũng đi qua phiếu, có bảng trước và sau kèm chênh giá vốn.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json
import re
import unicodedata

# ------------------------------------------------------------ phần thuần

DT = "Vagabond De Xuat Cong Thuc"

LOAI_MOI = "Mới"
LOAI_DIEU_CHINH = "Điều chỉnh"

TT_NHAP = "Nháp"
TT_CHO = "Chờ Kế toán"
TT_CHO_CU = "Chờ Khải"  # tên cũ trước v657, chỉ dùng cho bản vá đổi tên
TT_TRA = "Trả lại bếp"
TT_DA_TAO = "Đã tạo nháp"
TT_XONG = "Đã ghi sổ"
TT_HUY = "Đã huỷ"
# Trạng thái người đề xuất còn sửa được phiếu.
TT_SUA_DUOC = (TT_NHAP, TT_TRA)

# Thành phần đi vào đâu. Đúng câu Khải phải hỏi lại bếp: "cấp 1, cấp 2, hay ra
# thẳng Thành phẩm".
CAP1, CAP2, THANH_PHAM = "cap1", "cap2", "thanh_pham"
DICH = (CAP1, CAP2, THANH_PHAM)
TEN_DICH = {
	CAP1: "Ruột bánh (cấp 1)",
	CAP2: "Khuôn bánh (cấp 2)",
	THANH_PHAM: "Thành phẩm, trang trí",
}

# Nhãn chặng trên công thức (ô custom_chang) và trên mã (custom_chang_btp), đúng
# chữ đang có trên site (ton_chang.NHAN_CU, kho_san_xuat.TEN_CHANG).
CHANG_BOM = {"thanh_phan": "BTP thành phần", CAP1: "Ruột bánh (C1)", CAP2: "Bánh khuôn (C2)", "tp": "Thành phẩm"}
CHANG_MA = {"thanh_phan": "BTP thành phần", CAP1: "BTP sơ cấp", CAP2: "BTP sẵn sàng"}

# Chữ đứng một mình không nói lên món nào, bỏ khi so tên.
CHU_BO = {"btp", "banh", "cua", "va", "voi", "size", "cm", "gr", "gram", "kg", "hu", "thung", "hop", "goi"}


def chuan_hoa(s):
	"""Thường hoá, bỏ dấu, đ thành d, bỏ ký tự lạ. THUẦN."""
	s = (s or "").replace("Đ", "d").replace("đ", "d").lower()
	s = unicodedata.normalize("NFD", s)
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return re.sub(r"[^a-z0-9]+", " ", s).strip()


def tach_chu(s):
	"""Các chữ có nghĩa của một tên, đã bỏ dấu. Bỏ chữ chung chung và mã số. THUẦN."""
	ra = []
	for t in chuan_hoa(s).split():
		if len(t) < 2 or t in CHU_BO or t.isdigit():
			continue
		if re.fullmatch(r"[a-z]{3,4}\d{3,}", t):  # mã kiểu BTPB00215 nằm trong tên
			continue
		if t not in ra:
			ra.append(t)
	return ra


def diem_khop(chu_tim, ten):
	"""Số chữ của câu tìm có mặt trong tên. THUẦN."""
	co = set(tach_chu(ten))
	return sum(1 for t in chu_tim if t in co)


def xep_goi_y(ten, ung_vien, toi_da=8):
	"""Xếp mã gần giống theo số chữ trùng, nhiều chữ trùng đứng trước. THUẦN.

	ung_vien: [{"ma", "ten", ...}]. Bỏ mã không trùng chữ nào. Hoà điểm thì tên
	ngắn đứng trước (ít chữ thừa hơn), rồi theo mã cho ổn định."""
	chu = tach_chu(ten)
	if not chu:
		return []
	ra = []
	for u in ung_vien or ():
		d = diem_khop(chu, u.get("ten"))
		if d > 0:
			ra.append(dict(u, diem=d))
	ra.sort(key=_khoa_xep)
	return ra[:toi_da]


def _khoa_xep(x):
	"""Nhiều chữ trùng trước; hoà thì mã mua gần đây trước (uu, v916), tên ngắn, mã."""
	return (-x["diem"], -(x.get("uu") or 0), len(x.get("ten") or ""), x.get("ma") or "")


# Anh Việt 19/12/2026: nguyên liệu hay đứt hàng (chocolate), chỉ gợi ý mã CÒN MUA. Nguyên
# liệu không có hoá đơn hay phiếu nhập mua trong NGAY_MUA_GAN ngày thì không lên chip gợi ý
# (vẫn tìm được ở Tìm mã khác). Bán thành phẩm tự làm, không mua, luôn giữ.
NGAY_MUA_GAN = 180
NHOM_NVL = ("Nguyên vật liệu Thô", "Nguyên vật liệu Sonneto")


def uu_tien_mua(xep, ngay_mua, hom_nay, ngay=NGAY_MUA_GAN):
	"""Lọc và xếp ứng viên theo lần mua gần nhất. THUẦN.

	xep: [{"ma", "ten", "diem", "nvl": True nếu là nguyên liệu mua}], ngay_mua: {mã: date}.
	Bỏ nguyên liệu không mua trong `ngay` ngày; không mã nào còn mua thì giữ cả (Bếp vẫn có
	gợi ý). Cùng điểm thì mã mua gần hơn đứng trước."""
	ra = []
	for u in xep or ():
		d = ngay_mua.get(u["ma"])
		gan = bool(d) and 0 <= (hom_nay - d).days <= ngay
		ra.append(dict(u, uu=d.toordinal() if gan else 0, mua_gan=gan))
	con = [u for u in ra if u["mua_gan"] or not u.get("nvl")]
	ra = con or ra
	ra.sort(key=_khoa_xep)
	return ra


# LUẬT LÕI (anh Việt 19/12/2026, AGENTS.md mục Viết code): công thức chỉ gồm NGUYÊN LIỆU và
# BÁN THÀNH PHẨM. Máy không bao giờ gợi ý công cụ dụng cụ (cây đánh trứng, túi đá gel), tài sản,
# văn phòng phẩm, dịch vụ vào công thức. Bao bì chỉ được ở dòng thành phần của bánh thành phẩm
# (hộp, đế), không bao giờ trong công thức con (nhân, kem, cốt). Một nguồn cho máy chủ
# (ung_vien_ma) và màn (DX_NHOM_NL, DX_NHOM_BAO_BI trong 72-de-xuat-cong-thuc.js); ca
# thu_goi_y_nguyen_lieu_916 chốt hai bên khớp. Nhóm con trên cây được nhận theo lft, rgt.
NHOM_NL_CONG_THUC = (
	"Nguyên vật liệu Thô", "Nguyên vật liệu Sonneto",
	"Bán thành phẩm Bánh", "Bán thành phẩm Nước", "Nhân bán thành phẩm",
)
NHOM_BAO_BI = ("Bao bì",)
# Bán thành phẩm (cùng cây nhóm): mã nhóm này chưa có công thức thì Bếp ghi công thức
# cho nó ngay trên phiếu (21/12, ct_cho_ma).
NHOM_BTP = ("Bán thành phẩm Bánh", "Bán thành phẩm Nước", "Nhân bán thành phẩm")

# Chữ viết tắt của Bếp trên sổ (cả tên viết, đã bỏ dấu) -> các cách gọi đầy đủ để tìm mã.
# Chỉ áp khi CẢ tên viết đúng bằng chữ tắt: "Raspberry gel" vẫn là gel, "Gel" là gel mass.
# Thêm chữ mới vào đây; chữ Bếp đã chọn mã thì máy tự nhớ (bảng Ký hiệu viết tắt, ky_hieu_bep).
VIET_TAT = {
	"whip": ("whipping cream", "kem whipping"),
	"whipping": ("whipping cream", "kem whipping"),
	# Bếp xác nhận 19/12: "Gel" trong mọi công thức là gel mass (gelatin 1 : 5 nước).
	"gel": ("gel mass", "gelatin mass", "gelatine mass"),
	"gel mass": ("gel mass", "gelatin mass", "gelatine mass"),
	"white c": ("white chocolate", "chocolate trắng"),
	"whitec": ("white chocolate", "chocolate trắng"),
	"white choco": ("white chocolate", "chocolate trắng"),
	"wc": ("white chocolate", "chocolate trắng"),
	"dark c": ("dark chocolate", "chocolate đen"),
	"dark choco": ("dark chocolate", "chocolate đen"),
	"milk c": ("milk chocolate", "chocolate sữa"),
	"milk choco": ("milk chocolate", "chocolate sữa"),
	"mas": ("mascarpone",),
	"masc": ("mascarpone",),
	"mascar": ("mascarpone",),
	"cc": ("cream cheese",),
}


def mo_rong(ten):
	"""Các cách gọi để tìm mã cho một tên viết trên sổ. Chữ tắt của Bếp thì đổi sang tên
	đầy đủ; còn lại giữ nguyên. THUẦN."""
	k = chuan_hoa(ten)
	return list(VIET_TAT.get(k) or (ten,))


def so_size(s):
	"""Đường kính (cm) đọc từ chữ size: "16", "16cm", "size 18 cm". Không phải
	bánh tròn đo bằng cm (Slice, khuôn vuông) thì None. THUẦN."""
	m = re.fullmatch(r"\s*(?:size\s*)?(\d{1,2}(?:[.,]\d)?)\s*(?:cm)?\s*", (s or "").lower())
	if not m:
		return None
	d = float(m.group(1).replace(",", "."))
	return d if d > 0 else None


def goi_y_size(gram, size_goc, size_dich):
	"""Gram gợi ý cho size_dich, nhân theo diện tích khuôn tròn so với size_goc.
	Không tính được (size không phải số, gram trống) thì None. THUẦN."""
	a, b = so_size(size_goc), so_size(size_dich)
	try:
		g = float(gram)
	except (TypeError, ValueError):
		return None
	if not a or not b or g <= 0:
		return None
	v = g * (b / a) ** 2
	return round(v) if v >= 10 else round(v, 3)


def goi_y_dong(dong, sizes, size_goc):
	"""Điền gợi ý cho các size còn trống của MỘT dòng, từ gram ở size_goc. Dòng
	trang trí (thành phẩm) không nhân theo diện tích: giữ nguyên số ở size_goc.
	Không ghi đè ô bếp đã nhập. Trả gram mới (dict). THUẦN."""
	gram = dict((dong or {}).get("gram") or {})
	goc = gram.get(size_goc)
	if goc in (None, "") or _so(goc) <= 0:
		return gram
	for s in sizes or ():
		if s == size_goc or _so(gram.get(s)) > 0:
			continue
		if not so_size(s):
			# Slice, khuôn vuông: không gợi ý gì, kể cả dòng trang trí (bếp tự ghi).
			continue
		if (dong or {}).get("dich") == THANH_PHAM:
			gram[s] = _so(goc)
			continue
		v = goi_y_size(goc, size_goc, s)
		if v is not None:
			gram[s] = v
	return gram


def goi_y_cac_size(dong, sizes):
	"""Nút Gợi ý các size còn trống: lấy size tròn ĐẦU TIÊN đã có gram làm gốc
	rồi điền các size còn trống (goi_y_dong). Một nguồn cho màn app. Trả
	{"goc": size gốc hoặc None, "gram": gram mới}. THUẦN."""
	gram = (dong or {}).get("gram") or {}
	goc = next((s for s in sizes or () if so_size(s) and _so(gram.get(s)) > 0), None)
	if not goc:
		return {"goc": None, "gram": dict(gram)}
	return {"goc": goc, "gram": goi_y_dong(dong, sizes, goc)}


def can_cong_thuc(x):
	"""Dòng có công thức con viết trong phiếu: thành phần mới (chưa có mã), hoặc mã
	BTP có sẵn chưa có công thức mà Bếp ghi công thức cho nó (cờ ct_cho_ma, 21/12:
	Khải tạo mã trước, Bếp chưa gắn được công thức vào mã đó). THUẦN."""
	return not x.get("ma") or bool(x.get("ct_cho_ma"))


def dien_size_may(d):
	"""Bếp chỉ ghi gram một size (21/12, anh Việt chọn): các size tròn còn lại máy
	tự tính theo diện tích khuôn từ size tròn ĐẦU TIÊN người đã ghi (goi_y_dong,
	dòng thành phẩm giữ nguyên số). Ô máy điền ghi trong x["gram_may"] và tính lại
	MỖI lần lưu (gốc đổi, Vào đâu đổi thì số theo); người gõ vào ô nào thì ô đó
	thôi là của máy. Không còn gốc thì xoá các ô máy điền. Slice, khuôn vuông
	không tính. Sửa tại chỗ, trả lại d. THUẦN."""
	sizes = list(d.get("sizes") or [])
	for x in d.get("dong") or []:
		if not isinstance(x, dict):
			continue
		gram = x.get("gram") if isinstance(x.get("gram"), dict) else {}
		# Bỏ MỌI ô máy điền, kể cả size vừa bị bỏ: để lại thì thêm lại size đó số cũ
		# bị coi là người ghi (Codex #900 vòng 2).
		for s in x.get("gram_may") or []:
			gram.pop(s, None)
		goc = next((s for s in sizes if so_size(s) and _so(gram.get(s)) > 0), None)
		moi = []
		if goc:
			tinh = goi_y_dong({"dich": x.get("dich"), "gram": gram}, sizes, goc)
			for s in sizes:
				# Chỉ ô TRỐNG (chưa có, None, chuỗi rỗng) là của máy; số 0 người ghi là chọn bỏ
				# dòng khỏi size đó, phải giữ (Codex #900, sổ mẫu lỗi loại 14).
				if s != goc and so_size(s) and o_trong(gram.get(s)) and _so(tinh.get(s)) > 0:
					gram[s] = tinh[s]
					moi.append(s)
		x["gram"] = gram
		if moi:
			x["gram_may"] = moi
		else:
			x.pop("gram_may", None)
	return d


def o_trong(v):
	"""Ô gram người chưa ghi gì: không có, None hoặc chuỗi rỗng. Số 0 KHÔNG trống. THUẦN."""
	return v is None or (isinstance(v, str) and not v.strip())


def _so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def doc_du_lieu(s):
	"""Đọc ô du_lieu (JSON) thành {"sizes": [...], "dong": [...]}. Hỏng thì rỗng. THUẦN."""
	if isinstance(s, dict):
		d = s
	else:
		try:
			d = json.loads(s or "{}")
		except (TypeError, ValueError):
			d = {}
	if not isinstance(d, dict):
		d = {}
	sizes = [str(x).strip() for x in (d.get("sizes") or []) if str(x).strip()]
	dong = [x for x in (d.get("dong") or []) if isinstance(x, dict)]
	ra = {"sizes": sizes, "dong": dong}
	# v927: phiếu điều chỉnh mang "Một mẻ ra được" mới (Bếp cân lại phần dùng được).
	# Chỉ giữ khoá khi phiếu có ghi, để phiếu cũ và phiếu Mới không đổi hình.
	if "me" in d:
		ra["me"] = _so(d.get("me"))
	return ra


BUOC_GUI = "gui"
BUOC_TAO = "tao"


def kiem_phieu(loai, ten_banh, du_lieu, bom_goc=None, buoc=BUOC_TAO):
	"""Các lỗi phải sửa, câu nói việc cần làm. THUẦN.

	v880 (Khải 16/12: Bếp khai, Kế toán duyệt): buoc=BUOC_GUI là lúc Bếp gửi. Bếp chỉ
	cần tên bánh, thành phần và công thức con đủ mã, đủ số; KHÔNG phải chọn cấp, không
	bắt gram từng size (Kế toán xếp lúc lên mã). buoc=BUOC_TAO (mặc định) là lúc Kế
	toán Tạo mã: đủ mọi điều như trước."""
	d = doc_du_lieu(du_lieu)
	loi = []
	gui = buoc == BUOC_GUI
	if loai == LOAI_DIEU_CHINH:
		if not bom_goc:
			loi.append("Phiếu điều chỉnh phải gắn với một công thức đang dùng.")
		if not d["dong"]:
			loi.append("Công thức phải còn ít nhất một dòng.")
		if "me" in d and d["me"] <= 0:
			loi.append("Chưa ghi Một mẻ ra được: cân phần dùng được sau khi làm rồi ghi vào.")
		for i, x in enumerate(d["dong"], 1):
			if not x.get("ma"):
				loi.append("Dòng %d: chọn mã có sẵn. Thành phần mới thì lập phiếu Đề xuất công thức mới." % i)
			if _so((x.get("gram") or {}).get("")) <= 0:
				loi.append("Dòng %d (%s): chưa nhập số lượng." % (i, x.get("ten") or x.get("ma") or ""))
		return loi
	ma_ct_phieu = ma_ct_trong_phieu(d["dong"])
	if not (ten_banh or "").strip():
		loi.append("Chưa ghi tên bánh.")
	if not d["sizes"] and not gui:
		loi.append("Chọn ít nhất một size.")
	if not d["dong"]:
		loi.append("Chưa có thành phần nào.")
	moi = {x.get("id") for x in d["dong"] if can_cong_thuc(x)}
	for i, x in enumerate(d["dong"], 1):
		ten = (x.get("ten") or "").strip() or ("dòng %d" % i)
		if not x.get("ma") and not (x.get("ten") or "").strip():
			loi.append("Dòng %d: chọn mã có sẵn hoặc gõ tên thành phần mới." % i)
		if x.get("dich") not in DICH and not gui:
			loi.append("%s: chọn thành phần này vào ruột (cấp 1), khuôn (cấp 2) hay thành phẩm." % ten)
		elif x.get("xem_cap") and not gui and x.get("dich") == ((x.get("dich_may") or {}).get("dich") or x.get("dich")):
			# v898: máy đoán cấp nhưng chưa chắc; bấm một chip Vào đâu để xác nhận. Người
			# đã đổi sang cấp khác máy đoán là đã chọn, không chặn (kể cả app bản cũ).
			loi.append("%s: máy đoán vào %s nhưng chưa chắc, bấm chọn lại ở ô Vào đâu." % (ten, TEN_DICH.get(x.get("dich"), "")))
		if can_cong_thuc(x):
			con = x.get("con") or {}
			dc0 = [y for y in (con.get("dong") or []) if isinstance(y, dict)]
			# v880: còn dòng chờ chọn hay cần nhập lại số thì báo các dòng đó; mẻ ra máy cộng sau.
			cho_dong = any((y.get("can_chon") and not y.get("ma")) or y.get("xem_so") for y in dc0)
			if not me_da_can(con) and not cho_dong:
				# v929: dòng mã có sẵn chưa có công thức (v923) nói đúng là mã có sẵn.
				loi.append((CAU_ME_RA_MA if x.get("ma") else CAU_ME_RA) % ten)
			dc = [y for y in (con.get("dong") or []) if isinstance(y, dict)]
			if not dc:
				loi.append("%s %s: ghi công thức con (nguyên liệu làm ra nó)." % (ten, _la_gi(x)))
			for y in dc:
				if y.get("can_chon") and not y.get("ma"):
					loi.append("%s: sổ ghi \"%s\", chọn đúng nguyên liệu." % (ten, y.get("viet") or y.get("ten") or ""))
					continue
				if y.get("xem_so"):
					# Codex #839: số trên sổ chưa đọc được hoặc đơn vị không đổi được sang mã.
					loi.append("%s: dòng \"%s\" cần nhập lại số. %s" % (ten, y.get("viet") or y.get("ten") or "", y["xem_so"]))
					continue
				if not y.get("ma") and y.get("dong_id") not in moi:
					loi.append("%s: dòng con phải là mã có sẵn hoặc một thành phần mới trong phiếu." % ten)
				elif nguon_con(y, ma_ct_phieu) == x.get("id"):
					loi.append("%s: công thức con không được dùng lại chính nó." % ten)
				if _so(y.get("sl")) <= 0:
					loi.append("%s: dòng con %s chưa có số lượng." % (ten, y.get("ten") or y.get("ma") or ""))
	loi += trung_ct_cho_ma(d["dong"])
	if not loi and _co_vong(d["dong"]):
		loi.append("Các thành phần mới đang dùng lẫn nhau thành vòng, kiểm lại công thức con.")
	for s in d["sizes"]:
		if not any(_so((x.get("gram") or {}).get(s)) > 0 for x in d["dong"]) and not gui:
			loi.append("Size %s chưa có thành phần nào có gram." % s)
	return loi


def _la_gi(x):
	return "là mã có sẵn chưa có công thức" if x.get("ma") else "là thành phần mới"


def chuan_bi_luu(d):
	"""Trước khi lưu phiếu Mới (v880): dòng con đã có mã thì bỏ dấu chờ chọn. Sửa tại
	chỗ, trả lại d. THUẦN.

	v927 (anh Việt 21/12): KHÔNG còn tự lấy tổng các dòng gram làm mẻ ra. Tổng đó
	nghĩa là món không hao gram nào (rìa cắt, phần bỏ, bay hơi), làm giá vốn thấp giả
	và kho trừ thiếu. Bếp phải cân phần dùng được rồi ghi. Mẻ máy cộng ở bản cũ (dấu
	me_tu) xoá về trống để Bếp cân lại."""
	for x in d.get("dong") or []:
		con = x.get("con")
		if not can_cong_thuc(x) or not isinstance(con, dict):
			continue
		for y in con.get("dong") or []:
			if isinstance(y, dict) and y.get("ma"):
				y.pop("can_chon", None)
				y.pop("chon", None)
		if con.pop("me_tu", None):
			con["me"] = 0
	# 21/12: Bếp chỉ ghi một size, máy tính các size tròn còn lại (sau phần mẻ ra).
	dien_size_may(d)
	return d


CAU_ME_RA = ("%s là thành phần mới: cân phần dùng được sau khi làm (đã trừ rìa cắt, "
	"phần bỏ, bay hơi) rồi ghi vào ô Một mẻ ra được.")
CAU_ME_RA_MA = CAU_ME_RA.replace("là thành phần mới", "là mã có sẵn chưa có công thức", 1)


def me_da_can(con):
	"""Ô Một mẻ ra được của công thức con có số Bếp ghi chưa. Số máy cộng ở bản cũ
	(me_tu) không tính là đã cân (v927). THUẦN."""
	con = con if isinstance(con, dict) else {}
	return _so(con.get("me")) > 0 and not con.get("me_tu")


def me_bang_tong(con):
	"""Mẻ ra bằng đúng tổng nguyên liệu, tức không hao gram nào: đáng nhắc Bếp cân lại.
	Chỉ xét khi mọi dòng con tính bằng gram (đơn vị khác không cộng được). THUẦN."""
	con = con if isinstance(con, dict) else {}
	dc = [y for y in con.get("dong") or () if isinstance(y, dict)]
	if not dc or any((y.get("dvt") or "Gram") != "Gram" for y in dc):
		return False
	me = _so(con.get("me"))
	return me > 0 and abs(me - tong_gram_con(dc)) < 0.5


def me_moi_dc(d, me_cu):
	"""Mẻ ra của bản mới khi duyệt phiếu điều chỉnh: số Bếp ghi trên phiếu, phiếu cũ
	chưa có ô này thì giữ mẻ ra của công thức đang dùng (v927). THUẦN."""
	if isinstance(d, dict) and "me" in d and _so(d.get("me")) > 0:
		return _so(d.get("me"))
	return _so(me_cu)


def tong_gram_con(dong_con):
	"""Tổng số lượng các dòng con tính bằng gram. Từ v927 KHÔNG dùng làm mẻ ra mặc định,
	chỉ để so (mẻ ra bằng tổng tức không hao). THUẦN."""
	t = sum(_so(y.get("sl")) for y in dong_con or () if isinstance(y, dict) and (y.get("dvt") or "Gram") == "Gram")
	return round(t, 3)


def _co_vong(dong):
	try:
		thu_tu_tao(dong)
		return False
	except ValueError:
		return True


def ma_ct_trong_phieu(dong):
	"""{mã: id dòng} của các mã có sẵn được ghi công thức ngay trong phiếu (ct_cho_ma).
	Dòng con khác chọn mã đó (lưu bằng mã, không bằng dong_id) là đang dùng công thức
	của dòng này (Codex #900 vòng 3). THUẦN."""
	return {x["ma"]: x.get("id") for x in dong or () if isinstance(x, dict) and x.get("ma") and can_cong_thuc(x)}


def nguon_con(y, ma_ct):
	"""Id dòng trong phiếu mà dòng con y dùng: dong_id, hoặc mã có sẵn đang được ghi
	công thức trong phiếu. Không có thì None. THUẦN."""
	if not isinstance(y, dict):
		return None
	return y.get("dong_id") or (ma_ct or {}).get(y.get("ma")) or None


def thu_tu_tao(dong):
	"""Thứ tự tạo thành phần mới: thành phần được dùng trong công thức con của
	thành phần khác phải tạo trước (theo dong_id hoặc theo mã ct_cho_ma). Có vòng
	thì ValueError. THUẦN."""
	moi = {x.get("id"): x for x in dong or () if can_cong_thuc(x)}
	ma_ct = ma_ct_trong_phieu(dong)
	ra, dang, xong = [], set(), set()

	def tham(i):
		if i in xong:
			return
		if i in dang:
			raise ValueError("vong")
		dang.add(i)
		for y in ((moi[i].get("con") or {}).get("dong") or []):
			j = nguon_con(y, ma_ct)
			if j and j in moi:
				tham(j)
		dang.discard(i)
		xong.add(i)
		ra.append(i)

	for i in moi:
		tham(i)
	return ra


def ke_hoach(du_lieu):
	"""Dựng kế hoạch máy sẽ tạo cho phiếu Mới. THUẦN.

	Trả {"moi": [id thành phần mới theo thứ tự tạo], "size": {s: {"cap1": [...],
	"cap2": [...], "tp": [...]}}}. Mỗi phần tử danh sách là ("dong", id, gram)
	cho thành phần, hoặc ("cap", "cap1"|"cap2", 1) cho một cái cấp dưới.
	Luật: size có dòng cấp 1 thì có mã cấp 1; có dòng cấp 2 thì có mã cấp 2, mã
	cấp 2 gồm một cái cấp 1 (nếu có). Thành phẩm gồm một cái cấp cao nhất đang
	có, cộng các dòng thành phẩm (trang trí). Không dòng nào vào cấp 1, cấp 2 thì
	thành phẩm gồm thẳng các thành phần, như Very Berry đang làm."""
	d = doc_du_lieu(du_lieu)
	ra = {"moi": thu_tu_tao(d["dong"]), "size": {}}
	for s in d["sizes"]:
		nhom = {CAP1: [], CAP2: [], THANH_PHAM: []}
		for x in d["dong"]:
			g = _so((x.get("gram") or {}).get(s))
			if g > 0 and x.get("dich") in nhom:
				nhom[x["dich"]].append(("dong", x.get("id"), g))
		c1, c2 = list(nhom[CAP1]), list(nhom[CAP2])
		if c2 and c1:
			c2 = [("cap", CAP1, 1)] + c2
		tp = list(nhom[THANH_PHAM])
		if c2:
			tp = [("cap", CAP2, 1)] + tp
		elif c1:
			tp = [("cap", CAP1, 1)] + tp
		ra["size"][s] = {CAP1: c1, CAP2: c2, "tp": tp}
	return ra


def don_gia_dong(x, gia, don_gia_moi):
	"""Đơn giá một đơn vị của một dòng: mã có sẵn lấy từ bảng giá (gia[ma]),
	thành phần mới lấy từ công thức con đã tính (don_gia_moi[id]). Mã có sẵn chưa
	có công thức mà Bếp ghi công thức (ct_cho_ma) tính như thành phần mới. THUẦN."""
	if not can_cong_thuc(x):
		return _so((gia or {}).get(x["ma"]))
	return _so((don_gia_moi or {}).get(x.get("id")))


def gia_von(du_lieu, gia):
	"""Giá vốn dự kiến từng size và các thành phần chưa có giá. THUẦN.

	gia: {mã: đơn giá theo đơn vị của dòng}. Thành phần mới: đơn giá = tổng
	(số lượng dòng con x đơn giá) / mẻ ra. Trả {"size": {s: tiền}, "thieu":
	[tên], "don_gia_moi": {id: đơn giá}}."""
	d = doc_du_lieu(du_lieu)
	by_id = {x.get("id"): x for x in d["dong"]}
	ma_ct = ma_ct_trong_phieu(d["dong"])
	thieu, dg = [], {}
	try:
		thu_tu = thu_tu_tao(d["dong"])
	except ValueError:
		thu_tu = []
	for i in thu_tu:
		x = by_id[i]
		con = x.get("con") or {}
		tong = 0.0
		for y in (con.get("dong") or []):
			if not isinstance(y, dict):
				continue
			if y.get("ma") and y["ma"] not in ma_ct:
				p = _so((gia or {}).get(y["ma"]))
				if p <= 0:
					_them(thieu, y.get("ten") or y["ma"])
			else:
				p = _so(dg.get(nguon_con(y, ma_ct)))
			tong += _so(y.get("sl")) * p
		me = _so(con.get("me"))
		dg[i] = tong / me if me > 0 else 0.0
	ra = {}
	for s in d["sizes"]:
		t = 0.0
		for x in d["dong"]:
			g = _so((x.get("gram") or {}).get(s))
			if g <= 0:
				continue
			p = don_gia_dong(x, gia, dg)
			if p <= 0 and not can_cong_thuc(x):
				_them(thieu, x.get("ten") or x.get("ma"))
			t += g * p
		ra[s] = round(t)
	return {"size": ra, "thieu": thieu, "don_gia_moi": dg}


def thieu_gia_dong(dong, gia):
	"""Tên các dòng có số lượng mà chưa có đơn giá (giá vốn đang thiếu phần
	này). Dùng cho phiếu điều chỉnh. dong: [{"ma","ten","sl"}]. THUẦN."""
	ra = []
	for r in dong or ():
		if _so(r.get("sl")) > 0 and _so((gia or {}).get(r.get("ma"))) <= 0:
			_them(ra, r.get("ten") or r.get("ma"))
	return ra


def _them(ds, x):
	if x and x not in ds:
		ds.append(x)


def ty_le(von, ban):
	"""Giá vốn chiếm bao nhiêu phần trăm giá bán, làm tròn. Không có giá bán thì None. THUẦN."""
	b = _so(ban)
	if b <= 0:
		return None
	return round(_so(von) * 100.0 / b)


def doi_chieu(cu, moi):
	"""Bảng trước và sau của một phiếu điều chỉnh. THUẦN.

	cu, moi: [{"ma", "ten", "sl"}]. Trả các dòng {"ma", "ten", "cu", "moi",
	"kieu": them | bot | doi | giu}, theo thứ tự công thức mới rồi dòng bị bỏ."""
	a = {x.get("ma"): x for x in cu or ()}
	b = {x.get("ma"): x for x in moi or ()}
	ra = []
	for x in moi or ():
		m = x.get("ma")
		if m in a:
			c, n = _so(a[m].get("sl")), _so(x.get("sl"))
			kieu = "giu" if abs(c - n) < 1e-9 else "doi"
			ra.append({"ma": m, "ten": x.get("ten") or a[m].get("ten"), "cu": c, "moi": n, "kieu": kieu})
		else:
			ra.append({"ma": m, "ten": x.get("ten"), "cu": None, "moi": _so(x.get("sl")), "kieu": "them"})
	for x in cu or ():
		if x.get("ma") not in b:
			ra.append({"ma": x.get("ma"), "ten": x.get("ten"), "cu": _so(x.get("sl")), "moi": None, "kieu": "bot"})
	return ra


def co_thay_doi(bang):
	"""Phiếu điều chỉnh có đổi gì không. THUẦN."""
	return any(r["kieu"] != "giu" for r in bang or ())


def ten_cap(cap, ten_banh, size):
	"""Tên mã cấp 1, cấp 2 theo nếp Khải đặt từ 10/2026 ("BTP CAP2 Roman size
	12", "BTP CAP2 Candle Size 16"; mã NBTP cũ ghi "BTP Cấp 2 ..., size 16cm").
	Trả (tên mặt hàng, quy cách). Tên đầy đủ: ten_day_du_cap. THUẦN."""
	so = "1" if cap == CAP1 else "2"
	qc = ""
	if size:
		d = so_size(size)
		qc = ("Size %s" % (int(d) if d == int(d) else d)) if d else str(size)
	return ("BTP CAP%s %s" % (so, (ten_banh or "").strip())).strip(), qc


def ten_day_du_cap(cap, ten_banh, size):
	"""Tên món đầy đủ của mã cấp: tên và quy cách nối bằng dấu cách như Khải gõ. THUẦN."""
	return " ".join(p for p in ten_cap(cap, ten_banh, size) if p)


def ten_banh_tu_thanh_pham(ten):
	"""Tên bánh lấy từ tên mã thành phẩm ("Bánh Ổ MONSOON, size 12cm" ra
	"Monsoon"): bỏ quy cách sau dấu phẩy, bỏ chữ "Bánh Ổ"/"Bánh" ở đầu, chữ
	in hoa hết thì viết hoa đầu chữ. THUẦN."""
	t = " ".join(str(ten or "").split(",")[0].split())
	t = re.sub(r"^(?:b[aá]nh\s+[oổ]\s+|b[aá]nh\s+)", "", t, flags=re.IGNORECASE).strip()
	return t.title() if t and t.isupper() else t


def khoa_ten_cap(ten):
	"""Khoá so tên mã cấp 1, cấp 2: bỏ dấu, hoa thường, "Cấp 2" và "CAP2" như
	nhau, "size 12cm" và "Size 12" như nhau, bỏ chữ "Bánh Ổ"/"Bánh" đầu tên
	bánh. THUẦN."""
	k = chuan_hoa(ten)
	k = re.sub(r"^[a-z]{4}\d{5} ", "", k)  # Desk ghép mã vào đầu tên ("BTPB00286 BTP CAP2 ...")
	k = re.sub(r"\bcap (\d)\b", r"cap\1", k)
	# Mã NBTP cũ ghi "BTP Cấp 2 Bánh Ổ Roman size 16": bỏ chữ Bánh Ổ/Bánh đầu
	# tên bánh, cùng luật với ten_banh_tu_thanh_pham (Codex #878 vòng 2).
	k = re.sub(r"^(btp cap\d )(?:banh o |banh )", r"\1", k)
	return re.sub(r"\b(\d+(?: \d+)?) ?cm\b", r"\1", k)


def ma_cap_co_san(cap, cac_ten_banh, size, ung_vien, mot_size=False):
	"""Mã cấp 1, cấp 2 đã có trên hệ cho đúng bánh, đúng size (#19/12: Khải tạo
	tay BTPB00286 "BTP CAP2 Monsoon Size 12" rồi phiếu tạo thêm mã thứ hai).
	So nguyên tên sau khi chuẩn hoá, không so lỏng: tên khác một chữ là bánh
	khác. cac_ten_banh: tên bánh trên phiếu và tên mặt hàng của mã thành phẩm.
	ung_vien: [{"ma", "ten"}]. mot_size: phiếu chỉ có một size, khi đó mã cũ
	của bánh một cỡ không ghi size ("BTP CAP2 Griotte") cũng khớp. Trả danh
	sách mã khớp, đã sắp. THUẦN."""
	khoa = set()
	for t in cac_ten_banh or ():
		if t and str(t).strip():
			khoa.add(khoa_ten_cap(ten_day_du_cap(cap, str(t).strip(), size)))
			if mot_size and size:
				khoa.add(khoa_ten_cap(ten_day_du_cap(cap, str(t).strip(), "")))
	return sorted({u.get("ma") for u in ung_vien or () if u.get("ma") and khoa_ten_cap(u.get("ten")) in khoa})


def doc_ma_cap(s, sizes=None):
	"""Ô ma_cap của phiếu: mã cấp 1, cấp 2 Kế toán tự chọn từng size, {size: {"cap1":
	mã, "cap2": mã}}. Bỏ size không còn trên phiếu, khoá lạ, mã rỗng. THUẦN."""
	v = s if isinstance(s, dict) else None
	if v is None:
		try:
			v = json.loads(s or "{}")
		except (TypeError, ValueError):
			v = {}
	ra = {}
	for k, cap in (v if isinstance(v, dict) else {}).items():
		if sizes is not None and k not in sizes or not isinstance(cap, dict):
			continue
		c = {c: str(cap[c]).strip() for c in (CAP1, CAP2) if cap.get(c) and str(cap[c]).strip()}
		if c:
			ra[k] = c
	return ra


def kiem_ma_cap_chon(ma_cap, ma_tp, dong):
	"""Mã cấp Kế toán chọn tay: một mã chỉ đứng một chỗ (một size, một cấp), không
	trùng mã thành phẩm hay mã một dòng thành phần. Trả câu lỗi. THUẦN."""
	loi, gap = [], {}
	tp = {m for m in (ma_tp or {}).values() if m}
	tphan = {x.get("ma") for x in dong or () if isinstance(x, dict) and x.get("ma")}
	for s, cap in (ma_cap or {}).items():
		for c, m in cap.items():
			ten = "Size %s %s" % (s, "cấp 1" if c == CAP1 else "cấp 2")
			if m in gap:
				loi.append("%s: mã %s đã dùng cho %s. Mỗi size, mỗi cấp một mã riêng." % (ten, m, gap[m]))
			gap.setdefault(m, ten)
			if m in tp:
				loi.append("%s: %s là mã thành phẩm bán ra, chọn mã bán thành phẩm cấp." % (ten, m))
			elif m in tphan:
				loi.append("%s: %s đang là một thành phần của phiếu, chọn mã khác." % (ten, m))
	return loi


def ma_cap_se_dung(ma_cap, may):
	"""Mã cấp Tạo mã sẽ dùng từng size, từng cấp: mã Kế toán chọn tay thắng, không
	thì mã máy tìm theo tên nếu chỉ có đúng một (nhiều mã thì _ma_cap dừng, không tự
	chọn), không có thì máy tạo mới (không ghi). may = {size: {cấp: [mã]}}. Đưa kết
	quả vào kiem_ma_cap_chon để chặn một mã đứng hai chỗ giữa mã tự tìm và mã chọn
	tay (Codex #900 vòng 2). THUẦN."""
	ra = {}
	for s in set(may or {}) | set(ma_cap or {}):
		for c in (CAP1, CAP2):
			m = ((ma_cap or {}).get(s) or {}).get(c)
			if not m:
				co = ((may or {}).get(s) or {}).get(c) or []
				m = co[0] if len(co) == 1 else ""
			if m:
				ra.setdefault(s, {})[c] = m
	return ra


def trung_ct_cho_ma(dong):
	"""Hai dòng cùng ghi công thức cho một mã có sẵn thì máy không biết lấy công
	thức nào. Trả câu lỗi. THUẦN."""
	gap, loi = set(), []
	for x in dong or ():
		if isinstance(x, dict) and x.get("ma") and x.get("ct_cho_ma"):
			if x["ma"] in gap:
				loi.append("Mã %s có hai dòng ghi công thức con: giữ một dòng." % x["ma"])
			gap.add(x["ma"])
	return loi


def ghep_ten(*phan):
	"""Ghép tên mặt hàng như Client Script trên Desk (bỏ phần trống, nối dấu phẩy). THUẦN."""
	return ", ".join(p.strip() for p in phan if p and str(p).strip())


def co_dong(quan_ton, bom_con):
	"""Cờ nổ cho một dòng công thức, đúng hợp đồng phantom của xưởng
	(patches/no_phantom_chuan.py, phantom.py). THUẦN.

	- Mã KHÔNG quản tồn có công thức (BTP thành phần): dòng phantom, trỏ
	  bom_no vào công thức con, không chặn nổ. Lệnh nổ một cấp vẫn trừ
	  nguyên liệu bên trong.
	- Mã quản tồn có công thức (ruột cấp 1, bánh khuôn cấp 2): chặn nổ, bỏ
	  bom_no, lệnh đòi đúng mã giữ tồn.
	- Nguyên liệu mua vào (không công thức): để mặc định.
	quan_ton: mã có quản tồn; bom_con: công thức đang dùng của mã (hoặc rỗng)."""
	if not quan_ton:
		if bom_con:
			return {"is_phantom_item": 1, "bom_no": bom_con, "do_not_explode": 0}
		return {}
	if bom_con:
		return {"is_phantom_item": 0, "bom_no": "", "do_not_explode": 1}
	return {}


def ma_viec(trang_thai, la_duyet, la_nguoi_lap):
	"""Phiếu này có phải việc của người xem không. THUẦN.

	Khải (vai ghi sổ công thức): phiếu Chờ Kế toán và Đã tạo nháp. Người đề xuất:
	phiếu của mình bị Trả lại bếp."""
	if la_duyet and trang_thai in (TT_CHO, TT_DA_TAO):
		return True
	return bool(la_nguoi_lap and trang_thai == TT_TRA)


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt, getdate  # noqa: E402

NHOM_THANH_PHAN = "Bán thành phẩm Bánh"
# Anh Việt chốt 19/12/2026 theo Khải: mã cấp 1, cấp 2 máy tạo cũng vào nhóm
# BTP bánh, đầu BTPB, như mã kế toán đang dùng ở danh mục món và tồn kho.
# Nhóm cũ "Nhân bán thành phẩm" (NBTP) giữ nguyên cho các mã đã có.
NHOM_CAP = NHOM_THANH_PHAN
NHOM_CAP_CU = "Nhân bán thành phẩm"
# Tiền tố mã khi nhóm hàng chưa khai ô Mã master (bench kiểm thử, site mới).
TIEN_TO_MAC_DINH = {NHOM_THANH_PHAN: "BTPB", NHOM_CAP_CU: "NBTP"}


def _ct():
	from vagabond import cong_thuc
	return cong_thuc


def _vai():
	return set(frappe.get_roles(frappe.session.user))


def _la_lap():
	return bool(_ct()._vai_xem() & _vai())


def _la_duyet():
	return bool(_ct()._vai_ghi_so() & _vai())


def _kiem_lap():
	if not _la_lap():
		frappe.throw("Phiếu đề xuất công thức dành cho bếp, Lab, quầy bar và quản lý sản xuất.", frappe.PermissionError)


def _kiem_duyet():
	if not _la_duyet():
		frappe.throw("Chỉ kế toán giá thành, bếp trưởng hoặc giám đốc làm được bước này.", frappe.PermissionError)


def _doc_khoa(name):
	"""Đọc phiếu SAU khi khoá dòng, để hai người bấm cùng lúc không cùng đi qua."""
	if not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (name,)):
		frappe.throw("Không thấy phiếu %s." % name)
	return frappe.get_doc(DT, name)


def _luu_doc(doc):
	doc.flags.vgb_de_xuat_ct = True
	doc.save(ignore_permissions=True)


def _gia_ban(ma):
	if not ma:
		return 0.0
	return flt(frappe.db.get_value("Item Price", {"item_code": ma, "selling": 1, "price_list": "Standard Selling"}, "price_list_rate"))


def _he_so(ma, dvt, dvt_kho):
	"""Một đơn vị dvt bằng bao nhiêu đơn vị kho của mã (UOM Conversion Detail)."""
	if not dvt or dvt == dvt_kho:
		return 1.0
	cf = frappe.db.get_value("UOM Conversion Detail", {"parent": ma, "uom": dvt}, "conversion_factor")
	return flt(cf) or 1.0


def don_gia_ma(ma, dvt=None):
	"""Đơn giá một đơn vị dvt của mã: có công thức đang dùng thì lấy giá công
	thức (tổng chi phí / mẻ, cùng cách ERPNext tính), không thì giá vốn tồn kho,
	không nữa thì giá mua gần nhất. Không có gì thì 0 (báo thiếu giá)."""
	it = frappe.db.get_value("Item", ma, ["stock_uom", "valuation_rate", "last_purchase_rate"], as_dict=True)
	if not it:
		return 0.0
	p = 0.0
	b = frappe.db.get_value("BOM", {"item": ma, "is_default": 1, "docstatus": 1}, ["total_cost", "quantity", "uom"], as_dict=True)
	if b and flt(b.quantity) > 0 and flt(b.total_cost) > 0:
		p = flt(b.total_cost) / flt(b.quantity) / _he_so(ma, b.uom, it.stock_uom)
	if p <= 0:
		p = flt(it.valuation_rate) or flt(it.last_purchase_rate)
	return p * _he_so(ma, dvt, it.stock_uom)


def _bang_gia(du_lieu):
	d = doc_du_lieu(du_lieu)
	ra = {}
	for x in d["dong"]:
		if x.get("ma"):
			ra.setdefault(x["ma"], don_gia_ma(x["ma"], x.get("dvt")))
		for y in ((x.get("con") or {}).get("dong") or []):
			if isinstance(y, dict) and y.get("ma"):
				ra.setdefault(y["ma"], don_gia_ma(y["ma"], y.get("dvt")))
	return ra


def _dat_ma_cap(doc, d, ma_cap):
	"""Ghi mã cấp Kế toán chọn tay (chỉ người duyệt, phiếu Mới). Site chưa có ô thì bỏ qua."""
	if ma_cap is None or doc.loai != LOAI_MOI or not _la_duyet() or not doc.meta.has_field("ma_cap"):
		return
	doc.ma_cap = json.dumps(doc_ma_cap(ma_cap, d["sizes"]), ensure_ascii=False)


def _kiem_ma_cap(mc, mtp, d):
	"""Câu lỗi cho mã cấp chọn tay: luật thuần (kiem_ma_cap_chon) cộng mã phải có
	thật, đang dùng, thuộc nhóm bán thành phẩm bánh (mới hoặc cũ)."""
	loi = kiem_ma_cap_chon(mc, mtp, d["dong"])
	cac = sorted({m for cap in mc.values() for m in cap.values()})
	if cac:
		duoc = set(frappe.db.sql_list(
			"""select i.name from `tabItem` i join `tabItem Group` g on g.name = i.item_group
			where i.name in %%(ma)s and i.disabled = 0 and %s""" % _DK_NHOM,
			{"goc": (NHOM_THANH_PHAN, NHOM_CAP_CU), "ma": tuple(cac)}))
		loi += ["%s không phải mã bán thành phẩm bánh đang dùng: chọn mã khác." % m for m in cac if m not in duoc]
	return loi


def _xem_ma_cap(doc, d):
	"""Cho Kế toán thấy trước mã cấp 1, cấp 2 từng size: mã đã chọn tay, hoặc mã máy
	tìm được theo tên (ma_cap_co_san), không có thì máy sẽ tạo mới."""
	ung = _ung_vien_cap()
	ten = {u.ma: u.ten for u in ung}
	mtp = _doc_json(doc.ma_thanh_pham)
	mc = doc_ma_cap(doc.get("ma_cap"), d["sizes"])
	co_ct = set()
	cac = [m for cap in mc.values() for m in cap.values()]
	ra = {}
	for s in d["sizes"]:
		ten_tp = _ten_banh_thanh_pham(mtp.get(s)) if mtp.get(s) and frappe.db.exists("Item", mtp.get(s)) else ""
		ra[s] = {}
		for cap in (CAP1, CAP2):
			may = ma_cap_co_san(cap, (doc.ten_banh, ten_tp), s, ung, len(d["sizes"]) == 1)
			cac += may
			chon = (mc.get(s) or {}).get(cap) or ""
			ra[s][cap] = {"chon": chon, "ten_chon": ten.get(chon) or frappe.db.get_value("Item", chon, "item_name") if chon else "",
				# Codex #900 (2b.17): gửi tối đa 3 mã máy tìm, kèm số đếm; danh sách đủ ở ô chọn.
				"may": [{"ma": m, "ten": ten.get(m) or m} for m in may[:3]], "so_may": len(may)}
	if cac:
		co_ct = set(frappe.get_all("BOM", filters={"item": ["in", sorted(set(cac))], "docstatus": 1}, pluck="item", limit_page_length=0))
	for s in ra:
		for cap in ra[s].values():
			dung = cap["chon"] or (cap["may"][0]["ma"] if cap["so_may"] == 1 else "")
			cap["co_ct"] = 1 if dung and dung in co_ct else 0
	return ra


def _cho_man(doc):
	d = doc_du_lieu(doc.du_lieu)
	if doc.loai == LOAI_MOI and doc.trang_thai == TT_CHO and _la_duyet():
		# v898: máy gợi ý cấp cho dòng chưa có cấp; lưu khi người duyệt Lưu hay Tạo mã.
		from vagabond.goi_y_cap import goi_y_phieu

		goi_y_phieu(d)
	gv = gia_von(d, _bang_gia(d))
	ma_tp = _doc_json(doc.ma_thanh_pham)
	gia = {}
	for s in d["sizes"]:
		ban = _gia_ban(ma_tp.get(s))
		gia[s] = {"von": gv["size"].get(s, 0), "ban": ban, "ty_le": ty_le(gv["size"].get(s, 0), ban),
			"ma_tp": ma_tp.get(s) or "", "ten_tp": frappe.db.get_value("Item", ma_tp.get(s), "item_name") if ma_tp.get(s) else ""}
	ra = {
		"name": doc.name, "loai": doc.loai, "ten_banh": doc.ten_banh or "", "trang_thai": doc.trang_thai,
		"du_lieu": d, "bom_goc": doc.bom_goc or "", "ly_do": doc.ly_do or "", "ghi_chu_khai": doc.ghi_chu_khai or "",
		"nguoi_de_xuat": doc.nguoi_de_xuat or "", "ten_nguoi_de_xuat": _ten(doc.nguoi_de_xuat),
		"ket_qua": _doc_json(doc.ket_qua), "gia": gia, "thieu_gia": gv["thieu"],
		"anh_so": _ds_json(doc.get("anh_so")), "ai_trang_thai": doc.get("ai_trang_thai") or "", "ai_loi": doc.get("ai_loi") or "",
		"quyen": {"sua": 1 if _sua_duoc(doc) else 0, "duyet": 1 if _la_duyet() else 0},
	}
	if doc.loai == LOAI_MOI and doc.trang_thai == TT_CHO and _la_duyet():
		ra["ma_cap"] = _xem_ma_cap(doc, d)
	if doc.loai == LOAI_DIEU_CHINH and doc.bom_goc:
		ra["doi_chieu"] = _doi_chieu_dc(doc, d)
		# Phiếu điều chỉnh không có size: dòng thiếu giá lấy theo bảng trước sau.
		ra["thieu_gia"] = ra["doi_chieu"]["thieu"]
	return ra


def _doi_chieu_dc(doc, d):
	b = frappe.get_doc("BOM", doc.bom_goc)
	cu = [{"ma": i.item_code, "ten": i.item_name, "sl": i.qty} for i in b.items]
	moi = [{"ma": x.get("ma"), "ten": x.get("ten"), "sl": _so((x.get("gram") or {}).get(""))} for x in d["dong"]]
	gia = _bang_gia(d)
	von_moi = sum(_so(r["sl"]) * _so(gia.get(r["ma"])) for r in moi)
	q = flt(b.quantity) or 1
	return {"bang": doi_chieu(cu, moi), "von_cu": round(flt(b.total_cost)), "von_moi": round(von_moi),
		"thieu": thieu_gia_dong(moi, gia),
		"me": q, "me_moi": me_moi_dc(d, q), "dvt": b.uom, "ma": b.item, "ten": frappe.db.get_value("Item", b.item, "item_name") or b.item,
		"gia_ban": _gia_ban(b.item)}


def _ten(user):
	if not user:
		return ""
	return frappe.db.get_value("User", user, "full_name") or user


def _doc_json(s):
	try:
		v = json.loads(s or "{}")
	except (TypeError, ValueError):
		v = {}
	return v if isinstance(v, dict) else {}


def _ds_json(s):
	try:
		v = json.loads(s or "[]")
	except (TypeError, ValueError):
		v = []
	return [x for x in v if isinstance(x, str)] if isinstance(v, list) else []


AI_DANG = "Đang đọc"


def _chan_dang_doc(doc):
	if (doc.get("ai_trang_thai") or "") == AI_DANG:
		frappe.throw("Máy đang đọc ảnh sổ của phiếu này. Chờ đọc xong rồi sửa.")


def _sua_duoc(doc):
	if doc.trang_thai in TT_SUA_DUOC and (doc.nguoi_de_xuat == frappe.session.user or _la_duyet()):
		return True
	return doc.trang_thai == TT_CHO and _la_duyet()


MOI_TRANG = 50


@frappe.whitelist()
def danh_sach(trang_thai=None, tim=None, trang=0):
	"""Các phiếu đề xuất, mới nhất trước, MOI_TRANG phiếu một trang. Người lập
	thấy phiếu của mình; Khải thấy hết. tim: mã phiếu hoặc tên bánh (lọc ở
	máy chủ, nên phiếu cũ ngoài trang đầu vẫn tìm ra). Trả {ds, dem, con_nua}."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DXCT", _kiem_lap)
	cong_ty = _cong_ty_doc_them()
	f = {"name": ["in", _phieu_doc(cong_ty) or [""]]} if cong_ty is not None else {}
	if cong_ty is None and not _la_duyet():
		f["nguoi_de_xuat"] = frappe.session.user
	hoac = None
	tim = (tim or "").strip()
	if tim:
		# v583: tìm theo từng chữ, bỏ dấu (tim_kiem.py), một điều kiện "name in".
		from vagabond import tim_kiem

		hoac = [tim_kiem.loc_ten(DT, tim, ["name", "ten_banh"])]
	dem = {}
	# Đếm từng trạng thái cho hàng chip (đọc đủ, không giới hạn dòng).
	for t in frappe.get_all(DT, filters=f, or_filters=hoac, pluck="trang_thai", limit_page_length=0):
		dem[t] = dem.get(t, 0) + 1
	dem["tat_ca"] = sum(dem.values())
	if trang_thai:
		f["trang_thai"] = trang_thai
	trang = max(0, cint(trang))
	ra = frappe.get_all(DT, filters=f, or_filters=hoac, fields=["name", "loai", "ten_banh", "trang_thai", "nguoi_de_xuat", "modified"],
		order_by="modified desc", start=trang * MOI_TRANG, page_length=MOI_TRANG + 1)
	con_nua = len(ra) > MOI_TRANG
	ra = ra[:MOI_TRANG]
	for r in ra:
		r["ten_nguoi_de_xuat"] = _ten(r.nguoi_de_xuat)
		r["modified"] = str(r.modified)[:16]
	return {"ds": ra, "dem": dem, "con_nua": 1 if con_nua else 0, "trang": trang, **({"chi_doc": 1} if cong_ty is not None else {})}


@frappe.whitelist()
def chi_tiet(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DXCT", _kiem_lap)
	cong_ty = _cong_ty_doc_them()
	if cong_ty is not None:
		_kiem_phieu_doc(name, cong_ty)
		return _cho_man_doc(frappe.get_doc(DT, name))
	doc = frappe.get_doc(DT, name)
	if not _la_duyet() and doc.nguoi_de_xuat != frappe.session.user:
		frappe.throw("Phiếu này của người khác.", frappe.PermissionError)
	return _cho_man(doc)


@frappe.whitelist()
def luu(name=None, ten_banh=None, du_lieu=None, loai=None, bom_goc=None, ly_do=None, ma_thanh_pham=None, ma_cap=None):
	"""Lưu nháp (tạo mới nếu chưa có). Bếp sửa được lúc Nháp và Trả lại bếp; Khải
	sửa được cả lúc Chờ Kế toán."""
	_kiem_lap()
	d = doc_du_lieu(du_lieu)
	if name:
		doc = _doc_khoa(name)
		if not _sua_duoc(doc):
			frappe.throw("Phiếu %s đang %s, không sửa được nữa." % (doc.name, doc.trang_thai.lower()))
		_chan_dang_doc(doc)
	else:
		doc = frappe.new_doc(DT)
		doc.loai = LOAI_DIEU_CHINH if loai == LOAI_DIEU_CHINH else LOAI_MOI
		doc.trang_thai = TT_NHAP
		doc.nguoi_de_xuat = frappe.session.user
		if doc.loai == LOAI_DIEU_CHINH:
			if not bom_goc or cint(frappe.db.get_value("BOM", bom_goc, "docstatus")) != 1:
				frappe.throw("Chỉ đề xuất điều chỉnh được công thức đã ghi sổ.")
			doc.bom_goc = bom_goc
			ten_banh = ten_banh or frappe.db.get_value("Item", frappe.db.get_value("BOM", bom_goc, "item"), "item_name")
	if ten_banh is not None:
		doc.ten_banh = (ten_banh or "").strip()[:140]
	if ly_do is not None:
		doc.ly_do = ly_do
	if doc.loai == LOAI_MOI:
		chuan_bi_luu(d)
	chan_ngoai_nhom(kiem_nhom_phieu(doc.loai, d, doc.bom_goc))
	doc.du_lieu = json.dumps(d, ensure_ascii=False)
	if ma_thanh_pham is not None:
		mtp = _doc_json(ma_thanh_pham) if isinstance(ma_thanh_pham, str) else (ma_thanh_pham or {})
		doc.ma_thanh_pham = json.dumps({k: v for k, v in mtp.items() if v}, ensure_ascii=False)
	_dat_ma_cap(doc, d, ma_cap)
	if doc.is_new():
		doc.flags.vgb_de_xuat_ct = True
		doc.insert(ignore_permissions=True)
	else:
		_luu_doc(doc)
	return _cho_man(doc)


@frappe.whitelist()
def tu_cong_thuc(bom):
	"""Dòng sẵn cho phiếu điều chỉnh, chép từ công thức đang dùng."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DXCT", _kiem_lap)
	cong_ty = _cong_ty_doc_them()
	_ct()._kiem_bom_doc(bom, cong_ty)
	b = frappe.get_doc("BOM", bom)
	goc, _con, cau = _ct().chep_dong([{"ma": r.item_code, "ten": r.item_name, "dvt": r.uom, "sl": flt(r.qty)} for r in b.items], b.item)
	dong = [{"id": "d%d" % i, "ma": r["ma"], "ten": r["ten"], "dvt": r["dvt"], "gram": {"": flt(r["sl"])}}
		for i, r in enumerate(goc, 1)]
	return {"ghi_chu": cau, "ten_banh": frappe.db.get_value("Item", b.item, "item_name") or b.item,
		"du_lieu": {"sizes": [], "dong": dong, "me": flt(b.quantity)}, "me": flt(b.quantity), "dvt": b.uom}


@frappe.whitelist()
def gui(name):
	"""Bếp gửi phiếu cho Khải. Kiểm đủ thông tin trước, báo Zalo cho Khải."""
	_kiem_lap()
	doc = _doc_khoa(name)
	if doc.trang_thai not in TT_SUA_DUOC:
		frappe.throw("Phiếu %s đang %s, không gửi lại được." % (doc.name, doc.trang_thai.lower()))
	if doc.nguoi_de_xuat != frappe.session.user and not _la_duyet():
		frappe.throw("Phiếu này của người khác.", frappe.PermissionError)
	_chan_dang_doc(doc)
	loi = kiem_phieu(doc.loai, doc.ten_banh, doc.du_lieu, doc.bom_goc, buoc=BUOC_GUI)
	loi += kiem_nhom_phieu(doc.loai, doc.du_lieu, doc.bom_goc)
	if doc.loai == LOAI_MOI:
		loi += kiem_ct_cho_ma(doc.du_lieu)
	ngung = _ct().cau_con_ngung(set().union(*ma_cua_phieu(doc.loai, doc.du_lieu).values()))
	if ngung:
		loi.append(ngung)
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi[:8]))
	doc.trang_thai = TT_CHO
	_luu_doc(doc)
	_ghi_ky_hieu(doc)
	_bao_khai(doc)
	return _cho_man(doc)


def _ghi_ky_hieu(doc):
	"""v916: mã Bếp đã chọn cho từng chữ viết trên sổ vào bảng Ký hiệu viết tắt (Máy nhớ).
	Lỗi ghi nhớ không chặn gửi phiếu: lùi riêng phần ghi nhớ, ghi Error Log cho kỹ thuật."""
	from vagabond import ky_hieu_bep
	sp = "ky_hieu_" + frappe.generate_hash(length=6)
	frappe.db.savepoint(sp)
	try:
		ky_hieu_bep.ghi_nho(doc)
	except Exception:
		frappe.db.rollback(save_point=sp)
		frappe.log_error(title="Ghi nhớ ký hiệu viết tắt phiếu %s" % doc.name)


def _url(duong):
	from vagabond import viec_tu_dong as vtd
	return vtd._url(duong)


def _bao_khai(doc):
	from vagabond import kenh_zalo
	d = doc_du_lieu(doc.du_lieu)
	so_moi = sum(1 for x in d["dong"] if not x.get("ma"))
	dong = ["%s: %s" % (doc.loai, doc.ten_banh), "Người đề xuất: %s" % _ten(doc.nguoi_de_xuat)]
	if doc.loai == LOAI_MOI:
		dong.append("Size: %s · %d thành phần, %d thành phần mới" % (", ".join(d["sizes"]), len(d["dong"]), so_moi))
	elif doc.ly_do:
		dong.append("Lý do: %s" % doc.ly_do)
	kenh_zalo.bao_hoac_ghi_loi("viec", "san_xuat", "Phiếu đề xuất công thức chờ lên mã", dong,
		link=_url("/cong-thuc"), khoa="dxct_cho:%s:%s" % (doc.name, doc.modified), nguon=doc.name, ma_tin="kt_cong_thuc_cho")


@frappe.whitelist()
def tra_lai(name, ghi_chu=None):
	"""Khải trả phiếu về bếp kèm câu hỏi, thay cho nhắn Zalo riêng."""
	_kiem_duyet()
	doc = _doc_khoa(name)
	if doc.trang_thai != TT_CHO:
		frappe.throw("Chỉ trả lại được phiếu đang Chờ Kế toán.")
	if not (ghi_chu or "").strip():
		frappe.throw("Ghi rõ cần bếp sửa hay trả lời gì.")
	doc.trang_thai = TT_TRA
	doc.ghi_chu_khai = (ghi_chu or "").strip()
	_luu_doc(doc)
	from vagabond import kenh_zalo
	kenh_zalo.bao_hoac_ghi_loi("viec", "san_xuat", "Kế toán trả lại phiếu công thức %s" % doc.ten_banh,
		[doc.ghi_chu_khai, "Người đề xuất: %s" % _ten(doc.nguoi_de_xuat)], link=_url("/cong-thuc"),
		khoa="dxct_tra:%s:%s" % (doc.name, doc.modified), nguon=doc.name, ma_tin="bep_cong_thuc_tra_lai")
	return _cho_man(doc)


@frappe.whitelist()
def huy(name):
	_kiem_lap()
	doc = _doc_khoa(name)
	if doc.trang_thai not in (TT_NHAP, TT_TRA, TT_CHO):
		frappe.throw("Phiếu đã tạo công thức thì không huỷ được; bỏ các bản nháp công thức trên màn Danh mục công thức.")
	if doc.nguoi_de_xuat != frappe.session.user and not _la_duyet():
		frappe.throw("Phiếu này của người khác.", frappe.PermissionError)
	doc.trang_thai = TT_HUY
	_luu_doc(doc)
	return _cho_man(doc)


@frappe.whitelist()
def goi_y_ma(ten, bao_bi=None):
	"""Mã có sẵn gần giống một tên thành phần: tìm theo TỪNG chữ (không cần đúng
	thứ tự), bỏ dấu, rồi xếp theo số chữ trùng. bao_bi=1 chỉ cho dòng thành phần
	của bánh thành phẩm (hộp, đế)."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DXCT", _kiem_lap)
	cong_ty = _cong_ty_doc_them()
	from vagabond import ky_hieu_bep as kh
	ra = ung_vien_ma(ten, bao_bi=str(bao_bi or "") in ("1", "true", "True"), cach=kh.cach_cua(kh.tu_dien_site(), ten), **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	# 21/12: mã bán thành phẩm chưa có công thức thì bấm dùng vẫn giữ công thức con Bếp đang ghi.
	chua = ma_chua_ct([u["ma"] for u in ra]) if cong_ty is None else set()
	for u in ra:
		u["chua_ct"] = 1 if u["ma"] in chua else 0
	return ra


def ma_chua_ct(cac_ma):
	"""Các mã trong cac_ma thuộc nhóm bán thành phẩm (NHOM_BTP và nhóm con), đang
	dùng, tính bằng Gram và chưa có công thức đã ghi sổ: Bếp ghi công thức cho
	chúng được ngay trên phiếu. Đọc đủ, không giới hạn dòng."""
	cac_ma = sorted({m for m in cac_ma or () if m})
	if not cac_ma:
		return set()
	return set(frappe.db.sql_list(
		"""select i.name from `tabItem` i join `tabItem Group` g on g.name = i.item_group
		where i.name in %%(ma)s and i.disabled = 0 and i.stock_uom = 'Gram' and %s
		and not exists (select 1 from `tabBOM` b where b.item = i.name and b.docstatus = 1)""" % _DK_NHOM,
		{"goc": NHOM_BTP, "ma": tuple(cac_ma)}))


def kiem_ct_cho_ma(du_lieu):
	"""Dòng ghi công thức cho mã có sẵn (ct_cho_ma): mã phải còn là bán thành phẩm
	tính bằng Gram, chưa có công thức đã ghi sổ. Trả câu lỗi, ở mọi đường gửi và tạo."""
	d = doc_du_lieu(du_lieu)
	ma = [x["ma"] for x in d["dong"] if x.get("ma") and x.get("ct_cho_ma")]
	if not ma:
		return []
	duoc = ma_chua_ct(ma)
	return ["%s đã có công thức hoặc không phải bán thành phẩm tính bằng gram: bỏ công thức con ở dòng này "
		"(muốn sửa công thức đang dùng thì lập Đề xuất điều chỉnh)." % m for m in ma if m not in duoc]


def ung_vien_ma(ten, bao_bi=False, cach=None, cong_ty=None):
	"""Một nguồn tìm mã gần giống (nút gợi ý của phiếu và máy đọc sổ v880).

	Chỉ mã trong nhóm nguyên liệu, bán thành phẩm và nhóm con (luật lõi 19/12/2026);
	bao_bi=True thêm nhóm Bao bì cho dòng thành phần của bánh thành phẩm. Chữ tắt của
	Bếp (Whip, Gel, White-C) tìm theo tên đầy đủ: cach lấy từ bảng Ký hiệu viết tắt
	(ky_hieu_bep.cach_cua), không truyền thì chữ có sẵn (mo_rong)."""
	cach = [c for c in (cach or mo_rong(ten)) if tach_chu(c)]
	if not cach:
		return []
	# Ứng viên: khớp BẤT KỲ chữ nào (gần giống, không cần đủ chữ); mẫu like lấy
	# của tim_kiem.cac_mau để "duong" vẫn ra "Đường" (CSDL coi d, đ khác nhau).
	from vagabond import tim_kiem

	goc = list(NHOM_NL_CONG_THUC) + (list(NHOM_BAO_BI) if bao_bi else [])
	tham, hoac = {"goc": tuple(goc)}, []
	chu = []
	for c in cach:
		chu.extend(t for t in tach_chu(c) if t not in chu)
	for i, t in enumerate(chu):
		for j, m in enumerate(tim_kiem.cac_mau(t)):
			k = "gy%d_%d" % (i, j)
			tham[k] = m
			hoac.append("i.item_name like %%(%s)s or i.name like %%(%s)s" % (k, k))
	tham["nvl"] = NHOM_NVL
	rows = frappe.db.sql(
		"""select i.name, i.item_name, i.stock_uom, %s as nvl from `tabItem` i
		join `tabItem Group` g on g.name = i.item_group
		where i.disabled=0 and (%s) and %s
		order by i.modified desc limit 400""" % (_DK_NHOM.replace("%(goc)s", "%(nvl)s"), " or ".join(hoac), _DK_NHOM),
		tham, as_dict=True)
	# CSDL so có dấu theo bảng mã của nó; xếp lại bằng tên đã bỏ dấu cho chắc.
	uv = [{"ma": r.name, "ten": r.item_name, "dvt": r.stock_uom, "nvl": bool(r.nvl)} for r in rows]
	xep = xep_nhieu_cach(cach, uv, toi_da=60)
	return uu_tien_mua(xep, ngay_mua_gan([u["ma"] for u in xep], **({"cong_ty": cong_ty} if cong_ty is not None else {})), getdate())[:8]


def ngay_mua_gan(cac_ma, cong_ty=None):
	"""Ngày mua gần nhất của từng mã: hoá đơn mua hoặc phiếu nhập mua đã ghi sổ."""
	if not cac_ma:
		return {}
	ra = {}
	for bang, cha in (("Purchase Invoice Item", "Purchase Invoice"), ("Purchase Receipt Item", "Purchase Receipt")):
		for ma, ngay in frappe.db.sql(
				"""select c.item_code, max(p.posting_date) from `tab%s` c join `tab%s` p on p.name = c.parent
				where p.docstatus = 1 and c.item_code in %%(ma)s""" % (bang, cha) + (" and p.company = %(cong_ty)s" if cong_ty is not None else "") + " group by c.item_code",
				{"ma": tuple(cac_ma), **({"cong_ty": cong_ty} if cong_ty is not None else {})}):
			d = getdate(ngay) if ngay else None
			if d and (ma not in ra or d > ra[ma]):
				ra[ma] = d
	return ra


# Điều kiện "mã thuộc nhóm được vào công thức" (g là Item Group của mã, %(goc)s là nhóm gốc).
_DK_NHOM = """exists (select 1 from `tabItem Group` r
			where r.name in %(goc)s and g.lft >= r.lft and g.rgt <= r.rgt)"""


def ma_trong_nhom(cac_ma, bao_bi=False, ca_ngung=False):
	"""Các mã (trong cac_ma) còn dùng và thuộc nhóm được vào công thức, kèm tên, đơn vị.
	Mã Bếp từng chọn mà nay ngoài nhóm (vd công cụ chọn nhầm trước 19/12) bị bỏ.
	ca_ngung: lấy cả mã đã ngưng dùng (công thức đang chạy vẫn trỏ tới, v928 suy dị ứng)."""
	cac_ma = [m for m in cac_ma or () if m]
	if not cac_ma:
		return []
	goc = list(NHOM_NL_CONG_THUC) + (list(NHOM_BAO_BI) if bao_bi else [])
	rows = frappe.db.sql(
		"""select i.name, i.item_name, i.stock_uom from `tabItem` i
		join `tabItem Group` g on g.name = i.item_group
		where (i.disabled=0 or %%(ca_ngung)s=1) and i.name in %%(ma)s and %s""" % _DK_NHOM,
		{"goc": tuple(goc), "ma": tuple(cac_ma), "ca_ngung": 1 if ca_ngung else 0}, as_dict=True)
	return [{"ma": r.name, "ten": r.item_name, "dvt": r.stock_uom} for r in rows]


def ma_cua_phieu(loai, du_lieu):
	"""Mã danh mục trong phiếu, chia theo chỗ đứng. THUẦN.

	{"con": mã trong công thức con và dòng vào cấp 1, cấp 2 (chỉ nguyên liệu, bán thành phẩm),
	"tp": mã dòng vào thành phẩm hoặc chưa chọn đích (được thêm bao bì), "dc": mã các dòng phiếu
	điều chỉnh}."""
	d = doc_du_lieu(du_lieu)
	ra = {"con": set(), "tp": set(), "dc": set()}
	for x in d["dong"]:
		if loai == LOAI_DIEU_CHINH:
			if x.get("ma"):
				ra["dc"].add(x["ma"])
			continue
		if x.get("ma"):
			# Bao bì chỉ ở dòng vào thành phẩm (Codex #877 vòng 3). Dòng vào ruột, khuôn (cấp 1,
			# cấp 2) thành công thức bán thành phẩm nên như công thức con. Dòng chưa chọn đích
			# (Bếp gửi, chưa xếp cấp) xét như thành phẩm; lúc Tạo mã đích đã bắt buộc.
			ra["tp" if x.get("dich") in (None, "", THANH_PHAM) else "con"].add(x["ma"])
		for y in (x.get("con") or {}).get("dong") or []:
			if isinstance(y, dict) and y.get("ma"):
				ra["con"].add(y["ma"])
	return ra


def cau_ngoai_nhom(ten_ma, bao_bi):
	"""Câu báo cho các mã ngoài nhóm công thức (QT-32). THUẦN. ten_ma: [(mã, tên)]."""
	if not ten_ma:
		return []
	cho = "nguyên liệu, bán thành phẩm" + (" hoặc bao bì" if bao_bi else "")
	return ["%s không vào công thức được: chỉ chọn %s (không công cụ dụng cụ, tài sản, dịch vụ)."
		% (ten or ma, cho) for ma, ten in ten_ma]


def ngoai_nhom(cac_ma, bao_bi=False):
	"""[(mã, tên)] các mã không thuộc nhóm được vào công thức. Mã đã tắt vẫn xét theo nhóm."""
	cac_ma = sorted({m for m in cac_ma or () if m})
	if not cac_ma:
		return []
	goc = list(NHOM_NL_CONG_THUC) + (list(NHOM_BAO_BI) if bao_bi else [])
	trong = set(frappe.db.sql_list(
		"""select i.name from `tabItem` i join `tabItem Group` g on g.name = i.item_group
		where i.name in %%(ma)s and %s""" % _DK_NHOM, {"goc": tuple(goc), "ma": tuple(cac_ma)}))
	ten = dict(frappe.db.sql("select name, item_name from `tabItem` where name in %(ma)s", {"ma": tuple(cac_ma)}))
	return [(m, ten.get(m)) for m in cac_ma if m not in trong]


def la_mon_thanh_pham(ma):
	"""Món đầu ra không thuộc nhóm nguyên liệu, bán thành phẩm: công thức của nó được có bao bì."""
	return bool(ma) and bool(ngoai_nhom([ma]))


def kiem_nhom_phieu(loai, du_lieu, bom_goc=None):
	"""Câu lỗi cho mã ngoài nhóm trong phiếu Đề xuất công thức, ở mọi đường ghi (lưu, gửi,
	tạo mã, duyệt). Phiếu điều chỉnh: dòng đã có trong công thức gốc giữ nguyên, chỉ xét mã mới."""
	m = ma_cua_phieu(loai, du_lieu)
	if loai == LOAI_DIEU_CHINH:
		if not m["dc"]:
			return []
		giu, mon = set(), None
		if bom_goc:
			giu = set(frappe.get_all("BOM Item", filters={"parent": bom_goc, "parenttype": "BOM"}, pluck="item_code"))
			mon = frappe.db.get_value("BOM", bom_goc, "item")
			from vagabond.hop_qua import banh_con_cua_hop
			giu |= banh_con_cua_hop(mon)
		bb = la_mon_thanh_pham(mon)
		return cau_ngoai_nhom(ngoai_nhom(m["dc"] - giu, bao_bi=bb), bb)
	return (cau_ngoai_nhom(ngoai_nhom(m["con"]), False)
		+ cau_ngoai_nhom(ngoai_nhom(m["tp"] - m["con"], bao_bi=True), True))


def chan_ngoai_nhom(loi):
	if loi:
		frappe.throw("<br>".join(loi[:8]), title="Công thức chỉ gồm nguyên liệu, bán thành phẩm")


def xep_nhieu_cach(cach, ung_vien, toi_da=8):
	"""xep_goi_y cho nhiều cách gọi một tên: mỗi mã lấy điểm cao nhất. THUẦN."""
	tot = {}
	for c in cach:
		for u in xep_goi_y(c, ung_vien, toi_da=len(ung_vien or ()) or 1):
			if u["ma"] not in tot or u["diem"] > tot[u["ma"]]["diem"]:
				tot[u["ma"]] = u
	ra = sorted(tot.values(), key=_khoa_xep)
	return ra[:toi_da]


@frappe.whitelist()
def goi_y_size_dong(dong, sizes):
	"""Gram gợi ý cho các size còn trống của một dòng (theo diện tích khuôn)."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DXCT", _kiem_lap)
	if isinstance(dong, str):
		dong = json.loads(dong or "{}")
	if isinstance(sizes, str):
		sizes = json.loads(sizes or "[]")
	return goi_y_cac_size(dong if isinstance(dong, dict) else {}, [str(x) for x in sizes or ()])


@frappe.whitelist()
def gia_ma(ma, dvt=None):
	"""Đơn giá một mã để phiếu tính giá vốn dự kiến ngay lúc chọn."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DXCT", _kiem_lap)
	if not _la_lap():
		return {"ma": ma, "don_gia": None, "dvt_kho": "", "ten": "", "chua_ct": 0}
	it = frappe.db.get_value("Item", ma, ["stock_uom", "item_name"], as_dict=True) or {}
	return {"ma": ma, "don_gia": don_gia_ma(ma, dvt), "dvt_kho": it.get("stock_uom"), "ten": it.get("item_name") or ma,
		"chua_ct": 1 if ma in ma_chua_ct([ma]) else 0}


# --------------------------------------------- Khải tạo mã và công thức nháp

def _tao_ma(nhom, ten_mat_hang, quy_cach, dvt, ton_kho, chang_ma, ten_day_du=None, cai_dat=None):
	# v992: tiền tố và số thứ tự lấy ở danh_muc, một bộ đếm cho mọi đường tạo mã.
	from vagabond import danh_muc
	tien_to = danh_muc._tien_to_khai(nhom) or TIEN_TO_MAC_DINH.get(nhom, "")
	if not frappe.db.exists("Item Group", nhom):
		frappe.throw("Chưa có nhóm hàng %s trên hệ. Tạo nhóm này trên Desk rồi bấm lại." % nhom)
	if not tien_to:
		frappe.throw("Nhóm %s chưa khai tiền tố mã (Mã master). Khai trên Desk rồi bấm lại." % nhom)
	if not frappe.db.sql("select get_lock(%s, 20)", ("vgb_ma_" + tien_to,))[0][0]:
		frappe.throw("Đang có người tạo mã cùng nhóm, bấm lại sau ít giây.")
	try:
		ma = danh_muc._ma_moi(tien_to)
		it = frappe.new_doc("Item")
		it.item_code = ma
		it.item_name = (ten_day_du or ghep_ten(ten_mat_hang, quy_cach))[:140]
		it.item_group = nhom
		it.stock_uom = dvt
		it.is_stock_item = 1 if ton_kho else 0
		it.include_item_in_manufacturing = 1
		meta = frappe.get_meta("Item")
		for f, v in (("custom_ten_mat_hang", ten_mat_hang), ("custom_quy_cach", quy_cach),
				("custom_loai_hang", "Bán thành phẩm"), ("custom_chang_btp", chang_ma)):
			if v and meta.has_field(f):
				it.set(f, v)
		cd = cai_dat or {}
		for f in ("custom_bep_phu_trach", "custom_kho_nguyen_lieu_sx"):
			if cd.get(f) and meta.has_field(f):
				it.set(f, cd[f])
		if cd.get("kho_mac_dinh"):
			it.append("item_defaults", {"company": frappe.db.get_single_value("Global Defaults", "default_company"),
				"default_warehouse": cd["kho_mac_dinh"]})
		it.insert(ignore_permissions=True)
		return it.name
	finally:
		frappe.db.sql("select release_lock(%s)", ("vgb_ma_" + tien_to,))


def _ung_vien_cap():
	"""Mọi mã BTP bánh đang dùng ở cả nhóm mới và nhóm cũ, không giới hạn số dòng."""
	return frappe.get_all("Item", filters={"disabled": 0, "item_group": ["in", [NHOM_THANH_PHAN, NHOM_CAP_CU]]},
		fields=["name as ma", "item_name as ten"], limit_page_length=0)


def _ten_banh_thanh_pham(ma_tp):
	"""Tên bánh của mã thành phẩm (ten_banh_tu_thanh_pham)."""
	if not ma_tp:
		return ""
	t = ""
	if frappe.get_meta("Item").has_field("custom_ten_mat_hang"):
		t = frappe.db.get_value("Item", ma_tp, "custom_ten_mat_hang") or ""
	return ten_banh_tu_thanh_pham(t.strip() or frappe.db.get_value("Item", ma_tp, "item_name"))


def cai_dat_cap(bep, kho_nguyen_lieu, dvt_mau):
	"""Cài đặt sản xuất cho mã cấp mới, như Khải cài tay (19/12/2026): Bếp
	Pastry, kho mặc định và kho lấy nguyên liệu là "Pastry - Nguyên liệu".
	bep: mã bếp ("pastry") đã phân giải theo món rồi theo nhóm hàng; kho chỉ
	nhận khi kho đó có thật. THUẦN."""
	cd = {}
	if dvt_mau:
		cd["dvt"] = dvt_mau
	if not bep:
		return cd
	from vagabond.kho_san_xuat import BEP
	b = BEP.get(str(bep).lower())
	if b:
		cd["custom_bep_phu_trach"] = "Bếp " + b["ten"]
	if kho_nguyen_lieu:
		cd["custom_kho_nguyen_lieu_sx"] = kho_nguyen_lieu
		cd["kho_mac_dinh"] = kho_nguyen_lieu
	return cd


def _bep_cua_thanh_pham(ma_tp):
	"""Bếp của mã thành phẩm theo đúng luật kho_san_xuat._bep_cua_mon (ô trên
	món, chưa khai thì leo nhóm hàng), Codex #878. Site chưa có ô bếp trên món
	thì chỉ leo nhóm hàng."""
	from vagabond import kho_san_xuat as ksx
	if not ma_tp:
		return None
	if frappe.get_meta("Item").has_field("custom_bep_phu_trach"):
		return ksx._bep_cua_mon(ma_tp)
	nhom = frappe.db.get_value("Item", ma_tp, "item_group")
	bep_cua, cha_cua = ksx._cay_nhom_hang()
	return ksx.bep_theo_nhom(nhom, bep_cua, cha_cua) if nhom else None


def _cai_dat_cap(ma_tp):
	"""Cài đặt cho mã cấp mới (cai_dat_cap): kho nguyên liệu của bếp đặt tên theo
	ten_kho_cua, hậu tố công ty; đơn vị chép từ mã cấp tồn kho gần nhất."""
	from vagabond import kho_san_xuat as ksx
	bep = _bep_cua_thanh_pham(ma_tp)
	kho = None
	if bep:
		cty = frappe.db.get_single_value("Global Defaults", "default_company")
		abbr = frappe.get_cached_value("Company", cty, "abbr") if cty else None
		kho = ksx.ten_kho_cua(bep, ksx.NGUYEN_LIEU, " - " + abbr if abbr else " - TV")
		if kho and not frappe.db.exists("Warehouse", {"name": kho, "is_group": 0, "disabled": 0}):
			kho = None
	dvt = None
	if frappe.get_meta("Item").has_field("custom_chang_btp"):
		mau = frappe.get_all("Item", filters={"item_group": NHOM_THANH_PHAN, "disabled": 0, "is_stock_item": 1,
			"custom_chang_btp": ["in", [CHANG_MA[CAP1], CHANG_MA[CAP2]]]},
			fields=["stock_uom"], order_by="creation desc", limit_page_length=1)
		dvt = mau[0].stock_uom if mau else None
	return cai_dat_cap(bep, kho, dvt)


def _ma_cap(cap, ten_banh, size, ma_tp, ung_vien, mot_size=False, chon=None):
	"""Mã cấp cho một size: Kế toán đã chọn tay (chon, đã kiểm ở _kiem_ma_cap) thì
	dùng mã đó; không thì dùng lại mã đã có đúng tên, không có nữa thì tạo mã mới
	đầu BTPB, cài bếp, kho như Khải. Nhiều mã cùng tên thì dừng để kế toán chọn một,
	không tự chọn. Trả (mã, đơn vị kho, có phải mã có sẵn)."""
	if chon:
		return chon, frappe.db.get_value("Item", chon, "stock_uom") or "Cái", True
	ten_tp = _ten_banh_thanh_pham(ma_tp)
	co = ma_cap_co_san(cap, (ten_banh, ten_tp), size, ung_vien, mot_size)
	if len(co) > 1:
		frappe.throw("Size %s: đã có %d mã %s cùng tên (%s). Bấm Chọn mã có sẵn ở dòng %s của size này để chọn một, "
			"hoặc tắt mã thừa trên Desk (Disabled) rồi bấm lại." % (
			size, len(co), "cấp 1" if cap == CAP1 else "cấp 2", ", ".join(co), "cấp 1" if cap == CAP1 else "cấp 2"))
	if co:
		return co[0], frappe.db.get_value("Item", co[0], "stock_uom") or "Cái", True
	ten = ten_tp or ten_banh
	ten_mh, qc = ten_cap(cap, ten, size)
	cd = _cai_dat_cap(ma_tp)
	dvt = cd.get("dvt") or "Cái"
	return _tao_ma(NHOM_CAP, ten_mh, qc, dvt, True, CHANG_MA[cap], ten_day_du_cap(cap, ten, size), cd), dvt, False


def _tao_bom(ma, so_luong, dvt, dong, chang):
	"""Công thức NHÁP cho một mã. Mã đã có bản đang dùng thì bản nháp trỏ ngược
	về nó (custom_ban_truoc) để lúc ghi sổ bản cũ tự lui về, như nút Điều chỉnh."""
	nhap = frappe.get_all("BOM", filters={"item": ma, "docstatus": 0}, pluck="name", limit_page_length=1)
	if nhap:
		frappe.throw("Mã %s đang có bản nháp công thức %s. Bỏ hoặc ghi sổ bản đó trên màn Danh mục công thức rồi bấm lại." % (ma, nhap[0]))
	_ct().chan_ngung([m for m, _sl, _u in dong])
	cu = frappe.db.get_value("BOM", {"item": ma, "is_default": 1, "docstatus": 1}, "name")
	b = frappe.new_doc("BOM")
	b.item = ma
	b.company = frappe.db.get_single_value("Global Defaults", "default_company")
	b.quantity = flt(so_luong) or 1
	b.uom = dvt or frappe.db.get_value("Item", ma, "stock_uom")
	b.currency = frappe.get_cached_value("Company", b.company, "default_currency") or "VND"
	b.rm_cost_as_per = "Valuation Rate"
	b.with_operations = 0
	if cu and b.meta.has_field("custom_ban_truoc"):
		b.custom_ban_truoc = cu
	if chang and b.meta.has_field("custom_chang"):
		b.custom_chang = chang
	if not cint(frappe.db.get_value("Item", ma, "is_stock_item")) and b.meta.has_field("is_phantom_bom"):
		# BTP thành phần không quản tồn: công thức phantom (no_phantom_chuan.py).
		b.is_phantom_bom = 1
	for m, sl, u in dong:
		r = {"item_code": m, "qty": flt(sl), "uom": u or None}
		r.update(_co_dong_ma(m))
		b.append("items", r)
	b.insert(ignore_permissions=True)
	return b.name


def _co_dong_ma(ma):
	"""Cờ nổ cho dòng mã này, đọc mã và công thức đang dùng của nó (co_dong)."""
	bom = frappe.db.get_value("BOM", {"item": ma, "is_default": 1, "is_active": 1, "docstatus": 1}, "name") or ""
	return co_dong(cint(frappe.db.get_value("Item", ma, "is_stock_item")), bom)


def _dat_co_dong(ten_bom):
	"""Trước khi ghi sổ một bản nháp của phiếu: công thức con vừa ghi sổ xong
	(thành phần mới) giờ mới có để trỏ bom_no, nên đặt lại cờ nổ từng dòng.
	ERPNext không cho bản nháp trỏ vào công thức con chưa ghi sổ."""
	b = frappe.get_doc("BOM", ten_bom)
	doi = False
	for r in b.items:
		for k, v in _co_dong_ma(r.item_code).items():
			if r.meta.has_field(k) and (r.get(k) or (0 if k != "bom_no" else "")) != v:
				r.set(k, v)
				doi = True
	if doi:
		b.save(ignore_permissions=True)


@frappe.whitelist()
def tao_nhap(name, ma_thanh_pham=None, ma_cap=None):
	"""Khải bấm Tạo mã và công thức: máy tạo mã thành phần mới, mã cấp 1, cấp 2
	từng size, rồi công thức NHÁP cho từng cấp và thành phẩm từng size. Chưa ghi
	sổ: Khải xem lại rồi bấm Ghi sổ."""
	_kiem_duyet()
	doc = _doc_khoa(name)
	if doc.loai != LOAI_MOI:
		frappe.throw("Phiếu điều chỉnh thì bấm Duyệt, không tạo mã.")
	if doc.trang_thai != TT_CHO:
		frappe.throw("Phiếu %s đang %s, không tạo lại được." % (doc.name, doc.trang_thai.lower()))
	if ma_thanh_pham is not None:
		mtp = _doc_json(ma_thanh_pham) if isinstance(ma_thanh_pham, str) else (ma_thanh_pham or {})
		doc.ma_thanh_pham = json.dumps({k: v for k, v in mtp.items() if v}, ensure_ascii=False)
	d = doc_du_lieu(doc.du_lieu)
	# 21/12: ô size máy điền tính lại theo Vào đâu đang lưu (dòng thành phẩm giữ số).
	dien_size_may(d)
	doc.du_lieu = json.dumps(d, ensure_ascii=False)
	_dat_ma_cap(doc, d, ma_cap)
	loi = kiem_phieu(doc.loai, doc.ten_banh, d) + kiem_nhom_phieu(doc.loai, d) + kiem_ct_cho_ma(d)
	mtp = _doc_json(doc.ma_thanh_pham)
	mc = doc_ma_cap(doc.get("ma_cap"), d["sizes"])
	loi += _kiem_ma_cap(mc, mtp, d)
	for s in d["sizes"]:
		if not mtp.get(s) or not frappe.db.exists("Item", mtp.get(s)):
			loi.append("Size %s: chọn mã thành phẩm (mã bán ra) cho size này." % s)
	kh = ke_hoach(d)
	ung_vien = _ung_vien_cap()
	if not loi:
		# Mã tự tìm và mã chọn tay cùng một mã ở hai size thì hai công thức đè nhau trên
		# một mã: kiểm trên mã SẼ DÙNG, không chỉ mã chọn tay (Codex #900 vòng 2).
		may = {s: {c: ma_cap_co_san(c, (doc.ten_banh, _ten_banh_thanh_pham(mtp[s])), s, ung_vien, len(kh["size"]) == 1)
			for c in (CAP1, CAP2) if n[c] and not (mc.get(s) or {}).get(c)} for s, n in kh["size"].items()}
		se = ma_cap_se_dung({s: {c: m for c, m in (mc.get(s) or {}).items() if kh["size"].get(s, {}).get(c)} for s in mc}, may)
		loi += [l for l in kiem_ma_cap_chon(se, mtp, d["dong"]) if l not in loi]
	if loi:
		frappe.throw("Chưa tạo được:<br>" + "<br>".join(loi[:8]))
	by_id = {x.get("id"): x for x in d["dong"]}
	kq = {"ma_moi": {}, "bom": [], "cap": {}, "dung_lai": []}
	# 1. Thành phần mới (theo thứ tự: cái được dùng trong công thức con tạo trước).
	for i in kh["moi"]:
		x = by_id[i]
		if x.get("ma"):
			# 21/12: mã có sẵn chưa có công thức (Khải tạo trước): công thức gắn vào đúng mã đó.
			ma = x["ma"]
			# Khoá mã rồi đọc lại: hai phiếu cùng ghi công thức cho một mã thì phiếu sau thấy
			# công thức đã có và dừng (sổ mẫu lỗi loại 1).
			frappe.db.sql("select name from `tabItem` where name=%s for update", (ma,))
			if ma not in ma_chua_ct([ma]):
				frappe.throw("%s vừa có công thức (phiếu khác vừa tạo). Mở lại phiếu, bỏ công thức con ở dòng này." % ma)
			kq.setdefault("ct_cho_ma", []).append(ma)
		else:
			ma = _tao_ma(NHOM_THANH_PHAN, "BTP " + (x.get("ten") or "").strip(), "", "Gram", False, CHANG_MA["thanh_phan"])
		kq["ma_moi"][i] = ma
		con = x.get("con") or {}
		dong = []
		for y in con.get("dong") or []:
			m = y.get("ma") or kq["ma_moi"].get(y.get("dong_id"))
			dong.append((m, _so(y.get("sl")), y.get("dvt") or (None if y.get("ma") else "Gram")))
		kq["bom"].append({"bom": _tao_bom(ma, _so(con.get("me")), "Gram", dong, CHANG_BOM["thanh_phan"]), "ma": ma, "bac": 0})

	def ma_dong(i):
		x = by_id[i]
		return x.get("ma") or kq["ma_moi"][i], x.get("dvt") if x.get("ma") else "Gram"

	# 2. Cấp 1, cấp 2 từng size, rồi thành phẩm.
	for s, n in kh["size"].items():
		kq["cap"][s] = {}
		dvt_cap = {}
		for cap, bac in ((CAP1, 1), (CAP2, 2)):
			if not n[cap]:
				continue
			ma, dvt, co_san = _ma_cap(cap, doc.ten_banh, s, mtp[s], ung_vien, len(kh["size"]) == 1, (mc.get(s) or {}).get(cap))
			if co_san:
				kq["dung_lai"].append(ma)
			kq["cap"][s][cap] = ma
			dvt_cap[cap] = dvt
			dong = []
			for k in n[cap]:
				if k[0] == "cap":
					dong.append((kq["cap"][s][k[1]], 1, dvt_cap[k[1]]))
				else:
					m, u = ma_dong(k[1])
					dong.append((m, k[2], u))
			kq["bom"].append({"bom": _tao_bom(ma, 1, dvt, dong, CHANG_BOM[cap]), "ma": ma, "bac": bac})
		dong = []
		for k in n["tp"]:
			if k[0] == "cap":
				dong.append((kq["cap"][s][k[1]], 1, dvt_cap[k[1]]))
			else:
				m, u = ma_dong(k[1])
				dong.append((m, k[2], u))
		tp = mtp[s]
		kq["bom"].append({"bom": _tao_bom(tp, 1, frappe.db.get_value("Item", tp, "stock_uom"), dong, CHANG_BOM["tp"]), "ma": tp, "bac": 3})
	doc.ket_qua = json.dumps(kq, ensure_ascii=False)
	doc.trang_thai = TT_DA_TAO
	doc.nguoi_duyet = frappe.session.user
	_luu_doc(doc)
	return _cho_man(doc)


@frappe.whitelist()
def ghi_so_tat_ca(name):
	"""Ghi sổ mọi bản nháp phiếu đã tạo, từ dưới lên (thành phần, cấp 1, cấp 2,
	thành phẩm) để giá vốn cấp trên tính từ cấp dưới đã chốt. Bấm lại sau một
	lần hỏng thì bỏ qua bản đã ghi sổ, chỉ ghi tiếp phần còn lại."""
	_kiem_duyet()
	doc = _doc_khoa(name)
	if doc.trang_thai != TT_DA_TAO:
		frappe.throw("Phiếu %s đang %s." % (doc.name, doc.trang_thai.lower()))
	kq = _doc_json(doc.ket_qua)
	ct = _ct()
	for b in sorted(kq.get("bom") or [], key=lambda x: cint(x.get("bac"))):
		# ghi_so của cong_thuc tự commit, nhả khoá phiếu: khoá từng bản công
		# thức rồi mới đọc trạng thái, để lượt bấm thứ hai chờ rồi bỏ qua bản đã ghi.
		ds = cint((frappe.db.sql("select docstatus from `tabBOM` where name=%s for update", b["bom"]) or [[2]])[0][0])
		if ds == 1:
			continue
		if ds != 0:
			frappe.throw("Bản %s không còn là nháp (đã bỏ hoặc huỷ). Tạo lại phiếu mới." % b["bom"])
		_dat_co_dong(b["bom"])
		ct.ghi_so(b["bom"])
		frappe.get_doc("BOM", b["bom"]).add_comment("Comment", "Từ phiếu đề xuất %s của %s, %s duyệt." % (
			doc.name, _ten(doc.nguoi_de_xuat), _ten(frappe.session.user)))
	doc = _doc_khoa(name)
	doc.trang_thai = TT_XONG
	_luu_doc(doc)
	frappe.db.commit()
	return _cho_man(doc)


@frappe.whitelist()
def duyet_dieu_chinh(name):
	"""Khải duyệt phiếu điều chỉnh: ra phiên bản mới từ công thức gốc với các dòng
	bếp đề xuất, ghi sổ ngay; lịch sử ghi người đề xuất, người duyệt, lý do."""
	_kiem_duyet()
	doc = _doc_khoa(name)
	if doc.loai != LOAI_DIEU_CHINH:
		frappe.throw("Phiếu công thức mới thì bấm Tạo mã và công thức.")
	if doc.trang_thai != TT_CHO:
		frappe.throw("Phiếu %s đang %s, không duyệt được." % (doc.name, doc.trang_thai.lower()))
	d = doc_du_lieu(doc.du_lieu)
	loi = kiem_phieu(doc.loai, doc.ten_banh, d, doc.bom_goc) + kiem_nhom_phieu(doc.loai, d, doc.bom_goc)
	frappe.db.sql("select name from `tabBOM` where name=%s for update", doc.bom_goc)
	cu = frappe.get_doc("BOM", doc.bom_goc)
	if cint(cu.docstatus) != 1 or not cint(cu.is_default):
		loi.append("Công thức %s không còn là bản đang dùng. Lập phiếu mới từ bản đang dùng." % cu.name)
	bang = doi_chieu([{"ma": i.item_code, "sl": i.qty} for i in cu.items],
		[{"ma": x.get("ma"), "sl": _so((x.get("gram") or {}).get(""))} for x in d["dong"]])
	me_moi = me_moi_dc(d, cu.quantity)
	if not co_thay_doi(bang) and abs(me_moi - flt(cu.quantity)) < 1e-9:
		loi.append("Phiếu không đổi dòng nào so với công thức đang dùng.")
	if loi:
		frappe.throw("Chưa duyệt được:<br>" + "<br>".join(loi[:8]))
	dvt_cu = {i.item_code: i.uom for i in cu.items}
	dong = [(x["ma"], _so((x.get("gram") or {}).get("")), x.get("dvt") or dvt_cu.get(x["ma"])) for x in d["dong"]]
	ten_bom = _tao_bom(cu.item, me_moi, cu.uom, dong, cu.get("custom_chang"))
	_ct().ghi_so(ten_bom)
	frappe.get_doc("BOM", ten_bom).add_comment("Comment", "Điều chỉnh theo phiếu %s. Đề xuất: %s. Duyệt: %s. Lý do: %s" % (
		doc.name, _ten(doc.nguoi_de_xuat), _ten(frappe.session.user), doc.ly_do or "không ghi"))
	doc = _doc_khoa(name)
	doc.ket_qua = json.dumps({"bom": [{"bom": ten_bom, "ma": cu.item, "bac": 3}]}, ensure_ascii=False)
	doc.trang_thai = TT_XONG
	doc.nguoi_duyet = frappe.session.user
	_luu_doc(doc)
	frappe.db.commit()
	return _cho_man(doc)


def viec(vai):
	"""Dòng Việc cần làm: Khải thấy phiếu Chờ Kế toán và Đã tạo nháp (chưa ghi sổ);
	người đề xuất thấy phiếu của mình bị Trả lại bếp."""
	la_duyet = bool(_ct()._vai_ghi_so() & set(vai or ()))
	from vagabond import viec_tu_dong as vtd
	# Lọc ngay trong câu đọc (không lọc sau LIMIT): phiếu bị trả của chính người
	# xem, cộng phiếu chờ Khải nếu người xem là Khải.
	loc = [{"trang_thai": TT_TRA, "nguoi_de_xuat": frappe.session.user}]
	if la_duyet:
		loc.append({"trang_thai": ["in", [TT_CHO, TT_DA_TAO]]})
	dong = []
	for f in loc:
		dong += frappe.get_all(DT, filters=f, fields=["name", "loai", "ten_banh", "trang_thai", "nguoi_de_xuat", "modified"],
			order_by="modified asc", limit_page_length=0)
	ra = []
	for r in sorted(dong, key=lambda r: str(r.modified)):
		if not ma_viec(r.trang_thai, la_duyet, r.nguoi_de_xuat == frappe.session.user):
			continue
		ra.append(vtd.dong_viec("de_xuat_ct", r.name, r.trang_thai,
			"%s: %s · %s" % (r.loai, r.ten_banh or "", _ten(r.nguoi_de_xuat)), str(r.modified)[:10], False))
	return ra


def gia_von_bom(b):
	"""Giá vốn một công thức cho màn Danh mục công thức: tổng chi phí ERPNext đã
	tính trên công thức (một nguồn), giá bán của mã, và dòng chưa có giá."""
	ban = _gia_ban(b.item)
	von = flt(b.total_cost)
	q = flt(b.quantity) or 1
	mot = von / q if q else von
	thieu = [i.item_name or i.item_code for i in (b.items or []) if flt(i.rate) <= 0]
	return {"tong": round(von), "mot": round(mot), "ban": ban, "ty_le": ty_le(mot, ban), "thieu": thieu, "dvt": b.uom}


def _cong_ty_doc_them():
	if _la_lap():
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _phieu_doc(cong_ty):
	# Phiếu chưa có company: cần cả người lập một công ty và BOM gốc cùng công ty.
	# Phiếu mới chưa có BOM gốc chưa đủ căn cứ phân công ty, không suy từ người lập.
	nguoi = {}
	for e in frappe.get_all("Employee", filters={"status": "Active"}, fields=["user_id", "company"], limit_page_length=0):
		if e.user_id:
			nguoi.setdefault(e.user_id, set()).add(e.company)
	users = [u for u, cs in nguoi.items() if cs == {cong_ty}]
	ds = frappe.get_all(DT, filters={"nguoi_de_xuat": ["in", users or [""]]}, fields=["name", "bom_goc"], limit_page_length=0)
	return [d.name for d in ds if d.bom_goc and frappe.db.exists("BOM", {"name": d.bom_goc, "company": cong_ty})]


def _kiem_phieu_doc(name, cong_ty):
	if name not in _phieu_doc(cong_ty):
		frappe.throw("Phiếu không thuộc công ty đang xem.", frappe.PermissionError)


def _du_lieu_chi_doc(du_lieu):
	d = doc_du_lieu(du_lieu)
	def dong(x):
		ra = {k: x.get(k) for k in ("id", "ma", "ten", "dvt", "dich", "ct_cho_ma", "bao_bi")}
		ra["gram"] = {s: _so((x.get("gram") or {}).get(s)) for s in [""] + d["sizes"]}
		if isinstance(x.get("con"), dict):
			con = x["con"]
			ra["con"] = {"me": _so(con.get("me")), "dong": [{"ma": y.get("ma"), "ten": y.get("ten"), "sl": _so(y.get("sl")), "dvt": y.get("dvt")} for y in con.get("dong") or [] if isinstance(y, dict)]}
		return ra
	ra = {"sizes": d["sizes"], "dong": [dong(x) for x in d["dong"]]}
	if "me" in d:
		ra["me"] = d["me"]
	return ra


def _cho_man_doc(doc):
	from vagabond.tra_ton import _url_anh_doc
	return {"name": doc.name, "loai": doc.loai, "ten_banh": doc.ten_banh or "", "trang_thai": doc.trang_thai,
		"du_lieu": _du_lieu_chi_doc(doc.du_lieu), "bom_goc": doc.bom_goc or "", "ly_do": "", "ghi_chu_khai": "",
		"nguoi_de_xuat": "", "ten_nguoi_de_xuat": "", "ket_qua": {}, "gia": {}, "thieu_gia": [],
		"anh_so": [_url_anh_doc("vagabond.de_xuat_cong_thuc.tai_anh", name=doc.name, vi_tri=i) for i, u in enumerate(_ds_json(doc.get("anh_so"))) if u],
		"ai_trang_thai": doc.get("ai_trang_thai") or "", "ai_loi": "", "chi_doc": 1,
		"quyen": {"sua": 0, "duyet": 0}}


@frappe.whitelist()
def tai_anh(name, vi_tri=0):
	from vagabond.quyen_vao import kiem_doc_o, cach_mo_tep
	kiem_doc_o("DXCT", _kiem_lap)
	cong_ty = _cong_ty_doc_them()
	if cong_ty is not None:
		_kiem_phieu_doc(name, cong_ty)
	doc = frappe.get_doc(DT, name)
	if cong_ty is None and not _la_duyet() and doc.nguoi_de_xuat != frappe.session.user:
		frappe.throw("Phiếu này của người khác.", frappe.PermissionError)
	anh = _ds_json(doc.get("anh_so"))
	i = cint(vi_tri)
	if i < 0 or i >= len(anh):
		frappe.throw("Ảnh không thuộc phiếu đang xem.", frappe.PermissionError)
	ten = frappe.db.get_value("File", {"file_url": anh[i], "attached_to_doctype": DT, "attached_to_name": name}, "name")
	if not ten:
		frappe.throw("Ảnh không gắn với phiếu đang xem.", frappe.PermissionError)
	f = frappe.get_doc("File", ten)
	if f.attached_to_doctype != DT or f.attached_to_name != name or f.file_url != anh[i]:
		frappe.throw("Ảnh không gắn với phiếu đang xem.", frappe.PermissionError)
	frappe.local.response.update({"filename": f.file_name, "filecontent": f.get_content(), "type": "download", "display_content_as": cach_mo_tep(f.file_name)})
