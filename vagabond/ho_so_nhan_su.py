"""Hồ sơ nhân sự người mới tự hoàn thiện (nhân sự đợt 1b, tài liệu nhân sự mục 8.1).

Luồng anh Việt chốt tối 28/11/2026: Phòng Nhân sự duyệt onboard (hoặc Kế toán, giám
đốc ghi nhận thay) -> hệ thống tạo hồ sơ, tạo tài khoản app và gửi email mời người mới
-> người mới điền 5 phần, tải ảnh căn cước và giấy tờ, bấm Gửi duyệt -> Phòng Nhân sự
duyệt (tạo hồ sơ Nhân viên của ERPNext) hoặc trả lại đúng phần cần sửa.

Vì sao hồ sơ Nhân viên (Employee) tạo lúc DUYỆT hồ sơ chứ không lúc duyệt onboard:
Employee của ERPNext bắt buộc ngày sinh và giới tính, lúc duyệt onboard chưa có. Không
điền ngày giả cho đủ ô. Giấy tờ, số căn cước, số tài khoản chỉ nằm ở doctype riêng
`Vagabond Ho So Nhan Su` (không vai nào đọc được trên Desk ngoài quản trị hệ thống), không
chép sang Employee vì nhiều vai đọc được Employee.

Ai xem được hồ sơ: chính nhân viên, Phòng Nhân sự và giám đốc. Quản lý bộ phận chỉ thấy
tên, bộ phận và trạng thái (qua phiếu onboard và Việc cần làm).

Phần THUẦN ở trên (không chạm Frappe) để ca kiểm khung chạy tay không.
"""

import json
import re
from datetime import date, datetime, timedelta

from vagabond import ho_so_tu_kiem as tk

DT = "Vagabond Ho So Nhan Su"
# v703: hồ sơ của nhân viên đang làm, chuyển từ iPOS HRM (không có phiếu onboard).
NGUON_IPOS = "iPOS HRM"

CHUA_GUI = "Chưa gửi"
CHO_DUYET = "Chờ duyệt"
TRA_LAI = "Trả lại"
DA_DUYET = "Đã duyệt"
TRANG_THAI = (CHUA_GUI, CHO_DUYET, TRA_LAI, DA_DUYET)

# Giám đốc xem được giấy tờ (tài liệu 8.1). Kế toán không xem giấy tờ.
VAI_GIAM_DOC = {"Giám đốc", "AP Giám đốc", "System Manager"}
# v787 (anh Việt chốt 11/12/2026): Kế toán duyệt hồ sơ thay Phòng Nhân sự bên ngoài và xem được giấy
# tờ để duyệt. Cùng tập vai kế toán của onboard.VAI_DUYET.
VAI_KE_TOAN = {"Accounts Manager", "AP Kiểm soát (FIN)"}

# Lời đồng ý trước khi tải giấy tờ. Đổi chữ thì đổi phiên bản: người đã đồng ý bản cũ
# vẫn giữ bản cũ trong hồ sơ (lưu giờ và phiên bản).
# v787 (Codex #737): Kế toán duyệt và xem giấy tờ thì lời đồng ý phải nói đúng phạm vi đó, nên
# đổi chữ và lên HS-2; người đã đồng ý HS-1 bấm đồng ý lại, nhật ký vẫn giữ dòng đồng ý HS-1.
PHIEN_BAN_DONG_Y = "HS-2 (11/12/2026)"
LOI_DONG_Y = (
	"Tôi đồng ý cho Công ty TNHH Patisserie Vagabond và Phòng Nhân sự (đơn vị dịch vụ nhân sự "
	"công ty thuê) dùng thông tin và giấy tờ trong hồ sơ này để làm hợp đồng lao động, đóng bảo "
	"hiểm, trả lương và làm thủ tục thuế. Giấy tờ chỉ tôi, Kế toán, giám đốc và Phòng Nhân sự xem được. "
	"Khi tôi nghỉ việc, ảnh và tệp giấy tờ được xoá sau {ngay} ngày. Tôi có thể đề nghị xem "
	"hoặc sửa thông tin của mình."
)

PHAN = (
	("co_ban", "Thông tin cơ bản", "Ngày sinh, giới tính, nơi ở"),
	("cccd", "Căn cước", "Số, ngày cấp, ảnh 2 mặt"),
	("ngan_hang", "Tài khoản nhận lương", "Ngân hàng, số tài khoản"),
	("hoc_van", "Học vấn và giấy tờ", "Bằng THPT, bằng sau THPT, sơ yếu lý lịch"),
	("them", "Thông tin thêm", "Liên hệ khẩn cấp, mã số thuế"),
)
TEN_PHAN = {k: t for k, t, _ in PHAN}
# v917 (anh Việt 19/12/2026): hồ sơ mời bằng số điện thoại (nv_tu_dien) có thêm phần Công việc ở
# tiệm do chính người mới điền: người mời chỉ nhập số. Phần này không thuộc MUC (không cài Bắt
# buộc/Ẩn ở Cài đặt nhân sự): bốn ô BB_CONG_VIEC luôn bắt buộc vì hồ sơ Nhân viên, chấm công và gói
# quyền cần. Hồ sơ đi đường onboard hay chuyển từ iPOS không có phần này (người mời đã điền).
PHAN_CV = "cong_viec"
TEN_PHAN[PHAN_CV] = "Công việc ở tiệm"
TEN_CONG_VIEC = {"ho_ten": "Họ và tên", "bo_phan": "Bộ phận", "chi_nhanh": "Nơi làm", "ngay_bat_dau": "Ngày bắt đầu làm",
	"loai_nv": "Loại nhân viên", "email": "Email"}
BB_CONG_VIEC = ("ho_ten", "bo_phan", "ngay_bat_dau", "loai_nv")
# v943 (anh Việt 22/12/2026): mời bằng số thì đăng nhập không cần email, nhưng vẫn cần email để nhận bảng
# lương và hợp đồng gửi ký. Thiếu thì vẫn Gửi duyệt được, máy nhắc bổ sung trong 30 ngày.
HAN_CONG_VIEC = ("email",)
RE_EMAIL_CV = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$")

# Mục hồ sơ cài được Bắt buộc / Bổ sung trong 30 ngày / Không bắt buộc / Ẩn (Cài đặt nhân sự, nhóm Hồ sơ).
# (khoá, phần, tên, mặc định, các ô). Ô "tep:khe" là tệp đã tải ở khe đó.
MUC = (
	("ngay_sinh", "co_ban", "Ngày sinh", "bb", ("ngay_sinh",)),
	("gioi_tinh", "co_ban", "Giới tính", "bb", ("gioi_tinh",)),
	("thuong_tru", "co_ban", "Nơi thường trú", "bb", ("thuong_tru",)),
	("noi_o", "co_ban", "Nơi ở hiện tại", "bb", ("noi_o",)),
	("so_cccd", "cccd", "Số và ngày cấp căn cước", "bb", ("so_cccd", "ngay_cap")),
	("anh_cccd", "cccd", "Ảnh căn cước hai mặt", "bb", ("tep:cccd_1", "tep:cccd_2")),
	("tai_khoan", "ngan_hang", "Tài khoản nhận lương", "bb", ("ngan_hang", "so_tai_khoan", "chu_tai_khoan")),
	("bang_thpt", "hoc_van", "Trình độ và bằng tốt nghiệp THPT", "bb", ("trinh_do",)),
	("bang_sau", "hoc_van", "Bằng sau THPT", "khong", ("ds:bang_cap",)),
	("chung_chi", "hoc_van", "Chứng chỉ nghề, an toàn thực phẩm", "khong", ("ds:chung_chi",)),
	("syll", "hoc_van", "Sơ yếu lý lịch", "bb", ("tep:syll",)),
	("kham_sk", "hoc_van", "Giấy khám sức khoẻ", "khong", ("tep:kham_sk",)),
	("khan_cap", "them", "Liên hệ khẩn cấp", "khong", ("nguoi_khan_cap", "sdt_khan_cap")),
	("hon_nhan", "them", "Tình trạng hôn nhân", "khong", ("hon_nhan",)),
	("ma_so_thue", "them", "Mã số thuế cá nhân", "khong", ("ma_so_thue",)),
	("phu_thuoc", "them", "Người phụ thuộc", "khong", ("nguoi_phu_thuoc",)),
	("dan_toc", "them", "Dân tộc, tôn giáo", "an", ("dan_toc", "ton_giao")),
)
MUC_THEO_KHOA = {m[0]: m for m in MUC}
# Hồ sơ Nhân viên của ERPNext bắt buộc ngày sinh, nên mục này luôn bắt buộc.
KHOA_BB = ("ngay_sinh",)
# v943 (anh Việt 22/12/2026): "han" là mục vẫn cần nhưng người đi làm gấp chưa chuẩn bị kịp: thiếu thì
# vẫn Gửi duyệt và đi làm được, máy nhắc ở màn Chấm công tới khi bổ sung đủ. Hạn chỉ để nhắc, không
# chặn chấm công.
CHE_DO = ("bb", "han", "khong", "an")
TEN_CHE_DO = {"bb": "Bắt buộc", "han": "Bổ sung trong 30 ngày", "khong": "Không bắt buộc", "an": "Ẩn"}
HAN_BO_SUNG_NGAY = 30
SAP_HAN_BO_SUNG = 7
# Tệp nhân viên tự tải sau khi hồ sơ đã duyệt mà nhầm: tự thay trong chừng này giờ, quá thì nhờ Kế toán.
GIO_TU_THAY = 24
# Anh Việt 12/12/2026: hồ sơ của giám đốc không bắt buộc bằng THPT và sơ yếu lý lịch. 27/12/2026: tắt luôn việc bắt
# buộc hồ sơ với giám đốc, tức miễn mọi mục trừ KHOA_BB. Chỉ hạ xuống Không bắt buộc; mục đang Ẩn vẫn ẩn; nhân viên
# khác giữ cài đặt chung.
MIEN_GIAM_DOC = tuple(k for k in MUC_THEO_KHOA if k not in KHOA_BB)
VAI_CHU_GIAM_DOC = {"Giám đốc", "AP Giám đốc"}


def che_do_cua(che_do, la_giam_doc):
	"""THUẦN: chế độ mục áp cho MỘT hồ sơ. Hồ sơ của giám đốc thì mục trong MIEN_GIAM_DOC đang
	Bắt buộc hay Bổ sung trong 30 ngày thành Không bắt buộc; còn lại giữ nguyên cài đặt chung."""
	ra = dict(che_do or {})
	if la_giam_doc:
		for k in MIEN_GIAM_DOC:
			if ra.get(k, MUC_THEO_KHOA[k][3]) in ("bb", "han"):
				ra[k] = "khong"
	return ra

TRINH_DO = ("Dưới THPT", "THPT", "Trung cấp", "Cao đẳng", "Đại học", "Sau đại học")
GIOI_TINH = ("Nam", "Nữ", "Khác")
# Giới tính trên Employee của ERPNext (danh mục Gender có sẵn trên site).
GIOI_TINH_ERP = {"Nam": "Male", "Nữ": "Female", "Khác": "Other"}
HON_NHAN = ("Độc thân", "Đã kết hôn", "Ly hôn", "Goá")

# Các ô chữ của từng phần: (ô, độ dài tối đa khi đọc vào). Ô số (căn cước, tài khoản,
# mã số thuế, điện thoại) đọc rộng vì người dùng gõ kèm khoảng trắng, dấu chấm; bỏ ký tự
# thừa rồi mới kiểm đúng số chữ số (cắt trước thì "0790 0000 0412" mất hai số cuối).
O_PHAN = {
	"co_ban": (("ngay_sinh", 10), ("gioi_tinh", 10), ("thuong_tru", 300), ("noi_o", 300)),
	"cccd": (("so_cccd", 30), ("ngay_cap", 10)),
	"ngan_hang": (("ngan_hang", 140), ("so_tai_khoan", 40), ("chu_tai_khoan", 140)),
	"hoc_van": (("trinh_do", 20), ("khong_co_bang_thpt", 1), ("ly_do_khong_bang", 300),
		("bang_cap", 0), ("chung_chi", 0), ("kham_sk_het_han", 10)),
	"them": (("nguoi_khan_cap", 140), ("sdt_khan_cap", 30), ("hon_nhan", 20), ("ma_so_thue", 30),
		("nguoi_phu_thuoc", 500), ("dan_toc", 60), ("ton_giao", 60)),
}

# Khe tệp và đuôi tên tệp. Khe bang_N, chung_chi_N sinh theo dòng danh sách.
KHE_CO_DINH = {"cccd_1": "cccd-1", "cccd_2": "cccd-2", "bang_thpt": "bang-thpt", "syll": "syll", "kham_sk": "kham-sk"}
KHE_CHI_ANH = ("cccd_1", "cccd_2")
PHAN_CUA_KHE = {"cccd_1": "cccd", "cccd_2": "cccd", "bang_thpt": "hoc_van", "syll": "hoc_van", "kham_sk": "hoc_van"}
RE_KHE_DS = re.compile(r"^(bang|chung_chi)_([1-9][0-9]?)$")
TOI_DA_DS = 10
PDF_TOI_DA_MB = 10

# Cài đặt nhân sự nhóm Hồ sơ (tài liệu 8.1). Ô để trống (None) mới lấy mặc định.
MAC_DINH = {
	"nen_canh_dai": 1600,
	"nen_kb": 500,
	"nhac_truoc_ngay": 1,
	"giu_giay_to_ngay": 30,
	"nhac_het_han_ngay": 30,
}
# Giới hạn hợp lệ của từng ô số (nhỏ nhất, lớn nhất).
GIOI_HAN = {
	"nen_canh_dai": (800, 4000),
	"nen_kb": (150, 3000),
	"nhac_truoc_ngay": (0, 14),
	"giu_giay_to_ngay": (0, 365),
	"nhac_het_han_ngay": (0, 120),
}
TEN_CAI_DAT = {
	"nen_canh_dai": "Cạnh dài ảnh giấy tờ (điểm ảnh)",
	"nen_kb": "Dung lượng ảnh tối đa (KB)",
	"nhac_truoc_ngay": "Nhắc hoàn thiện hồ sơ trước ngày đi làm (ngày)",
	"giu_giay_to_ngay": "Giữ giấy tờ sau khi nghỉ việc (ngày)",
	"nhac_het_han_ngay": "Nhắc giấy tờ sắp hết hạn (ngày)",
}

RE_SO = re.compile(r"^[0-9]+$")
RE_SDT = re.compile(r"^0[0-9]{9,10}$")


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


def _dmy(v):
	d = _ngay(v)
	return d.strftime("%d/%m/%Y") if d else ""


def khong_dau(s):
	from vagabond.duong_app import khong_dau as kd
	return kd(s)


def slug(s):
	from vagabond.duong_app import slugify
	return slugify(s)


# ------------------------------------------------------------- cài đặt

def lay_cai_dat(tho):
	"""THUẦN: cài đặt nhóm Hồ sơ đã điền; ô None lấy mặc định, 0 giữ nguyên."""
	tho = tho or {}
	ra = {}
	for k, md in MAC_DINH.items():
		v = tho.get(k)
		ra[k] = md if v is None else int(v)
	ra["muc"] = che_do_muc(tho.get("muc_ho_so"))
	ra["moc_han"] = doc_moc_han(tho.get("muc_han_tu"))
	return ra


def doc_moc_han(tho):
	"""THUẦN (v943): {mục: ngày bắt đầu áp mức 30 ngày}. Hỏng hay trống thì rỗng."""
	try:
		d = json.loads(tho) if isinstance(tho, str) and tho.strip() else (tho or {})
	except ValueError:
		d = {}
	return {k: str(_ngay(v)) for k, v in d.items() if k in MUC_THEO_KHOA and _ngay(v)} if isinstance(d, dict) else {}


def ghi_moc_han(gt, cu, hom_nay):
	"""THUẦN (v943): mục vừa chuyển sang Bổ sung trong 30 ngày thì ghi ngày chuyển, để người vào làm
	từ lâu có đủ 30 ngày kể từ hôm đó chứ không quá hạn ngay lập tức. Mục đang ở mức đó giữ mốc cũ,
	mục rời mức đó bỏ mốc. Trả giá trị ô muc_han_tu (None là xoá ô)."""
	cu = cu or {}
	truoc, moc = che_do_muc(cu.get("muc_ho_so")), doc_moc_han(cu.get("muc_han_tu"))
	sau = che_do_muc((gt or {}).get("muc_ho_so"))
	ra = {k: moc[k] if truoc.get(k) == "han" and k in moc else str(_ngay(hom_nay)) for k, v in sau.items() if v == "han"}
	return json.dumps(ra, sort_keys=True) if ra else None


def che_do_muc(tho):
	"""THUẦN: chế độ từng mục (bb, han, khong, an) từ chuỗi JSON đã lưu. Giá trị lạ, mục lạ
	bỏ qua và dùng mặc định."""
	try:
		d = json.loads(tho) if isinstance(tho, str) and tho.strip() else (tho or {})
	except ValueError:
		d = {}
	if not isinstance(d, dict):
		d = {}
	ra = {}
	for k, _p, _t, md, _o in MUC:
		v = d.get(k)
		ra[k] = v if v in CHE_DO and (k not in KHOA_BB or v == "bb") else md
	return ra


def kiem_cai_dat(du_lieu):
	"""THUẦN: kiểm ô nhóm Hồ sơ trước khi lưu. Trả (câu lỗi, giá trị). Ô trống là None
	(dùng mặc định); 0 là giá trị người dùng chọn (ví dụ 0 ngày nhắc là không nhắc)."""
	d = dict(du_lieu or {})
	ra = {}
	for k, (nho, lon) in GIOI_HAN.items():
		# Ô không gửi lên thì giữ nguyên; gửi lên rỗng là xoá về mặc định.
		if k not in d:
			continue
		v = d.get(k)
		if v is None or str(v).strip() == "":
			ra[k] = None
			continue
		try:
			f = float(str(v).strip().replace(",", "."))
		except ValueError:
			return "%s phải là số." % TEN_CAI_DAT[k], {}
		if f != int(f) or f < nho or f > lon:
			return "%s là số nguyên từ %d tới %d." % (TEN_CAI_DAT[k], nho, lon), {}
		ra[k] = int(f)
	m = d.get("muc_ho_so")
	if "muc_ho_so" not in d:
		pass
	elif m is None or m == "":
		ra["muc_ho_so"] = None
	else:
		if isinstance(m, str):
			try:
				m = json.loads(m or "{}")
			except ValueError:
				return "Danh sách mục hồ sơ chưa đúng.", {}
		if not isinstance(m, dict):
			return "Danh sách mục hồ sơ chưa đúng.", {}
		sach = {}
		for k, v in m.items():
			if k not in MUC_THEO_KHOA:
				return "Mục hồ sơ %s không có." % k, {}
			if v not in CHE_DO:
				return "Mục %s chỉ chọn Bắt buộc, Bổ sung trong 30 ngày, Không bắt buộc hoặc Ẩn." % MUC_THEO_KHOA[k][2], {}
			if k in KHOA_BB and v != "bb":
				return "%s luôn bắt buộc: hồ sơ Nhân viên cần ô này." % MUC_THEO_KHOA[k][2], {}
			if v != MUC_THEO_KHOA[k][3]:
				sach[k] = v
		ra["muc_ho_so"] = json.dumps(sach, sort_keys=True) if sach else None
	return "", ra


def cai_dat_cho_man(tho):
	"""THUẦN: nhóm Hồ sơ của màn Cài đặt nhân sự."""
	tho = tho or {}
	cd = lay_cai_dat(tho)
	return {
		"tho": {k: tho.get(k) for k in MAC_DINH}, "mac_dinh": MAC_DINH, "ten": TEN_CAI_DAT,
		"gioi_han": {k: list(v) for k, v in GIOI_HAN.items()}, "che_do": TEN_CHE_DO,
		"muc": [{"k": k, "phan": p, "ten_phan": TEN_PHAN[p], "ten": t, "mac_dinh": md, "dung": cd["muc"][k],
			"khoa": 1 if k in KHOA_BB else 0} for k, p, t, md, _o in MUC],
	}


# ------------------------------------------------------------- tệp

def khe_hop_le(khe):
	"""THUẦN: khe tệp có hợp lệ không. Trả (phần, đuôi tên) hoặc None."""
	if khe in KHE_CO_DINH:
		return PHAN_CUA_KHE[khe], KHE_CO_DINH[khe]
	m = RE_KHE_DS.match(str(khe or ""))
	if m:
		return "hoc_van", ("bang-%s" if m.group(1) == "bang" else "chung-chi-%s") % m.group(2)
	return None


def muc_cua_khe(khe):
	"""THUẦN: khe tệp thuộc mục cài đặt nào (để biết mục đó có đang ẩn không)."""
	if khe in ("cccd_1", "cccd_2"):
		return "anh_cccd"
	if khe == "bang_thpt":
		return "bang_thpt"
	if khe in ("syll", "kham_sk"):
		return khe
	m = RE_KHE_DS.match(str(khe or ""))
	if m:
		return "bang_sau" if m.group(1) == "bang" else "chung_chi"
	return None


TEN_KHE = {"cccd_1": "Ảnh căn cước mặt trước", "cccd_2": "Ảnh căn cước mặt sau", "bang_thpt": "Bằng tốt nghiệp THPT",
	"syll": "Sơ yếu lý lịch", "kham_sk": "Giấy khám sức khoẻ"}


def ten_khe(khe):
	"""THUẦN (v943): tên giấy tờ của một khe tệp, để ghi vào lời nhắc và nhật ký."""
	if khe in TEN_KHE:
		return TEN_KHE[khe]
	m = RE_KHE_DS.match(str(khe or ""))
	return "%s %s" % ("Bằng sau THPT" if m.group(1) == "bang" else "Chứng chỉ", m.group(2)) if m else ""


def tep_cho_tai_lai(tep, che_do):
	"""THUẦN (v943): các khe tệp Kế toán đã bấm Cho tải lại mà nhân viên chưa thay. Mục đang ẩn thì bỏ."""
	return [k for k, v in (tep or {}).items() if isinstance(v, dict) and v.get("mo_lai") and khe_hop_le(k)
		and (che_do or {}).get(muc_cua_khe(k)) != "an"]


def thay_tep_duoc(tt, la_chu, muc, bay_gio):
	"""THUẦN (v943, anh Việt 22/12/2026): hồ sơ ĐÃ DUYỆT, chính chủ thay được tệp này không. Được khi Kế
	toán đã cho tải lại, hoặc chính người đó vừa tải sau duyệt chưa quá GIO_TU_THAY giờ (tải nhầm thì tự
	sửa). Tệp người duyệt đã xem mà chưa được mở lại thì không."""
	if tt != DA_DUYET or not la_chu or not isinstance(muc, dict):
		return False
	if muc.get("mo_lai"):
		return True
	if not muc.get("sau_duyet"):
		return False
	try:
		luc = datetime.strptime(str(muc.get("luc") or "")[:16], "%Y-%m-%d %H:%M")
		nay = datetime.strptime(str(bay_gio)[:16], "%Y-%m-%d %H:%M")
	except ValueError:
		return False
	return timedelta(0) <= nay - luc <= timedelta(hours=GIO_TU_THAY)


def ten_tep(ho_ten, khe, loai, them=""):
	"""THUẦN: tên tệp theo luật 8.1: <tên không dấu>-cccd-1, -bang-thpt, -syll...
	Trùng tên người khác thì thêm `them` (mã hồ sơ) sau tên."""
	k = khe_hop_le(khe)
	if not k:
		return ""
	goc = slug(ho_ten) or "nhan-vien"
	if them:
		goc += "-" + slug(them)
	return "%s-%s.%s" % (goc, k[1], "pdf" if loai == "pdf" else "jpg")


def loai_tep(dau):
	"""THUẦN: nhận loại tệp theo vài byte đầu (không tin đuôi tên tệp)."""
	b = bytes(dau or b"")[:16]
	if b[:3] == b"\xff\xd8\xff":
		return "jpg"
	if b[:8] == b"\x89PNG\r\n\x1a\n":
		return "png"
	if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
		return "webp"
	if b[:5] == b"%PDF-":
		return "pdf"
	return None


def kiem_tep(khe, loai, kich_thuoc):
	"""THUẦN: tệp có nhận được ở khe này không. Ảnh căn cước chỉ nhận ảnh; giấy tờ học vấn
	nhận ảnh hoặc PDF tối đa 10 MB. Ảnh quá nặng thì máy chủ nén lại, không chặn."""
	if not khe_hop_le(khe):
		return "Không có chỗ tải tệp này."
	if not loai:
		return "Chỉ nhận ảnh (JPG, PNG, WebP)%s." % ("" if khe in KHE_CHI_ANH else " hoặc tệp PDF")
	if loai == "pdf":
		if khe in KHE_CHI_ANH:
			return "Ảnh căn cước chỉ nhận ảnh chụp, không nhận PDF."
		if int(kich_thuoc or 0) > PDF_TOI_DA_MB * 1024 * 1024:
			return "Tệp PDF tối đa %d MB. Chụp ảnh giấy tờ thay cho PDF." % PDF_TOI_DA_MB
	if int(kich_thuoc or 0) <= 0:
		return "Tệp trống."
	return ""


def kich_thuoc_nen(rong, cao, canh_dai):
	"""THUẦN: cỡ ảnh sau khi nén giữ tỉ lệ, cạnh dài không quá `canh_dai`."""
	rong, cao = int(rong or 0), int(cao or 0)
	lon = max(rong, cao)
	if lon <= canh_dai or lon <= 0:
		return rong, cao
	t = float(canh_dai) / lon
	return max(1, int(round(rong * t))), max(1, int(round(cao * t)))


# ------------------------------------------------------------- đủ hay thiếu

def _co(hs, o):
	hs = hs or {}
	if o.startswith("tep:"):
		return bool((hs.get("tep") or {}).get(o[4:]))
	if o.startswith("ds:"):
		return bool(hs.get(o[3:]) or [])
	v = hs.get(o)
	return v not in (None, "", 0, "0")


def _du_bang_thpt(hs):
	"""THUẦN: mục Trình độ và bằng THPT đủ chưa. Dưới THPT: không cần bằng, không cần lý
	do. Từ THPT trở lên: có tệp bằng, hoặc chọn Không có và ghi lý do."""
	td = (hs or {}).get("trinh_do") or ""
	if td not in TRINH_DO:
		return False
	if td == "Dưới THPT":
		return True
	if (hs.get("tep") or {}).get("bang_thpt"):
		return True
	return bool(int(hs.get("khong_co_bang_thpt") or 0)) and bool(str(hs.get("ly_do_khong_bang") or "").strip())


def _du_ds(hs, o):
	"""THUẦN (v943): danh sách bằng, chứng chỉ đủ khi có ít nhất một dòng và dòng nào cũng có tệp. Chỉ
	đếm dòng thì phần đóng lại ngay sau khi lưu chữ, người bổ sung không còn chỗ tải tệp."""
	tep = (hs or {}).get("tep") or {}
	ds = [x for x in (hs or {}).get(o) or [] if isinstance(x, dict)]
	return bool(ds) and all(tep.get(x.get("khe")) for x in ds)


def du_muc(hs, k):
	"""THUẦN: mục k đã điền đủ chưa."""
	if k == "bang_thpt":
		return _du_bang_thpt(hs)
	if k == "bang_sau":
		# Trình độ tới THPT thì không có bằng sau THPT để nộp.
		return (hs or {}).get("trinh_do") in ("Dưới THPT", "THPT") or _du_ds(hs, "bang_cap")
	if k == "chung_chi":
		return _du_ds(hs, "chung_chi")
	return all(_co(hs, o) for o in MUC_THEO_KHOA[k][4])


def co_dien_muc(hs, k):
	"""THUẦN: mục k đã điền gì chưa (để phân biệt Đang điền với Chưa điền)."""
	if k == "bang_thpt":
		return bool((hs or {}).get("trinh_do"))
	return any(_co(hs, o) for o in MUC_THEO_KHOA[k][4])


def tinh_phan(hs, che_do):
	"""THUẦN: trạng thái từng phần cho màn Hồ sơ. Trả list dict theo thứ tự PHAN:
	k, ten, mo, tt (xong, han, dang, chua, tuy_chon, co, an), thieu (tên mục bắt buộc còn thiếu),
	thieu_han (tên mục Bổ sung trong 30 ngày còn thiếu). tt "han": đủ mục bắt buộc, còn mục bổ sung sau."""
	ra = []
	for k, ten, mo in PHAN:
		muc = [m for m in MUC if m[1] == k and che_do.get(m[0], m[3]) != "an"]
		if not muc:
			ra.append({"k": k, "ten": ten, "mo": mo, "tt": "an", "thieu": [], "thieu_han": [], "k_han": []})
			continue
		bb = [m for m in muc if che_do.get(m[0], m[3]) == "bb"]
		dien = any(co_dien_muc(hs, m[0]) for m in muc)
		thieu = [m[2] for m in bb if not du_muc(hs, m[0])]
		han = [m for m in muc if che_do.get(m[0], m[3]) == "han"]
		sau = [m for m in han if not du_muc(hs, m[0])]
		if not bb and not han:
			tt = "co" if dien else "tuy_chon"
		elif not thieu:
			tt = "han" if sau else "xong"
		else:
			tt = "dang" if dien else "chua"
		ra.append({"k": k, "ten": ten, "mo": mo, "tt": tt, "thieu": thieu, "thieu_han": [m[2] for m in sau], "k_han": [m[0] for m in sau]})
	return ra


def cau_con_thieu(thieu, toi_da=3):
	"""THUẦN (v839): dòng phụ thẻ "Hồ sơ của bạn còn thiếu". Mục trùng tên phần (vd "tài khoản
	nhận lương: tài khoản nhận lương") chỉ ghi một lần; ghi tối đa toi_da mục, còn lại "và N mục khác"."""
	ra = []
	for t in thieu or []:
		ten, _, muc = str(t).partition(": ")
		cau = ten if (not muc or muc.strip().lower() == ten.strip().lower()) else "%s (%s)" % (ten, muc)
		cau = cau.strip()
		cau = cau[:1].upper() + cau[1:]
		if cau and cau not in ra:
			ra.append(cau)
	if not ra:
		return ""
	du = len(ra) - toi_da
	return "Còn thiếu: %s%s" % ("; ".join(ra[:toi_da]), " và %d mục khác" % du if du > 0 else "")


def con_thieu(hs, che_do, da_dong_y, ca_han=False):
	"""THUẦN: danh sách việc còn thiếu trước khi Gửi duyệt. ca_han (v943): kể cả mục Bổ sung trong 30
	ngày, cho phần nhắc và bổ sung sau khi duyệt."""
	thieu = []
	for p in tinh_phan(hs, che_do):
		for t in p["thieu"] + (p["thieu_han"] if ca_han else []):
			thieu.append("%s: %s" % (p["ten"], t.lower()))
	if not da_dong_y:
		thieu.insert(0, "Đồng ý cho dùng thông tin hồ sơ")
	return thieu


def nhac_bo_sung(hs, che_do, da_dong_y, ngay_bat_dau, moc_han, hom_nay, cong_viec=None, ngay_moi=None, tai_lai=()):
	"""THUẦN (v943): lời nhắc hoàn thiện hồ sơ cho màn Chấm công, Việc cần làm và màn hồ sơ. MỘT nơi tính
	hạn. None khi đã đủ. Hạn mỗi mục là 30 ngày từ ngày vào làm, hoặc từ ngày mục đó được chuyển sang
	mức này, ngày mời làm hồ sơ (ngay_moi) nếu muộn hơn: người làm lâu năm mới được mời không quá hạn
	ngay ngày đầu. cong_viec: phần Công việc ở tiệm của hồ sơ mời bằng số (ô Email). Lời nhắc lấy hạn sớm nhất trong các mục còn thiếu. Mục Bắt buộc còn thiếu
	(hồ sơ chuyển từ iPOS) không có hạn, chỉ nhắc bổ sung. tai_lai: khe tệp Kế toán cho tải lại, cũng không có hạn."""
	thieu = con_thieu_du(hs, che_do, da_dong_y, cong_viec, True)
	thieu += ["%s: tải lại %s" % (TEN_PHAN[khe_hop_le(k)[0]], ten_khe(k).lower().replace("thpt", "THPT")) for k in tai_lai]
	if not thieu:
		return None
	vao, hn = _ngay(ngay_bat_dau), _ngay(hom_nay)
	khoa = [k for p in tinh_phan(hs, che_do) for k in p["k_han"]]
	if cong_viec is not None and thieu_cong_viec(cong_viec, HAN_CONG_VIEC):
		khoa.append("email")
	ds = [max([d for d in (vao, _ngay(ngay_moi), _ngay((moc_han or {}).get(k))) if d] or [hn]) + timedelta(days=HAN_BO_SUNG_NGAY)
		for k in khoa]
	ra = {"so": len(thieu), "thieu": thieu, "cau": cau_con_thieu(thieu, 2), "han": "", "con": None, "tt": "cho_lam",
		"chu": "Cần bổ sung", "canh_bao": ""}
	if ds:
		con = (min(ds) - hn).days
		ra.update({"han": str(min(ds)), "con": con, "tt": "qua_han" if con < 0 else ("sap_han" if con <= SAP_HAN_BO_SUNG else "cho_lam"),
			"chu": "Quá hạn %d ngày" % -con if con < 0 else ("Hạn hôm nay" if con == 0 else "Còn %d ngày" % con)})
		ra["canh_bao"] = cau_canh_bao(ra["han"], con)
	return ra


def cau_canh_bao(han, con):
	"""THUẦN (v943, anh Việt 22/12/2026: "phải warning là không được chấm công nữa cho sợ mà bổ sung cho
	kịp"): câu cảnh báo ở thẻ Chấm công và màn hồ sơ. Có ngay từ lúc còn hạn, không đợi quá hạn mới nói."""
	if con < 0:
		return "Đã quá hạn từ %s. Bổ sung ngay, nếu không bạn sẽ không được chấm công nữa." % _dmy(han)
	return "%s mà chưa đủ, bạn sẽ không được chấm công nữa." % ("Hết hôm nay" if con == 0 else "Hết ngày %s" % _dmy(han))


def so_phan_xong(phan):
	"""THUẦN: (số phần đã xong, số phần cần điền) cho dòng "1 / 5 phần"."""
	can = [p for p in phan if p["tt"] != "an"]
	return sum(1 for p in can if p["tt"] in ("xong", "co", "tuy_chon")), len(can)


# ------------------------------------------------------------- chuẩn hoá từng phần

def _chu(v, toi_da):
	return re.sub(r"\s+", " ", str(v or "")).strip()[:toi_da]


def _ds(v):
	if isinstance(v, str):
		try:
			v = json.loads(v or "[]")
		except ValueError:
			return None
	return v if isinstance(v, list) else None


def kiem_cong_viec(du_lieu, bo_phan_co, diem_co, loai_nv_co, hom_nay=None):
	"""THUẦN (v917): đọc phần Công việc ở tiệm người mới tự điền. Trả (câu lỗi, giá trị). Lưu dở
	được: ô trống hợp lệ. Mã bộ phận, nơi làm người dùng chọn được kiểm lại ở đây (sổ mẫu lỗi loại
	12). diem_co: {mã điểm: tên}; chi_nhanh lưu TÊN điểm như lời mời cũ."""
	d = dict(du_lieu or {})
	hom_nay = _ngay(hom_nay) or date.today()
	ra = {"ho_ten": _chu(d.get("ho_ten"), 140)}
	bp = str(d.get("bo_phan") or "").strip()
	if bp and bp not in set(bo_phan_co or ()):
		return "Bộ phận đã chọn không còn trong danh mục. Chọn lại bộ phận.", {}
	ra["bo_phan"] = bp
	diem = str(d.get("diem") or "").strip()
	if diem and diem not in (diem_co or {}):
		return "Nơi làm đã chọn không còn trong danh sách. Chọn lại nơi làm.", {}
	ra["chi_nhanh"] = (diem_co or {}).get(diem, "") if diem else ""
	tho = str(d.get("ngay_bat_dau") or "").strip()
	ngay = _ngay(tho)
	if tho and not ngay:
		return "Ngày bắt đầu làm chưa đúng.", {}
	# Nhân viên cũ được mời lại có thể vào làm từ nhiều năm trước; ngày quá xa tương lai là gõ nhầm.
	if ngay and (ngay.year < 2000 or (ngay - hom_nay).days > 366):
		return "Ngày bắt đầu làm chưa đúng: chọn ngày từ năm 2000 tới trong vòng một năm tới.", {}
	ra["ngay_bat_dau"] = str(ngay) if ngay else ""
	lnv = str(d.get("loai_nv") or "").strip()
	if lnv and lnv not in tuple(loai_nv_co or ()):
		return "Chọn loại nhân viên trong danh sách.", {}
	ra["loai_nv"] = lnv
	email = str(d.get("email") or "").strip().lower()
	if email and (not RE_EMAIL_CV.match(email) or len(email) > 140):
		return "Email chưa đúng. Bỏ trống được.", {}
	ra["email"] = email
	return "", ra


def thieu_cong_viec(gt, o=BB_CONG_VIEC):
	"""THUẦN (v917): tên ô của phần Công việc ở tiệm còn trống: ô bắt buộc, hay HAN_CONG_VIEC (v943)."""
	gt = gt or {}
	return [TEN_CONG_VIEC[k] for k in o if not str(gt.get(k) or "").strip()]


def con_thieu_du(hs, che_do, da_dong_y, cong_viec=None, ca_han=False):
	"""THUẦN (v917): con_thieu cộng phần Công việc ở tiệm khi hồ sơ có phần đó (cong_viec không
	None). MỘT nơi tính danh sách còn thiếu cho màn, Gửi duyệt và Việc cần làm."""
	thieu = con_thieu(hs, che_do, da_dong_y, ca_han)
	if cong_viec is None:
		return thieu
	cv = ["%s: %s" % (TEN_PHAN[PHAN_CV], t.lower()) for t in thieu_cong_viec(cong_viec, BB_CONG_VIEC + (HAN_CONG_VIEC if ca_han else ()))]
	if thieu and thieu[0] == "Đồng ý cho dùng thông tin hồ sơ":
		return thieu[:1] + cv + thieu[1:]
	return cv + thieu


def chuan_phan(phan, du_lieu, hom_nay=None, ds_cu=None):
	"""THUẦN: kiểm và chuẩn hoá ô của một phần. Trả (câu lỗi, giá trị). Lưu dở được: ô
	trống là hợp lệ, ô đã điền phải đúng dạng.
	ds_cu: danh sách bằng và chứng chỉ đang lưu, để giữ đúng khe tệp của từng dòng."""
	if phan not in O_PHAN:
		return "Không có phần này.", {}
	d = dict(du_lieu or {})
	hom_nay = _ngay(hom_nay) or date.today()
	ra = {}
	for o, toi_da in O_PHAN[phan]:
		if o in ("bang_cap", "chung_chi", "khong_co_bang_thpt"):
			continue
		ra[o] = _chu(d.get(o), toi_da) if toi_da else d.get(o)
	if phan == "co_ban":
		ns = _ngay(ra["ngay_sinh"])
		if ra["ngay_sinh"] and not ns:
			return "Ngày sinh chưa đúng.", {}
		if ns and not (15 <= (hom_nay - ns).days // 365.25 <= 80):
			return "Ngày sinh chưa đúng: người lao động phải từ 15 tuổi.", {}
		ra["ngay_sinh"] = str(ns) if ns else ""
		if ra["gioi_tinh"] and ra["gioi_tinh"] not in GIOI_TINH:
			return "Chọn giới tính trong danh sách.", {}
	elif phan == "cccd":
		so = re.sub(r"\s", "", ra["so_cccd"])
		if so and not (RE_SO.match(so) and len(so) in (9, 12)):
			return "Số căn cước gồm 12 chữ số (chứng minh nhân dân cũ 9 chữ số).", {}
		ra["so_cccd"] = so
		nc = _ngay(ra["ngay_cap"])
		if ra["ngay_cap"] and (not nc or nc > hom_nay):
			return "Ngày cấp căn cước chưa đúng.", {}
		ra["ngay_cap"] = str(nc) if nc else ""
	elif phan == "ngan_hang":
		so = re.sub(r"[\s.-]", "", ra["so_tai_khoan"])
		if so and not (RE_SO.match(so) and 6 <= len(so) <= 20):
			return "Số tài khoản chỉ gồm chữ số, từ 6 tới 20 số.", {}
		ra["so_tai_khoan"] = so
		# Tên chủ tài khoản ngân hàng ghi in hoa không dấu, đúng như trên thẻ.
		ra["chu_tai_khoan"] = khong_dau(ra["chu_tai_khoan"]).upper()
	elif phan == "hoc_van":
		if ra["trinh_do"] and ra["trinh_do"] not in TRINH_DO:
			return "Chọn trình độ trong danh sách.", {}
		ra["khong_co_bang_thpt"] = 1 if str(d.get("khong_co_bang_thpt") or "0") in ("1", "true", "True") else 0
		if ra["trinh_do"] == "Dưới THPT":
			ra["khong_co_bang_thpt"], ra["ly_do_khong_bang"] = 0, ""
		if ra["khong_co_bang_thpt"] and len(ra["ly_do_khong_bang"]) < 3:
			return "Chọn Không có bằng THPT thì ghi lý do (ví dụ mất bằng, đang làm lại).", {}
		hh = _ngay(ra["kham_sk_het_han"])
		if ra["kham_sk_het_han"] and not hh:
			return "Ngày hết hạn giấy khám sức khoẻ chưa đúng.", {}
		ra["kham_sk_het_han"] = str(hh) if hh else ""
		cu = ds_cu or {}
		for ten_ds, tien_to in (("bang_cap", "bang"), ("chung_chi", "chung_chi")):
			ds = _ds(d.get(ten_ds))
			if ds is None:
				ds = []
			if len(ds) > TOI_DA_DS:
				return "Tối đa %d dòng." % TOI_DA_DS, {}
			id_cu = {int(x.get("id") or 0) for x in (cu.get(ten_ds) or []) if isinstance(x, dict)}
			sach, dung = [], set()
			for x in ds:
				if not isinstance(x, dict):
					return "Danh sách bằng cấp chưa đúng.", {}
				i = int(x.get("id") or 0)
				if i in dung or not (1 <= i <= 99):
					i = 0
				if not i:
					i = max(id_cu | dung | {0}) + 1
					if i > 99:
						return "Danh sách quá dài.", {}
				dung.add(i)
				if ten_ds == "bang_cap":
					nam = _chu(x.get("nam"), 4)
					if nam and not (RE_SO.match(nam) and 1950 <= int(nam) <= hom_nay.year + 1):
						return "Năm tốt nghiệp chưa đúng.", {}
					dong = {"id": i, "truong": _chu(x.get("truong"), 140), "nganh": _chu(x.get("nganh"), 140), "nam": nam}
					if not (dong["truong"] or dong["nganh"]):
						return "Ghi trường hoặc ngành cho mỗi bằng.", {}
				else:
					hh = _ngay(x.get("het_han"))
					if x.get("het_han") and not hh:
						return "Ngày hết hạn chứng chỉ chưa đúng.", {}
					dong = {"id": i, "ten": _chu(x.get("ten"), 140), "het_han": str(hh) if hh else ""}
					if not dong["ten"]:
						return "Ghi tên cho mỗi chứng chỉ.", {}
				dong["khe"] = "%s_%d" % (tien_to, i)
				sach.append(dong)
			ra[ten_ds] = sach
	elif phan == "them":
		sdt = re.sub(r"[\s.-]", "", ra["sdt_khan_cap"])
		if sdt and not RE_SDT.match(sdt):
			return "Số điện thoại khẩn cấp chưa đúng.", {}
		ra["sdt_khan_cap"] = sdt
		if ra["hon_nhan"] and ra["hon_nhan"] not in HON_NHAN:
			return "Chọn tình trạng hôn nhân trong danh sách.", {}
		mst = re.sub(r"[\s.-]", "", ra["ma_so_thue"])
		# Mã số thuế cá nhân: 10 số, 13 số (10 + 3), hoặc số định danh 12 số từ 01/07/2025.
		if mst and not (RE_SO.match(mst) and len(mst) in (10, 12, 13)):
			return "Mã số thuế cá nhân gồm 10, 12 hoặc 13 chữ số.", {}
		ra["ma_so_thue"] = mst
	return "", ra


def khe_bi_bo(ds_cu, ds_moi):
	"""THUẦN: khe tệp của các dòng bằng, chứng chỉ vừa bị xoá khỏi danh sách (để xoá tệp)."""
	con = {x.get("khe") for x in ds_moi or [] if isinstance(x, dict)}
	return [x.get("khe") for x in ds_cu or [] if isinstance(x, dict) and x.get("khe") and x.get("khe") not in con]


# ------------------------------------------------------------- bước và quyền

VIEC = ("luu", "gui", "duyet", "tra_lai")


def nguoi_duyet_duoc(vai, co_tk_pns):
	"""THUẦN: bộ vai này duyệt hồ sơ được không. Có tài khoản Phòng Nhân sự trong Cài đặt thì
	chỉ Phòng Nhân sự; chưa có (ô để trống) thì Kế toán hoặc giám đốc duyệt (v787, anh Việt chốt
	11/12/2026: Phòng Nhân sự bên ngoài chỉ nhận dữ liệu tính lương, không duyệt hồ sơ)."""
	from vagabond.onboard import VAI_PNS
	vai = set(vai or ())
	if co_tk_pns:
		return VAI_PNS in vai
	return bool(vai & (VAI_GIAM_DOC | VAI_KE_TOAN))


def tu_duyet_chu(vai, la_chu):
	"""THUẦN v794: giám đốc gửi hồ sơ của chính mình thì duyệt luôn, không chờ người khác."""
	return bool(la_chu) and bool(set(vai or ()) & VAI_GIAM_DOC)


def xem_duoc(vai, la_chu):
	"""THUẦN: ai mở được hồ sơ có giấy tờ."""
	from vagabond.onboard import VAI_PNS
	vai = set(vai or ())
	return bool(la_chu or VAI_PNS in vai or vai & (VAI_GIAM_DOC | VAI_KE_TOAN))


def thao_tac_duoc(vai):
	"""Ai làm được thao tác GHI trên hồ sơ không phải của mình (chuyển hồ sơ từ iPOS, mời tạo tài
	khoản, gửi lại email mời): Kế toán, giám đốc; Phòng Nhân sự chỉ khi bật "Phòng Nhân sự duyệt
	trên app" (onboard.pns_thao_tac_duoc). Công tắc tắt thì Phòng Nhân sự chỉ xem (xem_duoc)."""
	from vagabond import onboard
	vai = set(vai or ())
	return bool(vai & (VAI_GIAM_DOC | VAI_KE_TOAN)) or onboard.pns_thao_tac_duoc(vai)


def kiem_viec(tt, viec, la_chu, duyet_duoc):
	"""THUẦN: (câu lỗi, trạng thái mới)."""
	tt = tt or CHUA_GUI
	if viec in ("luu", "gui"):
		if not la_chu:
			return "Chỉ chính người mới điền hồ sơ của mình.", tt
		if tt == CHO_DUYET:
			return "Hồ sơ đang chờ Phòng Nhân sự duyệt. Bị trả lại thì mới sửa được.", tt
		if tt == DA_DUYET:
			return "Hồ sơ đã duyệt và đã khoá. Cần đổi thông tin thì báo Phòng Nhân sự.", tt
		return "", (CHO_DUYET if viec == "gui" else tt)
	if viec in ("duyet", "tra_lai"):
		if not duyet_duoc:
			return "Bạn không duyệt được hồ sơ nhân sự.", tt
		if tt != CHO_DUYET:
			return "Hồ sơ đang ở bước %s, không còn chờ duyệt." % tt.lower(), tt
		return "", (DA_DUYET if viec == "duyet" else TRA_LAI)
	return "Thao tác không có.", tt


SAU_VIEC = {"gui": (CHO_DUYET, DA_DUYET), "duyet": (DA_DUYET,), "tra_lai": (TRA_LAI,)}


def da_xu_ly_truoc(viec, tt):
	"""THUẦN: bấm hai lần, hai người cùng bấm: lần sau thấy màn mới, không báo lỗi đỏ."""
	return tt in SAU_VIEC.get(viec, ())


def doi_email_duoc(tt):
	"""THUẦN: còn đổi email người mới (và tài khoản nhận hồ sơ) được không. Chỉ khi hồ sơ chưa
	gửi lần nào: đã gửi duyệt thì hồ sơ đã do chính chủ tài khoản điền (Codex #635)."""
	return (tt or CHUA_GUI) == CHUA_GUI


def phan_sua_duoc(tt, phan, tra):
	"""THUẦN: phần này còn sửa được không. Bị trả lại thì chỉ mở lại đúng phần bị trả."""
	if tt == CHUA_GUI or not tt:
		return True
	if tt == TRA_LAI:
		return phan in (tra or [])
	return False


def co_bo_sung(tt, la_chu, thieu):
	"""THUẦN (v793, Codex #741): hồ sơ Đã duyệt mà còn thiếu (duyệt thay theo iPOS khi nhân viên
	chưa tự gửi) thì chính chủ còn đường xác nhận đồng ý và bổ sung mục còn thiếu."""
	return tt == DA_DUYET and bool(la_chu) and bool(thieu)


def _rong(v):
	if v is None:
		return True
	if isinstance(v, (list, dict)):
		return not v
	if isinstance(v, (int, float)) and not isinstance(v, bool):
		return v == 0
	return str(v).strip() in ("", "[]", "{}", "0")


def _cung(a, b):
	if isinstance(a, str) and a.strip()[:1] in ("[", "{"):
		try:
			a = json.loads(a)
		except ValueError:
			pass
	if isinstance(b, str) and b.strip()[:1] in ("[", "{"):
		try:
			b = json.loads(b)
		except ValueError:
			pass
	if isinstance(a, (list, dict)) or isinstance(b, (list, dict)):
		return json.dumps(a, sort_keys=True, ensure_ascii=False) == json.dumps(b, sort_keys=True, ensure_ascii=False)
	return str(a if a is not None else "").strip()[:10 if _la_ngay(a) else None] == str(b if b is not None else "").strip()[:10 if _la_ngay(b) else None]


def _la_ngay(v):
	return isinstance(v, (date, datetime)) or bool(re.match(r"^\d{4}-\d{2}-\d{2}", str(v or "")))


TEN_O_NH = {"ngan_hang": "ngân hàng", "so_tai_khoan": "số tài khoản", "chu_tai_khoan": "tên chủ tài khoản"}


def giu_o_da_co(cu, moi):
	"""THUẦN: bổ sung sau duyệt chỉ điền ô còn trống. Ô đã có giá trị giữ NGUYÊN giá trị cũ (không
	chuẩn hoá lại, không cắt; Codex #741 vòng 4: địa chỉ iPOS có hai khoảng trắng). Trả (bản ghi,
	các ô bị bỏ qua vì người dùng gửi khác giá trị đã duyệt)."""
	ra, bo = {}, []
	for k, v in (moi or {}).items():
		if _rong(cu.get(k)):
			ra[k] = v
		else:
			ra[k] = cu.get(k)
			if not _cung(cu.get(k), v):
				bo.append(k)
	return ra, bo


def giu_ds(cu, moi, tep):
	"""THUẦN (v943): bổ sung sau duyệt trên danh sách bằng, chứng chỉ: dòng đã có tệp giữ nguyên, dòng
	chưa có tệp thì thêm, sửa, bỏ được (nếu không, lưu một dòng xong là hết chỗ thêm dòng thứ hai)."""
	khoa = [x for x in cu or [] if isinstance(x, dict) and (tep or {}).get(x.get("khe"))]
	da = {x.get("khe") for x in khoa}
	return khoa + [x for x in moi or [] if x.get("khe") not in da]


def o_giu_nguyen(phan, goc, moi):
	"""THUẦN (v945): tên các ô đã duyệt mà người dùng gửi giá trị khác, để màn nói rõ là chưa đổi. So sau
	khi chuẩn hoá cả hai bên, khác nhau ở dấu cách hay chữ hoa thì không tính."""
	_loi, cu = chuan_phan(phan, goc)
	return [TEN_O_NH[o] for o in TEN_O_NH if not _rong(goc.get(o)) and not _cung(cu.get(o, goc.get(o)), moi.get(o))]


def kiem_tra_lai(phan, ly_do):
	"""THUẦN: trả lại phải chọn ít nhất một phần có thật và ghi lý do."""
	ds = [p for p in (phan or []) if p in TEN_PHAN]
	if not ds:
		return "Chọn phần cần sửa.", []
	if len(str(ly_do or "").strip()) < 3:
		return "Ghi lý do để người mới biết sửa gì.", []
	sach = []
	for p in ds:
		if p not in sach:
			sach.append(p)
	return "", sach


NHAN_TT = {CHUA_GUI: ("Chưa gửi", "y"), CHO_DUYET: ("Chờ duyệt", "y"), TRA_LAI: ("Bị trả lại", "r"),
	DA_DUYET: ("Đã duyệt", "g")}


def nhan_ho_so(tt):
	"""THUẦN: nhãn trạng thái hồ sơ (chữ, màu r đỏ, y vàng, g xanh)."""
	return NHAN_TT.get(tt or CHUA_GUI, ("Chưa gửi", "y"))


def an_so(so):
	"""THUẦN: chỉ hiện 4 số cuối số tài khoản, số căn cước trên màn danh sách."""
	s = re.sub(r"\D", "", str(so or ""))
	return ("số cuối " + s[-4:]) if len(s) >= 4 else ""


def han_hoan_thien(ngay_bat_dau, nhac_truoc, hom_nay):
	"""THUẦN: dòng việc của người mới: (tt, câu hạn). Còn ít hơn hoặc bằng `nhac_truoc`
	ngày tới ngày đi làm thì sắp hạn; qua ngày đi làm thì quá hẹn. nhac_truoc 0 là
	không nhắc sớm."""
	nbd, hn = _ngay(ngay_bat_dau), _ngay(hom_nay)
	if not nbd or not hn:
		return "cho_lam", ""
	con = (nbd - hn).days
	cau = "Hạn %s, trước ngày đi làm" % nbd.strftime("%d/%m")
	if con < 0:
		return "qua_han", "Đã qua ngày đi làm %s" % nbd.strftime("%d/%m")
	if nhac_truoc and con <= int(nhac_truoc):
		return "sap_han", cau
	return "cho_lam", cau


def giay_sap_het_han(hs, so_ngay, hom_nay):
	"""THUẦN: giấy tờ có ngày hết hạn trong `so_ngay` ngày tới (hoặc đã hết). Trả list
	(tên giấy, ngày hết hạn). so_ngay 0 là không nhắc."""
	if not so_ngay:
		return []
	hn = _ngay(hom_nay)
	ra = []
	ds = [("Giấy khám sức khoẻ", (hs or {}).get("kham_sk_het_han"))]
	for x in (hs or {}).get("chung_chi") or []:
		if isinstance(x, dict):
			ds.append((x.get("ten") or "Chứng chỉ", x.get("het_han")))
	for ten, hh in ds:
		d = _ngay(hh)
		if d and hn and (d - hn).days <= int(so_ngay):
			ra.append((ten, str(d)))
	return ra


def den_han_xoa(ngay_nghi, giu_ngay, hom_nay):
	"""THUẦN: tới hạn xoá giấy tờ chưa: nghỉ việc từ ngày `ngay_nghi`, giữ `giu_ngay` ngày."""
	nn, hn = _ngay(ngay_nghi), _ngay(hom_nay)
	if not nn or not hn or giu_ngay is None:
		return False
	return hn >= nn + timedelta(days=int(giu_ngay))


def tach_ten(ho_ten):
	"""THUẦN: họ tên Việt cho Employee: first_name giữ cả họ tên (ERPNext ghép lại đúng thứ
	tự), không tách họ, đệm, tên để khỏi đảo thứ tự."""
	return _chu(ho_ten, 140)


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

O_NGAY = ("ngay_sinh", "ngay_cap", "kham_sk_het_han")
O_JSON = ("tep", "bang_cap", "chung_chi", "phan_tra_lai", "nhat_ky")


def _vai():
	return set(frappe.get_roles())


def _cd_tho():
	from vagabond import onboard
	return onboard._cai_dat_tho()


def _cd():
	return lay_cai_dat(_cd_tho())


def _co_tk_pns():
	from vagabond import onboard
	return onboard.pns_lam_tren_app()


def _co_tuyen_dung():
	from vagabond import tuyen_dung
	return tuyen_dung.co_quyen()


# Ca bench gán danh sách hồ sơ của ca vào đây để phép so trùng (gọi cả gián tiếp qua _cho_man,
# luu_phan, gui) không đọc hồ sơ thật trên site (sổ mẫu lỗi loại 15). None: đọc toàn bộ.
_PHAM_VI_TRUNG = None


def _so_trung(doc):
	"""Các hồ sơ khác cùng số căn cước, chia (còn hiệu lực, mã hồ sơ cũ của người đã nghỉ)
	theo ho_so_tu_kiem.chia_trung (chỉ số 12 chữ số; số rỗng không tính). Đọc đủ, không giới hạn."""
	so = str(doc.get("so_cccd") or "").strip()
	if len(so) != 12:
		return 0, []
	loc = {"so_cccd": so, "name": ["!=", doc.name]}
	if _PHAM_VI_TRUNG is not None:
		loc = [[DT, "so_cccd", "=", so], [DT, "name", "!=", doc.name], [DT, "name", "in", list(_PHAM_VI_TRUNG) or [""]]]
	ds = frappe.get_all(DT, filters=loc, fields=["name", "nhan_vien"], limit_page_length=0)
	nv = [d.nhan_vien for d in ds if d.nhan_vien]
	tt = {e.name: e.status for e in frappe.get_all("Employee", filters={"name": ["in", nv]}, fields=["name", "status"],
		limit_page_length=0)} if nv else {}
	return tk.chia_trung([{"name": d.name, "nv_trang_thai": tt.get(d.nhan_vien) or ""} for d in ds])


def xem_doi_chieu(vai, duyet_duoc):
	"""THUẦN: ai được thấy chi tiết đối chiếu của máy kiểm (mã hồ sơ cũ, người đã nghỉ)."""
	return bool(duyet_duoc) or bool(set(vai or ()) & (VAI_GIAM_DOC | VAI_KE_TOAN))


def _tu_kiem(doc):
	"""v787: máy kiểm hồ sơ (ho_so_tu_kiem.tong_hop) từ các ô đang lưu."""
	con, cu = _so_trung(doc)
	return tk.tong_hop(_hs(doc), doc.ho_ten, con, cu)


def _do_anh(du):
	"""Số đo ảnh căn cước gốc (trước khi nén). Ảnh không đọc được thì để _nen_anh báo lỗi."""
	import io

	from PIL import Image, ImageOps
	try:
		return tk.do_anh(ImageOps.exif_transpose(Image.open(io.BytesIO(du))))
	except Exception:
		return None


def _bay_gio():
	return frappe.utils.now_datetime()


def _hom_nay():
	return frappe.utils.getdate(frappe.utils.nowdate())


def _ten(u):
	from frappe.utils import get_fullname
	return get_fullname(u) if u else ""


def _j(v, mac_dinh):
	if isinstance(v, (dict, list)):
		return v
	try:
		r = json.loads(v or "null")
	except ValueError:
		return mac_dinh
	return r if isinstance(r, type(mac_dinh)) else mac_dinh


def _hs(doc):
	"""Dữ liệu hồ sơ dạng dict cho các phép thuần (JSON đã đọc ra)."""
	ra = {}
	for phan in O_PHAN.values():
		for o, _t in phan:
			ra[o] = doc.get(o)
	for o in O_NGAY:
		ra[o] = str(doc.get(o))[:10] if doc.get(o) else ""
	ra["tep"] = _j(doc.get("tep"), {})
	ra["bang_cap"] = _j(doc.get("bang_cap"), [])
	ra["chung_chi"] = _j(doc.get("chung_chi"), [])
	ra["khong_co_bang_thpt"] = int(doc.get("khong_co_bang_thpt") or 0)
	return ra


def _doc_khoa(ma):
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy hồ sơ nhân sự %s." % (ma or ""))
	return frappe.get_doc(DT, ma)


def _luu(doc):
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_ho_so = True
	doc.save(ignore_permissions=True)


def _ghi_nk(doc, viec, ghi_chu=""):
	nk = _j(doc.get("nhat_ky"), [])
	nk.append({"luc": str(_bay_gio())[:16], "nguoi": _ten(frappe.session.user), "viec": viec,
		"ghi_chu": str(ghi_chu or "")[:300]})
	doc.nhat_ky = json.dumps(nk[-60:], ensure_ascii=False)


def _chu_la_giam_doc(doc):
	"""Người đứng tên hồ sơ (tài khoản của chủ hồ sơ) có vai giám đốc."""
	u = getattr(doc, "nguoi_dung", None)
	return bool(u) and bool(set(frappe.get_roles(u)) & VAI_CHU_GIAM_DOC)


def muc_cua(doc, cd=None):
	"""MỘT nơi lấy chế độ mục cho một hồ sơ (cài đặt chung, miễn giấy tờ cho hồ sơ giám đốc)."""
	return che_do_cua((cd or _cd())["muc"], _chu_la_giam_doc(doc))


def _la_chu(doc):
	return bool(doc.nguoi_dung) and doc.nguoi_dung == frappe.session.user


def _kiem_xem(doc):
	if not xem_duoc(_vai(), _la_chu(doc)):
		frappe.throw("Hồ sơ nhân sự có giấy tờ cá nhân nên chỉ mở cho chính người đó, Kế toán, giám đốc và Phòng Nhân sự.",
			frappe.PermissionError)


def _xung_dot(doc, ban_luu):
	if ban_luu is None or ban_luu == "":
		return False
	try:
		return int(ban_luu) != int(doc.ban_luu or 0)
	except (TypeError, ValueError):
		return True


def _cong_viec(doc):
	"""v917: giá trị phần Công việc ở tiệm, hoặc None khi hồ sơ không có phần này."""
	if not int(doc.get("nv_tu_dien") or 0):
		return None
	return {"ho_ten": doc.ho_ten or "", "bo_phan": doc.bo_phan or "", "ten_bo_phan": doc.ten_bo_phan or "",
		"chi_nhanh": doc.chi_nhanh or "", "ngay_bat_dau": str(doc.ngay_bat_dau or "")[:10], "loai_nv": doc.get("loai_nv") or "",
		"email": doc.email or ""}


def _thieu_cua(doc):
	return con_thieu_du(_hs(doc), muc_cua(doc), _da_dong_y(doc), _cong_viec(doc))


def nhac_cua(doc, cd=None):
	"""v943: lời nhắc hoàn thiện hồ sơ của một hồ sơ (None khi đủ, hay giấy tờ đã xoá sau nghỉ việc). MỘT nguồn
	cho thẻ ở Chấm công, Việc cần làm và tin quá hạn. v1101: hồ sơ của giám đốc thì không nhắc gì."""
	return None if _chu_la_giam_doc(doc) else _con_bo_sung(doc, cd)


def _con_bo_sung(doc, cd=None):
	"""Phần còn bổ sung được, kể cả hồ sơ không bị nhắc: giám đốc vẫn tự mở hồ sơ xác nhận đồng ý, tải lại tệp."""
	if int(doc.get("da_xoa_giay_to") or 0):
		return None
	cd = cd or _cd()
	return nhac_bo_sung(_hs(doc), muc_cua(doc, cd), _da_dong_y(doc), doc.get("ngay_bat_dau"), cd.get("moc_han"), _hom_nay(),
		_cong_viec(doc), str(doc.get("creation") or "")[:10], _tai_lai(doc, cd))


def _tai_lai(doc, cd=None):
	return tep_cho_tai_lai(_j(doc.get("tep"), {}), muc_cua(doc, cd)) if doc.get("trang_thai") == DA_DUYET else []


def _thay_duoc(doc, khe):
	"""v943: chính chủ thay được tệp ở khe này sau khi hồ sơ đã duyệt (thay_tep_duoc)."""
	return not int(doc.get("da_xoa_giay_to") or 0) and thay_tep_duoc(doc.trang_thai, _la_chu(doc), _j(doc.get("tep"), {}).get(khe), _bay_gio())


def _cho_mo_lai(doc):
	"""v943: người đang mở bấm được Cho tải lại trên hồ sơ này: hồ sơ đã duyệt, giấy tờ còn giữ."""
	return doc.trang_thai == DA_DUYET and not int(doc.get("da_xoa_giay_to") or 0) and thao_tac_duoc(_vai())


def nhac_cham_cong(ma):
	"""v943: thẻ nhắc ở màn Chấm công (cham_cong.cua_toi gọi với hồ sơ đã nối của chính người đang dùng)."""
	doc = frappe.get_doc(DT, ma)
	ra = nhac_cua(doc)
	if ra:
		ra.pop("thieu")
		ra.update({"ma": doc.name, "cho_duyet": 1 if doc.trang_thai == CHO_DUYET else 0})
		if ra["cho_duyet"]:
			# Đang chờ duyệt thì nhân viên chưa bổ sung được: không doạ người không làm gì được.
			ra["canh_bao"] = ""
	return ra


def _bo_sung(doc):
	return co_bo_sung(doc.trang_thai, _la_chu(doc), _con_bo_sung(doc) if doc.trang_thai == DA_DUYET else None)


def _phan_mo(doc, phan, cd=None):
	"""Phần này mở để ghi không: luật thường (phan_sua_duoc) hoặc bổ sung sau duyệt khi phần còn thiếu."""
	if phan_sua_duoc(doc.trang_thai, phan, _j(doc.get("phan_tra_lai"), [])):
		return True
	if not doc.flags.get("vgb_bo_sung"):
		return False
	cd = cd or _cd()
	return any(p["k"] == phan and (p["thieu"] or p["thieu_han"]) for p in tinh_phan(_hs(doc), muc_cua(doc, cd)))


def _da_dong_y(doc):
	return (doc.get("dong_y_phien_ban") or "") == PHIEN_BAN_DONG_Y and bool(doc.get("dong_y_luc"))


def _email_tt(doc):
	if not doc.get("email_moi"):
		return ""
	from vagabond.onboard import tinh_trang_email
	return tinh_trang_email(frappe.db.get_value("Email Queue", doc.email_moi, "status"))


def _cho_man(doc):
	vai = _vai()
	cd = _cd()
	la_chu = _la_chu(doc)
	duyet_duoc = nguoi_duyet_duoc(vai, _co_tk_pns())
	hs = _hs(doc)
	hs["ngan_hang"] = _ten_nh(hs.get("ngan_hang"))
	tra = _j(doc.get("phan_tra_lai"), [])
	tt = doc.trang_thai or CHUA_GUI
	muc = muc_cua(doc, cd)
	phan = tinh_phan(hs, muc)
	nhac = nhac_cua(doc, cd)
	bo_sung = co_bo_sung(tt, la_chu, _con_bo_sung(doc, cd))
	tai_lai = _tai_lai(doc, cd)
	for p in phan:
		p["sua"] = 1 if la_chu and (phan_sua_duoc(tt, p["k"], tra) or (bo_sung and (p["thieu"] or p["thieu_han"]))) else 0
		p["bi_tra"] = 1 if tt == TRA_LAI and p["k"] in tra else 0
		p["tai_lai"] = [ten_khe(k) for k in tai_lai if khe_hop_le(k)[0] == p["k"]]
	xong, tong = so_phan_xong(phan)
	da = _da_dong_y(doc)
	quyen = {v: 0 if kiem_viec(tt, v, la_chu, duyet_duoc)[0] else 1 for v in VIEC}
	if bo_sung:
		quyen["luu"] = 1
	tep = {k: {"ten": v.get("ten"), "kb": v.get("kb"), "loai": v.get("loai"),
		"mo_lai": (v.get("mo_lai") or {}).get("ly_do") if k in tai_lai else "", "thay": 1 if _thay_duoc(doc, k) else 0}
		for k, v in hs["tep"].items() if isinstance(v, dict)}
	hs["tep"] = tep
	return {
		"ma": doc.name, "trang_thai": tt, "nhan": list(nhan_ho_so(tt)), "ban_luu": int(doc.ban_luu or 0),
		"la_chu": 1 if la_chu else 0, "duyet_duoc": 1 if duyet_duoc else 0, "quyen": quyen,
		"ho_ten": doc.ho_ten or "", "email": doc.email or "", "sdt": doc.sdt or "", "ten_bo_phan": doc.ten_bo_phan or "",
		"ngay_bat_dau": str(doc.ngay_bat_dau or "")[:10], "het_thu_viec": str(doc.het_thu_viec or "")[:10],
		"nhan_vien": doc.nhan_vien or "", "phan": phan, "xong": xong, "tong": tong, "che_do": muc,
		"ho_so": hs, "da_dong_y": 1 if da else 0, "bo_sung": 1 if bo_sung else 0, "nhac": nhac, "cho_mo_lai": 1 if _cho_mo_lai(doc) else 0, "dong_y_luc": str(doc.dong_y_luc or "")[:16],
		"loi_dong_y": LOI_DONG_Y.format(ngay=cd["giu_giay_to_ngay"]), "phien_ban_dong_y": PHIEN_BAN_DONG_Y,
		"thieu": con_thieu_du(hs, muc, da, _cong_viec(doc)), "phan_tra_lai": tra, "ly_do_tra_lai": doc.ly_do_tra_lai or "",
		"email_tt": _email_tt(doc), "da_xoa_giay_to": int(doc.da_xoa_giay_to or 0), "nguon": doc.get("nguon") or "",
		"nen": {"canh_dai": cd["nen_canh_dai"], "kb": cd["nen_kb"]},
		"chon": {"trinh_do": TRINH_DO, "gioi_tinh": GIOI_TINH, "hon_nhan": HON_NHAN},
		"nhat_ky": list(reversed(_j(doc.get("nhat_ky"), [])))[:20],
		# v702: kết quả thử việc chỉ chính người đó thấy trên hồ sơ của mình (Điều 27 Bộ luật
		# Lao động: người lao động được báo kết quả), không có điểm, nhận xét, lương.
		"thu_viec": _ket_qua_tv(doc) if la_chu else None,
		# v787: máy tự kiểm (số căn cước, ngày cấp, chủ tài khoản, ảnh) và ai duyệt hồ sơ.
		# Nghiệm thu #737: chi tiết đối chiếu (mã, trạng thái hồ sơ khác) chỉ cho người duyệt đang được
		# giao hoặc Kế toán, giám đốc; người nộp và tài khoản chỉ xem nhận câu chung.
		"tu_kiem": _tu_kiem(doc) if xem_doi_chieu(vai, duyet_duoc) else tk.ban_cho_nguoi_nop(_tu_kiem(doc)),
		"nguoi_duyet_chu": "Phòng Nhân sự" if _co_tk_pns() else "Kế toán hoặc giám đốc",
		# v889 (anh Việt 17/12/2026): bàn giao tài sản xong thì hồ sơ có tài sản đang giữ, bấm sang máy.
		"tai_san": _tai_san(doc),
		"phieu_phat": _phieu_phat(doc),
		# v917: phần Công việc ở tiệm của hồ sơ mời bằng số (None khi không có).
		"cong_viec": _cong_viec_cho_man(doc, tt, tra, la_chu, bo_sung),
		# v944: hồ sơ đã duyệt, chính chủ tự sửa liên hệ và gửi tài khoản nhận lương mới (lich_su_ns).
		"tu_sua": 1 if la_chu and tt == DA_DUYET else 0,
		"tk_cho": _tk_cho(doc) if tt == DA_DUYET else None,
	}


def _tk_cho(doc):
	from vagabond import lich_su_ns
	return lich_su_ns.tai_khoan_cho(doc.name)


def _cong_viec_cho_man(doc, tt, tra, la_chu, bo_sung=False):
	gt = _cong_viec(doc)
	if gt is None:
		return None
	from vagabond import moi_nhan_vien as mnv
	sua = 1 if la_chu and phan_sua_duoc(tt, PHAN_CV, tra) else 0
	sau = thieu_cong_viec(gt, HAN_CONG_VIEC)
	# sua_email (v943): hồ sơ đã duyệt mà chưa có email thì chính chủ chỉ điền thêm được ô này.
	ra = {"gt": gt, "thieu": thieu_cong_viec(gt), "thieu_han": sau, "sua_email": 1 if bo_sung and sau and not sua else 0, "sua": sua, "bi_tra": 1 if tt == TRA_LAI and PHAN_CV in tra else 0,
		"ten": TEN_PHAN[PHAN_CV]}
	if sua:
		ra["chon"] = {"bo_phan": mnv._ds_bo_phan(), "diem": [{"k": k, "ten": t} for k, t in mnv._diem_co().items()],
			"loai_nv": list(mnv.LOAI_NV)}
	return ra


def _phieu_phat(doc):
	"""v1273: phiếu phạt đã duyệt, chỉ chính chủ thấy ở hồ sơ của mình; quản lý xem ở Biến động nhân sự."""
	if not _la_chu(doc) or not doc.nhan_vien:
		return []
	try:
		from vagabond import phieu_phat_ns
		return phieu_phat_ns.cua_nguoi(doc.nhan_vien)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_nhan_su: phiếu phạt")
		return []


def _tai_san(doc):
	if not doc.nhan_vien:
		return None
	try:
		from vagabond import tai_san_ban_giao
		return tai_san_ban_giao.cua_nhan_vien(doc.nhan_vien)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_nhan_su: tai san")
		return None


def _ket_qua_tv(doc):
	from vagabond import thu_viec
	return thu_viec.ket_qua_cua(doc.onboard)


def _ket_qua(doc, them=None):
	ra = _cho_man(doc)
	if them:
		ra[them] = 1
	return ra


def _mo_de_sua(ma, ban_luu, viec="luu", khe=None):
	"""Khoá dòng, kiểm quyền xem trước mọi nhánh trả màn, rồi kiểm bước. khe: tệp sắp tải (v943, thay
	tệp trên hồ sơ đã duyệt)."""
	doc = _doc_khoa(ma)
	_kiem_xem(doc)
	if _xung_dot(doc, ban_luu):
		return doc, _ket_qua(doc, "xung_dot")
	loi, _moi = kiem_viec(doc.trang_thai, viec, _la_chu(doc), nguoi_duyet_duoc(_vai(), _co_tk_pns()))
	if loi and viec == "luu" and (_bo_sung(doc) or (khe and _thay_duoc(doc, khe))):
		# v793, Codex #741: hồ sơ duyệt thay theo iPOS còn thiếu: chính chủ đồng ý, bổ sung ô trống.
		doc.flags.vgb_bo_sung = True
		return doc, None
	if loi:
		# Bấm Gửi duyệt hai lần: lần sau thấy màn mới, không báo lỗi đỏ.
		if viec == "gui" and _la_chu(doc) and da_xu_ly_truoc(viec, doc.trang_thai):
			return doc, _ket_qua(doc, "da_xu_ly")
		frappe.throw(loi)
	return doc, None


@frappe.whitelist()
def cua_toi():
	"""Hồ sơ nhân sự của người đang đăng nhập (mới nhất)."""
	ma = frappe.db.get_value(DT, {"nguoi_dung": frappe.session.user}, "name", order_by="creation desc")
	if not ma:
		return {"khong_co": 1}
	return _cho_man(frappe.get_doc(DT, ma))


@frappe.whitelist()
def xem(ma=None):
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy hồ sơ nhân sự.")
	doc = frappe.get_doc(DT, ma)
	_kiem_xem(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def dong_y(ma=None, ban_luu=None):
	"""Người mới đọc và bấm đồng ý cho dùng thông tin hồ sơ (lưu giờ và phiên bản)."""
	doc, ra = _mo_de_sua(ma, ban_luu)
	if ra:
		return ra
	if not _da_dong_y(doc):
		doc.dong_y_luc = _bay_gio()
		doc.dong_y_phien_ban = PHIEN_BAN_DONG_Y
		_ghi_nk(doc, "Đồng ý cho dùng thông tin hồ sơ", PHIEN_BAN_DONG_Y)
		_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def luu_phan(ma=None, phan=None, du_lieu=None, ban_luu=None):
	"""Lưu một phần. Lưu dở được; bị trả lại thì chỉ sửa được phần bị trả."""
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	doc, ra = _mo_de_sua(ma, ban_luu)
	if ra:
		return ra
	if not _phan_mo(doc, phan):
		frappe.throw("Phần này không mở để sửa.")
	cu = {"bang_cap": _j(doc.get("bang_cap"), []), "chung_chi": _j(doc.get("chung_chi"), [])}
	loi, gt = chuan_phan(phan, du_lieu, _hom_nay(), cu)
	if loi:
		frappe.throw(loi)
	giu = []
	if phan == "ngan_hang":
		_doi_ten_nh(doc, gt)
		if doc.flags.get("vgb_bo_sung"):
			giu = o_giu_nguyen(phan, {o: doc.get(o) for o in TEN_O_NH}, gt)
	if doc.flags.get("vgb_bo_sung"):
		# Ô đã duyệt giữ nguyên giá trị gốc; chỉ ô còn trống nhận giá trị mới.
		goc = {k: (cu[k] if k in cu else doc.get(k)) for k in gt}
		moi = gt
		gt, _bo = giu_o_da_co(goc, gt)
		if phan == "hoc_van":
			tep_co = _j(doc.get("tep"), {})
			for ds in ("bang_cap", "chung_chi"):
				gt[ds] = giu_ds(cu[ds], moi[ds], tep_co)
	if phan == "ngan_hang" and gt.get("ngan_hang") and not frappe.db.exists("Bank", gt["ngan_hang"]):
		frappe.throw("Ngân hàng %s không có trong danh mục. Chọn lại trong danh sách." % gt["ngan_hang"])
	if phan == "hoc_van":
		tep = _j(doc.get("tep"), {})
		for khe in khe_bi_bo(cu["bang_cap"], gt["bang_cap"]) + khe_bi_bo(cu["chung_chi"], gt["chung_chi"]):
			_xoa_file(tep.pop(khe, None))
		doc.tep = json.dumps(tep, ensure_ascii=False)
	for k, v in gt.items():
		if k in ("bang_cap", "chung_chi"):
			v = json.dumps(v, ensure_ascii=False)
		elif k in O_NGAY:
			v = v or None
		doc.set(k, v)
	_ghi_nk(doc, ("Bổ sung phần %s" if doc.flags.get("vgb_bo_sung") else "Lưu phần %s") % TEN_PHAN.get(phan, phan))
	_luu(doc)
	ra = _cho_man(doc)
	ra["giu_nguyen"] = giu
	return ra


def _ten_nh(ten):
	"""Tên ngân hàng đúng danh mục cho tên cũ chuyển từ iPOS ("TPBank"). Không khớp chắc chắn thì trả
	nguyên tên cũ."""
	if not ten or frappe.db.exists("Bank", ten):
		return ten or ""
	from vagabond import ngan_hang as nh
	moi = nh.ten_chac(ten)
	return moi if moi and frappe.db.exists("Bank", moi) else ten


def _doi_ten_nh(doc, gt):
	"""v945 (kế toán báo 22/12/2026): hồ sơ chuyển từ iPOS mang tên ngân hàng kiểu iPOS. Khi bổ sung sau
	duyệt, ô đã có giữ nguyên nên "TPBank" đè lại ngân hàng vừa chọn trong danh mục và lưu báo lỗi.
	Đổi tên cũ về đúng danh mục trước; tên cũ không nhận ra thì nhận ngân hàng người dùng chọn."""
	gt["ngan_hang"] = _ten_nh(gt.get("ngan_hang"))
	cu = doc.get("ngan_hang")
	if not cu or frappe.db.exists("Bank", cu):
		return
	moi = _ten_nh(cu)
	if moi != cu:
		doc.ngan_hang = moi
	elif gt["ngan_hang"] and frappe.db.exists("Bank", gt["ngan_hang"]):
		doc.ngan_hang = ""
	else:
		return
	_ghi_nk(doc, "Đổi tên ngân hàng theo danh mục", "%s thành %s" % (cu, doc.ngan_hang or gt["ngan_hang"]))


@frappe.whitelist(methods=["POST"])
def luu_cong_viec(ma=None, du_lieu=None, ban_luu=None):
	"""v917: người mới tự lưu phần Công việc ở tiệm (chỉ hồ sơ mời bằng số). Bộ phận chọn ở đây
	CHƯA cấp quyền: gói quyền theo bộ phận chỉ xếp khi người duyệt bấm Duyệt hồ sơ."""
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	doc, ra = _mo_de_sua(ma, ban_luu)
	if ra:
		return ra
	if _cong_viec(doc) is None:
		frappe.throw("Hồ sơ này không có phần Công việc ở tiệm: bộ phận, ngày bắt đầu do người mời đã ghi.")
	if not phan_sua_duoc(doc.trang_thai, PHAN_CV, _j(doc.get("phan_tra_lai"), [])):
		if doc.flags.get("vgb_bo_sung") and not doc.email:
			return _bo_sung_email(doc, du_lieu)
		frappe.throw("Phần này không mở để sửa.")
	from vagabond import moi_nhan_vien as mnv
	loi, gt = kiem_cong_viec(du_lieu, mnv._bo_phan_co(), mnv._diem_co(), mnv.LOAI_NV, _hom_nay())
	if loi:
		frappe.throw(loi)
	from vagabond.onboard import _ten_bp
	doc.ho_ten = gt["ho_ten"]
	doc.ten_khong_dau = slug(gt["ho_ten"])
	doc.bo_phan = gt["bo_phan"] or None
	doc.ten_bo_phan = _ten_bp(gt["bo_phan"]) if gt["bo_phan"] else ""
	doc.chi_nhanh = gt["chi_nhanh"]
	doc.ngay_bat_dau = gt["ngay_bat_dau"] or None
	doc.loai_nv = gt["loai_nv"]
	doc.email = gt["email"]
	_ghi_nk(doc, "Lưu phần %s" % TEN_PHAN[PHAN_CV])
	_luu(doc)
	_doi_ten_tai_khoan(doc)
	return _cho_man(doc)


def _bo_sung_email(doc, du_lieu):
	"""v943: hồ sơ mời bằng số đã duyệt mà chưa có email: chính chủ điền đúng ô Email, các ô khác của phần
	này (bộ phận, ngày bắt đầu...) giữ nguyên vì người duyệt đã xác nhận."""
	loi, gt = kiem_cong_viec({"email": (du_lieu or {}).get("email")}, (), {}, ())
	if loi or not gt["email"]:
		frappe.throw("Ghi đúng email của bạn, ví dụ ten@gmail.com.")
	doc.email = gt["email"]
	_ghi_nk(doc, "Bổ sung email")
	_luu(doc)
	return _cho_man(doc)


def _doi_ten_tai_khoan(doc):
	"""Tài khoản mời bằng số mang tên tạm lúc mời: người mới ghi họ tên thì đổi tên hiện của tài
	khoản theo (chỉ tài khoản do lời mời tạo, không đụng tài khoản có sẵn)."""
	from vagabond.moi_nhan_vien import la_email_ao
	if not (doc.ho_ten and doc.nguoi_dung and int(doc.tai_khoan_moi or 0) and la_email_ao(doc.nguoi_dung)):
		return
	phan = doc.ho_ten.split()
	frappe.db.set_value("User", doc.nguoi_dung, {"first_name": " ".join(phan[:-1]) or doc.ho_ten,
		"last_name": phan[-1] if len(phan) > 1 else "", "full_name": doc.ho_ten}, update_modified=False)


def _xoa_file(muc):
	if isinstance(muc, dict) and muc.get("file") and frappe.db.exists("File", muc["file"]):
		frappe.delete_doc("File", muc["file"], ignore_permissions=True, force=True)


def _nen_anh(du_lieu, canh_dai, kb):
	"""Ảnh về JPEG, cạnh dài không quá `canh_dai`, nặng không quá `kb` KB. Máy người dùng
	đã nén trước; máy chủ nén lại khi còn to (máy cũ không nén được, tải thẳng từ máy tính)."""
	import io

	from PIL import Image, ImageOps
	try:
		anh = Image.open(io.BytesIO(du_lieu))
		anh = ImageOps.exif_transpose(anh)
	except Exception:
		frappe.throw("Không đọc được ảnh này. Chụp lại hoặc chọn ảnh khác.")
	if anh.mode not in ("RGB", "L"):
		nen = Image.new("RGB", anh.size, (255, 255, 255))
		try:
			nen.paste(anh, mask=anh.convert("RGBA").split()[-1])
		except Exception:
			nen.paste(anh.convert("RGB"))
		anh = nen
	rong, cao = kich_thuoc_nen(anh.width, anh.height, canh_dai)
	for _lan in range(5):
		if (rong, cao) != anh.size:
			anh = anh.resize((rong, cao), Image.LANCZOS)
		for cl in (85, 75, 65, 55, 45):
			b = io.BytesIO()
			anh.convert("RGB").save(b, "JPEG", quality=cl, optimize=True)
			if b.tell() <= kb * 1024:
				return b.getvalue()
		rong, cao = max(1, int(rong * 0.8)), max(1, int(cao * 0.8))
	frappe.throw("Ảnh này nén chưa xuống dưới %d KB. Chụp lại gần hơn hoặc chọn ảnh khác." % kb)


@frappe.whitelist(methods=["POST"])
def tai_tep(ma=None, khe=None, ban_luu=None):
	"""Tải ảnh hoặc PDF vào một khe. Tự nén ảnh, tự đặt tên theo luật 8.1, tải lại thì
	thay tệp cũ. Tệp lưu riêng tư, không có đường dẫn công khai."""
	f = frappe.request.files.get("file") if getattr(frappe, "request", None) and frappe.request.files else None
	if not f:
		frappe.throw("Chưa có tệp.")
	return _tai(ma, khe, f.stream.read(PDF_TOI_DA_MB * 1024 * 1024 + 1), ban_luu)


def _tai(ma, khe, du, ban_luu):
	"""Phần xử lý của tai_tep (ca bench gọi thẳng với bytes của ca): khoá dòng, kiểm
	quyền, bước, phần, mục ẩn, lời đồng ý, dòng danh sách, rồi ghi tệp."""
	doc, ra = _mo_de_sua(ma, ban_luu, khe=khe)
	if ra:
		return ra
	k = khe_hop_le(khe)
	if not k:
		frappe.throw("Không có chỗ tải tệp này.")
	cd = _cd()
	thay = _thay_duoc(doc, khe)
	if not thay and not _phan_mo(doc, k[0], cd):
		frappe.throw("Phần này không mở để sửa.")
	if doc.flags.get("vgb_bo_sung") and _j(doc.get("tep"), {}).get(khe) and not thay:
		frappe.throw("Hồ sơ đã duyệt: chỉ tải tệp còn thiếu. Tải nhầm quá %d giờ thì nhờ Kế toán bấm Cho tải lại." % GIO_TU_THAY)
	if cd["muc"].get(muc_cua_khe(khe)) == "an":
		frappe.throw("Mục này đang ẩn trong Cài đặt nhân sự.")
	if not _da_dong_y(doc):
		frappe.throw("Đọc và bấm Đồng ý cho dùng thông tin hồ sơ trước khi tải giấy tờ.")
	m = RE_KHE_DS.match(khe)
	if m:
		ds = _j(doc.get("bang_cap" if m.group(1) == "bang" else "chung_chi"), [])
		if not any(isinstance(x, dict) and x.get("khe") == khe for x in ds):
			frappe.throw("Lưu dòng bằng hoặc chứng chỉ trước rồi tải tệp.")
	loai = loai_tep(du[:16])
	loi = kiem_tep(khe, loai, len(du))
	if loi:
		frappe.throw(loi)
	do = _do_anh(du) if khe in tk.KHE_CCCD and loai != "pdf" else None
	if loai != "pdf":
		du = _nen_anh(du, cd["nen_canh_dai"], cd["nen_kb"])
		loai = "jpg"
	trung = frappe.db.get_value(DT, {"ten_khong_dau": doc.ten_khong_dau, "name": ["!=", doc.name]}, "name")
	ten = ten_tep(doc.ho_ten, khe, loai, doc.name if trung else "")
	tep = _j(doc.get("tep"), {})
	cu = tep.get(khe)
	fd = frappe.get_doc({"doctype": "File", "file_name": ten, "is_private": 1, "content": du,
		"attached_to_doctype": DT, "attached_to_name": doc.name})
	fd.flags.ignore_permissions = True
	try:
		fd.insert(ignore_permissions=True)
	except frappe.ValidationError:
		raise
	except Exception:
		# Bench v701 bắt: Frappe đọc PDF để dò mã JavaScript; PDF hỏng hay tải dở làm pypdf ném
		# lỗi thô (PdfStreamError) thành lỗi 500. Báo việc cần làm, không lộ lỗi kỹ thuật.
		frappe.log_error(frappe.get_traceback(), "ho_so_nhan_su: ghi tep")
		frappe.throw("Tệp này không mở được (tệp hỏng hoặc chưa tải hết). Chụp ảnh giấy tờ thay cho PDF.")
	# Ghi tệp mới xong mới xoá tệp cũ: tệp mới hỏng thì tệp cũ còn nguyên (xoá tệp trên đĩa
	# không lùi được khi yêu cầu lỗi).
	_xoa_file(cu)
	tep[khe] = {"file": fd.name, "ten": ten, "kb": int((len(du) + 1023) // 1024), "loai": "pdf" if loai == "pdf" else "anh",
		"luc": str(_bay_gio())[:16]}
	if doc.flags.get("vgb_bo_sung"):
		tep[khe]["sau_duyet"] = 1
	if do:
		# v787: số đo ảnh gốc gắn với đúng tệp này; tải lại thì số đo đổi theo tệp mới.
		tep[khe]["kiem"] = do
	doc.tep = json.dumps(tep, ensure_ascii=False)
	_ghi_nk(doc, ("Thay %s" if thay else "Tải %s") % ten)
	_luu(doc)
	ra = _cho_man(doc)
	# v787: cảnh báo của chính ảnh vừa tải, để màn báo ngay sau khi tải.
	ra["canh_bao_tep"] = tk.kiem_anh(khe, do) if do else []
	return ra


@frappe.whitelist(methods=["POST"])
def xoa_tep(ma=None, khe=None, ban_luu=None):
	doc, ra = _mo_de_sua(ma, ban_luu)
	if ra:
		return ra
	k = khe_hop_le(khe)
	if not k or not phan_sua_duoc(doc.trang_thai, k[0], _j(doc.get("phan_tra_lai"), [])):
		frappe.throw("Phần này không mở để sửa.")
	tep = _j(doc.get("tep"), {})
	cu = tep.pop(khe, None)
	if cu:
		_xoa_file(cu)
		doc.tep = json.dumps(tep, ensure_ascii=False)
		_ghi_nk(doc, "Xoá %s" % (cu.get("ten") or khe))
		_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def mo_lai_tep(ma=None, khe=None, ly_do=None, mo=1, ban_luu=None):
	"""v943 (anh Việt 22/12/2026): Kế toán, giám đốc cho nhân viên tải lại MỘT tệp của hồ sơ đã duyệt, vì
	tải nhầm hay ảnh không đọc được. Tệp cũ giữ tới khi có tệp mới; các ô, tệp khác vẫn khoá. mo=0: thôi,
	giữ tệp đang có."""
	doc = _doc_khoa(ma)
	_kiem_xem(doc)
	if not thao_tac_duoc(_vai()):
		frappe.throw("Chỉ Kế toán, giám đốc cho tải lại giấy tờ được.", frappe.PermissionError)
	if _xung_dot(doc, ban_luu):
		return _ket_qua(doc, "xung_dot")
	if not _cho_mo_lai(doc):
		frappe.throw("Hồ sơ chưa duyệt thì bấm Trả lại để nhân viên sửa." if doc.trang_thai != DA_DUYET
			else "Giấy tờ của hồ sơ này đã xoá sau khi nghỉ việc.")
	tep = _j(doc.get("tep"), {})
	muc = tep.get(khe)
	if not khe_hop_le(khe) or not isinstance(muc, dict):
		frappe.throw("Chưa có tệp ở mục này.")
	if str(mo) in ("0", "false", "False"):
		if not muc.pop("mo_lai", None):
			return _cho_man(doc)
		_ghi_nk(doc, "Thôi cho tải lại %s" % ten_khe(khe))
	else:
		ly_do = str(ly_do or "").strip()[:200]
		if len(ly_do) < 3:
			frappe.throw("Ghi lý do để nhân viên biết cần tải lại gì.")
		if muc_cua(doc).get(muc_cua_khe(khe)) == "an":
			frappe.throw("Mục này đang ẩn trong Cài đặt nhân sự.")
		muc["mo_lai"] = {"ly_do": ly_do, "luc": str(_bay_gio())[:16], "nguoi": frappe.session.user}
		_ghi_nk(doc, "Cho tải lại %s" % ten_khe(khe), ly_do)
	doc.tep = json.dumps(tep, ensure_ascii=False)
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist()
def xem_tep(ma=None, khe=None):
	"""Nội dung một tệp cho chính người đó, Phòng Nhân sự, giám đốc (không có đường dẫn)."""
	import base64
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy hồ sơ nhân sự.")
	doc = frappe.get_doc(DT, ma)
	_kiem_xem(doc)
	muc = _j(doc.get("tep"), {}).get(khe)
	if not isinstance(muc, dict) or not muc.get("file") or not frappe.db.exists("File", muc["file"]):
		frappe.throw("Chưa có tệp ở mục này.")
	nd = frappe.get_doc("File", muc["file"]).get_content()
	if isinstance(nd, str):
		nd = nd.encode()
	pdf = muc.get("loai") == "pdf"
	return {"ten": muc.get("ten"), "mime": "application/pdf" if pdf else "image/jpeg",
		"du_lieu": base64.b64encode(nd).decode()}


@frappe.whitelist(methods=["POST"])
def gui(ma=None, ban_luu=None):
	doc, ra = _mo_de_sua(ma, ban_luu, "gui")
	if ra:
		return ra
	thieu = _thieu_cua(doc)
	if thieu:
		frappe.throw("Còn thiếu: %s." % "; ".join(thieu[:6]))
	chan = tk.chan_gui(_tu_kiem(doc))
	if chan:
		frappe.throw(chan)
	lan_dau = doc.trang_thai == CHUA_GUI
	doc.luc_gui = _bay_gio()
	doc.phan_tra_lai = "[]"
	_ghi_nk(doc, "Gửi duyệt" if lan_dau else "Gửi lại sau khi sửa")
	if tu_duyet_chu(_vai(), _la_chu(doc)):
		# v794 (anh Việt 12/12/2026): hồ sơ của chính giám đốc không chờ ai duyệt; bấm Gửi là duyệt
		# luôn (tạo hồ sơ Nhân viên như nút Duyệt). Lời đồng ý vẫn do chính chủ tích ở trên.
		doc.nhan_vien = _tao_nhan_vien(doc)
		doc.trang_thai = DA_DUYET
		doc.nguoi_duyet = frappe.session.user
		doc.luc_duyet = _bay_gio()
		doc.ly_do_tra_lai = ""
		_ghi_nk(doc, "Tự duyệt hồ sơ của giám đốc", "Nhân viên %s" % doc.nhan_vien)
		goi = _goi_khi_duyet(doc)
		if goi:
			_ghi_nk(doc, "Gói quyền theo bộ phận", goi)
	else:
		doc.trang_thai = CHO_DUYET
	_luu(doc)
	return _cho_man(doc)


def _chuyen(ma, ban_luu, viec):
	doc = _doc_khoa(ma)
	_kiem_xem(doc)
	if _xung_dot(doc, ban_luu):
		return doc, _ket_qua(doc, "xung_dot")
	loi, _moi = kiem_viec(doc.trang_thai, viec, _la_chu(doc), nguoi_duyet_duoc(_vai(), _co_tk_pns()))
	if loi:
		if da_xu_ly_truoc(viec, doc.trang_thai) and nguoi_duyet_duoc(_vai(), _co_tk_pns()):
			return doc, _ket_qua(doc, "da_xu_ly")
		frappe.throw(loi)
	return doc, None


@frappe.whitelist(methods=["POST"])
def duyet(ma=None, ban_luu=None):
	"""Phòng Nhân sự duyệt: hồ sơ khoá, tạo hồ sơ Nhân viên của ERPNext (một lần)."""
	doc, ra = _chuyen(ma, ban_luu, "duyet")
	if ra:
		return ra
	doc.nhan_vien = _tao_nhan_vien(doc)
	doc.trang_thai = DA_DUYET
	doc.nguoi_duyet = frappe.session.user
	doc.luc_duyet = _bay_gio()
	doc.phan_tra_lai = "[]"
	doc.ly_do_tra_lai = ""
	_ghi_nk(doc, "Duyệt hồ sơ", "Nhân viên %s" % doc.nhan_vien)
	goi = _goi_khi_duyet(doc)
	if goi:
		_ghi_nk(doc, "Gói quyền theo bộ phận", goi)
	_luu(doc)
	return _cho_man(doc)


def _goi_khi_duyet(doc):
	"""v917: hồ sơ mời bằng số: bộ phận do người mới tự chọn, người duyệt vừa xác nhận khi bấm Duyệt,
	nên tới đây mới ghi bộ phận lên tài khoản và xếp gói quyền bậc thấp theo bộ phận (cùng hàm của mọi
	đường mời, ho_so_nhan_su._xep_goi). Hồ sơ đường khác đã xếp lúc mời: không làm gì."""
	if not int(doc.get("nv_tu_dien") or 0) or not doc.nguoi_dung or not doc.bo_phan:
		return ""
	if frappe.get_meta("User").has_field("custom_phong_ban"):
		frappe.db.set_value("User", doc.nguoi_dung, "custom_phong_ban", doc.bo_phan, update_modified=False)
	return _xep_goi(doc.nguoi_dung, doc.bo_phan)


@frappe.whitelist(methods=["POST"])
def tra_lai(ma=None, phan=None, ly_do=None, ban_luu=None):
	if isinstance(phan, str):
		phan = _j(phan, [])
	loi, phan = kiem_tra_lai(phan, ly_do)
	if loi:
		frappe.throw(loi)
	doc, ra = _chuyen(ma, ban_luu, "tra_lai")
	if ra:
		return ra
	if PHAN_CV in phan and _cong_viec(doc) is None:
		frappe.throw("Hồ sơ này không có phần Công việc ở tiệm. Chọn phần khác.")
	doc.trang_thai = TRA_LAI
	doc.phan_tra_lai = json.dumps(phan)
	doc.ly_do_tra_lai = str(ly_do).strip()[:500]
	_ghi_nk(doc, "Trả lại %s" % ", ".join(TEN_PHAN[p] for p in phan), doc.ly_do_tra_lai)
	_luu(doc)
	return _cho_man(doc)


def tai_khoan_nv(ds_nv):
	"""Tài khoản app đang bật của từng nhân viên: {mã nhân viên: tài khoản}. Đọc hồ sơ nhân sự trước (hồ sơ mới
	nhất thắng), rồi mới tới user_id, vì _tao_nhan_vien cố ý để trống user_id."""
	ds_nv = [x for x in ds_nv or [] if x] or [""]
	ra = {e.name: e.user_id for e in frappe.get_all("Employee", filters={"name": ["in", ds_nv], "user_id": ["is", "set"]},
		fields=["name", "user_id"], limit_page_length=0)}
	ra.update({h.nhan_vien: h.nguoi_dung for h in frappe.get_all(DT, filters={"nhan_vien": ["in", ds_nv], "nguoi_dung": ["is", "set"]},
		fields=["nhan_vien", "nguoi_dung"], order_by="creation asc", limit_page_length=0)})
	bat = set(frappe.get_all("User", filters={"name": ["in", list(ra.values()) or [""]], "enabled": 1}, pluck="name", limit_page_length=0))
	return {nv: u for nv, u in ra.items() if u in bat}


def nv_cua_tk(u):
	"""Mã nhân viên đang làm đứng tên tài khoản này, hồ sơ mới nhất đứng đầu. Ngược chiều với tai_khoan_nv và luôn
	khớp với hàm đó: chỉ trả người mà tai_khoan_nv cũng chỉ về đúng tài khoản này."""
	if not u:
		return []
	nv = frappe.get_all(DT, filters={"nguoi_dung": u, "nhan_vien": ["is", "set"]}, pluck="nhan_vien", order_by="creation desc", limit_page_length=0)
	con = frappe.get_all("Employee", filters={"status": "Active"}, or_filters={"name": ["in", nv or [""]], "user_id": u}, pluck="name", limit_page_length=0)
	tk = tai_khoan_nv(con)
	return [x for x in dict.fromkeys(nv + sorted(con)) if tk.get(x) == u]


def bo_phan_cua_tk(u):
	"""Bộ phận của nhân viên đang làm đứng tên tài khoản này, "" nếu không có."""
	if not u:
		return ""
	nv = frappe.get_all(DT, filters={"nguoi_dung": u, "nhan_vien": ["is", "set"]}, pluck="nhan_vien", order_by="creation desc", limit_page_length=0)
	bp = {e.name: e.department for e in frappe.get_all("Employee", filters={"status": "Active"}, or_filters={"name": ["in", nv or [""]], "user_id": u},
		fields=["name", "department"], limit_page_length=0)}
	return next((bp[x] for x in nv + sorted(bp) if bp.get(x)), "")


def _tao_nhan_vien(doc):
	"""Hồ sơ Nhân viên (Employee) của ERPNext, tạo một lần. Chỉ ghi ô Employee bắt buộc
	và bộ phận, không ghi giấy tờ, số tài khoản. Không gắn user_id: gắn thì ERPNext tự thêm
	vai Employee cho tài khoản, vai đó đọc được mọi hồ sơ Nhân viên (quyết định ở đợt chấm
	công, khi cần Frappe HR)."""
	if doc.nhan_vien and frappe.db.exists("Employee", doc.nhan_vien):
		return doc.nhan_vien
	from vagabond.nhan_su import CONG_TY
	# Công ty theo bộ phận của người mới (một pháp nhân, sổ mẫu lỗi loại 7); bộ phận chưa ghi
	# công ty thì lấy công ty của tiệm.
	cty = (frappe.db.get_value("Department", doc.bo_phan, "company") if doc.bo_phan else None) or CONG_TY
	# v997: chức danh trên phiếu onboard, khi đúng một chức danh đã khai của bộ phận (không thì để trống, chọn sau
	# ở màn Bộ phận).
	from vagabond import chuc_danh_ns
	cv = chuc_danh_ns.khop(frappe.db.get_value("Vagabond Onboard", doc.onboard, "chuc_danh"), chuc_danh_ns.cua_bo_phan(doc.bo_phan)) if doc.onboard else ""
	e = frappe.new_doc("Employee")
	e.update({
		"first_name": tach_ten(doc.ho_ten), "gender": GIOI_TINH_ERP.get(doc.gioi_tinh) or "Prefer not to say",
		"date_of_birth": doc.ngay_sinh, "date_of_joining": doc.ngay_bat_dau or _hom_nay(), "status": "Active",
		"company": cty, "department": doc.bo_phan or None, "designation": cv or None, "create_user_permission": 0,
	})
	e.flags.ignore_permissions = True
	try:
		e.insert(ignore_permissions=True)
	except frappe.ValidationError as ex:
		# Dịch thành việc cần làm, giữ nguyên lớp lỗi gốc (quy ước code).
		frappe.clear_messages()
		frappe.throw("Chưa tạo được hồ sơ Nhân viên: %s Báo quản trị hệ thống." % frappe.utils.strip_html(str(ex)),
			exc=type(ex))
	# v702: Phòng Nhân sự đã xác nhận kết quả thử việc trước khi hồ sơ này được duyệt thì ghi
	# kết quả vào hồ sơ Nhân viên vừa tạo (ngày chính thức hoặc nghỉ việc).
	from vagabond import thu_viec
	thu_viec.ap_khi_tao_nhan_vien(doc.onboard, e.name)
	return e.name


@frappe.whitelist()
def ngan_hang_chon():
	"""Danh mục ngân hàng cho ô chọn có tìm (chỉ tên, ai đăng nhập cũng đọc được)."""
	return frappe.get_all("Bank", pluck="name", order_by="name asc", limit_page_length=0)


# ------------------------------------------------------------- tạo từ onboard

def tao_tu_onboard(ob):
	"""Gọi từ onboard._sau_khi_pns_duyet và từ màn Mời nhân viên (v750, mời ngay khi Kế toán duyệt);
	cả hai chỗ gọi đã khoá dòng phiếu.
	Tạo hồ sơ, tài khoản app và gửi email mời. Duyệt lại onboard thì chỉ cập nhật bộ phận,
	ngày đi làm của hồ sơ chưa duyệt; không tạo hồ sơ thứ hai, không gửi lại email."""
	from vagabond.moi_nhan_vien import loai_nv_tu_onboard
	co_ban = {"ho_ten": ob.ho_ten or "", "sdt": ob.sdt or "", "bo_phan": ob.bo_phan or None,
		"ten_bo_phan": ob.ten_bo_phan or "", "ngay_bat_dau": ob.ngay_bat_dau, "het_thu_viec": ob.het_thu_viec,
		"ung_vien": ob.ung_vien, "chi_nhanh": ob.get("noi_lam") or "",
		# v750: loại nhân viên theo cách tính lương của đề xuất (chấm công đọc ô này).
		"loai_nv": loai_nv_tu_onboard(ob.get("cach_tinh_luong"), ob.get("hinh_thuc"))}
	ma = frappe.db.get_value(DT, {"onboard": ob.name}, "name")
	email = str(ob.email or "").strip().lower()
	if ma:
		doc = _doc_khoa(ma)
		if doc.trang_thai != DA_DUYET:
			# v917 Codex #882: hồ sơ mời bằng số mà phiếu sửa số thì chuyển tài khoản (như đổi email),
			# không chỉ ghi số mới lên hồ sơ: đăng nhập mã Zalo tin số trong User, nên ghi số mới mà
			# giữ tài khoản cũ thì số mới không vào được còn số cũ vẫn mở hồ sơ.
			from vagabond.moi_nhan_vien import la_email_ao
			so_moi = doi_so_onboard(doc.nguoi_dung, doc.tai_khoan_moi, doc.sdt, ob.sdt) if not email else ""
			doi_so = bool(so_moi) and doi_email_duoc(doc.trang_thai)
			doi = bool(email) and email != (doc.email or "") and doi_email_duoc(doc.trang_thai)
			if la_email_ao(doc.nguoi_dung) and not doi:
				# Hồ sơ còn ở tài khoản theo số: số chỉ đổi qua _doi_so (đi cùng tài khoản), không ghi
				# thẳng. Chuyển sang tài khoản email thì lấy số trên phiếu (Codex #882 vòng 2).
				co_ban["sdt"] = doc.sdt
			doc.update(co_ban)
			doc.ten_khong_dau = slug(doc.ho_ten)
			_ghi_nk(doc, "Cập nhật theo onboard duyệt lại")
			if doi:
				_doi_email(doc, email, co_ban)
			elif doi_so:
				_doi_so(doc, so_moi, co_ban)
			_luu(doc)
			if doi:
				_gui_thu_moi(doc, bool(doc.tai_khoan_moi))
			elif doi_so:
				from vagabond.moi_nhan_vien import _gui_zalo_moi
				_gui_zalo_moi(doc)
		return doc.name
	theo_so = not email
	if theo_so:
		# v917 (anh Việt 19/12/2026): email người mới không bắt buộc nữa. Không có email thì tạo tài
		# khoản đăng nhập bằng số điện thoại trên phiếu (mã Zalo) và gửi tin Zalo mời.
		from vagabond import moi_nhan_vien as mnv
		sdt = mnv.so_10(ob.sdt)
		if not sdt:
			frappe.throw("Phiếu onboard chưa có số điện thoại đúng của người mới nên chưa tạo được tài khoản app.")
		chan = mnv._so_da_co(sdt)
		if chan:
			frappe.throw(chan)
		co_ban["sdt"] = sdt
		nguoi, moi = mnv._tai_khoan_so(sdt, co_ban["ho_ten"]), True
	else:
		nguoi, moi = _tai_khoan(email, co_ban)
	goi = _xep_goi(nguoi, co_ban["bo_phan"])
	doc = frappe.new_doc(DT)
	doc.update(co_ban)
	doc.update({"onboard": ob.name, "email": email, "nguoi_dung": nguoi, "trang_thai": CHUA_GUI,
		"ten_khong_dau": slug(co_ban["ho_ten"]), "tai_khoan_moi": 1 if moi else 0, "ban_luu": 0})
	_ghi_nk(doc, "Tạo hồ sơ sau khi Phòng Nhân sự duyệt onboard",
		"Tạo tài khoản app mới" if moi else "Dùng tài khoản app đã có")
	if goi:
		_ghi_nk(doc, "Gói quyền theo bộ phận", goi)
	doc.flags.vgb_ho_so = True
	doc.insert(ignore_permissions=True)
	if theo_so:
		from vagabond.moi_nhan_vien import _gui_zalo_moi
		_gui_zalo_moi(doc)
	else:
		_gui_thu_moi(doc, moi)
	return doc.name


def _doi_email(doc, email, co_ban):
	"""Codex #635: email người mới bị nhập sai rồi sửa ở onboard và duyệt lại. Hồ sơ chưa gửi
	lần nào thì chuyển sang tài khoản của email đúng: xoá mọi thông tin và tệp đã điền bằng
	tài khoản cũ (có thể không phải người mới), bỏ lời đồng ý cũ, gửi email mời tới địa chỉ
	mới. Tài khoản cũ do chính luồng này tạo và chưa có chức vụ thì tắt đi."""
	cu, cu_moi = doc.nguoi_dung, int(doc.tai_khoan_moi or 0)
	_xoa_da_dien(doc)
	nguoi, moi = _tai_khoan(email, co_ban)
	doc.email = email
	doc.nguoi_dung = nguoi
	doc.tai_khoan_moi = 1 if moi else 0
	doc.email_moi = ""
	_ghi_nk(doc, "Đổi email người mới, gửi lại email mời", email)
	_chuyen_tai_khoan(doc, cu, cu_moi, nguoi, co_ban)


def _xoa_da_dien(doc):
	"""Xoá mọi thông tin và tệp đã điền bằng tài khoản cũ (có thể không phải người mới), bỏ lời đồng ý."""
	for muc in _j(doc.get("tep"), {}).values():
		_xoa_file(muc)
	for p in O_PHAN.values():
		for o, _t in p:
			doc.set(o, None if o in O_NGAY else ("[]" if o in ("bang_cap", "chung_chi") else (0 if o == "khong_co_bang_thpt" else "")))
	doc.tep = "{}"
	doc.dong_y_luc = None
	doc.dong_y_phien_ban = ""


def doi_so_onboard(nguoi_dung, tai_khoan_moi, sdt_ho_so, sdt_phieu):
	"""THUẦN (v917, Codex #882): số mới (dạng 10 số) khi hồ sơ là lời mời bằng số (tài khoản theo
	số do lời mời tạo) và phiếu onboard đã sửa sang số khác; rỗng là không đổi."""
	from vagabond.moi_nhan_vien import la_email_ao, so_10
	if not (la_email_ao(nguoi_dung) and int(tai_khoan_moi or 0)):
		return ""
	moi = so_10(sdt_phieu)
	return moi if moi and moi != so_10(sdt_ho_so) else ""


def _doi_so(doc, sdt, co_ban):
	"""v917 Codex #882: số người mới bị nhập sai rồi sửa ở onboard và duyệt lại, hồ sơ chưa gửi lần
	nào. Chuyển sang tài khoản của số đúng như _doi_email: xoá phần đã điền, tài khoản số cũ tắt và
	gỡ số để số cũ không còn đăng nhập được."""
	from vagabond import moi_nhan_vien as mnv
	mnv._giu_khoa("vgb_moi_nv:so:" + sdt, "Đang gửi lời mời cho số này. Đợi một chút rồi duyệt lại.")
	chan = mnv._so_da_co(sdt)
	if chan:
		frappe.throw(chan)
	cu, cu_moi = doc.nguoi_dung, int(doc.tai_khoan_moi or 0)
	_xoa_da_dien(doc)
	nguoi = mnv._tai_khoan_so(sdt, co_ban.get("ho_ten") or doc.ho_ten)
	doc.sdt = sdt
	doc.nguoi_dung = nguoi
	doc.tai_khoan_moi = 1
	doc.zalo_moi = ""
	_ghi_nk(doc, "Đổi số điện thoại người mới, gửi lại lời mời Zalo", sdt)
	_chuyen_tai_khoan(doc, cu, cu_moi, nguoi, co_ban)


def _chuyen_tai_khoan(doc, cu, cu_moi, nguoi, co_ban):
	"""Gói quyền, quyền chức vụ đi theo tài khoản đúng; tài khoản cũ do luồng này tạo thì tắt."""
	# v900: gói máy tự xếp cho email sai được gỡ (để bước dưới còn tắt được tài khoản đó), email
	# đúng được xếp gói theo bộ phận như lúc mời.
	from vagabond.nguoi_dung import thu_goi_tu_dong
	# Ngừng cấp bù (đã từng áp dụng quyền theo bộ phận) chỉ chặn CẤP thêm. Thu ở email sai vẫn
	# phải làm, không thì tài khoản mời nhầm còn bật và còn quyền (Codex, PR 1125).
	thu = thu_goi_tu_dong(cu) if cu and cu != nguoi else ""
	for cau in (thu, _xep_goi(nguoi, co_ban.get("bo_phan") or doc.bo_phan)):
		if cau:
			_ghi_nk(doc, "Gói quyền theo bộ phận", cau)
	# Codex #686: quyền chức vụ quản lý cấp lúc mời đi theo tài khoản đúng.
	from vagabond.moi_nhan_vien import chuyen_quyen
	bao = chuyen_quyen(cu, nguoi, doc.get("chuc_vu"), doc.bo_phan)
	if bao:
		_ghi_nk(doc, "Chuyển quyền theo chức vụ sang email mới", bao)
	if cu and cu != nguoi and cu_moi and not frappe.db.exists(DT, {"nguoi_dung": cu, "name": ["!=", doc.name]}) \
			and not (set(frappe.get_roles(cu)) - {"All", "Guest"}):
		frappe.db.set_value("User", cu, "enabled", 0)
		_ghi_nk(doc, "Tắt tài khoản tạo theo email cũ", cu)
	# v917 Codex #882: tài khoản theo số cũ (do lời mời tạo) gỡ số khi hồ sơ rời khỏi nó, dù sang số
	# khác hay sang email, để số cũ không còn đăng nhập bằng mã Zalo.
	from vagabond.moi_nhan_vien import la_email_ao
	if cu and cu != nguoi and cu_moi and la_email_ao(cu):
		frappe.db.set_value("User", cu, "mobile_no", None)


def chan_doi_email(onboard, email_moi, sdt_moi=None):
	"""Gọi từ onboard.luu: hồ sơ đã gửi duyệt thì không cho đổi email, hay đổi số của hồ sơ mời bằng
	số (v917, Codex #882) (câu lỗi), còn lại rỗng."""
	r = frappe.db.get_value(DT, {"onboard": onboard}, ["email", "trang_thai", "nguoi_dung", "tai_khoan_moi", "sdt"], as_dict=True)
	if r and sdt_moi is not None and not doi_email_duoc(r.trang_thai) and \
			doi_so_onboard(r.nguoi_dung, r.tai_khoan_moi, r.sdt, sdt_moi):
		return ("Hồ sơ nhân sự của người mới đã gửi duyệt bằng số %s nên không đổi số ở phiếu onboard được. "
			"Cần đổi thì báo Kế toán." % (r.sdt or ""))
	if not r or not email_moi or str(email_moi).strip().lower() == (r.email or "") or doi_email_duoc(r.trang_thai):
		return ""
	return ("Hồ sơ nhân sự của người mới đã gửi duyệt bằng email %s nên không đổi email ở phiếu onboard được. "
		"Cần đổi thì báo Phòng Nhân sự." % (r.email or ""))


def _xep_goi(nguoi, bo_phan):
	"""v900 (anh Việt 18/12/2026): mời xong máy tự xếp gói quyền theo bộ phận (chỉ gói bậc thấp),
	để người mới mở app là thấy đúng phân hệ của mình. Người đã có gói thì không đụng. Trả câu báo
	để ghi nhật ký hồ sơ và báo người mời (rỗng khi không làm gì)."""
	if not nguoi:
		return ""
	from vagabond.nguoi_dung import xep_goi_nguoi_moi
	return xep_goi_nguoi_moi(nguoi, bo_phan)[1]


def _tai_khoan(email, co_ban):
	"""Tài khoản app cho người mới. Email đã có tài khoản thì dùng tài khoản đó, không tạo
	thêm. Gói quyền do _xep_goi xếp theo bộ phận ngay sau đó (v900)."""
	if frappe.db.exists("User", email):
		return email, False
	phan = str(co_ban["ho_ten"] or "").split()
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": " ".join(phan[:-1]) or co_ban["ho_ten"] or email,
		"last_name": phan[-1] if len(phan) > 1 else "", "user_type": "System User", "enabled": 1, "send_welcome_email": 0})
	u.flags.ignore_permissions = True
	u.insert(ignore_permissions=True)
	if co_ban.get("bo_phan") and frappe.get_meta("User").has_field("custom_phong_ban"):
		frappe.db.set_value("User", email, "custom_phong_ban", co_ban["bo_phan"], update_modified=False)
	return email, True


def thu_moi_html(ho_ten, ten_bo_phan, ngay_bat_dau, lien_ket_mk, dia_chi):
	"""Email mời người mới: đặt mật khẩu (tài khoản mới), mở app, hoàn thiện hồ sơ."""
	from vagabond import thu_khung as tk
	than = tk.doan("Chào <b>%s</b>," % tk.h(ho_ten or ""))
	than += tk.doan("Chào mừng bạn về làm việc tại The Vagabond Pâtisserie%s%s." % (
		", bộ phận <b>%s</b>" % tk.h(ten_bo_phan) if ten_bo_phan else "",
		", bắt đầu từ ngày <b>%s</b>" % _dmy(ngay_bat_dau) if ngay_bat_dau else ""))
	than += tk.doan("Việc đầu tiên là hoàn thiện hồ sơ nhân sự trên app của công ty: thông tin cơ bản, căn cước, "
		"tài khoản nhận lương, học vấn và giấy tờ. Lưu dở được, quay lại điền tiếp.")
	if lien_ket_mk:
		than += tk.doan("<b>Bước 1.</b> Đặt mật khẩu cho tài khoản app:") + tk.nut(lien_ket_mk, "Đặt mật khẩu", phu=True)
		than += tk.doan("<b>Bước 2.</b> Mở app, đăng nhập bằng email này và mật khẩu vừa đặt, rồi điền hồ sơ:")
	else:
		than += tk.doan("Đăng nhập app bằng tài khoản bạn đang có, rồi điền hồ sơ:")
	than += tk.nut(dia_chi, "Mở hồ sơ nhân sự")
	than += tk.o_kem("Ảnh căn cước và giấy tờ chỉ bạn, Phòng Nhân sự và giám đốc xem được.")
	return tk.khung("Mời hoàn thiện hồ sơ nhân sự", than, chan="nhan_vien", nhan="Chào mừng", banner="ho_so_nhan_su")


def _gui_thu_moi(doc, moi):
	if frappe.flags.vagabond_kiem_that:
		return
	from vagabond.nhan_su import _lien_ket_dat_mat_khau, link_app
	try:
		lk = _lien_ket_dat_mat_khau(frappe.get_doc("User", doc.nguoi_dung)) if moi else ""
		q = frappe.sendmail(recipients=[doc.email], subject="Mời hoàn thiện hồ sơ nhân sự - The Vagabond Pâtisserie",
			message=thu_moi_html(doc.ho_ten, doc.ten_bo_phan, doc.ngay_bat_dau, lk, link_app() + "/ho-so-nhan-su"),
			reference_doctype=DT, reference_name=doc.name, now=False)
		q = getattr(q, "name", None) or frappe.db.get_value("Email Queue", {"reference_doctype": DT,
			"reference_name": doc.name}, "name", order_by="creation desc")
		frappe.db.set_value(DT, doc.name, "email_moi", q or "", update_modified=False)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ho_so_nhan_su: gui thu moi")


@frappe.whitelist(methods=["POST"])
def gui_lai_thu_moi(ma=None):
	"""Phòng Nhân sự, giám đốc hoặc quản lý tuyển dụng gửi lại email mời (thư trước gửi hỏng)."""
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy hồ sơ nhân sự.")
	if not (thao_tac_duoc(_vai()) or _co_tuyen_dung()):
		frappe.throw("Bạn không gửi lại được email mời.", frappe.PermissionError)
	doc = _doc_khoa(ma)
	if doc.trang_thai == DA_DUYET:
		frappe.throw("Hồ sơ đã duyệt, không cần gửi lại email mời.")
	_gui_thu_moi(doc, bool(doc.tai_khoan_moi))
	_ghi_nk(doc, "Gửi lại email mời")
	_luu(doc)
	return {"ok": 1}


def tom_tat_onboard(onboard):
	"""Trạng thái hồ sơ cho phiếu onboard (quản lý thấy, không có giấy tờ)."""
	r = frappe.db.get_value(DT, {"onboard": onboard}, ["name", "trang_thai", "email_moi", "nguoi_dung", "tep", "bang_cap", "chung_chi",
		"trinh_do", "khong_co_bang_thpt", "ly_do_khong_bang", "dong_y_luc"] + [o for p in O_PHAN.values() for o, _t in p
		if o not in ("bang_cap", "chung_chi", "trinh_do", "khong_co_bang_thpt", "ly_do_khong_bang")], as_dict=True)
	if not r:
		return None
	doc = frappe._dict(r)
	xong, tong = so_phan_xong(tinh_phan(_hs(doc), muc_cua(doc)))
	return {"ma": r.name, "tt": r.trang_thai, "nhan": list(nhan_ho_so(r.trang_thai)), "xong": xong, "tong": tong,
		"email_tt": _email_tt(doc)}


def tom_tat_cua(nguoi):
	"""Cho trang chủ: người này có hồ sơ nhân sự không, đang ở bước nào."""
	r = frappe.db.get_value(DT, {"nguoi_dung": nguoi}, ["name", "trang_thai"], as_dict=True, order_by="creation desc")
	if not r:
		return None
	return {"ma": r.name, "tt": r.trang_thai, "nhan": list(nhan_ho_so(r.trang_thai))}


# ------------------------------------------------------------- Việc cần làm

def viec(nguoi, vai, chi_ma=None):
	"""Dòng Việc cần làm loại ho_so_nv. Người mới: hoàn thiện hoặc sửa hồ sơ. Người duyệt:
	hồ sơ chờ duyệt. Người đề xuất onboard (v839): người mới sắp tới ngày đi làm mà chưa gửi hồ sơ
	(chỉ tên, bộ phận, ngày). Giấy tờ sắp hết hạn: chính người đó và người duyệt.
	chi_ma: ca bench truyền đúng các hồ sơ của ca để không đọc hồ sơ thật."""
	from vagabond import viec_tu_dong as vtd
	vai = set(vai or ())
	cd = _cd()
	hn = _hom_nay()
	loc0 = {"name": ["in", list(chi_ma) or [""]]} if chi_ma is not None else {}
	F = ["name", "ho_ten", "ten_bo_phan", "ngay_bat_dau", "trang_thai", "nguoi_dung", "ly_do_tra_lai", "modified",
		"ung_vien", "onboard", "kham_sk_het_han", "chung_chi", "nguon"]
	ra, da = [], set()

	def them(r, nhom, phu, tt, mo, ngay=None, ben_cho=""):
		if (r.name, nhom) in da:
			return
		da.add((r.name, nhom))
		d = vtd.dong_viec("ho_so_nv", r.name, nhom, phu, str(ngay or r.ngay_bat_dau or "")[:10], False)
		d["tt"] = tt
		d["mo"] = mo
		d["ben_cho"] = ben_cho
		d["ung_vien"] = r.ung_vien
		d["onboard"] = r.onboard
		ra.append(d)

	dang = [CHUA_GUI, TRA_LAI]
	for r in frappe.get_all(DT, filters=dict(loc0, nguoi_dung=nguoi, trang_thai=["in", dang]), fields=F, limit_page_length=0):
		tt, cau = han_hoan_thien(r.ngay_bat_dau, cd["nhac_truoc_ngay"], hn)
		if r.trang_thai == TRA_LAI:
			them(r, "Sửa hồ sơ nhân sự", "Bị trả lại: %s" % str(r.ly_do_tra_lai or "")[:100], "tra_lai", "ho_so")
		elif r.nguon == NGUON_IPOS:
			# v703: nhân viên đang làm, hồ sơ chuyển từ iPOS HRM: không có hạn ngày đi làm.
			them(r, "Kiểm tra và bổ sung hồ sơ nhân sự", "Thông tin cũ đã điền sẵn, bổ sung phần còn thiếu rồi gửi duyệt",
				"cho_lam", "ho_so", str(r.modified)[:10])
		else:
			them(r, "Hoàn thiện hồ sơ nhân sự", cau, tt, "ho_so")
	# v793, Codex #741: hồ sơ đã duyệt thay theo iPOS mà còn thiếu (đồng ý, giấy tờ): chính chủ bổ sung.
	for r in frappe.get_all(DT, filters=dict(loc0, nguoi_dung=nguoi, trang_thai=DA_DUYET), fields=F, limit_page_length=0):
		nhac = nhac_cua(frappe.get_doc(DT, r.name), cd)
		if nhac:
			# v839: nói rõ đây là hồ sơ của chính người xem (Thu mua 16/12 tưởng hồ sơ người khác).
			them(r, "Hồ sơ của bạn còn thiếu", cau_con_thieu(nhac["thieu"]) + (" · hạn %s" % _dmy(nhac["han"]) if nhac["han"] else ""),
				nhac["tt"], "ho_so", nhac["han"] or str(r.modified)[:10])
	if vai & VAI_KE_TOAN:
		# v943: nhân viên quá hạn bổ sung hồ sơ, mỗi người một dòng mở thẳng hồ sơ người đó.
		from vagabond import ho_so_qua_han
		for r, nhac in ho_so_qua_han.danh_sach(chi_ma, cd):
			if r.nguoi_dung != nguoi:
				them(r, ho_so_qua_han.NHOM, ho_so_qua_han.cau_dong(r, nhac), "qua_han", "ho_so", nhac["han"])
	duyet_duoc = nguoi_duyet_duoc(vai, _co_tk_pns())
	if duyet_duoc:
		for r in frappe.get_all(DT, filters=dict(loc0, trang_thai=CHO_DUYET), fields=F, order_by="modified asc", limit_page_length=0):
			them(r, "Hồ sơ nhân sự chờ duyệt", "%s · %s · đi làm %s" % (r.ho_ten or "", r.ten_bo_phan or "", _dmy(r.ngay_bat_dau)),
				"cho_duyet", "ho_so")
	from vagabond import onboard as ob
	if _co_tuyen_dung() or ob.la_nguoi_duyet(vai):
		rows = frappe.get_all(DT, filters=dict(loc0, trang_thai=["in", dang]), fields=F, limit_page_length=0)
		# v839 (Thu mua báo 16/12/2026): chỉ người đề xuất onboard người mới này nhận việc nhắc,
		# không phải mọi quản lý có quyền tuyển dụng. Một lượt đọc cho mọi phiếu onboard.
		ma_ob = sorted({r.onboard for r in rows if r.onboard})
		de_xuat = {o.name: o.nguoi_de_xuat for o in frappe.get_all(ob.DT, filters={"name": ["in", ma_ob]},
			fields=["name", "nguoi_de_xuat"], limit_page_length=0)} if ma_ob else {}
		for r in rows:
			# Người mời ở ô Mời nhân viên (nguồn "Mời nhân viên") không có phiếu onboard để mở.
			if r.nguoi_dung == nguoi or r.nguon in (NGUON_IPOS, "Mời nhân viên"):
				continue
			if not ob.nhan_viec_cua_phieu(de_xuat.get(r.onboard), nguoi, vai):
				continue
			tt, _cau = han_hoan_thien(r.ngay_bat_dau, cd["nhac_truoc_ngay"], hn)
			if tt in ("sap_han", "qua_han"):
				them(r, "Người mới chưa gửi hồ sơ", "%s · %s · đi làm %s" % (r.ho_ten or "", r.ten_bo_phan or "", _dmy(r.ngay_bat_dau)),
					tt, "onboard")
	if cd["nhac_het_han_ngay"]:
		loc = dict(loc0, trang_thai=DA_DUYET, da_xoa_giay_to=0)
		if not duyet_duoc:
			loc["nguoi_dung"] = nguoi
		for r in frappe.get_all(DT, filters=loc, fields=F, limit_page_length=0):
			hs = {"kham_sk_het_han": str(r.kham_sk_het_han or "")[:10], "chung_chi": _j(r.chung_chi, [])}
			for ten, hh in giay_sap_het_han(hs, cd["nhac_het_han_ngay"], hn):
				ai = "" if r.nguoi_dung == nguoi else (r.ho_ten or "") + " · "
				them(r, "Giấy tờ sắp hết hạn: %s" % ten, "%shết hạn %s" % (ai, _dmy(hh)),
					"qua_han" if _ngay(hh) < hn else "sap_han", "ho_so", hh, ben_cho="Kế toán" if ai else "")
	return ra


# ------------------------------------------------------------- xoá giấy tờ khi nghỉ việc

def xoa_giay_to_nghi_viec(chi_ma=None):
	"""Chạy hằng ngày: nhân viên đã nghỉ (Employee Left, có ngày nghỉ) quá số ngày giữ trong
	Cài đặt nhân sự thì xoá ảnh và tệp giấy tờ (tài liệu 8.1, anh chốt 30 ngày).
	chi_ma: ca bench truyền đúng hồ sơ của ca."""
	cd = _cd()
	hn = _hom_nay()
	loc = {"da_xoa_giay_to": 0, "nhan_vien": ["is", "set"]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	da_xoa = []
	for r in frappe.get_all(DT, filters=loc, fields=["name", "nhan_vien"], limit_page_length=0):
		e = frappe.db.get_value("Employee", r.nhan_vien, ["status", "relieving_date"], as_dict=True)
		if not e or e.status != "Left" or not den_han_xoa(e.relieving_date, cd["giu_giay_to_ngay"], hn):
			continue
		try:
			doc = _doc_khoa(r.name)
			for muc in _j(doc.get("tep"), {}).values():
				_xoa_file(muc)
			for f in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": r.name}, pluck="name",
					limit_page_length=0):
				frappe.delete_doc("File", f, ignore_permissions=True, force=True)
			doc.tep = "{}"
			doc.da_xoa_giay_to = 1
			_ghi_nk(doc, "Xoá ảnh và tệp giấy tờ sau %d ngày nghỉ việc" % cd["giu_giay_to_ngay"])
			_luu(doc)
			da_xoa.append(r.name)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ho_so_nhan_su: xoa giay to %s" % r.name)
	return da_xoa
