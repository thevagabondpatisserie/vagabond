"""Onboard nhân viên mới (v699, nhân sự đợt 1a, issue #632).

Anh Việt 28/11/2026: sau phỏng vấn, Kế toán đang nhắn tay 8 mục cho Phòng Nhân sự
(đơn vị dịch vụ nhân sự bên ngoài) qua Zalo. Luồng anh duyệt (PR #628, tài liệu
docs/nhan-su/de-xuat-chuyen-ipos-hrm-11-2026.md mục 8):

1. Quản lý tuyển dụng bấm "Đề xuất onboard" ngay dưới tên ứng viên. Thông tin điền
   sẵn từ hồ sơ ứng viên và vị trí tuyển; quản lý thấy và nhập được lương.
2. Kế toán hoặc giám đốc duyệt trong Việc cần làm, một người là đủ. Trả lại phải ghi
   lý do.
3. Duyệt xong mới có nút "Gửi Phòng Nhân sự": email tới địa chỉ trong Cài đặt nhân sự
   và một việc trong Việc cần làm của tài khoản Phòng Nhân sự.
4. Phòng Nhân sự bấm "Duyệt onboard" hoặc "Trả lại". Chưa có tài khoản Phòng Nhân sự
   thì Kế toán hoặc giám đốc ghi nhận thay theo email Phòng Nhân sự trả lời.

Một mốc kích hoạt duy nhất là lúc Phòng Nhân sự duyệt (Codex #628): khi đó ứng viên
chuyển sang Đã nhận việc. Tạo hồ sơ Nhân viên và mời người mới hoàn thiện hồ sơ là
đợt 1b, sẽ gắn vào đúng chỗ `_sau_khi_pns_duyet`.

Phần THUẦN ở trên (không chạm Frappe) để ca kiểm khung chạy tay không; phần chạm hệ
ở dưới dòng "phần chạm Frappe".
"""

import calendar
import json
import re
from datetime import date, datetime

DT = "Vagabond Onboard"
DT_NK = "Vagabond Onboard Nhat Ky"
DT_CD = "Vagabond Cai Dat Nhan Su"
UV = "Vagabond Ung Vien"
VT = "Vagabond Vi Tri Tuyen"

NHAP = "Nháp"
CHO_DUYET = "Chờ duyệt"
TRA_LAI = "Trả lại"
DA_DUYET = "Đã duyệt"
DA_GUI = "Đã gửi Phòng Nhân sự"
PNS_DUYET = "Phòng Nhân sự đã duyệt"
TRANG_THAI = (NHAP, CHO_DUYET, TRA_LAI, DA_DUYET, DA_GUI, PNS_DUYET)

# Ứng viên ở hai bước này mới đề xuất onboard được (tài liệu mục 8).
UV_DUOC_DE_XUAT = ("Đề nghị nhận việc", "Đã nhận việc")
UV_NHAN_VIEC = "Đã nhận việc"
# Người đã nhận việc TRƯỚC ngày có tính năng này đã được báo Phòng Nhân sự bằng tin
# nhắn tay: không gắn nhãn đỏ "Chưa đề xuất" cho họ (sổ mẫu lỗi loại 5, dữ liệu cũ).
# Nút mở phiếu vẫn có trên trang chi tiết nếu cần lập.
MOC_ONBOARD = "2026-11-29"

VAI_PNS = "VGB - Phòng Nhân sự"
# Cùng tập vai kế toán và giám đốc của Việc cần làm (viec_can_lam.VAI_KE_TOAN,
# VAI_GIAM_DOC_SIET). Không gồm "Accounts User" thường: duyệt lương là việc của
# kế toán phụ trách và giám đốc.
VAI_DUYET = {"Accounts Manager", "AP Kiểm soát (FIN)", "Giám đốc", "AP Giám đốc", "System Manager"}

# Mặc định của Cài đặt nhân sự, nhóm Onboard (tài liệu mục 8). Ô để trống (None) mới
# lấy mặc định; 0 là giá trị người dùng chọn.
MAC_DINH = {
	"ty_le_thu_viec": 85.0,
	"thang_thu_viec": 2,
	"dong_gui_ke_toan": 1,
	"tieu_de_email": "Onboard nhân viên mới: {ho_ten}, bắt đầu {ngay_bat_dau}",
	"loi_mo_dau": "Kính gửi Phòng Nhân sự, The Vagabond Pâtisserie gửi thông tin nhân viên mới như sau:",
}

# Các ô vào email. Đổi một ô trong số này sau khi đã duyệt thì phiếu về Chờ duyệt.
O_KHOA = ("ho_ten", "sdt", "email", "bo_phan", "truong_bo_phan", "noi_lam", "hinh_thuc", "phan_loai",
	"ngay_bat_dau", "cach_tinh_luong", "luong_chinh_thuc", "luong_gio",
	"ten_phu_cap", "phu_cap", "ty_le_thu_viec", "thang_thu_viec", "thoi_han_hd",
	"chuc_danh", "gio_chuan_tuan", "ngay_nghi")
TEN_O = {
	"ho_ten": "Họ và tên", "sdt": "Số điện thoại", "email": "Email", "bo_phan": "Bộ phận",
	"truong_bo_phan": "Trưởng bộ phận", "ngay_bat_dau": "Ngày bắt đầu tính lương",
	"luong_chinh_thuc": "Lương chính thức", "ten_phu_cap": "Tên phụ cấp", "phu_cap": "Phụ cấp",
	"ty_le_thu_viec": "Lương thử việc", "thang_thu_viec": "Thời gian thử việc",
	"noi_lam": "Nơi làm", "hinh_thuc": "Hình thức làm việc", "phan_loai": "Phân loại nhân viên",
	"cach_tinh_luong": "Cách tính lương", "luong_gio": "Lương giờ", "thoi_han_hd": "Thời hạn hợp đồng",
	"chuc_danh": "Chức danh", "gio_chuan_tuan": "Giờ chuẩn một tuần", "ngay_nghi": "Ngày nghỉ trong tuần",
}

# v888 (#793, anh Việt chốt 17/12/2026): bốn câu Phòng Nhân sự từng hỏi lại.
# 1. Chức danh là ô gõ. 2. Giờ chuẩn theo bộ phận, có bộ phận không nghỉ thứ 7: phiếu ghi giờ
# một tuần và ngày nghỉ, phiếu mới điền sẵn theo phiếu gần nhất của cùng bộ phận.
# 3. Ký hợp đồng lao động thì đóng bảo hiểm xã hội từ tháng đầu của hợp đồng.
# 4. Thực tập sinh ký thoả thuận thực tập (không phải hợp đồng lao động, không đóng BHXH).
# Bộ luật Lao động 2019 Điều 105: giờ làm bình thường không quá 48 giờ một tuần.
NGAY_NGHI = ("Nghỉ thứ 7 và CN", "Nghỉ chủ nhật", "Nghỉ xoay ca")
GIO_TUAN_TOI_DA = 48
# Phiếu đã qua người duyệt mới làm mẫu giờ chuẩn cho bộ phận (_lich_cac_bo_phan).
TT_LAM_MAU_LICH = ("Đã duyệt", "Đã gửi Phòng Nhân sự", "Phòng Nhân sự đã duyệt")
THUC_TAP = "Thực tập"

# v824 (anh Việt 15/12/2026): Phòng Nhân sự phải hỏi lại "ký hợp đồng bao lâu" và "không thử việc
# mà lương thử việc 85%". Phiếu ghi thời hạn hợp đồng lao động; không thử việc thì lương 100%.
# Bộ luật Lao động 2019: Điều 20 hợp đồng xác định thời hạn tối đa 36 tháng; Điều 26 lương thử
# việc ít nhất 85% lương của công việc đó.
KHONG_XD = "Không xác định thời hạn"
THOI_HAN_HD = ("1 tháng", "3 tháng", "6 tháng", "12 tháng", "24 tháng", "36 tháng", KHONG_XD)
TY_LE_TV_TOI_THIEU = 85

# v728 (anh Việt 07/12/2026): cách tính lương, hình thức làm việc, phân loại nhân viên.
THEO_THANG, THEO_GIO = "Theo tháng", "Theo giờ"
CACH_TINH_LUONG = (THEO_THANG, THEO_GIO)
HINH_THUC_LAM = ("Toàn thời gian", "Bán thời gian", "Thời vụ")
PHAN_LOAI = ("Chính thức", "Thực tập")
TOI_DA_LUONG_GIO = 10000000

RE_EMAIL = re.compile(r"^[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+$")
TOI_DA_LUONG = 1000000000


def _so(v):
	if v is None or v == "":
		return None
	try:
		return float(v)
	except (TypeError, ValueError):
		return "loi"


def _ngay(v):
	if not v:
		return None
	if isinstance(v, datetime):
		return v.date()
	if isinstance(v, date):
		return v
	try:
		return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
	except ValueError:
		return None


def lay_cai_dat(tho):
	"""THUẦN: cài đặt đã điền, ô chưa điền (None) lấy mặc định. 0 và chuỗi rỗng giữ
	nguyên vì là giá trị người dùng đã chọn (quy ước "is None")."""
	tho = tho or {}
	ra = {}
	for k, md in MAC_DINH.items():
		v = tho.get(k)
		ra[k] = md if v is None else v
	ra["email_phong_nhan_su"] = tach_email(tho.get("email_phong_nhan_su"))[0]
	ra["tai_khoan_phong_nhan_su"] = str(tho.get("tai_khoan_phong_nhan_su") or "").strip()
	# v787 (anh Việt chốt 11/12/2026, kế hoạch #731 phần 5): Phòng Nhân sự bên ngoài chỉ nhận dữ
	# liệu. Giữ tài khoản để xem, công tắc "Phòng Nhân sự duyệt trên app" mặc định TẮT: tắt thì Kế
	# toán hoặc giám đốc làm các bước duyệt, ghi nhận (onboard, hồ sơ, thử việc). Ô chưa lưu (None)
	# là tắt. pns_duyet là NGUỒN DUY NHẤT cho "ai làm bước của Phòng Nhân sự" ở mọi mô đun.
	v = tho.get("pns_thao_tac")
	ra["pns_thao_tac"] = 0 if v is None or str(v).strip() in ("", "0", "False", "false") else 1
	ra["pns_duyet"] = bool(ra["tai_khoan_phong_nhan_su"]) and bool(ra["pns_thao_tac"])
	return ra


SO_CAI_DAT = ("ty_le_thu_viec", "thang_thu_viec", "dong_gui_ke_toan")
# v701: các ô số của nhóm Hồ sơ nhân sự (ho_so_nhan_su.MAC_DINH), cùng luật da_cai.
SO_CAI_DAT_HS = ("nen_canh_dai", "nen_kb", "nhac_truoc_ngay", "giu_giay_to_ngay", "nhac_het_han_ngay")
# v702: ô số của nhóm Thử việc (thu_viec.MAC_DINH), cùng luật da_cai.
SO_CAI_DAT_TV = ("nhac_danh_gia_tv",)


def doc_cai_dat(cap):
	"""THUẦN: đọc các dòng (ô, giá trị) của tabSingles Cài đặt nhân sự.

	Bench v699 bắt: lúc migrate, Frappe có thể ghi sẵn 0 cho ô số của doctype Single,
	nên "0" trong tabSingles KHÔNG chắc là người dùng chọn. Ô `da_cai` (JSON) ghi đúng
	các ô người dùng đã lưu qua màn Cài đặt nhân sự; ô số không có trong đó là chưa
	điền (None, lấy mặc định), kể cả khi tabSingles đang có 0."""
	ra = {}
	for k, v in cap or ():
		ra[k] = v
	try:
		da = set(json.loads(ra.get("da_cai") or "[]"))
	except ValueError:
		da = set()
	for k in SO_CAI_DAT + SO_CAI_DAT_HS + SO_CAI_DAT_TV:
		v = ra.get(k)
		if k not in da or v in (None, ""):
			ra[k] = None
		elif k == "ty_le_thu_viec":
			ra[k] = float(v)
		else:
			ra[k] = int(float(v))
	for k in ("tieu_de_email", "loi_mo_dau", "muc_ho_so", "muc_han_tu", "tieu_chi_tv"):
		if ra.get(k) == "":
			ra[k] = None
	return ra


def tach_email(s):
	"""THUẦN: tách danh sách email (phẩy, chấm phẩy, xuống dòng). Trả (hợp lệ, sai)."""
	ok, sai = [], []
	for x in re.split(r"[,;\n\s]+", str(s or "")):
		x = x.strip().lower()
		if not x:
			continue
		(ok if RE_EMAIL.match(x) else sai).append(x)
	da = []
	for x in ok:
		if x not in da:
			da.append(x)
	return da, sai


def kiem_cai_dat(du_lieu):
	"""THUẦN: kiểm ô Cài đặt nhân sự nhóm Onboard trước khi lưu. Trả (câu lỗi, giá trị)."""
	d = dict(du_lieu or {})
	ra = {}
	ok, sai = tach_email(d.get("email_phong_nhan_su"))
	if sai:
		return "Email Phòng Nhân sự chưa đúng: %s." % ", ".join(sai[:3]), {}
	ra["email_phong_nhan_su"] = "\n".join(ok)
	ra["dong_gui_ke_toan"] = 1 if int(d.get("dong_gui_ke_toan") or 0) else 0
	tl = _so(d.get("ty_le_thu_viec"))
	if tl is not None and (tl == "loi" or tl < TY_LE_TV_TOI_THIEU or tl > 100):
		return LOI_TY_LE, {}
	ra["ty_le_thu_viec"] = tl
	th = _so(d.get("thang_thu_viec"))
	if th is not None and (th == "loi" or th < 0 or th > 6 or th != int(th)):
		return "Thời gian thử việc là số tháng nguyên từ 0 tới 6.", {}
	ra["thang_thu_viec"] = None if th is None else int(th)
	# Để trống là dùng mẫu sẵn (ghi rõ trên màn Cài đặt).
	for k in ("tieu_de_email", "loi_mo_dau"):
		v = str(d.get(k) or "").strip()[:500]
		ra[k] = v or None
	ra["tai_khoan_phong_nhan_su"] = str(d.get("tai_khoan_phong_nhan_su") or "").strip() or None
	# v787: công tắc chỉ ghi khi màn gửi lên (lưu nhóm khác không đổi); bật là 1, tắt là 0.
	if "pns_thao_tac" in d:
		v = d.get("pns_thao_tac")
		ra["pns_thao_tac"] = 1 if v is not None and str(v).strip() not in ("", "0", "False", "false") else 0
	return "", ra


LOI_TY_LE = "Lương thử việc phải từ %d tới 100 phần trăm lương chính thức (Bộ luật Lao động, Điều 26)." % TY_LE_TV_TOI_THIEU


def ty_le_tv(thang, ty_le):
	"""THUẦN: tỷ lệ lương thử việc có hiệu lực. Không thử việc (0 tháng) là 100%, dù phiếu cũ
	hay Cài đặt nhân sự đang ghi 85% (Kế toán xác nhận với Phòng Nhân sự 15/12/2026). Ô sai
	("loi") giữ nguyên để chỗ gọi báo lỗi."""
	try:
		khong_tv = int(float(thang or 0)) <= 0
	except (TypeError, ValueError):
		khong_tv = False
	return 100.0 if khong_tv else ty_le


def thang_hd(thoi_han):
	"""THUẦN: số tháng của thời hạn hợp đồng ("12 tháng" là 12). Không xác định thời hạn,
	chưa chọn hay chữ lạ là None."""
	m = re.match(r"^(\d+) tháng$", str(thoi_han or "").strip())
	return int(m.group(1)) if m else None


def bat_dau_hd(ngay_bat_dau, thang_tv):
	"""THUẦN: ngày hợp đồng lao động bắt đầu. Không thử việc là ngày bắt đầu tính lương; có thử
	việc là ngày sau ngày hết thử việc (hợp đồng chính thức ký sau khi đạt thử việc)."""
	d = _ngay(ngay_bat_dau)
	if not d:
		return None
	het = het_thu_viec(d, thang_tv)
	return date.fromordinal(het.toordinal() + 1) if het else d


def het_hd(ngay_bat_dau, thang_tv, thoi_han):
	"""THUẦN: ngày cuối hợp đồng xác định thời hạn, cùng luật cộng tháng của het_thu_viec.
	Không xác định thời hạn hay chưa đủ ngày là None."""
	return het_thu_viec(bat_dau_hd(ngay_bat_dau, thang_tv), thang_hd(thoi_han))


def dong_hd(p):
	"""THUẦN: câu thời hạn hợp đồng trong email và trên màn. Phiếu cũ chưa chọn là chuỗi rỗng."""
	th = str(p.get("thoi_han_hd") or "").strip()
	if not th:
		return ""
	tv = int(p.get("thang_thu_viec") or 0)
	bd = bat_dau_hd(p.get("ngay_bat_dau"), tv)
	ten = giay_ky(p) + (" sau thử việc" if tv else "")
	if th == KHONG_XD:
		return "%s, %s%s" % (th, ten, (" từ " + _dmy(bd)) if bd else "")
	het = het_hd(p.get("ngay_bat_dau"), tv, th)
	return "%s, %s%s" % (th, ten, (" từ %s tới %s" % (_dmy(bd), _dmy(het))) if bd and het else "")


def la_thuc_tap(p):
	"""THUẦN: phiếu thực tập (kể cả phiếu cũ ghi Thực tập ở ô hình thức)."""
	return nang_phan_loai(p)["phan_loai"] == THUC_TAP


def giay_ky(p):
	"""THUẦN: giấy tờ người mới ký (v888): thực tập sinh ký thoả thuận thực tập, còn lại ký
	hợp đồng lao động."""
	return "thoả thuận thực tập" if la_thuc_tap(p) else "hợp đồng lao động"


def dong_bhxh(p):
	"""THUẦN: câu bảo hiểm xã hội (v888, anh Việt chốt 17/12/2026): ký hợp đồng lao động thì
	đóng từ tháng đầu của hợp đồng (có thử việc là tháng sau khi hết thử việc); thực tập sinh
	ký thoả thuận thực tập thì không đóng. Chưa có ngày bắt đầu thì chuỗi rỗng."""
	if la_thuc_tap(p):
		return "không đóng, thực tập sinh ký thoả thuận thực tập"
	bd = bat_dau_hd(p.get("ngay_bat_dau"), int(p.get("thang_thu_viec") or 0))
	if not bd:
		return ""
	return "đóng từ tháng %02d/%d, tháng đầu của hợp đồng lao động" % (bd.month, bd.year)


def dong_gio_lam(p):
	"""THUẦN: câu thời giờ làm việc (v888). Phiếu cũ chưa ghi là chuỗi rỗng."""
	gio = p.get("gio_chuan_tuan")
	nghi = str(p.get("ngay_nghi") or "").strip()
	phan = []
	if gio not in (None, "") and float(gio or 0) > 0:
		phan.append("%s giờ một tuần" % _so_dep(gio))
	if nghi:
		phan.append(nghi.replace("CN", "chủ nhật").lower() if nghi != NGAY_NGHI[2] else "nghỉ một ngày theo ca xoay")
	return ", ".join(phan)


def lich_theo_bo_phan(rows):
	"""THUẦN: giờ chuẩn và ngày nghỉ của từng bộ phận lấy từ phiếu onboard gần nhất có ghi
	(rows đã xếp mới trước). Anh chốt giờ chuẩn theo bộ phận: phiếu mới điền sẵn, vẫn sửa được."""
	ra = {}
	for r in rows or []:
		bp = r.get("bo_phan")
		if not bp or bp in ra:
			continue
		gio = r.get("gio_chuan_tuan")
		nghi = str(r.get("ngay_nghi") or "").strip()
		if gio in (None, "") or not float(gio or 0) or nghi not in NGAY_NGHI:
			continue
		ra[bp] = {"gio_chuan_tuan": float(gio), "ngay_nghi": nghi}
	return ra


def het_thu_viec(ngay_bat_dau, thang):
	"""THUẦN: ngày cuối thử việc. Thêm N tháng cùng số ngày rồi lùi một ngày; ngày đó
	không có trong tháng đích (31/12 + 2 tháng) thì lấy ngày cuối tháng đích.
	0 tháng là không thử việc: trả None."""
	d = _ngay(ngay_bat_dau)
	if not d or thang is None or int(thang) <= 0:
		return None
	m = d.month - 1 + int(thang)
	y, m = d.year + m // 12, m % 12 + 1
	cuoi = calendar.monthrange(y, m)[1]
	if d.day > cuoi:
		return date(y, m, cuoi)
	return date.fromordinal(date(y, m, d.day).toordinal() - 1)


def chuan_phieu(du_lieu, cai_dat, de_xuat=False):
	"""THUẦN: chuẩn hoá ô phiếu onboard. Trả (câu lỗi, giá trị). Lưu nháp thì cho thiếu;
	đề xuất thì đủ các ô vào email."""
	d = dict(du_lieu or {})
	cd = lay_cai_dat(cai_dat)
	ra = {}
	for k, toi_da in (("ho_ten", 140), ("sdt", 20), ("bo_phan", 140), ("truong_bo_phan", 140),
			("ten_phu_cap", 140), ("noi_lam", 140), ("hinh_thuc", 60), ("phan_loai", 60), ("cach_tinh_luong", 20),
			("chuc_danh", 140), ("ngay_nghi", 40)):
		ra[k] = str(d.get(k) or "").strip()[:toi_da]
	ra.update(nang_phan_loai(ra))
	if ra["hinh_thuc"] and ra["hinh_thuc"] not in HINH_THUC_LAM:
		return "Hình thức làm việc chọn một trong: %s." % ", ".join(HINH_THUC_LAM), {}
	if ra["phan_loai"] and ra["phan_loai"] not in PHAN_LOAI:
		return "Phân loại nhân viên chọn một trong: %s." % ", ".join(PHAN_LOAI), {}
	if ra["cach_tinh_luong"] and ra["cach_tinh_luong"] not in CACH_TINH_LUONG:
		return "Cách tính lương chọn Theo tháng hoặc Theo giờ.", {}
	ra["cach_tinh_luong"] = cach_tinh(ra["cach_tinh_luong"])
	ra["email"] = str(d.get("email") or "").strip().lower()
	if ra["email"] and not RE_EMAIL.match(ra["email"]):
		return "Email của người mới chưa đúng.", {}
	nbd = _ngay(d.get("ngay_bat_dau"))
	if d.get("ngay_bat_dau") and not nbd:
		return "Ngày bắt đầu tính lương chưa đúng.", {}
	ra["ngay_bat_dau"] = str(nbd) if nbd else None
	for k, ten, tran in (("luong_chinh_thuc", "Lương chính thức", TOI_DA_LUONG), ("phu_cap", "Phụ cấp", TOI_DA_LUONG),
			("luong_gio", "Lương giờ", TOI_DA_LUONG_GIO)):
		v = _so(d.get(k))
		if v == "loi" or (v is not None and (v < 0 or v > tran)):
			return "%s chưa đúng." % ten, {}
		ra[k] = v
	# Một cách tính lương một ô số: ô của cách kia bỏ trống để email và đối chiếu không lẫn.
	if ra["cach_tinh_luong"] == THEO_GIO:
		ra["luong_chinh_thuc"] = None
	else:
		ra["luong_gio"] = None
	th = _so(d.get("thang_thu_viec"))
	if th is None:
		th = cd["thang_thu_viec"]
	if th == "loi" or th < 0 or th > 6 or float(th) != int(th):
		return "Thời gian thử việc là số tháng nguyên từ 0 tới 6.", {}
	ra["thang_thu_viec"] = int(th)
	tl = _so(d.get("ty_le_thu_viec"))
	if tl is None:
		tl = float(cd["ty_le_thu_viec"])
	# v824: không thử việc thì không có lương thử việc, hưởng 100% từ ngày đầu.
	tl = ty_le_tv(ra["thang_thu_viec"], tl)
	if tl == "loi" or tl < TY_LE_TV_TOI_THIEU or tl > 100:
		return LOI_TY_LE, {}
	ra["ty_le_thu_viec"] = tl
	ra["het_thu_viec"] = str(het_thu_viec(nbd, ra["thang_thu_viec"]) or "") or None
	hd = str(d.get("thoi_han_hd") or "").strip()
	if hd and hd not in THOI_HAN_HD:
		return "Thời hạn hợp đồng chọn một trong: %s." % ", ".join(THOI_HAN_HD), {}
	ra["thoi_han_hd"] = hd
	if ra["phu_cap"] and not ra["ten_phu_cap"]:
		return "Ghi tên phụ cấp (ví dụ Xe máy cá nhân).", {}
	if ra["ngay_nghi"] and ra["ngay_nghi"] not in NGAY_NGHI:
		return "Ngày nghỉ trong tuần chọn một trong: %s." % ", ".join(NGAY_NGHI), {}
	gio = _so(d.get("gio_chuan_tuan"))
	# ERPNext lưu ô Float trống thành 0 (Codex #852): 0 giờ một tuần là "chưa điền", không phải giờ sai.
	if gio == 0:
		gio = None
	if gio == "loi" or (gio is not None and (gio < 0 or gio > GIO_TUAN_TOI_DA)):
		return "Giờ chuẩn một tuần là số giờ từ 1 tới %d (luật lao động)." % GIO_TUAN_TOI_DA, {}
	ra["gio_chuan_tuan"] = gio
	if de_xuat:
		# v917: email người mới không bắt buộc (mời bằng số điện thoại, đăng nhập bằng mã Zalo).
		thieu = [TEN_O[k] for k in ("ho_ten", "sdt", "bo_phan", "chuc_danh", "truong_bo_phan", "noi_lam",
			"hinh_thuc", "phan_loai", "ngay_bat_dau", "thoi_han_hd") if not ra.get(k)]
		# Lương tháng chia theo giờ chuẩn: phải có giờ chuẩn và ngày nghỉ. Lương giờ tính theo giờ công.
		if ra["cach_tinh_luong"] == THEO_THANG:
			thieu += [TEN_O[k] for k in ("gio_chuan_tuan", "ngay_nghi") if not ra.get(k)]
		if ra["cach_tinh_luong"] == THEO_GIO and not ra.get("luong_gio"):
			thieu.append("Lương giờ")
		if ra["cach_tinh_luong"] == THEO_THANG and not ra.get("luong_chinh_thuc"):
			thieu.append("Lương chính thức")
		if thieu:
			return "Còn thiếu: %s." % ", ".join(thieu), {}
	return "", ra


def cach_tinh(v):
	"""THUẦN: cách tính lương của phiếu. Phiếu tạo trước v728 không có ô này: tính theo tháng
	như mọi phiếu cũ (sổ mẫu lỗi loại 5)."""
	v = str(v or "").strip()
	return v if v in CACH_TINH_LUONG else THEO_THANG


def nang_phan_loai(p):
	"""THUẦN: phiếu và vị trí tuyển cũ ghi Thực tập vào ô hình thức. Từ v728 Thực tập là
	phân loại nhân viên, hình thức chỉ còn Toàn thời gian, Bán thời gian, Thời vụ."""
	ht = str(p.get("hinh_thuc") or "").strip()
	pl = str(p.get("phan_loai") or "").strip()
	if ht == "Thực tập":
		return {"hinh_thuc": "", "phan_loai": pl or "Thực tập"}
	return {"hinh_thuc": ht, "phan_loai": pl}


def doi_khoa(cu, moi):
	"""THUẦN: các ô vào email đã đổi giữa hai bản. So theo giá trị chuẩn hoá: 7000000
	và 7000000.0 là một; ngày so theo chuỗi YYYY-MM-DD."""
	def chuan(k, v):
		if k == "cach_tinh_luong":
			return cach_tinh(v)
		if k in ("luong_chinh_thuc", "phu_cap", "ty_le_thu_viec", "luong_gio", "gio_chuan_tuan"):
			try:
				return round(float(v or 0), 2)
			except (TypeError, ValueError):
				return v
		if k == "thang_thu_viec":
			try:
				return int(v or 0)
			except (TypeError, ValueError):
				return v
		if k == "ngay_bat_dau":
			return str(v or "")[:10]
		return str(v or "").strip()
	cu, moi = dict(cu or {}), dict(moi or {})
	for x in (cu, moi):
		x.update(nang_phan_loai(x))
		# v824: không thử việc thì tỷ lệ luôn 100: phiếu cũ ghi 85% không bị coi là đổi.
		x["ty_le_thu_viec"] = ty_le_tv(x.get("thang_thu_viec"), x.get("ty_le_thu_viec"))
	return [k for k in O_KHOA if chuan(k, cu.get(k)) != chuan(k, moi.get(k))]


def la_nguoi_duyet(vai):
	return bool(set(vai or ()) & VAI_DUYET)


def la_pns(vai):
	return VAI_PNS in set(vai or ())


def nhan_viec_cua_phieu(nguoi_de_xuat, nguoi, vai):
	"""THUẦN (v839, Thu mua báo 16/12/2026): việc theo dõi một người mới (onboard bị trả lại,
	người mới chưa gửi hồ sơ) tới ĐÚNG người đã đề xuất onboard người đó, không tới mọi quản lý
	có quyền tuyển dụng (trước đây vai Thu mua thấy người mới của Sales). Phiếu không ghi người
	đề xuất thì tới người duyệt onboard (Kế toán, giám đốc), để việc không rơi mất."""
	if nguoi_de_xuat:
		return nguoi_de_xuat == nguoi
	return la_nguoi_duyet(vai)


VIEC = ("luu", "de_xuat", "duyet", "tra_lai", "gui", "pns_duyet", "pns_tra_lai")


def kiem_viec(tt, viec, vai, co_tuyen_dung, co_tk_pns):
	"""THUẦN: một thao tác có được làm ở trạng thái này với bộ vai này không.
	Trả (câu lỗi, trạng thái mới). Câu lỗi rỗng là được.

	Phòng Nhân sự duyệt hoặc trả lại: có tài khoản Phòng Nhân sự thì CHỈ vai Phòng
	Nhân sự bấm; chưa có thì Kế toán hoặc giám đốc ghi nhận thay (Codex #628)."""
	tt = tt or NHAP
	if viec in ("luu", "de_xuat"):
		if not co_tuyen_dung:
			return "Chỉ quản lý có quyền Tuyển dụng mới lập phiếu onboard.", tt
		if tt == DA_GUI:
			return "Phiếu đang chờ Phòng Nhân sự duyệt. Phòng Nhân sự trả lại thì mới sửa được.", tt
		if viec == "luu":
			# Lưu nháp không đổi bước của phiếu đã đề xuất: sửa ô vào email thì phải
			# đề xuất lại (xử lý ở chỗ gọi, so doi_khoa).
			return "", tt
		return "", CHO_DUYET
	if viec in ("duyet", "tra_lai"):
		if not la_nguoi_duyet(vai):
			return "Chỉ Kế toán hoặc giám đốc duyệt đề xuất onboard.", tt
		if tt != CHO_DUYET:
			return "Phiếu đang ở bước %s, không còn chờ duyệt." % tt.lower(), tt
		return "", (DA_DUYET if viec == "duyet" else TRA_LAI)
	if viec == "gui":
		if not (la_nguoi_duyet(vai) or co_tuyen_dung):
			return "Bạn không có quyền gửi onboard.", tt
		if tt != DA_DUYET:
			return "Phiếu phải được Kế toán hoặc giám đốc duyệt rồi mới gửi Phòng Nhân sự.", tt
		return "", DA_GUI
	if viec in ("pns_duyet", "pns_tra_lai"):
		if co_tk_pns:
			if not la_pns(vai):
				return "Phòng Nhân sự tự duyệt trên tài khoản của mình.", tt
		elif not la_nguoi_duyet(vai):
			return "Chưa có tài khoản Phòng Nhân sự: Kế toán hoặc giám đốc ghi nhận thay.", tt
		if tt != DA_GUI:
			return "Phiếu chưa gửi Phòng Nhân sự hoặc đã được xử lý.", tt
		return "", (PNS_DUYET if viec == "pns_duyet" else TRA_LAI)
	return "Thao tác không có.", tt


# Bước phiếu đã tới SAU khi một thao tác thành công. Người bấm lần hai (hay người duyệt
# thứ hai) gặp phiếu đã ở một trong các bước này thì nhận màn mới, không báo lỗi.
# Phiếu còn ở bước trước (ví dụ Đã gửi khi bấm Phòng Nhân sự duyệt) thì KHÔNG nuốt lỗi:
# đó là lỗi quyền thật (bench v699 bắt được: Kế toán bấm thay khi đã có tài khoản).
SAU_VIEC = {"duyet": (DA_DUYET, DA_GUI, PNS_DUYET), "gui": (DA_GUI, PNS_DUYET), "pns_duyet": (PNS_DUYET,)}


def da_xu_ly_truoc(viec, tt):
	"""THUẦN: thao tác này đã được làm xong trước đó chưa (bấm hai lần, hai người cùng bấm)."""
	return tt in SAU_VIEC.get(viec, ())


def _tien(v):
	try:
		return "{:,.0f}".format(float(v or 0)).replace(",", ".") + " đ"
	except (TypeError, ValueError):
		return str(v or "")


def _dmy(v):
	d = _ngay(v)
	return d.strftime("%d/%m/%Y") if d else ""


def _so_dep(v):
	f = float(v or 0)
	return ("%d" % f) if f == int(f) else ("%s" % round(f, 2)).replace(".", ",")


def van_ban(p, cai_dat, doi=None, lan=1):
	"""THUẦN: tiêu đề và thân email onboard: 8 mục của tin nhắn tay cũ, từ v728 thêm nơi làm,
	hình thức làm việc, phân loại nhân viên và cách tính lương; v824 gộp thử việc một dòng và
	thêm thời hạn hợp đồng (11 mục, phiếu cũ chưa chọn thời hạn thì 10 mục).
	Bản gửi lại (lan > 1) ghi rõ mục nào đổi. Trả (tiêu đề, thân chữ thường)."""
	cd = lay_cai_dat(cai_dat)
	try:
		td = str(cd["tieu_de_email"] or MAC_DINH["tieu_de_email"]).format(
			ho_ten=p.get("ho_ten") or "", ngay_bat_dau=_dmy(p.get("ngay_bat_dau")))
	except (KeyError, IndexError, ValueError):
		td = MAC_DINH["tieu_de_email"].format(ho_ten=p.get("ho_ten") or "", ngay_bat_dau=_dmy(p.get("ngay_bat_dau")))
	if lan > 1:
		td = "[Cập nhật lần %d] %s" % (lan - 1, td)
	theo_gio = cach_tinh(p.get("cach_tinh_luong")) == THEO_GIO
	luong = (_tien(p.get("luong_gio")) + "/giờ, tính theo giờ công") if theo_gio else (_tien(p.get("luong_chinh_thuc")) + "/tháng")
	if float(p.get("phu_cap") or 0) > 0:
		luong += ", phụ cấp %s %s/tháng" % ((p.get("ten_phu_cap") or "").lower(), _tien(p.get("phu_cap")))
	pl = nang_phan_loai(p)
	hd = dong_hd(p)
	dong = [
		"1. Họ và tên: %s" % (p.get("ho_ten") or ""),
		"2. Số điện thoại: %s" % (p.get("sdt") or ""),
		"3. Email: %s" % (p.get("email") or ""),
		"4. Bộ phận: %s%s, trưởng bộ phận: %s" % (p.get("ten_bo_phan") or p.get("bo_phan") or "",
			(", chức danh: " + str(p.get("chuc_danh")).strip()) if str(p.get("chuc_danh") or "").strip() else "", p.get("truong_bo_phan") or ""),
		"5. Nơi làm: %s" % (p.get("noi_lam") or ""),
		"6. Hình thức làm việc: %s" % (pl["hinh_thuc"] or ""),
		"7. Phân loại nhân viên: %s" % (pl["phan_loai"] or ""),
		"8. Ngày bắt đầu tính lương: %s" % _dmy(p.get("ngay_bat_dau")),
		"9. Lương chính thức: %s" % luong,
		"10. Thử việc: %s" % dong_tv(p),
	]
	them = ([("Thời hạn thực tập" if la_thuc_tap(p) else "Thời hạn hợp đồng", hd)] if hd else [])
	# v888: thời giờ làm việc và bảo hiểm xã hội đánh số nối tiếp (phiếu cũ thiếu ô thì bỏ dòng).
	them += [(t, v) for t, v in (("Thời giờ làm việc", dong_gio_lam(p)), ("Bảo hiểm xã hội", dong_bhxh(p))) if v]
	dong += ["%d. %s: %s" % (11 + i, t, v) for i, (t, v) in enumerate(them)]
	dau = [str(cd["loi_mo_dau"] or "").strip()] if str(cd["loi_mo_dau"] or "").strip() else []
	if lan > 1 and doi:
		dau.append("Bản cập nhật: đổi %s." % ", ".join(TEN_O.get(k, k).lower() for k in doi))
	return td, "\n".join(dau + [""] + dong if dau else dong)


def dong_tv(p):
	"""THUẦN: câu thử việc trong email (v824 gộp hai dòng cũ Lương thử việc và Thời gian thử
	việc để không còn "85%" đi cùng "không thử việc"). Lương giờ ghi kèm số tiền một giờ."""
	th = int(p.get("thang_thu_viec") or 0)
	theo_gio = cach_tinh(p.get("cach_tinh_luong")) == THEO_GIO
	goc = "lương giờ" if theo_gio else "lương chính thức"
	if not th:
		return "không thử việc, hưởng 100%% %s từ ngày bắt đầu" % goc
	tl = float(p.get("ty_le_thu_viec") or 0)
	tien = ""
	if theo_gio and p.get("luong_gio"):
		tien = " (%s/giờ)" % _tien(round(float(p.get("luong_gio")) * tl / 100))
	return "%d tháng từ %s tới %s, hưởng %s%% %s%s" % (th, _dmy(p.get("ngay_bat_dau")),
		_dmy(p.get("het_thu_viec") or het_thu_viec(p.get("ngay_bat_dau"), th)), _so_dep(tl), goc, tien)


def thu_html(tieu_de, than):
	"""Lá thư onboard đi qua khuôn thư chung (thu_khung): đoạn mở đầu, rồi 8 mục
	xếp hai cột. Thân chữ thường (van_ban) vẫn là nguồn duy nhất của nội dung."""
	from vagabond import thu_khung
	mo, muc = [], []
	for dong in str(than or "").split("\n"):
		m = re.match(r"^\d+\. ([^:]+): (.*)$", dong)
		if m:
			muc.append((m.group(1), thu_khung.h(m.group(2))))
		elif dong.strip():
			mo.append(thu_khung.doan(thu_khung.h(dong.strip())))
	return thu_khung.khung(tieu_de, "".join(mo) + thu_khung.cap(muc), chan="ncc", nhan="Onboard nhân viên mới", banner="onboard_nhan_su")


def nhan_ung_vien(tt_uv, tt_ob, trang_thai_email=None, luc_xu_ly=None):
	"""THUẦN: nhãn onboard trên dòng ứng viên. Trả (chữ, màu) hoặc None khi ứng viên
	chưa tới bước đề xuất. Màu: r đỏ cần làm, y vàng chờ, b xanh dương, g xanh lá.
	Người đã nhận việc trước MOC_ONBOARD mà chưa có phiếu thì không gắn nhãn."""
	if not tt_ob:
		if tt_uv == UV_NHAN_VIEC and str(luc_xu_ly or "")[:10] < MOC_ONBOARD:
			return None
		return ("Chưa đề xuất", "r") if tt_uv in UV_DUOC_DE_XUAT else None
	if tt_ob == DA_GUI and trang_thai_email == "loi":
		return ("Gửi chưa được", "r")
	return {
		NHAP: ("Nháp onboard", "y"), CHO_DUYET: ("Chờ duyệt", "y"), TRA_LAI: ("Bị trả lại", "r"),
		DA_DUYET: ("Đã duyệt, chờ gửi", "b"), DA_GUI: ("Đã gửi onboard", "g"),
		PNS_DUYET: ("Nhân sự đã duyệt", "g"),
	}.get(tt_ob)


def tinh_trang_email(status):
	"""THUẦN: trạng thái hàng đợi email của Frappe ra ba nghĩa: đang gửi, đã gửi, lỗi."""
	s = str(status or "")
	if s == "Sent":
		return "da_gui"
	if s in ("Error", "Expired", "Cancelled"):
		return "loi"
	return "dang_gui" if s else ""


def an_danh():
	"""THUẦN: ghi đè khi hồ sơ ứng viên tới hạn xoá thông tin (tuyen_dung.xoa_het_han).
	Phiếu chưa được Phòng Nhân sự duyệt không giữ thông tin cá nhân hay lương."""
	return {"ho_ten": "Hồ sơ đã xoá theo hạn lưu", "sdt": "", "email": "", "truong_bo_phan": "",
		"luong_chinh_thuc": 0, "luong_gio": 0, "phu_cap": 0, "ten_phu_cap": "", "noi_dung_gui": "", "ly_do_tra_lai": "",
		"da_an_danh": 1}


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402


def _vai():
	return set(frappe.get_roles())


def _co_tuyen_dung():
	from vagabond import tuyen_dung
	return tuyen_dung.co_quyen()


def _co_quyen_xem(vai=None):
	vai = _vai() if vai is None else vai
	return _co_tuyen_dung() or la_nguoi_duyet(vai) or la_pns(vai)


def _kiem_xem():
	if not _co_quyen_xem():
		frappe.throw("Phiếu onboard có lương nên chỉ mở cho quản lý tuyển dụng, Kế toán, giám đốc và "
			"Phòng Nhân sự.", frappe.PermissionError)


def _cai_dat_tho():
	"""Đọc tabSingles bằng SQL: ô chưa từng lưu là None (lấy mặc định), không bị
	frappe.get_doc điền mặc định của doctype lẫn với giá trị người dùng đã xoá."""
	return doc_cai_dat(frappe.db.sql("select field, value from `tabSingles` where doctype=%s", DT_CD))


def _cai_dat():
	return lay_cai_dat(_cai_dat_tho())


def pns_thao_tac_duoc(vai):
	"""v787 (Codex #737): tài khoản Phòng Nhân sự chỉ THAO TÁC (duyệt, ghi nhận, mời, xếp lịch, sửa
	công, duyệt yêu cầu) khi công tắc bật; tắt thì chỉ xem. Kế toán, giám đốc không đi qua hàm này."""
	return la_pns(vai) and pns_lam_tren_app()


def pns_lam_tren_app():
	"""v787: Phòng Nhân sự có tài khoản VÀ đang bật thao tác trên app thì làm các bước của mình;
	không thì Kế toán hoặc giám đốc làm thay. Mọi mô đun nhân sự đọc ở đây (ca thu_ho_so_nhan_su_701
	chốt không còn chỗ tự đọc ô tài khoản để quyết người duyệt)."""
	return _cai_dat()["pns_duyet"]


def _bay_gio():
	return frappe.utils.now_datetime()


def _ten(u):
	from frappe.utils import get_fullname
	return get_fullname(u) if u else ""


def _ghi_nk(doc, viec, ghi_chu=""):
	doc.append("nhat_ky", {"luc": _bay_gio(), "nguoi": _ten(frappe.session.user), "viec": viec,
		"ghi_chu": str(ghi_chu or "")[:500]})


def _phieu_cua(ung_vien):
	return frappe.db.get_value(DT, {"ung_vien": ung_vien}, "name")


def _khoa_uv(ung_vien):
	"""Khoá dòng ứng viên: hai quản lý cùng bấm Đề xuất lần đầu thì người sau thấy phiếu
	người trước vừa tạo, không tạo phiếu thứ hai (ô ung_vien còn có ràng buộc duy nhất)."""
	r = frappe.db.sql("select name, trang_thai, da_an_danh from `tab%s` where name=%%s for update" % UV,
		(ung_vien,), as_dict=True)
	if not r:
		frappe.throw("Không thấy hồ sơ ứng viên %s." % (ung_vien or ""))
	return r[0]


def _doc_khoa(ma):
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy phiếu onboard %s." % (ma or ""))
	return frappe.get_doc(DT, ma)


def _luu(doc):
	from vagabond import nghi_tuan_ns
	# v1258: chuẩn giờ tháng theo ngày nghỉ ĐÃ DUYỆT; phiếu rời trạng thái đã duyệt thì giá trị đó vẫn áp (rà #1287).
	cu = frappe.db.get_value(DT, doc.name, ["trang_thai", "ngay_nghi"], as_dict=True)
	if cu and cu.trang_thai in TT_LAM_MAU_LICH:
		nghi_tuan_ns.nho_onboard(doc.name, cu.ngay_nghi)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_onboard = True
	doc.save(ignore_permissions=True)
	if doc.trang_thai in TT_LAM_MAU_LICH:
		nghi_tuan_ns.nho_onboard(doc.name, doc.ngay_nghi)


def _xung_dot(doc, ban_luu):
	if ban_luu is None or ban_luu == "":
		return False
	try:
		return int(ban_luu) != int(doc.ban_luu or 0)
	except (TypeError, ValueError):
		return True


def chuc_danh_dien(ten_vi_tri, ds):
	"""THUẦN: chức danh điền sẵn từ tên vị trí tuyển. Bộ phận đã khai chức danh (ds) thì chỉ điền khi trùng một
	chức danh của bộ phận, không trùng thì để trống cho người đề xuất chọn."""
	from vagabond.chuc_danh_ns import khop
	return khop(ten_vi_tri, ds) if ds else (ten_vi_tri or "")


def _chuan_chuc_danh(gt, de_xuat):
	"""v997: bộ phận đã khai chức danh thì chức danh của người mới phải là một trong số đó (kiểm ở máy chủ khi
	đề xuất; lưu nháp thì cho để dở). Trùng tên thì ghi đúng cách viết của danh mục."""
	from vagabond import chuc_danh_ns
	ds = chuc_danh_ns.cua_bo_phan(gt.get("bo_phan"))
	if not ds or not gt.get("chuc_danh"):
		return
	dung = chuc_danh_ns.khop(gt["chuc_danh"], ds)
	if dung:
		gt["chuc_danh"] = dung
	elif de_xuat:
		frappe.throw("Chức danh %s không có trong bộ phận %s. Chọn lại chức danh." % (gt["chuc_danh"], _ten_bp(gt.get("bo_phan"))))


def _dien_san(ung_vien):
	"""Phiếu mới: điền sẵn từ hồ sơ ứng viên và vị trí tuyển."""
	from vagabond import chuc_danh_ns
	uv = frappe.db.get_value(UV, ung_vien, ["ho_ten", "sdt", "email", "vi_tri", "ten_vi_tri"], as_dict=True) or {}
	vt = frappe.db.get_value(VT, uv.get("vi_tri"), ["bo_phan", "noi_lam", "hinh_thuc"], as_dict=True) if uv.get("vi_tri") else None
	vt = vt or {}
	cd = _cai_dat()
	return {"ho_ten": uv.get("ho_ten") or "", "sdt": uv.get("sdt") or "", "email": uv.get("email") or "",
		"bo_phan": vt.get("bo_phan") or "", "ten_bo_phan": _ten_bp(vt.get("bo_phan")), "truong_bo_phan": "", "noi_lam": vt.get("noi_lam") or "",
		"hinh_thuc": nang_phan_loai(vt)["hinh_thuc"] or "", "phan_loai": nang_phan_loai(vt)["phan_loai"] or "Chính thức",
		"ngay_bat_dau": None, "cach_tinh_luong": THEO_THANG, "luong_chinh_thuc": None, "luong_gio": None, "ten_phu_cap": "", "phu_cap": None,
		"ty_le_thu_viec": float(cd["ty_le_thu_viec"]), "thang_thu_viec": int(cd["thang_thu_viec"]),
		"het_thu_viec": None, "thoi_han_hd": "", "ten_vi_tri": uv.get("ten_vi_tri") or "",
		"chuc_danh": chuc_danh_dien(uv.get("ten_vi_tri"), chuc_danh_ns.cua_bo_phan(vt.get("bo_phan"))), **_lich_bp(vt.get("bo_phan"))}


def _lich_cac_bo_phan():
	"""Giờ chuẩn, ngày nghỉ theo bộ phận từ phiếu onboard gần nhất ĐÃ ĐƯỢC DUYỆT (tối đa 500 phiếu
	mới nhất, đủ cho mọi bộ phận của tiệm). Phiếu nháp, chờ duyệt, bị trả lại chưa qua Kế toán hay
	giám đốc nên không làm mẫu cho phiếu sau (Codex #852: số gõ nhầm lan sang phiếu khác)."""
	return lich_theo_bo_phan(frappe.get_all(DT, filters={"gio_chuan_tuan": [">", 0], "bo_phan": ["is", "set"],
		"trang_thai": ["in", list(TT_LAM_MAU_LICH)]},
		fields=["bo_phan", "gio_chuan_tuan", "ngay_nghi"], order_by="modified desc", limit_page_length=500))


def _chuc_danh_cac_bo_phan():
	from vagabond import chuc_danh_ns
	return chuc_danh_ns.theo_bo_phan()


def _lich_bp(bp):
	x = _lich_cac_bo_phan().get(bp) if bp else None
	return dict(x) if x else {"gio_chuan_tuan": None, "ngay_nghi": ""}


def _ten_bp(bp):
	if not bp:
		return ""
	from vagabond.tuyen_dung import _ten_bo_phan
	return _ten_bo_phan(bp) or bp


def _kiem_bo_phan(bp):
	"""Mã bộ phận người dùng chọn phải là bộ phận thật, đang dùng, không phải nhóm
	(sổ mẫu lỗi loại 12: kiểm lại mã danh mục ở mọi đường ghi)."""
	if not bp:
		return
	r = frappe.db.get_value("Department", bp, ["name", "disabled", "is_group"], as_dict=True)
	if not r or int(r.disabled or 0) or int(r.is_group or 0):
		frappe.throw("Bộ phận %s không có trong danh mục bộ phận đang dùng. Chọn lại bộ phận." % bp)


def _email_tt(doc):
	if not doc.get("email_queue"):
		return ""
	return tinh_trang_email(frappe.db.get_value("Email Queue", doc.email_queue, "status"))


def _hs_thao_tac(vai):
	from vagabond import ho_so_nhan_su as hs_m
	return hs_m.thao_tac_duoc(vai)


def _cho_man(doc=None, ung_vien=None):
	vai = _vai()
	cd = _cai_dat()
	co_td = _co_tuyen_dung()
	co_tk = cd["pns_duyet"]
	tt = doc.trang_thai if doc else ""
	p = {k: (doc.get(k) if doc else None) for k in O_KHOA + ("ten_bo_phan", "het_thu_viec")} if doc else _dien_san(ung_vien)
	p.update(nang_phan_loai(p))
	p["cach_tinh_luong"] = cach_tinh(p.get("cach_tinh_luong"))
	p["ty_le_thu_viec"] = ty_le_tv(p.get("thang_thu_viec"), p.get("ty_le_thu_viec"))
	p["thoi_han_hd"] = p.get("thoi_han_hd") or ""
	p["chuc_danh"] = p.get("chuc_danh") or ""
	p["ngay_nghi"] = p.get("ngay_nghi") or ""
	# Ô Float trống lưu thành 0 (cả phiếu tạo trước v888): trả màn là trống để app không gửi lại 0.
	p["gio_chuan_tuan"] = p.get("gio_chuan_tuan") or None
	for k in ("ngay_bat_dau", "het_thu_viec"):
		if p.get(k):
			p[k] = str(p[k])[:10]
	quyen = {}
	for v in VIEC:
		quyen[v] = 0 if kiem_viec(tt or NHAP, v, vai, co_td, co_tk)[0] else 1
	if doc and doc.da_an_danh:
		quyen = {v: 0 for v in VIEC}
	tieu, than = van_ban(p, _cai_dat_tho(), json.loads(doc.doi_gan_nhat or "[]") if doc else None,
		int(doc.gui_lan or 0) + 1 if doc else 1)
	return {
		"ma": doc.name if doc else "", "ung_vien": doc.ung_vien if doc else ung_vien, "trang_thai": tt,
		"ban_luu": int(doc.ban_luu or 0) if doc else 0, "phieu": p, "quyen": quyen,
		"ghi_nhan_thay": 0 if co_tk else 1, "co_email_pns": 1 if cd["email_phong_nhan_su"] else 0,
		# v787 (Codex #737): nút Gửi lại email mời theo đúng quyền của gui_lai_thu_moi.
		"gui_lai_moi": 1 if (co_td or _hs_thao_tac(vai)) else 0,
		"email_pns": cd["email_phong_nhan_su"], "email_tt": _email_tt(doc) if doc else "",
		"gui_lan": int(doc.gui_lan or 0) if doc else 0, "ly_do_tra_lai": (doc.ly_do_tra_lai or "") if doc else "",
		"tra_lai_boi": (doc.tra_lai_boi or "") if doc else "", "xem_truoc": {"tieu_de": tieu, "than": than},
		"nhat_ky": [{"luc": str(x.luc or "")[:16], "nguoi": x.nguoi, "viec": x.viec, "ghi_chu": x.ghi_chu or ""}
			for x in (doc.nhat_ky if doc else [])],
		"ho_so": _ho_so_tom_tat(doc),
		"lua_chon": {"cach_tinh_luong": list(CACH_TINH_LUONG), "hinh_thuc": list(HINH_THUC_LAM),
			"phan_loai": list(PHAN_LOAI), "thoi_han_hd": list(THOI_HAN_HD), "noi_lam": ds_noi_lam(_noi_lam_mau(), p.get("noi_lam")),
			"ngay_nghi": list(NGAY_NGHI)},
		"lich_bo_phan": _lich_cac_bo_phan() if not (doc and doc.da_an_danh) else {},
		"chuc_danh_bo_phan": _chuc_danh_cac_bo_phan(),
	}


def ds_noi_lam(mau, hien_tai=None):
	"""THUẦN: chip nơi làm: các điểm bán có quầy và xưởng (cùng nguồn màn Vị trí tuyển),
	cộng nơi làm đang ghi trên phiếu hay vị trí nếu không nằm trong danh sách."""
	ra = [str(x).strip() for x in (mau or []) if str(x or "").strip()]
	ht = str(hien_tai or "").strip()
	if ht and ht not in ra:
		ra.append(ht)
	return ra


def _noi_lam_mau():
	from vagabond.tuyen_dung import _noi_lam_mau as mau
	return mau()


def _kiem_noi_lam(noi_lam, ung_vien, doc):
	"""Nơi làm người dùng chọn phải là nơi trong danh sách chip (sổ mẫu lỗi loại 12): điểm
	bán, xưởng, hoặc nơi đang ghi trên vị trí tuyển của ứng viên hay trên phiếu."""
	if not noi_lam:
		return
	duoc = set(_noi_lam_mau())
	vi_tri = frappe.db.get_value(UV, ung_vien, "vi_tri")
	if vi_tri:
		duoc.add(str(frappe.db.get_value(VT, vi_tri, "noi_lam") or "").strip())
	if doc:
		duoc.add(str(doc.get("noi_lam") or "").strip())
	if noi_lam not in duoc:
		frappe.throw("Nơi làm %s không có trong danh sách điểm làm. Chọn lại nơi làm." % noi_lam)


def _ho_so_tom_tat(doc):
	"""v701: trạng thái hồ sơ nhân sự của người mới trên phiếu onboard (không có giấy tờ)."""
	if not doc or doc.trang_thai != PNS_DUYET:
		return None
	from vagabond import ho_so_nhan_su
	return ho_so_nhan_su.tom_tat_onboard(doc.name)


@frappe.whitelist()
def xem(ung_vien=None, ma=None):
	"""Màn phiếu onboard: phiếu có sẵn, hoặc bản điền sẵn cho ứng viên chưa có phiếu."""
	_kiem_xem()
	if ma:
		return _cho_man(frappe.get_doc(DT, ma))
	if not ung_vien or not frappe.db.exists(UV, ung_vien):
		frappe.throw("Không thấy hồ sơ ứng viên.")
	ma = _phieu_cua(ung_vien)
	return _cho_man(frappe.get_doc(DT, ma)) if ma else _cho_man(None, ung_vien)


@frappe.whitelist(methods=["POST"])
def luu(ung_vien=None, du_lieu=None, ban_luu=None, de_xuat=0):
	"""Lưu nháp hoặc Đề xuất onboard. Sửa ô vào email của phiếu đã duyệt hay đã được
	Phòng Nhân sự duyệt thì phải Đề xuất lại (phiếu về Chờ duyệt)."""
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	de_xuat = bool(int(de_xuat or 0))
	_kiem_xem()
	uv = _khoa_uv(ung_vien)
	if int(uv.get("da_an_danh") or 0):
		frappe.throw("Hồ sơ ứng viên này đã xoá thông tin theo hạn lưu.")
	ma = _phieu_cua(ung_vien)
	doc = _doc_khoa(ma) if ma else None
	tt = doc.trang_thai if doc else NHAP
	if doc and _xung_dot(doc, ban_luu):
		ra = _cho_man(doc)
		ra["xung_dot"] = 1
		return ra
	if not doc and uv.get("trang_thai") not in UV_DUOC_DE_XUAT:
		frappe.throw("Chỉ đề xuất onboard cho ứng viên ở bước Đề nghị nhận việc hoặc Đã nhận việc.")
	loi, moi_tt = kiem_viec(tt, "de_xuat" if de_xuat else "luu", _vai(), _co_tuyen_dung(), pns_lam_tren_app())
	if loi:
		frappe.throw(loi)
	loi, gt = chuan_phieu(du_lieu, _cai_dat_tho(), de_xuat=de_xuat)
	if loi:
		frappe.throw(loi)
	_kiem_bo_phan(gt.get("bo_phan"))
	_chuan_chuc_danh(gt, de_xuat)
	_kiem_noi_lam(gt.get("noi_lam"), ung_vien, doc)
	gt["ten_bo_phan"] = _ten_bp(gt.get("bo_phan"))
	if doc:
		# v701 Codex #635: hồ sơ nhân sự đã gửi duyệt bằng email cũ thì không nhận đổi email.
		from vagabond import ho_so_nhan_su
		loi = ho_so_nhan_su.chan_doi_email(doc.name, gt.get("email"), gt.get("sdt"))
		if loi:
			frappe.throw(loi)
	doi = doi_khoa({k: doc.get(k) for k in O_KHOA} if doc else {}, gt) if doc else list(O_KHOA)
	if not de_xuat and doc and tt not in (NHAP, TRA_LAI) and doi:
		frappe.throw("Phiếu đã đề xuất: đổi %s thì bấm Đề xuất onboard để Kế toán hoặc giám đốc duyệt lại."
			% ", ".join(TEN_O[k].lower() for k in doi))
	if de_xuat and doc and tt in (DA_DUYET, PNS_DUYET) and not doi:
		return _cho_man(doc)
	if not doc:
		doc = frappe.new_doc(DT)
		doc.ung_vien = ung_vien
		doc.trang_thai = NHAP
	doc.update(gt)
	if de_xuat:
		doc.trang_thai = moi_tt
		doc.nguoi_de_xuat = frappe.session.user
		doc.luc_de_xuat = _bay_gio()
		doc.ly_do_tra_lai = ""
		if doc.gui_lan:
			doc.doi_gan_nhat = json.dumps(doi_khoa(json.loads(doc.noi_dung_gui or "{}"), gt))
		_ghi_nk(doc, "Đề xuất onboard" if tt in (NHAP, TRA_LAI) and not doc.gui_lan else "Đề xuất lại",
			", ".join(TEN_O[k] for k in doi) if doc.gui_lan or tt not in (NHAP, TRA_LAI) else "")
	if doc.is_new():
		doc.ban_luu = 0
		doc.flags.vgb_onboard = True
		doc.insert(ignore_permissions=True)
	else:
		_luu(doc)
	return _cho_man(doc)


def _chuyen(ma, ban_luu, viec):
	# Kiểm quyền xem TRƯỚC mọi nhánh trả màn (xung đột, đã xử lý): màn có lương.
	_kiem_xem()
	doc = _doc_khoa(ma)
	if doc.da_an_danh:
		frappe.throw("Phiếu này đã xoá thông tin theo hạn lưu.")
	if _xung_dot(doc, ban_luu):
		ra = _cho_man(doc)
		ra["xung_dot"] = 1
		return doc, None, ra
	cd = _cai_dat()
	loi, moi = kiem_viec(doc.trang_thai, viec, _vai(), _co_tuyen_dung(), cd["pns_duyet"])
	if loi:
		# Người duyệt thứ hai bấm sau người đầu: trả lại màn mới, không báo lỗi đỏ.
		if da_xu_ly_truoc(viec, doc.trang_thai):
			ra = _cho_man(doc)
			ra["da_xu_ly"] = 1
			return doc, None, ra
		frappe.throw(loi)
	return doc, moi, None


@frappe.whitelist(methods=["POST"])
def duyet(ma=None, ban_luu=None):
	doc, moi, ra = _chuyen(ma, ban_luu, "duyet")
	if ra:
		return ra
	doc.trang_thai = moi
	doc.nguoi_duyet = frappe.session.user
	doc.luc_duyet = _bay_gio()
	_ghi_nk(doc, "Duyệt đề xuất")
	_luu(doc)
	# v917 (anh Việt 19/12/2026): đề xuất không email (mời bằng số) duyệt xong thì máy mời người mới
	# luôn (tin Zalo tới số trên phiếu), kế toán không phải mở màn Mời nhân viên bấm Mời. Duyệt lại
	# thì cập nhật hồ sơ đã mời bằng số (Codex #882: sửa số đổi luôn tài khoản), không mời lần hai.
	# Đề xuất có email giữ cách v750: Kế toán mời ở màn Mời nhân viên, chọn chức vụ.
	from vagabond import moi_nhan_vien
	if moi in moi_nhan_vien.OB_MOI_DUOC and moi_nhan_vien.tu_moi_duoc(doc.name, doc.email):
		cau = moi_nhan_vien.tu_moi_sau_duyet(doc.name)
		doc = _doc_khoa(doc.name)
		if cau.startswith("Chưa tự"):
			_ghi_nk(doc, "Chưa tự mời được người mới", cau)
			_luu(doc)
		ra = _cho_man(doc)
		ra["moi_nhan_vien"] = cau
		return ra
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def tra_lai(ma=None, ly_do=None, ban_luu=None):
	ly_do = str(ly_do or "").strip()
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do trả lại để quản lý biết sửa gì.")
	doc, moi, ra = _chuyen(ma, ban_luu, "tra_lai")
	if ra:
		return ra
	doc.trang_thai = moi
	doc.ly_do_tra_lai = ly_do[:500]
	doc.tra_lai_boi = "Kế toán hoặc giám đốc"
	_ghi_nk(doc, "Trả lại đề xuất", ly_do)
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def gui(ma=None, ban_luu=None):
	"""Gửi Phòng Nhân sự: email và việc trong Việc cần làm của tài khoản Phòng Nhân sự.
	Bấm hai lần chỉ ra một email (khoá dòng, lần sau thấy trạng thái Đã gửi)."""
	doc, moi, ra = _chuyen(ma, ban_luu, "gui")
	if ra:
		return ra
	cd = _cai_dat()
	if not cd["email_phong_nhan_su"]:
		frappe.throw("Chưa có email Phòng Nhân sự. Kế toán hoặc giám đốc điền ở Nhân sự, Cài đặt nhân sự.")
	p = {k: doc.get(k) for k in O_KHOA + ("ten_bo_phan", "het_thu_viec")}
	doi = json.loads(doc.doi_gan_nhat or "[]") if doc.gui_lan else None
	tieu, than = van_ban(p, _cai_dat_tho(), doi, int(doc.gui_lan or 0) + 1)
	cc = []
	if int(cd["dong_gui_ke_toan"] or 0):
		from vagabond.ho_so_tt import EMAIL_KE_TOAN
		cc = [EMAIL_KE_TOAN]
	q = None
	if not frappe.flags.vagabond_kiem_that:
		q = frappe.sendmail(recipients=cd["email_phong_nhan_su"], cc=cc, subject=tieu,
			message=thu_html(tieu, than), reference_doctype=DT, reference_name=doc.name, now=False)
		q = getattr(q, "name", None) or frappe.db.get_value("Email Queue", {"reference_doctype": DT,
			"reference_name": doc.name}, "name", order_by="creation desc")
	doc.email_queue = q or ""
	doc.trang_thai = moi
	doc.nguoi_gui = frappe.session.user
	doc.luc_gui = _bay_gio()
	doc.gui_lan = int(doc.gui_lan or 0) + 1
	doc.email_gui = ", ".join(cd["email_phong_nhan_su"])
	doc.noi_dung_gui = json.dumps({k: (str(v) if isinstance(v, (date, datetime)) else v) for k, v in p.items()})
	doc.doi_gan_nhat = "[]"
	_ghi_nk(doc, "Gửi Phòng Nhân sự" if doc.gui_lan == 1 else "Gửi bản cập nhật", doc.email_gui)
	_luu(doc)
	return _cho_man(doc)


def _sau_khi_pns_duyet(doc):
	"""Mốc kích hoạt duy nhất (Codex #628). Đợt 1a: ứng viên sang Đã nhận việc. Đợt 1b
	(v701): tạo hồ sơ nhân sự, tài khoản app và gửi email mời người mới hoàn thiện hồ sơ
	(ho_so_nhan_su.tao_tu_onboard, duyệt lại cũng chỉ một hồ sơ)."""
	tt = frappe.db.get_value(UV, doc.ung_vien, "trang_thai")
	if tt and tt != UV_NHAN_VIEC:
		frappe.db.set_value(UV, doc.ung_vien, {"trang_thai": UV_NHAN_VIEC, "xu_ly_boi": _ten(frappe.session.user),
			"xu_ly_luc": _bay_gio()})
	from vagabond import ho_so_nhan_su
	# v750: người mới có thể đã được mời ngay khi Kế toán duyệt (màn Mời nhân viên): hồ sơ đã có
	# thì tao_tu_onboard chỉ cập nhật, không gửi thư mời lần hai.
	da_moi = frappe.db.exists(ho_so_nhan_su.DT, {"onboard": doc.name})
	ma = ho_so_nhan_su.tao_tu_onboard(doc)
	_ghi_nk(doc, "Hồ sơ nhân sự đã có từ lúc mời, không gửi thư mời lần hai" if da_moi else
		"Tạo hồ sơ nhân sự, mời người mới hoàn thiện", ma)


@frappe.whitelist(methods=["POST"])
def pns_duyet(ma=None, ban_luu=None):
	doc, moi, ra = _chuyen(ma, ban_luu, "pns_duyet")
	if ra:
		return ra
	thay = not pns_lam_tren_app()
	doc.trang_thai = moi
	doc.nguoi_pns = frappe.session.user
	doc.luc_pns = _bay_gio()
	doc.pns_ghi_nhan_thay = 1 if thay else 0
	_ghi_nk(doc, "Ghi nhận Phòng Nhân sự đã duyệt" if thay else "Phòng Nhân sự duyệt onboard")
	_sau_khi_pns_duyet(doc)
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def pns_tra_lai(ma=None, ly_do=None, ban_luu=None):
	ly_do = str(ly_do or "").strip()
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do trả lại để quản lý biết sửa gì.")
	doc, moi, ra = _chuyen(ma, ban_luu, "pns_tra_lai")
	if ra:
		return ra
	thay = not pns_lam_tren_app()
	doc.trang_thai = moi
	doc.ly_do_tra_lai = ly_do[:500]
	doc.tra_lai_boi = "Phòng Nhân sự"
	_ghi_nk(doc, "Ghi nhận Phòng Nhân sự trả lại" if thay else "Phòng Nhân sự trả lại", ly_do)
	_luu(doc)
	return _cho_man(doc)


def nhan_theo_ung_vien(rows):
	"""Nhãn onboard cho các dòng ứng viên trên màn Tuyển dụng, một lượt đọc."""
	if not rows:
		return {}
	ten = [r["name"] for r in rows]
	ob = {x.ung_vien: x for x in frappe.get_all(DT, filters={"ung_vien": ["in", ten]},
		fields=["name", "ung_vien", "trang_thai", "email_queue"], limit_page_length=0)}
	q = {}
	ds_q = [x.email_queue for x in ob.values() if x.email_queue]
	if ds_q:
		q = dict(frappe.get_all("Email Queue", filters={"name": ["in", ds_q]}, fields=["name", "status"],
			as_list=True, limit_page_length=0))
	ra = {}
	for r in rows:
		x = ob.get(r["name"])
		n = nhan_ung_vien(r.get("trang_thai"), x.trang_thai if x else None,
			tinh_trang_email(q.get(x.email_queue)) if x and x.email_queue else None, r.get("xu_ly_luc"))
		if n:
			ra[r["name"]] = {"chu": n[0], "mau": n[1], "ma": x.name if x else ""}
	return ra


def viec(vai, chi_ma=None, nguoi=None):
	"""Dòng Việc cần làm: Kế toán, giám đốc thấy phiếu chờ duyệt, phiếu đã duyệt chưa gửi
	và (khi chưa có tài khoản Phòng Nhân sự) phiếu chờ ghi nhận; Phòng Nhân sự thấy phiếu
	đã gửi; phiếu bị trả lại chỉ tới người đã đề xuất phiếu đó (nhan_viec_cua_phieu, v839).
	Đọc đủ, không giới hạn số dòng.
	chi_ma: ca bench truyền đúng các phiếu của ca để không đọc phiếu thật."""
	from vagabond import viec_tu_dong as vtd
	vai = set(vai or ())
	nguoi = nguoi or frappe.session.user
	co_tk = pns_lam_tren_app()
	muon = []
	if la_nguoi_duyet(vai):
		muon += [(CHO_DUYET, "Đề xuất onboard chờ duyệt", "cho_duyet"), (DA_DUYET, "Onboard đã duyệt, chờ gửi Phòng Nhân sự", "cho_gui")]
		if not co_tk:
			muon.append((DA_GUI, "Onboard chờ ghi nhận Phòng Nhân sự", "cho_pns"))
	if la_pns(vai) and co_tk:
		muon.append((DA_GUI, "Onboard chờ Phòng Nhân sự duyệt", "cho_pns"))
	if _co_tuyen_dung() or la_nguoi_duyet(vai):
		muon.append((TRA_LAI, "Onboard bị trả lại", "tra_lai"))
	ra, da = [], set()
	for tt, nhom, ma_tt in muon:
		loc = {"trang_thai": tt, "da_an_danh": 0}
		if chi_ma is not None:
			loc["name"] = ["in", list(chi_ma) or [""]]
		for r in frappe.get_all(DT, filters=loc,
				fields=["name", "ung_vien", "ho_ten", "ten_bo_phan", "ngay_bat_dau", "ly_do_tra_lai", "modified", "nguoi_de_xuat"],
				order_by="modified asc", limit_page_length=0):
			if (r.name, ma_tt) in da:
				continue
			if tt == TRA_LAI and not nhan_viec_cua_phieu(r.get("nguoi_de_xuat"), nguoi, vai):
				continue
			da.add((r.name, ma_tt))
			phu = "%s · %s · bắt đầu %s" % (r.ho_ten or "", r.ten_bo_phan or "", _dmy(r.ngay_bat_dau))
			if tt == TRA_LAI and r.ly_do_tra_lai:
				phu += " · " + str(r.ly_do_tra_lai)[:100]
			d = vtd.dong_viec("onboard", r.name, nhom, phu, str(r.modified or "")[:10], False)
			d["tt"] = ma_tt
			d["ben_cho"] = "Kế toán" if ma_tt in ("cho_gui", "cho_pns") else ""
			d["ung_vien"] = r.ung_vien
			ra.append(d)
	return ra


def xoa_theo_ung_vien(ung_vien):
	"""Gọi từ tuyen_dung.xoa_het_han ngay sau khi xoá thông tin ứng viên: phiếu onboard
	của ứng viên đó (chưa được Phòng Nhân sự duyệt) cũng xoá thông tin cá nhân và lương."""
	ma = frappe.db.get_value(DT, {"ung_vien": ung_vien, "trang_thai": ["!=", PNS_DUYET], "da_an_danh": 0}, "name")
	if not ma:
		return
	frappe.db.set_value(DT, ma, dict(an_danh(), email_queue=""), update_modified=False)
	frappe.db.sql("update `tab%s` set ghi_chu='' where parent=%%s" % DT_NK, ma)
	# Mọi bản sao còn lại (Codex #633): lịch sử sửa (Version, doctype bật track_changes)
	# và thư onboard trong hàng đợi email đều chứa tên, số điện thoại, lương.
	frappe.db.delete("Version", {"ref_doctype": DT, "docname": ma})
	thu = frappe.get_all("Email Queue", filters={"reference_doctype": DT, "reference_name": ma}, pluck="name", limit_page_length=0)
	if thu:
		frappe.db.delete("Email Queue Recipient", {"parent": ["in", thu]})
		frappe.db.delete("Email Queue", {"name": ["in", thu]})


# ------------------------------------------------------------- Cài đặt nhân sự

def _kiem_cai_dat():
	from vagabond import cham_cong as cc
	if not cc.la_cai_dat_ns(_vai()):
		frappe.throw("Cài đặt nhân sự chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.", frappe.PermissionError)


@frappe.whitelist()
def cai_dat_xem():
	_kiem_cai_dat()
	tho = _cai_dat_tho()
	cd = lay_cai_dat(tho)
	tk = cd["tai_khoan_phong_nhan_su"]
	from vagabond import ho_so_nhan_su, thu_viec
	return {"tho": {k: tho.get(k) for k in list(MAC_DINH) + ["tai_khoan_phong_nhan_su", "pns_thao_tac"]},
		"dung": {k: cd[k] for k in MAC_DINH}, "mac_dinh": MAC_DINH,
		"email_phong_nhan_su": cd["email_phong_nhan_su"], "tai_khoan_phong_nhan_su": tk,
		"ten_tai_khoan": _ten(tk) if tk else "", "tai_khoan_chon": _tk_pns(),
		"ho_so": ho_so_nhan_su.cai_dat_cho_man(tho), "thu_viec": thu_viec.cai_dat_cho_man(tho)}


def _tk_pns():
	"""Tài khoản đang bật và mang chức vụ Phòng Nhân sự, cho ô chọn (không gõ tay mã)."""
	ds = frappe.get_all("Has Role", filters={"role": VAI_PNS, "parenttype": "User"}, pluck="parent", limit_page_length=0)
	if not ds:
		return []
	return [{"k": u.name, "ten": u.full_name or u.name} for u in frappe.get_all("User",
		filters={"name": ["in", ds], "enabled": 1}, fields=["name", "full_name"], order_by="full_name asc", limit_page_length=0)]


@frappe.whitelist(methods=["POST"])
def cai_dat_luu(du_lieu=None):
	_kiem_cai_dat()
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	loi, gt = kiem_cai_dat(du_lieu)
	if loi:
		frappe.throw(loi)
	# v701: nhóm Hồ sơ nhân sự lưu cùng một lượt, cùng luật ô trống và da_cai.
	from vagabond import ho_so_nhan_su
	loi, gt_hs = ho_so_nhan_su.kiem_cai_dat(du_lieu)
	if loi:
		frappe.throw(loi)
	gt.update(gt_hs)
	# v702: nhóm Thử việc, cùng luật ô không gửi giữ nguyên, ô rỗng về mặc định.
	from vagabond import thu_viec
	loi, gt_tv = thu_viec.kiem_cai_dat(du_lieu)
	if loi:
		frappe.throw(loi)
	gt.update(gt_tv)
	tk = gt.get("tai_khoan_phong_nhan_su")
	if tk:
		if not frappe.db.exists("User", tk):
			frappe.throw("Không thấy tài khoản %s." % tk)
		if VAI_PNS not in frappe.get_roles(tk):
			frappe.throw("Tài khoản này chưa có chức vụ %s. Gán chức vụ trong Quản lý người dùng trước." % VAI_PNS)
	# Ghi thẳng tabSingles: ô để trống phải XOÁ dòng (đọc lại là None, lấy mặc định),
	# không để Frappe ép ô số trống thành 0 (0 tháng là "không thử việc", khác nghĩa).
	cu = _cai_dat_tho()
	if "muc_ho_so" in gt:
		# v943: mốc bắt đầu 30 ngày của từng mục do máy ghi, không nhận từ màn.
		gt["muc_han_tu"] = ho_so_nhan_su.ghi_moc_han(gt, cu, frappe.utils.nowdate())
	try:
		da = set(json.loads(cu.get("da_cai") or "[]"))
	except ValueError:
		da = set()
	doi = []
	ghi = dict(gt)
	for k, v in gt.items():
		if v is None:
			da.discard(k)
		else:
			da.add(k)
	ghi["da_cai"] = json.dumps(sorted(da))
	for k, v in ghi.items():
		if k != "da_cai" and cu.get(k) == v:
			continue
		if k != "da_cai":
			doi.append(k)
		frappe.db.sql("delete from `tabSingles` where doctype=%s and field=%s", (DT_CD, k))
		if v is not None:
			frappe.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)", (DT_CD, k, str(v)))
	if doi:
		frappe.clear_cache(doctype=DT_CD)
		frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": DT_CD,
			"reference_name": DT_CD, "content": "Đổi %s" % ", ".join(doi)}).insert(ignore_permissions=True)
	return cai_dat_xem()
