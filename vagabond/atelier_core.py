# -*- coding: utf-8 -*-
"""Vagabond Atelier Core: nhân viên tự tạo app cá nhân bằng tiếng Việt (#825).

Anh Việt giao 17/12/2026: nhân viên tự tạo và chỉnh app cá nhân bằng tiếng Việt
ngay trong ERP, thử Thu mua trước. Ví dụ trong issue (dữ liệu giả):

    "So giá bơ Échiré cho 48 kg, tính cả phí giao. Báo tôi khi giá giảm hơn 5%."
    rồi sửa bằng lời: "Đổi thành 60 kg, chỉ lấy báo giá còn hạn".

Luật của lõi (tiêu chí PR trong #825):
- Câu người dùng chỉ được đọc thành CẤU HÌNH theo danh sách thành phần được
  phép (loại app, nguồn, phép tính, mốc, ngưỡng). Không có đường nào biến câu
  thành mã hay SQL để chạy. Mọi cấu hình, kể cả cấu hình máy khách gửi lên, đi
  qua `kiem_cau_hinh` ở máy chủ trước khi lưu hay chạy.
- Máy đọc câu bằng luật cố định ngay trong hệ thống (`doc_cau`), không gửi câu
  hay dữ liệu ra AI bên ngoài. Câu mơ hồ hoặc thiếu thì máy hỏi lại.
- Câu đòi làm việc ngoài phạm vi (đặt hàng, gửi tin, ghi sổ, sửa giá, xoá...)
  bị từ chối: Atelier chỉ đọc nghiệp vụ và chỉ lưu cấu hình cá nhân.

Tệp này THUẦN: không import frappe. Phần đọc dữ liệu và tính tiền của Thu mua ở
vagabond/atelier_thu_mua.py, cửa máy chủ (quyền, hạn mức, nhật ký, công tắc,
lịch cảnh báo) ở vagabond/atelier.py. Ca kiểm: khung/kiem_thu/thu_atelier_889.py.
"""

import hashlib
import json
import re
import unicodedata

PHAN_HE = {
	"thu_mua": {"ten": "Thu mua"},
	# v941: App AI của mọi bộ phận (anh Việt 22/12/2026). Quyền: mọi tài khoản nội bộ (atelier.duoc_phan_he).
	"chung": {"ten": "Mọi bộ phận"},
}

# Nguồn đọc được (chỉ đọc). Thêm nguồn mới: thêm ở đây và ở bộ đọc của phân hệ.
NGUON = {
	"bao_gia_xac_nhan": "Báo giá nhà cung cấp đã gửi",
	"bao_gia_tham_khao": "Báo giá nhà cung cấp nháp (giá tham khảo)",
	"gia_dang_mua": "Giá đang mua (Bảng giá nhập)",
}

MOC = {
	"gia_dang_mua": "Giá đang mua (Bảng giá nhập)",
	"gia_luc_luu": "Giá lúc lưu app",
	"so_cu_the": "Giá bạn đặt",
}

CHIEU = {"giam": "giảm", "tang": "tăng", "ca_hai": "đổi"}
VAT = {"truoc_vat": "So trước VAT", "sau_vat": "So sau VAT"}

# v899: tìm nhà cung cấp sỉ trên mạng. Loại bên bán; ban_le chỉ để nhận ra và loại, mặc định không lấy.
LOAI_BEN = {
	"nhap_khau": "Nhà nhập khẩu",
	"phan_phoi": "Nhà phân phối sỉ",
	"hang": "Hãng sản xuất",
	"ban_le": "Cửa hàng bán lẻ",
}
BEN_MAC_DINH = ["nhap_khau", "phan_phoi", "hang"]
# Khu vực chọn từ danh sách cố định: chữ này đi ra ngoài trong câu hỏi AI, không nhận chữ tự do.
KHU_VUC = {
	"hcm": "TP Hồ Chí Minh",
	"ha_noi": "Hà Nội",
	"da_nang": "Đà Nẵng",
	"toan_quoc": "Toàn quốc",
}
KHU_MAC_DINH = "hcm"

# Mỗi loại app là một bộ thành phần cố định: nguồn nào được đọc, mốc nào được
# so. Tạo app mới là chọn và điền thành phần, không viết mã mới.
LOAI = {
	"so_gia": {
		"ten": "So giá nhà cung cấp",
		"phan_he": "thu_mua",
		"nguon": ("bao_gia_xac_nhan", "bao_gia_tham_khao"),
		"moc": ("gia_dang_mua", "gia_luc_luu", "so_cu_the"),
		"mac_dinh": {"nguon": ["bao_gia_xac_nhan", "bao_gia_tham_khao"], "chi_con_han": False,
			"phi_giao": False, "vat": "truoc_vat", "moc": "gia_dang_mua", "nguong": None,
			"chieu": "giam", "canh_bao": False},
	},
	"theo_doi_gia": {
		"ten": "Theo dõi giá một mặt hàng",
		"phan_he": "thu_mua",
		"nguon": ("bao_gia_xac_nhan", "bao_gia_tham_khao", "gia_dang_mua"),
		"moc": ("gia_luc_luu", "so_cu_the"),
		"mac_dinh": {"nguon": ["bao_gia_xac_nhan", "gia_dang_mua"], "chi_con_han": True,
			"phi_giao": False, "vat": "truoc_vat", "moc": "gia_luc_luu", "nguong": None,
			"chieu": "giam", "canh_bao": False},
	},
}

KHOA = ("phan_he", "loai", "ten", "mat_hang", "mat_hang_ten", "so_luong", "don_vi", "nguon",
	"chi_con_han", "phi_giao", "vat", "moc", "moc_gia", "moc_don_vi", "moc_ngay", "nguong",
	"chieu", "canh_bao", "tim_ben", "tim_khu_vuc")

DAI_TEN = 60
DAI_CAU = 400
SO_LUONG_TRAN = 1000000
NGUONG_TRAN = 90

# Câu đòi làm việc ngoài phạm vi. Atelier chỉ đọc và so sánh.
_NGOAI_PHAM_VI = (
	(r"\b(dat hang|len don|tao don|chot don|dat mua|mua luon|mua ngay|tao (?:yeu cau|de nghi)|lap (?:don|phieu))\b",
		"đặt hàng hay lập chứng từ"),
	(r"\b(gui (?:email|mail|zalo|tin|cho|bao gia|nha cung cap)|nhan tin|goi dien|email cho|zalo cho)\b",
		"gửi tin ra ngoài"),
	(r"\b(ghi so|thanh toan|chuyen tien|tra tien|chi tien|duyet)\b", "ghi sổ, thanh toán hay duyệt"),
	(r"\b(sua gia|cap nhat gia|doi gia ban|dat gia|ghi gia|khai gia|xoa|huy (?:don|phieu|bao gia))\b",
		"sửa hay xoá dữ liệu"),
	(r"(\bselect\b.+\bfrom\b|\b(?:drop|delete|update|insert)\b\s+\w+|<\s*script|\bimport\b|\beval\b|\bexec\b|\{\{|\$\{)",
		"chạy mã hay câu lệnh"),
)

_DON_VI = {
	"kg": "Kg", "kilo": "Kg", "kilogam": "Kg", "ki lo": "Kg", "can": "Kg",
	"g": "Gram", "gr": "Gram", "gram": "Gram", "gam": "Gram",
	"l": "Lít", "lit": "Lít", "ml": "Ml",
	"thung": "Thùng", "hop": "Hộp", "bao": "Bao", "cai": "Cái", "chai": "Chai", "goi": "Gói",
	"tui": "Túi", "lon": "Lon", "hu": "Hũ", "khay": "Khay", "qua": "Quả", "trung": "Quả",
}
# Quy đổi vật lý khi món chưa khai đơn vị đó: {đơn vị: (đơn vị gốc, hệ số)}.
QUY_DOI_VAT_LY = {"kg": ("gram", 1000.0), "lit": ("ml", 1000.0)}

_MAU_DON_VI = r"(kilogam|kilo|kg|gram|gam|gr|g|lit|ml|l|thung|hop|bao|cai|chai|goi|tui|lon|hu|khay|qua|trung)"
# Số phải đứng riêng: số dính sau chữ (mã như a3f9d, b12g trong tên mặt hàng) là một phần của chữ,
# không phải giá hay số lượng (bench #848 lượt 2).
_MAU_SO = r"(?<!\w)(\d+(?:[.,]\d+)*)"
_MAU_TIEN = re.compile(_MAU_SO + r"\s*(trieu|tr|nghin|ngan|k|dong|vnd|d)\b(?:\s*(?:/|moi|mot|1)\s*" + _MAU_DON_VI + r"\b)?")
_MAU_SL = re.compile(_MAU_SO + r"\s*" + _MAU_DON_VI + r"\b")
_MAU_PT = re.compile(r"(?<!\w)(\d+(?:[.,]\d+)?)\s*(?:%|phan tram)")
_KET_THUC_MAT_HANG = re.compile(
	r"(\s(?:cho|voi|tu|tinh|bao|chi|va|khi|de|neu|so voi|trong|tai|o|lay|gom|kem|truoc|sau|duoi|tren|thoi|re nhat|giua|o dau|cac nha|nha cung cap|ncc)(?=\s|$)"
	r"|\s\d[\d.,]*\s*(?:" + _MAU_DON_VI[1:-1] + r"|%|k|d|dong|nghin|trieu)\b|[,;:!?\n(]|\.\s|\.$|$)")


# ------------------------------------------------------------------ chữ


def bo_dau(s):
	"""Chữ thường, bỏ dấu tiếng Việt, GIỮ ĐÚNG độ dài của chuỗi NFC (một ký tự ra
	một ký tự), để vị trí tìm trên chuỗi bỏ dấu cắt được chuỗi gốc. THUẦN."""
	ra = []
	for c in unicodedata.normalize("NFC", str(s or "")):
		if c in "đĐ":
			ra.append("d")
			continue
		g = unicodedata.normalize("NFD", c)
		g = "".join(x for x in g if not unicodedata.combining(x))
		ra.append((g or c)[:1].lower() if g else c.lower())
	return "".join(ra)


def so_vn(s):
	"""'48' 48.0, '48,5' 48.5, '1.000' 1000.0, '2.5' 2.5. Hỏng thì None. THUẦN."""
	s = str(s or "").strip()
	if not s:
		return None
	if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
		s = s.replace(".", "")
	elif re.fullmatch(r"\d{1,3}(?:,\d{3}){2,}", s):
		s = s.replace(",", "")
	else:
		s = s.replace(",", ".")
		if s.count(".") > 1:
			return None
	try:
		return float(s)
	except ValueError:
		return None


def don_vi_chuan(tu):
	"""Chữ đơn vị người gõ (đã bỏ dấu) -> tên đơn vị trên hệ thống. THUẦN."""
	return _DON_VI.get(bo_dau(tu).strip(), "")


def _xoa_doan(s, m):
	return s[:m.start()] + " " * (m.end() - m.start()) + s[m.end():]


# ------------------------------------------------------------------ đọc câu


def ngoai_pham_vi(cau):
	"""Chữ mô tả việc ngoài phạm vi nếu câu đòi làm, không thì ''. THUẦN."""
	t = " " + bo_dau(cau) + " "
	for mau, ten in _NGOAI_PHAM_VI:
		if re.search(mau, t):
			return ten
	return ""


def _cat_mat_hang(goc, kd, sau):
	"""Cắt cụm tên mặt hàng đứng sau vị trí `sau` trên chuỗi bỏ dấu `kd`."""
	m = _KET_THUC_MAT_HANG.search(kd, sau)
	den = m.start() if m else len(kd)
	# v899: phần cuối đã đọc và xoá (khu vực, loại bên bán) không thuộc tên mặt hàng.
	den = sau + len(kd[sau:den].rstrip())
	ten = goc[sau:den].strip(" -:,.")
	for dau in ("cua ", "mat hang ", "mon "):
		if bo_dau(ten).startswith(dau):
			ten = ten[len(dau):].strip()
	return ten.strip()


def doc_cau(cau, cu=None):
	"""Đọc câu tiếng Việt thành phần cấu hình ĐỔI so với `cu`. THUẦN.

	Trả {"doi": {khoá: giá trị}, "mat_hang_chu": cụm tên mặt hàng hoặc "",
	"hoi_lai": [câu hỏi], "tu_choi": lý do hoặc ""}. Chỉ điền những khoá trong
	KHOA; mọi giá trị còn phải qua kiem_cau_hinh."""
	goc = unicodedata.normalize("NFC", str(cau or "")).strip()
	ra = {"doi": {}, "mat_hang_chu": "", "hoi_lai": [], "tu_choi": ""}
	if not goc:
		ra["hoi_lai"].append("Bạn mô tả app muốn tạo, ví dụ: So giá bơ cho 48 kg, tính cả phí giao.")
		return ra
	if len(goc) > DAI_CAU:
		ra["tu_choi"] = "Câu dài quá %d ký tự. Bạn viết gọn lại một hai câu." % DAI_CAU
		return ra
	ngoai = ngoai_pham_vi(goc)
	if ngoai:
		ra["tu_choi"] = ("Vagabond Atelier chỉ đọc và so sánh dữ liệu, không %s. "
			"Việc đó làm ở màn nghiệp vụ của nó." % ngoai)
		return ra
	cu = cu or {}
	kd = bo_dau(goc)
	doi = ra["doi"]

	# Loại app.
	if re.search(r"\btheo doi\b", kd):
		doi["loai"] = "theo_doi_gia"
	elif re.search(r"\b(so gia|so sanh|re nhat|nha cung cap nao|ncc nao)\b", kd):
		doi["loai"] = "so_gia"
	elif not cu.get("loai") and re.search(r"\b(gia|bao gia|nha cung cap|ncc)\b", kd):
		# v898 (anh Việt thử 18/12): câu nói tới giá hay nhà cung cấp mà không nói "so giá"
		# thì hiểu là so giá, khỏi hỏi lại loại app. Chỉ khi chưa có loại, không đổi loại app đang sửa.
		doi["loai"] = "so_gia"

	# Tên.
	m = re.search(r"\b(?:dat ten(?: la)?|ten app(?: la)?|goi la|doi ten(?: thanh)?)\s+", kd)
	if m:
		e = re.search(r"[,.;\n]", kd[m.end():])
		den = m.end() + e.start() if e else len(kd)
		ten = goc[m.end():den].strip(" \"'")
		if ten:
			doi["ten"] = ten[:DAI_TEN]
		kd = kd[:m.start()] + " " * (den - m.start()) + kd[den:]

	# v899: loại bên bán và khu vực tìm trên mạng ("chỉ tìm nhà nhập khẩu", "bỏ bán lẻ", "tìm ở Hà Nội").
	# Đọc trước mặt hàng và xoá cụm đã đọc, để "nhà nhập khẩu" không bị hiểu là tên mặt hàng.
	kd = _doc_tieu_chi_tim(kd, cu, doi, ra)

	# Mặt hàng.
	m = (re.search(r"\b(?:doi mat hang(?: thanh| sang)?|doi sang|chuyen sang|thay bang)\s+", kd)
		or re.search(r"\bso sanh gia(?: cua)?\s+", kd) or re.search(r"\bso gia(?: cua)?\s+", kd)
		or re.search(r"\btheo doi gia(?: cua)?\s+", kd) or re.search(r"\btheo doi\s+", kd)
		or (None if cu.get("mat_hang") else re.search(r"\b(?:tim(?: gia)?(?: cua)?|(?<!dang )(?<!dang )mua(?! hien tai)|mat hang(?: la)?)\s+(?!\d)",
			re.sub(r"\b(?:gia )?(?:hien )?dang mua\b|\bgia mua hien tai\b", lambda x: " " * len(x.group(0)), kd))))
	if m:
		ten = _cat_mat_hang(goc, kd, m.end())
		if ten and bo_dau(ten) not in ("nha cung cap", "gia"):
			ra["mat_hang_chu"] = ten

	# Tiền (đọc trước số lượng để "250k/kg" không thành 250 kg).
	tien = None
	for mt in list(_MAU_TIEN.finditer(kd)):
		v = so_vn(mt.group(1))
		if v is None:
			continue
		hs = {"trieu": 1e6, "tr": 1e6, "nghin": 1e3, "ngan": 1e3, "k": 1e3}.get(mt.group(2), 1.0)
		tien = (v * hs, don_vi_chuan(mt.group(3)) if mt.group(3) else "")
		kd = _xoa_doan(kd, mt)

	# Phần trăm và chiều.
	pt = None
	for mp in list(_MAU_PT.finditer(kd)):
		pt = so_vn(mp.group(1))
		truoc = re.sub(r"\btheo doi\b", " ", kd[max(0, mp.start() - 40):mp.start()])
		if re.search(r"\b(giam|re hon|xuong|ha)\b", truoc):
			doi["chieu"] = "giam"
		elif re.search(r"\b(tang|dat hon|len)\b", truoc):
			doi["chieu"] = "tang"
		elif re.search(r"\b(doi|thay doi|bien dong|chenh|lech)\b", truoc):
			doi["chieu"] = "ca_hai"
		kd = _xoa_doan(kd, mp)
	if pt is not None:
		doi["nguong"] = pt
		doi["canh_bao"] = True
		if "chieu" not in doi and not cu.get("chieu"):
			ra["hoi_lai"].append("Báo khi giá giảm hay tăng quá %s%%?" % _so_gon(pt))

	# Mốc so sánh.
	if re.search(r"\bso voi (?:gia )?(?:dang mua|hien dang mua|nhap|mua hien tai)\b", kd):
		doi["moc"] = "gia_dang_mua"
	elif re.search(r"\bso voi (?:gia )?(?:hom nay|hien tai|luc nay|bay gio|luc luu)\b", kd):
		doi["moc"] = "gia_luc_luu"
	if tien is not None and tien[0] > 0:
		doi["moc"] = "so_cu_the"
		doi["moc_gia"] = tien[0]
		doi["moc_don_vi"] = tien[1] or cu.get("don_vi") or ""
		if re.search(r"\b(duoi|thap hon|xuong duoi|re hon)\b", kd):
			doi["chieu"] = "giam"
		elif re.search(r"\b(tren|cao hon|vuot|dat hon)\b", kd):
			doi["chieu"] = "tang"
		if pt is None:
			doi["nguong"] = 0.0
			doi["canh_bao"] = True

	# Số lượng.
	for ms in _MAU_SL.finditer(kd):
		v = so_vn(ms.group(1))
		if v is not None:
			doi["so_luong"] = v
			doi["don_vi"] = don_vi_chuan(ms.group(2))
			break

	# VAT, phí giao, hạn, nguồn, cảnh báo.
	if re.search(r"\b(truoc vat|chua (?:gom |tinh )?vat|khong (?:gom |tinh )?vat)\b", kd):
		doi["vat"] = "truoc_vat"
	elif re.search(r"\b(sau vat|gom (?:ca )?vat|ca vat|co vat|da (?:gom )?vat|tinh vat)\b", kd):
		doi["vat"] = "sau_vat"
	if re.search(r"\b(khong (?:tinh|gom|can) (?:ca )?phi|bo phi (?:giao|ship)|chua (?:tinh|gom) phi)\b", kd):
		doi["phi_giao"] = False
	elif re.search(r"\b(phi giao|phi ship|phi van chuyen|tien ship|tien xe|cuoc giao|cuoc xe)\b", kd):
		doi["phi_giao"] = True
	if re.search(r"\b(ke ca (?:bao gia )?het han|ca bao gia het han|ca het han|lay ca het han)\b", kd):
		doi["chi_con_han"] = False
	elif re.search(r"\b(con han|con hieu luc)\b", kd):
		doi["chi_con_han"] = True
	nguon = list(cu.get("nguon") or [])
	nguon_doi = False
	if re.search(r"\b(chi (?:lay )?(?:bao gia )?(?:da )?(?:xac nhan|chinh thuc|da gui))\b", kd):
		nguon, nguon_doi = ["bao_gia_xac_nhan"], True
	if re.search(r"\b(bo|khong lay|khong can) (?:gia )?tham khao\b|\bbo bao gia nhap\b", kd):
		nguon, nguon_doi = [x for x in (nguon or ["bao_gia_xac_nhan"]) if x != "bao_gia_tham_khao"], True
	elif re.search(r"\b(ca|them|lay ca) (?:gia tham khao|bao gia nhap)\b", kd):
		nguon = (nguon or ["bao_gia_xac_nhan"]) + ["bao_gia_tham_khao"]
		nguon_doi = True
	if re.search(r"\b(bo|khong lay) (?:gia )?dang mua\b", kd):
		nguon, nguon_doi = [x for x in (nguon or []) if x != "gia_dang_mua"], True
	elif re.search(r"\b(ca|them) gia dang mua\b", kd):
		nguon, nguon_doi = (nguon or []) + ["gia_dang_mua"], True
	if nguon_doi:
		doi["nguon"] = list(dict.fromkeys(nguon))
	if re.search(r"\b(tat canh bao|khong can bao|bo canh bao|dung bao|thoi bao)\b", kd):
		doi["canh_bao"] = False
	if not ra["mat_hang_chu"] and not cu.get("mat_hang"):
		# Codex #859: cụm chỉ nguồn giá hay mốc ("bỏ giá đang mua", "thêm giá tham khảo") không phải tên mặt hàng.
		kd2 = _MAU_CUM_NGUON.sub(lambda x: " " * len(x.group(0)), kd)
		ra["mat_hang_chu"] = cum_mat_hang_con_lai(goc, kd2)
	return ra


_MAU_BEN = re.compile(r"\b(?:(?:cac|nhung) )?(?:"
	r"(?P<nhap_khau>nha nhap khau|ben nhap khau|cong ty nhap khau|nhap khau)"
	r"|(?P<phan_phoi>(?:nha phan phoi|ben phan phoi|phan phoi|dai ly)(?: si)?|nha si|ben si|ban si|mua si|nguon si)"
	r"|(?P<hang>hang san xuat|nha san xuat|nha may|chinh hang)"
	r"|(?P<ban_le>cua hang ban le|ban le|cua hang|sieu thi|san thuong mai dien tu|san tmdt|shop)"
	r")\b")
_MAU_BEN_TRUOC = re.compile(r"(?:\b(?P<bo>bo|khong lay|khong tim|khong can|tru|loai|dung tim|dung lay)"
	r"|\b(?P<chi>chi)|\b(?P<them>them|lay ca|tim ca|tim them|ca))"
	r"(?:\s+(?:tim|lay|kiem|tim kiem|can))?(?:\s+(?:o|cua|tu))?\s*$")
_MAU_KHU = re.compile(r"\b(?:(?:tim |chi tim )?(?:o|tai|khu vuc|quanh|trong|vung) )?"
	r"(?:(?P<hcm>tp hcm|tp\.? ho chi minh|thanh pho ho chi minh|ho chi minh|hcm|sai gon)"
	r"|(?P<ha_noi>ha noi)|(?P<da_nang>da nang)|(?P<toan_quoc>toan quoc|ca nuoc|khap viet nam|toan viet nam))\b")


def _doc_tieu_chi_tim(kd, cu, doi, ra):
	"""v899: đọc loại bên bán và khu vực tìm trên mạng, ghi vào doi, trả kd đã xoá cụm đã đọc. THUẦN.

	"chỉ tìm X (và Y)" đặt đúng X, Y; "bỏ X", "không lấy X" bớt X; "thêm X", "tìm cả X" thêm X;
	câu chỉ nêu X (vd. "tìm nhà nhập khẩu và nhà phân phối") đặt đúng những bên đã nêu."""
	cu_ben = [x for x in (cu.get("tim_ben") or BEN_MAC_DINH) if x in LOAI_BEN]
	dat, them, bo, co_chi = [], [], [], False
	tim = list(_MAU_BEN.finditer(kd))
	che = []
	for m in tim:
		loai = next(k for k in LOAI_BEN if m.group(k))
		truoc = _MAU_BEN_TRUOC.search(kd[max(0, m.start() - 30):m.start()])
		dau = m.start()
		if truoc:
			dau = m.start() - (len(kd[max(0, m.start() - 30):m.start()]) - truoc.start())
		if truoc and truoc.group("bo"):
			bo.append(loai)
		elif truoc and truoc.group("chi"):
			co_chi = True
			dat.append(loai)
		elif truoc and truoc.group("them"):
			them.append(loai)
		else:
			dat.append(loai)
		che.append((dau, m.end()))
	for a, b in che:
		kd = kd[:a] + " " * (b - a) + kd[b:]
	if tim:
		if co_chi or (dat and not them and not bo):
			ben = list(dict.fromkeys(dat))
		else:
			ben = list(dict.fromkeys([x for x in cu_ben + dat + them if x not in bo]))
		if not ben:
			ra["hoi_lai"].append("Bỏ hết loại bên bán thì không còn gì để tìm. Bạn muốn tìm nhà nhập khẩu, nhà phân phối sỉ hay hãng sản xuất?")
		else:
			doi["tim_ben"] = ben
	mk = None
	for mk in _MAU_KHU.finditer(kd):
		doi["tim_khu_vuc"] = next(k for k in KHU_VUC if mk.group(k))
	if mk is not None:
		kd = _MAU_KHU.sub(lambda x: " " * len(x.group(0)), kd)
	return kd


# Chữ không phải tên mặt hàng: từ khoá của câu lệnh, từ đệm, đơn vị (bỏ dấu).
_TU_LENH = set((
	"so gia sanh re nhat nha cung cap ncc nao theo doi tim mua mat hang la cho toi minh anh chi giup "
	"thoi nhe nha a oi lay xem voi cac nhung tinh ca phi giao ship bao khi giam tang hon duoi tren va cua "
	"app tao mot de vat truoc sau con han het tham khao xac nhan dang hien tai ngay hom nay moc canh "
	"trong o tu den ten dat gom theo muon vao nguon da roi nua doi thanh sang chuyen thay dau can hay hoac nen lam the nhu nao dum giup bang thi duoc "
	"kilogam kilo kg gram gam gr g lit ml l thung hop cai chai goi tui lon hu khay qua trung k d dong nghin trieu"
).split())


_MAU_CUM_NGUON = re.compile(r"\b(?:(?:bo|them|ca|lay ca|khong lay|khong can|chi lay)\s+)?(?:gia |bao gia )?(?:hien )?"
	r"(?:dang mua|mua hien tai|tham khao|nhap|xac nhan|chinh thuc|da gui)\b")
_SO_RIENG = re.compile(r"\d[\d.,]*(?:" + _MAU_DON_VI[1:-1] + r"|%|k)?")


def cum_mat_hang_con_lai(goc, kd):
	"""v898: câu không có cụm "so giá X", "theo dõi X" (vd. "Chỉ tìm whipping thôi", "whipping rẻ nhất")
	thì lấy cụm chữ dài nhất còn lại sau khi bỏ từ lệnh, từ đệm, số và đơn vị làm tên mặt hàng
	để máy tìm trong danh mục. Một tới năm tiếng; số đứng riêng (48, 48kg, 5%) không tính,
	mã dính chữ trong tên (a3f9d) vẫn giữ. THUẦN."""
	if len(goc) != len(kd):
		return ""
	cum, tot = [], []
	for m in re.finditer(r"[^\s,.;:!?()\"']+", kd):
		w = m.group(0)
		if w in _TU_LENH or _SO_RIENG.fullmatch(w):
			if len(cum) > len(tot):
				tot = cum
			cum = []
			continue
		cum.append(m)
	if len(cum) > len(tot):
		tot = cum
	if not tot or len(tot) > 5:
		return ""
	return goc[tot[0].start():tot[-1].end()].strip()


def _so_gon(v):
	if v is None:
		return ""
	v = float(v)
	return ("%d" % v) if v == int(v) else ("%s" % round(v, 2)).replace(".", ",")


# ------------------------------------------------------------------ cấu hình


def mac_dinh(loai, phan_he="thu_mua"):
	"""Cấu hình đầy đủ mặc định của một loại app. THUẦN."""
	l = LOAI.get(loai)
	if not l:
		return {}
	ch = {k: None for k in KHOA}
	ch.update(json.loads(json.dumps(l["mac_dinh"])))
	ch.update({"phan_he": phan_he, "loai": loai})
	return ch


def gop(cu, doi):
	"""Ghép phần đổi vào cấu hình cũ. Đổi loại thì lấy mặc định của loại mới,
	giữ mặt hàng, số lượng, tên. THUẦN."""
	cu = dict(cu or {})
	loai = (doi or {}).get("loai") or cu.get("loai")
	if not loai:
		return dict(cu, **(doi or {}))
	if loai != cu.get("loai"):
		moi = mac_dinh(loai, cu.get("phan_he") or "thu_mua")
		for k in ("mat_hang", "mat_hang_ten", "so_luong", "don_vi", "ten", "nguong", "chieu", "canh_bao",
				"phi_giao", "vat", "chi_con_han", "tim_ben", "tim_khu_vuc"):
			if cu.get(k) is not None and k in cu:
				moi[k] = cu[k]
		if cu.get("moc") in LOAI[loai]["moc"]:
			for k in ("moc", "moc_gia", "moc_don_vi", "moc_ngay"):
				moi[k] = cu.get(k)
		cu = moi
	ra = dict(cu)
	for k, v in (doi or {}).items():
		ra[k] = v
	if (doi or {}).get("moc") and doi.get("moc") != "so_cu_the" and "moc_gia" not in doi:
		ra["moc_gia"] = None
		ra["moc_don_vi"] = None
	return ra


def _co_bool(v):
	if isinstance(v, bool):
		return v
	if v in (0, 1, "0", "1"):
		return bool(int(v))
	return None


def _so(v):
	if v is None or isinstance(v, bool):
		return None
	try:
		f = float(v)
	except (TypeError, ValueError):
		return None
	if f != f or f in (float("inf"), float("-inf")):
		return None
	return f


def kiem_cau_hinh(ch):
	"""Cửa DUY NHẤT cho cấu hình trước khi lưu hay chạy. THUẦN.

	Trả (cấu hình đã chuẩn, [lỗi]). Khoá lạ, giá trị ngoài danh sách được phép,
	kiểu sai đều là lỗi: máy khách gửi gì lên cũng không lọt qua được."""
	loi = []
	if not isinstance(ch, dict):
		return {}, ["Cấu hình không đúng dạng."]
	la = sorted(k for k in ch if k not in KHOA)
	if la:
		loi.append("Thành phần không được phép: %s." % ", ".join(str(x)[:30] for x in la[:5]))
	loai = ch.get("loai")
	if loai not in LOAI:
		return {}, loi + ["Loại app không có trong danh sách được phép."]
	l = LOAI[loai]
	ph = ch.get("phan_he") or l["phan_he"]
	if ph not in PHAN_HE or ph != l["phan_he"]:
		loi.append("Phân hệ không đúng với loại app.")
	ra = mac_dinh(loai, ph)

	ten = re.sub(r"\s+", " ", str(ch.get("ten") or "")).strip()
	if not ten or len(ten) > DAI_TEN or re.search(r"[<>{}]", ten):
		loi.append("Tên app từ 1 tới %d ký tự, không có ký tự < > { }." % DAI_TEN)
	ra["ten"] = ten[:DAI_TEN]

	mh = str(ch.get("mat_hang") or "").strip()
	if not mh or len(mh) > 140:
		loi.append("Chưa chọn mặt hàng.")
	ra["mat_hang"] = mh
	ra["mat_hang_ten"] = str(ch.get("mat_hang_ten") or mh)[:140]

	sl = _so(ch.get("so_luong"))
	if ch.get("so_luong") is not None and sl is None:
		loi.append("Số lượng phải là một con số.")
	if sl is not None and not (0 < sl <= SO_LUONG_TRAN):
		loi.append("Số lượng phải lớn hơn 0 và không quá %d." % SO_LUONG_TRAN)
	if loai == "so_gia" and sl is None:
		loi.append("App so giá cần số lượng cần mua.")
	ra["so_luong"] = sl
	dv = str(ch.get("don_vi") or "").strip()
	if sl is not None and (not dv or len(dv) > 40):
		loi.append("Số lượng cần đơn vị.")
	ra["don_vi"] = dv[:40] or None

	nguon = ch.get("nguon")
	if not isinstance(nguon, (list, tuple)) or not nguon:
		loi.append("Chưa chọn nguồn dữ liệu.")
		nguon = []
	sai = [str(x)[:30] for x in nguon if x not in l["nguon"]]
	if sai:
		loi.append("Nguồn không được phép cho loại app này: %s." % ", ".join(sai))
	ra["nguon"] = [x for x in dict.fromkeys(nguon) if x in l["nguon"]]
	if loai == "so_gia" and not any(x.startswith("bao_gia") for x in ra["nguon"]):
		loi.append("App so giá cần ít nhất một loại báo giá nhà cung cấp.")

	for k in ("chi_con_han", "phi_giao", "canh_bao"):
		v = ch.get(k)
		if v is None:
			continue
		b = _co_bool(v)
		if b is None:
			loi.append("Ô %s chỉ nhận có hoặc không." % k)
		else:
			ra[k] = b
	vat = ch.get("vat")
	if vat is not None:
		if vat not in VAT:
			loi.append("Cách tính VAT không được phép.")
		else:
			ra["vat"] = vat
	chieu = ch.get("chieu")
	if chieu is not None:
		if chieu not in CHIEU:
			loi.append("Chiều cảnh báo không được phép.")
		else:
			ra["chieu"] = chieu

	moc = ch.get("moc") or ra["moc"]
	if moc not in l["moc"]:
		loi.append("Mốc so sánh không được phép cho loại app này.")
	ra["moc"] = moc
	mg = _so(ch.get("moc_gia"))
	if ch.get("moc_gia") is not None and (mg is None or mg <= 0):
		loi.append("Giá mốc phải lớn hơn 0.")
		mg = None
	ra["moc_gia"] = mg
	ra["moc_don_vi"] = (str(ch.get("moc_don_vi") or "").strip()[:40] or None) if mg is not None else None
	ra["moc_ngay"] = (str(ch.get("moc_ngay") or "")[:10] or None) if mg is not None else None
	if moc == "so_cu_the" and mg is None:
		loi.append("Mốc là giá bạn đặt nhưng chưa có số tiền.")
	if moc == "so_cu_the" and mg is not None and not ra["moc_don_vi"]:
		loi.append("Giá bạn đặt cần đơn vị, ví dụ 250.000 đ/kg.")

	ng = ch.get("nguong")
	if ng is not None:
		f = _so(ng)
		if f is None or f < 0 or f > NGUONG_TRAN:
			loi.append("Ngưỡng cảnh báo từ 0 tới %d%%." % NGUONG_TRAN)
		elif f == 0 and moc != "so_cu_the":
			loi.append("Ngưỡng 0%% chỉ dùng khi so với giá bạn đặt.")
		else:
			ra["nguong"] = f
	if ra["canh_bao"] and ra["nguong"] is None:
		loi.append("Bật cảnh báo cần ngưỡng, ví dụ: báo khi giá giảm hơn 5%.")

	# v899: tiêu chí tìm trên mạng. Cấu hình cũ chưa có thì để None (đọc theo mặc định).
	tb = ch.get("tim_ben")
	if tb is not None:
		if not isinstance(tb, (list, tuple)) or not tb or any(x not in LOAI_BEN for x in tb):
			loi.append("Loại bên bán cần tìm không được phép.")
		else:
			ra["tim_ben"] = list(dict.fromkeys(tb))
	kv = ch.get("tim_khu_vuc")
	if kv is not None:
		if kv not in KHU_VUC:
			loi.append("Khu vực tìm không có trong danh sách.")
		else:
			ra["tim_khu_vuc"] = kv
	return ra, loi


def tieu_chi_tim(ch):
	"""(loại bên, khu vực) đã chuẩn để tìm trên mạng. Cấu hình cũ chưa có thì mặc định. THUẦN."""
	ben = [x for x in (ch or {}).get("tim_ben") or [] if x in LOAI_BEN]
	if not ben:
		ben = list(BEN_MAC_DINH)
	khu = (ch or {}).get("tim_khu_vuc")
	if khu not in KHU_VUC:
		khu = KHU_MAC_DINH
	return list(dict.fromkeys(ben)), khu


def mo_ta_tieu_chi(ch):
	"""Một dòng chữ tiêu chí tìm trên mạng. THUẦN."""
	ben, khu = tieu_chi_tim(ch)
	chu = ", ".join(LOAI_BEN[x].lower() if i else LOAI_BEN[x] for i, x in enumerate(ben))
	chu += "; " + KHU_VUC[khu]
	if "ban_le" not in ben:
		chu += "; không lấy cửa hàng bán lẻ, sàn thương mại điện tử"
	return chu


def hoi_lai(ch, loi=None):
	"""Câu hỏi lại cho người dùng từ cấu hình còn thiếu. THUẦN."""
	ra = []
	if not ch.get("loai"):
		ra.append("Bạn muốn so giá nhiều nhà cung cấp, hay theo dõi giá một mặt hàng?")
		return ra
	if not ch.get("mat_hang"):
		ra.append("Mặt hàng nào? Bạn gõ tên mặt hàng hoặc chọn trong danh mục.")
	if ch.get("loai") == "so_gia" and ch.get("so_luong") is None:
		ra.append("Cần mua bao nhiêu, đơn vị gì? Ví dụ: 48 kg.")
	if ch.get("canh_bao") and ch.get("nguong") is None:
		ra.append("Báo khi giá đổi bao nhiêu phần trăm?")
	if ch.get("moc") == "so_cu_the" and ch.get("moc_gia") is None:
		ra.append("Giá mốc là bao nhiêu, mỗi đơn vị gì? Ví dụ: 250.000 đ/kg.")
	return ra


def ten_mac_dinh(ch):
	l = LOAI.get(ch.get("loai") or "", {})
	mh = ch.get("mat_hang_ten") or ch.get("mat_hang") or ""
	if ch.get("loai") == "so_gia":
		return ("So giá " + mh)[:DAI_TEN]
	if ch.get("loai") == "theo_doi_gia":
		return ("Theo dõi giá " + mh)[:DAI_TEN]
	return l.get("ten", "")


def tien(v):
	"""18240000 -> '18.240.000 đ'. THUẦN."""
	if v is None:
		return ""
	return "{:,.0f}".format(round(float(v))).replace(",", ".") + " đ"


def mo_ta(ch):
	"""Các dòng xem trước: [(nhãn, giá trị)]. Đủ tên, nguồn, quyền, quy cách,
	VAT, phí giao, mốc và ngưỡng như #825 yêu cầu. THUẦN."""
	l = LOAI.get(ch.get("loai") or "", {})
	ra = [("Tên app", ch.get("ten") or ""), ("Loại", l.get("ten", ""))]
	ra.append(("Mặt hàng", ch.get("mat_hang_ten") or "Chưa chọn"))
	if ch.get("so_luong") is not None:
		ra.append(("Số lượng", "%s %s" % (_so_gon(ch["so_luong"]), ch.get("don_vi") or "")))
	ra.append(("Nguồn", "; ".join(NGUON[x] for x in ch.get("nguon") or [] if x in NGUON) or "Chưa chọn"))
	ra.append(("Hạn báo giá", "Chỉ báo giá còn hạn" if ch.get("chi_con_han") else "Gồm cả báo giá hết hạn, có ghi hết hạn"))
	ra.append(("Quy cách", "Quy về đơn vị kho, làm tròn lên theo gói của từng báo giá"))
	ra.append(("VAT", VAT.get(ch.get("vat") or "truoc_vat")))
	ra.append(("Phí giao", "Cộng phí giao trong báo giá; báo giá chưa có phí giao thì không xếp hạng"
		if ch.get("phi_giao") else "Không cộng phí giao"))
	moc = ch.get("moc")
	chu_moc = MOC.get(moc or "", "")
	if moc == "so_cu_the" and ch.get("moc_gia") is not None:
		chu_moc += ": %s/%s" % (tien(ch["moc_gia"]), ch.get("moc_don_vi") or "")
	if moc == "gia_luc_luu" and ch.get("moc_gia") is not None:
		chu_moc += " (%s/%s, %s)" % (tien(ch["moc_gia"]), ch.get("moc_don_vi") or "", ch.get("moc_ngay") or "")
	ra.append(("Mốc so sánh", chu_moc))
	if ch.get("canh_bao") and ch.get("nguong") is not None:
		if moc == "so_cu_the" and not ch["nguong"]:
			chu = "Báo khi giá %s mốc" % ("xuống dưới" if ch.get("chieu") == "giam" else "lên trên" if ch.get("chieu") == "tang" else "khác")
		else:
			chu = "Báo khi giá %s hơn %s%% so với mốc" % (CHIEU.get(ch.get("chieu") or "giam"), _so_gon(ch["nguong"]))
		ra.append(("Cảnh báo", chu + ". Chỉ báo bạn trong hệ thống, dữ liệu giữ nguyên thì không báo lại"))
	else:
		ra.append(("Cảnh báo", "Tắt"))
	ra.append(("Tìm trên mạng", mo_ta_tieu_chi(ch)))
	ra.append(("Quyền", "Chỉ bạn xem và sửa. Chỉ đọc dữ liệu Thu mua theo quyền của bạn; "
		"không đặt hàng, không ghi sổ. Tìm trên mạng chỉ gửi tên mặt hàng và khu vực ra ngoài; "
		"email xin báo giá chỉ đi khi bạn bấm Gửi"))
	return ra


def thay_doi(cu, moi):
	"""Danh sách 'Nhãn: cũ → mới' giữa hai cấu hình. THUẦN."""
	a, b = dict(mo_ta(cu or {})), mo_ta(moi or {})
	ra = []
	for nhan, v in b:
		if nhan == "Quyền":
			continue
		if a.get(nhan) != v:
			ra.append("%s: %s → %s" % (nhan, a.get(nhan) or "chưa có", v))
	return ra


# ------------------------------------------------------------------ cảnh báo


def phan_tram_giam(moc, hien):
	"""(mốc - hiện) / mốc * 100, làm tròn 6 số lẻ. None nếu thiếu. THUẦN."""
	moc, hien = _so(moc), _so(hien)
	if moc is None or hien is None or moc <= 0:
		return None
	return round((moc - hien) / moc * 100.0, 6)


def vuot_nguong(moc, hien, chieu, nguong):
	"""Có vượt ngưỡng không. "Giảm hơn 5%" là lớn hơn 5, đúng 5% chưa báo. THUẦN."""
	g = phan_tram_giam(moc, hien)
	ng = _so(nguong)
	if g is None or ng is None:
		return False
	if chieu == "tang":
		return -g > ng
	if chieu == "ca_hai":
		return abs(g) > ng
	return g > ng


def dau_canh_bao(*phan):
	"""Dấu của một lần báo: cùng dữ liệu thì cùng dấu, nên không báo lặp. THUẦN."""
	return hashlib.sha1(json.dumps(phan, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")).hexdigest()[:20]


def con_luot(da_dung, toi_da):
	"""Còn được dùng thêm không. toi_da None là không giới hạn; 0 là chặn. THUẦN."""
	if toi_da is None:
		return True
	return int(da_dung or 0) < int(toi_da)


# ------------------------------------------------------------------ trợ lý ở mọi màn (v900)

# Câu xin TẠO app nói rõ: "tạo app", "làm một ứng dụng", "dựng app".
_MAU_XIN_APP = re.compile(r"\b(?:tao|lam|dung|lap|mo)\s+(?:(?:cho\s+(?:toi|minh)\s+)?(?:mot|1|cai)\s+)?(?:app|ung dung)\b")
# Câu nói việc app làm được (so giá, theo dõi giá) mà không cần chữ "tạo app".
_MAU_VIEC_APP = re.compile(r"\b(?:so gia|so sanh gia|theo doi gia|bao toi khi gia|bao khi gia|re nhat|nha cung cap nao|ncc nao)\b")
# Câu xin app có nói tới giá hay nhà cung cấp: hai loại app Atelier làm được ở đợt 1.
_MAU_GIA = re.compile(r"\b(?:gia|bao gia|nha cung cap|ncc)\b")
# Câu hỏi cách dùng app: để trợ lý hướng dẫn trả lời, không mở màn tạo app.
_MAU_HOI_CACH = re.compile(r"\b(?:cach|lam sao|lam the nao|o dau|huong dan|la gi|tai sao|vi sao|nhu the nao|the nao|co duoc khong|duoc khong)\b")


def la_cau_tao_app(cau):
	"""Câu gõ hay nói vào trợ lý có phải xin tạo app không. THUẦN.

	Đúng khi câu nói rõ "tạo app", hoặc nói thẳng việc app làm được (so giá, theo dõi giá,
	báo khi giá...) mà không phải câu hỏi cách dùng. "Cách tạo app thế nào?" là câu hỏi,
	để trợ lý hướng dẫn trả lời."""
	kd = bo_dau(unicodedata.normalize("NFC", str(cau or ""))).strip()
	if not kd or len(kd) > DAI_CAU:
		return False
	if _MAU_HOI_CACH.search(kd) or kd.endswith("?"):
		return False
	return bool(_MAU_VIEC_APP.search(kd) or (_MAU_XIN_APP.search(kd) and _MAU_GIA.search(kd)))


# Xin app tự canh, tự nhắc theo giờ ("mỗi sáng báo tôi...", "nhắc tôi khi..."): loại app này chưa có ở đợt 1.
_MAU_XIN_TU_NHAC = re.compile(r"\b(?:moi (?:sang|ngay|tuan|toi|chieu|thang)|(?:bao|nhac) (?:cho )?(?:toi|minh|chung toi)|tu (?:dong )?(?:bao|nhac|canh))\b")


def xin_app_chua_co(cau):
	"""Câu xin một app tự canh, tự nhắc mà Atelier chưa làm được (không phải so giá, theo dõi giá).
	Trợ lý nói thật là loại này chưa có, không đưa sang hướng dẫn dùng app. THUẦN."""
	kd = bo_dau(unicodedata.normalize("NFC", str(cau or ""))).strip()
	if not kd or la_cau_tao_app(cau) or _MAU_HOI_CACH.search(kd) or kd.endswith("?"):
		return False
	return bool(_MAU_XIN_TU_NHAC.search(kd) or _MAU_XIN_APP.search(kd))


def bo_chu_tao_app(cau):
	"""Bỏ cụm "Tạo app" ở đầu câu để màn tạo app hiện câu gọn. THUẦN."""
	goc = unicodedata.normalize("NFC", str(cau or "")).strip()
	kd = bo_dau(goc)
	m = re.match(r"\s*(?:(?:hay|giup|giup toi|nho)\s+)?" + _MAU_XIN_APP.pattern[2:] + r"\s*(?:de\s+)?[:,-]?\s*", kd)
	if not m or len(goc) != len(kd):
		return goc
	con = goc[m.end():].strip()
	return (con[:1].upper() + con[1:]) if con else goc


# Câu gợi ý ở ô App > Gợi ý: bấm là mở màn tạo app với câu này, người dùng chọn mặt hàng rồi lưu.
GOI_Y = (
	{"phan_he": "thu_mua", "loai": "so_gia", "ten": "So giá bơ lạt",
		"cau": "So giá bơ lạt giữa các nhà cung cấp cho 48 kg, tính cả phí giao",
		"mo_ta": "Bên nào rẻ nhất khi mua đủ số cần, có phí giao và số gói tối thiểu."},
	{"phan_he": "thu_mua", "loai": "theo_doi_gia", "ten": "Theo dõi giá whipping cream",
		"cau": "Theo dõi giá whipping cream, báo tôi khi giá tăng hơn 5%",
		"mo_ta": "Giá mới so với giá đang mua, vượt ngưỡng thì báo vào Việc cần làm."},
	{"phan_he": "thu_mua", "loai": "so_gia", "ten": "So giá bột mì",
		"cau": "So giá bột mì giữa các nhà cung cấp, chỉ lấy báo giá còn hạn",
		"mo_ta": "Chỉ so báo giá còn hạn, bỏ báo giá đã hết hạn."},
	{"phan_he": "thu_mua", "loai": "theo_doi_gia", "ten": "Theo dõi giá socola",
		"cau": "Theo dõi giá socola đen, báo khi giá giảm hơn 5% so với giá đang mua",
		"mo_ta": "Giá giảm thì biết ngay để mua thêm."},
	# v917: App AI tự do (anh Việt chọn 19/12). Câu không gắn mặt hàng nên đi màn App AI, không đòi chọn mặt hàng.
	# v941: App AI thuộc phân hệ chung (mọi bộ phận), thêm gợi ý cho Marketing, Sales, Kho.
	{"phan_he": "chung", "loai": "app_ai", "ten": "Caption món bán chạy",
		"cau": "Mỗi thứ Hai viết 3 caption Instagram cho 3 món bán chạy nhất tuần qua, theo giọng văn Vagabond",
		"mo_ta": "AI đọc giọng văn, món đang bán và doanh số rồi viết bài, bạn bấm Chép để đăng."},
	{"phan_he": "chung", "loai": "app_ai", "ten": "Món bán chạy, món bán ít",
		"cau": "Mỗi sáng tóm tắt món bán chạy và món bán ít trong 7 ngày qua, gợi ý món nên mời khách hôm nay",
		"mo_ta": "Doanh số gộp theo món, không có tên khách."},
	{"phan_he": "chung", "loai": "app_ai", "ten": "Nguyên liệu sắp hết",
		"cau": "Mỗi sáng liệt kê nguyên liệu tồn kho thấp, sắp hết hàng",
		"mo_ta": "AI đọc tồn kho từng kho, kết quả là bản nháp để Kho và Thu mua xem."},
	{"phan_he": "chung", "loai": "app_ai", "ten": "Nguồn trái cây theo mùa",
		"cau": "Đầu mỗi tháng tìm nguồn trái cây theo mùa ở TP HCM và Đà Lạt cho tiệm bánh, so với nhà cung cấp đang mua",
		"mo_ta": "AI tìm trên mạng rồi đối chiếu nhà cung cấp trong danh mục, kết quả là bản nháp."},
)


def goi_y(cac_phan_he):
	"""Câu gợi ý cho các phân hệ người này dùng được. THUẦN."""
	ph = set(cac_phan_he or ())
	return [dict(g) for g in GOI_Y if g["phan_he"] in ph]
