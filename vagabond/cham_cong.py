"""Chấm công, lịch làm việc, xếp lịch, bảng chấm công (nhân sự đợt 2, v703).

Anh Việt chốt 30/11/2026: tự dựng gọn trong app, không cài Frappe HR. Giữ cách iPOS HRM của
tiệm đang chạy (tài liệu docs/nhan-su mục 4): hai ca nối tiếp tự vào ca sau, chấm khi chưa có
lịch thành Ca phát sinh chờ duyệt, giờ quản lý sửa dùng để tính công. Bật thêm chụp ảnh khuôn
mặt và chỉ chấm trên thiết bị đã đăng ký. Wifi công ty kiểm bằng địa chỉ mạng của điểm làm,
định vị là lớp thứ hai.

Mô hình:
- Cài đặt chấm công (điểm làm, ca, loại nghỉ, người phụ trách bộ phận, các công tắc) là một
  khối JSON trên Cài đặt nhân sự, có số phiên bản để hai người lưu cùng lúc không đè nhau.
- Mỗi ca của một người trong một ngày là một dòng "Vagabond Lich Ca": vừa là lịch xếp, vừa giữ
  giờ chấm vào, ra và giờ quản lý sửa. Ca phát sinh cũng là một dòng (cờ phat_sinh).
- Mỗi lần bấm là một dòng "Vagabond Luot Cham" (ảnh, vị trí, địa chỉ mạng, thiết bị) để xem lại.
- Thiết bị chấm công: "Vagabond Thiet Bi Cham". Kỳ công khoá: "Vagabond Ky Cong".

Phần THUẦN ở trên (không chạm Frappe), phần chạm hệ ở dưới.
"""

import datetime
import hashlib
import json
import math
import re

PHIEN_BAN_DONG_Y = "CC-1 (28/11/2026)"
O_DONG_Y = ("anh", "vi_tri", "thiet_bi")
TEN_DONG_Y = {"anh": "chụp ảnh khuôn mặt", "vi_tri": "ghi vị trí và địa chỉ mạng", "thiet_bi": "đăng ký thiết bị"}

KIEM = ("wifi_dinh_vi", "wifi", "dinh_vi")
TEN_KIEM = {"wifi_dinh_vi": "Wifi công ty + Định vị", "wifi": "Chỉ Wifi công ty", "dinh_vi": "Chỉ định vị"}

# Sáu loại yêu cầu (tên giữ như iPOS) và hai loại duyệt thiết bị, khuôn mặt.
LOAI_YC = ("nghi", "di_muon", "ve_som", "doi_ca", "lam_thay", "bo_sung")
TEN_YC = {"nghi": "Xin nghỉ", "di_muon": "Xin đi muộn", "ve_som": "Xin về sớm", "doi_ca": "Đổi ca",
	"lam_thay": "Nhờ làm thay", "bo_sung": "Bổ sung công", "phat_sinh": "Ca phát sinh",
	"thiet_bi": "Thiết bị mới", "khuon_mat": "Ảnh khuôn mặt", "xac_nhan": "Xác nhận lượt chấm", "tang_ca": "Tăng ca"}
# v957, v1022: ở lại làm thêm vẫn chấm ra được đúng ca đó (khi bật Tăng ca): ít nhất 4 giờ, dài nhất 10 giờ và không
# quá 4 giờ sáng, để lượt bấm sáng hôm sau của người quên Ra ca không bị ghi vào ca hôm trước.
TC_IT_PHUT, TC_CA_PHUT, TC_GIO_SANG = 240, 600, 4

MAC_DINH = {
	"kiem": "wifi_dinh_vi",
	"cham_diem_khac": 1,
	"ngoai_vi_tri_cho_duyet": 0,
	"chup_anh": 1,
	"chi_thiet_bi": 1,
	"giu_anh_thang": 6,
	"vao_som_phut": 60,
	"ra_muon_phut": 60,
	# Tính công theo giờ ca thay vì giờ chấm: 8 công tắc (toàn thời gian, bán thời gian).
	"theo_ca": {"muon_trong_tt": 0, "som_trong_tt": 0, "muon_qua_tt": 0, "som_qua_tt": 0,
		"muon_trong_bt": 0, "som_trong_bt": 0, "muon_qua_bt": 0, "som_qua_bt": 0},
	"dung_gio_sua": 1,
	"noi_tiep": 1,
	# v823 (anh Việt 15/12/2026): Ca phát sinh tự chấm, KHÔNG chờ duyệt nữa (đa phần là quản lý vào giờ
	# bất thường). Bỏ công tắc "Tự duyệt ca phát sinh"; giá trị cũ còn lưu trong Cài đặt bị bỏ qua.
	# v869 (anh Việt chốt 16/12/2026): Ca phát sinh tính theo GIỜ THÁNG, không chuẩn theo ngày. Ô này là
	# số giờ một công; chuẩn tháng = (số ngày của tháng - NGHI_THANG_PS) công nhân số giờ này. Về sớm
	# hôm nay làm bù ngày khác; thiếu cả tháng thì trừ công theo tỉ lệ, dư không cộng. Không tính đi
	# muộn, về sớm. (Tên ô giữ từ v823 để Cài đặt đã lưu vẫn đọc được.)
	"gio_chuan_phat_sinh": 8,
	# Yêu cầu: cho gửi, tối đa mỗi tháng (None là không giới hạn, 0 là không cho gửi), gửi
	# trước giờ ca ít nhất (giờ), số cấp duyệt. Đổi ca, Nhờ làm thay 2 cấp như iPOS.
	"yeu_cau": {
		"nghi": {"bat": 1, "toi_da": None, "truoc_gio": 0, "cap": 1},
		"di_muon": {"bat": 1, "toi_da": 3, "truoc_gio": 0, "cap": 1},
		"ve_som": {"bat": 1, "toi_da": 3, "truoc_gio": 0, "cap": 1},
		"doi_ca": {"bat": 1, "toi_da": None, "truoc_gio": 0, "cap": 2},
		"lam_thay": {"bat": 1, "toi_da": None, "truoc_gio": 0, "cap": 2},
		"bo_sung": {"bat": 1, "toi_da": None, "truoc_gio": 0, "cap": 1},
	},
	"sua_sau_tuan_ngay": 1,
	"sua_sau_khoa_ngay": 0,
	# v794 (anh Việt chốt 11/12/2026): máy tự khoá kỳ công tháng trước vào ngày này (0 là tắt, Kế
	# toán khoá tay), rồi tự gửi tệp tính lương cho Phòng Nhân sự từ tháng gui_luong_tu (tháng 12
	# năm 2026 chạy thử song song iPOS nên chưa gửi; chấm công chính thức trên app từ 01/2027).
	"ngay_khoa_ky": 2,
	"gui_luong_tu": "2027-01",
	# v706 (anh Việt 01/12/2026): nhân viên tự đăng ký ca, người phụ trách nhận vào lịch ở Xếp lịch.
	# dang_ky_truoc_ngay: đăng ký trước ngày làm ít nhất bao nhiêu ngày (0 là đăng ký cả hôm nay).
	"dang_ky_ca": 1,
	"dang_ky_truoc_ngay": 1,
	# v712 (anh Việt 03/12/2026): nhắc quên chấm công qua nhóm Zalo. Mặc định TẮT; nhac_sau_phut là
	# số phút chờ sau giờ vào ca (hoặc sau giờ ra ca) rồi mới nhắc.
	"nhac_quen_cham": 0,
	"nhac_sau_phut": 15,
	# v712 (anh Việt chốt 03/12/2026 chiều): hết phép năm thì không cho nộp đơn nghỉ; vượt mức tối đa
	# mỗi tháng cũng chặn. Hai công tắc để anh tự chỉnh; tắt thì chỉ cảnh báo, người duyệt quyết.
	"chan_het_phep": 1,
	"chan_vuot_thang": 1,
	# v957: tăng ca (tang_ca.py), mặc định tắt. Ngày lễ từng năm có sẵn ở tang_ca.le_cua_nam;
	# ngay_le: ngày thêm, bo_le: ngày có sẵn mà tiệm bỏ.
	"tang_ca": 0,
	"ngay_le": [],
	"bo_le": [],
	# v706: quyền nhân sự gán cho từng tài khoản: {email: {duyet, xep_lich, bang_cong, nhan_vien: 0/1,
	# bo_phan: [mã bộ phận]}}; bo_phan trống là toàn tiệm.
	"quyen": {},
	"diem": [],
	"ca": [],
	"loai_nghi": [],
	"bo_phan": {},
}
GIOI_HAN = {"giu_anh_thang": (1, 36), "vao_som_phut": (0, 240), "ra_muon_phut": (0, 480),
	"sua_sau_tuan_ngay": (0, 31), "sua_sau_khoa_ngay": (0, 31), "dang_ky_truoc_ngay": (0, 14), "nhac_sau_phut": (5, 120),
	"ngay_khoa_ky": (0, 28), "gio_chuan_phat_sinh": (1, 12)}
RE_THANG = re.compile(r"^(20\d\d)-(0[1-9]|1[0-2])$")
CONG_TAC = ("cham_diem_khac", "ngoai_vi_tri_cho_duyet", "chup_anh", "chi_thiet_bi", "dung_gio_sua", "noi_tiep",
	"dang_ky_ca", "nhac_quen_cham", "chan_het_phep", "chan_vuot_thang", "tang_ca")
# v706: các nút nhân sự gán được cho từng tài khoản (Quyền nhân sự).
CHUC_NS = (("duyet", "Cấp quản lý duyệt đơn"), ("xep_lich", "Xếp lịch"), ("bang_cong", "Bảng chấm công"), ("nhan_vien", "Nhân viên"))
RE_GIO = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")
RE_MA = re.compile(r"^[a-z0-9_-]{1,40}$")

# Trạng thái dòng lịch
DANG_KY = "Đăng ký"   # v706: nhân viên tự đăng ký, chưa phải lịch; người phụ trách nhận thì thành Nháp
NHAP = "Nháp"
DA_GUI = "Đã gửi"
HUY = "Đã huỷ"
CHO_DUYET = "Chờ duyệt"   # ca phát sinh chờ duyệt

# Chip của một ca (chữ, màu): g xanh, y vàng, r đỏ, x xám, b xanh dương
CHIP = {
	"dung_gio": ("Đúng giờ", "g"), "di_muon": ("Đi muộn", "y"), "ve_som": ("Về sớm", "y"),
	"quen_ra": ("Quên chấm ra", "r"), "quen_vao": ("Quên chấm vào", "r"), "chua_cham": ("Chưa chấm", "r"),
	"nghi_phep": ("Nghỉ phép", "x"), "nghi_khong_phep": ("Nghỉ không phép", "r"), "dang_lam": ("Đang làm", "b"),
	"sap_toi": ("Sắp tới", "x"), "phat_sinh": ("Ca phát sinh", "y"), "cho_duyet": ("Chờ duyệt", "y"),
	"huy": ("Đã huỷ", "x"),
}


# ------------------------------------------------------------- thuần: giờ, ngày

def phut(hhmm):
	m = RE_GIO.match(str(hhmm or "").strip())
	return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def hhmm(p):
	p = int(p) % 1440
	return "%02d:%02d" % (p // 60, p % 60)


def ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def luc(v):
	"""Chuỗi hoặc datetime thành datetime (không múi giờ, giờ địa phương của site)."""
	if isinstance(v, datetime.datetime):
		return v.replace(tzinfo=None, microsecond=0)
	s = str(v or "").strip()
	if not s:
		return None
	try:
		return datetime.datetime.fromisoformat(s[:19].replace("T", " "))
	except ValueError:
		return None


def khung_ca(ngay_ca, gio_vao, gio_ra):
	"""THUẦN: (bắt đầu, kết thúc) của ca. Giờ ra nhỏ hơn hoặc bằng giờ vào là ca qua đêm."""
	d = ngay(ngay_ca)
	a, b = phut(gio_vao), phut(gio_ra)
	if not d or a is None or b is None:
		return None, None
	bd = datetime.datetime.combine(d, datetime.time(0, 0)) + datetime.timedelta(minutes=a)
	kt = datetime.datetime.combine(d, datetime.time(0, 0)) + datetime.timedelta(minutes=b)
	if kt <= bd:
		kt += datetime.timedelta(days=1)
	return bd, kt


def khoang_cach(lat1, lng1, lat2, lng2):
	"""THUẦN: khoảng cách hai điểm (mét), công thức haversine."""
	try:
		p1, p2 = math.radians(float(lat1)), math.radians(float(lat2))
		dp, dl = p2 - p1, math.radians(float(lng2) - float(lng1))
	except (TypeError, ValueError):
		return None
	a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
	return 2 * 6371000 * math.asin(math.sqrt(a))


def dau_thang(d):
	d = ngay(d)
	return d.replace(day=1) if d else None


def cuoi_thang(d):
	d = ngay(d)
	if not d:
		return None
	sau = (d.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
	return sau - datetime.timedelta(days=1)


def dau_tuan(d):
	d = ngay(d)
	return d - datetime.timedelta(days=d.weekday()) if d else None


# ------------------------------------------------------------- thuần: cài đặt

def _so(v, mac_dinh, gh=None, cho_none=False):
	if v is None or v == "":
		return None if cho_none else mac_dinh
	try:
		n = int(str(v).strip())
	except (TypeError, ValueError):
		return mac_dinh
	if gh and not (gh[0] <= n <= gh[1]):
		return mac_dinh
	return n


def co_so_rieng(cd, bo_phan):
	"""THUẦN: bộ phận có khai số người mỗi ca riêng không. Có thì 0 là chủ ý không cần ai, không phải chưa khai."""
	return ((cd.get("bo_phan") or {}).get(bo_phan) or {}).get("can_ca") is not None


def so_nguoi_ca(cd, bo_phan, c):
	"""THUẦN, nguồn duy nhất: (số người cần, số người tối đa) của một ca cho MỘT bộ phận. Số khai ở ca là số chung;
	bộ phận khai số riêng thì dùng số riêng, và chỉ ở các ca bộ phận đã chọn (chưa chọn ca nào là mọi ca)."""
	chung = int((c or {}).get("so_nguoi") or 0)
	v = (cd.get("bo_phan") or {}).get(bo_phan) or {}
	if not co_so_rieng(cd, bo_phan):
		return chung, chung
	if v.get("ca_can") and c["ma"] not in v["ca_can"]:
		return 0, 0
	can = int(v["can_ca"])
	return can, max(can, can if v.get("toi_da_ca") is None else int(v["toi_da_ca"]))


def _so_rieng(v, cu, ma_ca):
	"""THUẦN: (lỗi, {can_ca, toi_da_ca, ca_can}) số người mỗi ca riêng của một bộ phận. Màn cũ không gửi thì giữ số đang lưu."""
	so = {}
	for k in ("can_ca", "toi_da_ca"):
		x = v.get(k, cu.get(k))
		so[k] = _so(x, -1, (0, 50), cho_none=True)
		if so[k] == -1:
			return "Số người mỗi ca từ 0 tới 50.", None
	if so["can_ca"] is None and so["toi_da_ca"] is not None:
		return "Ghi số người cần mỗi ca trước khi ghi số tối đa.", None
	if so["toi_da_ca"] is not None and so["toi_da_ca"] < so["can_ca"]:
		return "Số người tối đa mỗi ca không được ít hơn số người cần.", None
	ds = v.get("ca_can", cu.get("ca_can"))
	ds = list(dict.fromkeys(str(x) for x in ds if x)) if isinstance(ds, list) else []
	# Ca đã xoá khỏi danh sách mà bộ phận từng chọn thì giữ: bỏ đi sẽ thành "chưa chọn ca nào", tức mọi ca.
	if any(x not in ma_ca and x not in (cu.get("ca_can") or []) for x in ds):
		return "Ca đã chọn không còn trong danh sách. Mở lại màn rồi chọn lại.", None
	return "", dict(so, ca_can=ds)


def chuan_ngay_le(ds):
	"""THUẦN: danh sách ngày lễ đã khai, bỏ ngày hỏng và ngày trùng, xếp theo ngày."""
	return sorted({str(ngay(x)) for x in (ds if isinstance(ds, list) else []) if ngay(x)})[:60]


def lay_cai_dat(tho):
	"""THUẦN: khối JSON cài đặt chấm công (đã lưu) gộp với mặc định. Ô 0 là 0 (is None)."""
	tho = tho if isinstance(tho, dict) else {}
	cd = json.loads(json.dumps(MAC_DINH))
	for k in GIOI_HAN:
		if tho.get(k) is not None:
			cd[k] = _so(tho.get(k), MAC_DINH[k], GIOI_HAN[k])
	for k in CONG_TAC:
		if tho.get(k) is not None:
			cd[k] = 1 if int(bool(tho.get(k))) else 0
	if tho.get("kiem") in KIEM:
		cd["kiem"] = tho["kiem"]
	for k in ("ngay_le", "bo_le"):
		cd[k] = chuan_ngay_le(tho.get(k))
	if RE_THANG.match(str(tho.get("gui_luong_tu") or "")):
		cd["gui_luong_tu"] = str(tho["gui_luong_tu"])
	if isinstance(tho.get("theo_ca"), dict):
		for k in cd["theo_ca"]:
			if tho["theo_ca"].get(k) is not None:
				cd["theo_ca"][k] = 1 if tho["theo_ca"][k] else 0
	if isinstance(tho.get("yeu_cau"), dict):
		for loai, mac in cd["yeu_cau"].items():
			v = tho["yeu_cau"].get(loai)
			if not isinstance(v, dict):
				continue
			if v.get("bat") is not None:
				mac["bat"] = 1 if v["bat"] else 0
			if "toi_da" in v:
				mac["toi_da"] = _so(v["toi_da"], None, (0, 31), cho_none=True)
			if v.get("truoc_gio") is not None:
				mac["truoc_gio"] = _so(v["truoc_gio"], 0, (0, 168))
			if v.get("cap") in (1, 2, "1", "2"):
				mac["cap"] = int(v["cap"])
	for k in ("diem", "ca", "loai_nghi"):
		if isinstance(tho.get(k), list):
			cd[k] = [x for x in tho[k] if isinstance(x, dict) and x.get("ma")]
	if isinstance(tho.get("bo_phan"), dict):
		cd["bo_phan"] = {k: v for k, v in tho["bo_phan"].items() if isinstance(v, dict)}
	if isinstance(tho.get("quyen"), dict):
		cd["quyen"] = chuan_quyen(tho["quyen"])[1] or {}
	return cd


def chuan_quyen(q):
	"""THUẦN: khối Quyền nhân sự. Trả (lỗi, khối đã chuẩn). Tài khoản không còn nút nào thì bỏ."""
	if not isinstance(q, dict):
		return "Quyền nhân sự không đúng.", None
	ra = {}
	for u, v in q.items():
		u = str(u or "").strip()
		if not u or len(u) > 140 or " " in u or u in ("Administrator", "Guest") or not isinstance(v, dict):
			return "Tài khoản trong Quyền nhân sự không đúng.", None
		x = {k: 1 if v.get(k) else 0 for k, _t in CHUC_NS}
		bp = v.get("bo_phan") or []
		if not isinstance(bp, list) or len(bp) > 50 or not all(isinstance(b, str) and 0 < len(b) <= 140 for b in bp):
			return "Phạm vi bộ phận của %s không đúng." % u, None
		x["bo_phan"] = sorted(set(bp))
		if any(x[k] for k, _t in CHUC_NS):
			ra[u] = x
	return "", ra


def pham_vi_quyen(quyen, nguoi, chuc=None):
	"""THUẦN: phạm vi một tài khoản được gán cho một nút (chuc None: bất kỳ nút Duyệt, Xếp lịch,
	Bảng chấm công). Trả None (không có), True (toàn tiệm) hoặc tập mã bộ phận."""
	v = (quyen or {}).get(nguoi) or {}
	chuc_ds = [chuc] if chuc else ["duyet", "xep_lich", "bang_cong"]
	if not any(v.get(c) for c in chuc_ds):
		return None
	return set(v.get("bo_phan") or []) or True


MOC_CAN = (10, 15, 19)
GIO_TUAN = 48   # v953: giờ làm bình thường tối đa một tuần khi bộ phận chưa khai số khác


def chuan_diem(d):
	"""THUẦN: một điểm làm. Trả (lỗi, điểm). ip: danh sách địa chỉ mạng (không hiện ra màn)."""
	ten = " ".join(str(d.get("ten") or "").split())[:60]
	if not ten:
		return "Điểm làm cần có tên.", None
	ma = str(d.get("ma") or "").strip().lower()
	if not RE_MA.match(ma):
		return "Mã điểm làm không hợp lệ.", None
	ip = [str(x).strip() for x in (d.get("ip") or []) if re.match(r"^[0-9a-fA-F:.]{3,45}$", str(x).strip())][:10]
	vi, kinh = d.get("vi_do"), d.get("kinh_do")
	try:
		vi = float(vi) if vi not in (None, "") else None
		kinh = float(kinh) if kinh not in (None, "") else None
	except (TypeError, ValueError):
		return "Vị trí điểm làm không đúng.", None
	if vi is not None and not (-90 <= vi <= 90 and -180 <= kinh <= 180):
		return "Vị trí điểm làm không đúng.", None
	bk = _so(d.get("ban_kinh"), 100, (20, 2000))
	return "", {"ma": ma, "ten": ten, "dia_chi": str(d.get("dia_chi") or "")[:200], "ip": ip, "vi_do": vi, "kinh_do": kinh,
		"ten_wifi": " ".join(str(d.get("ten_wifi") or "").split())[:60], "ban_kinh": bk, "hoat_dong": 1 if d.get("hoat_dong", 1) else 0, "phu_trach": str(d.get("phu_trach") or "")[:140],
		# v950: số người cần đang làm lúc 10h, 15h, 19h; để trống là chỉ đếm, không báo đỏ.
		**{"can_%d" % g: _so(d.get("can_%d" % g), None, (0, 200), cho_none=True) for g in MOC_CAN}}


def chuan_ca(c):
	"""THUẦN: một ca làm việc. Trả (lỗi, ca)."""
	ten = " ".join(str(c.get("ten") or "").split())[:40]
	if not ten:
		return "Ca cần có tên.", None
	ma = str(c.get("ma") or "").strip().lower()
	if not RE_MA.match(ma):
		return "Mã ca không hợp lệ.", None
	if phut(c.get("vao")) is None or phut(c.get("ra")) is None:
		return "Giờ ca %s phải dạng 06:00." % ten, None
	if phut(c.get("vao")) == phut(c.get("ra")):
		return "Giờ vào và giờ ra của ca %s trùng nhau." % ten, None
	try:
		hs = float(c.get("he_so")) if c.get("he_so") not in (None, "") else 1.0
	except (TypeError, ValueError):
		return "Hệ số công của ca %s phải là số." % ten, None
	if not (0 < hs <= 3):
		return "Hệ số công của ca %s phải trong khoảng 0 tới 3." % ten, None
	return "", {"ma": ma, "ten": ten, "vao": hhmm(phut(c["vao"])), "ra": hhmm(phut(c["ra"])),
		"nghi_giua": _so(c.get("nghi_giua"), 0, (0, 240)), "cho_muon": _so(c.get("cho_muon"), 0, (0, 120)),
		"cho_som": _so(c.get("cho_som"), 0, (0, 120)), "can_ra": 1 if c.get("can_ra", 1) else 0,
		"he_so": round(hs, 2), "so_nguoi": _so(c.get("so_nguoi"), 1, (0, 50)),
		"diem": [str(x) for x in (c.get("diem") or [])][:20], "bo_phan": [str(x) for x in (c.get("bo_phan") or [])][:20],
		"hoat_dong": 1 if c.get("hoat_dong", 1) else 0}


def chuan_loai_nghi(n):
	ten = " ".join(str(n.get("ten") or "").split())[:60]
	if not ten:
		return "Loại nghỉ cần có tên.", None
	ma = str(n.get("ma") or "").strip().lower()
	if not RE_MA.match(ma):
		return "Mã loại nghỉ không hợp lệ.", None
	return "", {"ma": ma, "ten": ten, "co_luong": 1 if n.get("co_luong") else 0,
		"ngay_nam": _so(n.get("ngay_nam"), None, (0, 366), cho_none=True),
		"toi_da_thang": _so(n.get("toi_da_thang"), None, (0, 31), cho_none=True),
		"ap_dung": n.get("ap_dung") if n.get("ap_dung") in ("tat_ca", "toan_tg", "ban_tg") else "tat_ca",
		"cach_cong": "thang" if n.get("cach_cong") == "thang" and n.get("ngay_nam") not in (None, "") else "nam",
		"hoat_dong": 1 if n.get("hoat_dong", 1) else 0}


def kiem_cai_dat(du, cu):
	"""THUẦN: kiểm khối cài đặt gửi lên. Trả (lỗi, khối đã chuẩn để lưu)."""
	if not isinstance(du, dict):
		return "Dữ liệu cài đặt không đúng.", None
	ra = dict(cu if isinstance(cu, dict) else {})
	for k in GIOI_HAN:
		if k in du:
			v = du[k]
			if v in (None, ""):
				ra[k] = None
				continue
			try:
				n = int(str(v).strip())
			except ValueError:
				return "Ô %s phải là số nguyên." % k, None
			if not (GIOI_HAN[k][0] <= n <= GIOI_HAN[k][1]):
				return "Ô %s phải trong khoảng %d tới %d." % (k, GIOI_HAN[k][0], GIOI_HAN[k][1]), None
			ra[k] = n
	for k in CONG_TAC:
		if k in du:
			ra[k] = 1 if du[k] else 0
	if "kiem" in du:
		if du["kiem"] not in KIEM:
			return "Cách kiểm không hợp lệ.", None
		ra["kiem"] = du["kiem"]
	if "gui_luong_tu" in du:
		if not RE_THANG.match(str(du["gui_luong_tu"] or "")):
			return "Tháng bắt đầu tự gửi tệp tính lương phải dạng 2027-01.", None
		ra["gui_luong_tu"] = str(du["gui_luong_tu"])
	for k in ("ngay_le", "bo_le"):
		if k in du:
			ra[k] = chuan_ngay_le(du[k])
	if "theo_ca" in du and isinstance(du["theo_ca"], dict):
		ra["theo_ca"] = {k: 1 if du["theo_ca"].get(k) else 0 for k in MAC_DINH["theo_ca"]}
	if "yeu_cau" in du and isinstance(du["yeu_cau"], dict):
		yc = {}
		for loai in LOAI_YC:
			v = du["yeu_cau"].get(loai)
			if not isinstance(v, dict):
				continue
			td = v.get("toi_da")
			if td not in (None, ""):
				try:
					td = int(td)
				except (TypeError, ValueError):
					return "Tối đa mỗi tháng của %s phải là số." % TEN_YC[loai], None
				if not 0 <= td <= 31:
					return "Tối đa mỗi tháng của %s phải từ 0 tới 31." % TEN_YC[loai], None
			else:
				td = None
			yc[loai] = {"bat": 1 if v.get("bat", 1) else 0, "toi_da": td, "truoc_gio": _so(v.get("truoc_gio"), 0, (0, 168)),
				"cap": 2 if str(v.get("cap")) == "2" else 1}
		ra["yeu_cau"] = yc
	for k, ham in (("diem", chuan_diem), ("ca", chuan_ca), ("loai_nghi", chuan_loai_nghi)):
		if k in du:
			if not isinstance(du[k], list):
				return "Danh sách %s không đúng." % k, None
			ds, ma = [], set()
			for x in du[k]:
				loi, gt = ham(x if isinstance(x, dict) else {})
				if loi:
					return loi, None
				if gt["ma"] in ma:
					return "Trùng mã %s." % gt["ma"], None
				ma.add(gt["ma"])
				if k == "diem":
					cu_ip = {d.get("ma"): d.get("ip") for d in (cu or {}).get("diem", []) if isinstance(d, dict)}
					# Màn không gửi địa chỉ mạng: giữ địa chỉ cũ. v706: màn gửi đủ danh sách (hiện và bỏ được).
					if "ip" not in x:
						gt["ip"] = cu_ip.get(gt["ma"]) or []
				ds.append(gt)
			ra[k] = ds
	if "bo_phan" in du and isinstance(du["bo_phan"], dict):
		bp = {}
		ma_ca = {str(c.get("ma")) for c in (ra.get("ca") if "ca" in ra else (cu or {}).get("ca")) or [] if isinstance(c, dict)}
		for ma, v in du["bo_phan"].items():
			if not isinstance(v, dict):
				continue
			ds = [str(u) for u in (v.get("phu_trach") or []) if u][:10]
			toi_da = _so(v.get("toi_da"), 1, (1, 10))
			if len(ds) > toi_da:
				return "Bộ phận %s có %d người phụ trách, quá mức tối đa %d." % (ma, len(ds), toi_da), None
			# v953: màn cũ không gửi hai ô này thì giữ giá trị đang lưu, không tự tắt.
			cu_bp = ((cu or {}).get("bo_phan") or {}).get(str(ma)) or {}
			bp[str(ma)] = {"phu_trach": ds, "toi_da": toi_da, "tu_lo": 1 if int(v.get("tu_lo", cu_bp.get("tu_lo")) or 0) else 0, "mod_mo": 1 if int(v.get("mod_mo", cu_bp.get("mod_mo")) or 0) else 0,
				"gio_tuan": _so(v.get("gio_tuan", cu_bp.get("gio_tuan")), GIO_TUAN, (1, 48)),
				"cham_4g": 1 if int(v.get("cham_4g", cu_bp.get("cham_4g")) or 0) else 0,
				"khong_tang_ca": 1 if int(v.get("khong_tang_ca", cu_bp.get("khong_tang_ca")) or 0) else 0}
			loi, rieng = _so_rieng(v, cu_bp, ma_ca)
			if loi:
				return loi, None
			bp[str(ma)].update(rieng)
		ra["bo_phan"] = bp
	if "quyen" in du:
		loi, q = chuan_quyen(du["quyen"])
		if loi:
			return loi, None
		ra["quyen"] = q
	return "", ra


def tinh_trang_cai_dat(cd):
	"""THUẦN: nhãn từng nhóm cho màn tổng quan (đã khai, thiếu)."""
	diem = [d for d in cd["diem"] if d.get("hoat_dong")]
	return {
		"diem": ("Đã khai %d điểm" % len(diem), "g") if diem and all(d.get("ip") or d.get("vi_do") is not None for d in diem)
			else (("Thiếu mạng, vị trí", "r") if diem else ("Chưa khai", "x")),
		"ca": ("Đã khai %d ca" % len([c for c in cd["ca"] if c.get("hoat_dong")]), "g") if cd["ca"] else ("Chưa khai", "x"),
		"loai_nghi": ("Đã khai %d loại" % len(cd["loai_nghi"]), "g") if cd["loai_nghi"] else ("Chưa khai", "x"),
		"bo_phan": ("Đã chọn %d bộ phận" % len([1 for v in cd["bo_phan"].values() if v.get("phu_trach")]), "g")
			if any(v.get("phu_trach") for v in cd["bo_phan"].values()) else ("Chưa chọn", "r"),
	}


# ------------------------------------------------------------- thuần: mẫu lịch (v712)

MAU_TOI_DA = 12       # số mẫu của một điểm làm và bộ phận
MAU_TEN_DAI = 40


def lam_mau(ten, dong_tuan, tuan_bd):
	"""THUẦN: dựng một mẫu lịch từ các dòng lịch của một tuần. Mẫu chỉ nhớ thứ trong tuần, ca và
	người; không nhớ ngày, giờ chấm hay trạng thái. Trả (lỗi, mẫu)."""
	ten = " ".join(str(ten or "").split())
	if not ten:
		return "Đặt tên cho mẫu, ví dụ Tuần thường.", None
	if len(ten) > MAU_TEN_DAI:
		return "Tên mẫu dài tối đa %d ký tự." % MAU_TEN_DAI, None
	bd = ngay(tuan_bd)
	bo = set()
	for r in dong_tuan or []:
		d = ngay(r.get("ngay"))
		if not d or not r.get("ca") or not r.get("nhan_vien") or r.get("phat_sinh"):
			continue
		if r.get("trang_thai") not in (NHAP, DA_GUI):
			continue
		thu = (d - bd).days
		if 0 <= thu <= 6:
			bo.add((thu, str(r["ca"]), str(r["nhan_vien"])))
	if not bo:
		return "Tuần này chưa có ca nào để lưu thành mẫu.", None
	return "", {"ten": ten, "dong": [list(x) for x in sorted(bo)]}


def them_mau(ds, mau, diem, bo_phan):
	"""THUẦN: thêm mẫu vào danh sách. Trùng tên trong cùng điểm làm và bộ phận thì thay mẫu cũ.
	Trả (lỗi, danh sách mới, 1 nếu thay mẫu cũ)."""
	ds = [m for m in (ds or []) if isinstance(m, dict) and m.get("ma")]
	cung = [m for m in ds if m.get("diem") == diem and m.get("bo_phan") == bo_phan]
	cu = next((m for m in cung if str(m.get("ten") or "").lower() == mau["ten"].lower()), None)
	if not cu and len(cung) >= MAU_TOI_DA:
		return "Đã có %d mẫu cho bộ phận này. Xoá bớt mẫu cũ, hoặc lưu trùng tên để thay." % MAU_TOI_DA, None, 0
	moi = dict(mau, diem=diem, bo_phan=bo_phan)
	if cu:
		moi["ma"] = cu["ma"]
		return "", [moi if m is cu else m for m in ds], 1
	return "", ds + [moi], 0


def dong_tu_mau(mau, tuan_bd):
	"""THUẦN: các (ngày, ca, nhân viên) của một mẫu khi áp vào tuần bắt đầu từ tuan_bd."""
	bd = ngay(tuan_bd)
	ra = []
	for x in (mau or {}).get("dong") or []:
		try:
			thu, ca, nv = int(x[0]), str(x[1]), str(x[2])
		except (TypeError, ValueError, IndexError):
			continue
		if 0 <= thu <= 6 and ca and nv:
			ra.append((bd + datetime.timedelta(days=thu), ca, nv))
	return ra


def mau_cho_man(ds, diem, bo_phan):
	"""THUẦN: các mẫu của một điểm làm và bộ phận, dạng gọn cho màn Xếp lịch."""
	return [{"ma": m["ma"], "ten": m.get("ten") or "", "so_ca": len(m.get("dong") or []), "ngay_luu": str(m.get("luu_luc") or "")[:10]}
		for m in (ds or []) if isinstance(m, dict) and m.get("ma") and m.get("diem") == diem and m.get("bo_phan") == bo_phan]


# ------------------------------------------------------------- thuần: nhắc quên chấm công (v712)

NHAC_VAO_TRONG_PHUT = 60    # quá giờ nhắc chừng này mà việc nền chưa chạy thì thôi, không nhắc muộn
NHAC_RA_TRONG_PHUT = 90


def _da(r, dau):
	return r.get("vao_luc") or r.get("sua_vao") if dau == "vao" else r.get("ra_luc") or r.get("sua_ra")


def _cung_dong(a, b):
	return a is b or bool(a.get("name") and a.get("name") == b.get("name"))


def viec_cua_nut(dong, cd, bay_gio, nghi=None):
	"""THUẦN: nếu người này bấm nút Chấm công ngay bây giờ thì hệ thống ghi việc gì vào dòng nào.
	Trả (đầu, dòng) với đầu là "vao" hoặc "ra", hoặc (None, None).

	MỘT nguồn luật với đường chấm thật: gọi thẳng chon_ca_cham (Codex #649 vòng 3). Nhắc quên chấm
	và phép hỏi lại tin đang chờ đều dựa vào hàm này, nên tin nhắc luôn chỉ đúng việc mà bấm nút sẽ
	làm: hai ca nối tiếp thì lượt ra ghi cho ca sau, ca thứ ba không nối thêm, quá cửa sổ ra thì
	không còn gì để nhắc. dong: các dòng lịch của MỘT người như _cham đọc (hôm qua tới hôm nay, Đã
	gửi và Chờ duyệt). Ca đã được duyệt nghỉ thì bỏ ra trước khi xét (người đó không làm ca ấy)."""
	nghi = nghi or {}
	ds = [r for r in dong or [] if not nghi.get(r.get("name"))]
	viec, r, r2 = chon_ca_cham(ds, bay_gio, cd)
	if viec == "vao":
		return "vao", r
	if viec == "ra":
		return "ra", (r2 or r)
	return None, None


def nhac_theo_nut(dong, cd, bay_gio, nghi=None):
	"""THUẦN: người này cần nhắc gì lúc này: [] hoặc [(dòng, đầu)] (mỗi lượt nhiều nhất một việc,
	đúng việc nút Chấm công đang chờ). Chỉ nhắc sau số phút chờ kể từ giờ vào ca (hoặc giờ hết ca)
	và trong khoảng nhắc; mỗi đầu một lần (nhac_vao, nhac_ra). Không nhắc: công tắc tắt, ca chưa
	gửi, ca phát sinh, quản lý đã sửa giờ đầu đó, ca không cần chấm ra."""
	if not cd.get("nhac_quen_cham"):
		return []
	bg = luc(bay_gio)
	dau, r = viec_cua_nut(dong, cd, bg, nghi)
	if not dau or r.get("trang_thai") != DA_GUI or r.get("phat_sinh") or _da(r, dau):
		return []
	if int(r.get("nhac_vao" if dau == "vao" else "nhac_ra") or 0) or (dau == "ra" and not int(r.get("can_ra") or 0)):
		return []
	a, b = khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	moc = (a if dau == "vao" else b) + datetime.timedelta(minutes=int(cd.get("nhac_sau_phut") or 0))
	trong = datetime.timedelta(minutes=NHAC_VAO_TRONG_PHUT if dau == "vao" else NHAC_RA_TRONG_PHUT)
	return [(r, dau)] if moc <= bg < moc + trong else []


NHAC_RIENG_LAN, NHAC_RIENG_CACH, NHAC_RIENG_TRONG = 3, 60, 30


def lan_nhac_rieng(dong, cd, bay_gio, nghi=None):
	"""THUẦN v1057: người này cần thông báo Ra ca trên điện thoại lúc này không. Trả (dòng, lần thứ mấy) hoặc (None, 0).
	Lần đầu đúng lúc hết ca, còn chưa Ra ca thì mỗi giờ một lần, nhiều nhất 3 lần. Lỡ quá 30 phút thì bỏ lần đó."""
	if not cd.get("nhac_quen_cham"):
		return None, 0
	bg = luc(bay_gio)
	dau, r = viec_cua_nut(dong, cd, bg, nghi)
	if dau != "ra" or r.get("trang_thai") != DA_GUI or r.get("phat_sinh") or _da(r, dau) or not int(r.get("can_ra") or 0):
		return None, 0
	phut = (bg - khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))[1]).total_seconds() / 60
	lan = int(phut // NHAC_RIENG_CACH) + 1
	if phut < 0 or lan > NHAC_RIENG_LAN or phut % NHAC_RIENG_CACH >= NHAC_RIENG_TRONG or int(r.get("nhac_rieng") or 0) >= lan:
		return None, 0
	return r, lan


def soan_nhac_rieng(r, lan, cd):
	"""THUẦN: tiêu đề và câu của thông báo Ra ca. Tắt Tăng ca thì không có lần nhắc sau nên không hứa."""
	sau = "1 giờ nữa nhắc lại." if lan < NHAC_RIENG_LAN and co_tang_ca(cd, r.get("bo_phan")) else "lúc về bấm Ra ca một lần."
	return "Hết ca rồi, bạn về chưa?", "%s hết lúc %s. Về thì bấm Ra ca. Còn làm thì cứ làm tiếp, %s" % (r.get("ten_ca") or "Ca", r.get("gio_ra"), sau)


def can_nhac(r, cd, bay_gio, nghi=None, dong=None):
	"""THUẦN: dòng r cần nhắc đầu nào lúc này ("vao", "ra"). dong: mọi dòng lịch của người đó (mặc
	định chỉ có r); nghi: tên loại nghỉ nếu ca r đã được duyệt nghỉ."""
	return [dau for x, dau in nhac_theo_nut(dong or [r], cd, bay_gio, {r.get("name"): nghi} if nghi and r.get("name") else None)
		if _cung_dong(x, r) and not nghi]


def con_can_nhac(dau, r, dong, cd, bay_gio, nghi=None):
	"""THUẦN: tin nhắc đã soạn (đang chờ qua giờ im của nhóm Zalo) còn đáng gửi cho ca r không:
	còn khi bấm nút Chấm công lúc này vẫn làm đúng việc đó cho đúng ca đó. Đã chấm, quản lý đã sửa
	giờ, ca rời lịch, hoặc quá cửa sổ chấm thì thôi, không nhắc chuyện đã cũ."""
	d, x = viec_cua_nut(dong, cd, bay_gio, nghi)
	return bool(d == dau and _cung_dong(x, r) and x.get("trang_thai") == DA_GUI and not _da(x, dau))


def soan_nhac(dau, ds, minh=False):
	"""THUẦN: tin nhắc của một đầu (vào, ra) cho một ca. ds: [{ho_ten, ten_bo_phan}]. Trả (tiêu đề, dòng).
	minh (v1183): tin gửi cho chính người quên chấm."""
	ten_ca = ds[0].get("ten_ca") or "ca"
	gio = ds[0].get("gio_vao") if dau == "vao" else ds[0].get("gio_ra")
	td = "%s chưa chấm %s %s (%s %s)" % ("Bạn" if minh else "%d người" % len(ds), "vào" if dau == "vao" else "ra", ten_ca, "vào ca" if dau == "vao" else "hết ca", gio)
	dong = ["%s · %s" % (x.get("ho_ten") or "", x.get("ten_bo_phan") or "") for x in ds[:20]] if not minh else []
	if len(ds) > 20:
		dong.append("và %d người nữa" % (len(ds) - 20))
	if dau == "ra":
		dong.append("Còn làm thêm thì cứ làm, lúc về bấm Ra ca một lần.")
	dong.append("Mở app, mục Nhân sự, ô Chấm công để chấm. Quên thì màn Chấm công sẽ hỏi giờ, chạm một dòng là xong.")
	return td, dong


# ------------------------------------------------------------- thuần: điều kiện chấm

CAU_MANG_LECH = "Mạng đang dùng chưa có trong danh sách Wifi của điểm làm. Máy xét định vị khi bấm."
# v978 (anh Việt chốt 23/12/2026): chỉ dùng Wifi tiệm; 4G thì chờ quản lý duyệt dù định vị đang ở tiệm.
CAU_CHAN_WIFI = "Chưa kết nối Wifi công ty. Kết nối rồi bấm lại."
CAU_NOI_WIFI = "Chưa vào Wifi công ty. Nối Wifi rồi hãy bấm: bấm lúc này thì lượt chấm chờ quản lý duyệt."
CHU_4G = "4G có định vị"
CHU_RA_NGOAI = "Ra ca ngoài tiệm"     # v1345: bộ phận chấm bằng 4G Ra ca mà điện thoại không có định vị
CAU_4G_VT = "Chưa lấy được định vị. Bật định vị cho app rồi bấm lại, Vào ca không có định vị thì lượt chấm chờ quản lý duyệt."
CAU_4G_XA = "Vào ca bằng 4G thì phải đang ở điểm làm. Ở xa thì lượt chấm chờ quản lý duyệt."
CAU_TB_MOI = "Thiết bị mới. Bấm chấm công để gửi quản lý duyệt thiết bị, giờ bấm vẫn được ghi."
CAU_TB_CHO = "Thiết bị mới đang chờ quản lý duyệt. Cứ bấm chấm công, giờ bấm vẫn được ghi."
LY_DO_TB = "điện thoại mới chờ duyệt"     # lượt bấm trên máy chờ duyệt: ghi giờ, duyệt máy xong thì tự tính

def cach_chu(m):
	"""THUẦN: khoảng cách cho người đọc: 180 m, 2,3 km."""
	return "%d m" % round(m) if m < 995 else ("%.1f km" % (m / 1000.0)).replace(".", ",")


def ly_do_ngoai(kiem, co_vi_tri, gan):
	"""THUẦN (v978, anh Việt 23/12/2026): lý do lượt chấm phải chờ xác nhận khi mạng, vị trí không khớp.
	Trước đây mọi trường hợp đều ghi "chấm ngoài vị trí": điện thoại không lấy được định vị trông y
	như người đứng xa, quản lý không biết đường duyệt. gan: (mét, điểm gần nhất) hoặc None."""
	ld = []
	if kiem in ("wifi_dinh_vi", "wifi"):
		ld.append("không đúng Wifi công ty")
	if kiem in ("wifi_dinh_vi", "dinh_vi"):
		if not co_vi_tri:
			ld.append("điện thoại không lấy được định vị")
		elif gan:
			ld.append("đứng cách %s khoảng %s" % (gan[1].get("ten") or "điểm làm", cach_chu(gan[0])))
		else:
			ld.append("điểm làm chưa khai vị trí")
	return ", ".join(ld)


def dong_y_tat(dy, cd):
	"""THUẦN (v978, v1101): mục đồng ý đang tắt mà cài đặt đang dùng cần tới: chưa bật lại thì không Vào ca, Ra ca được. Mục tắt mà cài đặt không cần tới thì không kể. Chưa trả lời lời đồng ý thì rỗng (màn hỏi)."""
	if not dy:
		return []
	can = {"anh": cd.get("chup_anh"), "vi_tri": cd.get("kiem") in ("wifi_dinh_vi", "wifi", "dinh_vi"), "thiet_bi": cd.get("chi_thiet_bi")}
	return [k for k in O_DONG_Y if can[k] and not dy.get(k)]


def cau_thieu_dong_y(tat):
	"""THUẦN (v1101, anh Việt 27/12/2026: không đồng ý thì không được vào ca, không được ra ca, thôi cho chấm
	rồi chờ quản lý duyệt)."""
	return "Bạn chưa đồng ý %s nên chưa chấm công được. Ở màn Chấm công bấm Xem lại lựa chọn, bật đủ rồi chấm lại." % ", ".join(
		TEN_DONG_Y[k] for k in tat) if tat else ""


def nhac_dong_y(dy, cd):
	"""THUẦN (v1101): hộp nhắc mỗi lần vào app cần gì về chấm công. Đang tắt mục ghi vị trí thì chưa hỏi quyền
	vị trí của máy, nhưng mục đó phải nằm trong dong_y_tat để hộp nhắc đồng ý trước."""
	return {"hoi_vi_tri": 1 if dy is None or dy.get("vi_tri") else 0, "dong_y_tat": dong_y_tat(dy, cd)}


def them_dong_y(dy, muc, luc_bam):
	"""THUẦN (v1101): bật thêm đúng các mục người đó vừa bấm đồng ý, mục khác giữ nguyên."""
	d = dict(dy)
	d.update({k: 1 for k in O_DONG_Y if k in muc})
	d["luc"] = luc_bam
	return d


def diem_quanh(diem_ds, vi_do, kinh_do):
	"""THUẦN: điểm làm gần nhất mà vị trí này nằm trong bán kính, hoặc None."""
	ds = [(khoang_cach(vi_do, kinh_do, x["vi_do"], x["kinh_do"]), x) for x in diem_ds if x.get("vi_do") is not None and x.get("kinh_do") is not None]
	ds = [(m, x) for m, x in ds if m is not None and m <= x["ban_kinh"]]
	return min(ds, key=lambda y: y[0])[1] if ds else None


def duoc_4g(cd, bo_phan):
	"""THUẦN v1022 (anh Việt 24/12/2026): bộ phận này chấm công bằng 4G được không (Cài đặt, Bộ phận). Mặc định không."""
	return bool(int(((cd.get("bo_phan") or {}).get(bo_phan) or {}).get("cham_4g") or 0))


def kieu_4g(cd, bo_phan, viec):
	"""THUẦN: tham số di_dong của kiem_dieu_kien cho một người và việc của lượt bấm."""
	return "" if not duoc_4g(cd, bo_phan) else "vao" if viec in ("vao", "phat_sinh") else "ra" if viec == "ra" else "khac"


def co_tang_ca(cd, bo_phan):
	"""THUẦN v1345 (anh Việt 01/01/2027, Giao hàng: "cứ tính 8 tiếng thôi, tăng ca làm gì"): người của bộ phận này có được hỏi và gửi
	tăng ca không. Nguồn duy nhất cho màn, câu hỏi, thông báo, cửa gửi. Không dùng cho ra_muon_nhat: người ra trễ vẫn phải
	đóng được ca chính."""
	return bool(cd.get("tang_ca")) and not int(((cd.get("bo_phan") or {}).get(bo_phan) or {}).get("khong_tang_ca") or 0)


def kiem_dieu_kien(cd, diem_ds, ip, vi_do, kinh_do, tb_tt, dong_y, di_dong=""):
	"""THUẦN: ba điều kiện trước khi bấm. diem_ds: các điểm làm đang được chấm (điểm của ca, hoặc
	mọi điểm khi Chấm ở điểm khác bật). tb_tt: dung / moi / cho / tu_choi / khong_dung.
	Trả {"dk": [{k, ok, chu, cach}], "diem": mã điểm khớp, "cho_duyet": 1 khi lượt chấm vẫn ghi
	nhưng phải quản lý xác nhận, "chan": câu chặn hoặc ""}.
	di_dong (v1022, QT-33): "vao", "ra" hoặc "khac" (vào lại) khi bộ phận được chấm bằng 4G (nhân viên giao hàng). Vào ca thì
	định vị phải ở điểm làm. v1345 (anh Việt 01/01/2027: "nhân viên giao hàng thì ra ca là ra ca thôi chứ duyệt làm gì"): Ra ca, nghỉ
	ở đâu, mạng nào cũng ghi ngay, kể cả không có định vị, dù cài đặt xét Wifi hay định vị. Vào lại thì cần gửi được định vị."""
	co_vt = vi_do is not None and kinh_do is not None
	tu_do = di_dong == "ra" or (di_dong == "khac" and co_vt)
	dk = []
	diem_khop, ly_do_duyet = "", []
	gan = None
	dung_wifi = cd["kiem"] in ("wifi_dinh_vi", "wifi")
	dung_dv = cd["kiem"] in ("wifi_dinh_vi", "dinh_vi")
	khong_dong_y_vt = not (dong_y or {}).get("vi_tri")
	if dung_wifi:
		khop = [d for d in diem_ds if ip and ip in (d.get("ip") or [])]
		if khong_dong_y_vt:
			dk.append({"k": "wifi", "ok": 0, "chu": "Wifi công ty", "cach": "Bạn chưa đồng ý ghi địa chỉ mạng: bật lại mới chấm được."})
			ly_do_duyet.append("không đồng ý ghi mạng")
		elif khop:
			diem_khop = khop[0]["ma"]
			dk.append({"k": "wifi", "ok": 1, "chu": "Wifi công ty", "cach": ""})
		elif tu_do or (di_dong and not dung_dv and co_vt and diem_quanh(diem_ds, vi_do, kinh_do)):
			diem_khop = ((diem_quanh(diem_ds, vi_do, kinh_do) if co_vt else None) or {}).get("ma") or ""
			dk.append({"k": "wifi", "ok": 1, "chu": CHU_4G if co_vt else CHU_RA_NGOAI, "cach": ""})
		elif di_dong and not dung_dv:
			dk.append({"k": "wifi", "ok": 0, "chu": CHU_4G, "cach": CAU_4G_XA if co_vt else CAU_4G_VT})
		elif dung_dv:
			# v876: Wifi + Định vị đúng một là đủ. Mạng lệch (nhà mạng đổi địa chỉ, 4G) không chặn ai,
			# nên câu không được bảo "kết nối rồi bấm lại" như thể bị chặn (Test chấm công 16/12/2026).
			dk.append({"k": "wifi", "ok": 0, "chu": "Wifi công ty", "cach": CAU_MANG_LECH})
		else:
			dk.append({"k": "wifi", "ok": 0, "chu": "Wifi công ty", "cach": CAU_NOI_WIFI if cd["ngoai_vi_tri_cho_duyet"] else CAU_CHAN_WIFI})
	if dung_dv:
		if khong_dong_y_vt:
			dk.append({"k": "vi_tri", "ok": 0, "chu": "Đúng vị trí", "cach": "Bạn chưa đồng ý ghi vị trí: bật lại mới chấm được."})
			if "không đồng ý ghi mạng" not in ly_do_duyet:
				ly_do_duyet.append("không đồng ý ghi vị trí")
		elif vi_do is None or kinh_do is None:
			dk.append({"k": "vi_tri", "ok": 0, "chu": "Đúng vị trí", "cach": "Chưa lấy được vị trí. Bật định vị cho trình duyệt rồi bấm lại."})
		else:
			for d in diem_ds:
				if d.get("vi_do") is None:
					continue
				kc = khoang_cach(vi_do, kinh_do, d["vi_do"], d["kinh_do"])
				if kc is not None and (gan is None or kc < gan[0]):
					gan = (kc, d)
			if gan and gan[0] <= gan[1]["ban_kinh"]:
				diem_khop = diem_khop or gan[1]["ma"]
				dk.append({"k": "vi_tri", "ok": 1, "chu": "Đúng vị trí", "cach": ""})
			else:
				cach = ("Đang cách điểm làm khoảng %d m. Lại gần rồi bấm lại." % round(gan[0])) if gan else "Điểm làm chưa khai vị trí. Báo Kế toán."
				dk.append({"k": "vi_tri", "ok": 0, "chu": "Đúng vị trí", "cach": cach})
	if cd["chi_thiet_bi"]:
		if not (dong_y or {}).get("thiet_bi"):
			dk.append({"k": "thiet_bi", "ok": 0, "chu": "Thiết bị đúng", "cach": "Bạn chưa đồng ý đăng ký thiết bị: bật lại mới chấm được."})
			ly_do_duyet.append("không đồng ý đăng ký thiết bị")
		elif tb_tt == "dung":
			dk.append({"k": "thiet_bi", "ok": 1, "chu": "Thiết bị đúng", "cach": ""})
		elif tb_tt == "cho":
			dk.append({"k": "thiet_bi", "ok": 0, "chu": "Thiết bị đúng", "cach": CAU_TB_CHO})
			# v1345 (01/01/2027): trước đây lượt bấm bị bỏ, duyệt máy xong thì mất giờ đến. Nay ghi giờ, chờ xác nhận.
			ly_do_duyet.append(LY_DO_TB)
		elif tb_tt == "tu_choi":
			dk.append({"k": "thiet_bi", "ok": 0, "chu": "Thiết bị đúng", "cach": "Quản lý đã từ chối thiết bị này. Dùng điện thoại đã đăng ký."})
		else:
			dk.append({"k": "thiet_bi", "ok": 0, "chu": "Thiết bị đúng", "cach": CAU_TB_MOI})
	if tu_do and not khong_dong_y_vt:
		for x in dk:
			if x["k"] == "vi_tri" and not x["ok"]:
				x["ok"], x["cach"] = None, ""     # không bắt buộc: chip xám, không X đỏ
	# Chặn hay cho chấm chờ duyệt
	sai_mang_vt = [x for x in dk if x["k"] in ("wifi", "vi_tri") and not x["ok"]]
	if dung_wifi and dung_dv and not khong_dong_y_vt:
		# Wifi công ty + Định vị: một trong hai đúng là đủ (định vị là lớp dự phòng khi mạng đổi).
		mot_dung = any(x["ok"] for x in dk if x["k"] in ("wifi", "vi_tri"))
		sai_mang_vt = [] if mot_dung else sai_mang_vt
	if tu_do and not khong_dong_y_vt:
		sai_mang_vt = []
	chan = ""
	if sai_mang_vt and not khong_dong_y_vt:
		if cd["ngoai_vi_tri_cho_duyet"]:
			ly_do_duyet.append(ly_do_ngoai(cd["kiem"], vi_do is not None and kinh_do is not None, gan))
		else:
			chan = sai_mang_vt[0]["cach"]
	tb = [x for x in dk if x["k"] == "thiet_bi" and not x["ok"]]
	if tb and tb_tt != "cho" and (dong_y or {}).get("thiet_bi") and not chan:
		chan = tb[0]["cach"]
	return {"dk": dk, "diem": diem_khop, "cho_duyet": 1 if ly_do_duyet else 0, "ly_do_duyet": ", ".join(ly_do_duyet), "chan": chan}


def chan_luc_mo_man(chan, tb_tt):
	"""THUẦN. v913 (Codex #883): câu chặn gửi app lúc MỞ màn Chấm công. App thấy "chan" là không gọi máy
	chủ khi bấm. Điện thoại mới (chưa có trong danh sách) mà lý do chặn chỉ là thiết bị thì KHÔNG chặn ở
	app: lượt bấm phải tới máy chủ để ghi thiết bị chờ duyệt, gửi yêu cầu cho quản lý và ghi giờ (v1345). Trước v913 app chặn ngay, yêu cầu duyệt không bao giờ được gửi (Test chấm công 20/12).
	Trả {"chan": câu hoặc "", "gui_tb": 1 khi bấm sẽ gửi duyệt thiết bị}."""
	if tb_tt == "moi" and chan == CAU_TB_MOI:
		return {"chan": "", "gui_tb": 1}
	# v1022: định vị chỉ đo lúc bấm, nên lúc mở màn chưa có định vị không phải lý do chặn người chấm bằng 4G.
	return {"chan": "" if chan == CAU_4G_VT else chan or "", "gui_tb": 0}


def dk_luc_mo_man(dk):
	"""THUẦN: chip điều kiện lúc MỞ màn Chấm công (chưa bấm, chưa đo vị trí). Vị trí chưa lấy thì
	xám, app tự lấy lúc bấm. v876: Wifi + Định vị mà mạng lệch thì cũng xám, không dấu X đỏ, vì định
	vị đúng là chấm được (Test chấm công 16/12/2026: mạng lệch hiện X đỏ làm người ta tưởng bị chặn)."""
	for x in dk:
		if x["k"] == "vi_tri" and not x["ok"] and "Chưa lấy được vị trí" in x["cach"]:
			x["ok"] = None
			x["cach"] = ""
		if x["k"] == "wifi" and x["ok"] == 0 and x["cach"] == CAU_MANG_LECH:
			x["ok"] = None
		if x["k"] == "wifi" and x["ok"] == 0 and x["cach"] == CAU_4G_VT:
			x["ok"], x["cach"] = None, ""
	return dk


# ------------------------------------------------------------- thuần: soát cài đặt điểm làm (v876)

SOAT_NGAY = 7          # đọc lượt chấm bao nhiêu ngày gần đây
SOAT_NGUOI = 2         # tối thiểu số người khác nhau
SOAT_LUOT = 3          # tối thiểu số lượt


def _co_vi_tri(x):
	"""THUẦN: lượt có toạ độ thật không. Cột số trên site lưu 0 khi điện thoại không lấy được vị trí."""
	vd, kd = x.get("vi_do"), x.get("kinh_do")
	try:
		vd, kd = float(vd), float(kd)
	except (TypeError, ValueError):
		return False
	return not (vd == 0 and kd == 0)


def _trung_vi(a):
	a = sorted(a)
	return a[len(a) // 2]


def soat_diem(diem_ds, luot_ds, nguoi=SOAT_NGUOI):
	"""THUẦN (v876, Test chấm công 16/12/2026): đọc lượt chấm gần đây để thấy hai lỗi cài đặt
	điểm làm mà nhân viên không tự thấy:
	- mang_moi: nhà mạng đổi địa chỉ mạng của điểm. Nhiều người đứng trong bán kính điểm mà mạng
	  không có trong danh sách. Bỏ mạng đã thuộc điểm khác và mạng từng gặp ở ngoài mọi điểm
	  (4G, mạng nhà), vì thêm nhầm là cho chấm từ xa.
	  v978: mạng 4G của vài người cùng nhà mạng cũng trông như vậy. Mạng tiệm mà đổi thật thì mạng cũ
	  im hẳn; sau lần đầu gặp mạng mới mà mạng đã khai vẫn được dùng không ít hơn thì không gợi ý.
	- ghim_lech: ghim vị trí đặt sai. Nhiều người vào đúng mạng của điểm mà định vị luôn ngoài
	  bán kính và tụ về một chỗ: gợi ý dời ghim về chỗ tụ.
	luot_ds: [{nhan_vien, ip, vi_do, kinh_do, luc}]. Trả danh sách gợi ý, mỗi gợi ý có ma, ten, loai,
	so_luot, so_nguoi, và ip (mang_moi) hoặc vi_do, kinh_do, cach_m (ghim_lech)."""
	diem = [d for d in (diem_ds or []) if d.get("hoat_dong", 1)]
	mang_cu = {ip for d in diem for ip in (d.get("ip") or [])}
	ghim = [d for d in diem if d.get("vi_do") is not None and d.get("kinh_do") is not None]

	def gan_nhat(x):
		tot = None
		for d in ghim:
			kc = khoang_cach(x["vi_do"], x["kinh_do"], d["vi_do"], d["kinh_do"])
			if kc is not None and kc <= (d.get("ban_kinh") or 100) and (tot is None or kc < tot[0]):
				tot = (kc, d)
		return tot[1] if tot else None

	moi, xa, lech, trong = {}, set(), {}, {}
	for x in luot_ds or []:
		ip = str(x.get("ip") or "")
		co_vt = _co_vi_tri(x)
		d = gan_nhat(x) if co_vt else None
		if ip and ip not in mang_cu and co_vt:
			if d:
				m = moi.setdefault((d["ma"], ip), {"nguoi": set(), "luot": 0, "luc": []})
				m["nguoi"].add(x.get("nhan_vien"))
				m["luot"] += 1
				m["luc"].append(luc(x.get("luc")))
			else:
				xa.add(ip)
		if ip and ip in mang_cu and co_vt:
			cua = [y for y in ghim if ip in (y.get("ip") or [])]
			if len(cua) == 1:
				if d and d["ma"] == cua[0]["ma"]:
					trong[cua[0]["ma"]] = trong.get(cua[0]["ma"], 0) + 1
				elif not d:
					lech.setdefault(cua[0]["ma"], []).append(x)
	ten = {d["ma"]: d.get("ten") or d["ma"] for d in diem}
	mang_cua = {d["ma"]: set(d.get("ip") or []) for d in diem}

	def mang_cu_con_dung(ma, m):
		dau = min((t for t in m["luc"] if t), default=None)
		return dau is not None and sum(1 for x in luot_ds if x.get("ip") in mang_cua[ma] and luc(x.get("luc")) and luc(x["luc"]) > dau) >= m["luot"]

	ra = []
	for (ma, ip), m in sorted(moi.items(), key=lambda z: (-z[1]["luot"], z[0])):
		if ip in xa or len(m["nguoi"]) < nguoi or m["luot"] < SOAT_LUOT or mang_cu_con_dung(ma, m):
			continue
		ra.append({"ma": ma, "ten": ten[ma], "loai": "mang_moi", "ip": ip, "so_luot": m["luot"], "so_nguoi": len(m["nguoi"])})
	for d in ghim:
		ds = lech.get(d["ma"]) or []
		nguoi = {x.get("nhan_vien") for x in ds}
		if len(ds) < SOAT_LUOT or len(nguoi) < SOAT_NGUOI or len(ds) <= trong.get(d["ma"], 0):
			continue
		vd = _trung_vi([float(x["vi_do"]) for x in ds])
		kd = _trung_vi([float(x["kinh_do"]) for x in ds])
		bk = d.get("ban_kinh") or 100
		# Chỉ gợi ý khi các lượt tụ về một chỗ (đa số trong nửa bán kính quanh điểm giữa).
		gan = [x for x in ds if khoang_cach(x["vi_do"], x["kinh_do"], vd, kd) <= bk / 2]
		if len(gan) * 5 < len(ds) * 4:
			continue
		# Chỗ tụ phải do đủ người xác nhận (Codex PR 831): một điện thoại nhiều lượt không đủ để dời
		# ghim. Số lượt, số người báo ra đếm trong cụm, không đếm lượt rơi ngoài cụm.
		nguoi_gan = {x.get("nhan_vien") for x in gan}
		if len(gan) < SOAT_LUOT or len(nguoi_gan) < SOAT_NGUOI:
			continue
		ra.append({"ma": d["ma"], "ten": ten[d["ma"]], "loai": "ghim_lech", "vi_do": round(vd, 6), "kinh_do": round(kd, 6),
			"cach_m": int(round(khoang_cach(vd, kd, d["vi_do"], d["kinh_do"]))), "so_luot": len(gan), "so_nguoi": len(nguoi_gan)})
	return ra


NHANH_GIO = 3          # v1183: soát nhanh đọc mấy giờ gần nhất
NHANH_NGUOI = 3        # và cần bao nhiêu người khác nhau
NHANH_MOI_PHUT = 10    # chỉ soát khi vừa có lượt ở mạng lạ


def soat_nhanh(diem_ds, luot_ds, bay_gio):
	"""THUẦN (v1183): mạng tiệm vừa đổi trong ca, báo trong vài phút thay vì đợi 08:15 hôm sau (29/12/2026 mạng Bếp
	đổi, cả sáng nhân viên chấm phải chờ duyệt). Gắt hơn soat_diem vì xét ít giờ: NHANH_GIO giờ gần nhất, NHANH_NGUOI
	người trong bán kính, và từ lần đầu thấy mạng mới KHÔNG còn lượt nào ở mạng cũ của điểm. luot_ds đọc cả tuần:
	mạng từng gặp ở ngoài mọi điểm (4G, mạng nhà) thì bỏ. Chỉ trả gợi ý mang_moi; người vẫn phải bấm Thêm mạng này."""
	tu = luc(bay_gio) - datetime.timedelta(hours=NHANH_GIO)
	diem = [d for d in (diem_ds or []) if d.get("hoat_dong", 1)]
	ra = []
	for g in soat_diem(diem_ds, [x for x in luot_ds or [] if luc(x.get("luc")) and luc(x["luc"]) >= tu], NHANH_NGUOI):
		if g["loai"] != "mang_moi":
			continue
		cung = [x for x in luot_ds if str(x.get("ip") or "") == g["ip"]]
		if any(_co_vi_tri(x) and not diem_quanh(diem, x["vi_do"], x["kinh_do"]) for x in cung):
			continue
		cu = {ip for d in diem if d["ma"] == g["ma"] for ip in d.get("ip") or []}
		dau = min(luc(x["luc"]) for x in cung if luc(x.get("luc")))
		if any(str(x.get("ip") or "") in cu and luc(x.get("luc")) and luc(x["luc"]) > dau for x in luot_ds):
			continue
		ra.append(g)
	return ra


def dong_nghiep_cung_mang(diem_ds, luot_ds, ip, nhan_vien, nguoi=2):
	"""THUẦN (v1183): đủ `nguoi` đồng nghiệp KHÁC cũng đứng trong điểm làm mà ở đúng mạng lạ này: mạng tiệm có thể
	vừa đổi, không phải lỗi của người chấm. Chỉ đổi câu trên màn, lượt chấm vẫn chờ duyệt như cũ."""
	diem = [d for d in (diem_ds or []) if d.get("hoat_dong", 1)]
	if not ip or any(ip in (d.get("ip") or []) for d in diem):
		return False
	return len({x.get("nhan_vien") for x in luot_ds or [] if x.get("ip") == ip and x.get("nhan_vien") != nhan_vien
		and _co_vi_tri(x) and diem_quanh(diem, x["vi_do"], x["kinh_do"])}) >= nguoi


def ap_goi_y(tho, g):
	"""THUẦN: áp một gợi ý soat_diem vào khối cài đặt thô (bản sao). Trả (lỗi, khối mới)."""
	tho = json.loads(json.dumps(tho or {}))
	for d in tho.get("diem") or []:
		if d.get("ma") != g.get("ma"):
			continue
		if g.get("loai") == "mang_moi":
			ip = d.get("ip") or []
			if g["ip"] not in ip:
				# Giữ cả mạng cũ: nhà mạng có thể cấp lại địa chỉ cũ. Tối đa 10 như ô nhập tay.
				d["ip"] = (ip + [g["ip"]])[-10:]
			return "", tho
		if g.get("loai") == "ghim_lech":
			d["vi_do"], d["kinh_do"] = g["vi_do"], g["kinh_do"]
			return "", tho
		return "Gợi ý không đúng.", None
	return "Điểm làm không còn trong cài đặt.", None


# ------------------------------------------------------------- thuần: tính một ca

def gio_dung(r, cd):
	"""THUẦN: giờ vào, ra dùng để tính công: giờ quản lý sửa (khi bật) đè giờ chấm."""
	vao, ra = luc(r.get("vao_luc")), luc(r.get("ra_luc"))
	if cd["dung_gio_sua"]:
		vao = luc(r.get("sua_vao")) or vao
		ra = luc(r.get("sua_ra")) or ra
	return vao, ra


def ra_muon_nhat(r, cd):
	"""THUẦN v957, v1022: số phút sau giờ hết ca còn chấm ra được cho ca đó. Tháng 12/2026 nhiều người làm thêm quá 4 giờ;
	quá mức này thì lượt Ra ca bị ghi thành Ca phát sinh và ca chính mất công."""
	p = int(cd["ra_muon_phut"])
	if not cd.get("tang_ca") or int(r.get("phat_sinh") or 0):
		return p
	_bd, kt = khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	if not kt:
		return max(p, TC_IT_PHUT)
	sang = datetime.datetime.combine(kt.date(), datetime.time(TC_GIO_SANG, 0))
	if sang <= kt:
		sang += datetime.timedelta(days=1)
	return max(p, TC_IT_PHUT, min(TC_CA_PHUT, int((sang - kt).total_seconds() // 60)))


# v1022: nghỉ giữa ca có bấm nút. Ca không khai phút nghỉ vẫn được nghỉ 30 phút không trừ giờ.
NGHI_KHONG_TRU = 30


def ds_vang(r):
	"""THUẦN: các khoảng đã vắng của ca [(từ, tới)], ghi lúc Vào lại. Nguồn duy nhất về phút nghỉ, phút vắng."""
	try:
		return [(luc(a), luc(b)) for a, b in json.loads(r.get("vang") or "[]")]
	except (ValueError, TypeError):
		return []


def phut_vang(r, tu, den):
	"""THUẦN: tổng số phút vắng nằm trong khoảng tu tới den. Phần vắng sau giờ ra không bao giờ bị trừ (Codex 996)."""
	return int(sum(max(0, (min(b, den) - max(a, tu)).total_seconds()) for a, b in ds_vang(r)) // 60)


def nghi_tru(r, vao, ra):
	"""THUẦN: số phút nghỉ trừ khỏi giờ công từ vao tới ra: phút nghỉ khai ở ca, cộng phần nghỉ có bấm nút dài hơn mức
	được nghỉ."""
	khai = int(r.get("nghi_giua") or 0)
	return khai + max(0, phut_vang(r, vao, ra) - max(khai, NGHI_KHONG_TRU))


def ra_du_phong(r):
	"""THUẦN: giờ ra tạm khi ca thiếu Ra ca: lúc bắt đầu nghỉ mà không quay lại, hoặc lần Ra ca trước khi bấm Vào lại."""
	return luc(r.get("nghi_tu")) or luc(r.get("ra_truoc"))


def tinh_ca(r, cd, bay_gio, nghi_duyet=None, xin=None):
	"""THUẦN: tình trạng một dòng lịch. r: gio_vao, gio_ra, ngay, vao_luc, ra_luc, sua_vao, sua_ra,
	nghi_giua, cho_muon, cho_som, can_ra, he_so, loai_nv, phat_sinh, trang_thai.
	nghi_duyet: tên loại nghỉ đã duyệt cho ca (None nếu không). xin: phút xin đi muộn, về sớm đã
	duyệt {"di_muon": n, "ve_som": n}.
	Trả {k, chu, mau, muon, som, gio, cong}."""
	xin = xin or {}
	bay_gio = luc(bay_gio)
	if r.get("trang_thai") == HUY:
		return _kq("huy", 0, 0, 0, 0)
	if nghi_duyet:
		k = _kq("nghi_phep", 0, 0, 0, 0)
		k["chu"] = str(nghi_duyet)[:24]
		return k
	bd, kt = khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	vao, ra = gio_dung(r, cd)
	if r.get("phat_sinh") and r.get("trang_thai") == CHO_DUYET:
		return _kq("phat_sinh", 0, 0, _gio(vao, ra, 0), 0)
	if not bd:
		return _kq("chua_cham", 0, 0, 0, 0)
	if r.get("phat_sinh"):
		return _tinh_phat_sinh(r, cd, bay_gio, bd, kt, vao, ra)
	muon = max(0, int((vao - bd).total_seconds() // 60)) if vao else 0
	som = max(0, int((kt - ra).total_seconds() // 60)) if ra else 0
	cho_muon = int(r.get("cho_muon") or 0) + int(xin.get("di_muon") or 0)
	cho_som = int(r.get("cho_som") or 0) + int(xin.get("ve_som") or 0)
	if not vao and not ra:
		if bay_gio and bay_gio < bd:
			return _kq("sap_toi", 0, 0, 0, 0)
		if bay_gio and bay_gio < kt:
			return _kq("chua_cham", 0, 0, 0, 0)
		return _kq("nghi_khong_phep", 0, 0, 0, 0)
	if vao and not ra:
		if bay_gio and bay_gio < kt + datetime.timedelta(minutes=ra_muon_nhat(r, cd)):
			k = _kq("dang_lam" if muon <= cho_muon else "di_muon", muon if muon > cho_muon else 0, 0, 0, 0)
			if k["k"] == "di_muon":
				k["chu"] = "Đi muộn %d phút" % muon
			return k
		if not int(r.get("can_ra", 1) or 0):
			ra = kt
		elif ra_du_phong(r) and ra_du_phong(r) > vao:
			# v1022: đã có một giờ ra trước đó thì tính tới giờ ấy, không để cả ca 0 công.
			ra = ra_du_phong(r)
			som = max(0, int((kt - ra).total_seconds() // 60))
		else:
			return _kq("quen_ra", muon if muon > cho_muon else 0, 0, 0, 0)
	if ra and not vao:
		return _kq("quen_vao", 0, som if som > cho_som else 0, 0, 0)
	toan_tg = str(r.get("loai_nv") or "").lower().startswith("toàn")
	duoi = "tt" if toan_tg else "bt"
	tc = cd["theo_ca"]
	tinh_vao, tinh_ra = vao, ra
	if muon and ((muon <= cho_muon and tc["muon_trong_" + duoi]) or (muon > cho_muon and tc["muon_qua_" + duoi])):
		tinh_vao = bd
	if som and ((som <= cho_som and tc["som_trong_" + duoi]) or (som > cho_som and tc["som_qua_" + duoi])):
		tinh_ra = kt
	# Giờ công chỉ tính trong khung ca (vào sớm, ra trễ không cộng thêm). Tăng ca đã duyệt đi riêng: tang_ca.tinh.
	tinh_vao = max(tinh_vao, bd)
	tinh_ra = min(tinh_ra, kt)
	gio = _gio(tinh_vao, tinh_ra, nghi_tru(r, tinh_vao, min(tinh_ra, ra)))
	gio_ca = _gio(bd, kt, int(r.get("nghi_giua") or 0))
	he_so = float(r.get("he_so") or 1)
	cong = round(he_so * min(1.0, gio / gio_ca), 3) if gio_ca else 0
	m = muon if muon > cho_muon else 0
	s = som if som > cho_som else 0
	if m:
		k = _kq("di_muon", m, s, gio, cong)
		k["chu"] = "Đi muộn %d phút" % m
	elif s:
		k = _kq("ve_som", m, s, gio, cong)
		k["chu"] = "Về sớm %d phút" % s
	else:
		k = _kq("dung_gio", 0, 0, gio, cong)
	return k


# v869 (anh Việt chọn 16/12/2026): chuẩn tháng của Ca phát sinh = (số ngày của tháng - 4) ngày công.
NGHI_THANG_PS = 4


def gio_mot_cong_ps(cd):
	"""THUẦN v869: số giờ một công của Ca phát sinh (ô Cài đặt gio_chuan_phat_sinh, mặc định 8)."""
	v = (cd or {}).get("gio_chuan_phat_sinh")
	return int(MAC_DINH["gio_chuan_phat_sinh"] if v in (None, "", 0) else v)


def chuan_thang_ps(thang, cd, nghi_tuan=1):
	"""THUẦN v869: chuẩn Ca phát sinh của tháng (thang: 2026-12 hoặc một ngày trong tháng).
	Tháng 30 ngày: 26 công, 208 giờ; 31 ngày: 27 công, 216 giờ; tháng 2 (28 ngày): 24 công, 192 giờ.
	v1258 (anh Việt 30/12/2026): từ tháng 1/2027 đếm ngày công theo số ngày nghỉ mỗi tuần của từng người (nghi_tuan_ns)."""
	d0 = ngay(str(thang)[:7] + "-01")
	so_ngay = (cuoi_thang(d0) - d0).days + 1
	n = so_ngay - NGHI_THANG_PS
	if str(d0)[:7] >= nghi_tuan_ns.TU_THANG:
		n = nghi_tuan_ns.ngay_cong(d0, so_ngay, nghi_tuan)
	g = gio_mot_cong_ps(cd)
	return {"thang": str(d0)[:7], "so_ngay": so_ngay, "ngay_cong": n, "gio_mot_cong": g, "gio_thang": n * g}


def ket_chuan_phat_sinh(vao, cd):
	"""THUẦN v823: mốc ra mặc định của Ca phát sinh không bắt chấm ra: giờ vào cộng số giờ một công."""
	return vao + datetime.timedelta(hours=gio_mot_cong_ps(cd))


def _tinh_phat_sinh(r, cd, bay_gio, bd, kt, vao, ra):
	"""THUẦN v823, v869: Ca phát sinh đã ghi nhận. Khung lưu trên dòng (giờ bấm vào tới 23:59) chỉ là hạn
	chấm ra. v869: ngày chỉ ghi số giờ thực làm (giờ quản lý sửa nếu có), không chuẩn theo ngày; công
	tạm của dòng = giờ / số giờ một công, nhân hệ số. Trần công đặt ở tong_hop theo chuẩn THÁNG
	(chuan_thang_ps). Đánh dấu "ps" để tong_hop cộng riêng. Không có đi muộn, về sớm."""
	if not vao and not ra:
		if bay_gio and bay_gio < kt:
			return _kq("chua_cham", 0, 0, 0, 0)
		return _kq("nghi_khong_phep", 0, 0, 0, 0)
	if vao and not ra:
		if bay_gio and bay_gio < kt + datetime.timedelta(minutes=cd["ra_muon_phut"]):
			return _kq("dang_lam", 0, 0, 0, 0)
		if int(r.get("can_ra", 1) or 0):
			return _kq("quen_ra", 0, 0, 0, 0)
		ra = ket_chuan_phat_sinh(vao, cd)
	if ra and not vao:
		return _kq("quen_vao", 0, 0, 0, 0)
	nghi = int(r.get("nghi_giua") or 0)
	gio_tho = _gio_tho(vao, ra, nghi)
	he_so = float(r.get("he_so") or 1)
	cong_tho = he_so * gio_tho / gio_mot_cong_ps(cd)
	k = _kq("dung_gio", 0, 0, round(gio_tho, 2), round(cong_tho, 3))
	k["chu"] = "Ca phát sinh"
	k["ps"] = 1
	# Codex #820: tong_hop cộng giờ và công CHƯA làm tròn rồi mới áp trần, chỉ làm tròn kết quả tháng.
	k["gio_tho"] = gio_tho
	k["cong_tho"] = cong_tho
	return k


def _gio_tho(a, b, nghi):
	"""THUẦN: số giờ làm CHƯA làm tròn (Codex #820: cộng tháng Ca phát sinh trên số này)."""
	if not a or not b or b <= a:
		return 0.0
	return max(0.0, (b - a).total_seconds() / 3600.0 - nghi / 60.0)


def _gio(a, b, nghi):
	return round(_gio_tho(a, b, nghi), 2)


def _kq(k, muon, som, gio, cong):
	chu, mau = CHIP[k]
	return {"k": k, "chu": chu, "mau": mau, "muon": muon, "som": som, "gio": gio, "cong": cong}


# ------------------------------------------------------------- thuần: chọn ca khi bấm

def chon_ca_cham(dong, bay_gio, cd):
	"""THUẦN: bấm nút thì ghi vào dòng nào. dong: các dòng lịch Đã gửi của người này từ hôm qua
	tới hôm nay, có gio_vao, gio_ra, ngay, vao_luc, ra_luc. Trả (việc, dòng, dòng_nối):
	- ("vao", r, None): vào ca r;
	- ("ra", r, r2): ra ca r. r2 khác None khi hai ca nối tiếp và đã tới giờ ca sau: ca r đóng
	  ở giờ kết thúc, ca r2 tự vào ở giờ bắt đầu, lượt ra này ghi cho r2;
	- ("phat_sinh", None, None): không có ca nào trong cửa sổ chấm, tạo Ca phát sinh;
	- v1022 ("vao_lai", r, None): đang nghỉ giữa ca r, hoặc vừa Ra ca r mà quay lại làm: nối tiếp ca r;
	- v1022 ("vao", r, p): đến sớm nên đang ở Ca phát sinh p, nay tới giờ ca r: p đóng ở giờ vào ca r."""
	bay_gio = luc(bay_gio)
	som = datetime.timedelta(minutes=cd["vao_som_phut"])
	tre = datetime.timedelta(minutes=cd["ra_muon_phut"])

	def con_ra(kt, r, sau):
		"""Còn chấm ra cho ca r được không. Phần nới của Tăng ca dừng khi đã tới giờ chấm vào của ca kế tiếp."""
		if bay_gio <= kt + tre:
			return True
		return bay_gio <= kt + datetime.timedelta(minutes=ra_muon_nhat(r, cd)) and not any(
			b - som <= bay_gio and not y.get("vao_luc") for b, _k, y in sau)

	ds = []
	for r in dong:
		if r.get("trang_thai") not in (DA_GUI, CHO_DUYET):
			continue
		bd, kt = khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
		if bd:
			ds.append((bd, kt, r))
	ds.sort(key=lambda x: x[0])
	for bd, kt, r in ds:
		if r.get("vao_luc") and not r.get("ra_luc") and r.get("nghi_tu") and bay_gio < kt:
			return "vao_lai", r, None
	# v1022: đến sớm quá cửa sổ thành Ca phát sinh (khung tới 23:59) rồi mới tới ca có lịch. Trước đây Ca phát sinh
	# bị ghi ra 23:59 và cộng cả ngày (giờ ảo 21/12, 24/12/2026).
	for i, (bd, kt, r) in enumerate(ds):
		if not int(r.get("phat_sinh") or 0) or not r.get("vao_luc") or r.get("ra_luc"):
			continue
		for j in range(i + 1, len(ds)):
			bd2, kt2, x = ds[j]
			if bd2 >= kt or x.get("vao_luc") or int(x.get("phat_sinh") or 0):
				continue
			if bd2 - som <= bay_gio <= bd2 + datetime.timedelta(minutes=60):
				return "vao", x, r
			if bay_gio > bd2 and con_ra(kt2, x, ds[j + 1:]):
				return "ra", r, x
	# Đang làm: có vào, chưa ra, chưa quá cửa sổ ra.
	for i, (bd, kt, r) in enumerate(ds):
		if not r.get("vao_luc") or r.get("ra_luc") or r.get("cho_bu") or r.get("sua_ra"):
			continue
		# Ca nối tiếp liền sau (bắt đầu không muộn hơn giờ kết thúc ca này, chưa chấm vào):
		# cửa sổ ra kéo tới hết ca sau (iPOS: hai ca nối tiếp tự vào ca sau).
		n = None
		if cd["noi_tiep"] and i + 1 < len(ds):
			bd2, kt2, x = ds[i + 1]
			if bd2 <= kt and not x.get("vao_luc"):
				n = (bd2, kt2, x)
		if n and bay_gio >= n[0] and con_ra(n[1], n[2], ds[i + 2:]):
			return "ra", r, n[2]
		if con_ra(kt, r, ds[i + 1:]):
			return "ra", r, None
	for bd, kt, r in ds:
		if not r.get("vao_luc") and not r.get("ra_luc") and bd - som <= bay_gio <= kt:
			return "vao", r, None
	# v1022: đã ghi Ra ca mà còn thiếu giờ vào (lúc đến quên bấm): bấm lần nữa là về muộn hơn, không phải Vào ca (Codex 996).
	for bd, kt, r in reversed(ds):
		if not r.get("vao_luc") and r.get("ra_luc") and bd <= bay_gio <= kt + datetime.timedelta(minutes=VAO_LAI_PHUT):
			return "ra", r, None
	r = ca_vua_ra(ds, bay_gio)
	return ("vao_lai", r, None) if r else ("phat_sinh", None, None)


VAO_LAI_PHUT = 120     # Ra ca rồi quay lại trong chừng này sau giờ hết ca thì nối tiếp ca cũ


def ca_vua_ra(ds, bay_gio):
	"""THUẦN v1022: ca có lịch vừa Ra ca mà bấm lại thì nối tiếp: còn trong giờ ca (bấm nhầm, ra ngoài rồi quay lại),
	hoặc hết ca chưa lâu (thói quen ra ca rồi vào lại để làm thêm). Giờ đã được sửa, hay đã gửi tăng ca, thì không
	mở lại: số đã gửi duyệt không được đổi ngầm. ds: [(giờ vào, giờ ra, dòng)] xếp theo giờ vào."""
	for bd, kt, r in reversed(ds):
		ra = luc(r.get("ra_luc"))
		if int(r.get("phat_sinh") or 0) or not r.get("vao_luc") or not ra or r.get("sua_ra") or r.get("co_tc"):
			continue
		if bay_gio < kt or bay_gio - max(ra, kt) <= datetime.timedelta(minutes=VAO_LAI_PHUT):
			return r
	return None


def mo_lai(r, bay_gio):
	"""THUẦN: các ô cần ghi khi Vào lại ca r. Khoảng vắng trong giờ ca trừ vào giờ công (nghi_tru), sau giờ hết ca trừ
	vào giờ làm thêm (tang_ca.phut_o_lai)."""
	bg, tu = luc(bay_gio), luc(r.get("nghi_tu")) or luc(r.get("ra_luc"))
	return {"ra_luc": None, "nghi_tu": None, "ra_truoc": tu, "vang": _chuoi_vang(ds_vang(r) + [(tu, bg)]), "khong_tc": 0}


def dung_lai(r, ds):
	"""THUẦN: tính lại giờ ra và các khoảng vắng của ca r từ các lượt đã chấm, bỏ lượt bị quản lý từ chối. Một nguồn cho mọi
	kiểu từ chối, thay vì gỡ tay từng ô (Codex 996). ds: [(loại, lúc, bị từ chối)] xếp theo giờ.
	Từ chối Nghỉ giữa ca hay Ra ca: coi như chưa bấm, vẫn đang làm. Từ chối Vào lại: coi như chưa quay lại, nên mọi lượt
	Ra ca sau đó không tính, tới khi có lượt Vào lại khác."""
	ds = [(loai, luc(x), bo) for loai, x, bo in ds]
	ra = luc(r.get("ra_luc"))
	if ra and str(ra)[:19] not in {str(x)[:19] for _l, x, _b in ds}:
		# Giờ ra ghi lúc vào ca nối tiếp, không có lượt riêng: giữ như một lượt Ra ca.
		ds = sorted(ds + [("Ra ca", ra, 0)], key=lambda x: x[1])
	ra = nghi = truoc = None
	vang, chua_ve = [], False
	for loai, x, bo in ds:
		ngoai = nghi or ra
		if loai == VAO_LAI and ngoai:
			if bo:
				ra, nghi, chua_ve = ngoai, None, True
			else:
				vang.append((ngoai, x))
				ra, nghi, truoc, chua_ve = None, None, ngoai, False
		elif bo or chua_ve:
			continue
		elif loai == NGHI_GIUA and not ngoai:
			nghi = x
		elif loai == "Ra ca":
			ra, nghi, truoc = x, None, nghi or truoc
	return {"ra_luc": ra, "nghi_tu": nghi, "ra_truoc": truoc, "vang": _chuoi_vang(vang) if vang else None}


def _chuoi_vang(ds):
	return json.dumps([[str(a)[:19], str(b)[:19]] for a, b in ds])


def ca_quen_vao(dong, bay_gio, cd):
	"""THUẦN v1022: ca có lịch chưa chấm gì mà giờ này có thể là lúc VỀ: đã qua nửa ca, hoặc hết ca chưa quá cửa sổ ra.
	Màn hỏi người bấm đang đến hay đang về, không tự đoán."""
	bg = luc(bay_gio)
	for r in reversed(dong):
		if r.get("trang_thai") != DA_GUI or int(r.get("phat_sinh") or 0) or r.get("vao_luc") or r.get("ra_luc") or r.get("sua_ra"):
			continue
		bd, kt = khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
		if bd and bd + (kt - bd) / 2 <= bg <= kt + datetime.timedelta(minutes=ra_muon_nhat(r, cd)):
			return r
	return None


def theo_y(y, viec, r, r2, dong, bay_gio, cd):
	"""THUẦN v1022: việc sẽ ghi sau khi người bấm đã trả lời. Nói Đang về mà không có ca nào để ghi Ra ca thì chặn, không
	bao giờ ghi thành Vào ca (Codex 996)."""
	if y != "quen_vao" or viec not in ("vao", "phat_sinh") or r2:
		return viec, r, r2
	q = ca_quen_vao(dong, bay_gio, cd)
	if not q:
		frappe.throw("Không có ca nào đang chờ giờ về. Kéo xuống để tải lại màn rồi bấm lại.")
	return "ra", q, None


def kiem_dung_ca(ca, viec, r, r2):
	"""THUẦN v1057: người bấm thấy nút Ra ca của ca này (màn mở từ thông báo cũ, mở sẵn từ lâu, đã Ra ca ở máy khác) thì chỉ
	được ghi Ra ca của đúng ca đó, không tự đổi thành Vào lại hay Ca phát sinh."""
	if ca and not (viec == "ra" and ca in [x.get("name") for x in (r, r2) if x]):
		frappe.throw("Ca này không còn chờ Ra ca nên lượt bấm không ghi gì. Xem lại giờ ở mục Gần đây.")


def ca_noi_tiep_da_vao(r2):
	"""THUẦN: dòng ca nối tiếp như lúc lượt Ra ca ghi xong: chưa có giờ vào thì vào ở giờ bắt đầu ca
	(đúng giá trị _cham ghi). Dùng cho giao việc và chặn Ra ca TRƯỚC khi ghi, để cấu hình "Chỉ giao
	khi đã Vào ca" vẫn giao việc ca sau (Codex #690 vòng 2)."""
	if not r2 or r2.get("vao_luc"):
		return r2
	bd2, _kt = khung_ca(r2.get("ngay"), r2.get("gio_vao"), r2.get("gio_ra"))
	x = dict(r2, vao_luc=bd2)
	return type(r2)(x) if isinstance(r2, dict) and type(r2) is not dict else x


def nut_cham(dong, bay_gio, cd):
	"""THUẦN: chữ nút lớn và ca đang nói tới cho màn Chấm công."""
	viec, r, r2 = chon_ca_cham(dong, bay_gio, cd)
	if viec == "ra":
		# v752: ca2 là ca nối tiếp mà lượt Ra này ghi luôn (thẻ Việc của ca phải hiện cả việc của nó).
		return {"viec": "ra", "chu": "Ra ca", "ca": r, "ca2": ca_noi_tiep_da_vao(r2)}
	if viec == "vao":
		return {"viec": "vao", "chu": "Vào ca", "ca": r}
	if viec == "vao_lai":
		return {"viec": "vao_lai", "chu": "Vào lại", "ca": r}
	return {"viec": "phat_sinh", "chu": "Vào ca phát sinh", "ca": None}


# ------------------------------------------------------------- thuần: thiết bị

def ma_thiet_bi(chuoi):
	"""THUẦN: mã thiết bị lưu trên máy chủ là băm của mã ngẫu nhiên app giữ trong máy."""
	s = str(chuoi or "").strip()
	if not re.match(r"^[A-Za-z0-9_-]{16,80}$", s):
		return ""
	return hashlib.sha256(("vgb-tb:" + s).encode()).hexdigest()[:32]


def tinh_trang_tb(ma, ds_tb):
	"""THUẦN: ds_tb: thiết bị của người này [{ma, trang_thai}]. Trả dung / cho / tu_choi / moi
	(chưa thấy, đã có máy khác) / dau (chưa có máy nào: máy đầu tiên tự đăng ký)."""
	if not ma:
		return "moi"
	for t in ds_tb:
		if t.get("ma") == ma:
			return {"Đã duyệt": "dung", "Chờ duyệt": "cho", "Từ chối": "tu_choi"}.get(t.get("trang_thai"), "moi")
	if not [t for t in ds_tb if t.get("trang_thai") in ("Đã duyệt", "Chờ duyệt")]:
		return "dau"
	return "moi"


def chon_ma_tb(tb, ck, ds_tb):
	"""THUẦN: máy đang chấm là máy nào. tb: mã app giữ trong bộ nhớ của trang; ck: mã trong cookie máy chủ đặt khi máy đã
	được duyệt. iPhone ghim app ra màn hình chính thì app ghim có bộ nhớ trang MỚI, trống trơn, nên cùng một điện thoại mà
	ra mã mới và bị báo đổi thiết bị (anh Việt 29/12/2026); cookie thì iPhone chép sang (từ iOS 17.2). Chỉ dùng cookie khi
	mã của app chưa ai biết, và chỉ khi cookie là máy ĐÃ DUYỆT của chính người này. Trả (mã gốc, mã băm, tình trạng)."""
	ma, ma_ck = ma_thiet_bi(tb), ma_thiet_bi(ck)
	tt = tinh_trang_tb(ma, ds_tb)
	if tt in ("moi", "dau") and tinh_trang_tb(ma_ck, ds_tb) == "dung":
		return str(ck).strip(), ma_ck, "dung"
	return str(tb or "").strip(), ma, tt


GHIM = " [ghim]"     # app gắn vào cuối tên máy khi đang mở từ biểu tượng trên màn hình chính


def _loai_may(ten):
	"""THUẦN: (loại máy, mẫu máy). iPhone không khai mẫu; số iOS cũng không dùng được để so: cùng một máy, Safari khai 18.7
	mà Chrome khai 26.6. Android đời mới giấu mẫu máy thành chữ K."""
	s = str(ten or "")
	m = re.search(r"\((iPhone|iPad)", s)
	if m:
		return m.group(1), ""
	m = re.search(r"Android \d+[^;)]*; ([^;)]+)", s)
	if m:
		mau = m.group(1).split(" Build")[0].strip()
		return "Android", "" if mau in ("K", "wv") or re.match(r"^[a-z]{2}-[a-zA-Z]{2}$", mau) else mau
	return ("Android" if "Android" in s else "Máy tính Windows" if "Windows" in s else "Máy tính Mac" if "Macintosh" in s else "Máy khác"), ""


def ten_may(ten):
	"""THUẦN: "iPhone, mở bằng Safari" từ chuỗi trình duyệt tự khai."""
	s = str(ten or "")
	loai, mau = _loai_may(s)
	bang = next((t for k, t in (("Zalo", "Zalo"), ("CriOS", "Chrome"), ("SamsungBrowser", "Samsung Internet"), ("Edg", "Edge"), ("Chrome", "Chrome"), ("Safari", "Safari")) if k in s), "")
	return loai + (" " + mau if mau else "") + ("" if s.endswith(GHIM) else ", mở bằng %s" % bang if bang else "")


def so_may(moi, cu):
	"""THUẦN: (dòng phụ, câu nhắc) cho người duyệt đơn Thiết bị mới. moi: tên máy đang xin; cu: tên các máy đã duyệt của
	người này. Hệ thống không tự duyệt theo loại máy: hai người dùng cùng loại điện thoại là chuyện thường."""
	phu = ten_may(moi) + (", mở từ app ghim ở màn hình chính" if str(moi or "").endswith(GHIM) else "")
	loai, mau = _loai_may(moi)
	ds = [_loai_may(x) for x in cu]
	if not ds or loai == "Máy khác":
		return phu, ""
	if any(a == loai and (not b or not mau or b == mau) for a, b in ds):
		return phu, "Cùng loại với máy đã đăng ký: có thể vẫn là điện thoại cũ, vừa ghim app hoặc đổi trình duyệt. Hỏi nhân viên rồi hãy duyệt."
	return phu, "Khác máy đã đăng ký: %s." % ", ".join(list(dict.fromkeys((a + " " + b).strip() for a, b in ds))[:3])


# ------------------------------------------------------------- thuần: bảng công

# v957: giờ tăng ca đã duyệt theo từng hệ số, cột riêng, không cộng vào công hay giờ công.
TC_COT = ((1.5, "tc_15"), (2.0, "tc_20"), (3.0, "tc_30"))


def tong_hop(dong_tinh, chuan=None):
	"""THUẦN: cộng các ca đã tính của một người trong kỳ. dong_tinh: [{k, muon, som, gio, cong, ps}].
	v869: Ca phát sinh (ps) cộng giờ cả kỳ; chuan (chuan_thang_ps của tháng, chỉ bảng công THÁNG) đặt
	trần: công Ca phát sinh không vượt phần ngày công chuẩn còn lại sau ca có lịch, nên thiếu giờ thì
	trừ theo tỉ lệ, dư không cộng. MỘT chỗ tính cho màn, tệp xuất, tệp tính lương."""
	t = {"so_ca": 0, "cong": 0.0, "gio": 0.0, "di_muon": 0, "phut_muon": 0, "ve_som": 0, "phut_som": 0,
		"quen_vao": 0, "quen_ra": 0, "nghi_phep": 0, "nghi_khong_phep": 0, "phat_sinh": 0, "chua_cham": 0}
	cong_lich, cong_ps, gio_ps, co_ps, gio_tong, tc = 0.0, 0.0, 0.0, False, 0.0, {}
	for d in dong_tinh:
		k = d["k"]
		if k in ("huy", "sap_toi"):
			continue
		t["so_ca"] += 1
		if d.get("ps"):
			co_ps = True
			cong_ps += float(d["cong_tho"] if d.get("cong_tho") is not None else (d.get("cong") or 0))
			gio_d = float(d["gio_tho"] if d.get("gio_tho") is not None else (d.get("gio") or 0))
			gio_ps += gio_d
		else:
			cong_lich += float(d.get("cong") or 0)
			gio_d = float(d.get("gio") or 0)
		gio_tong += gio_d
		if d.get("muon"):
			t["di_muon"] += 1
			t["phut_muon"] += int(d["muon"])
		if d.get("som"):
			t["ve_som"] += 1
			t["phut_som"] += int(d["som"])
		for kk in ("quen_vao", "quen_ra", "nghi_phep", "nghi_khong_phep", "phat_sinh", "chua_cham"):
			if k == kk:
				t[kk] += 1
		if d.get("phat_sinh_da_duyet"):
			t["phat_sinh"] += 1
		if d.get("tc_phut"):
			tc[d["tc_he_so"]] = tc.get(d["tc_he_so"], 0) + int(d["tc_phut"])
	for hs, o in TC_COT:
		if tc.get(hs):
			t[o] = round(tc[hs] / 60.0, 2)
	if co_ps and chuan:
		con = max(0.0, float(chuan["ngay_cong"]) - cong_lich)
		cong_ps = min(cong_ps, con)
		can = round(con * chuan["gio_mot_cong"], 2)
		t.update(gio_ps=round(gio_ps, 2), can_ps_gio=can, thieu_ps_gio=round(max(0.0, can - gio_ps), 2), gio_thang_ps=chuan["gio_thang"])
	elif co_ps:
		t["gio_ps"] = round(gio_ps, 2)
	t["gio"] = round(gio_tong, 2)
	t["cong"] = round(cong_lich + cong_ps, 3)
	return t


def can_xem(t):
	"""THUẦN: người cần chú ý trong bảng công tháng (đứng đầu, nhãn đỏ hoặc vàng)."""
	if t["quen_vao"] or t["quen_ra"] or t["nghi_khong_phep"]:
		return "Cần sửa", "r"
	if t["di_muon"] or t["ve_som"]:
		return "Đi muộn" if t["di_muon"] >= t["ve_som"] else "Về sớm", "y"
	if t["phat_sinh"]:
		return "Có ca phát sinh", "y"
	return "Đủ công", "g"


THU = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")


def ten_ngay(d, hom_nay=None):
	d = ngay(d)
	if not d:
		return ""
	if hom_nay and d == ngay(hom_nay):
		return "Hôm nay %s" % d.strftime("%d/%m")
	return "%s %s" % (THU[d.weekday()], d.strftime("%d/%m"))


def thang_xem(thang, hom_nay):
	"""THUẦN: ngày đầu của tháng cần xem ("2026-10"); trống là tháng này. Sai dạng hoặc sau
	tháng này thì None (Codex #637: màn chọn được tháng trước để khoá và xuất đúng kỳ)."""
	if not thang:
		return dau_thang(hom_nay)
	if not re.match(r"^\d{4}-\d{2}$", str(thang)):
		return None
	d = ngay(str(thang) + "-01")
	if not d or d > dau_thang(hom_nay):
		return None
	return d


def gio_sua(bd, hhmm_nhap, la_ra=False):
	"""THUẦN: giờ quản lý gõ (06:00) thành ngày giờ thuộc ca bắt đầu lúc bd. Dựng từ NGÀY BẮT
	ĐẦU ca (Codex #637: trước đây giờ ra dựng từ ngày kết thúc nên ca 22:00 tới 06:00 sửa ra
	23:00 bị lệch sang hôm sau). Giờ ra nhỏ hơn giờ bắt đầu là ngày hôm sau. Giờ vào lấy mốc
	gần giờ bắt đầu nhất trong 12 tiếng (vào sớm 07:30 của ca 08:00 vẫn là cùng ngày; vào 00:30
	của ca 22:00 là hôm sau)."""
	p = phut(hhmm_nhap)
	if p is None or not bd:
		return None
	dt = datetime.datetime.combine(bd.date(), datetime.time(0, 0)) + datetime.timedelta(minutes=p)
	mot = datetime.timedelta(days=1)
	if la_ra:
		if dt < bd:
			dt += mot
	elif dt - bd >= datetime.timedelta(hours=12):
		dt -= mot
	elif bd - dt > datetime.timedelta(hours=12):
		dt += mot
	return dt


def sua_duoc(ngay_ca, hom_nay, khoa, cd):
	"""THUẦN: quản lý còn sửa giờ được không. Hết tuần chứa ngày ca thêm sua_sau_tuan_ngay ngày
	thì thôi; kỳ đã khoá thì chỉ trong sua_sau_khoa_ngay ngày sau ngày khoá (0 là không sửa)."""
	d, hn = ngay(ngay_ca), ngay(hom_nay)
	if not d or not hn:
		return False
	if khoa:
		ngay_khoa = ngay(khoa)
		return bool(ngay_khoa) and cd["sua_sau_khoa_ngay"] > 0 and (hn - ngay_khoa).days < cd["sua_sau_khoa_ngay"]
	het_tuan = dau_tuan(d) + datetime.timedelta(days=6)
	return (hn - het_tuan).days <= cd["sua_sau_tuan_ngay"]


# v823 (anh Việt chọn 15/12/2026): quản lý sửa thẳng giờ chấm công nhưng MỖI lần sửa thêm một dòng
# nhật ký (ai, lúc nào, giờ cũ thành giờ mới, lý do), không đè lần trước; giờ máy chấm gốc giữ nguyên.
LY_DO_SUA = ("Quên chấm", "Máy chấm lỗi", "Mạng lỗi", "Khác")
NHAT_KY_TOI_DA = 60


def gio_phut(v):
	"""THUẦN: giờ:phút của một mốc (rỗng khi không có)."""
	return str(luc(v) or "")[11:16]


def gio_dang_dung(r):
	"""THUẦN v823: giờ vào, ra đang dùng để tính công của dòng (giờ quản lý sửa nếu có, không thì giờ
	máy chấm), dạng HH:MM. Dùng cho nhật ký: "giờ cũ" là giờ người sửa nhìn thấy trước khi sửa."""
	return (gio_phut(r.get("sua_vao")) or gio_phut(r.get("vao_luc")), gio_phut(r.get("sua_ra")) or gio_phut(r.get("ra_luc")))


def muc_nhat_ky(luc_sua, nguoi, ten, cu, moi, ly_do, nguon="sua"):
	"""THUẦN v823: một dòng nhật ký sửa giờ. cu, moi: (vào, ra) dạng HH:MM, rỗng là không có giờ."""
	return {"luc": str(luc_sua or "")[:16], "nguoi": nguoi or "", "ten": ten or nguoi or "", "vao_cu": cu[0] or "", "ra_cu": cu[1] or "",
		"vao_moi": moi[0] or "", "ra_moi": moi[1] or "", "ly_do": str(ly_do or "").strip()[:300], "nguon": nguon}


def doc_nhat_ky(tho):
	"""THUẦN v823: đọc ô nhat_ky_sua (JSON). Hỏng hay rỗng là danh sách rỗng."""
	try:
		ds = json.loads(tho or "[]")
	except (TypeError, ValueError):
		return []
	return [x for x in ds if isinstance(x, dict)] if isinstance(ds, list) else []


def them_nhat_ky(tho, muc):
	"""THUẦN v823: thêm một dòng vào cuối nhật ký (không sửa dòng cũ). Giữ NHAT_KY_TOI_DA dòng mới nhất."""
	return json.dumps((doc_nhat_ky(tho) + [muc])[-NHAT_KY_TOI_DA:], ensure_ascii=False)


def nhat_ky_cho_man(r):
	"""THUẦN v823: nhật ký để hiện, mới nhất trước. Dòng sửa TRƯỚC v823 chỉ còn lần sửa cuối (lý do,
	người sửa, giờ đã sửa) nên hiện một dòng "trước khi có nhật ký", không đoán giờ cũ."""
	ds = doc_nhat_ky(r.get("nhat_ky_sua"))
	if not ds and (r.get("ly_do_sua") or r.get("nguoi_sua")):
		ds = [{"luc": "", "nguoi": r.get("nguoi_sua") or "", "ten": r.get("nguoi_sua") or "", "vao_cu": "", "ra_cu": "",
			"vao_moi": gio_phut(r.get("sua_vao")), "ra_moi": gio_phut(r.get("sua_ra")), "ly_do": r.get("ly_do_sua") or "", "nguon": "cu"}]
	return list(reversed(ds))


def nhat_ky_goc(r):
	"""THUẦN v823: nhật ký làm nền trước khi thêm dòng mới. Dòng đã sửa trước v823 mà chưa có nhật ký
	thì giữ lần sửa cũ thành dòng đầu, để lần sửa mới không làm mất dấu lần trước."""
	if doc_nhat_ky(r.get("nhat_ky_sua")):
		return r.get("nhat_ky_sua")
	cu = nhat_ky_cho_man(r)
	return json.dumps(cu, ensure_ascii=False) if cu else "[]"


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

from vagabond import bo_loc_thuan, nghi_tuan_ns  # noqa: E402

DT_LICH = "Vagabond Lich Ca"
DT_LUOT = "Vagabond Luot Cham"
DT_TB = "Vagabond Thiet Bi Cham"
DT_KY = "Vagabond Ky Cong"
DT_CD = "Vagabond Cai Dat Nhan Su"
VAI_DUYET = {"Accounts Manager", "AP Kiểm soát (FIN)", "Giám đốc", "AP Giám đốc", "System Manager"}
VAI_PNS = "VGB - Phòng Nhân sự"
# v799 (anh Việt 13/12/2026): vai riêng mở Cài đặt nhân sự cho người không phải Kế toán, giám đốc
# (vd. quản lý cửa hàng). Chỉ mở các màn cài đặt, không mở duyệt hồ sơ, khoá kỳ, biến động, báo cáo.
VAI_CAI_DAT_NS = "VGB - Cài đặt nhân sự"


def _vai(u=None):
	return set(frappe.get_roles(u))


def la_ke_toan_gd(vai=None):
	return bool(set(vai if vai is not None else _vai()) & VAI_DUYET)


def la_cai_dat_ns(vai=None):
	"""MỘT nguồn cho mọi màn Cài đặt nhân sự: Kế toán, giám đốc, hoặc vai VGB - Cài đặt nhân sự."""
	v = set(vai if vai is not None else _vai())
	return bool(v & VAI_DUYET) or VAI_CAI_DAT_NS in v


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def _hom_nay():
	return frappe.utils.getdate(frappe.utils.nowdate())


def _cd_tho():
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='cham_cong'", DT_CD)
	try:
		return json.loads(r[0][0]) if r and r[0][0] else {}
	except ValueError:
		return {}


def _cd():
	return lay_cai_dat(_cd_tho())


def _ban_cd():
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='ban_cham_cong'", DT_CD)
	try:
		return int(r[0][0]) if r and r[0][0] else 0
	except (TypeError, ValueError):
		return 0


def toi():
	"""Hồ sơ nhân sự, Employee của người đang đăng nhập (qua hồ sơ nhân sự, nối theo tài khoản)."""
	from vagabond import ho_so_nhan_su as hs_m
	r = frappe.db.get_value(hs_m.DT, {"nguoi_dung": frappe.session.user, "nhan_vien": ["is", "set"]},
		["name", "nhan_vien", "ho_ten", "bo_phan", "ten_bo_phan", "chi_nhanh", "loai_nv", "cc_dong_y"], as_dict=True,
		order_by="creation desc")
	return r


def chua_noi():
	"""v942: tài khoản chưa chấm công được thì trả đang đăng nhập tài khoản ai và hồ sơ nhân sự
	kẹt ở bước nào, để màn tự chỉ việc kế tiếp thay vì bảo đi hỏi."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.moi_nhan_vien import la_email_ao
	u = frappe.db.get_value("User", frappe.session.user, ["full_name", "mobile_no"], as_dict=True) or {}
	tk = frappe.session.user
	if la_email_ao(tk):
		tk = u.get("mobile_no") or tk.split("@")[0]
	r = frappe.get_all(hs_m.DT, filters={"nguoi_dung": frappe.session.user}, fields=["trang_thai"],
		order_by="creation desc", limit_page_length=1)
	return {"co_ho_so": 0, "bay_gio": str(_bay_gio())[:16], "ten_tk": u.get("full_name") or "", "tk": tk, "hs_tt": r[0].trang_thai if r else ""}


def dong_y_cua(hs):
	try:
		d = json.loads((hs or {}).get("cc_dong_y") or "{}")
	except ValueError:
		d = {}
	if d.get("phien_ban") != PHIEN_BAN_DONG_Y:
		return None
	return d


def quan_ly_cua(vai=None, nguoi=None, chuc=None, cd=None, pns=None):
	"""Phạm vi quản lý: (tất cả?, bộ phận, điểm). Kế toán, giám đốc, Phòng Nhân sự thấy mọi nơi;
	người phụ trách bộ phận thấy bộ phận đó; người phụ trách quầy thấy điểm đó. v706: cộng thêm
	phạm vi được gán ở Quyền nhân sự cho đúng nút (chuc: duyet, xep_lich, bang_cong; None là bất kỳ)."""
	vai = vai if vai is not None else _vai()
	nguoi = nguoi or frappe.session.user
	if la_ke_toan_gd(vai) or pns_chuc(vai, chuc, pns):
		return True, set(), set()
	cd = _cd() if cd is None else cd
	bp = {ma for ma, v in cd["bo_phan"].items() if nguoi in (v.get("phu_trach") or [])}
	diem = {d["ma"] for d in cd["diem"] if d.get("phu_trach") == nguoi}
	g = pham_vi_quyen(cd.get("quyen"), nguoi, chuc)
	if g is True:
		return True, set(), set()
	if g:
		bp |= g
	return False, bp, diem


def la_quan_ly(vai=None, nguoi=None, chuc=None, cd=None, pns=None):
	tat, bp, diem = quan_ly_cua(vai, nguoi, chuc, cd, pns)
	return tat or bool(bp or diem)


def pham_vi_nv(vai=None, nguoi=None, cd=None):
	"""v706: phạm vi xem ô Nhân viên của người được gán ở Quyền nhân sự. None: không gán; True:
	toàn tiệm; tập mã bộ phận. (Kế toán, giám đốc, Phòng Nhân sự xem theo vai như trước.)"""
	vai = vai if vai is not None else _vai()
	if la_ke_toan_gd(vai) or VAI_PNS in vai:
		return True
	v = ((_cd() if cd is None else cd).get("quyen") or {}).get(nguoi or frappe.session.user) or {}
	if not v.get("nhan_vien"):
		return None
	return set(v.get("bo_phan") or []) or True


def pns_chuc(vai, chuc, pns=None):
	"""v787 (Codex #737): Phòng Nhân sự xem bảng công, xuất tệp như trước; duyệt yêu cầu, xếp lịch chỉ
	khi bật duyệt trên app (tắt là tài khoản chỉ xem). Sửa giờ chặn riêng ở sua_gio."""
	if VAI_PNS not in set(vai or ()):
		return False
	if chuc in (None, "bang_cong"):
		return True
	from vagabond.onboard import pns_thao_tac_duoc
	return pns_thao_tac_duoc(vai) if pns is None else pns


def la_quan_ly_nv(vai=None, nguoi=None, cd=None):
	return pham_vi_nv(vai, nguoi, cd) is not None


def _kiem_quan_ly(chuc=None):
	if not la_quan_ly(chuc=chuc):
		frappe.throw("Màn này chỉ mở cho người phụ trách bộ phận, phụ trách quầy, người được gán ở Quyền nhân sự, Kế toán và giám đốc.",
			frappe.PermissionError)


def _sua_gio_duoc():
	"""v787: màn Bảng chấm công biết người xem có sửa giờ được không (cùng luật sua_gio)."""
	return 1 if la_quan_ly(vai_sua_cong(_vai()), chuc="bang_cong") else 0


def vai_sua_cong(vai):
	"""v787 (Codex #737): bảng công chung chuc "bang_cong" cho xem và sửa giờ. Vai Phòng Nhân sự
	cho XEM như trước; SỬA giờ chỉ khi bật duyệt trên app. Bỏ vai đó khỏi tập vai khi tắt, phạm vi
	còn lại (phụ trách bộ phận, quầy, Quyền nhân sự, Kế toán, giám đốc) giữ nguyên."""
	vai = set(vai or ())
	if VAI_PNS not in vai:
		return vai
	from vagabond.onboard import pns_thao_tac_duoc
	return vai if pns_thao_tac_duoc(vai) else vai - {VAI_PNS}


def _trong_pham_vi(r, pham_vi):
	tat, bp, diem = pham_vi
	return tat or (r.get("bo_phan") in bp) or (r.get("diem") in diem)


def _ip():
	return str(getattr(frappe.local, "request_ip", "") or "")[:45]


# ---------- cài đặt

@frappe.whitelist()
def cai_dat_xem():
	if not la_cai_dat_ns():
		frappe.throw("Cài đặt chấm công chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.", frappe.PermissionError)
	cd = _cd()
	ra = json.loads(json.dumps(cd))
	# v706: anh Việt muốn thấy mạng đã lấy (Kế toán, giám đốc mới mở được màn này).
	for d in ra["diem"]:
		d["co_ip"] = 1 if d.get("ip") else 0
	from vagabond.onboard import _ten_bp
	bp = [{"ma": r.name, "ten": _ten_bp(r.name)} for r in frappe.get_all("Department", filters={"disabled": 0, "is_group": 0},
		fields=["name"], order_by="name asc", limit_page_length=0)]
	tt = tinh_trang_cai_dat(cd)
	goi_y = _soat_diem_gan_day(cd)
	if goi_y:
		tt["diem"] = ("Cần xem %d gợi ý" % len(goi_y), "y")
	from vagabond import tang_ca
	return {"cd": ra, "le_san": tang_ca.le_cho_man(_hom_nay()), "ban": _ban_cd(), "tinh_trang": tt, "ds_bo_phan": bp, "ten_yc": TEN_YC, "goi_y_diem": goi_y,
		"ten_kiem": TEN_KIEM, "ip_hien_tai_co": 1 if _ip() else 0, "ip_hien_tai": _ip(), "chuc_ns": [{"k": k, "t": t} for k, t in CHUC_NS]}


def bo_mang_4g(ds):
	"""THUẦN v1022: lượt chấm bằng 4G của nhân viên giao hàng không được dùng để gợi ý Thêm mạng này. Địa chỉ 4G nhiều
	người dùng chung: thêm nhầm là mở cửa cho người chấm từ xa. Định vị của lượt vẫn dùng để soát ghim."""
	return [dict(x, ip="") if any(c in (x.get("dieu_kien") or "") for c in (CHU_4G, CHU_RA_NGOAI)) else x for x in ds]


def _luot_gan_day(bay_gio=None, chi_luot=None, gio=SOAT_NGAY * 24, **them):
	"""Lượt chấm gần đây để soát điểm làm. Đọc đủ mọi lượt trong khoảng, không cắt trang; lượt 4G của nhân viên giao
	hàng bỏ địa chỉ mạng. chi_luot: ca bench truyền đúng các lượt của ca."""
	bg = luc(bay_gio) or _bay_gio()
	loc = dict(them, luc=[">=", bg - datetime.timedelta(hours=gio)])
	if chi_luot is not None:
		loc["name"] = ["in", list(chi_luot) or [""]]
	ds = frappe.get_all(DT_LUOT, filters=loc, fields=["nhan_vien", "ip", "vi_do", "kinh_do", "luc", "dieu_kien"], limit_page_length=0)
	return bo_mang_4g(ds)


def _soat_diem_gan_day(cd, bay_gio=None, chi_luot=None):
	"""v876: gợi ý sửa điểm làm từ lượt chấm SOAT_NGAY ngày gần đây. v1183: gộp cả gợi ý của soat_nhanh, để người nhận
	tin nhanh mở màn là thấy nút Thêm mạng này và bấm được (ap_goi_y_diem tính lại bằng chính hàm này)."""
	ds = _luot_gan_day(bay_gio, chi_luot)
	ra = soat_diem(cd["diem"], ds)
	co = {khoa_soat_diem(g) for g in ra}
	return ra + [g for g in soat_nhanh(cd["diem"], ds, luc(bay_gio) or _bay_gio()) if khoa_soat_diem(g) not in co]


@frappe.whitelist(methods=["POST"])
def ap_goi_y_diem(ma=None, loai=None, ip=None, ban=None):
	"""v876: bấm Thêm mạng này / Dời ghim về chỗ này trên Cài đặt chấm công, Điểm làm. Máy tính lại
	gợi ý SAU khoá và chỉ áp đúng gợi ý còn đứng, không nhận toạ độ hay mạng gõ từ máy người bấm."""
	if not la_cai_dat_ns():
		frappe.throw("Cài đặt chấm công chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.", frappe.PermissionError)
	if not frappe.db.sql("select get_lock('vgb_cai_dat_cham_cong', 10)")[0][0]:
		frappe.throw("Đang có người lưu cài đặt chấm công. Đợi vài giây rồi bấm lại.")
	try:
		if ban is not None and str(ban) != "" and int(ban) != _ban_cd():
			frappe.throw("Cài đặt vừa được người khác lưu. Mở lại màn rồi sửa tiếp.")
		g = [x for x in _soat_diem_gan_day(_cd()) if x["ma"] == ma and x["loai"] == loai and (loai != "mang_moi" or x["ip"] == ip)]
		if not g:
			frappe.throw("Gợi ý này không còn đúng nữa (đã có người sửa, hoặc lượt chấm mới khác). Mở lại màn để xem.")
		cu = _cd_tho()
		loi, moi = ap_goi_y(cu, g[0])
		if loi:
			frappe.throw(loi)
		_ghi_cd(cu, moi)
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cham_cong')")
	return cai_dat_xem()


@frappe.whitelist(methods=["POST"])
def cai_dat_luu(du_lieu=None, ban=None, lay_ip_cho=None):
	"""Lưu một nhóm cài đặt. ban: số phiên bản lúc mở; khác bản đang lưu thì báo mở lại.
	lay_ip_cho: mã điểm làm cần ghi địa chỉ mạng hiện tại của người bấm (đang ở tiệm)."""
	if not la_cai_dat_ns():
		frappe.throw("Cài đặt chấm công chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.", frappe.PermissionError)
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	# Khoá theo tên (tabSingles không có dòng riêng để khoá): hai người lưu cùng lúc thì người
	# sau đọc lại số phiên bản SAU khoá và được báo mở lại.
	if not frappe.db.sql("select get_lock('vgb_cai_dat_cham_cong', 10)")[0][0]:
		frappe.throw("Đang có người lưu cài đặt chấm công. Đợi vài giây rồi bấm lại.")
	try:
		return _luu_cai_dat(du_lieu, ban, lay_ip_cho)
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cham_cong')")


def _luu_cai_dat(du_lieu, ban, lay_ip_cho):
	if ban is not None and str(ban) != "" and int(ban) != _ban_cd():
		frappe.throw("Cài đặt vừa được người khác lưu. Mở lại màn rồi sửa tiếp.")
	cu = _cd_tho()
	loi, moi = kiem_cai_dat(du_lieu or {}, cu)
	if loi:
		frappe.throw(loi)
	if lay_ip_cho:
		ip = _ip()
		if not ip:
			frappe.throw("Chưa đọc được địa chỉ mạng của máy này.")
		for d in moi.get("diem") or []:
			if d["ma"] == lay_ip_cho:
				if ip not in d["ip"]:
					d["ip"] = (d["ip"] + [ip])[-10:]
	_ghi_cd(cu, moi)
	return cai_dat_xem()


def _ghi_cd(cu, moi):
	"""Ghi khối cài đặt chấm công, tăng số phiên bản và ghi nhật ký. Gọi khi đang giữ khoá vgb_cai_dat_cham_cong."""
	frappe.db.set_single_value(DT_CD, {"cham_cong": json.dumps(moi, ensure_ascii=False), "ban_cham_cong": _ban_cd() + 1})
	_ghi_nk_cd(cu, moi)
	if (cu or {}).get("diem") != (moi or {}).get("diem"):
		# v978: thêm mạng, dời ghim xong thì các lượt chờ duyệt vì chuyện đó được xét lại ngay.
		from vagabond import tu_duyet_cham
		tu_duyet_cham.xep_chay()


def doi_ma_bo_phan_cd(tho, cu, moi):
	"""THUẦN: đổi mã bộ phận cu thành moi trong khối cài đặt thô (bo_phan, ca[].bo_phan, quyen[].bo_phan).
	Trả (khối mới, có đổi không). Không đụng khối gốc."""
	tho = json.loads(json.dumps(tho or {}))
	if not cu or not moi or cu == moi:
		return tho, False
	doi = False
	bp = tho.get("bo_phan")
	if isinstance(bp, dict) and cu in bp:
		v = bp.pop(cu)
		bp.setdefault(moi, v)
		doi = True

	def thay(ds):
		if not isinstance(ds, list) or cu not in ds:
			return ds, False
		ra = []
		for x in ds:
			x = moi if x == cu else x
			if x not in ra:
				ra.append(x)
		return ra, True

	for c in tho.get("ca") or []:
		if isinstance(c, dict):
			c["bo_phan"], d = thay(c.get("bo_phan"))
			doi = doi or d
	q = tho.get("quyen")
	if isinstance(q, dict):
		for v in q.values():
			if isinstance(v, dict):
				v["bo_phan"], d = thay(v.get("bo_phan"))
				if d:
					v["bo_phan"] = sorted(v["bo_phan"])
				doi = doi or d
	return tho, doi


def doi_ten_bo_phan(cu, moi):
	"""Đổi tên bộ phận thì mã mới thay mã cũ trong Cài đặt chấm công (phụ trách, ca áp dụng, Quyền nhân sự),
	cùng giao dịch đổi tên. Khoá cài đặt rồi mới đọc."""
	if not frappe.db.sql("select get_lock('vgb_cai_dat_cham_cong', 10)")[0][0]:
		frappe.throw("Đang có người lưu cài đặt chấm công. Đợi vài giây rồi bấm lại.")
	try:
		tho = _cd_tho()
		moi_tho, doi = doi_ma_bo_phan_cd(tho, cu, moi)
		if doi:
			_ghi_cd(tho, moi_tho)
		return doi
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cham_cong')")


def _ghi_nk_cd(cu, moi):
	"""Mỗi lần sửa ghi người sửa, giờ sửa, giá trị cũ và mới (tài liệu mục 7), không ghi địa chỉ mạng."""
	def bo_ip(x):
		x = json.loads(json.dumps(x or {}))
		for d in x.get("diem") or []:
			d["ip"] = "đã khai" if d.get("ip") else ""
		return x
	c, m = bo_ip(cu), bo_ip(moi)
	doi = {k: {"cu": c.get(k), "moi": m.get(k)} for k in set(c) | set(m) if c.get(k) != m.get(k)}
	if doi:
		frappe.get_doc({"doctype": "Comment", "comment_type": "Info", "reference_doctype": DT_CD, "reference_name": DT_CD,
			"content": "Sửa cài đặt chấm công: " + json.dumps(doi, ensure_ascii=False)[:5000]}).insert(ignore_permissions=True)


# ---------- dòng lịch

F_LICH = ["name", "ngay", "nhan_vien", "ho_ten", "bo_phan", "diem", "ca", "ten_ca", "gio_vao", "gio_ra", "nghi_giua", "cho_muon",
	"cho_som", "can_ra", "he_so", "loai_nv", "trang_thai", "phat_sinh", "vao_luc", "ra_luc", "sua_vao", "sua_ra", "ly_do_sua",
	"nguoi_sua", "cho_xac_nhan", "ban_luu", "nhac_vao", "nhac_ra", "nhuong_luc", "nhuong_tu", "nhuong_tu_ten", "chu_ca", "khong_tc",
	"nghi_tu", "ra_truoc", "vang", "nhac_rieng"]


def dong_lich(loc, chi_ma=None):
	if chi_ma is not None:
		loc = dict(loc, name=["in", list(chi_ma) or [""]])
	return frappe.get_all(DT_LICH, filters=loc, fields=F_LICH, order_by="ngay asc, gio_vao asc", limit_page_length=0)


def _nghi_va_xin(ds_ma):
	"""Yêu cầu đã duyệt gắn với các dòng lịch: loại nghỉ và phút xin muộn, sớm."""
	from vagabond import yeu_cau_ns as yc
	return yc.da_duyet_cho_lich(ds_ma)


def tinh_nhieu(ds, cd=None, bay_gio=None):
	cd = cd or _cd()
	bay_gio = bay_gio or _bay_gio()
	nx = _nghi_va_xin([r.name for r in ds])
	ra = []
	for r in ds:
		x = nx.get(r.name) or {}
		t = tinh_ca(r, cd, bay_gio, x.get("nghi"), x)
		if r.phat_sinh and r.trang_thai == DA_GUI:
			t["phat_sinh_da_duyet"] = 1
		if x.get("tang_ca") and t["k"] not in ("huy", "nghi_phep"):
			from vagabond import tang_ca
			t.update(tang_ca.tinh(r, cd, x["tang_ca"]))
		ra.append((r, t))
	return ra


def _cho_man_dong(r, t, hom_nay):
	return {"ma": r.name, "ngay": str(r.ngay), "ten_ngay": ten_ngay(r.ngay, hom_nay), "ca": r.ca or "", "ten_ca": r.ten_ca or
		("Ca phát sinh" if r.phat_sinh else ""), "gio": "%s - %s" % (r.gio_vao or "", r.gio_ra or ""), "diem": r.diem or "",
		"vao": str(luc(r.vao_luc) or "")[11:16], "ra": str(luc(r.ra_luc) or "")[11:16],
		"sua_vao": str(luc(r.sua_vao) or "")[11:16], "sua_ra": str(luc(r.sua_ra) or "")[11:16],
		"chu": t["chu"], "mau": t["mau"], "k": t["k"], "gio_cong": t["gio"], "cong": t["cong"], "tc_phut": t.get("tc_phut") or 0, "tc_he_so": t.get("tc_he_so") or 0,
		"nhan_vien": r.nhan_vien, "ho_ten": r.ho_ten or "", "bo_phan": r.bo_phan or "", "trang_thai": r.trang_thai,
		"phat_sinh": int(r.phat_sinh or 0), "cho_xac_nhan": int(r.cho_xac_nhan or 0), "nhuong": 1 if r.get("nhuong_luc") else 0}


COOKIE_TB, COOKIE_TB_GIAY = "vgb_tb_cc", 400 * 86400


def _ck_tb():
	"""Mã máy trong cookie. Chạy ngoài lượt gọi web (việc nền, ca kiểm) thì rỗng."""
	yc_web = getattr(frappe.local, "request", None)
	return (yc_web.cookies.get(COOKIE_TB) or "") if yc_web else ""


def _dat_ck_tb(tb):
	"""Nhớ máy đã duyệt vào cookie, gia hạn mỗi lần mở màn. Trang không đọc được cookie này (httponly)."""
	cm = getattr(frappe.local, "cookie_manager", None)
	if cm and ma_thiet_bi(tb):
		cm.set_cookie(COOKIE_TB, str(tb).strip(), max_age=COOKIE_TB_GIAY, httponly=True, secure=True, samesite="Lax")


def chu_doi_may(nhan_vien, tb):
	"""Câu so máy đang xin với các máy đã duyệt của nhân viên, cho thẻ duyệt Thiết bị mới."""
	cu = frappe.get_all(DT_TB, filters={"nhan_vien": nhan_vien, "trang_thai": "Đã duyệt", "name": ["!=", tb or ""]}, pluck="ten", limit_page_length=0)
	return so_may(frappe.db.get_value(DT_TB, tb, "ten") if tb else "", cu)


# ---------- màn Chấm công của tôi

@frappe.whitelist()
def cua_toi(tb=None):
	"""Màn Chấm công: nút lớn, ca đang nói tới, ba điều kiện (phần mạng, thiết bị tính ở máy chủ;
	vị trí tính lại lúc bấm), lời đồng ý, các ca gần đây."""
	hs = toi()
	if not hs:
		return chua_noi()
	cd = _cd()
	bg = _bay_gio()
	hn = bg.date()
	dong = dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [hn - datetime.timedelta(days=1), hn]],
		"trang_thai": ["in", [DA_GUI, CHO_DUYET]]})
	from vagabond import cham_hoi
	cham_hoi.danh_tc(dong)
	nut = nut_cham(dong, bg, cd)
	dy = dong_y_cua(hs)
	ds_tb = frappe.get_all(DT_TB, filters={"nhan_vien": hs.nhan_vien}, fields=["ma", "trang_thai"], limit_page_length=0)
	goc_tb, _ma, tb_tt = chon_ma_tb(tb, _ck_tb(), ds_tb)
	if tb_tt == "dung":
		_dat_ck_tb(goc_tb)
	diem_ds = _diem_cham(cd, nut["ca"], hs)
	dk = kiem_dieu_kien(cd, diem_ds, _ip(), None, None, "dung" if tb_tt == "dau" else tb_tt, dy or {}, kieu_4g(cd, hs.bo_phan, nut["viec"]))
	dk_luc_mo_man(dk["dk"])
	cm = chan_luc_mo_man(dk["chan"], tb_tt)
	gan = dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [hn - datetime.timedelta(days=7), hn]],
		"trang_thai": ["in", [DA_GUI, CHO_DUYET]]})
	tinh = tinh_nhieu(gan, cd, bg)
	ca = nut["ca"]
	anh_dk = frappe.db.get_value("Vagabond Ho So Nhan Su", hs.name, ["anh_dang_ky_tt"], as_dict=True) or {}
	from vagabond import tang_ca
	return {
		"co_ho_so": 1, "ho_ten": hs.ho_ten, "bay_gio": str(bg)[:16], "nut": {"viec": nut["viec"], "chu": nut["chu"]},
		"ca": {"ma": ca.name, "ten_ca": ca.ten_ca, "gio": "%s - %s" % (ca.gio_vao, ca.gio_ra), "ten_ngay": ten_ngay(ca.ngay, hn),
			"vao": str(luc(ca.vao_luc) or "")[11:16], "diem": ca.diem, "phat_sinh": int(ca.phat_sinh or 0)} if ca else None,
		"gio_chuan_ps": gio_mot_cong_ps(cd), "ps_thang": ps_thang_cua(hs.nhan_vien, hn, cd, bg),
		"dk": dk["dk"], "chan": cm["chan"], "gui_tb": cm["gui_tb"], "cho_duyet": dk["cho_duyet"],
		"dong_y": dy, "dong_y_tat": dong_y_tat(dy, cd), "phien_ban_dong_y": PHIEN_BAN_DONG_Y, "chup_anh": cd["chup_anh"] and bool((dy or {}).get("anh")),
		"anh_dang_ky": anh_dk.get("anh_dang_ky_tt") or "",
		"gan_day": [_cho_man_dong(r, t, hn) for r, t in reversed(tinh) if t["k"] not in ("sap_toi",)][:7],
		"tb_tt": tb_tt, "kiem": cd["kiem"], "viec": _viec_cua_ca(hs, [x for x in (ca, nut.get("ca2")) if x], bg),
		"tang_ca": tang_ca.cho_man(hs, gan, cd), "hoi": cham_hoi.cau_hoi(nut, dong, bg, cd, hs.bo_phan), "thieu": cham_hoi.the_thieu(hs, tinh, cd, bg),
		"ban_dong_hanh": _phan_vui(hs, "ban_dong_hanh", ca, bg), "dau": _phan_vui(hs, "dau_tich_phuoc", ca, bg),
		"nhac_hs": _nhac_ho_so(hs), "loi_khen": _phan_vui(hs, "loi_khen", ca, bg),
	}


def _nhac_ho_so(hs):
	"""v943 (anh Việt 22/12/2026): nhắc bổ sung hồ sơ, hiện mỗi lần mở màn tới khi đủ, kèm cảnh báo
	sẽ không được chấm công nếu quá hạn. Máy chỉ cảnh báo, không khoá nút; lỗi đọc hồ sơ cũng không được làm hỏng màn chấm công."""
	try:
		from vagabond import ho_so_nhan_su
		return ho_so_nhan_su.nhac_cham_cong(hs.name)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cham_cong: nhac ho so")
		return None


def _phan_vui(hs, mo_dun, ca, bg):
	"""v874: Bạn đồng hành, Đậu tích phước, v1171 Khách gửi lời khen trên màn Chấm công. Lỗi đọc phần này không được làm hỏng
	màn chấm công: trả None thì app giữ màn như cũ."""
	try:
		if mo_dun == "ban_dong_hanh":
			from vagabond import ban_dong_hanh
			return ban_dong_hanh.cho_man(hs)
		if mo_dun == "loi_khen":
			from vagabond import danh_gia_google
			return danh_gia_google.loi_khen(bg)
		from vagabond import dau_tich_phuoc
		return dau_tich_phuoc.cho_man(hs, ca, bg)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cham_cong: doc " + mo_dun)
		return None


def ca_sap_ra(nhan_vien, bg):
	"""Các dòng ca mà bấm Ra ca lúc này sẽ đóng, cùng cách chọn với nút lớn. Chưa vào ca thì rỗng."""
	from vagabond import cham_hoi

	dong = dong_lich({"nhan_vien": nhan_vien, "ngay": ["between", [bg.date() - datetime.timedelta(days=1), bg.date()]],
		"trang_thai": ["in", [DA_GUI, CHO_DUYET]]})
	cham_hoi.danh_tc(dong)
	nut = nut_cham(dong, bg, _cd())
	return [x for x in (nut["ca"], nut.get("ca2")) if x] if nut["viec"] == "ra" else []


def _viec_cua_ca(hs, ca, bg):
	"""v752: thẻ Việc của ca trên màn Chấm công. Lỗi đọc việc không được làm hỏng màn chấm công."""
	try:
		from vagabond import cong_viec
		return cong_viec.cho_cua_toi(hs, ca, bg)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cham_cong: doc viec cua ca")
		return None


def _diem_cham(cd, ca, hs):
	diem = [d for d in cd["diem"] if d.get("hoat_dong")]
	if cd["cham_diem_khac"] or not ca or not ca.diem:
		return diem
	return [d for d in diem if d["ma"] == ca.diem]


@frappe.whitelist(methods=["POST"])
def dong_y(anh=0, vi_tri=0, thiet_bi=0):
	"""Ký đồng ý dữ liệu chấm công trong app (mẫu đã duyệt 28/11): lưu giờ, phiên bản, ba ô."""
	hs = toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên nên chưa chấm công được. Báo Phòng Nhân sự.")
	d = {"luc": str(_bay_gio()), "phien_ban": PHIEN_BAN_DONG_Y, "anh": 1 if int(anh or 0) else 0,
		"vi_tri": 1 if int(vi_tri or 0) else 0, "thiet_bi": 1 if int(thiet_bi or 0) else 0}
	frappe.db.set_value("Vagabond Ho So Nhan Su", hs.name, "cc_dong_y", json.dumps(d), update_modified=False)
	return d


@frappe.whitelist(methods=["POST"])
def dong_y_them(muc=None):
	"""v1101: bấm Đồng ý ở hộp nhắc lúc vào app. Chỉ bật các mục có trong hộp, không tắt mục nào. Đọc lại
	lựa chọn sau khi khoá dòng để không đè lựa chọn vừa lưu ở máy khác. Trả phần còn phải nhắc."""
	hs = toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên nên chưa chấm công được. Báo Phòng Nhân sự.")
	try:
		ds = json.loads(muc or "[]")
	except ValueError:
		ds = None
	if not isinstance(ds, list) or not ds or [k for k in ds if k not in O_DONG_Y]:
		frappe.throw("Không rõ mục đồng ý. Mở lại app rồi bấm lại.")
	dt = "Vagabond Ho So Nhan Su"
	dy = dong_y_cua({"cc_dong_y": frappe.db.get_value(dt, hs.name, "cc_dong_y", for_update=True)})
	if not dy:
		frappe.throw("Mở màn Chấm công, đọc và bấm đồng ý lần đầu ở đó.")
	dy = them_dong_y(dy, ds, str(_bay_gio()))
	frappe.db.set_value(dt, hs.name, "cc_dong_y", json.dumps(dy), update_modified=False)
	return nhac_dong_y(dy, _cd())


@frappe.whitelist(methods=["POST"])
def cham(tb=None, vi_do=None, kinh_do=None, anh=None, ten_tb=None, y=None, ca=None):
	"""Bấm nút chấm công. Khoá theo người (hai lần bấm liên tiếp chỉ ghi một lượt), tính lại điều
	kiện ở máy chủ, chọn ca theo luật iPOS, ghi lượt chấm có ảnh. ca (v1057): nút lúc bấm là Ra ca của ca này."""
	hs = toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên nên chưa chấm công được. Báo Phòng Nhân sự.")
	dy = dong_y_cua(hs)
	if not dy:
		frappe.throw("Đọc và bấm đồng ý dữ liệu chấm công trước khi chấm công lần đầu.")
	cd = _cd()
	khoa = "vgb_cc_" + hashlib.md5(hs.nhan_vien.encode()).hexdigest()[:16]
	if not frappe.db.sql("select get_lock(%s, 10)", (khoa,))[0][0]:
		frappe.throw("Đang ghi lượt chấm trước. Đợi vài giây rồi xem lại.")
	try:
		return _cham(hs, dy, cd, tb, vi_do, kinh_do, anh, ten_tb, y=y, ca=ca)
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def _cham(hs, dy, cd, tb, vi_do, kinh_do, anh, ten_tb, bay_gio=None, y=None, ca=None):
	"""y (v1022): câu người bấm đã chọn trên màn (cham_hoi.Y). Máy chủ chỉ làm theo khi khớp tình trạng ca lúc này."""
	bg = luc(bay_gio) or _bay_gio()
	hn = bg.date()
	# Đọc lịch SAU khoá (sổ mẫu lỗi loại 1).
	dong = dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [hn - datetime.timedelta(days=1), hn]],
		"trang_thai": ["in", [DA_GUI, CHO_DUYET]]})
	# Lượt bấm lặp trong 60 giây: trả lại lượt vừa ghi, không ghi thêm.
	vua = frappe.get_all(DT_LUOT, filters={"nhan_vien": hs.nhan_vien, "luc": [">=", bg - datetime.timedelta(seconds=60)]},
		fields=["name", "loai", "lich_ca", "luc", "cho_xac_nhan"], limit_page_length=1, order_by="luc desc")
	if vua:
		return bien_nhan_lap(vua[0], bg)
	tat = dong_y_tat(dy, cd)
	if tat:
		# Chặn trước mọi lần ghi: chưa đăng ký thiết bị, chưa tạo ca phát sinh, chưa có đơn chờ duyệt nào.
		frappe.throw(cau_thieu_dong_y(tat))
	from vagabond import cham_hoi
	cham_hoi.danh_tc(dong)
	viec, r, r2 = theo_y(y, *chon_ca_cham(dong, bg, cd), dong, bg, cd)
	kiem_dung_ca(ca, viec, r, r2)
	nghi = y == "nghi" and viec == "ra" and not r2 and cham_hoi.nghi_duoc(r, bg)
	ds_tb = frappe.get_all(DT_TB, filters={"nhan_vien": hs.nhan_vien}, fields=["name", "ma", "trang_thai"], limit_page_length=0)
	goc_tb, ma_tb, tb_tt = chon_ma_tb(tb, _ck_tb(), ds_tb)
	vua_gui_tb = False
	if tb_tt in ("dau", "moi") and ma_tb and dy.get("thiet_bi"):
		tbd = frappe.get_doc({"doctype": DT_TB, "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "ma": ma_tb,
			"ten": str(ten_tb or "")[:140], "trang_thai": "Đã duyệt" if tb_tt == "dau" else "Chờ duyệt",
			"nguoi_dung": frappe.session.user})
		tbd.flags.vgb_cc_tb = True
		tbd.insert(ignore_permissions=True)
		if tb_tt == "moi":
			from vagabond import yeu_cau_ns as yc
			yc.tao_thiet_bi(tbd.name, hs)
			vua_gui_tb = True
		tb_tt = "dung" if tb_tt == "dau" else "cho"
	if tb_tt == "dung":
		_dat_ck_tb(goc_tb)
	try:
		vd = float(vi_do) if vi_do not in (None, "") else None
		kd = float(kinh_do) if kinh_do not in (None, "") else None
	except (TypeError, ValueError):
		vd = kd = None
	if not dy.get("vi_tri"):
		vd = kd = None
	ip = _ip() if dy.get("vi_tri") else ""
	di_dong = kieu_4g(cd, hs.bo_phan, viec)
	dk = kiem_dieu_kien(cd, _diem_cham(cd, r, hs), ip, vd, kd, tb_tt, dy, di_dong)
	if dk["chan"]:
		if vua_gui_tb:
			# v913 (Test chấm công 20/12/2026): frappe.throw lùi CẢ giao dịch của lượt gọi, nên thiết bị
			# chờ duyệt và yêu cầu duyệt vừa ghi ở trên mất theo. Trên site chưa từng có thiết bị nào
			# "Chờ duyệt": quản lý không có gì để duyệt, người chấm bấm mãi vẫn "Thiết bị mới". Trả lời
			# thường (không ném) để hai bản ghi đó được lưu. Từ v1345 máy chờ duyệt không tự chặn: tới đây là
			# vướng mạng hoặc vị trí, nói rõ lượt chưa ghi và phải làm gì.
			return {"ok": 0, "cho_tb": 1, "chu": CAU_DA_GUI_TB + " " + dk["chan"]}
		frappe.throw(dk["chan"])
	if cd["chup_anh"] and dy.get("anh") and not anh:
		frappe.throw("Chụp một ảnh khuôn mặt để chấm công.")
	cho_xn, ld_xn = dk["cho_duyet"], dk["ly_do_duyet"]
	if viec == "ra" and r.get("nghi_tu") and di_dong != "ra":
		# Nghỉ giữa ca mà không bấm Vào lại: giờ quay lại không có bằng chứng nên người duyệt xem. Từ chối thì ca tính
		# tới lúc bắt đầu nghỉ (ra_du_phong).
		cho_xn = 1
		ld_xn = ", ".join(x for x in (ld_xn, "nghỉ giữa ca từ %s, %s" % (str(luc(r.nghi_tu))[11:16], CHUA_VAO_LAI)) if x)
	diem = dk["diem"] or (r.diem if r else "") or ""
	if viec == "phat_sinh":
		r = _tao_phat_sinh(hs, bg, diem, cd)
		viec = "vao"
	if viec == "ra" and not nghi:
		# v752: việc của ca chưa xong (việc đang Khoá Ra ca) thì không ghi Ra ca.
		# Đang giữ khoá người, lịch đọc SAU khoá.
		from vagabond import cong_viec
		cong_viec.kiem_ra_ca([x for x in (r, ca_noi_tiep_da_vao(r2)) if x])
	xn = 1 if cho_xn else int(r.cho_xac_nhan or 0)
	loai = {"vao": "Vào ca", "vao_lai": VAO_LAI}.get(viec) or (NGHI_GIUA if nghi else "Ra ca")
	lich, them_bu = r.name, ""
	if viec == "vao":
		vao, o_bu = bg, {}
		if r2:
			# Đến sớm: Ca phát sinh đóng ở giờ vào ca, người này đã có mặt nên không tính đi muộn.
			bd, _kt = khung_ca(r.ngay, r.gio_vao, r.gio_ra)
			vao = min(bg, bd)
			_ghi_dong(r2.name, {"ra_luc": vao})
		elif not int(r.get("phat_sinh") or 0) and not r.get("sua_vao"):
			# v1349 (anh Việt 01/01/2027): app ngưng đúng giờ vào ca thì tính đúng giờ. Lượt chấm giữ giờ bấm thật.
			from vagabond import app_ngung
			bd, _kt = khung_ca(r.ngay, r.gio_vao, r.gio_ra)
			lan = app_ngung.bu_gio_vao(bd, bg)
			if lan:
				vao = bd
				them_bu = "%s nên giờ vào tính %s, không bị trễ." % (app_ngung.khoang(lan), gio_phut(bd))
				cu = frappe.db.get_value(DT_LICH, r.name, ["nhat_ky_sua", "ly_do_sua", "nguoi_sua", "sua_vao", "sua_ra"], as_dict=True)
				o_bu = {"nhat_ky_sua": them_nhat_ky(nhat_ky_goc(cu), muc_nhat_ky(bg, "", "Hệ thống tự ghi", (gio_phut(bg), ""),
					(gio_phut(bd), ""), app_ngung.khoang(lan), "app_ngung"))}
		_ghi_dong(r.name, dict(o_bu, vao_luc=vao, diem=r.diem or diem, cho_xac_nhan=xn))
	elif viec == "vao_lai":
		_ghi_dong(r.name, dict(mo_lai(r, bg), cho_xac_nhan=xn))
	elif nghi:
		_ghi_dong(r.name, {"nghi_tu": bg, "cho_xac_nhan": xn})
	elif r2:
		_, kt = khung_ca(r.ngay, r.gio_vao, r.gio_ra)
		bd2, _ = khung_ca(r2.ngay, r2.gio_vao, r2.gio_ra)
		_ghi_dong(r.name, {"ra_luc": min(kt, bd2) if int(r.phat_sinh or 0) else kt})
		_ghi_dong(r2.name, {"vao_luc": bd2, "ra_luc": bg, "diem": r2.diem or diem, "cho_xac_nhan": 1 if cho_xn else 0})
		lich = r2.name
	else:
		_ghi_dong(r.name, {"ra_luc": bg, "cho_xac_nhan": xn, "ra_truoc": r.get("nghi_tu") or r.get("ra_truoc"), "nghi_tu": None})
	luot = frappe.get_doc({"doctype": DT_LUOT, "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "nguoi_dung": frappe.session.user,
		"luc": bg, "loai": loai, "lich_ca": lich, "diem": diem, "ip": ip,
		"vi_do": vd, "kinh_do": kd, "thiet_bi": ma_tb, "dieu_kien": json.dumps(dk["dk"], ensure_ascii=False)[:2000],
		"cho_xac_nhan": 1 if cho_xn else 0, "ly_do_xac_nhan": ld_xn[:140]})
	luot.flags.vgb_cc_luot = True
	luot.insert(ignore_permissions=True)
	if anh and dy.get("anh") and cd["chup_anh"]:
		_luu_anh(luot, anh)
	if cho_xn:
		from vagabond import yeu_cau_ns as yc
		yc.tao_xac_nhan_luot(luot, hs)
	# v1079: báo giám đốc, quản lý bộ phận. Nghỉ giữa ca và vào lại sau nghỉ không báo.
	if loai in ("Vào ca", "Ra ca") or (loai == VAO_LAI and not r.get("nghi_tu")):
		from vagabond import bao_cham_cong
		bao_cham_cong.xep(luot.name, [x.name for x in (r, r2) if x] if viec in ("ra", "vao") else [lich])
	from vagabond import gio_thang
	return {"ok": 1, "loai": luot.loai, "lich_ca": lich, "luc": str(bg)[11:16], "cho_xac_nhan": 1 if cho_xn else 0,
		"ly_do": luot.ly_do_xac_nhan or "", "noi_tiep": 1 if r2 else 0,
		"them": cham_hoi.sau_ra(hs, cd, lich, y) if loai == "Ra ca" else them_bu,
		"gio_thang": gio_thang.cau(gio_thang.cua_ca(r if lich == r.name else r2, cd, bg)) if loai in ("Vào ca", "Ra ca") else "",
		"mang_doi": 1 if cho_xn and ip and dong_nghiep_cung_mang(cd["diem"], _luot_gan_day(bg, gio=NHANH_GIO, ip=ip), ip, hs.nhan_vien) else 0}


VAO_LAI, NGHI_GIUA = "Vào lại", "Nghỉ giữa ca"
CHUA_VAO_LAI = "chưa bấm Vào lại"     # lý do chờ xác nhận không gỡ được bằng Wifi: tu_duyet_cham.xet để người duyệt


CAU_DA_GUI_TB = "Đã gửi quản lý duyệt điện thoại này. Lượt chấm CHƯA ghi."


def bien_nhan_lap(v, bg):
	"""THUẦN. v720 (Codex #658 HRQA04): lượt bấm trong 60 giây sau lượt vừa ghi không ghi thêm (chống bấm trùng),
	nhưng trả đủ biên nhận của lượt vừa ghi (loại, giờ, chờ xác nhận) và số giây phải đợi, để màn nói rõ
	lượt nào đã ghi, lượt nào chưa."""
	luc_v = luc(v.get("luc"))
	da = int((bg - luc_v).total_seconds()) if luc_v else 0
	return {"ok": 1, "lap": 1, "loai": v.get("loai"), "lich_ca": v.get("lich_ca"), "luc": str(luc_v or "")[11:16],
		"cho_xac_nhan": 1 if v.get("cho_xac_nhan") else 0, "cho_giay": max(1, 60 - max(0, da))}


def _tao_phat_sinh(hs, bg, diem, cd):
	doc = frappe.get_doc({"doctype": DT_LICH, "ngay": bg.date(), "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten,
		"bo_phan": hs.bo_phan, "diem": diem, "ten_ca": "Ca phát sinh", "gio_vao": str(bg)[11:16], "gio_ra": "23:59",
		"he_so": 1, "can_ra": 1, "loai_nv": hs.loai_nv or "", "phat_sinh": 1,
		"trang_thai": DA_GUI, "ban_luu": 0})
	# v823: Ca phát sinh ghi nhận ngay, không tạo đơn chờ duyệt (anh Việt 15/12/2026). Wifi, vị trí, ảnh,
	# thiết bị vẫn kiểm trước khi tới đây; lượt ngoài vị trí vẫn chờ quản lý xác nhận như ca thường.
	doc.flags.vgb_cc = True
	doc.insert(ignore_permissions=True)
	return frappe._dict(doc.as_dict())


def _ghi_dong(ma, gt):
	doc = frappe.get_doc(DT_LICH, ma)
	doc.update(gt)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_cc = True
	doc.save(ignore_permissions=True)
	return doc


def _luu_anh(luot, anh):
	"""Ảnh chấm công: tệp riêng tư gắn vào lượt chấm, app đã nén trước (tối đa 400 KB)."""
	import base64
	s = str(anh or "")
	if "," in s[:80]:
		s = s.split(",", 1)[1]
	try:
		du = base64.b64decode(s)
	except Exception:
		frappe.throw("Ảnh chấm công không đọc được. Chụp lại.")
	if len(du) > 600 * 1024 or du[:3] != b"\xff\xd8\xff":
		frappe.throw("Ảnh chấm công phải là ảnh JPEG đã nén. Chụp lại.")
	f = frappe.get_doc({"doctype": "File", "file_name": "cc-%s.jpg" % luot.name, "is_private": 1, "content": du,
		"attached_to_doctype": DT_LUOT, "attached_to_name": luot.name})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	frappe.db.set_value(DT_LUOT, luot.name, "anh", f.file_url, update_modified=False)


@frappe.whitelist()
def xem_anh(luot=None):
	"""Ảnh một lượt chấm: chính người đó, quản lý trong phạm vi, Kế toán, giám đốc."""
	r = frappe.db.get_value(DT_LUOT, luot, ["nhan_vien", "anh", "diem"], as_dict=True)
	if not r or not r.anh:
		frappe.throw("Lượt chấm này không có ảnh.")
	hs = toi()
	bp = frappe.db.get_value("Employee", r.nhan_vien, "department")
	if not ((hs and hs.nhan_vien == r.nhan_vien) or _trong_pham_vi({"bo_phan": bp, "diem": r.diem}, quan_ly_cua())):
		frappe.throw("Bạn không xem được ảnh này.", frappe.PermissionError)
	import base64
	f = frappe.get_doc("File", {"file_url": r.anh})
	return {"anh": "data:image/jpeg;base64," + base64.b64encode(f.get_content()).decode()}


@frappe.whitelist(methods=["POST"])
def anh_dang_ky(anh=None):
	"""Ảnh đăng ký khuôn mặt (một lần, quản lý duyệt ở ô Duyệt)."""
	hs = toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên.")
	dy = dong_y_cua(hs)
	if not dy or not dy.get("anh"):
		frappe.throw("Bạn chưa đồng ý chụp ảnh khuôn mặt nên không cần ảnh đăng ký.")
	import base64
	s = str(anh or "")
	if "," in s[:80]:
		s = s.split(",", 1)[1]
	du = base64.b64decode(s or "")
	if len(du) > 600 * 1024 or du[:3] != b"\xff\xd8\xff":
		frappe.throw("Ảnh phải là ảnh JPEG đã nén. Chụp lại.")
	from vagabond import ho_so_nhan_su as hs_m
	for f in frappe.get_all("File", filters={"attached_to_doctype": hs_m.DT, "attached_to_name": hs.name,
			"file_name": ["like", "khuon-mat-%"]}, pluck="name", limit_page_length=0):
		frappe.delete_doc("File", f, ignore_permissions=True, force=True)
	f = frappe.get_doc({"doctype": "File", "file_name": "khuon-mat-%s.jpg" % hs.name, "is_private": 1, "content": du,
		"attached_to_doctype": hs_m.DT, "attached_to_name": hs.name})
	f.insert(ignore_permissions=True)
	frappe.db.set_value(hs_m.DT, hs.name, {"anh_dang_ky": f.file_url, "anh_dang_ky_tt": "Chờ duyệt"}, update_modified=False)
	from vagabond import yeu_cau_ns as yc
	yc.tao_khuon_mat(hs)
	return {"ok": 1}


# ---------- Lịch làm việc của tôi

@frappe.whitelist()
def lich_toi(tu=None, den=None):
	hs = toi()
	if not hs:
		return {"co_ho_so": 0}
	hn = _hom_nay()
	tu = ngay(tu) or dau_tuan(hn)
	den = ngay(den) or (tu + datetime.timedelta(days=6))
	if (den - tu).days > 62:
		frappe.throw("Chỉ xem tối đa hai tháng một lần.")
	cd = _cd()
	ds = dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [tu, den]], "trang_thai": ["in", [DA_GUI, CHO_DUYET]]})
	danh_dau_da_xem([r.name for r in ds if r.trang_thai == DA_GUI])
	from vagabond import tu_lo_lich
	from vagabond import yeu_cau_ns as yc
	return {"co_ho_so": 1, "dong": [_cho_man_dong(r, t, hn) for r, t in tinh_nhieu(ds, cd)], "tu": str(tu), "den": str(den),
		"hom_nay": str(hn), "phep": yc.phep_cua(hs, hn), "yeu_cau": yc.cua_toi_ds(hs.nhan_vien),
		"loai_yc": [{"k": k, "t": TEN_YC[k], "bat": cd["yeu_cau"][k]["bat"]} for k in LOAI_YC], **tu_lo_lich.cho_lich_toi(hs, cd, tu, den, hn)}


def danh_dau_da_xem(ds_ma):
	"""v1008: nhân viên mở Lịch làm việc là đã xem các ca vừa trả về, dòng nhắc ở Việc cần làm tự hết. Chỉ ghi theo
	mã các dòng đã đọc: lịch được gửi xen giữa lúc đọc và lúc ghi thì vẫn là chưa xem (Codex #980)."""
	if ds_ma:
		frappe.db.sql("update `tab" + DT_LICH + "` set da_xem=1 where name in %s and ifnull(da_xem, 0)=0", (tuple(ds_ma),))


def gom_lich_moi(ds, hn):
	"""THUẦN: các ca đã gửi mà nhân viên chưa xem, gom mỗi tuần một dòng Việc cần làm."""
	tuan = {}
	for r in ds:
		tuan.setdefault(dau_tuan(ngay(r["ngay"])), []).append(r)
	ra = []
	for t, ca in sorted(tuan.items()):
		dau = min(ca, key=lambda r: (str(r["ngay"]), r["gio_vao"]))
		ra.append({"loai": "lich_tuan", "ma": "lich-%s" % t, "nhom": "Lịch làm việc", "tt": "chua_xem", "ngay": "", "tuan": {0: "nay", 7: "sau"}.get((t - dau_tuan(hn)).days, "xa"), "tu": str(t),
			"tieu_de": "Đã có lịch tuần %s - %s" % (t.strftime("%d/%m"), (t + datetime.timedelta(days=6)).strftime("%d/%m")),
			"phu": "%d ca bạn chưa xem. Gần nhất: %s, %s" % (len(ca), ten_ngay(dau["ngay"]), dau["gio_vao"])})
	return ra


def viec_lich_moi():
	"""Dòng "Đã có lịch tuần" ở Việc cần làm của chính người đang đăng nhập (anh Việt 24/12/2026)."""
	hs = toi()
	if not hs:
		return []
	hn = _hom_nay()
	return gom_lich_moi(frappe.get_all(DT_LICH, filters={"nhan_vien": hs.nhan_vien, "ngay": [">=", hn], "trang_thai": DA_GUI, "phat_sinh": 0, "da_xem": 0},
		fields=["ngay", "gio_vao"], limit_page_length=0), hn)


@frappe.whitelist()
def dong_nghiep(lich_ca=None):
	"""Người cùng bộ phận cho Đổi ca, Nhờ làm thay: tên và các ca Đã gửi trong 14 ngày tới.
	ban: người đã có ca trùng giờ với ca cần làm thay."""
	hs = toi()
	r = frappe.db.get_value(DT_LICH, lich_ca, F_LICH, as_dict=True) if lich_ca else None
	if not hs or not r or r.nhan_vien != hs.nhan_vien:
		frappe.throw("Không thấy ca của bạn.")
	hn = _hom_nay()
	nv = [n for n in _nhan_vien_bp(r.bo_phan or hs.bo_phan) if n["nhan_vien"] != hs.nhan_vien]
	ds = dong_lich({"nhan_vien": ["in", [n["nhan_vien"] for n in nv] or [""]], "ngay": ["between", [hn, hn + datetime.timedelta(days=14)]],
		"trang_thai": DA_GUI})
	ra = []
	moi = {"ngay": str(r.ngay), "gio_vao": r.gio_vao, "gio_ra": r.gio_ra}
	for n in nv:
		ca = [x for x in ds if x.nhan_vien == n["nhan_vien"]]
		t = trung_gio(dict(moi, nhan_vien=n["nhan_vien"]), [dict(x, ma=x.name) for x in ca])
		ra.append({"nhan_vien": n["nhan_vien"], "ho_ten": n["ho_ten"], "ban": ("Đã có ca cùng giờ" if t else ""),
			"ca": [{"ma": x.name, "ten_ngay": ten_ngay(x.ngay, hn), "ten_ca": x.ten_ca or "", "gio": "%s - %s" % (x.gio_vao, x.gio_ra)}
				for x in ca if not (x.vao_luc or x.ra_luc)]})
	return {"nguoi": ra}


@frappe.whitelist()
def ds_nguoi():
	"""Tài khoản đang dùng cho ô chọn người phụ trách (Cài đặt chấm công)."""
	if not la_cai_dat_ns():
		frappe.throw("Chỉ Kế toán, giám đốc và người có vai Cài đặt nhân sự.", frappe.PermissionError)
	return [{"ma": u.name, "ten": u.full_name or u.name} for u in frappe.get_all("User", filters={"enabled": 1, "user_type": "System User",
		"name": ["not in", ["Administrator", "Guest"]]}, fields=["name", "full_name"], order_by="full_name asc", limit_page_length=0)]


# ---------- Xếp lịch

def bp_tat_ca(ds_bp, pv, diem):
	"""THUẦN (#762): các bộ phận gộp trong chip Tất cả của Xếp lịch ở một điểm: đúng các chip bộ phận
	đang hiện mà người xếp được phép xếp ở điểm đó (cùng điều kiện chặn khi chọn từng bộ phận)."""
	tat, bp, ds_diem = pv
	return [b for b in ds_bp if tat or b in bp or diem in ds_diem]


def ca_cua_diem_bp(ca_ds, diem, ds_bp):
	"""THUẦN (#762): ca đang dùng ở điểm, áp cho ít nhất một bộ phận trong ds_bp (ca chung không ghi
	bộ phận thì áp cho mọi bộ phận). Giữ thứ tự cài đặt."""
	bp = set(ds_bp or [])
	return [c for c in ca_ds if c.get("hoat_dong") and (not c.get("diem") or diem in c["diem"])
		and (not c.get("bo_phan") or bool(bp & set(c["bo_phan"])))]


def gop_nhan_vien(ds):
	"""THUẦN (#762): gộp danh sách người của nhiều bộ phận, mỗi nhân viên một dòng (một người có nhiều
	hồ sơ cùng nối một mã nhân viên không hiện lặp). Xếp theo tên rồi mã để người trùng tên đứng cạnh nhau."""
	da, ra = set(), []
	for n in ds:
		if not n.get("nhan_vien") or n["nhan_vien"] in da:
			continue
		da.add(n["nhan_vien"])
		ra.append(n)
	return sorted(ra, key=lambda n: ((n.get("ho_ten") or "").lower(), n["nhan_vien"]))


def _bo_phan_dang_lam(chi_nv=None):
	"""Các bộ phận đang có nhân viên làm (Employee Active). chi_nv: chỉ đọc các nhân viên này (ca bench
	cách ly lần đọc về người của ca, Codex #769)."""
	loc = {"status": "Active"}
	if chi_nv is not None:
		loc["name"] = ["in", list(chi_nv) or [""]]
	return sorted({r.department for r in frappe.get_all("Employee", filters=loc, fields=["department"],
		limit_page_length=0) if r.department})


def _chip_bo_phan(pv):
	"""Các chip Bộ phận của Xếp lịch. Người phụ trách bộ phận chỉ thấy bộ phận của mình; người phụ
	trách quầy (theo điểm) thấy mọi bộ phận nhưng chỉ ở điểm mình."""
	ds_bp = _bo_phan_dang_lam()
	if not pv[0] and pv[1]:
		ds_bp = [b for b in ds_bp if b in pv[1]] or sorted(pv[1])
	return ds_bp


def _la_tat_ca(x):
	return str(x or "") in ("1", "true", "True")


def _bp_ghi(pv, diem, bo_phan, tat_ca):
	"""Các bộ phận một thao tác cả tuần (Gửi lịch, Chép tuần trước, Nhận hết) được làm. v948: chọn
	Tất cả thì đúng các bộ phận màn đang hiện (cùng nguồn với xep_lich_xem) và phải rõ điểm làm, để
	không gửi nhầm lịch của điểm khác."""
	if not _la_tat_ca(tat_ca):
		_can_bo_phan(bo_phan)
		return [bo_phan]
	if not diem or diem not in [d["ma"] for d in _cd()["diem"]]:
		frappe.throw("Chọn điểm làm trước khi làm cho tất cả bộ phận.")
	ds = bp_tat_ca(_chip_bo_phan(pv), pv, diem)
	if not ds:
		frappe.throw("Bạn không xếp lịch cho bộ phận nào ở điểm này.", frappe.PermissionError)
	return ds


def ma_nghi(ds):
	"""Mã các dòng lịch đã được duyệt nghỉ ca hoặc nghỉ ngày. Dòng vẫn giữ Đã gửi để tính công, nhưng người đó
	không đứng ca: mọi chỗ đếm ca đủ hay thiếu người đều phải bỏ các dòng này (Codex #938)."""
	return {m for m, x in (_nghi_va_xin([r.name for r in ds]) or {}).items() if x.get("nghi")} if ds else set()


def gui_dong(ds):
	"""Các dòng Nháp thành Đã gửi; trả số dòng. Nguồn duy nhất của việc gửi lịch."""
	n = 0
	for r in ds:
		frappe.db.sql("update `tab%s` set trang_thai=%%s, modified=%%s where name=%%s and trang_thai=%%s" % DT_LICH, (DA_GUI, _bay_gio(), r.name, NHAP))
		n += 1
	return n


def _dong_xep(r, nghi=()):
	return {"nghi_ca": 1 if r.name in nghi else 0, "ma": r.name, "ngay": str(r.ngay), "ca": r.ca or "", "nhan_vien": r.nhan_vien, "ho_ten": r.ho_ten,
		"trang_thai": r.trang_thai, "gio_vao": r.gio_vao, "gio_ra": r.gio_ra, "phat_sinh": int(r.phat_sinh or 0),
		"bo_phan": r.bo_phan or "", "da_cham": 1 if (r.vao_luc or r.ra_luc) else 0, "ten_ca": r.ten_ca or "", "nghi_giua": int(r.nghi_giua or 0),
		"nhuong": 1 if r.get("nhuong_luc") else 0, "nhuong_tu_ten": r.get("nhuong_tu_ten") or ""}


@frappe.whitelist()
def xep_lich_xem(tuan=None, diem=None, bo_phan=None, tat_ca=None):
	"""tat_ca=1 (#762): xem mọi bộ phận được phép ở điểm đang chọn. Đây là cờ lọc riêng, không phải
	mã bộ phận: bo_phan trả rỗng. Từ v948 gửi lịch, chép tuần, nhận hết nhận cùng cờ này; mẫu lịch và
	xuất Excel vẫn đòi chọn một bộ phận."""
	_kiem_quan_ly("xep_lich")
	pv = quan_ly_cua(chuc="xep_lich")
	cd = _cd()
	hn = _hom_nay()
	bd = dau_tuan(ngay(tuan) or hn)
	kt = bd + datetime.timedelta(days=6)
	from vagabond.onboard import _ten_bp
	ds_bp = _chip_bo_phan(pv)
	diem_ds = [d for d in cd["diem"] if d.get("hoat_dong") and (pv[0] or pv[1] or d["ma"] in pv[2])]
	diem = diem or (diem_ds[0]["ma"] if diem_ds else "")
	tat_ca = 1 if _la_tat_ca(tat_ca) else 0
	if tat_ca:
		ds_xem = bp_tat_ca(ds_bp, pv, diem)
		if not ds_xem:
			frappe.throw("Bạn không xếp lịch cho bộ phận nào ở điểm này.", frappe.PermissionError)
		bo_phan = ""
	else:
		bo_phan = bo_phan or (ds_bp[0] if ds_bp else "")
		if bo_phan and not pv[0] and bo_phan not in pv[1] and diem not in pv[2]:
			frappe.throw("Bạn không xếp lịch cho bộ phận này.", frappe.PermissionError)
		ds_xem = [bo_phan]
	# so_bp: số người cần của từng bộ phận đang xem; màn so với đúng số này, không so với số chung của cả cửa hàng.
	ca = [dict(c, so_bp={b: so_nguoi_ca(cd, b, c)[0] for b in ds_xem}) for c in ca_cua_diem_bp(cd["ca"], diem, ds_xem)]
	if not tat_ca:
		ca = [dict(c, so_nguoi=c["so_bp"][bo_phan]) for c in ca]
	# Đọc thêm một ngày trước: ca đêm Chủ Nhật còn làm sáng Thứ Hai, chỉ để đếm và hiện ở màn từng giờ.
	dong = dong_lich({"ngay": ["between", [bd - datetime.timedelta(days=1), kt]], "bo_phan": ["in", ds_xem] if tat_ca else bo_phan, "trang_thai": ["!=", HUY]})
	truoc = [r for r in dong if ngay(r.ngay) < bd and (not diem or r.diem == diem or not r.diem) and not r.phat_sinh and (phut(r.gio_ra) or 0) <= (phut(r.gio_vao) or 0) and _trong_pham_vi(r, pv)]
	dong = [r for r in dong if ngay(r.ngay) >= bd]
	# v950: ca ở điểm khác chỉ để hiện "làm nơi khác" và cộng giờ tuần trên bảng cả tuần. Người chỉ phụ trách
	# một điểm không được xem lịch điểm khác: bỏ ra và báo du_gio=0 để màn nói giờ tuần chưa đủ (Codex #933).
	khac = [r for r in dong if diem and r.diem and r.diem != diem and r.trang_thai != DANG_KY and _trong_pham_vi(r, pv)]
	ten_diem = {d["ma"]: d["ten"] for d in cd["diem"]}
	# v1363: đăng ký đã có ca khác cùng giờ thì hết chờ; còn trùng nhau thì màn nhắc chọn một.
	cho = _dk_cho([r for r in dong if r.trang_thai == DANG_KY])
	con, trung = {r["ma"] for r in cho}, dang_ky_trung(cho)
	dong = [r for r in dong if r.trang_thai != DANG_KY or r.name in con]
	diem_cd = next((d for d in cd["diem"] if d["ma"] == diem), {})
	dong = [r for r in dong if not diem or r.diem == diem or not r.diem]
	nv = gop_nhan_vien([n for b in ds_xem for n in _nhan_vien_bp(b)]) if tat_ca else _nhan_vien_bp(bo_phan)
	from vagabond import yeu_cau_ns as yc
	nghi = yc.nghi_trong(bd, kt, [n["nhan_vien"] for n in nv])
	nc = ma_nghi(dong + khac + truoc)
	from vagabond import de_xuat_lich, lich_tu_chay
	return {"tuan": str(bd), "diem": diem, "bo_phan": bo_phan, "tat_ca": tat_ca, "ds_xem": ds_xem if tat_ca else [],
		"ds_diem": [{"ma": d["ma"], "ten": d["ten"]} for d in diem_ds],
		"ds_bo_phan": [{"ma": b, "ten": _ten_bp(b)} for b in ds_bp], "ca": ca, "nhan_vien": nv, "nghi": nghi, "ban": de_xuat_lich.ban_trong(bd, kt, [n["nhan_vien"] for n in nv]),
		"dong": [dict(_dong_xep(r, nc), trung_dk=_chu_trung(trung[r.name], diem, ten_diem, pv)) if r.name in trung else _dong_xep(r, nc) for r in dong], "hom_nay": str(hn),
		"dong_khac": [{"nghi_ca": 1 if r.name in nc else 0, "ngay": str(r.ngay), "nhan_vien": r.nhan_vien, "ten_diem": ten_diem.get(r.diem) or "", "gio_vao": r.gio_vao, "gio_ra": r.gio_ra,
			"trang_thai": r.trang_thai, "phat_sinh": int(r.phat_sinh or 0), "nghi_giua": int(r.nghi_giua or 0)} for r in khac],
		# Số cần là của cả điểm: chỉ trả khi người xem thấy đủ mọi bộ phận ở điểm này, không thì so ra thiếu oan (Codex #933).
		"can_gio": {str(g): diem_cd.get("can_%d" % g) if tat_ca and (pv[0] or diem in pv[2]) else None for g in MOC_CAN},
		"dong_truoc": [_dong_xep(r, nc) for r in truoc], "du_gio": 1 if pv[0] or set(ds_xem) <= set(pv[1]) else 0,
		"mau": [] if tat_ca else mau_cho_man(_mau_tho(), diem, bo_phan), **lich_tu_chay.cho_xep_lich(cd, ds_xem, ds_bp, bd, diem, pv)}


def _chu_trung(ds, diem, ten_diem, pv):
	"""Các ca cùng giờ người đó cũng đăng ký. Ca ở điểm ngoài phạm vi người xem thì không nói là ca nào."""
	ra = []
	for r in ds:
		chu = "%s %s - %s" % (r["ten_ca"] or "ca", r["gio_vao"], r["gio_ra"]) + (" ở " + (ten_diem.get(r["diem"]) or "điểm khác") if r["diem"] and r["diem"] != diem else "")
		chu = chu if _trong_pham_vi(r, pv) else "ca ở điểm khác"
		if chu not in ra:
			ra.append(chu)
	return ", ".join(ra)


def _nhan_vien_bp(bo_phan, chi_nv=None):
	from vagabond import ho_so_nhan_su as hs_m
	loc = {"bo_phan": bo_phan, "nhan_vien": ["is", "set"]}
	if chi_nv is not None:
		loc["nhan_vien"] = ["in", list(chi_nv) or [""]]
	hs = frappe.get_all(hs_m.DT, filters=loc, fields=["nhan_vien", "ho_ten", "loai_nv"], limit_page_length=0)
	con = {e.name for e in frappe.get_all("Employee", filters={"name": ["in", [h.nhan_vien for h in hs] or [""]], "status": "Active"},
		fields=["name"], limit_page_length=0)}
	# #762: một nhân viên nối nhiều hồ sơ cùng bộ phận chỉ hiện một dòng; trả kèm bộ phận cho chip Tất cả.
	da, ra = set(), []
	for h in hs:
		if h.nhan_vien in con and h.nhan_vien not in da:
			da.add(h.nhan_vien)
			ra.append({"nhan_vien": h.nhan_vien, "ho_ten": h.ho_ten, "loai_nv": h.loai_nv or "", "bo_phan": bo_phan})
	return ra


def trung_gio(r_moi, ds_cu):
	"""THUẦN: dòng lịch mới có trùng giờ với dòng đã có của cùng người không."""
	a, b = khung_ca(r_moi["ngay"], r_moi["gio_vao"], r_moi["gio_ra"])
	for r in ds_cu:
		if r.get("nhan_vien") != r_moi["nhan_vien"] or r.get("trang_thai") in (HUY, DANG_KY) or r.get("ma") == r_moi.get("ma"):
			continue
		c, d = khung_ca(r["ngay"], r["gio_vao"], r["gio_ra"])
		if a and c and a < d and c < b:
			return r
	return None


def dang_ky_con_cho(ds_dk, ds_lich):
	"""THUẦN (v1363): các đăng ký còn chờ quản lý. Người đó đã có ca trong lịch cùng giờ thì đăng ký hết chờ, không
	xoá: quản lý bỏ ca đã xếp thì đăng ký hiện lại để chọn ca kia."""
	return [r for r in ds_dk if not trung_gio(r, ds_lich)]


def dang_ky_trung(ds_dk):
	"""THUẦN (v1363): {mã: [các đăng ký khác của cùng người trùng giờ với nó]}. Chỉ nhận được một ca trong nhóm này."""
	ra = {}
	for r in ds_dk:
		cung = [x for x in ds_dk if trung_gio(r, [dict(x, trang_thai="")])]
		if cung:
			ra[r["ma"]] = cung
	return ra


def lua_chon_dang_ky(cd, bo_phan):
	"""THUẦN: các ca một người đăng ký được: ca đang dùng áp cho bộ phận của người đó, mỗi điểm
	làm của ca một lựa chọn. Khoá "ma_ca|ma_diem"."""
	diem_dung = [d for d in cd["diem"] if d.get("hoat_dong")]
	ten_diem = {d["ma"]: d["ten"] for d in diem_dung}
	ra = []
	for c in cd["ca"]:
		if not c.get("hoat_dong") or (c.get("bo_phan") and bo_phan not in c["bo_phan"]):
			continue
		if c.get("diem"):
			# Codex #640: ca chỉ áp ở vài điểm mà các điểm đó đều đã tắt thì không đăng ký được (trước đây
			# rơi thành "không điểm" và Xếp lịch ở điểm khác không thấy để nhận).
			ds_diem = [m for m in c["diem"] if m in ten_diem]
		else:
			ds_diem = [d["ma"] for d in diem_dung] or [""]
		for m in ds_diem:
			ra.append({"k": "%s|%s" % (c["ma"], m), "ca": c["ma"], "diem": m, "ten": c["ten"], "gio": "%s - %s" % (c["vao"], c["ra"]),
				"vao": c["vao"], "ra": c["ra"], "ten_diem": ten_diem.get(m, "")})
	return ra


def bo_chon_da_giu(chon, giu):
	"""THUẦN: bỏ khỏi danh sách gửi các ca đã đăng ký mà nay qua hạn (máy chủ giữ nguyên chúng).
	giu: khoá "ngay#ca|diem". Ca qua hạn KHÔNG có trong giu vẫn để lại cho kiem_dang_ky chặn."""
	if not isinstance(chon, list):
		return chon
	g = set(giu or [])
	return [x for x in chon if not (isinstance(x, dict) and "%s#%s" % (x.get("ngay"), x.get("k")) in g)]


def kiem_dang_ky(chon, tuan_bd, hom_nay, truoc_ngay, lua_chon, lich_co, nghi):
	"""THUẦN: danh sách ca một người đăng ký cho một tuần. chon: [{ngay, k}]; lich_co: các dòng lịch
	đã xếp của người đó (Nháp, Đã gửi, Chờ duyệt); nghi: tập ngày đã được duyệt nghỉ.
	v1363: các ca đăng ký được trùng giờ NHAU (là nguyện vọng, quản lý chọn một); chỉ chặn trùng với lịch đã xếp.
	Trả (lỗi, [{ngay, k, ca, diem, vao, ra, ...}])."""
	if not isinstance(chon, list) or len(chon) > max(30, 7 * len(lua_chon)):
		return "Danh sách đăng ký không đúng.", None
	lc = {x["k"]: x for x in lua_chon}
	bd, kt = ngay(tuan_bd), ngay(tuan_bd) + datetime.timedelta(days=6)
	som_nhat = ngay(hom_nay) + datetime.timedelta(days=int(truoc_ngay or 0))
	ra, da = [], set()
	for x in chon:
		d = ngay((x or {}).get("ngay"))
		o = lc.get((x or {}).get("k"))
		if not d or not o:
			return "Ca đăng ký không còn trong danh sách. Mở lại màn rồi chọn lại.", None
		if not bd <= d <= kt:
			return "Chỉ đăng ký trong tuần đang xem.", None
		if d < som_nhat:
			return ("Ngày %s đã qua hạn đăng ký. Cần đăng ký trước ít nhất %d ngày." % (d.strftime("%d/%m"), int(truoc_ngay or 0))
				if truoc_ngay else "Ngày %s đã qua." % d.strftime("%d/%m")), None
		if (str(d), o["k"]) in da:
			continue
		if str(d) in nghi:
			return "Ngày %s bạn đã được duyệt nghỉ hoặc đã báo không làm được." % d.strftime("%d/%m"), None
		moi = {"ngay": str(d), "gio_vao": o["vao"], "gio_ra": o["ra"], "nhan_vien": "toi", "ma": "moi-%d" % len(ra)}
		t = trung_gio(moi, [dict(y, nhan_vien="toi") for y in lich_co])
		if t:
			return "Ngày %s: %s %s trùng giờ với %s %s - %s." % (d.strftime("%d/%m"), o["ten"], o["gio"], t.get("ten_ca") or "ca", t["gio_vao"], t["gio_ra"]), None
		da.add((str(d), o["k"]))
		ra.append(dict(o, ngay=str(d), ma="moi-%d" % len(ra)))
	return "", ra


@frappe.whitelist(methods=["POST"])
def xep_them(ngay_ca=None, ca=None, nhan_vien=None, diem=None):
	"""Thêm một người vào một ca (dòng Nháp). Kiểm phạm vi, trùng giờ, đang nghỉ.
	#762: từ chip Tất cả có thể chọn người mọi bộ phận, nên kiểm thêm ca riêng của bộ phận chỉ nhận
	người bộ phận đó và ca chỉ áp ở vài điểm thì đúng điểm đang xếp (ca riêng không thành ca chung)."""
	_kiem_quan_ly("xep_lich")
	from vagabond import ho_so_nhan_su as hs_m
	c = next((x for x in _cd()["ca"] if x["ma"] == ca), None)
	bp = frappe.db.get_value(hs_m.DT, {"nhan_vien": nhan_vien}, "bo_phan") if nhan_vien else None
	loi = ca_nhan_duoc(c, bp, diem)
	if loi:
		frappe.throw(loi)
	return _xep_them(ngay_ca, ca, nhan_vien, diem)


def ca_nhan_duoc(c, bo_phan, diem):
	"""THUẦN (#762): lý do ca không nhận được người của bộ phận này ở điểm này; rỗng là được.
	Thiếu ca để _xep_them báo như cũ."""
	if not c:
		return ""
	if c.get("bo_phan") and bo_phan not in c["bo_phan"]:
		return "%s chỉ dành cho bộ phận khác. Chọn người đúng bộ phận của ca." % (c.get("ten") or "Ca này")
	if c.get("diem") and diem and diem not in c["diem"]:
		return "%s không áp ở điểm này." % (c.get("ten") or "Ca này")
	return ""


def dong_moi(d, hs, c, diem, trang_thai):
	"""Ghi một dòng lịch của một người theo một ca. Nguồn duy nhất dựng dòng từ khai báo ca (xếp, đăng ký, tự nhận)."""
	doc = frappe.get_doc({"doctype": DT_LICH, "ngay": d, "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": hs.bo_phan,
		"diem": diem or "", "ca": c["ma"], "ten_ca": c["ten"], "gio_vao": c["vao"], "gio_ra": c["ra"], "nghi_giua": c["nghi_giua"],
		"cho_muon": c["cho_muon"], "cho_som": c["cho_som"], "can_ra": c["can_ra"], "he_so": c["he_so"],
		"loai_nv": hs.loai_nv or "", "trang_thai": trang_thai, "ban_luu": 0})
	doc.flags.vgb_cc = True
	doc.insert(ignore_permissions=True)
	return doc


def _xep_them(ngay_ca, ca, nhan_vien, diem, bo_ban=False):
	"""bo_ban: xếp hàng loạt (chép tuần trước, theo mẫu) thì bỏ qua ngày người đó báo không làm được; xếp tay từng ca thì vẫn được."""
	cd = _cd()
	c = next((x for x in cd["ca"] if x["ma"] == ca), None)
	d = ngay(ngay_ca)
	if not c or not d:
		frappe.throw("Không thấy ca hoặc ngày.")
	from vagabond import ho_so_nhan_su as hs_m
	hs = frappe.db.get_value(hs_m.DT, {"nhan_vien": nhan_vien}, ["nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True)
	if not hs or frappe.db.get_value("Employee", nhan_vien, "status") != "Active":
		frappe.throw("Không thấy nhân viên đang làm.")
	if not _trong_pham_vi({"bo_phan": hs.bo_phan, "diem": diem}, quan_ly_cua(chuc="xep_lich")):
		frappe.throw("Bạn không xếp lịch cho người này.", frappe.PermissionError)
	if diem and diem not in [x["ma"] for x in cd["diem"]]:
		frappe.throw("Không thấy điểm làm.")
	frappe.db.sql("select name from `tabEmployee` where name=%s for update", nhan_vien)
	cu = [dict(r, ma=r.name) for r in dong_lich({"nhan_vien": nhan_vien, "ngay": ["between", [d - datetime.timedelta(days=1),
		d + datetime.timedelta(days=1)]], "trang_thai": ["!=", HUY]})]
	moi = {"ngay": str(d), "gio_vao": c["vao"], "gio_ra": c["ra"], "nhan_vien": nhan_vien}
	t = trung_gio(moi, cu)
	if t:
		frappe.throw("%s đã có %s %s - %s cùng giờ." % (hs.ho_ten, t.get("ten_ca") or "ca", t["gio_vao"], t["gio_ra"]))
	from vagabond import yeu_cau_ns as yc
	if yc.nghi_trong(d, d, [nhan_vien]).get(nhan_vien):
		frappe.throw("%s đã được duyệt nghỉ ngày này." % hs.ho_ten)
	if bo_ban:
		from vagabond import de_xuat_lich
		if de_xuat_lich.ban_trong(d, d, [nhan_vien]):
			frappe.throw("%s báo không làm được ngày này." % hs.ho_ten)
	doc = dong_moi(d, hs, c, diem, NHAP)
	return {"ma": doc.name}


@frappe.whitelist(methods=["POST"])
def xep_bo(ma=None):
	"""Bỏ một người khỏi ca: dòng Nháp thì xoá; dòng Đã gửi chưa chấm thì huỷ (báo lại khi gửi
	lịch); dòng đã chấm thì không bỏ được (sửa giờ ở Bảng chấm công)."""
	_kiem_quan_ly("xep_lich")
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_LICH, (ma,)):
		frappe.throw("Không thấy dòng lịch.")
	r = frappe.get_doc(DT_LICH, ma)
	if not _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, quan_ly_cua(chuc="xep_lich")):
		frappe.throw("Bạn không sửa lịch của người này.", frappe.PermissionError)
	if r.vao_luc or r.ra_luc:
		frappe.throw("Ca này đã có giờ chấm nên không bỏ được. Sửa giờ ở Bảng chấm công.")
	if r.trang_thai in (NHAP, DANG_KY):
		frappe.delete_doc(DT_LICH, ma, ignore_permissions=True, force=True)
		return {"ok": 1, "xoa": 1}
	r.trang_thai = HUY
	r.flags.vgb_cc = True
	r.save(ignore_permissions=True)
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def xep_doi(ma=None, ca=None, nhan_vien=None):
	"""v950: đổi một ca đã xếp sang ca khác hoặc cho người khác, giữ ngày và điểm. Bỏ dòng cũ rồi thêm
	dòng mới (Nháp) trong cùng một lượt: thêm không được thì lùi lại, dòng cũ còn nguyên."""
	_kiem_quan_ly("xep_lich")
	r = frappe.db.get_value(DT_LICH, ma, ["ngay", "ca", "nhan_vien", "diem", "trang_thai", "phat_sinh"], as_dict=True, for_update=True) if ma else None
	if not r or r.trang_thai == HUY:
		frappe.throw("Không thấy dòng lịch. Mở lại màn rồi làm lại.")
	if r.trang_thai not in (NHAP, DA_GUI) or r.phat_sinh:
		frappe.throw("Chỉ đổi được ca đã xếp. Đăng ký thì nhận vào lịch trước.")
	ca_moi, nv_moi = ca or r.ca, nhan_vien or r.nhan_vien
	if (ca_moi, nv_moi) == (r.ca, r.nhan_vien):
		frappe.throw("Chọn ca khác hoặc người khác để đổi.")
	frappe.db.savepoint("vgb_xep_doi")
	try:
		xep_bo(ma)
		return xep_them(str(r.ngay), ca_moi, nv_moi, r.diem)
	except Exception:
		frappe.db.rollback(save_point="vgb_xep_doi")
		raise


@frappe.whitelist(methods=["POST"])
def chep_tuan_truoc(tuan=None, diem=None, bo_phan=None, tat_ca=None):
	"""Chép lịch tuần trước sang tuần này thành Nháp. Ngày đã có người trong cùng ca thì bỏ qua,
	trùng giờ hoặc đang nghỉ thì bỏ qua (đếm lại cho quản lý biết)."""
	_kiem_quan_ly("xep_lich")
	ds_bp = _bp_ghi(quan_ly_cua(chuc="xep_lich"), diem, bo_phan, tat_ca)
	bd = dau_tuan(ngay(tuan) or _hom_nay())
	truoc = dong_lich({"ngay": ["between", [bd - datetime.timedelta(days=7), bd - datetime.timedelta(days=1)]],
		"bo_phan": ["in", ds_bp], "trang_thai": ["in", [NHAP, DA_GUI]], "phat_sinh": 0})
	truoc = [r for r in truoc if not diem or r.diem == diem]
	da, bo = 0, 0
	for r in truoc:
		if not r.ca:
			continue
		try:
			_xep_them(str(ngay(r.ngay) + datetime.timedelta(days=7)), r.ca, r.nhan_vien, r.diem, bo_ban=True)
			da += 1
		except (frappe.ValidationError, frappe.PermissionError):
			# Người đã chuyển sang bộ phận ngoài phạm vi cũng chỉ bỏ qua, không làm hỏng cả lượt.
			frappe.clear_messages()
			bo += 1
	return {"da": da, "bo": bo}


# ---------- Mẫu lịch (v712)
def _mau_tho():
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='mau_lich'", DT_CD)
	try:
		ds = json.loads(r[0][0]) if r and r[0][0] else []
	except ValueError:
		ds = []
	return ds if isinstance(ds, list) else []


def _ghi_mau(ds):
	frappe.db.set_single_value(DT_CD, "mau_lich", json.dumps(ds, ensure_ascii=False))


def _khoa_mau():
	# Khoá theo tên như cài đặt chấm công: hai người lưu mẫu cùng lúc thì người sau đọc danh
	# sách SAU khoá, không ghi đè mẫu người trước vừa lưu.
	if not frappe.db.sql("select get_lock('vgb_mau_lich', 10)")[0][0]:
		frappe.throw("Đang có người lưu mẫu lịch. Đợi vài giây rồi bấm lại.")


def _can_bo_phan(bo_phan):
	"""#762: thao tác cả tuần phải rõ phạm vi: một bộ phận, hoặc cờ Tất cả (xem _bp_ghi)."""
	if not bo_phan:
		frappe.throw("Chọn một bộ phận hoặc Tất cả trước khi làm cho cả tuần.")


def _kiem_pham_vi_xep(diem, bo_phan):
	pv = quan_ly_cua(chuc="xep_lich")
	if not bo_phan:
		frappe.throw("Chọn bộ phận trước.")
	if diem and diem not in [d["ma"] for d in _cd()["diem"]]:
		frappe.throw("Không thấy điểm làm.")
	if not pv[0] and bo_phan not in pv[1] and diem not in pv[2]:
		frappe.throw("Bạn không xếp lịch cho bộ phận này.", frappe.PermissionError)
	return pv


@frappe.whitelist(methods=["POST"])
def luu_mau_lich(ten=None, tuan=None, diem=None, bo_phan=None):
	"""Lưu lịch tuần đang xem thành mẫu của điểm làm và bộ phận này. Trùng tên thì thay mẫu cũ."""
	_kiem_quan_ly("xep_lich")
	_kiem_pham_vi_xep(diem, bo_phan)
	bd = dau_tuan(ngay(tuan) or _hom_nay())
	dong = dong_lich({"ngay": ["between", [bd, bd + datetime.timedelta(days=6)]], "bo_phan": bo_phan,
		"trang_thai": ["in", [NHAP, DA_GUI]], "phat_sinh": 0})
	dong = [dict(r) for r in dong if not diem or r.diem == diem or not r.diem]
	loi, mau = lam_mau(ten, dong, bd)
	if loi:
		frappe.throw(loi)
	mau.update(ma=frappe.generate_hash(length=10), luu_luc=str(_bay_gio())[:19], luu_boi=frappe.session.user)
	_khoa_mau()
	try:
		loi, ds, thay = them_mau(_mau_tho(), mau, diem or "", bo_phan)
		if loi:
			frappe.throw(loi)
		_ghi_mau(ds)
	finally:
		frappe.db.sql("select release_lock('vgb_mau_lich')")
	return {"ok": 1, "thay": thay, "so_ca": len(mau["dong"]), "mau": mau_cho_man(ds, diem or "", bo_phan)}


@frappe.whitelist(methods=["POST"])
def xoa_mau_lich(ma=None, diem=None, bo_phan=None):
	_kiem_quan_ly("xep_lich")
	_kiem_pham_vi_xep(diem, bo_phan)
	_khoa_mau()
	try:
		ds = _mau_tho()
		con = [m for m in ds if not (m.get("ma") == ma and m.get("diem") == (diem or "") and m.get("bo_phan") == bo_phan)]
		if len(con) == len(ds):
			frappe.throw("Không thấy mẫu này. Mở lại màn Xếp lịch.")
		_ghi_mau(con)
	finally:
		frappe.db.sql("select release_lock('vgb_mau_lich')")
	return {"ok": 1, "mau": mau_cho_man(con, diem or "", bo_phan)}


@frappe.whitelist(methods=["POST"])
def xep_theo_mau(mau=None, tuan=None, diem=None, bo_phan=None):
	"""Xếp cả tuần theo một mẫu đã lưu: chỉ tạo dòng Nháp. Người đã có ca cùng giờ (kể cả do lần
	xếp trước), đã được duyệt nghỉ, đã nghỉ việc hoặc ngoài phạm vi thì bỏ qua và kể lại."""
	_kiem_quan_ly("xep_lich")
	_kiem_pham_vi_xep(diem, bo_phan)
	m = next((x for x in _mau_tho() if x.get("ma") == mau and x.get("diem") == (diem or "") and x.get("bo_phan") == bo_phan), None)
	if not m:
		frappe.throw("Không thấy mẫu này. Mở lại màn Xếp lịch.")
	return _xep_theo_mau(m, dau_tuan(ngay(tuan) or _hom_nay()), diem)


def _xep_theo_mau(m, bd, diem):
	da, bo, ly_do = 0, 0, []
	for d, ca, nv in dong_tu_mau(m, bd):
		try:
			_xep_them(str(d), ca, nv, diem, bo_ban=True)
			da += 1
		except (frappe.ValidationError, frappe.PermissionError) as e:
			frappe.clear_messages()
			bo += 1
			if len(ly_do) < 30:
				ly_do.append("%s: %s" % (d.strftime("%d/%m"), str(e)))
	return {"da": da, "bo": bo, "ly_do": ly_do}


@frappe.whitelist(methods=["POST"])
def gui_lich(tuan=None, diem=None, bo_phan=None, tat_ca=None):
	"""Gửi lịch cả tuần: dòng Nháp thành Đã gửi; nhân viên thấy trong Lịch làm việc.
	tat_ca=1: gửi cho mọi bộ phận đang xem ở điểm đang chọn."""
	_kiem_quan_ly("xep_lich")
	pv = quan_ly_cua(chuc="xep_lich")
	ds_bp = _bp_ghi(pv, diem, bo_phan, tat_ca)
	bd = dau_tuan(ngay(tuan) or _hom_nay())
	ds = dong_lich({"ngay": ["between", [bd, bd + datetime.timedelta(days=6)]], "bo_phan": ["in", ds_bp], "trang_thai": NHAP})
	return {"so": gui_dong([r for r in ds if not (diem and r.diem and r.diem != diem) and _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, pv)])}


# ---------- Đăng ký ca (v706)

def _dk_cho(ds):
	"""Các dòng Đăng ký (kèm khoá ma) còn chờ, đối chiếu lịch của chính những người đó ở mọi điểm, mọi bộ phận."""
	if not ds:
		return []
	mot = datetime.timedelta(days=1)
	lich = dong_lich({"nhan_vien": ["in", sorted({r.nhan_vien for r in ds})], "trang_thai": ["in", [NHAP, DA_GUI, CHO_DUYET]],
		"ngay": ["between", [min(ngay(r.ngay) for r in ds) - mot, max(ngay(r.ngay) for r in ds) + mot]]})
	return dang_ky_con_cho([dict(r, ma=r.name) for r in ds], [dict(r, ma=r.name) for r in lich])


def _dong_dk(hs, bd, kt):
	return dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [bd, kt]], "trang_thai": DANG_KY})


@frappe.whitelist()
def dang_ky_xem(tuan=None):
	"""Màn Đăng ký ca: các ngày trong tuần, ca chọn được, ca đã đăng ký và ca đã có trong lịch."""
	hs = toi()
	if not hs:
		return {"co_ho_so": 0}
	cd = _cd()
	hn = _hom_nay()
	bd = dau_tuan(ngay(tuan) or (hn + datetime.timedelta(days=7)))
	kt = bd + datetime.timedelta(days=6)
	lich = dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [bd, kt]], "trang_thai": ["in", [NHAP, DA_GUI, CHO_DUYET]]})
	from vagabond import yeu_cau_ns as yc
	nghi = set(yc.nghi_trong(bd, kt, [hs.nhan_vien]).get(hs.nhan_vien) or [])
	som = hn + datetime.timedelta(days=int(cd["dang_ky_truoc_ngay"] or 0))
	dk = _dong_dk(hs, bd, kt)
	cho = {r["ma"] for r in _dk_cho(dk)}
	from vagabond import de_xuat_lich, tu_lo_lich
	bao = de_xuat_lich.ban_tuan(bd, [hs.nhan_vien])
	ban = set(bao.get(hs.nhan_vien) or [])
	# Cùng một phép đọc với đường nhận ca, có cờ ca đã duyệt nghỉ, để màn và máy chủ không tính giờ khác nhau (Codex #938).
	quanh = tu_lo_lich._lich([hs.nhan_vien], bd, kt)[hs.nhan_vien]
	lc = lua_chon_dang_ky(cd, hs.bo_phan)
	return {"co_ho_so": 1, "bat": int(cd["dang_ky_ca"]), "tuan": str(bd), "hom_nay": str(hn), "truoc_ngay": int(cd["dang_ky_truoc_ngay"] or 0),
		"lua_chon": lc, "ten_bo_phan": hs.ten_bo_phan or "", **tu_lo_lich.cho_dang_ky(hs, cd, bd, lc, quanh, nghi | ban, som), "da_bao": 1 if hs.nhan_vien in bao else 0,
		"han_ban": ten_ngay(de_xuat_lich.han_ban(bd)), "mo_ban": 1 if hn <= de_xuat_lich.han_ban(bd) else 0,
		"ngay": [{"ngay": str(bd + datetime.timedelta(days=i)), "ten": ten_ngay(bd + datetime.timedelta(days=i), hn),
			"khoa": 1 if bd + datetime.timedelta(days=i) < som else 0, "nghi": 1 if str(bd + datetime.timedelta(days=i)) in nghi else 0, "ban": 1 if str(bd + datetime.timedelta(days=i)) in ban else 0}
			for i in range(7)],
		"da_dk": [{"ma": r.name, "ngay": str(r.ngay), "k": "%s|%s" % (r.ca or "", r.diem or ""), "het_cho": 0 if r.name in cho else 1} for r in dk],
		"lich": [{"ngay": str(r.ngay), "ten_ca": r.ten_ca or "", "gio": "%s - %s" % (r.gio_vao, r.gio_ra), "trang_thai": r.trang_thai}
			for r in lich]}


@frappe.whitelist(methods=["POST"])
def dang_ky_gui(tuan=None, chon=None):
	"""Gửi đăng ký ca cho một tuần: thay toàn bộ đăng ký còn sửa được của tuần đó bằng danh sách mới.
	Ngày đã qua hạn giữ nguyên. Khoá người rồi mới đọc lịch."""
	hs = toi()
	if not hs:
		frappe.throw("Tài khoản này chưa nối với hồ sơ nhân viên.")
	cd = _cd()
	if not cd["dang_ky_ca"]:
		frappe.throw("Đăng ký ca đang tắt. Hỏi người phụ trách bộ phận.")
	from vagabond import tu_lo_lich
	if tu_lo_lich.cai_dat_bp(cd, hs.bo_phan)[0]:
		frappe.throw("Bộ phận của bạn vừa mở tự nhận ca. Mở lại màn Đăng ký ca rồi bấm Nhận ca.")
	chon = json.loads(chon) if isinstance(chon, str) else (chon or [])
	hn = _hom_nay()
	bd = dau_tuan(ngay(tuan) or hn)
	kt = bd + datetime.timedelta(days=6)
	frappe.db.sql("select name from `tabEmployee` where name=%s for update", hs.nhan_vien)
	lich = [dict(r, ma=r.name) for r in dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [bd - datetime.timedelta(days=1),
		kt + datetime.timedelta(days=1)]], "trang_thai": ["in", [NHAP, DA_GUI, CHO_DUYET]]})]
	from vagabond import yeu_cau_ns as yc
	nghi = set(yc.nghi_trong(bd, kt, [hs.nhan_vien]).get(hs.nhan_vien) or [])
	som = hn + datetime.timedelta(days=int(cd["dang_ky_truoc_ngay"] or 0))
	cu = _dong_dk(hs, bd, kt)
	# v1363: đăng ký đã có ca khác cùng giờ cũng giữ nguyên, để quản lý bỏ ca đã xếp thì còn ca kia mà chọn.
	cho = {r["ma"] for r in _dk_cho(cu)}
	giu = [r for r in cu if ngay(r.ngay) < som or r.name not in cho]
	ma_giu = {r.name for r in giu}
	from vagabond import de_xuat_lich
	nghi |= set(de_xuat_lich.ban_trong(bd, kt, [hs.nhan_vien]).get(hs.nhan_vien) or [])
	# Codex #640: màn cũ có thể gửi lại cả ca đã qua hạn (đang khoá, không bỏ chọn được); máy chủ tự giữ.
	chon = bo_chon_da_giu(chon, ["%s#%s|%s" % (r.ngay, r.ca or "", r.diem or "") for r in giu])
	loi, moi = kiem_dang_ky(chon, bd, hn, cd["dang_ky_truoc_ngay"], lua_chon_dang_ky(cd, hs.bo_phan),
		lich + [dict(r, ma=r.name) for r in giu], nghi)
	if loi:
		frappe.throw(loi)
	con = {(str(r.ngay), "%s|%s" % (r.ca or "", r.diem or "")): r for r in cu if r.name not in ma_giu}
	muon = {(x["ngay"], x["k"]) for x in moi}
	xoa = 0
	for key, r in con.items():
		if key not in muon:
			frappe.delete_doc(DT_LICH, r.name, ignore_permissions=True, force=True)
			xoa += 1
	c_theo_ma = {c["ma"]: c for c in cd["ca"]}
	them = 0
	for x in moi:
		if (x["ngay"], x["k"]) in con:
			continue
		c = c_theo_ma[x["ca"]]
		dong_moi(x["ngay"], hs, c, x["diem"], DANG_KY)
		them += 1
	return {"them": them, "xoa": xoa, "so": len(moi) + sum(1 for r in giu if r.name in cho)}


def so_dang_ky_cho(vai=None):
	"""Số ca nhân viên đã đăng ký từ hôm nay, trong phạm vi Xếp lịch của người xem (số trên ô Xếp lịch)."""
	pv = quan_ly_cua(vai, chuc="xep_lich")
	ds = dong_lich({"ngay": [">=", _hom_nay()], "trang_thai": DANG_KY})
	return len(_dk_cho([r for r in ds if _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, pv)]))


class ConChonCa(frappe.ValidationError):
	"""Người này còn đăng ký ca khác cùng giờ: người phụ trách chọn, Nhận hết không chọn thay."""


def _nhan_mot(ma, pv, nhan_het=False):
	if not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_LICH, (ma,)):
		frappe.throw("Không thấy đăng ký này.")
	r = frappe.get_doc(DT_LICH, ma)
	if r.trang_thai != DANG_KY:
		frappe.throw("Đăng ký này đã được xử lý.")
	if not _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, pv):
		frappe.throw("Bạn không xếp lịch cho người này.", frappe.PermissionError)
	frappe.db.sql("select name from `tabEmployee` where name=%s for update", r.nhan_vien)
	d = ngay(r.ngay)
	cu = [dict(x, ma=x.name) for x in dong_lich({"nhan_vien": r.nhan_vien, "ngay": ["between", [d - datetime.timedelta(days=1),
		d + datetime.timedelta(days=1)]], "trang_thai": ["in", [NHAP, DA_GUI, CHO_DUYET]]})]
	t = trung_gio({"ngay": str(d), "gio_vao": r.gio_vao, "gio_ra": r.gio_ra, "nhan_vien": r.nhan_vien, "ma": r.name}, cu)
	if t:
		frappe.throw("%s đã có %s %s - %s cùng giờ." % (r.ho_ten, t.get("ten_ca") or "ca", t["gio_vao"], t["gio_ra"]))
	from vagabond import yeu_cau_ns as yc
	if yc.nghi_trong(d, d, [r.nhan_vien]).get(r.nhan_vien):
		frappe.throw("%s đã được duyệt nghỉ ngày này." % r.ho_ten)
	if nhan_het and ma in dang_ky_trung(_dk_cho(dong_lich({"nhan_vien": r.nhan_vien, "ngay": ["between", [d - datetime.timedelta(days=1),
			d + datetime.timedelta(days=1)]], "trang_thai": DANG_KY}))):
		frappe.throw("%s đăng ký nhiều ca cùng giờ. Chọn một ca rồi bấm Nhận." % r.ho_ten, ConChonCa)
	frappe.db.set_value(DT_LICH, ma, "trang_thai", NHAP)


@frappe.whitelist(methods=["POST"])
def xep_nhan(ma=None):
	"""Nhận một ca nhân viên đăng ký vào lịch (thành Nháp, gửi cùng Gửi lịch cả tuần)."""
	_kiem_quan_ly("xep_lich")
	_nhan_mot(ma, quan_ly_cua(chuc="xep_lich"))
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def xep_nhan_het(tuan=None, diem=None, bo_phan=None, tat_ca=None):
	"""Nhận mọi đăng ký của tuần đang xem; trùng giờ hoặc đang nghỉ thì bỏ qua và đếm lại. v1363: một người đăng ký
	nhiều ca trùng giờ thì để lại cho người phụ trách chọn (chon)."""
	_kiem_quan_ly("xep_lich")
	pv = quan_ly_cua(chuc="xep_lich")
	ds_bp = _bp_ghi(pv, diem, bo_phan, tat_ca)
	bd = dau_tuan(ngay(tuan) or _hom_nay())
	ds = dong_lich({"ngay": ["between", [bd, bd + datetime.timedelta(days=6)]], "bo_phan": ["in", ds_bp], "trang_thai": DANG_KY})
	con = {r["ma"] for r in _dk_cho(ds)}
	da, bo, chon = 0, 0, 0
	for r in ds:
		if r.name not in con or (diem and r.diem and r.diem != diem):
			continue
		try:
			_nhan_mot(r.name, pv, nhan_het=True)
			da += 1
		except ConChonCa:
			frappe.clear_messages()
			chon += 1
		except (frappe.ValidationError, frappe.PermissionError):
			# Người đã chuyển sang bộ phận ngoài phạm vi cũng chỉ bỏ qua, không làm hỏng cả lượt.
			frappe.clear_messages()
			bo += 1
	return {"da": da, "bo": bo, "chon": chon}


# ---------- Bảng chấm công

@frappe.whitelist()
def bang_cong(che_do="hom_nay", ngay_xem=None, thang=None, diem=None):
	_kiem_quan_ly("bang_cong")
	return _them_loc(lam_bang_cong(che_do, ngay_xem, thang, diem=diem))


def _them_loc(kq):
	"""v1305: hai thứ hàng lọc của màn cần mà bảng công không có: loại nhân viên (hồ sơ nhân sự) và tên bộ phận."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.onboard import _ten_bp
	dong = kq.get("dong") or kq.get("nguoi") or []
	loai = {h.nhan_vien: h.loai_nv or "" for h in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", sorted({x["nhan_vien"] for x in dong}) or [""]]},
		fields=["nhan_vien", "loai_nv"], limit_page_length=0)}
	for x in dong:
		x["loai_nv"] = loai.get(x["nhan_vien"], "")
	kq["ten_bp"] = {b: _ten_bp(b) for b in sorted({x.get("bo_phan") or "" for x in dong}) if b}
	return kq


# v1300: ca chưa ghi chi nhánh nào (người phụ trách không để sót khi lọc từng chi nhánh).
DIEM_TRONG = "_trong"


def ds_chi_nhanh(co, diem_cd, pv, dang=""):
	"""THUẦN v1300: các chi nhánh để lọc Bảng chấm công. co: chi nhánh của những ca người xem ĐÃ được thấy
	(rỗng là ca chưa ghi chi nhánh). Người xem cả tiệm thấy mọi chi nhánh đang dùng; người khác chỉ thấy
	chi nhánh mình phụ trách và chi nhánh có ca trong phạm vi. dang: bộ lọc đang chọn (bo_loc_thuan), chi
	nhánh đang chọn mà kỳ này không có ca, kể cả đã xoá, vẫn nằm trong hàng để bỏ chọn được."""
	co, chon = {d or DIEM_TRONG for d in co}, set(bo_loc_thuan.tri(dang)[1])
	ra = [{"ma": d["ma"], "ten": d.get("ten") or "Chi nhánh chưa đặt tên"} for d in diem_cd or []
		if d["ma"] in co | chon or (d.get("hoat_dong") and (pv[0] or d["ma"] in pv[2]))]
	ra += [{"ma": m, "ten": "Chi nhánh đã xoá"} for m in sorted((co | chon) - {x["ma"] for x in ra} - {DIEM_TRONG})]
	return ra + ([{"ma": DIEM_TRONG, "ten": "Chưa ghi chi nhánh"}] if DIEM_TRONG in co | chon else [])


def lam_bang_cong(che_do, ngay_xem=None, thang=None, chi_ma=None, bay_gio=None, pv=None, diem=None):
	"""pv: phạm vi (tất cả?, bộ phận, điểm); None là phạm vi của người đang xem. Việc nền khoá kỳ
	và tệp tính lương (luong_ky) truyền (True, set(), set()) để đọc cả tiệm.
	diem (v1300): chỉ lấy ca ở các chi nhánh này ("a", "a|b", "!a", đọc bằng bo_loc_thuan). Lọc SAU phạm vi nên chỉ thu hẹp, không bao giờ mở thêm;
	tệp tính lương không truyền ô này."""
	pv = quan_ly_cua(chuc="bang_cong") if pv is None else pv
	cd = _cd()
	bg = luc(bay_gio) or _bay_gio()
	hn = bg.date()
	if che_do == "thang":
		d0 = thang_xem(thang, hn)
		if not d0:
			frappe.throw("Tháng phải dạng 2026-11 và không sau tháng này.")
		d1 = cuoi_thang(d0)
	elif che_do == "tuan":
		d0 = dau_tuan(ngay(ngay_xem) or hn)
		d1 = d0 + datetime.timedelta(days=6)
	else:
		d0 = d1 = ngay(ngay_xem) or hn
	ds = dong_lich({"ngay": ["between", [d0, d1]], "trang_thai": ["in", [DA_GUI, CHO_DUYET]]}, chi_ma)
	ds = [r for r in ds if _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, pv)]
	diem = str(diem or "")
	cn = ds_chi_nhanh([r.diem for r in ds], cd["diem"], pv, diem)
	ten_cn = {d["ma"]: d["ten"] for d in cn}
	# Mã không còn trong Cài đặt vẫn nhận (hàng lọc ghi "Chi nhánh đã xoá", bỏ chọn được); chỉ chặn chuỗi sai dạng.
	if any(not RE_MA.match(x) for x in bo_loc_thuan.tri(diem)[1]):
		frappe.throw("Không có chi nhánh này. Chọn lại chi nhánh trong Lọc.")
	loc_diem = {"ds_diem": cn, "diem": diem, "ten_diem": bo_loc_thuan.chu_loc(diem, ten_cn)}
	tinh = tinh_nhieu(ds, cd, bg)
	ca_nguoi, can_sua = {}, 0
	if diem and che_do in ("tuan", "thang"):
		# Khoá kỳ là khoá cả tháng: số người Cần sửa trong câu hỏi khoá không được co lại theo chi nhánh.
		for r, t in tinh:
			ca_nguoi.setdefault(r.nhan_vien, []).append(t)
		can_sua = sum(1 for x in ca_nguoi.values() if can_xem(tong_hop(x))[1] == "r")
	if diem:
		tinh = [(r, t) for r, t in tinh if bo_loc_thuan.khop_loc(diem, r.diem or DIEM_TRONG)]
	ky = frappe.db.get_value(DT_KY, {"thang": str(d0)[:7]}, ["khoa", "khoa_luc", "khoa_boi", "ban", "tu_dong"], as_dict=True) if che_do == "thang" else None
	if che_do == "hom_nay":
		dong = [_cho_man_dong(r, t, hn) for r, t in tinh]
		thu_tu = {"chua_cham": 0, "quen_ra": 1, "quen_vao": 1, "nghi_khong_phep": 1, "di_muon": 2, "ve_som": 2, "phat_sinh": 3}
		dong.sort(key=lambda x: (thu_tu.get(x["k"], 5), x["ho_ten"]))
		dem = {}
		for x in dong:
			dem[x["k"]] = dem.get(x["k"], 0) + 1
		dem["da_vao"] = sum(1 for x in dong if x["vao"])
		# v823: Ca phát sinh ghi nhận ngay nên mang trạng thái thật (đang làm, xong...); chip "Ca phát sinh"
		# đếm theo cờ của dòng, không theo trạng thái.
		dem["phat_sinh"] = sum(1 for x in dong if x["phat_sinh"])
		return {"che_do": che_do, "ngay": str(d0), "dong": dong, "dem": dem, "sua": 1, "sua_gio": _sua_gio_duoc(),
			"hom_nay": str(hn), "gio_chuan_ps": gio_mot_cong_ps(cd), **loc_diem}
	theo = {}
	for r, t in tinh:
		g = theo.setdefault(r.nhan_vien, {"nhan_vien": r.nhan_vien, "ho_ten": r.ho_ten, "bo_phan": r.bo_phan, "ds": [], "dong": []})
		g["ds"].append(t)
		g["dong"].append(_cho_man_dong(r, t, hn))
	nguoi = []
	chuan = chuan_thang_ps(d0, cd) if che_do == "thang" else None
	nghi = nghi_tuan_ns.cua(list(theo)) if che_do == "thang" else {}
	for g in theo.values():
		# Người có ca ở chi nhánh khác: chuẩn giờ tháng là của cả người, không đem so với phần giờ một chi nhánh.
		mot_phan = bool(diem) and len(ca_nguoi[g["nhan_vien"]]) > len(g["ds"])
		tt = tong_hop(g["ds"], chuan_thang_ps(d0, cd, nghi_tuan_ns.so_ngay(nghi.get(g["nhan_vien"]), str(d0)[:7])) if che_do == "thang" and not mot_phan else None)
		chu, mau = can_xem(tt)
		nguoi.append({"nhan_vien": g["nhan_vien"], "ho_ten": g["ho_ten"], "bo_phan": g["bo_phan"], "tong": tt, "chu": chu, "mau": mau,
			"dong": g["dong"], "mot_phan": 1 if mot_phan else 0})
		if "can_ps_gio" in tt:
			nguoi[-1]["nghi"] = nghi_tuan_ns.cho_man(nghi.get(g["nhan_vien"]), str(d0)[:7], g["dong"], cd)
	nguoi.sort(key=lambda x: ({"r": 0, "y": 1, "g": 2}[x["mau"]], x["ho_ten"] or ""))
	return {"che_do": che_do, "tu": str(d0), "den": str(d1), "nguoi": nguoi, "ky": ky or {}, "ke_toan": 1 if la_ke_toan_gd() else 0,
		"thang": str(d0)[:7], "hom_nay": str(hn), "sua_gio": _sua_gio_duoc(), "gio_chuan_ps": gio_mot_cong_ps(cd), "chuan_ps": chuan,
		"can_sua": can_sua if diem else sum(1 for x in nguoi if x["mau"] == "r"), **loc_diem}


@frappe.whitelist(methods=["POST"])
def sua_gio(ma=None, vao=None, ra=None, ly_do=None, ban_luu=None):
	"""Quản lý sửa giờ một ca (giờ này dùng để tính công khi Cài đặt bật). Phải ghi lý do; lưu
	người sửa. Hết hạn sửa (sau tuần, sau khoá kỳ) thì chặn."""
	_kiem_quan_ly("bang_cong")
	if not str(ly_do or "").strip():
		frappe.throw("Ghi lý do sửa giờ.")
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_LICH, (ma,)):
		frappe.throw("Không thấy ca.")
	r = frappe.get_doc(DT_LICH, ma)
	if not _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, quan_ly_cua(vai_sua_cong(_vai()), chuc="bang_cong")):
		frappe.throw("Bạn không sửa giờ của người này.", frappe.PermissionError)
	if ban_luu not in (None, "") and int(ban_luu) != int(r.ban_luu or 0):
		frappe.throw("Ca này vừa được sửa ở nơi khác. Mở lại rồi sửa tiếp.")
	cd = _cd()
	ky = frappe.db.get_value(DT_KY, {"thang": str(r.ngay)[:7], "khoa": 1}, "khoa_luc")
	if not sua_duoc(r.ngay, _hom_nay(), ky, cd):
		frappe.throw("Đã quá hạn sửa giờ ca này%s." % (" (kỳ công đã khoá)" if ky else ""))
	bd, kt = khung_ca(r.ngay, r.gio_vao, r.gio_ra)
	gt = {}
	for o, v in (("sua_vao", vao), ("sua_ra", ra)):
		if v in (None, ""):
			gt[o] = None
			continue
		dt = gio_sua(bd, v, o == "sua_ra")
		if dt is None:
			frappe.throw("Giờ phải dạng 06:00.")
		gt[o] = dt
	if gt.get("sua_vao") and gt.get("sua_ra") and gt["sua_ra"] <= gt["sua_vao"]:
		frappe.throw("Giờ ra phải sau giờ vào.")
	gt["ly_do_sua"] = str(ly_do).strip()[:300]
	gt["nguoi_sua"] = frappe.session.user
	cu, moi = ghi_nhat_ky_sua(r, gt, "sua")
	doc = _ghi_dong(ma, gt)
	_bao_nv_sua_gio(r, cu, moi, gt["ly_do_sua"])
	return {"ok": 1, "ban_luu": doc.ban_luu}


def ghi_nhat_ky_sua(r, gt, nguon):
	"""v823: thêm vào gt ô nhat_ky_sua một dòng (giờ đang dùng trước khi sửa thành giờ sau khi sửa).
	r: dòng lịch đọc SAU khoá. Mọi đường sửa giờ (Sửa giờ của quản lý, duyệt Bổ sung công) gọi hàm này
	để không đường nào sửa mà không để lại dấu. Trả (giờ cũ, giờ mới) dạng (vào, ra)."""
	from frappe.utils import get_fullname
	cu = gio_dang_dung(r)
	sau = dict(r if isinstance(r, dict) else r.as_dict(), **{k: v for k, v in gt.items() if k in ("sua_vao", "sua_ra")})
	moi = gio_dang_dung(sau)
	gt["nhat_ky_sua"] = them_nhat_ky(nhat_ky_goc(r), muc_nhat_ky(_bay_gio(), frappe.session.user, get_fullname(frappe.session.user),
		cu, moi, gt.get("ly_do_sua") or "", nguon))
	return cu, moi


def tin_sua_gio(r, cu, moi, ly_do):
	"""THUẦN v823: tiêu đề và nội dung thông báo cho nhân viên khi quản lý sửa giờ của họ."""
	d = ngay(r.get("ngay"))
	ten_ngay_ca = "%02d/%02d" % (d.day, d.month) if d else ""
	doi = []
	for nhan, a, b in (("vào", cu[0], moi[0]), ("ra", cu[1], moi[1])):
		if a != b:
			doi.append("giờ %s %s thành %s" % (nhan, a or "trống", b or "trống"))
	than = "Ca %s ngày %s: %s. Lý do: %s" % (r.get("ten_ca") or "", ten_ngay_ca, ", ".join(doi) or "giữ giờ cũ", ly_do or "")
	return "Giờ chấm công của bạn vừa được sửa", than[:240]


def _bao_nv_sua_gio(r, cu, moi, ly_do):
	"""v823: báo nhân viên (chuông app) khi người khác sửa giờ của họ. Không bao giờ làm hỏng lượt sửa."""
	try:
		from vagabond import ho_so_nhan_su as hs_m
		from vagabond import thong_bao
		nguoi = frappe.db.get_value(hs_m.DT, {"nhan_vien": r.get("nhan_vien"), "nguoi_dung": ["is", "set"]}, "nguoi_dung")
		if not nguoi or nguoi == frappe.session.user:
			return
		td, than = tin_sua_gio(r, cu, moi, ly_do)
		frappe.db.after_commit.add(lambda: thong_bao.gui(nguoi, td, than, "/bep/cham-cong", "suagio:%s" % r.get("name")))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cham_cong: báo nhân viên sửa giờ")


@frappe.whitelist()
def chi_tiet_ca(ma=None):
	"""v823: màn Chi tiết ca của Bảng chấm công: giờ máy chấm, giờ đang dùng, giờ công, số công, nhật ký
	sửa giờ và có sửa được không (cùng luật với sua_gio). Chỉ người xem được bảng công của dòng đó."""
	_kiem_quan_ly("bang_cong")
	if not ma or not frappe.db.exists(DT_LICH, ma):
		frappe.throw("Không thấy ca.")
	r = dong_lich({"name": ma}, None)
	r = r[0] if r else None
	if not r or not _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, quan_ly_cua(chuc="bang_cong")):
		frappe.throw("Bạn không xem ca của người này.", frappe.PermissionError)
	cd = _cd()
	bg = _bay_gio()
	t = tinh_nhieu([r], cd, bg)[0][1]
	ky = frappe.db.get_value(DT_KY, {"thang": str(r.ngay)[:7], "khoa": 1}, "khoa_luc")
	quyen = _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, quan_ly_cua(vai_sua_cong(_vai()), chuc="bang_cong"))
	han = sua_duoc(r.ngay, bg.date(), ky, cd)
	ly = "" if quyen and han else ("Tài khoản đang chỉ xem bảng công." if not quyen else
		"Đã quá hạn sửa giờ ca này%s." % (" (kỳ công đã khoá)" if ky else ""))
	nk = nhat_ky_cho_man(frappe.db.get_value(DT_LICH, ma, ["nhat_ky_sua", "ly_do_sua", "nguoi_sua", "sua_vao", "sua_ra"], as_dict=True) or {})
	from frappe.utils import get_fullname
	for x in nk:
		if x.get("nguon") == "cu" and x.get("nguoi"):
			x["ten"] = get_fullname(x["nguoi"])
	vao, ra = gio_dang_dung(r)
	return dict(_cho_man_dong(r, t, bg.date()), vao_dung=vao, ra_dung=ra, nhat_ky=nk, sua_duoc=0 if ly else 1, ly_khong_sua=ly,
		ban_luu=int(r.get("ban_luu") or 0), gio_chuan_ps=gio_mot_cong_ps(cd), ly_do_mau=list(LY_DO_SUA), dung_gio_sua=cd["dung_gio_sua"],
		ps_thang=ps_thang_cua(r.nhan_vien, r.ngay, cd, bg, quan_ly_cua(chuc="bang_cong")) if int(r.get("phat_sinh") or 0) else None)


def ps_thang_cua(nhan_vien, ngay_trong_thang, cd, bg, pv=None):
	"""v869: giờ Ca phát sinh trong tháng của một người so với chuẩn (cùng tong_hop của bảng công tháng).
	None khi tháng chưa có Ca phát sinh. pv: phạm vi người xem (Codex #820: Chi tiết ca của quản lý chỉ
	cộng ca trong phạm vi, như Bảng chấm công); None là đọc đủ tháng (màn Chấm công của chính nhân viên)."""
	d0 = ngay(str(ngay_trong_thang)[:7] + "-01")
	ds = dong_lich({"nhan_vien": nhan_vien, "ngay": ["between", [d0, cuoi_thang(d0)]], "trang_thai": ["in", [DA_GUI, CHO_DUYET]]})
	if pv is not None:
		ds = [r for r in ds if _trong_pham_vi({"bo_phan": r.bo_phan, "diem": r.diem}, pv)]
	tinh = tinh_nhieu(ds, cd, bg)
	nghi = nghi_tuan_ns.so_ngay(nghi_tuan_ns.cua([nhan_vien]).get(nhan_vien), str(d0)[:7])
	chuan = chuan_thang_ps(d0, cd, nghi)
	t = tong_hop([x for _r, x in tinh], chuan)
	chua_co_gio = "gio_ps" not in t
	if chua_co_gio and pv is None:
		# Ca phát sinh đầu tiên của tháng còn đang làm: chưa có giờ nào nhưng người đó vẫn cần biết tháng này cần bao nhiêu.
		t = tong_hop([dict(x, ps=1) if int(r.get("phat_sinh") or 0) and x["k"] == "dang_lam" else x for r, x in tinh], chuan)
	if "gio_ps" not in t:
		return None
	p = {"thang": str(d0)[:7], "gio": t["gio_ps"], "can": t["can_ps_gio"], "thieu": t["thieu_ps_gio"], "gio_thang": t["gio_thang_ps"]}
	if pv is not None:
		return p
	from vagabond import gio_thang
	p = gio_thang.bo_sung(p, tinh, nhan_vien, cd, bg)
	# Không có câu báo (tháng 12/2026 về trước, người làm theo lịch) thì đừng để màn tự ghi "còn thiếu" cả tháng (rà #1287).
	return None if chua_co_gio and not p["cau"] else p


@frappe.whitelist(methods=["POST"])
def khoa_ky(thang=None, mo=0):
	"""Kế toán khoá (hoặc mở lại) kỳ công tháng. Còn dòng cần sửa thì app hỏi lại trước. v794: khoá
	dòng kỳ công rồi mới đọc (bấm hai lần, hai người cùng bấm chỉ ra một bản); khoá mới thì xếp
	gửi tệp tính lương cho Phòng Nhân sự (luong_ky.dat_khoa)."""
	if not la_ke_toan_gd():
		frappe.throw("Chỉ Kế toán và giám đốc khoá kỳ công.", frappe.PermissionError)
	if not thang or not thang_xem(thang, _bay_gio().date()):
		frappe.throw("Tháng phải dạng 2026-11 và không sau tháng này.")
	from vagabond import luong_ky
	kq = luong_ky.dat_khoa(thang, 0 if int(mo or 0) else 1, frappe.session.user)
	return dict(kq, ok=1)


COT_XUAT = (("Mã nhân viên", "ma"), ("Họ tên", "ho_ten"), ("Bộ phận", "bo_phan"), ("Số ca", "so_ca"), ("Công", "cong"),
	("Giờ công", "gio"), ("Đi muộn (lần)", "di_muon"), ("Đi muộn (phút)", "phut_muon"), ("Về sớm (lần)", "ve_som"),
	("Về sớm (phút)", "phut_som"), ("Quên chấm vào", "quen_vao"), ("Quên chấm ra", "quen_ra"), ("Nghỉ phép", "nghi_phep"),
	("Nghỉ không phép", "nghi_khong_phep"), ("Ca phát sinh", "phat_sinh"),
	# v869: Ca phát sinh tính theo giờ tháng: giờ đã làm và giờ cần để đủ ngày công chuẩn.
	("Giờ Ca phát sinh", "gio_ps"), ("Giờ Ca phát sinh cần", "can_ps_gio"),
	("Giờ tăng ca hệ số 1,5", "tc_15"), ("Giờ tăng ca hệ số 2", "tc_20"), ("Giờ tăng ca hệ số 3", "tc_30"))


def ghi_chu_ky(thang, ky, ten_diem="", mot_phan=0, loc="", tuan=None):
	"""THUẦN: dòng đầu tệp bảng công tháng. ten_diem (v1300): tệp chỉ gồm ca ở chi nhánh đang lọc thì ghi rõ,
	để không bị dùng nhầm làm bảng công đủ; mot_phan: số người còn có ca ở chi nhánh khác. loc (v1305): chữ của
	các bộ lọc khác đang áp (chu_bo_loc). tuan: (đầu, cuối) khi xuất một tuần."""
	t = "%s/%s" % (str(thang)[5:7], str(thang)[:4])
	duoi = " Chi nhánh: %s." % ten_diem if ten_diem else ""
	if ten_diem and mot_phan:
		duoi += " %d người còn có ca ở chi nhánh khác, số ở đây chỉ là phần làm tại chi nhánh đang lọc." % mot_phan
	if loc:
		duoi += " Đang lọc: %s. Tệp chỉ gồm người qua bộ lọc, không phải bảng công đủ." % loc
	if tuan:
		return "Bảng công tuần %s tới %s. Số theo tuần để xem, số chốt là bảng công tháng.%s" % (tuan[0], tuan[1], duoi)
	if ky and int(ky.get("khoa") or 0):
		return "Bảng công tháng %s. Đã khoá kỳ.%s" % (t, duoi)
	return "Bảng công tháng %s. Chưa khoá kỳ: số còn có thể đổi, chưa phải số chốt.%s" % (t, duoi)


# v1305: bộ lọc của màn gửi kèm khi xuất, chỉ để GHI CHỮ vào tệp; dòng nào vào tệp do danh sách chi quyết.
TEN_TINH_TRANG = {"da_vao": "Đã vào", "di_muon": "Đi muộn", "chua_cham": "Chưa chấm", "nghi_phep": "Nghỉ phép", "ve_som": "Về sớm", "quen_ra": "Quên chấm ra",
	"phat_sinh": "Ca phát sinh", "nghi_khong_phep": "Nghỉ không phép", "quen_cham": "Quên chấm", "tang_ca": "Tăng ca", "thieu_gio": "Thiếu tiếng"}


def chu_bo_loc(loc, ten_ca=None, ten_bp=None):
	"""THUẦN v1305: chữ của các bộ lọc đang áp cho dòng đầu tệp Excel. loc: {bo_phan, loai, ca, tinh_trang, van_de, ten}
	như màn gửi (bcLocGui). Khoá lạ bỏ qua, mục lạ ghi "mục khác" chứ không chép mã vào tệp."""
	if not isinstance(loc, dict):
		return ""
	ten_bp = ten_bp or (lambda x: x)
	doc = (("bo_phan", "Bộ phận", ten_bp), ("loai", "Loại nhân viên", lambda x: "Chưa ghi loại" if x == "_trong" else x),
		("ca", "Ca", lambda x: "Ca phát sinh" if x == "_ps" else (ten_ca or {}).get(x, "mục khác")),
		("tinh_trang", "Tình trạng", lambda x: TEN_TINH_TRANG.get(x, "mục khác")), ("van_de", "Vấn đề", lambda x: TEN_TINH_TRANG.get(x, "mục khác")))
	ra = []
	for k, nhan, ten in doc:
		ds = bo_loc_thuan.tri(loc.get(k))[1]
		if ds:
			ra.append("%s: %s" % (nhan, bo_loc_thuan.chu_loc(loc.get(k), {x: ten(x) for x in ds})))
	if str(loc.get("ten") or "").strip():
		ra.append("Tên có chữ \"%s\"" % str(loc["ten"]).strip()[:60])
	return "; ".join(ra)


def bang_xuat(nguoi, ma_nv, ghi_chu=None):
	"""THUẦN: các dòng của tệp xuất cho Phòng Nhân sự (không có ảnh, vị trí, lương). ghi_chu: dòng
	đầu tệp (v712: tháng và tình trạng khoá kỳ, để tệp chưa khoá không bị dùng nhầm làm số chốt)."""
	ra = ([[ghi_chu]] if ghi_chu else []) + [[c for c, _k in COT_XUAT]]
	for n in nguoi:
		t = dict(n["tong"], ma=ma_nv.get(n["nhan_vien"]) or n["nhan_vien"], ho_ten=n["ho_ten"], bo_phan=n.get("ten_bo_phan") or n["bo_phan"])
		ra.append([t.get(k, "") for _c, k in COT_XUAT])
	return ra


def duoi_tep_diem(diem):
	"""THUẦN v1300: phần đuôi tên tệp Excel theo chi nhánh đang lọc (mã chi nhánh vốn là chữ không dấu)."""
	tru, ds = bo_loc_thuan.tri(diem)
	return "".join(["-tru" if tru else ""] + ["-" + ("chua-ghi-chi-nhanh" if x == DIEM_TRONG else x) for x in ds])


@frappe.whitelist(methods=["POST"])
def xuat(thang=None, diem=None, chi=None, loc=None, tuan=None):
	"""Xuất bảng công tháng (Excel). v712: ai mở được Bảng chấm công thì xuất được, tệp chỉ gồm
	người trong phạm vi của người đó (lam_bang_cong lọc); Phòng Nhân sự vẫn xuất được như trước.
	diem (v1300): chỉ ca ở chi nhánh đang chọn trên màn, tên tệp và dòng đầu ghi rõ chi nhánh.
	v1305: tuan (ngày bất kỳ trong tuần) thì xuất bảng công tuần. chi: những người đang qua bộ lọc của màn, chỉ thu hẹp
	trong phạm vi đã lọc theo quyền; loc: các bộ lọc đó, để dòng đầu tệp ghi rõ.
	v1352: trang đầu mỗi ngày một cột theo mẫu Phòng Nhân sự, trang sau là số tổng (bang_cong_ngay)."""
	if not (la_ke_toan_gd() or VAI_PNS in _vai()):
		_kiem_quan_ly("bang_cong")
	if tuan and not ngay(tuan):
		frappe.throw("Tuần không đúng. Chọn lại tuần trên màn Bảng chấm công.")
	kq = lam_bang_cong("tuan", ngay_xem=tuan, diem=diem) if tuan else lam_bang_cong("thang", thang=thang, diem=diem)
	from vagabond.bao_cao_ns import loc_theo_chi
	from vagabond.onboard import _ten_bp
	try:
		chi, loc = (json.loads(x) if isinstance(x, str) and x else (None if x == "" else x) for x in (chi, loc))
	except ValueError:
		frappe.throw("Bộ lọc gửi lên không đúng. Tải lại màn rồi xuất lại.")
	chu = chu_bo_loc(loc, ten_bp=_ten_bp)
	loi, kq["nguoi"] = loc_theo_chi(kq["nguoi"], chi, "nhan_vien")
	if loi:
		frappe.throw(loi)
	for n in kq["nguoi"]:
		n["ten_bo_phan"] = _ten_bp(n["bo_phan"]) if n.get("bo_phan") else ""
	ma = {e.name: e.employee_number for e in frappe.get_all("Employee", filters={"name": ["in", [n["nhan_vien"] for n in kq["nguoi"]] or [""]]},
		fields=["name", "employee_number"], limit_page_length=0)}
	import base64
	from vagabond import bang_cong_ngay
	mot_phan = sum(n["mot_phan"] for n in kq["nguoi"])
	ky_chu = tuple(ngay(kq[k]).strftime("%d/%m/%Y") for k in ("tu", "den")) if tuan else None
	x = bang_cong_ngay.lam_tep(kq, bang_xuat(kq["nguoi"], ma), ghi_chu_ky(kq["thang"], kq.get("ky"), kq["ten_diem"], mot_phan, chu, ky_chu),
		du_nguoi=chi is None and not kq["diem"] and quan_ly_cua(chuc="bang_cong")[0])
	return {"ten": "bang-cong-%s%s%s.xlsx" % ("tuan-" + kq["tu"] if tuan else kq["thang"], duoi_tep_diem(kq["diem"]), "-da-loc" if chu or chi is not None else ""),
		"tep": base64.b64encode(x).decode()}


# ---------- việc nền

def xoa_anh_cu(chi_ma=None):
	"""Hằng ngày: xoá ảnh chấm công quá số tháng giữ trong Cài đặt (mặc định 6)."""
	cd = _cd()
	moc = _bay_gio() - datetime.timedelta(days=int(cd["giu_anh_thang"]) * 30)
	loc = {"luc": ["<", moc], "anh": ["is", "set"]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	da = []
	for r in frappe.get_all(DT_LUOT, filters=loc, fields=["name", "anh"], limit_page_length=500):
		try:
			for f in frappe.get_all("File", filters={"attached_to_doctype": DT_LUOT, "attached_to_name": r.name}, pluck="name"):
				frappe.delete_doc("File", f, ignore_permissions=True, force=True)
			frappe.db.set_value(DT_LUOT, r.name, "anh", None, update_modified=False)
			da.append(r.name)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "cham_cong: xoa anh %s" % r.name)
	return da


# ---------- trang chủ

def _lich_de_cham(loc, chi_ma=None):
	"""Các dòng lịch mà nút Chấm công xét (cùng trạng thái với _cham), gom theo người."""
	theo = {}
	for r in dong_lich(dict(loc, trang_thai=["in", [DA_GUI, CHO_DUYET]]), chi_ma):
		theo.setdefault(r.nhan_vien, []).append(r)
	return theo


def may_nhan(ds_nv):
	"""Nhân viên nào có điện thoại đang nhận thông báo: {nhân viên: tài khoản}."""
	from vagabond import ho_so_nhan_su, thong_bao
	hs = frappe.get_all(ho_so_nhan_su.DT, filters={"nhan_vien": ["in", list(ds_nv) or [""]], "nguoi_dung": ["is", "set"]},
		fields=["nhan_vien", "nguoi_dung"], limit_page_length=0)
	co = set(frappe.get_all(thong_bao.DT_DK, filters={"con_dung": 1, "nguoi": ["in", [x.nguoi_dung for x in hs] or [""]]}, pluck="nguoi", limit_page_length=0))
	return {x.nhan_vien: x.nguoi_dung for x in hs if x.nguoi_dung in co}


def _nhac_rieng(theo, cd, bg, nghi):
	"""v1057: thông báo Ra ca cho từng người lúc hết ca. Đánh dấu SAU khoá dòng rồi mới gửi; máy nào cũng gửi hỏng thì trả
	dấu cũ để lượt sau thử lại và nhóm Zalo vẫn nhắc. Trả (số người đã nhắc, mã ca nhóm Zalo khỏi nhắc nữa)."""
	from vagabond import thong_bao
	can = [(rs, r, lan) for rs in theo.values() for r, lan in [lan_nhac_rieng(rs, cd, bg, nghi)] if r]
	may = may_nhan([r.nhan_vien for _rs, r, _lan in can]) if can else {}
	gui = []
	for rs, r, _lan in can:
		if r.nhan_vien not in may:
			continue
		moi = frappe.db.sql("select name, vao_luc, ra_luc, sua_vao, sua_ra, nhac_rieng, trang_thai from `tab%s` where name=%%s for update" % DT_LICH, (r.name,), as_dict=True)
		lai, lan = lan_nhac_rieng([frappe._dict(x, **moi[0]) if moi and x.name == r.name else x for x in rs], cd, bg, nghi)
		if not moi or not lai or lai.name != r.name:
			continue
		frappe.db.sql("update `tab%s` set nhac_rieng=%%s where name=%%s" % DT_LICH, (lan, r.name))
		gui.append((r, int(moi[0].nhac_rieng or 0), lan))
		r.nhac_rieng = lan
	if gui and not frappe.flags.get("vagabond_kiem_that"):
		frappe.db.commit()     # nhả khoá dòng trước khi gọi ra ngoài: gửi chậm không được làm người đang bấm Ra ca phải chờ
	n = 0
	for r, cu, lan in gui:
		td, than = soan_nhac_rieng(r, lan, cd)
		kq = thong_bao.gui(may[r.nhan_vien], td, than, "/cham-cong?ca=%s" % r.name, "raca:%s" % r.name, nut=[("mo", "Ra ca"), ("thoi", "Còn làm tiếp")], giu_phut=NHAC_RIENG_TRONG)
		if (kq or {}).get("gui"):
			n += 1
			continue
		frappe.db.sql("update `tab%s` set nhac_rieng=%%s where name=%%s" % DT_LICH, (cu, r.name))
		r.nhac_rieng = cu
	da = [r for rs in theo.values() for r in rs if int(r.nhac_rieng or 0)]
	con = may_nhan({r.nhan_vien for r in da}) if da else {}
	return n, {r.name for r in da if r.nhan_vien in con}


def nhac_quen_cham(chi_ma=None, bay_gio=None):
	"""Việc nền 5 phút một lần (v712): nhắc vào nhóm Zalo những người tới giờ ca chưa chấm vào,
	hoặc hết ca chưa chấm ra. Mỗi ca mỗi đầu nhắc một lần: đánh dấu trên dòng lịch SAU khi khoá
	dòng. Hết ca thì ai đã bật thông báo được nhắc riêng trên điện thoại (_nhac_rieng), nhóm chỉ nêu tên người còn lại.
	Tin không ghi được vào sổ tin (lỗi lẻ, kênh Zalo nuốt lỗi) thì gỡ dấu để lượt sau nhắc
	lại trong khoảng nhắc (Codex #649); không có nhóm nào nhận tin thì giữ dấu, không thử lại vô ích.
	chi_ma: ca bench truyền đúng các dòng lịch của ca để không đọc bản ghi thật."""
	cd = _cd()
	if not cd.get("nhac_quen_cham"):
		return {"nhac": 0}
	bg = luc(bay_gio) or _bay_gio()
	hn = bg.date()
	theo = _lich_de_cham({"ngay": ["between", [hn - datetime.timedelta(days=1), hn]]}, chi_ma)
	nx = _nghi_va_xin([r.name for rs in theo.values() for r in rs]) if theo else {}
	rieng, da_rieng = 0, set()
	if theo:
		try:
			from vagabond import cham_hoi
			cham_hoi.danh_tc([r for rs in theo.values() for r in rs])
			rieng, da_rieng = _nhac_rieng(theo, cd, bg, {m: x.get("nghi") for m, x in nx.items()})
		except Exception:
			frappe.log_error(frappe.get_traceback(), "cham_cong: nhac Ra ca rieng")
	them = {"rieng": rieng} if rieng else {}
	nhom = {}
	for rs in theo.values():
		nghi = {r.name: (nx.get(r.name) or {}).get("nghi") for r in rs}
		for r, dau in nhac_theo_nut(rs, cd, bg, nghi):
			if dau == "ra" and r.name in da_rieng:
				continue
			moi = frappe.db.sql("select name, vao_luc, ra_luc, sua_vao, sua_ra, nhac_vao, nhac_ra, trang_thai from `tab%s` where name=%%s for update"
				% DT_LICH, (r.name,), as_dict=True)
			# Đọc lại SAU khoá: vừa chấm xong, hoặc lượt chạy khác vừa nhắc, thì thôi.
			if not moi:
				continue
			lai = [frappe._dict(x, **moi[0]) if x.name == r.name else x for x in rs]
			if not any(x.name == r.name and d == dau for x, d in nhac_theo_nut(lai, cd, bg, nghi)):
				continue
			frappe.db.sql("update `tab%s` set %s=1 where name=%%s" % (DT_LICH, "nhac_vao" if dau == "vao" else "nhac_ra"), (r.name,))
			nhom.setdefault((dau, r.ca or "", r.gio_vao, r.gio_ra, str(r.ngay)), []).append(r)
	if not nhom:
		return dict({"nhac": 0}, **them)
	from vagabond import kenh_zalo
	from vagabond.bao_cham_cong import chuong_theo_nguoi
	from vagabond.onboard import _ten_bp
	from frappe.utils import get_url
	n = 0
	for (dau, _ca, _v, _r, ngay_ca), rs in sorted(nhom.items(), key=lambda x: str(x[0])):
		def soan(ds, minh=False, dau=dau):
			t, d = soan_nhac(dau, [{"ho_ten": r.ho_ten, "ten_bo_phan": _ten_bp(r.bo_phan) if r.bo_phan else "", "ten_ca": r.ten_ca,
				"gio_vao": r.gio_vao, "gio_ra": r.gio_ra} for r in ds], minh)
			return {"tieu_de": t, "dong": d}
		td, dong = soan(rs)["tieu_de"], soan(rs)["dong"]
		khoa = "ns-quen-cham:%s:%s:%s" % (dau, ngay_ca, hashlib.sha1(",".join(sorted(r.name for r in rs)).encode()).hexdigest()[:12])
		# Chủ đề "tuyen_dung" là chủ đề của nhóm Nhân sự (nhóm chưa tích Tin nhận lọc theo chủ đề).
		# kiem, nguon: trước khi gửi (kể cả sau giờ im) kênh Zalo hỏi lại con_quen_cham; không còn ai
		# trong tin mà bấm nút vẫn làm đúng việc đó thì bỏ tin.
		ten = kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", td, dong, kiem="quen_cham", nguon="|".join((dau, ngay_ca, _ca, _v or "", _r or "")),
			link=get_url("/bep/cham-cong"), khoa=khoa, ma_tin="ns_quen_cham",
			chuong_rieng=lambda rs=rs, soan=soan: chuong_theo_nguoi(cd, rs, lambda ds, soan=soan: soan(ds, True), soan))
		if not ten and kenh_zalo.co_nhom_nhan("viec", "tuyen_dung", "ns_quen_cham"):
			# Có nhóm nhận mà không dòng tin nào vào sổ: lần ghi hỏng. Gỡ dấu của đúng các dòng này.
			for r in rs:
				frappe.db.sql("update `tab%s` set %s=0 where name=%%s" % (DT_LICH, "nhac_vao" if dau == "vao" else "nhac_ra"), (r.name,))
			continue
		n += len(rs)
	return dict({"nhac": n}, **them)


def con_quen_cham(nguon):
	"""Cho kênh Zalo (DIEU_KIEN "quen_cham"): nhóm ca trong tin nhắc còn ai chưa chấm không.
	nguon: "đầu|ngày|mã ca|giờ vào|giờ ra" do nhac_quen_cham ghi."""
	p = str(nguon or "").split("|")
	if len(p) != 5 or p[0] not in ("vao", "ra") or not ngay(p[1]):
		return True
	ds = dong_lich({"ngay": ngay(p[1]), "ca": p[2], "gio_vao": p[3], "gio_ra": p[4], "trang_thai": DA_GUI,
		"nhac_vao" if p[0] == "vao" else "nhac_ra": 1})
	if not ds:
		return False
	bg = _bay_gio()
	hn = bg.date()
	# Mọi dòng lịch của đúng những người này, như nút Chấm công đang thấy lúc này.
	theo = _lich_de_cham({"nhan_vien": ["in", list({r.nhan_vien for r in ds})], "ngay": ["between", [hn - datetime.timedelta(days=1), hn]]})
	nx = _nghi_va_xin([r.name for rs in theo.values() for r in rs]) if theo else {}
	cd = _cd()
	return any(con_can_nhac(p[0], r, theo.get(r.nhan_vien) or [], cd, bg, {x.name: (nx.get(x.name) or {}).get("nghi")
		for x in theo.get(r.nhan_vien) or []}) for r in ds)


def tom_tat_trang_chu():
	"""Cho ô Nhân sự: người này có hồ sơ (thấy Chấm công, Lịch), là quản lý (thấy Duyệt, Xếp
	lịch, Bảng chấm công) và số yêu cầu chờ mình duyệt."""
	hs = toi()
	vai = _vai()
	nut = {c: 1 if la_quan_ly(vai, chuc=c) else 0 for c in ("duyet", "xep_lich", "bang_cong")}
	ql = any(nut.values())
	so = 0
	if nut["duyet"]:
		from vagabond import yeu_cau_ns as yc
		so = yc.dem_cho_duyet()
	dk = so_dang_ky_cho(vai) if nut["xep_lich"] else 0
	# v706: "nv" vẫn là có hồ sơ; ô Chấm công nay hiện cho mọi tài khoản (màn tự nói khi chưa có hồ sơ).
	return {"nv": 1 if hs else 0, "ql": 1 if ql else 0, "cho_duyet": so, "duyet": nut["duyet"], "xep": nut["xep_lich"],
		"bang": nut["bang_cong"], "dang_ky": dk, "ql_nv": 1 if la_quan_ly_nv(vai) else 0}


def soan_soat_diem(g):
	"""THUẦN (v876): tiêu đề và dòng tin Zalo cho một gợi ý soat_diem."""
	if g["loai"] == "mang_moi":
		td = "%s: mạng Wifi có vẻ đã đổi" % g["ten"]
		dong = ["%d lượt của %d người đứng đúng vị trí %s mà mạng không có trong danh sách (nhà mạng thường đổi địa chỉ khi khởi động lại modem)."
			% (g["so_luot"], g["so_nguoi"], g["ten"]),
			"Cài đặt chấm công > Điểm làm: bấm Thêm mạng này. Khi mạng lệch mà điện thoại không lấy được định vị, lượt chấm rơi vào hàng chờ duyệt."]
	else:
		td = "%s: ghim vị trí lệch khoảng %d m" % (g["ten"], g["cach_m"])
		dong = ["%d lượt của %d người vào đúng Wifi %s mà định vị tụ ở một chỗ cách ghim khoảng %d m." % (g["so_luot"], g["so_nguoi"], g["ten"], g["cach_m"]),
			"Cài đặt chấm công > Điểm làm: bấm Dời ghim về chỗ này, hoặc ra tiệm bấm Lấy vị trí ở đây."]
	return td, dong


def khoa_soat_diem(g):
	"""THUẦN: khoá chống trùng của một gợi ý: cùng điểm, cùng mạng (hoặc cùng chỗ tụ làm tròn 3 số) báo một lần."""
	if g["loai"] == "mang_moi":
		return "ns-diem-lech:%s:mang:%s" % (g["ma"], hashlib.sha1(g["ip"].encode()).hexdigest()[:12])
	return "ns-diem-lech:%s:ghim:%.3f,%.3f" % (g["ma"], g["vi_do"], g["kinh_do"])


def bao_soat_diem(bay_gio=None, chi_luot=None):
	"""Việc nền 08:15 (v876): báo nhóm Zalo Nhân sự từng gợi ý soat_diem, mỗi gợi ý một lần (khoá).
	chi_luot: ca bench truyền đúng các lượt của ca để không đọc lượt thật."""
	cd = _cd()
	return _bao_goi_y(soat_diem(cd["diem"], _luot_gan_day(bay_gio, chi_luot)))


def bao_mang_doi(bay_gio=None, chi_luot=None):
	"""Việc nền 5 phút một lần (v1183, soat_nhanh). Chỉ đọc cả tuần khi vừa có lượt trong bán kính ở mạng chưa khai.
	Chạy ngoài lượt bấm nên không làm người đang chấm phải chờ. Cùng khoá với tin 08:15: một mạng báo một lần."""
	cd = _cd()
	biet = {ip for d in cd["diem"] for ip in (d.get("ip") or [])}
	vua = _luot_gan_day(bay_gio, chi_luot, NHANH_MOI_PHUT / 60.0)
	if not any(x.get("ip") and x["ip"] not in biet and _co_vi_tri(x) for x in vua):
		return {"bao": 0}
	return _bao_goi_y(soat_nhanh(cd["diem"], _luot_gan_day(bay_gio, chi_luot), luc(bay_gio) or _bay_gio()))


def nguoi_giu_cai_dat():
	"""Người nhận tin sửa Điểm làm khi không nhóm Zalo nào nhận: vai Cài đặt nhân sự; chưa ai giữ thì Kế toán, giám đốc."""
	from vagabond.giao_viec import _nguoi_theo_vai
	return _nguoi_theo_vai({VAI_CAI_DAT_NS}) or _nguoi_theo_vai(VAI_DUYET - {"System Manager"})


def _bao_goi_y(goi_y):
	if not goi_y:
		return {"bao": 0}
	from vagabond import kenh_zalo
	from frappe.utils import get_url
	n = 0
	for g in goi_y:
		td, dong = soan_soat_diem(g)
		if kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", td, dong, link=get_url("/bep/cai-dat-cham-cong"),
				khoa=khoa_soat_diem(g), ma_tin="ns_diem_lech", chuong_rieng=lambda: {u: {} for u in nguoi_giu_cai_dat()}):
			n += 1
	return {"bao": n, "goi_y": len(goi_y)}
