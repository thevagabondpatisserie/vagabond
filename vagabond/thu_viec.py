"""Đánh giá thử việc và báo Phòng Nhân sự ký hợp đồng (v702, nhân sự đợt 1c).

Anh Việt chốt 30/11/2026:
- Trưởng bộ phận (người đã đề xuất onboard) chấm, Kế toán hoặc giám đốc duyệt, một người
  là đủ. Giống luồng onboard.
- Đạt thì báo Phòng Nhân sự ký hợp đồng chính thức: duyệt xong bấm "Gửi Phòng Nhân sự"
  sau khi xem trước email. Phòng Nhân sự bấm "Đã ký hợp đồng"; chưa có tài khoản Phòng
  Nhân sự thì Kế toán hoặc giám đốc ghi nhận thay.
- Thời gian thử việc giữ theo tháng như phiếu onboard (không đổi trong đợt này).

Bộ luật Lao động 2019: chỉ thử việc một lần cho một công việc, không gia hạn (Điều 25),
hết thử việc phải báo kết quả cho người lao động (Điều 27). Nên kết quả chỉ có Đạt hoặc
Không đạt, không có "kéo dài thử việc".

Phiếu tạo một lần cho mỗi phiếu onboard đã được Phòng Nhân sự duyệt, khi còn số ngày
"Nhắc đánh giá trước khi hết thử việc" (Cài đặt nhân sự). Quản lý mở sớm hơn cũng được.

Phần THUẦN ở trên để ca kiểm khung chạy tay không; phần chạm Frappe ở dưới.
"""

import json
from datetime import date, datetime, timedelta

DT = "Vagabond Danh Gia Thu Viec"

CHO_DG = "Chờ đánh giá"
CHO_DUYET = "Chờ duyệt"
TRA_LAI = "Trả lại"
DA_DUYET = "Đã duyệt"
DA_GUI = "Đã gửi Phòng Nhân sự"
HOAN_TAT = "Hoàn tất"
TRANG_THAI = (CHO_DG, CHO_DUYET, TRA_LAI, DA_DUYET, DA_GUI, HOAN_TAT)

DAT = "Đạt"
KHONG_DAT = "Không đạt"
KET_QUA = (DAT, KHONG_DAT)

# Thang điểm từng tiêu chí, chữ hiện ngay dưới chip số.
THANG_DIEM = {1: "Chưa đạt", 2: "Cần cố gắng", 3: "Đạt", 4: "Tốt", 5: "Rất tốt"}

# Năm tiêu chí mặc định (sửa được ở Cài đặt nhân sự, nhóm Thử việc).
TIEU_CHI_MAC_DINH = (
	"Chuyên môn, tay nghề",
	"Chuyên cần, đúng giờ",
	"Tuân thủ quy trình, vệ sinh an toàn thực phẩm",
	"Thái độ, tinh thần học hỏi",
	"Phối hợp với đồng đội",
)
TOI_DA_TIEU_CHI = 8

# Thời hạn hợp đồng đề nghị Phòng Nhân sự (Điều 20: xác định thời hạn tối đa 36 tháng).
THOI_HAN_HD = ("Theo Phòng Nhân sự", "12 tháng", "24 tháng", "36 tháng", "Không xác định thời hạn")


def thoi_han_tu_onboard(v):
	"""THUẦN (v824): phiếu đánh giá mở với thời hạn hợp đồng đã ghi trên phiếu onboard nếu nằm trong
	danh sách của màn đánh giá; 1, 3, 6 tháng, phiếu cũ chưa ghi hay chữ lạ thì Theo Phòng Nhân sự."""
	v = str(v or "").strip()
	return v if v in THOI_HAN_HD else THOI_HAN_HD[0]


MAC_DINH = {"nhac_danh_gia_tv": 7}
GIOI_HAN = {"nhac_danh_gia_tv": (0, 30)}
TEN_CAI_DAT = {"nhac_danh_gia_tv": "Nhắc đánh giá trước khi hết thử việc (ngày)"}

TOI_DA_LUONG = 1000000000

# Ô vào email. Đổi một ô sau khi đã duyệt thì phiếu về Chờ duyệt.
O_KHOA = ("ket_qua", "ngay_chinh_thuc", "ngay_lam_cuoi", "luong_chinh_thuc", "ten_phu_cap", "phu_cap", "thoi_han_hd")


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


def _so(v):
	if v is None or v == "":
		return None
	try:
		return float(v)
	except (TypeError, ValueError):
		return "loi"


def _dmy(v):
	d = _ngay(v)
	return d.strftime("%d/%m/%Y") if d else ""


def _tien(v):
	try:
		return "{:,.0f}".format(float(v or 0)).replace(",", ".") + " đ"
	except (TypeError, ValueError):
		return str(v or "")


# ------------------------------------------------------------- cài đặt

def tieu_chi_tu_chu(chu):
	"""THUẦN: tiêu chí từ ô cài đặt (mỗi dòng một tiêu chí). Bỏ dòng trống, trùng; tối đa 8."""
	ra = []
	for d in str(chu or "").split("\n"):
		d = " ".join(d.split())[:80]
		if d and d.lower() not in [x.lower() for x in ra]:
			ra.append(d)
	return ra[:TOI_DA_TIEU_CHI]


def lay_cai_dat(tho):
	"""THUẦN: nhóm Thử việc của Cài đặt nhân sự. Ô None lấy mặc định; 0 là người dùng chọn."""
	tho = tho or {}
	v = tho.get("nhac_danh_gia_tv")
	tc = tieu_chi_tu_chu(tho.get("tieu_chi_tv"))
	return {"nhac_danh_gia_tv": MAC_DINH["nhac_danh_gia_tv"] if v is None else int(v),
		"tieu_chi": tc or list(TIEU_CHI_MAC_DINH)}


def kiem_cai_dat(du_lieu):
	"""THUẦN: kiểm ô nhóm Thử việc trước khi lưu. Trả (câu lỗi, giá trị). Ô không gửi lên thì
	giữ nguyên (không có trong giá trị trả về); gửi lên rỗng là về mặc định (None)."""
	d = dict(du_lieu or {})
	ra = {}
	if "nhac_danh_gia_tv" in d:
		v = _so(d.get("nhac_danh_gia_tv"))
		nho, lon = GIOI_HAN["nhac_danh_gia_tv"]
		if v is not None and (v == "loi" or v != int(v) or v < nho or v > lon):
			return "%s là số nguyên từ %d tới %d." % (TEN_CAI_DAT["nhac_danh_gia_tv"], nho, lon), {}
		ra["nhac_danh_gia_tv"] = None if v is None else int(v)
	if "tieu_chi_tv" in d:
		dong = [x for x in str(d.get("tieu_chi_tv") or "").split("\n") if x.strip()]
		if len(dong) > TOI_DA_TIEU_CHI:
			return "Tối đa %d tiêu chí đánh giá thử việc." % TOI_DA_TIEU_CHI, {}
		tc = tieu_chi_tu_chu(d.get("tieu_chi_tv"))
		ra["tieu_chi_tv"] = "\n".join(tc) if tc else None
	return "", ra


def cai_dat_cho_man(tho):
	"""THUẦN: nhóm Thử việc của màn Cài đặt nhân sự."""
	tho = tho or {}
	cd = lay_cai_dat(tho)
	return {"tho": {"nhac_danh_gia_tv": tho.get("nhac_danh_gia_tv"), "tieu_chi_tv": tho.get("tieu_chi_tv") or ""},
		"mac_dinh": {"nhac_danh_gia_tv": MAC_DINH["nhac_danh_gia_tv"], "tieu_chi_tv": "\n".join(TIEU_CHI_MAC_DINH)},
		"dung": cd, "ten": TEN_CAI_DAT, "gioi_han": {k: list(v) for k, v in GIOI_HAN.items()}}


# ------------------------------------------------------------- mốc ngày

def den_han_tao(het_thu_viec, nhac, hom_nay):
	"""THUẦN: tới ngày tạo phiếu đánh giá chưa (còn đúng `nhac` ngày tới hết thử việc,
	hoặc đã qua). 0 ngày là tạo đúng ngày hết thử việc."""
	het = _ngay(het_thu_viec)
	hn = _ngay(hom_nay)
	if not het or not hn:
		return False
	return hn >= het - timedelta(days=int(nhac or 0))


def han_danh_gia(het_thu_viec, hom_nay):
	"""THUẦN: (mã trạng thái Việc cần làm, câu). Quá ngày hết thử việc là quá hạn; còn tới
	3 ngày là sắp hạn."""
	het = _ngay(het_thu_viec)
	hn = _ngay(hom_nay)
	if not het or not hn:
		return "cho_lam", ""
	con = (het - hn).days
	if con < 0:
		return "qua_han", "Hết thử việc %s, quá %d ngày chưa đánh giá" % (_dmy(het), -con)
	if con == 0:
		return "sap_han", "Hết thử việc hôm nay"
	if con <= 3:
		return "sap_han", "Còn %d ngày hết thử việc (%s)" % (con, _dmy(het))
	return "cho_lam", "Hết thử việc %s" % _dmy(het)


def ngay_sau(v, so=1):
	d = _ngay(v)
	return str(d + timedelta(days=so)) if d else None


# ------------------------------------------------------------- phiếu

def chuan_diem(diem, tieu_chi):
	"""THUẦN: điểm theo tên tiêu chí. Trả (câu lỗi, danh sách {ten, diem}). Điểm thiếu để None.
	Lưu theo tên tiêu chí (không theo số thứ tự) để đổi Cài đặt sau này không lệch phiếu cũ."""
	if isinstance(diem, str):
		try:
			diem = json.loads(diem or "[]")
		except ValueError:
			return "Điểm đánh giá chưa đúng.", []
	theo_ten = {}
	for x in diem or []:
		if isinstance(x, dict) and x.get("ten"):
			theo_ten[str(x["ten"])] = x.get("diem")
	ra = []
	for ten in tieu_chi:
		v = theo_ten.get(ten)
		if v is None or v == "":
			ra.append({"ten": ten, "diem": None})
			continue
		try:
			v = int(v)
		except (TypeError, ValueError):
			return "Điểm %s chưa đúng." % ten.lower(), []
		if v not in THANG_DIEM:
			return "Điểm %s phải từ 1 tới 5." % ten.lower(), []
		ra.append({"ten": ten, "diem": v})
	return "", ra


def diem_tb(diem):
	"""THUẦN: điểm trung bình các tiêu chí đã chấm, một chữ số thập phân; chưa chấm là None.
	Làm tròn nửa lên bằng số nguyên (Codex #636: round của Python làm tròn 3,25 thành 3,2 còn
	Math.round của app ra 3,3). Cùng luật dgTb trên app, ca kiểm chốt hai bên cùng bảng."""
	ds = [int(x["diem"]) for x in diem or [] if x.get("diem")]
	if not ds:
		return None
	n = len(ds)
	return ((sum(ds) * 20 + n) // (2 * n)) / 10.0


def chuan_phieu(du_lieu, tieu_chi, ngay_bat_dau=None, gui=False):
	"""THUẦN: chuẩn hoá phiếu đánh giá. Lưu nháp cho thiếu; gửi duyệt thì phải đủ.
	Trả (câu lỗi, giá trị)."""
	d = dict(du_lieu or {})
	loi, diem = chuan_diem(d.get("diem"), tieu_chi)
	if loi:
		return loi, {}
	ra = {"diem": diem}
	ra["nhan_xet"] = str(d.get("nhan_xet") or "").strip()[:2000]
	kq = str(d.get("ket_qua") or "").strip()
	if kq and kq not in KET_QUA:
		return "Kết quả thử việc chỉ là Đạt hoặc Không đạt.", {}
	ra["ket_qua"] = kq
	for k, ten in (("ngay_chinh_thuc", "Ngày bắt đầu hợp đồng chính thức"), ("ngay_lam_cuoi", "Ngày làm việc cuối")):
		v = _ngay(d.get(k))
		if d.get(k) and not v:
			return "%s chưa đúng." % ten, {}
		ra[k] = str(v) if v else None
	for k, ten in (("luong_chinh_thuc", "Lương chính thức"), ("phu_cap", "Phụ cấp")):
		v = _so(d.get(k))
		if v == "loi" or (v is not None and (v < 0 or v > TOI_DA_LUONG)):
			return "%s chưa đúng." % ten, {}
		ra[k] = v
	ra["ten_phu_cap"] = str(d.get("ten_phu_cap") or "").strip()[:140]
	th = str(d.get("thoi_han_hd") or "").strip()
	if th and th not in THOI_HAN_HD:
		return "Thời hạn hợp đồng chưa đúng.", {}
	ra["thoi_han_hd"] = th or THOI_HAN_HD[0]
	if ra["phu_cap"] and not ra["ten_phu_cap"]:
		return "Ghi tên phụ cấp (ví dụ Xe máy cá nhân).", {}
	# Kết quả Không đạt thì không giữ ô của hợp đồng chính thức, và ngược lại: phiếu không
	# mang số của nhánh không chọn vào email.
	if kq == KHONG_DAT:
		ra["ngay_chinh_thuc"] = None
	elif kq == DAT:
		ra["ngay_lam_cuoi"] = None
	if not gui:
		return "", ra
	thieu = [x["ten"] for x in diem if not x["diem"]]
	if thieu:
		return "Chấm đủ %d tiêu chí. Còn thiếu: %s." % (len(diem), ", ".join(t.lower() for t in thieu)), {}
	if not kq:
		return "Chọn kết quả thử việc: Đạt hoặc Không đạt.", {}
	thap = [x["ten"] for x in diem if x["diem"] <= 2]
	if (kq == KHONG_DAT or thap) and len(ra["nhan_xet"]) < 10:
		return ("Ghi nhận xét (ít nhất 10 ký tự) khi kết quả Không đạt hoặc có tiêu chí dưới 3 điểm, "
			"để Kế toán, giám đốc và Phòng Nhân sự hiểu lý do."), {}
	nbd = _ngay(ngay_bat_dau)
	if kq == DAT:
		if not ra["ngay_chinh_thuc"]:
			return "Chọn ngày bắt đầu hợp đồng chính thức.", {}
		if nbd and _ngay(ra["ngay_chinh_thuc"]) <= nbd:
			return "Ngày bắt đầu hợp đồng chính thức phải sau ngày bắt đầu làm việc.", {}
		if not ra["luong_chinh_thuc"]:
			return "Ghi lương chính thức.", {}
	else:
		if not ra["ngay_lam_cuoi"]:
			return "Chọn ngày làm việc cuối.", {}
		if nbd and _ngay(ra["ngay_lam_cuoi"]) < nbd:
			return "Ngày làm việc cuối không được trước ngày bắt đầu làm việc.", {}
	return "", ra


def doi_khoa(cu, moi):
	"""THUẦN: các ô vào email đã đổi giữa hai bản (số so theo giá trị, ngày theo YYYY-MM-DD)."""
	def chuan(k, v):
		if k in ("luong_chinh_thuc", "phu_cap"):
			try:
				return round(float(v or 0), 2)
			except (TypeError, ValueError):
				return v
		if k in ("ngay_chinh_thuc", "ngay_lam_cuoi"):
			return str(v or "")[:10]
		return str(v or "").strip()
	cu, moi = cu or {}, moi or {}
	return [k for k in O_KHOA if chuan(k, cu.get(k)) != chuan(k, moi.get(k))]


# ------------------------------------------------------------- bước và quyền

VAI_DUYET = {"Accounts Manager", "AP Kiểm soát (FIN)", "Giám đốc", "AP Giám đốc", "System Manager"}
VAI_PNS = "VGB - Phòng Nhân sự"

VIEC = ("luu", "gui_duyet", "duyet", "tra_lai", "gui", "pns_xong", "pns_tra_lai")


def la_nguoi_duyet(vai):
	return bool(set(vai or ()) & VAI_DUYET)


def la_pns(vai):
	return VAI_PNS in set(vai or ())


def kiem_viec(tt, viec, vai, cham_duoc, co_tk_pns):
	"""THUẦN: một thao tác có được làm ở bước này không. Trả (câu lỗi, bước mới).
	cham_duoc: người đánh giá của phiếu, quản lý tuyển dụng hoặc Kế toán, giám đốc."""
	tt = tt or CHO_DG
	if viec in ("luu", "gui_duyet"):
		if not cham_duoc:
			return "Chỉ trưởng bộ phận đã đề xuất onboard, quản lý tuyển dụng, Kế toán hoặc giám đốc chấm thử việc.", tt
		if tt in (DA_GUI, HOAN_TAT):
			return "Phiếu đã gửi Phòng Nhân sự. Phòng Nhân sự trả lại thì mới sửa được.", tt
		if viec == "luu":
			if tt not in (CHO_DG, TRA_LAI):
				return "Phiếu đã gửi duyệt. Sửa thì bấm Gửi duyệt lại để Kế toán hoặc giám đốc duyệt lại.", tt
			return "", tt
		return "", CHO_DUYET
	if viec in ("duyet", "tra_lai"):
		if not la_nguoi_duyet(vai):
			return "Chỉ Kế toán hoặc giám đốc duyệt đánh giá thử việc.", tt
		if tt != CHO_DUYET:
			return "Phiếu đang ở bước %s, không còn chờ duyệt." % tt.lower(), tt
		return "", (DA_DUYET if viec == "duyet" else TRA_LAI)
	if viec == "gui":
		if not la_nguoi_duyet(vai):
			return "Chỉ Kế toán hoặc giám đốc gửi kết quả thử việc cho Phòng Nhân sự.", tt
		if tt != DA_DUYET:
			return "Phiếu phải được Kế toán hoặc giám đốc duyệt rồi mới gửi Phòng Nhân sự.", tt
		return "", DA_GUI
	if viec in ("pns_xong", "pns_tra_lai"):
		if co_tk_pns:
			if not la_pns(vai):
				return "Phòng Nhân sự tự xác nhận trên tài khoản của mình.", tt
		elif not la_nguoi_duyet(vai):
			return "Chưa có tài khoản Phòng Nhân sự: Kế toán hoặc giám đốc ghi nhận thay.", tt
		if tt != DA_GUI:
			return "Phiếu chưa gửi Phòng Nhân sự hoặc đã được xử lý.", tt
		return "", (HOAN_TAT if viec == "pns_xong" else TRA_LAI)
	return "Thao tác không có.", tt


SAU_VIEC = {"duyet": (DA_DUYET, DA_GUI, HOAN_TAT), "gui": (DA_GUI, HOAN_TAT), "pns_xong": (HOAN_TAT,)}


def da_xu_ly_truoc(viec, tt):
	"""THUẦN: thao tác này đã được làm xong trước đó (bấm hai lần, hai người cùng bấm)."""
	return tt in SAU_VIEC.get(viec, ())


def nhan(tt, ket_qua, het_thu_viec=None, hom_nay=None):
	"""THUẦN: (chữ, màu) của phiếu trên chip. Màu: r đỏ, y vàng, b xanh dương, g xanh lá, x xám."""
	if tt == HOAN_TAT:
		return ("Đã ký hợp đồng", "g") if ket_qua == DAT else ("Kết thúc thử việc", "x")
	if tt == DA_GUI:
		return ("Chờ ký hợp đồng", "b") if ket_qua == DAT else ("Chờ làm thủ tục", "b")
	if tt == CHO_DG:
		if hom_nay and het_thu_viec and han_danh_gia(het_thu_viec, hom_nay)[0] == "qua_han":
			return ("Quá hạn đánh giá", "r")
		return ("Chờ đánh giá", "y")
	return {CHO_DUYET: ("Chờ duyệt", "y"), TRA_LAI: ("Bị trả lại", "r"), DA_DUYET: ("Đã duyệt, chờ gửi", "b"),
		}.get(tt, (tt or "", "y"))


# ------------------------------------------------------------- email

def van_ban(p):
	"""THUẦN: tiêu đề và thân email gửi Phòng Nhân sự. Không gửi điểm từng tiêu chí: Phòng
	Nhân sự cần kết quả, ngày và lương để làm hợp đồng. Trả (tiêu đề, thân chữ thường)."""
	ho_ten = p.get("ho_ten") or ""
	bp = p.get("ten_bo_phan") or p.get("bo_phan") or ""
	dau = [
		"1. Họ và tên: %s" % ho_ten,
		"2. Bộ phận: %s%s" % (bp, (", trưởng bộ phận: %s" % p["truong_bo_phan"]) if p.get("truong_bo_phan") else ""),
		"3. Thời gian thử việc: từ %s tới %s" % (_dmy(p.get("ngay_bat_dau")), _dmy(p.get("het_thu_viec"))),
	]
	if p.get("ket_qua") == DAT:
		td = "Ký hợp đồng chính thức: %s, từ %s" % (ho_ten, _dmy(p.get("ngay_chinh_thuc")))
		luong = _tien(p.get("luong_chinh_thuc")) + "/tháng"
		if float(p.get("phu_cap") or 0) > 0:
			luong += ", phụ cấp %s %s/tháng" % ((p.get("ten_phu_cap") or "").lower(), _tien(p.get("phu_cap")))
		dong = dau + [
			"4. Kết quả thử việc: Đạt",
			"5. Ngày bắt đầu hợp đồng chính thức: %s" % _dmy(p.get("ngay_chinh_thuc")),
			"6. Lương chính thức: %s" % luong,
			"7. Thời hạn hợp đồng: %s" % (p.get("thoi_han_hd") or THOI_HAN_HD[0]),
		]
		mo = "Kính gửi Phòng Nhân sự, The Vagabond Pâtisserie báo kết quả thử việc và đề nghị ký hợp đồng lao động chính thức như sau:"
	else:
		td = "Kết thúc thử việc: %s, làm việc tới %s" % (ho_ten, _dmy(p.get("ngay_lam_cuoi")))
		dong = dau + [
			"4. Kết quả thử việc: Không đạt",
			"5. Ngày làm việc cuối: %s" % _dmy(p.get("ngay_lam_cuoi")),
		]
		mo = "Kính gửi Phòng Nhân sự, The Vagabond Pâtisserie báo kết quả thử việc không đạt, đề nghị làm thủ tục kết thúc thử việc như sau:"
	return td, "\n".join([mo, ""] + dong)


def thu_html(tieu_de, than):
	"""Email đi qua khuôn thư chung, cùng bố cục email onboard: đoạn mở đầu rồi các mục hai cột.
	Thân chữ thường (van_ban) là nguồn duy nhất của nội dung."""
	import re
	from vagabond import thu_khung
	mo, muc = [], []
	for dong in str(than or "").split("\n"):
		m = re.match(r"^\d+\. ([^:]+): (.*)$", dong)
		if m:
			muc.append((m.group(1), thu_khung.h(m.group(2))))
		elif dong.strip():
			mo.append(thu_khung.doan(thu_khung.h(dong.strip())))
	return thu_khung.khung(tieu_de, "".join(mo) + thu_khung.cap(muc), chan="ncc", nhan="Kết quả thử việc", banner="ket_qua_thu_viec")


# ------------------------------------------------------------- ô Nhân viên

TV_IPOS_THEO_DOI = ("Đang thử việc", "Chưa rõ")


def trang_thai_nv(e_status, het_thu_viec, ngay_chinh_thuc_emp, dg_tt, dg_kq, hom_nay, tv_ipos=None):
	"""THUẦN: nhóm và chip của một người ở ô Nhân viên. Trả (nhóm, chữ, màu, dòng phụ).
	Nhóm: thu_viec, chinh_thuc, nghi. tv_ipos: trạng thái thử việc mang sang từ iPOS (v703):
	còn thử việc hoặc chưa rõ thì KHÔNG hiện Chính thức, Phòng Nhân sự theo dõi trên iPOS."""
	het = _ngay(het_thu_viec)
	if e_status == "Left" or (dg_tt == HOAN_TAT and dg_kq == KHONG_DAT):
		return "nghi", "Đã nghỉ", "x", ""
	if _ngay(ngay_chinh_thuc_emp) or (dg_tt == HOAN_TAT and dg_kq == DAT):
		d = _ngay(ngay_chinh_thuc_emp)
		return "chinh_thuc", "Chính thức", "g", ("Chính thức từ %s" % _dmy(d)) if d else ""
	# v793: người còn thử việc theo iPOS đã nhập ngày hết thử việc (bảng kỳ thử việc): hiện ngày
	# hết, quá ngày thì đỏ để ghi nhận Chính thức hoặc Đã nghỉ ở ô Nhân viên (không có phiếu đánh giá).
	if het and tv_ipos in ("Đang thử việc", "Chưa rõ") and not dg_tt:
		if het < _ngay(hom_nay):
			return "thu_viec", "Quá hạn ghi nhận", "r", "Hết thử việc %s, chưa ghi nhận Chính thức hay Đã nghỉ" % _dmy(het)
		return "thu_viec", "Thử việc iPOS", "y", "Hết thử việc %s" % _dmy(het)
	if het:
		if dg_tt and dg_tt != CHO_DG:
			chu, mau = nhan(dg_tt, dg_kq)
			return "thu_viec", chu, mau, "Hết thử việc %s" % _dmy(het)
		ma, cau = han_danh_gia(het, hom_nay)
		if ma == "qua_han":
			return "thu_viec", "Quá hạn đánh giá", "r", cau
		return "thu_viec", "Thử việc", "y", cau
	if tv_ipos == "Đang thử việc":
		return "thu_viec", "Thử việc iPOS", "y", "Phòng Nhân sự theo dõi trên iPOS tới hết kỳ"
	if tv_ipos == "Chưa rõ":
		return "thu_viec", "Chưa rõ thử việc", "y", "Phòng Nhân sự xác nhận trạng thái trên iPOS"
	return "chinh_thuc", "Chính thức", "g", ""


# ------------------------------------------------------------- phần chạm Frappe

# v828 Ghi chính thức hàng loạt người thử việc chuyển từ iPOS (anh Việt chọn 16/12/2026).
# Người iPOS ghi "Đang thử việc" hoặc chưa có dữ liệu thử việc mà đã đi làm lâu: máy tính ngày
# chính thức, giám đốc hoặc Kế toán xem trước rồi bấm một lần. Ngày: ngày hết thử việc iPOS
# cộng 1 nếu có, không có thì ngày vào làm cộng SO_NGAY_TV_IPOS. Ngày chưa tới thì chưa ghi.
SO_NGAY_TV_IPOS = 60
CT_SE_GHI = "se_ghi"
CT_CHUA_TOI = "chua_toi"
CT_LOI = "loi"
TEN_CT = {CT_SE_GHI: "Sẽ ghi chính thức", CT_CHUA_TOI: "Chưa tới ngày", CT_LOI: "Cần sửa"}
CACH_IPOS = "ipos"
CACH_VAO_LAM = "vao_lam"
TEN_CACH = {CACH_IPOS: "Theo ngày hết thử việc iPOS", CACH_VAO_LAM: "Vào làm cộng %d ngày" % SO_NGAY_TV_IPOS}


def ke_hoach_ct(ds, hom_nay, so_ngay=SO_NGAY_TV_IPOS):
	"""THUẦN: ngày chính thức cho từng người thử việc iPOS. ds: dict ho_so, ho_ten, ten_bo_phan,
	tv_ipos, ngay_bat_dau, het_thu_viec. Kiểm bằng đúng luật của nút ghi nhận từng người
	(kiem_ghi_nhan_tv), nên hai đường không lệch nhau. Trả {"dong", "dem"}."""
	hn = _ngay(hom_nay)
	dong, dem = [], {}
	for r in ds or []:
		bd, het = _ngay(r.get("ngay_bat_dau")), _ngay(r.get("het_thu_viec"))
		ra = {"ho_so": r.get("ho_so"), "ho_ten": r.get("ho_ten") or "", "bo_phan": r.get("ten_bo_phan") or "",
			"tv_ipos": r.get("tv_ipos") or "", "vao": str(bd or ""), "het": str(het or ""), "ngay": "", "cach": "", "kq": CT_LOI, "ly_do": ""}
		if het:
			ngay, ra["cach"] = het + timedelta(days=1), CACH_IPOS
		elif bd:
			ngay, ra["cach"] = bd + timedelta(days=int(so_ngay)), CACH_VAO_LAM
		else:
			ngay = None
			ra["ly_do"] = "Thiếu ngày vào làm và ngày hết thử việc. Ghi nhận tay ở ô Nhân viên."
		if ngay:
			ra["ngay"] = str(ngay)
			if hn and ngay > hn:
				ra.update(kq=CT_CHUA_TOI, ly_do="Chính thức từ %s, sau hôm nay nên chưa ghi." % ngay.strftime("%d/%m/%Y"))
			else:
				loi = kiem_ghi_nhan_tv(r.get("tv_ipos"), "chinh_thuc", ngay, bd, hn)
				if loi:
					ra["ly_do"] = loi
				else:
					ra["kq"] = CT_SE_GHI
		dong.append(ra)
		dem[ra["kq"]] = dem.get(ra["kq"], 0) + 1
	return {"dong": dong, "dem": dem, "hom_nay": str(hn or "")}


import frappe  # noqa: E402


def _vai():
	return set(frappe.get_roles())


def _co_tuyen_dung():
	from vagabond import tuyen_dung
	return tuyen_dung.co_quyen()


def _cd_tho():
	from vagabond.onboard import _cai_dat_tho
	return _cai_dat_tho()


def _cd():
	return lay_cai_dat(_cd_tho())


def _pns_thao_tac(vai):
	from vagabond.onboard import pns_thao_tac_duoc
	return pns_thao_tac_duoc(vai)


def _co_tk_pns():
	from vagabond.onboard import pns_lam_tren_app
	return pns_lam_tren_app()


def _bay_gio():
	return frappe.utils.now_datetime()


def _hom_nay():
	return frappe.utils.getdate(frappe.utils.nowdate())


def _ten(u):
	from frappe.utils import get_fullname
	return get_fullname(u) if u else ""


def _j(v, mac_dinh):
	if isinstance(v, (list, dict)):
		return v
	try:
		return json.loads(v) if v else mac_dinh
	except ValueError:
		return mac_dinh


def _ghi_nk(doc, viec, ghi_chu=""):
	nk = _j(doc.get("nhat_ky"), [])
	nk.append({"luc": str(_bay_gio())[:16], "nguoi": _ten(frappe.session.user) or frappe.session.user,
		"viec": viec, "ghi_chu": str(ghi_chu or "")[:300]})
	doc.nhat_ky = json.dumps(nk[-60:], ensure_ascii=False)


def _cham_duoc(doc, vai):
	u = frappe.session.user
	return bool((doc and doc.get("nguoi_danh_gia") == u) or la_nguoi_duyet(vai) or _co_tuyen_dung())


def _xem_duoc(doc, vai):
	"""Phiếu có lương: người đánh giá, quản lý tuyển dụng, Kế toán, giám đốc, Phòng Nhân sự."""
	return _cham_duoc(doc, vai) or la_pns(vai)


def _kiem_xem(doc, vai=None):
	if not _xem_duoc(doc, _vai() if vai is None else vai):
		frappe.throw("Đánh giá thử việc có lương nên chỉ mở cho trưởng bộ phận đánh giá, quản lý tuyển dụng, "
			"Kế toán, giám đốc và Phòng Nhân sự.", frappe.PermissionError)


def _doc_khoa(ma):
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy phiếu đánh giá thử việc %s." % (ma or ""))
	return frappe.get_doc(DT, ma)


def _luu(doc):
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_thu_viec = True
	doc.save(ignore_permissions=True)


def _xung_dot(doc, ban_luu):
	if ban_luu is None or ban_luu == "":
		return False
	try:
		return int(ban_luu) != int(doc.ban_luu or 0)
	except (TypeError, ValueError):
		return True


def tieu_chi_cua(doc):
	"""Tiêu chí của phiếu: phiếu đã chấm ít nhất một tiêu chí giữ đúng bộ tiêu chí lúc chấm;
	phiếu chưa chấm theo Cài đặt hiện tại (đổi tiêu chí trước khi chấm vẫn áp)."""
	diem = _j(doc.get("diem"), [])
	if any(x.get("diem") for x in diem if isinstance(x, dict)):
		return [x.get("ten") for x in diem if isinstance(x, dict) and x.get("ten")]
	return _cd()["tieu_chi"]


def _p(doc):
	"""Ô của phiếu cho phép thuần (email, so đổi)."""
	p = {k: doc.get(k) for k in ("ho_ten", "bo_phan", "ten_bo_phan", "truong_bo_phan", "ngay_bat_dau", "het_thu_viec") + O_KHOA}
	for k in ("ngay_bat_dau", "het_thu_viec", "ngay_chinh_thuc", "ngay_lam_cuoi"):
		p[k] = str(p[k])[:10] if p.get(k) else None
	return p


def _email_tt(doc):
	if not doc.get("email_queue"):
		return ""
	from vagabond.onboard import tinh_trang_email
	return tinh_trang_email(frappe.db.get_value("Email Queue", doc.email_queue, "status"))


def _cho_man(doc):
	vai = _vai()
	co_tk = _co_tk_pns()
	cham = _cham_duoc(doc, vai)
	quyen = {v: 0 if kiem_viec(doc.trang_thai, v, vai, cham, co_tk)[0] else 1 for v in VIEC}
	from vagabond.onboard import _cai_dat
	cdo = _cai_dat()
	diem = chuan_diem(_j(doc.get("diem"), []), tieu_chi_cua(doc))[1]
	p = _p(doc)
	tieu, than = van_ban(p) if p.get("ket_qua") else ("", "")
	hn = _hom_nay()
	return {
		"ma": doc.name, "onboard": doc.onboard, "ho_so": doc.ho_so or "", "trang_thai": doc.trang_thai,
		"nhan": list(nhan(doc.trang_thai, doc.ket_qua, doc.het_thu_viec, hn)),
		"han": list(han_danh_gia(doc.het_thu_viec, hn)), "ban_luu": int(doc.ban_luu or 0),
		"nguoi_danh_gia": _ten(doc.nguoi_danh_gia) if doc.nguoi_danh_gia else "",
		"phieu": dict(p, diem=diem, nhan_xet=doc.nhan_xet or ""), "diem_tb": diem_tb(diem),
		"thang_diem": THANG_DIEM, "thoi_han_chon": list(THOI_HAN_HD), "quyen": quyen,
		"ghi_nhan_thay": 0 if co_tk else 1, "co_email_pns": 1 if cdo["email_phong_nhan_su"] else 0,
		"email_pns": cdo["email_phong_nhan_su"], "email_tt": _email_tt(doc), "gui_lan": int(doc.gui_lan or 0),
		"ly_do_tra_lai": doc.ly_do_tra_lai or "", "tra_lai_boi": doc.tra_lai_boi or "",
		"xem_truoc": {"tieu_de": tieu, "than": than}, "nhat_ky": list(reversed(_j(doc.get("nhat_ky"), [])))[:20],
	}


def tao(onboard, nguoi=None):
	"""Tạo phiếu đánh giá cho một phiếu onboard đã được Phòng Nhân sự duyệt, một lần.
	Khoá dòng phiếu onboard: cron và quản lý cùng mở thì người sau thấy phiếu người trước tạo
	(ô onboard còn có ràng buộc duy nhất)."""
	from vagabond import onboard as ob_m
	r = frappe.db.sql("select name, trang_thai, het_thu_viec, da_an_danh from `tab%s` where name=%%s for update" % ob_m.DT,
		(onboard,), as_dict=True)
	if not r:
		frappe.throw("Không thấy phiếu onboard %s." % (onboard or ""))
	r = r[0]
	ma = frappe.db.get_value(DT, {"onboard": onboard}, "name")
	if ma:
		return ma
	if r.trang_thai != ob_m.PNS_DUYET or int(r.da_an_danh or 0):
		frappe.throw("Phiếu onboard chưa được Phòng Nhân sự duyệt nên chưa đánh giá thử việc được.")
	if not r.het_thu_viec:
		frappe.throw("Người này không thử việc (phiếu onboard ghi 0 tháng) nên không cần đánh giá.")
	ob = frappe.get_doc(ob_m.DT, onboard)
	hs = frappe.db.get_value("Vagabond Ho So Nhan Su", {"onboard": onboard}, ["name", "nhan_vien"], as_dict=True) or {}
	doc = frappe.new_doc(DT)
	doc.update({
		"onboard": onboard, "ung_vien": ob.ung_vien, "ho_so": hs.get("name"), "nhan_vien": hs.get("nhan_vien"),
		"ho_ten": ob.ho_ten, "bo_phan": ob.bo_phan, "ten_bo_phan": ob.ten_bo_phan, "truong_bo_phan": ob.truong_bo_phan,
		"ngay_bat_dau": ob.ngay_bat_dau, "het_thu_viec": ob.het_thu_viec, "nguoi_danh_gia": ob.nguoi_de_xuat,
		"trang_thai": CHO_DG, "diem": json.dumps(chuan_diem([], _cd()["tieu_chi"])[1], ensure_ascii=False),
		"ngay_chinh_thuc": ngay_sau(ob.het_thu_viec), "luong_chinh_thuc": ob.luong_chinh_thuc,
		"ten_phu_cap": ob.ten_phu_cap, "phu_cap": ob.phu_cap, "thoi_han_hd": thoi_han_tu_onboard(ob.get("thoi_han_hd")), "ban_luu": 0,
	})
	_ghi_nk(doc, "Tạo phiếu đánh giá thử việc", "Quản lý mở sớm" if nguoi else "Tới hạn nhắc trong Cài đặt nhân sự")
	doc.flags.vgb_thu_viec = True
	doc.insert(ignore_permissions=True)
	return doc.name


def tao_phieu_den_han(chi_ma=None):
	"""Chạy hằng ngày: phiếu onboard đã được Phòng Nhân sự duyệt, có ngày hết thử việc, tới
	hạn nhắc mà chưa có phiếu đánh giá thì tạo. Đọc đủ, không giới hạn số dòng; một phiếu lỗi
	không chặn phiếu khác. chi_ma: ca bench truyền đúng phiếu onboard của ca."""
	from vagabond import onboard as ob_m
	cd = _cd()
	hn = _hom_nay()
	loc = {"trang_thai": ob_m.PNS_DUYET, "da_an_danh": 0, "het_thu_viec": ["is", "set"]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	da = set(frappe.get_all(DT, filters={"onboard": ["in", [r.name for r in frappe.get_all(ob_m.DT, filters=loc,
		fields=["name"], limit_page_length=0)] or [""]]}, pluck="onboard", limit_page_length=0))
	ra = []
	for r in frappe.get_all(ob_m.DT, filters=loc, fields=["name", "het_thu_viec"], order_by="het_thu_viec asc", limit_page_length=0):
		if r.name in da or not den_han_tao(r.het_thu_viec, cd["nhac_danh_gia_tv"], hn):
			continue
		try:
			ra.append(tao(r.name))
		except Exception:
			frappe.log_error(frappe.get_traceback(), "thu_viec: tao phieu %s" % r.name)
	return ra


@frappe.whitelist(methods=["POST"])
def mo(onboard=None):
	"""Mở phiếu đánh giá của một người (tạo nếu chưa có). Quản lý mở sớm trước hạn nhắc được."""
	vai = _vai()
	nguoi_dx = frappe.db.get_value("Vagabond Onboard", onboard, "nguoi_de_xuat") if onboard else None
	tao_duoc = la_nguoi_duyet(vai) or _co_tuyen_dung() or (nguoi_dx and nguoi_dx == frappe.session.user)
	if not (tao_duoc or la_pns(vai)):
		_kiem_xem(None, vai)
	ma = frappe.db.get_value(DT, {"onboard": onboard}, "name")
	if not ma:
		if not tao_duoc:
			frappe.throw("Phiếu đánh giá chưa được tạo. Hệ thống tạo khi tới hạn nhắc trong Cài đặt nhân sự.")
		ma = tao(onboard, nguoi=frappe.session.user)
	return xem(ma)


@frappe.whitelist()
def xem(ma=None):
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy phiếu đánh giá thử việc.")
	doc = frappe.get_doc(DT, ma)
	_kiem_xem(doc)
	return _cho_man(doc)


def _chuyen(ma, ban_luu, viec):
	# Kiểm quyền xem TRƯỚC mọi nhánh trả màn (xung đột, đã xử lý): màn có lương.
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy phiếu đánh giá thử việc.")
	vai = _vai()
	_kiem_xem(frappe.get_doc(DT, ma), vai)
	doc = _doc_khoa(ma)
	if _xung_dot(doc, ban_luu):
		ra = _cho_man(doc)
		ra["xung_dot"] = 1
		return doc, None, ra
	loi, moi = kiem_viec(doc.trang_thai, viec, vai, _cham_duoc(doc, vai), _co_tk_pns())
	if loi:
		if da_xu_ly_truoc(viec, doc.trang_thai):
			ra = _cho_man(doc)
			ra["da_xu_ly"] = 1
			return doc, None, ra
		frappe.throw(loi)
	return doc, moi, None


@frappe.whitelist(methods=["POST"])
def luu(ma=None, du_lieu=None, ban_luu=None, gui=0):
	"""Lưu nháp hoặc Gửi duyệt. Sửa phiếu đã gửi duyệt hay đã duyệt thì phải Gửi duyệt lại."""
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	gui = bool(int(gui or 0))
	doc, moi, ra = _chuyen(ma, ban_luu, "gui_duyet" if gui else "luu")
	if ra:
		return ra
	tc = tieu_chi_cua(doc)
	loi, gt = chuan_phieu(du_lieu, tc, doc.ngay_bat_dau, gui=gui)
	if loi:
		frappe.throw(loi)
	cu = _p(doc)
	doc.update({k: v for k, v in gt.items() if k != "diem"})
	doc.diem = json.dumps(gt["diem"], ensure_ascii=False)
	if gui:
		tt_cu = doc.trang_thai
		doc.trang_thai = moi
		doc.nguoi_gui_duyet = frappe.session.user
		doc.luc_gui_duyet = _bay_gio()
		doc.ly_do_tra_lai = ""
		doi = doi_khoa(cu, _p(doc))
		_ghi_nk(doc, "Gửi duyệt đánh giá" if tt_cu in (CHO_DG, TRA_LAI) else "Gửi duyệt lại",
			"%s, điểm trung bình %s" % (doc.ket_qua, diem_tb(gt["diem"])) + ((", đổi " + ", ".join(doi)) if tt_cu not in (CHO_DG, TRA_LAI) and doi else ""))
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def duyet(ma=None, ban_luu=None):
	doc, moi, ra = _chuyen(ma, ban_luu, "duyet")
	if ra:
		return ra
	doc.trang_thai = moi
	doc.nguoi_duyet = frappe.session.user
	doc.luc_duyet = _bay_gio()
	_ghi_nk(doc, "Duyệt đánh giá thử việc", doc.ket_qua)
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def tra_lai(ma=None, ly_do=None, ban_luu=None):
	ly_do = str(ly_do or "").strip()
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do trả lại để trưởng bộ phận biết sửa gì.")
	doc, moi, ra = _chuyen(ma, ban_luu, "tra_lai")
	if ra:
		return ra
	doc.trang_thai = moi
	doc.ly_do_tra_lai = ly_do[:500]
	doc.tra_lai_boi = "Kế toán hoặc giám đốc"
	_ghi_nk(doc, "Trả lại đánh giá", ly_do)
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def gui(ma=None, ban_luu=None):
	"""Gửi Phòng Nhân sự: email tới địa chỉ trong Cài đặt nhân sự và việc trong Việc cần làm của
	tài khoản Phòng Nhân sự. Bấm hai lần chỉ ra một email (khoá dòng, lần sau thấy Đã gửi)."""
	doc, moi, ra = _chuyen(ma, ban_luu, "gui")
	if ra:
		return ra
	from vagabond.onboard import _cai_dat
	cd = _cai_dat()
	if not cd["email_phong_nhan_su"]:
		frappe.throw("Chưa có email Phòng Nhân sự. Kế toán hoặc giám đốc điền ở Nhân sự, Cài đặt nhân sự.")
	tieu, than = van_ban(_p(doc))
	cc = []
	if int(cd["dong_gui_ke_toan"] or 0):
		from vagabond.ho_so_tt import EMAIL_KE_TOAN
		cc = [EMAIL_KE_TOAN]
	q = None
	if not frappe.flags.vagabond_kiem_that:
		q = frappe.sendmail(recipients=cd["email_phong_nhan_su"], cc=cc, subject=tieu, message=thu_html(tieu, than),
			reference_doctype=DT, reference_name=doc.name, now=False)
		q = getattr(q, "name", None) or frappe.db.get_value("Email Queue", {"reference_doctype": DT,
			"reference_name": doc.name}, "name", order_by="creation desc")
	doc.email_queue = q or ""
	doc.trang_thai = moi
	doc.nguoi_gui = frappe.session.user
	doc.luc_gui = _bay_gio()
	doc.gui_lan = int(doc.gui_lan or 0) + 1
	doc.email_gui = ", ".join(cd["email_phong_nhan_su"])
	doc.noi_dung_gui = json.dumps({"tieu_de": tieu, "than": than}, ensure_ascii=False)
	_ghi_nk(doc, "Gửi Phòng Nhân sự", doc.email_gui)
	_luu(doc)
	return _cho_man(doc)


def ap_cho_nhan_vien(doc, nhan_vien):
	"""Ghi kết quả thử việc vào hồ sơ Nhân viên (Employee). Đạt: ngày chính thức (ô Confirmation
	Date của ERPNext). Không đạt: nghỉ việc từ ngày làm việc cuối, để luật xoá giấy tờ sau số ngày
	giữ áp được. Lỗi dịch thành việc cần làm, giữ nguyên lớp lỗi gốc."""
	if not nhan_vien or not frappe.db.exists("Employee", nhan_vien):
		return False
	e = frappe.get_doc("Employee", nhan_vien)
	if doc.ket_qua == DAT:
		e.final_confirmation_date = doc.ngay_chinh_thuc
	else:
		e.status = "Left"
		e.relieving_date = doc.ngay_lam_cuoi
	e.flags.ignore_permissions = True
	try:
		e.save(ignore_permissions=True)
	except frappe.ValidationError as ex:
		frappe.clear_messages()
		frappe.throw("Chưa ghi được kết quả vào hồ sơ Nhân viên: %s Báo quản trị hệ thống." % frappe.utils.strip_html(str(ex)),
			exc=type(ex))
	return True


def ap_khi_tao_nhan_vien(onboard, nhan_vien):
	"""Gọi từ ho_so_nhan_su._tao_nhan_vien: hồ sơ Nhân viên tạo SAU khi Phòng Nhân sự đã xác
	nhận kết quả thử việc (hồ sơ người mới duyệt muộn) thì ghi kết quả vào ngay."""
	ma = frappe.db.get_value(DT, {"onboard": onboard}, "name")
	if not ma:
		return
	doc = _doc_khoa(ma)
	doc.nhan_vien = nhan_vien
	if doc.trang_thai == HOAN_TAT and ap_cho_nhan_vien(doc, nhan_vien):
		_ghi_nk(doc, "Ghi kết quả vào hồ sơ Nhân viên", nhan_vien)
	_luu(doc)


@frappe.whitelist(methods=["POST"])
def pns_xong(ma=None, ban_luu=None):
	"""Phòng Nhân sự xác nhận đã ký hợp đồng (Đạt) hoặc đã kết thúc thử việc (Không đạt)."""
	doc, moi, ra = _chuyen(ma, ban_luu, "pns_xong")
	if ra:
		return ra
	thay = not _co_tk_pns()
	doc.trang_thai = moi
	doc.nguoi_pns = frappe.session.user
	doc.luc_pns = _bay_gio()
	doc.pns_ghi_nhan_thay = 1 if thay else 0
	viec = "đã ký hợp đồng" if doc.ket_qua == DAT else "đã kết thúc thử việc"
	_ghi_nk(doc, ("Ghi nhận Phòng Nhân sự " if thay else "Phòng Nhân sự xác nhận ") + viec)
	nv = doc.nhan_vien or frappe.db.get_value("Vagabond Ho So Nhan Su", {"onboard": doc.onboard}, "nhan_vien")
	if nv:
		doc.nhan_vien = nv
		if ap_cho_nhan_vien(doc, nv):
			_ghi_nk(doc, "Ghi kết quả vào hồ sơ Nhân viên", nv)
	else:
		_ghi_nk(doc, "Chưa có hồ sơ Nhân viên", "Ghi kết quả khi hồ sơ nhân sự của người này được duyệt")
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def pns_tra_lai(ma=None, ly_do=None, ban_luu=None):
	ly_do = str(ly_do or "").strip()
	if len(ly_do) < 3:
		frappe.throw("Ghi lý do trả lại để trưởng bộ phận biết sửa gì.")
	doc, moi, ra = _chuyen(ma, ban_luu, "pns_tra_lai")
	if ra:
		return ra
	thay = not _co_tk_pns()
	doc.trang_thai = moi
	doc.ly_do_tra_lai = ly_do[:500]
	doc.tra_lai_boi = "Phòng Nhân sự"
	_ghi_nk(doc, "Ghi nhận Phòng Nhân sự trả lại" if thay else "Phòng Nhân sự trả lại", ly_do)
	_luu(doc)
	return _cho_man(doc)


def ket_qua_cua(onboard):
	"""Cho màn Hồ sơ nhân sự của tôi: kết quả thử việc đã gửi Phòng Nhân sự (Điều 27, người lao
	động được báo kết quả). Không trả điểm, nhận xét, lương."""
	if not onboard:
		return None
	r = frappe.db.get_value(DT, {"onboard": onboard}, ["trang_thai", "ket_qua", "ngay_chinh_thuc", "ngay_lam_cuoi", "het_thu_viec"], as_dict=True)
	if not r or r.trang_thai not in (DA_GUI, HOAN_TAT):
		return None
	if r.ket_qua == DAT:
		return {"ket_qua": DAT, "cau": "Bạn đạt thử việc. Hợp đồng chính thức từ %s, Phòng Nhân sự liên hệ để ký." % _dmy(r.ngay_chinh_thuc)}
	return {"ket_qua": KHONG_DAT, "cau": "Kết quả thử việc chưa đạt. Ngày làm việc cuối %s. Phòng Nhân sự liên hệ để làm thủ tục." % _dmy(r.ngay_lam_cuoi)}


# ------------------------------------------------------------- Việc cần làm

def viec(nguoi, vai, chi_ma=None):
	"""Dòng Việc cần làm loại thu_viec, đúng bước của người xem. Đọc đủ, không giới hạn số dòng.
	chi_ma: ca bench truyền đúng phiếu của ca để không đọc phiếu thật."""
	from vagabond import viec_tu_dong as vtd
	vai = set(vai or ())
	hn = _hom_nay()
	co_tk = _co_tk_pns()
	loc0 = {"name": ["in", list(chi_ma) or [""]]} if chi_ma is not None else {}
	F = ["name", "ho_ten", "ten_bo_phan", "het_thu_viec", "trang_thai", "ket_qua", "nguoi_danh_gia", "ly_do_tra_lai", "modified"]
	ra, da = [], set()

	def them(r, nhom, phu, tt):
		if (r.name, nhom) in da:
			return
		da.add((r.name, nhom))
		d = vtd.dong_viec("thu_viec", r.name, nhom, phu, str(r.het_thu_viec or "")[:10], False)
		d["tt"] = tt
		ra.append(d)

	def phu(r, them_chu=""):
		return " · ".join(x for x in (r.ho_ten or "", r.ten_bo_phan or "", them_chu) if x)

	co_td = _co_tuyen_dung()
	for r in frappe.get_all(DT, filters=dict(loc0, trang_thai=["in", [CHO_DG, TRA_LAI]]), fields=F,
			order_by="het_thu_viec asc", limit_page_length=0):
		cua_toi = r.nguoi_danh_gia == nguoi or (not r.nguoi_danh_gia and co_td)
		if not cua_toi:
			continue
		if r.trang_thai == TRA_LAI:
			them(r, "Đánh giá thử việc bị trả lại", phu(r, str(r.ly_do_tra_lai or "")[:100]), "tra_lai")
		else:
			tt, cau = han_danh_gia(r.het_thu_viec, hn)
			them(r, "Đánh giá thử việc", phu(r, cau), tt)
	if la_nguoi_duyet(vai):
		for r in frappe.get_all(DT, filters=dict(loc0, trang_thai=CHO_DUYET), fields=F, order_by="modified asc", limit_page_length=0):
			them(r, "Đánh giá thử việc chờ duyệt", phu(r, r.ket_qua or ""), "cho_duyet")
		for r in frappe.get_all(DT, filters=dict(loc0, trang_thai=DA_DUYET), fields=F, order_by="modified asc", limit_page_length=0):
			them(r, "Thử việc đã duyệt, chờ gửi Phòng Nhân sự", phu(r, r.ket_qua or ""), "cho_gui")
		if not co_tk:
			for r in frappe.get_all(DT, filters=dict(loc0, trang_thai=DA_GUI), fields=F, order_by="modified asc", limit_page_length=0):
				them(r, "Chờ ghi nhận Phòng Nhân sự " + ("ký hợp đồng" if r.ket_qua == DAT else "kết thúc thử việc"), phu(r), "cho_pns")
		# Quá ngày hết thử việc mà người đánh giá chưa gửi: Kế toán, giám đốc thấy để nhắc.
		for r in frappe.get_all(DT, filters=dict(loc0, trang_thai=CHO_DG), fields=F, order_by="het_thu_viec asc", limit_page_length=0):
			if r.nguoi_danh_gia == nguoi:
				continue
			tt, cau = han_danh_gia(r.het_thu_viec, hn)
			if tt == "qua_han":
				them(r, "Thử việc quá hạn chưa đánh giá", phu(r, cau), "qua_han")
	if la_pns(vai) and co_tk:
		for r in frappe.get_all(DT, filters=dict(loc0, trang_thai=DA_GUI), fields=F, order_by="modified asc", limit_page_length=0):
			them(r, ("Ký hợp đồng chính thức" if r.ket_qua == DAT else "Kết thúc thử việc"), phu(r), "cho_pns")
	# v703: người còn thử việc (hoặc chưa rõ) chuyển từ iPOS: người phụ trách là Phòng Nhân sự
	# (chưa có tài khoản Phòng Nhân sự thì Kế toán, giám đốc). Không có ngày hết thử việc nên
	# không tính hạn; mỗi người một dòng tới khi ghi nhận ở ô Nhân viên.
	if (la_pns(vai) and co_tk) or (not co_tk and la_nguoi_duyet(vai)):
		ra.extend(viec_tv_ipos(chi_hs=None if chi_ma is None else []))
	return ra


def ds_tv_ipos(chi_hs=None):
	"""Người chuyển từ iPOS còn Đang thử việc hoặc Chưa rõ, hồ sơ Nhân viên đang làm. Một nguồn cho
	dòng việc nhắc và màn Ghi chính thức hàng loạt. Đọc hết, không giới hạn số dòng."""
	from vagabond import ho_so_nhan_su as hs_m
	loc = {"tv_ipos": ["in", list(TV_IPOS_THEO_DOI)], "nhan_vien": ["is", "set"]}
	if chi_hs is not None:
		loc["name"] = ["in", list(chi_hs) or [""]]
	ds = frappe.get_all(hs_m.DT, filters=loc, fields=["name", "ho_ten", "ten_bo_phan", "tv_ipos", "ngay_bat_dau", "het_thu_viec", "nhan_vien"],
		order_by="ngay_bat_dau asc", limit_page_length=0)
	nv = [h.nhan_vien for h in ds]
	# Codex #800: Employee đã có ngày chính thức (Kế toán nhập tay trên Employee) thì trang_thai_nv đã coi
	# là Chính thức: không nhắc, không ghi đè ngày đã xác nhận.
	dang = {e.name for e in frappe.get_all("Employee", filters={"name": ["in", nv], "status": "Active"},
		fields=["name", "final_confirmation_date"], limit_page_length=0) if not e.final_confirmation_date} if nv else set()
	ra = []
	for h in ds:
		if h.nhan_vien in dang:
			h["ho_so"] = h.name
			ra.append(h)
	return ra


def viec_tv_ipos(chi_hs=None):
	from vagabond import viec_tu_dong as vtd
	ds = ds_tv_ipos(chi_hs)
	# v914 (anh Việt 19/12/2026): người chưa tới ngày chính thức thì chưa có việc, không hiện dòng
	# chờ duyệt. Cùng luật ngày với màn Ghi chính thức hàng loạt (ke_hoach_ct), nên hai nơi không lệch.
	kh = ke_hoach_ct([{"ho_so": h.name, "tv_ipos": h.tv_ipos, "ngay_bat_dau": h.get("ngay_bat_dau"),
		"het_thu_viec": h.get("het_thu_viec")} for h in ds], _hom_nay())
	chua_toi = {d["ho_so"] for d in kh["dong"] if d["kq"] == CT_CHUA_TOI}
	ra = []
	for h in ds:
		if h.name in chua_toi:
			continue
		d = vtd.dong_viec("thu_viec", h.name, "Ghi chính thức người thử việc từ iPOS",
			" · ".join(x for x in (h.ho_ten, h.ten_bo_phan, "iPOS ghi " + ("đang thử việc" if h.tv_ipos == "Đang thử việc" else "chưa có dữ liệu thử việc")) if x),
			str(h.ngay_bat_dau or "")[:10], False)
		d["tt"] = "cho_pns"
		# v828: mở màn Ghi chính thức hàng loạt (máy tính ngày, xem trước rồi bấm một lần).
		d["mo"] = "ghi_ct"
		ra.append(d)
	return ra


def kiem_ghi_nhan_tv(tv_ipos, ket_qua, ngay, ngay_vao, hom_nay):
	"""THUẦN: ghi nhận kết thúc thử việc của người chuyển từ iPOS. Trả lỗi hoặc ""."""
	if tv_ipos not in TV_IPOS_THEO_DOI:
		return "Người này không ở trạng thái thử việc theo dõi trên iPOS."
	if ket_qua not in ("chinh_thuc", "nghi"):
		return "Chọn Chính thức hoặc Đã nghỉ việc."
	d = _ngay(ngay)
	if not d:
		return "Chọn ngày theo iPOS."
	if _ngay(ngay_vao) and d < _ngay(ngay_vao):
		return "Ngày phải sau ngày vào làm."
	if d > _ngay(hom_nay):
		return "Không ghi nhận ngày chưa tới."
	return ""


def co_viec(nguoi, vai):
	"""Cổng Việc cần làm: người không mang vai bán hàng vẫn vào khi có phiếu thử việc của mình."""
	if la_nguoi_duyet(vai) or la_pns(vai):
		return True
	return bool(frappe.db.exists(DT, {"nguoi_danh_gia": nguoi, "trang_thai": ["in", [CHO_DG, TRA_LAI]]}))


# ------------------------------------------------------------- ô Nhân viên

def _kiem_nv(vai):
	from vagabond import cham_cong as cc
	if not (la_nguoi_duyet(vai) or la_pns(vai) or cc.la_quan_ly_nv(vai)):
		frappe.throw("Danh sách nhân viên chỉ mở cho Kế toán, giám đốc, Phòng Nhân sự và người được gán ở Quyền nhân sự.",
			frappe.PermissionError)


@frappe.whitelist(methods=["POST"])
def ghi_nhan_tv(ho_so=None, ket_qua=None, ngay=None):
	"""v703: Phòng Nhân sự (hoặc Kế toán, giám đốc) ghi nhận người chuyển từ iPOS đã hết thử việc
	theo iPOS: Chính thức (ghi ngày chính thức lên hồ sơ Nhân viên) hoặc Đã nghỉ việc (hồ sơ Nhân
	viên Left). Không gửi email, không tạo phiếu đánh giá. Khoá dòng hồ sơ rồi mới đọc."""
	vai = _vai()
	if not (la_nguoi_duyet(vai) or _pns_thao_tac(vai)):
		frappe.throw("Chỉ Kế toán và giám đốc ghi nhận được (Phòng Nhân sự khi bật duyệt trên app).", frappe.PermissionError)
	from vagabond import ho_so_nhan_su as hs_m
	if not ho_so or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % hs_m.DT, (ho_so,)):
		frappe.throw("Không thấy hồ sơ.")
	h = frappe.db.get_value(hs_m.DT, ho_so, ["tv_ipos", "nhan_vien", "ngay_bat_dau"], as_dict=True)
	loi = kiem_ghi_nhan_tv(h.tv_ipos, ket_qua, ngay, h.ngay_bat_dau, _hom_nay())
	if loi:
		frappe.throw(loi)
	e = frappe.get_doc("Employee", h.nhan_vien)
	if ket_qua == "chinh_thuc":
		e.final_confirmation_date = _ngay(ngay)
	else:
		e.status = "Left"
		e.relieving_date = _ngay(ngay)
	e.flags.ignore_permissions = True
	e.save(ignore_permissions=True)
	frappe.db.set_value(hs_m.DT, ho_so, {"tv_ipos": "Chính thức" if ket_qua == "chinh_thuc" else "Đã nghỉ", "tv_ipos_xong": _ngay(ngay)},
		update_modified=False)
	return {"ok": 1}


def _kiem_ghi_ct():
	vai = _vai()
	if not (la_nguoi_duyet(vai) or _pns_thao_tac(vai)):
		frappe.throw("Chỉ Kế toán và giám đốc ghi chính thức hàng loạt được.", frappe.PermissionError)


KHOA_CT = "vgb_ghi_ct_tv_ipos"


@frappe.whitelist()
def chay_thu_ct():
	"""v828: xem trước Ghi chính thức hàng loạt. Không ghi gì."""
	_kiem_ghi_ct()
	kq = ke_hoach_ct(ds_tv_ipos(), _hom_nay())
	kq.update(ten_kq=TEN_CT, ten_cach=TEN_CACH, so_ngay=SO_NGAY_TV_IPOS)
	return kq


@frappe.whitelist(methods=["POST"])
def ghi_ct():
	"""v828: ghi Chính thức cho mọi dòng Sẽ ghi chính thức. Tính lại SAU khoá; mỗi hồ sơ khoá dòng
	rồi đọc lại (người vừa được ghi nhận tay, vừa nghỉ thì bỏ qua). Bấm hai lần không ghi hai lần."""
	_kiem_ghi_ct()
	return lam_ghi_ct()


def lam_ghi_ct(chi_hs=None):
	from vagabond import ho_so_nhan_su as hs_m
	if not frappe.db.sql("select get_lock(%s, 20)", (KHOA_CT,))[0][0]:
		frappe.throw("Đang có lượt ghi chính thức khác chạy. Đợi một phút rồi bấm lại.")
	try:
		kh = ke_hoach_ct(ds_tv_ipos(chi_hs), _hom_nay())
		so = 0
		for d in kh["dong"]:
			if d["kq"] != CT_SE_GHI:
				continue
			doc = hs_m._doc_khoa(d["ho_so"])
			if doc.tv_ipos not in TV_IPOS_THEO_DOI or not doc.nhan_vien:
				continue
			e = frappe.db.get_value("Employee", doc.nhan_vien, ["status", "final_confirmation_date"], as_dict=True, for_update=True)
			if not e or e.status != "Active" or e.final_confirmation_date:
				continue
			# Codex #800: tính lại ngày từ hồ sơ ĐÃ KHOÁ (lượt Nhập ngày chính thức từ iPOS có thể vừa đổi
			# ngày hết thử việc), không dùng ngày của kế hoạch đọc trước khoá.
			m = ke_hoach_ct([{"ho_so": doc.name, "tv_ipos": doc.tv_ipos, "ngay_bat_dau": doc.ngay_bat_dau,
				"het_thu_viec": doc.het_thu_viec}], kh["hom_nay"])["dong"][0]
			if m["kq"] != CT_SE_GHI:
				d.update(kq=m["kq"], ly_do=m["ly_do"], ngay=m["ngay"], cach=m["cach"])
				continue
			d.update(ngay=m["ngay"], cach=m["cach"], het=m["het"], vao=m["vao"])
			frappe.db.set_value("Employee", doc.nhan_vien, "final_confirmation_date", d["ngay"])
			doc.tv_ipos = "Chính thức"
			doc.tv_ipos_xong = d["ngay"]
			hs_m._ghi_nk(doc, "Ghi chính thức hàng loạt", "Chính thức từ %s (%s)" % (d["ngay"], TEN_CACH.get(d["cach"], "")))
			hs_m._luu(doc)
			d["da_ghi"] = 1
			so += 1
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA_CT,))
	kh["da_ghi"] = so
	return kh


@frappe.whitelist()
def nhan_vien():
	"""Ô Nhân viên: mọi người có hồ sơ nhân sự hoặc hồ sơ Nhân viên. Không có lương, giấy tờ,
	số tài khoản. Đọc đủ, không giới hạn số dòng."""
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond import cham_cong as cc
	vai = _vai()
	kiem_doc_o("NSNV", lambda: _kiem_nv(vai))
	from vagabond.quyen_vao import doc_chinh_sach_hieu_luc
	cs = doc_chinh_sach_hieu_luc("NSNV")
	if cs is None or ("luoc_do" in cs and "NSNV" not in cs["pham_vi"]):
		return _doc_nhan_vien(vai)
	if not (la_nguoi_duyet(vai) or la_pns(vai) or cc.la_quan_ly_nv(vai)):
		return _nhan_vien_chi_doc()
	return _doc_nhan_vien(vai)


def _doc_nhan_vien(vai):
	kq = danh_sach_nv(vai)
	# v706: người được gán ở Quyền nhân sự theo vài bộ phận chỉ thấy người của các bộ phận đó.
	from vagabond import cham_cong as cc
	pv = True if (la_nguoi_duyet(vai) or la_pns(vai)) else cc.pham_vi_nv(vai)
	return loc_nv_theo_pham_vi(kq, pv)


def loc_nv_theo_pham_vi(kq, pv):
	"""THUẦN: pv True là toàn tiệm, tập mã bộ phận là chỉ các bộ phận đó."""
	if pv is True:
		return kq
	kq = dict(kq)
	kq["dong"] = [d for d in kq.get("dong") or [] if d.get("bo_phan") in (pv or set())]
	return kq


def danh_sach_nv(vai, chi_hs=None, chi_nv=None):
	"""Phần đọc của ô Nhân viên (đã kiểm quyền ở chỗ gọi). chi_hs, chi_nv: ca bench truyền đúng
	hồ sơ nhân sự và hồ sơ Nhân viên của ca để không đọc bản ghi thật. v997: chuc_danh là chức danh trong
	bộ phận (Employee.designation, chuc_danh_ns); chuc_vu là cấp quản lý trên hồ sơ nhân sự."""
	from vagabond import ho_so_nhan_su as hs_m
	hn = _hom_nay()
	loc_hs = {"name": ["in", list(chi_hs) or [""]]} if chi_hs is not None else {}
	hs = frappe.get_all(hs_m.DT, filters=loc_hs, fields=["name", "ho_ten", "bo_phan", "ten_bo_phan", "ngay_bat_dau", "het_thu_viec",
		"trang_thai", "nhan_vien", "onboard", "nguon", "nguoi_dung", "chi_nhanh", "tv_ipos", "chuc_vu", "loai_nv"], limit_page_length=0)
	loc_dg = {"onboard": ["in", [r.onboard for r in hs if r.onboard] or [""]]} if chi_hs is not None else {}
	dg = {r.onboard: r for r in frappe.get_all(DT, filters=loc_dg, fields=["name", "onboard", "trang_thai", "ket_qua"], limit_page_length=0)}
	loc_nv = {"name": ["in", list(chi_nv) or [""]]} if chi_nv is not None else {}
	# v793: bench ERPNext v16 không có cột employment_type trên Employee (thuộc HRMS): chỉ đọc cột có thật.
	mt = frappe.get_meta("Employee")
	them = [o for o in ("image", "designation", "employment_type") if mt.has_field(o)]
	emp = {r.name: r for r in frappe.get_all("Employee", filters=loc_nv, fields=["name", "employee_name", "department", "date_of_joining",
		"status", "relieving_date", "final_confirmation_date"] + them, limit_page_length=0)}
	# v793: ảnh đại diện (tài khoản app trước, hồ sơ Nhân viên sau).
	nd = [r.nguoi_dung for r in hs if r.nguoi_dung]
	anh_tk = {u.name: u.user_image for u in frappe.get_all("User", filters={"name": ["in", nd or [""]]},
		fields=["name", "user_image"], limit_page_length=0) if u.user_image}
	bp_ten = {}
	ra = []
	xem_hs = hs_m.xem_duoc(vai, False)
	da_emp = set()
	for r in hs:
		e = emp.get(r.nhan_vien) if r.nhan_vien else None
		if e:
			da_emp.add(e.name)
		d = dg.get(r.onboard)
		nhom, chu, mau, phu = trang_thai_nv(e.status if e else "", r.het_thu_viec, e.final_confirmation_date if e else None,
			d.trang_thai if d else "", d.ket_qua if d else "", hn, r.tv_ipos)
		ra.append({"k": r.name, "ho_ten": r.ho_ten, "bo_phan": r.bo_phan or "", "ten_bo_phan": r.ten_bo_phan or "",
			"ngay_vao": str(r.ngay_bat_dau or "")[:10], "het_thu_viec": str(r.het_thu_viec or "")[:10],
			"nhom": nhom, "chu": chu, "mau": mau, "phu": phu,
			"ho_so": r.name, "ho_so_nhan": list(hs_m.nhan_ho_so(r.trang_thai)), "ho_so_duyet": 1 if r.trang_thai == hs_m.DA_DUYET else 0,
			"xem_ho_so": 1 if xem_hs else 0, "onboard": r.onboard or "", "danh_gia": d.name if d else "",
			"dg_tt": d.trang_thai if d else "",
			"nhan_vien": e.name if e else "", "nguon": r.nguon or "", "chi_nhanh": r.chi_nhanh or "",
			"chua_tk": 0 if r.nguoi_dung else 1, "chuc_vu": r.chuc_vu or "", "loai_nv": r.loai_nv or "",
			"anh": anh_tk.get(r.nguoi_dung) or (e.image if e else "") or "",
			"chuc_danh": (e.get("designation") if e else "") or "",
			"tv_ipos": r.tv_ipos if (r.tv_ipos in TV_IPOS_THEO_DOI and nhom == "thu_viec") else ""})
	for e in emp.values():
		if e.name in da_emp:
			continue
		if e.department and e.department not in bp_ten:
			from vagabond.onboard import _ten_bp
			bp_ten[e.department] = _ten_bp(e.department)
		nhom, chu, mau, phu = trang_thai_nv(e.status, None, e.final_confirmation_date, "", "", hn)
		ra.append({"k": e.name, "ho_ten": e.employee_name, "bo_phan": e.department or "", "ten_bo_phan": bp_ten.get(e.department, ""),
			"ngay_vao": str(e.date_of_joining or "")[:10], "het_thu_viec": "", "nhom": nhom, "chu": chu, "mau": mau, "phu": phu,
			"ho_so": "", "ho_so_nhan": [], "ho_so_duyet": 0, "xem_ho_so": 0, "onboard": "", "danh_gia": "", "dg_tt": "",
			"nhan_vien": e.name, "nguon": "", "chi_nhanh": "", "chua_tk": 0, "tv_ipos": "",
			"chuc_vu": "", "chuc_danh": e.get("designation") or "", "loai_nv": e.employment_type or "", "anh": e.image or ""})
	ra.sort(key=lambda x: (x["ngay_vao"] or ""), reverse=True)
	return {"dong": ra, "hom_nay": str(hn), "quyen_danh_gia": 1 if la_nguoi_duyet(vai) else 0,
		"chuyen_ho_so": 1 if hs_m.thao_tac_duoc(vai) else 0, "ghi_nhan_tv": 1 if (la_nguoi_duyet(vai) or _pns_thao_tac(vai)) else 0}


def _nhan_vien_chi_doc():
	from vagabond.ncc import _cong_ty_doc
	from vagabond import ho_so_nhan_su as hs
	ct = _cong_ty_doc()
	ds = hs._tom_tat_cong_ty(ct)
	truong = ["name", "employee_name", "department", "status", "date_of_joining"]
	if frappe.get_meta("Employee").has_field("designation"):
		truong.append("designation")
	nv = frappe.get_all("Employee", filters={"company": ct}, fields=truong, limit_page_length=0)
	da = {r.get("nhan_vien") for r in ds}
	dong = [{"k": r["name"], "ho_ten": r.get("ho_ten"), "bo_phan": r.get("bo_phan"), "ten_bo_phan": r.get("ten_bo_phan"),
		"ngay_vao": r.get("ngay_bat_dau"), "chu": r.get("trang_thai"), "chuc_danh": r.get("chuc_danh"), "nhom": "dang"} for r in ds]
	dong += [{"k": r["name"], "ho_ten": r.get("employee_name"), "bo_phan": r.get("department"), "ten_bo_phan": r.get("department"),
		"ngay_vao": str(r.get("date_of_joining") or ""), "chu": "Đang làm" if r.get("status") == "Active" else "Đã nghỉ",
		"chuc_danh": r.get("designation"), "nhom": "dang" if r.get("status") == "Active" else "nghi"} for r in nv if r["name"] not in da]
	return {"chi_doc": 1, "dong": dong, "hom_nay": str(_hom_nay()), "quyen_danh_gia": 0, "chuyen_ho_so": 0, "ghi_nhan_tv": 0}


@frappe.whitelist()
def xem_nsnv(ma=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSNV", lambda: None)
	return xem(ma)
