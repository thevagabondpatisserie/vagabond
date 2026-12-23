"""Chuyển hồ sơ nhân viên đang làm từ iPOS HRM sang app (tài liệu nhân sự mục 8.2, v703).

Anh Việt chốt 30/11/2026: lấy bằng file Excel "Xuất Excel" ở Danh sách nhân viên của iPOS HRM,
tải lên màn Chuyển hồ sơ, xem chạy thử rồi bấm Chuyển thật. Tệp không lưu lại trên site: máy
chủ đọc trong bộ nhớ rồi bỏ.

Luật (tài liệu 8.2):
- Khoá nối là mã nhân viên iPOS (cột "Mã"). Chạy lại không tạo trùng; người đã có trên app
  thì không ghi đè, chỉ báo khác biệt.
- Không chuyển lương (cột "Mức lương"), dân tộc, tôn giáo.
- Mỗi người được tạo hồ sơ Nhân viên và hồ sơ nhân sự trạng thái Chưa gửi, thông tin cũ điền
  sẵn; người có tài khoản app nhận việc "Kiểm tra và bổ sung hồ sơ" rồi gửi duyệt theo 8.1.
- Người chưa có tài khoản app: không tự tạo tài khoản, không tự gửi email. Phòng Nhân sự bấm
  "Mời tạo tài khoản" ở ô Nhân viên khi cần.
- Chỉ Phòng Nhân sự và giám đốc chạy được (người xem được giấy tờ).

Phần THUẦN ở trên (không chạm Frappe), phần chạm hệ ở dưới.
"""

import datetime
import json
import re
import unicodedata

NGUON_IPOS = "iPOS HRM"

# Cột của tệp "Xuất Excel" Danh sách nhân viên iPOS HRM (đọc ngày 30/11/2026, chỉ tên cột).
COT = {
	"Mã": "ma",
	"Nhân viên": "ho_ten",
	"Email": "email",
	"Số điện thoại": "sdt",
	"Chi nhánh": "chi_nhanh",
	"Bộ phận": "bo_phan_ipos",
	"Chức vụ": "chuc_vu",
	"Ngày gia nhập công ty": "ngay_vao",
	"Chọn ngày sinh": "ngay_sinh",
	"Ngày sinh": "ngay_sinh",
	"Giới tính": "gioi_tinh",
	"Loại nhân viên": "loai_nv",
	"Trạng thái thử việc": "thu_viec",
	"Địa chỉ hiện tại": "noi_o",
	"Nơi thường trú": "thuong_tru",
	"Ngân hàng": "ngan_hang",
	"Số tài khoản ngân hàng": "so_tai_khoan",
	"Số điện thoại khẩn cấp": "sdt_khan_cap",
	"Tình trạng hôn nhân": "hon_nhan",
	"Căn cước công dân": "so_cccd",
	"Ngày cấp CCCD": "ngay_cap",
	"Mã số thuế": "ma_so_thue",
	"Nghỉ ngày": "nghi_ngay",
}
# Cột cố tình không đọc (tài liệu 8.2): lương do Phòng Nhân sự giữ; dân tộc, tôn giáo ẩn.
COT_BO = ("Mức lương", "Dân tộc", "Tôn giáo", "Lý do xin nghỉ", "STT", "Level")
COT_BAT_BUOC = ("Mã", "Nhân viên", "Email")
O_NGAY = ("ngay_vao", "ngay_sinh", "ngay_cap", "nghi_ngay")
# Ô hồ sơ nhân sự được điền sẵn từ iPOS (so khác biệt khi người đã có).
O_HO_SO = ("ho_ten", "sdt", "ngay_sinh", "gioi_tinh", "noi_o", "thuong_tru", "so_cccd", "ngay_cap",
	"ngan_hang", "so_tai_khoan", "sdt_khan_cap", "hon_nhan", "ma_so_thue")
TEN_O = {"ho_ten": "Họ tên", "sdt": "Số điện thoại", "ngay_sinh": "Ngày sinh", "gioi_tinh": "Giới tính",
	"noi_o": "Nơi ở hiện tại", "thuong_tru": "Nơi thường trú", "so_cccd": "Số căn cước", "ngay_cap": "Ngày cấp",
	"ngan_hang": "Ngân hàng", "so_tai_khoan": "Số tài khoản", "sdt_khan_cap": "Số điện thoại khẩn cấp",
	"hon_nhan": "Tình trạng hôn nhân", "ma_so_thue": "Mã số thuế"}
GIOI_TINH = {"nam": "Nam", "nu": "Nữ", "khac": "Khác"}
HON_NHAN = {"doc than": "Độc thân", "da ket hon": "Đã kết hôn", "ket hon": "Đã kết hôn", "ly hon": "Ly hôn",
	"goa": "Goá", "da ly hon": "Ly hôn"}
TOI_DA_DONG = 500
RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Kết quả chạy thử từng dòng
SE_TAO = "se_tao"
DA_CO = "da_co"
BO_QUA = "bo_qua"
TEN_KQ = {SE_TAO: "Sẽ tạo", DA_CO: "Đã có trên app", BO_QUA: "Bỏ qua"}


def khong_dau(s):
	s = unicodedata.normalize("NFD", str(s or ""))
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return s.replace("đ", "d").replace("Đ", "D").lower().strip()


def _o(v):
	"""Ô trống của iPOS ghi "-" hoặc "--"."""
	if v is None:
		return ""
	if isinstance(v, float) and v.is_integer():
		v = int(v)
	s = str(v).strip()
	return "" if s in ("-", "--", "---", "None") else s


def doc_ngay(v):
	"""THUẦN: ngày iPOS dạng dd/mm/yyyy (hoặc ô ngày của Excel) thành chuỗi yyyy-mm-dd; sai thì ""."""
	if isinstance(v, datetime.datetime):
		return v.date().isoformat()
	if isinstance(v, datetime.date):
		return v.isoformat()
	s = _o(v)
	if not s:
		return ""
	m = re.match(r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})$", s)
	if m:
		d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
	else:
		m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", s)
		if not m:
			return ""
		y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
	try:
		return datetime.date(y, mo, d).isoformat()
	except ValueError:
		return ""


def chuan_sdt(v):
	s = re.sub(r"[^0-9]", "", _o(v))
	if s.startswith("84") and len(s) >= 11:
		s = "0" + s[2:]
	if len(s) == 9 and not s.startswith("0"):
		s = "0" + s
	return s


def tim_dong_tieu_de(dong):
	"""THUẦN: chỉ số dòng tiêu đề (dòng đầu có đủ cột bắt buộc) trong 10 dòng đầu; không có thì -1."""
	for i, d in enumerate(dong[:10]):
		ten = {_o(x) for x in d}
		if all(c in ten for c in COT_BAT_BUOC):
			return i
	return -1


def doc_bang(dong):
	"""THUẦN: bảng iPOS (danh sách các dòng) thành (danh sách bản ghi, lỗi). Bản ghi có khoá
	theo COT, thêm "so_dong" là số dòng trên Excel (đếm từ 1)."""
	i = tim_dong_tieu_de(dong)
	if i < 0:
		return [], "Tệp không phải bảng Danh sách nhân viên xuất từ iPOS HRM (thiếu cột %s)." % ", ".join(COT_BAT_BUOC)
	tieu_de = [_o(x) for x in dong[i]]
	vi_tri = {}
	for j, t in enumerate(tieu_de):
		k = COT.get(t)
		if k and k not in vi_tri:
			vi_tri[k] = j
	ra = []
	for so, d in enumerate(dong[i + 1:], start=i + 2):
		r = {k: (d[j] if j < len(d) else None) for k, j in vi_tri.items()}
		if not any(_o(v) for v in r.values()):
			continue
		ban = {k: (doc_ngay(v) if k in O_NGAY else _o(v)) for k, v in r.items()}
		ban["so_dong"] = so
		ra.append(ban)
		if len(ra) > TOI_DA_DONG:
			return [], "Tệp có hơn %d dòng, không giống danh sách nhân viên của tiệm." % TOI_DA_DONG
	if not ra:
		return [], "Tệp không có dòng nhân viên nào."
	return ra, ""


def chuan_ban_ghi(r):
	"""THUẦN: bản ghi iPOS thành dữ liệu hồ sơ (chuỗi đã chuẩn)."""
	gt = GIOI_TINH.get(khong_dau(r.get("gioi_tinh")), "")
	hn = HON_NHAN.get(khong_dau(r.get("hon_nhan")), "")
	ma_ipos = _o(r.get("ma"))
	return {
		"ma_ipos": ma_ipos,
		"ho_ten": " ".join(_o(r.get("ho_ten")).split()),
		"email": _o(r.get("email")).lower(),
		"sdt": chuan_sdt(r.get("sdt")),
		"chi_nhanh": _o(r.get("chi_nhanh")),
		"bo_phan_ipos": _o(r.get("bo_phan_ipos")),
		"chuc_vu": _o(r.get("chuc_vu")),
		"loai_nv": _o(r.get("loai_nv")),
		"thu_viec": _o(r.get("thu_viec")),
		"ngay_vao": r.get("ngay_vao") or "",
		"ngay_sinh": r.get("ngay_sinh") or "",
		"gioi_tinh": gt,
		"noi_o": _o(r.get("noi_o"))[:500],
		"thuong_tru": _o(r.get("thuong_tru"))[:500],
		"so_cccd": re.sub(r"\s", "", _o(r.get("so_cccd")))[:20],
		"ngay_cap": r.get("ngay_cap") or "",
		"ngan_hang": _o(r.get("ngan_hang"))[:140],
		"so_tai_khoan": re.sub(r"\s", "", _o(r.get("so_tai_khoan")))[:30],
		"sdt_khan_cap": chuan_sdt(r.get("sdt_khan_cap")),
		"hon_nhan": hn,
		"ma_so_thue": re.sub(r"\s", "", _o(r.get("ma_so_thue")))[:20],
		"nghi_ngay": r.get("nghi_ngay") or "",
		"so_dong": r.get("so_dong"),
	}


# Trạng thái thử việc mang sang (Codex #637, 30/11/2026): tệp iPOS chỉ có chữ trạng thái, không có
# ngày hết thử việc. Người còn thử việc KHÔNG bị coi là Chính thức, KHÔNG tự tạo phiếu đánh giá,
# KHÔNG quy ra ngày: Phòng Nhân sự theo dõi tới hết kỳ trên iPOS theo điều kiện cũ rồi ghi nhận.
TV_DANG = "Đang thử việc"
TV_CHINH = "Chính thức"
TV_CHUA_RO = "Chưa rõ"


def tinh_trang_tv(chu):
	"""THUẦN: chữ cột "Trạng thái thử việc" của iPOS thành một trong ba trạng thái."""
	k = khong_dau(chu)
	if not k:
		return TV_CHUA_RO
	if "chinh thuc" in k and "chua" not in k:
		return TV_CHINH
	if "thu viec" in k:
		return TV_DANG
	return TV_CHUA_RO


# Kỳ thử việc từ iPOS (anh Việt 12/12/2026): tệp xuất Danh sách nhân viên của iPOS không có ngày
# chính thức; ngày nằm ở tab Lịch sử hoạt động, mục Thử việc của từng người (Trạng thái Đạt hoặc
# Đang thử việc, Thời gian từ ngày tới ngày). Bảng kỳ thử việc gồm các cột dưới đây; ngày chính
# thức là ngày sau ngày kết thúc thử việc. Người iPOS ghi "Chưa có dữ liệu thử việc" để trống
# trạng thái: app giữ nguyên (không tự đặt ngày).
COT_TV = {"Mã": "ma", "Nhân viên": "ho_ten", "Email": "email", "Trạng thái thử việc": "tt",
	"Bắt đầu thử việc": "bd", "Kết thúc thử việc": "kt"}
COT_TV_BAT_BUOC = ("Email", "Trạng thái thử việc", "Kết thúc thử việc")
TV_SE_CHINH = "chinh_thuc"
TV_SE_HET = "thu_viec"
TV_GIU = "giu"
TV_KHONG_THAY = "khong_thay"
TV_LOI = "loi"
TEN_TV_KQ = {TV_SE_CHINH: "Ghi ngày chính thức", TV_SE_HET: "Ghi ngày hết thử việc", TV_GIU: "Giữ nguyên",
	TV_KHONG_THAY: "Không thấy trên app", TV_LOI: "Cần sửa"}


def doc_bang_tv(dong):
	"""THUẦN: bảng kỳ thử việc thành (bản ghi, lỗi). Ngày đọc như tệp iPOS (dd/mm/yyyy)."""
	i = -1
	for j, d in enumerate(dong[:10]):
		ten = {_o(x) for x in d}
		if all(c in ten for c in COT_TV_BAT_BUOC):
			i = j
			break
	if i < 0:
		return [], "Tệp không phải bảng kỳ thử việc (thiếu cột %s)." % ", ".join(COT_TV_BAT_BUOC)
	vi_tri = {}
	for j, t in enumerate(_o(x) for x in dong[i]):
		k = COT_TV.get(t)
		if k and k not in vi_tri:
			vi_tri[k] = j
	ra = []
	for so, d in enumerate(dong[i + 1:], start=i + 2):
		r = {k: (d[j] if j < len(d) else None) for k, j in vi_tri.items()}
		if not any(_o(v) for v in r.values()):
			continue
		ban = {k: (doc_ngay(v) if k in ("bd", "kt") else _o(v)) for k, v in r.items()}
		ban["email"] = ban.get("email", "").lower()
		ban["so_dong"] = so
		ra.append(ban)
		if len(ra) > TOI_DA_DONG:
			return [], "Tệp có hơn %d dòng." % TOI_DA_DONG
	if not ra:
		return [], "Tệp không có dòng nào."
	return ra, ""


def tt_tv(chu):
	"""THUẦN: chữ trạng thái thử việc trên iPOS thành dat, dang, khong (chưa có dữ liệu) hoặc ""."""
	k = khong_dau(chu)
	if not k or "chua co du lieu" in k:
		return "khong"
	if k in ("dat", "da dat") or "hoan thanh" in k or ("chinh thuc" in k and "chua" not in k):
		return "dat"
	if "dang thu viec" in k:
		return "dang"
	return ""


def ngay_cong(ngay, so=1):
	"""THUẦN: yyyy-mm-dd cộng số ngày."""
	d = datetime.date.fromisoformat(str(ngay)[:10])
	return (d + datetime.timedelta(days=so)).isoformat()


def ke_hoach_tv(ban_ghi, theo_email, hom_nay=None):
	"""THUẦN: việc sẽ làm cho từng dòng bảng kỳ thử việc.
	theo_email: email -> {ho_so, ho_ten, nhan_vien, tv_ipos, het, ngay_vao, ct} (ct: ngày chính
	thức đang có trên hồ sơ Nhân viên). Không ghi đè ngày chính thức đã có, không đổi người
	đã được ghi nhận xong thử việc trên app. hom_nay (yyyy-mm-dd): ngày chính thức sau hôm nay là
	Cần sửa, cùng luật thu_viec.kiem_ghi_nhan_tv "Không ghi nhận ngày chưa tới" (Codex #741)."""
	dong, da = [], set()
	for r in ban_ghi:
		email = (r.get("email") or "").lower()
		t = tt_tv(r.get("tt"))
		ra = {"so_dong": r.get("so_dong"), "email": email, "ho_ten": r.get("ho_ten") or "", "bd": r.get("bd") or "",
			"kt": r.get("kt") or "", "ngay": "", "ho_so": "", "kq": TV_LOI, "ly_do": "", "tt": t or "khac"}
		h = theo_email.get(email)
		if email in da:
			ra["ly_do"] = "Email lặp lại trong bảng."
		elif not h:
			ra["kq"], ra["ly_do"] = TV_KHONG_THAY, "Không có hồ sơ nhân sự nào mang email này."
		elif t == "khong":
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], kq=TV_GIU, ly_do="iPOS chưa có kỳ thử việc.")
		elif t not in ("dat", "dang"):
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], ly_do="Trạng thái thử việc lạ: %s." % (r.get("tt") or ""))
		elif not ra["kt"]:
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], ly_do="Thiếu ngày kết thúc thử việc.")
		elif ra["bd"] and ra["kt"] < ra["bd"]:
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], ly_do="Ngày kết thúc trước ngày bắt đầu.")
		elif t == "dat":
			ct = ngay_cong(ra["kt"])
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], ngay=ct)
			if not h.get("nhan_vien"):
				ra["ly_do"] = "Hồ sơ chưa có hồ sơ Nhân viên."
			elif h.get("ct") == ct:
				ra.update(kq=TV_GIU, ly_do="Đã có đúng ngày chính thức.")
			elif h.get("ct"):
				ra.update(kq=TV_GIU, ly_do="App đã ghi ngày chính thức khác (%s), không ghi đè." % h["ct"])
			elif h.get("ngay_vao") and ct < h["ngay_vao"]:
				ra["ly_do"] = "Ngày chính thức trước ngày vào làm trên app (%s)." % h["ngay_vao"]
			elif hom_nay and ct > str(hom_nay)[:10]:
				ra["ly_do"] = "Ngày chính thức %s chưa tới, chưa ghi được. Tải lại tệp sau ngày đó." % ct
			else:
				ra["kq"] = TV_SE_CHINH
		else:
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], ngay=ra["kt"])
			if h.get("tv_ipos") not in (TV_DANG, TV_CHUA_RO):
				ra.update(kq=TV_GIU, ly_do="App đã ghi nhận xong thử việc của người này.")
			elif h.get("het") == ra["kt"]:
				ra.update(kq=TV_GIU, ly_do="Đã có đúng ngày hết thử việc.")
			else:
				ra["kq"] = TV_SE_HET
		da.add(email)
		dong.append(ra)
	dem = {}
	for d in dong:
		dem[d["kq"]] = dem.get(d["kq"], 0) + 1
	return {"dong": dong, "dem": dem, "hom_nay": str(hom_nay or "")[:10]}


def khop_bo_phan(ten_ipos, bo_phan_erp):
	"""THUẦN: đoán bộ phận app cho tên bộ phận iPOS (so không dấu, khớp đúng hoặc chứa nhau).
	bo_phan_erp: danh sách (mã, tên). Nhiều bộ phận cùng khớp thì không đoán (trả "")."""
	t = khong_dau(ten_ipos)
	if not t:
		return ""
	dung = [m for m, ten in bo_phan_erp if khong_dau(ten) == t or khong_dau(m) == t]
	if len(dung) == 1:
		return dung[0]
	gan = [m for m, ten in bo_phan_erp if t in khong_dau(ten) or khong_dau(ten) in t]
	return gan[0] if len(gan) == 1 else ""


def ly_do_bo(b):
	"""THUẦN: dòng không chuyển được thì trả lý do, chuyển được thì ""."""
	if not b["ma_ipos"]:
		return "Chưa có mã nhân viên trên iPOS (thường là tài khoản dùng chung)"
	if not b["ho_ten"]:
		return "Thiếu tên nhân viên"
	if not b["email"] or not RE_EMAIL.match(b["email"]):
		return "Thiếu email hoặc email sai"
	if b["nghi_ngay"]:
		return "Đã có ngày nghỉ việc trên iPOS"
	return ""


def khac_biet(b, hs_cu):
	"""THUẦN: các ô iPOS khác với hồ sơ đang có trên app (không ghi đè, chỉ báo)."""
	ra = []
	for o in O_HO_SO:
		moi = str(b.get(o) or "").strip()
		cu = str(hs_cu.get(o) or "").strip()[:10] if o in ("ngay_sinh", "ngay_cap") else str(hs_cu.get(o) or "").strip()
		if o == "ngan_hang" and moi != cu:
			# v945: hồ sơ giữ tên trong danh mục, iPOS ghi tên gọi quen ("TPBank"): cùng ngân hàng thì không báo khác.
			from vagabond import ngan_hang as nh
			moi, cu = nh.ten_chac(moi) or moi, nh.ten_chac(cu) or cu
		if moi and moi != cu:
			ra.append(TEN_O[o])
	return ra


def ke_hoach(ban_ghi, theo_ma, theo_email, bo_phan_erp, ban_do_bp=None):
	"""THUẦN: chạy thử. theo_ma / theo_email: hồ sơ đang có trên app (dict ô) theo mã iPOS và
	theo email. ban_do_bp: bộ phận iPOS -> mã bộ phận app người dùng đã chọn.
	Trả {"dong": [...], "dem": {...}, "bo_phan": [...]}."""
	ban_do_bp = dict(ban_do_bp or {})
	dong, thay_ma, thay_email = [], set(), set()
	bp_ipos = {}
	for r in ban_ghi:
		b = chuan_ban_ghi(r)
		ly_do = ly_do_bo(b)
		cu = None
		if not ly_do:
			if b["ma_ipos"] in thay_ma:
				ly_do = "Trùng mã nhân viên với dòng trên"
			elif b["email"] in thay_email:
				ly_do = "Trùng email với dòng trên"
		if not ly_do:
			cu = theo_ma.get(b["ma_ipos"]) or theo_email.get(b["email"])
		thay_ma.add(b["ma_ipos"])
		thay_email.add(b["email"])
		kq = BO_QUA if ly_do else (DA_CO if cu else SE_TAO)
		if kq == SE_TAO and b["bo_phan_ipos"]:
			bp_ipos.setdefault(b["bo_phan_ipos"], 0)
			bp_ipos[b["bo_phan_ipos"]] += 1
		dong.append({
			"so_dong": b["so_dong"], "ma_ipos": b["ma_ipos"], "ho_ten": b["ho_ten"], "email": b["email"],
			"chi_nhanh": b["chi_nhanh"], "bo_phan_ipos": b["bo_phan_ipos"], "chuc_vu": b["chuc_vu"],
			"ngay_vao": b["ngay_vao"], "kq": kq, "ly_do": ly_do,
			"khac": khac_biet(b, cu) if cu else [], "ho_so": (cu or {}).get("name", ""),
			"thieu": [TEN_O[o] for o in ("ngay_sinh", "so_cccd", "so_tai_khoan") if not b.get(o)] if kq == SE_TAO else [],
			"thu_viec": tinh_trang_tv(b["thu_viec"]),
		})
	bo_phan = []
	for ten, so in sorted(bp_ipos.items()):
		chon = ban_do_bp.get(ten) if ten in ban_do_bp else khop_bo_phan(ten, bo_phan_erp)
		bo_phan.append({"ipos": ten, "so": so, "chon": chon or "", "doan": 0 if ten in ban_do_bp else (1 if chon else 0)})
	dem = {k: sum(1 for d in dong if d["kq"] == k) for k in (SE_TAO, DA_CO, BO_QUA)}
	dem["tong"] = len(dong)
	dem["thieu_bp"] = sum(1 for b in bo_phan if not b["chon"])
	dem["dang_tv"] = sum(1 for d in dong if d["kq"] == SE_TAO and d["thu_viec"] != TV_CHINH)
	return {"dong": dong, "dem": dem, "bo_phan": bo_phan}


def dong_duoc_chon(ban_ghi, dong, ma):
	"""THUẦN: bản ghi đúng DÒNG mà kế hoạch chấp nhận ("Sẽ tạo") cho mã này, theo số dòng Excel.
	Tệp có hai dòng cùng mã thì dòng sau (bị Bỏ qua) không bao giờ được dùng (Codex #637)."""
	so = next(d["so_dong"] for d in dong if d["ma_ipos"] == ma and d["kq"] == SE_TAO)
	return chuan_ban_ghi(next(r for r in ban_ghi if r.get("so_dong") == so))


def kiem_chon(chon, dong):
	"""THUẦN: danh sách mã iPOS người dùng chọn chuyển, chỉ giữ dòng "Sẽ tạo". Trả (mã, lỗi)."""
	if not isinstance(chon, list):
		return [], "Chưa chọn người nào để chuyển."
	co = {d["ma_ipos"] for d in dong if d["kq"] == SE_TAO}
	ra = []
	for m in chon:
		m = str(m or "").strip()
		if m in co and m not in ra:
			ra.append(m)
	if not ra:
		return [], "Chưa chọn người nào để chuyển."
	return ra, ""


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

KHOA = "vgb_chuyen_ho_so_ipos"


def _vai():
	return set(frappe.get_roles())


def _kiem_quyen():
	from vagabond import ho_so_nhan_su as hs_m
	if not hs_m.thao_tac_duoc(_vai()):
		frappe.throw("Chuyển hồ sơ, mời tạo tài khoản chỉ Kế toán và giám đốc làm được "
			"(Phòng Nhân sự khi bật duyệt trên app).", frappe.PermissionError)


def co_quyen():
	from vagabond import ho_so_nhan_su as hs_m
	return hs_m.thao_tac_duoc(_vai())


def _doc_tep(tep):
	"""Tệp Excel (chuỗi base64, có hoặc không phần đầu data:) thành danh sách dòng. Không lưu tệp."""
	import base64
	import io
	s = str(tep or "")
	if "," in s[:100]:
		s = s.split(",", 1)[1]
	try:
		du = base64.b64decode(s, validate=False)
	except Exception:
		frappe.throw("Không đọc được tệp. Chọn lại tệp Excel xuất từ iPOS HRM.")
	if len(du) > 5 * 1024 * 1024:
		frappe.throw("Tệp lớn hơn 5 MB, không giống danh sách nhân viên. Chọn lại tệp.")
	try:
		from openpyxl import load_workbook
		wb = load_workbook(io.BytesIO(du), read_only=True, data_only=True)
		ws = wb.worksheets[0]
		dong = [list(r) for r in ws.iter_rows(values_only=True)]
		wb.close()
	except Exception:
		frappe.throw("Không mở được tệp. Tệp phải là Excel (.xlsx) xuất từ nút Xuất Excel ở Danh sách nhân viên của iPOS HRM.")
	return dong


def _bo_phan_erp():
	from vagabond.onboard import _ten_bp
	return [(r.name, _ten_bp(r.name)) for r in frappe.get_all("Department", filters={"disabled": 0, "is_group": 0},
		fields=["name"], order_by="name asc", limit_page_length=0)]


def _hien_co(chi_hs=None):
	"""Hồ sơ nhân sự đang có, theo mã iPOS và theo email. chi_hs: ca bench truyền hồ sơ của ca."""
	from vagabond import ho_so_nhan_su as hs_m
	loc = {"name": ["in", list(chi_hs) or [""]]} if chi_hs is not None else {}
	F = ["name", "ma_ipos", "email"] + list(O_HO_SO)
	theo_ma, theo_email = {}, {}
	for r in frappe.get_all(hs_m.DT, filters=loc, fields=F, limit_page_length=0):
		if r.ma_ipos:
			theo_ma[r.ma_ipos] = r
		if r.email:
			theo_email[str(r.email).lower()] = r
	return theo_ma, theo_email


def _j(v, mac_dinh):
	if isinstance(v, type(mac_dinh)):
		return v
	try:
		r = json.loads(v or "null")
	except ValueError:
		return mac_dinh
	return r if isinstance(r, type(mac_dinh)) else mac_dinh


def _ke_hoach(tep, ban_do_bp, chi_hs=None):
	dong = _doc_tep(tep)
	ban_ghi, loi = doc_bang(dong)
	if loi:
		frappe.throw(loi)
	theo_ma, theo_email = _hien_co(chi_hs)
	bp = _bo_phan_erp()
	kh = ke_hoach(ban_ghi, theo_ma, theo_email, bp, _j(ban_do_bp, {}))
	return kh, ban_ghi, {m for m, _t in bp}


@frappe.whitelist(methods=["POST"])
def chay_thu(tep=None, ban_do_bp=None):
	"""Chạy thử: không ghi gì. Trả danh sách người, số đếm, bộ phận cần chọn."""
	_kiem_quyen()
	kh, _bg, _bp = _ke_hoach(tep, ban_do_bp)
	kh["ds_bo_phan"] = [{"ma": m, "ten": t} for m, t in _bo_phan_erp()]
	return kh


@frappe.whitelist(methods=["POST"])
def chuyen_that(tep=None, chon=None, ban_do_bp=None):
	"""Chuyển thật những người được chọn. Đọc lại tệp, tính lại kế hoạch SAU khoá (hai người bấm
	cùng lúc thì người sau thấy "Đã có")."""
	_kiem_quyen()
	return lam_chuyen(tep, chon, ban_do_bp)


def lam_chuyen(tep, chon, ban_do_bp, chi_hs=None):
	"""Phần làm của Chuyển thật (đã kiểm quyền ở chỗ gọi). chi_hs: ca bench truyền đúng hồ sơ
	của ca để phép so trùng không đọc hồ sơ thật."""
	if not frappe.db.sql("select get_lock(%s, 20)", (KHOA,))[0][0]:
		frappe.throw("Đang có lượt chuyển hồ sơ khác chạy. Đợi một phút rồi bấm lại.")
	try:
		kh, ban_ghi, bp_co = _ke_hoach(tep, ban_do_bp, chi_hs)
		ma, loi = kiem_chon(_j(chon, []), kh["dong"])
		if loi:
			frappe.throw(loi)
		ban_do = {b["ipos"]: b["chon"] for b in kh["bo_phan"]}
		for ten, m in ban_do.items():
			if m and m not in bp_co:
				frappe.throw("Bộ phận chọn cho %s không còn trên app. Chạy thử lại rồi chọn lại." % ten)
		tao = []
		for m in ma:
			b = dong_duoc_chon(ban_ghi, kh["dong"], m)
			tao.append(_tao_mot(b, ban_do.get(b["bo_phan_ipos"]) or None))
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))
	return {"tao": tao, "so": len(tao)}


def _tao_mot(b, bo_phan):
	"""Một người: hồ sơ Nhân viên (Employee) và hồ sơ nhân sự Chưa gửi, điền sẵn từ iPOS.
	Gắn tài khoản app có sẵn theo email; không tạo tài khoản, không gửi email."""
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.nhan_su import CONG_TY
	cty = (frappe.db.get_value("Department", bo_phan, "company") if bo_phan else None) or CONG_TY
	nguoi = b["email"] if frappe.db.exists("User", b["email"]) else None
	e = frappe.new_doc("Employee")
	e.update({
		"first_name": hs_m.tach_ten(b["ho_ten"]), "gender": hs_m.GIOI_TINH_ERP.get(b["gioi_tinh"]) or "Prefer not to say",
		"date_of_birth": b["ngay_sinh"] or None, "date_of_joining": b["ngay_vao"] or str(hs_m._hom_nay()),
		"status": "Active", "company": cty, "department": bo_phan, "employee_number": b["ma_ipos"],
		"create_user_permission": 0,
	})
	try:
		e.insert(ignore_permissions=True)
	except frappe.ValidationError as ex:
		frappe.clear_messages()
		frappe.throw("Chưa tạo được hồ sơ Nhân viên cho %s: %s" % (b["ho_ten"], frappe.utils.strip_html(str(ex))),
			exc=type(ex))
	doc = frappe.new_doc(hs_m.DT)
	doc.update({
		"onboard": None, "nguon": NGUON_IPOS, "ma_ipos": b["ma_ipos"], "ho_ten": b["ho_ten"],
		"ten_khong_dau": hs_m.slug(b["ho_ten"]), "email": b["email"], "sdt": b["sdt"], "nguoi_dung": nguoi,
		"tai_khoan_moi": 0, "nhan_vien": e.name, "bo_phan": bo_phan, "ten_bo_phan": hs_m_ten_bp(bo_phan),
		"chi_nhanh": b["chi_nhanh"], "chuc_vu": b["chuc_vu"], "loai_nv": b["loai_nv"],
		"ngay_bat_dau": b["ngay_vao"] or None, "trang_thai": hs_m.CHUA_GUI, "ban_luu": 0,
		"ngay_sinh": b["ngay_sinh"] or None, "gioi_tinh": b["gioi_tinh"], "noi_o": b["noi_o"], "thuong_tru": b["thuong_tru"],
		"so_cccd": b["so_cccd"], "ngay_cap": b["ngay_cap"] or None, "ngan_hang": hs_m._ten_nh(b["ngan_hang"]),
		"so_tai_khoan": b["so_tai_khoan"], "sdt_khan_cap": b["sdt_khan_cap"], "hon_nhan": b["hon_nhan"],
		"ma_so_thue": b["ma_so_thue"], "tv_ipos": tinh_trang_tv(b["thu_viec"]),
	})
	hs_m._ghi_nk(doc, "Chuyển từ iPOS HRM", "Mã %s" % b["ma_ipos"])
	doc.flags.vgb_ho_so = True
	doc.insert(ignore_permissions=True)
	return {"ho_so": doc.name, "nhan_vien": e.name, "ho_ten": b["ho_ten"], "co_tai_khoan": 1 if nguoi else 0}


def hs_m_ten_bp(bp):
	from vagabond.onboard import _ten_bp
	return _ten_bp(bp) if bp else ""


@frappe.whitelist(methods=["POST"])
def moi_tai_khoan(ma=None):
	"""Người chuyển từ iPOS chưa có tài khoản app: tạo tài khoản theo email trên hồ sơ và gửi
	email mời hoàn thiện hồ sơ (cùng thư với người mới). Bấm hai lần chỉ tạo một tài khoản."""
	_kiem_quyen()
	from vagabond import ho_so_nhan_su as hs_m
	doc = hs_m._doc_khoa(ma)
	if doc.nguoi_dung:
		return {"ok": 1, "da_co": 1}
	if not doc.email or not RE_EMAIL.match(doc.email):
		frappe.throw("Hồ sơ chưa có email đúng nên chưa tạo được tài khoản app.")
	nguoi, moi = hs_m._tai_khoan(doc.email, {"ho_ten": doc.ho_ten, "bo_phan": doc.bo_phan})
	doc.nguoi_dung = nguoi
	doc.tai_khoan_moi = 1 if moi else 0
	hs_m._ghi_nk(doc, "Mời tạo tài khoản app", doc.email)
	goi = hs_m._xep_goi(nguoi, doc.bo_phan)
	if goi:
		hs_m._ghi_nk(doc, "Gói quyền theo bộ phận", goi)
	hs_m._luu(doc)
	hs_m._gui_thu_moi(doc, moi)
	return {"ok": 1, "moi": 1 if moi else 0, "goi": goi}


# ------------------------------------------------------------- kỳ thử việc từ iPOS (v793)

def _hien_co_tv(chi_hs=None):
	"""Hồ sơ nhân sự theo email kèm ngày chính thức trên hồ sơ Nhân viên. chi_hs: ca bench."""
	from vagabond import ho_so_nhan_su as hs_m
	loc = {"name": ["in", list(chi_hs) or [""]]} if chi_hs is not None else {}
	hs = frappe.get_all(hs_m.DT, filters=loc, fields=["name", "ho_ten", "email", "nhan_vien", "tv_ipos", "het_thu_viec",
		"ngay_bat_dau"], limit_page_length=0)
	nv = [r.nhan_vien for r in hs if r.nhan_vien]
	ct = {e.name: e for e in frappe.get_all("Employee", filters={"name": ["in", nv or [""]]},
		fields=["name", "final_confirmation_date", "date_of_joining"], limit_page_length=0)}
	ra = {}
	for r in hs:
		if not r.email:
			continue
		e = ct.get(r.nhan_vien)
		ra[str(r.email).lower()] = {"ho_so": r.name, "ho_ten": r.ho_ten, "nhan_vien": r.nhan_vien if e else "",
			"tv_ipos": r.tv_ipos or "", "het": str(r.het_thu_viec or "")[:10],
			"ngay_vao": str((e.date_of_joining if e else None) or r.ngay_bat_dau or "")[:10],
			"ct": str((e.final_confirmation_date if e else None) or "")[:10]}
	return ra


def _ke_hoach_tv(tep, chi_hs=None):
	ban_ghi, loi = doc_bang_tv(_doc_tep(tep))
	if loi:
		frappe.throw(loi)
	from vagabond import ho_so_nhan_su as hs_m
	return ke_hoach_tv(ban_ghi, _hien_co_tv(chi_hs), str(hs_m._hom_nay()))


@frappe.whitelist(methods=["POST"])
def chay_thu_tv(tep=None):
	"""Chạy thử bảng kỳ thử việc: không ghi gì."""
	_kiem_quyen()
	return _ke_hoach_tv(tep)


@frappe.whitelist(methods=["POST"])
def nhap_tv(tep=None):
	"""Ghi kỳ thử việc từ iPOS: người Đạt có ngày chính thức trên hồ sơ Nhân viên, người Đang thử
	việc có ngày hết thử việc trên hồ sơ nhân sự. Tính lại kế hoạch SAU khoá (bấm hai lần không
	ghi hai lần, dòng đã có thì thành Giữ nguyên)."""
	_kiem_quyen()
	return lam_nhap_tv(tep)


def lam_nhap_tv(tep, chi_hs=None):
	if not frappe.db.sql("select get_lock(%s, 20)", (KHOA,))[0][0]:
		frappe.throw("Đang có lượt chuyển hồ sơ khác chạy. Đợi một phút rồi bấm lại.")
	try:
		kh = _ke_hoach_tv(tep, chi_hs)
		from vagabond import ho_so_nhan_su as hs_m
		so = 0
		for d in kh["dong"]:
			if d["kq"] not in (TV_SE_CHINH, TV_SE_HET):
				continue
			doc = hs_m._doc_khoa(d["ho_so"])
			if d["kq"] == TV_SE_CHINH:
				frappe.db.set_value("Employee", doc.nhan_vien, "final_confirmation_date", d["ngay"])
				if (doc.tv_ipos or TV_CHUA_RO) in (TV_DANG, TV_CHUA_RO):
					# người đã ghi Đã nghỉ (hay đã Chính thức) giữ nguyên trạng thái, chỉ thêm ngày
					doc.tv_ipos = TV_CHINH
					doc.tv_ipos_xong = d["ngay"]
				doc.het_thu_viec = d["kt"]
				hs_m._ghi_nk(doc, "Nhập kỳ thử việc từ iPOS", "Chính thức từ %s" % d["ngay"])
			else:
				doc.het_thu_viec = d["kt"]
				hs_m._ghi_nk(doc, "Nhập kỳ thử việc từ iPOS", "Hết thử việc %s" % d["kt"])
			hs_m._luu(doc)
			so += 1
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))
	kh["da_ghi"] = so
	return kh


# ==================== v793 Duyệt hồ sơ chuyển từ iPOS HRM ====================
# Anh Việt 12/12/2026: "Mấy này em tự duyệt hết đi, lấy theo thông tin bên hrm ipos qua".
# Hồ sơ chuyển từ iPOS (nguồn iPOS HRM) đã có hồ sơ Nhân viên và thông tin điền sẵn từ iPOS,
# nhưng nằm Chưa gửi chờ từng người tự gửi. Kế toán hoặc giám đốc duyệt thay theo dữ liệu
# iPOS. Lời đồng ý dùng dữ liệu là của chính nhân viên: KHÔNG ghi thay (ô dong_y giữ trống),
# nhật ký ghi rõ "nhân viên chưa tự gửi". Phần giấy tờ còn thiếu ghi vào nhật ký từng người và
# đếm cho người bấm.

DI_SE_DUYET = "se_duyet"
DI_DA_DUYET = "da_duyet"
DI_CHO_DUYET = "cho_duyet"
DI_NGHI = "nghi"
DI_KHONG_NV = "khong_nv"
TEN_DI = {DI_SE_DUYET: "Sẽ duyệt", DI_DA_DUYET: "Đã duyệt", DI_CHO_DUYET: "Đang chờ duyệt",
	DI_NGHI: "Nhân viên đã nghỉ hoặc tắt", DI_KHONG_NV: "Chưa có hồ sơ Nhân viên"}


def chia_duyet_ipos(ds):
	"""THUẦN: chia hồ sơ nguồn iPOS theo việc duyệt thay. ds: dict name, trang_thai, nhan_vien,
	nv_trang_thai (status của Employee). Chỉ hồ sơ Chưa gửi hoặc Trả lại, có hồ sơ Nhân viên
	đang làm (Active) mới duyệt. Hồ sơ Chờ duyệt để người duyệt xem ở màn hồ sơ như thường.
	Trả {"dong": [{ma, kq}], "dem": {kq: số}}."""
	from vagabond import ho_so_nhan_su as hs_m
	dong, dem = [], {}
	for r in ds or []:
		tt = r.get("trang_thai") or hs_m.CHUA_GUI
		if tt == hs_m.DA_DUYET:
			kq = DI_DA_DUYET
		elif tt == hs_m.CHO_DUYET:
			kq = DI_CHO_DUYET
		elif not r.get("nhan_vien") or not r.get("nv_trang_thai"):
			kq = DI_KHONG_NV
		elif r.get("nv_trang_thai") != "Active":
			kq = DI_NGHI
		else:
			kq = DI_SE_DUYET
		dong.append({"ma": r.get("name"), "kq": kq})
		dem[kq] = dem.get(kq, 0) + 1
	return {"dong": dong, "dem": dem}


def dem_thieu(ds_thieu):
	"""THUẦN: gộp danh sách việc còn thiếu của từng người thành [{"muc", "so"}], nhiều nhất trước.
	Bỏ dòng đồng ý (không phải giấy tờ, chỉ chính nhân viên làm)."""
	dem = {}
	for thieu in ds_thieu or []:
		for t in thieu or []:
			if t.startswith("Đồng ý"):
				continue
			dem[t] = dem.get(t, 0) + 1
	return [{"muc": k, "so": v} for k, v in sorted(dem.items(), key=lambda x: (-x[1], x[0]))]


def _kiem_duyet():
	from vagabond import ho_so_nhan_su as hs_m
	if not hs_m.nguoi_duyet_duoc(_vai(), hs_m._co_tk_pns()):
		frappe.throw("Duyệt hồ sơ nhân sự chỉ Kế toán và giám đốc làm được (Phòng Nhân sự khi bật duyệt trên app).",
			frappe.PermissionError)


def _ke_hoach_duyet(chi_hs=None):
	from vagabond import ho_so_nhan_su as hs_m
	loc = {"nguon": NGUON_IPOS}
	if chi_hs is not None:
		loc["name"] = ["in", list(chi_hs) or [""]]
	ds = frappe.get_all(hs_m.DT, filters=loc, fields=["name", "ho_ten", "trang_thai", "nhan_vien"],
		order_by="ho_ten asc", limit_page_length=0)
	nv = [d.nhan_vien for d in ds if d.nhan_vien]
	tt = {e.name: e.status for e in frappe.get_all("Employee", filters={"name": ["in", nv]}, fields=["name", "status"],
		limit_page_length=0)} if nv else {}
	for d in ds:
		d["nv_trang_thai"] = tt.get(d.nhan_vien) or ""
	kh = chia_duyet_ipos(ds)
	ten = {d.name: d.ho_ten for d in ds}
	for d in kh["dong"]:
		d["ho_ten"] = ten.get(d["ma"]) or ""
	return kh


def _ds_chon(chon):
	if chon is None or chon == "":
		return None
	if isinstance(chon, str):
		try:
			chon = json.loads(chon)
		except ValueError:
			frappe.throw("Danh sách hồ sơ không đọc được.")
	return [str(x) for x in chon or []]


@frappe.whitelist()
def chay_thu_duyet(chon=None):
	"""Chạy thử: bao nhiêu hồ sơ chuyển từ iPOS sẽ được duyệt thay, chưa ghi gì."""
	_kiem_duyet()
	kh = _ke_hoach_duyet(_ds_chon(chon))
	kh["ten_kq"] = TEN_DI
	return kh


@frappe.whitelist(methods=["POST"])
def duyet_ipos(chon=None):
	"""Duyệt thay các hồ sơ Sẽ duyệt. chon: danh sách mã hồ sơ giới hạn (trống: mọi hồ sơ nguồn iPOS)."""
	_kiem_duyet()
	return lam_duyet_ipos(_ds_chon(chon))


def lam_duyet_ipos(chi_hs=None):
	from vagabond import ho_so_nhan_su as hs_m
	if not frappe.db.sql("select get_lock(%s, 20)", (KHOA,))[0][0]:
		frappe.throw("Đang có lượt chuyển hồ sơ khác chạy. Đợi một phút rồi bấm lại.")
	try:
		kh = _ke_hoach_duyet(chi_hs)
		cd = hs_m._cd()
		so, ds_thieu = 0, []
		for d in kh["dong"]:
			if d["kq"] != DI_SE_DUYET:
				continue
			doc = hs_m._doc_khoa(d["ma"])
			# đọc lại sau khoá: người đó vừa tự gửi hay đã có người duyệt thì để nguyên (loại 1)
			if doc.trang_thai not in (hs_m.CHUA_GUI, hs_m.TRA_LAI) or doc.nguon != NGUON_IPOS:
				continue
			thieu = hs_m.con_thieu(hs_m._hs(doc), hs_m.muc_cua(doc, cd), hs_m._da_dong_y(doc), True)
			ds_thieu.append(thieu)
			doc.trang_thai = hs_m.DA_DUYET
			doc.nguoi_duyet = frappe.session.user
			doc.luc_duyet = hs_m._bay_gio()
			doc.phan_tra_lai = "[]"
			doc.ly_do_tra_lai = ""
			hs_m._ghi_nk(doc, "Duyệt theo iPOS HRM",
				"Nhân viên chưa tự gửi. Còn thiếu: %s" % ("; ".join(thieu) if thieu else "không"))
			hs_m._luu(doc)
			so += 1
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))
	kh["da_duyet"] = so
	kh["thieu"] = dem_thieu(ds_thieu)
	return kh


# ==================== v794 Phép đã dùng trên iPOS HRM ====================
# Anh Việt 11/12/2026: số phép đã dùng trên iPOS chưa chuyển sang app nên phép năm còn lại trên
# app sai. Kế toán tải bảng (Email, Nhân viên, Số ngày phép đã dùng) cho MỘT loại nghỉ của MỘT
# năm; app ghi vào ô phep_ipos của hồ sơ nhân sự và cộng vào phép đã dùng (yeu_cau_ns.phep_loai).
# Tải lại bảng mới thì thay số cũ của đúng loại và năm đó (số trên iPOS là số chốt, không cộng dồn).
COT_PHEP = {"Mã": "ma", "Nhân viên": "ho_ten", "Họ tên": "ho_ten", "Email": "email", "Số ngày phép đã dùng": "so"}
COT_PHEP_BAT_BUOC = ("Email", "Số ngày phép đã dùng")
# v944 (anh Việt 22/12/2026): loại nghỉ cộng dần theo tháng thì nhập SỐ CÒN LẠI tới hết tháng mốc,
# đúng cột còn lại của bảng lương; app cộng tiếp từ tháng sau (yeu_cau_ns.con_dan).
COT_PHEP_CON = {"Mã": "ma", "Nhân viên": "ho_ten", "Họ tên": "ho_ten", "Email": "email", "Số ngày phép còn lại": "so"}
COT_PHEP_CON_BAT_BUOC = ("Email", "Số ngày phép còn lại")
PH_SE_GHI = "se_ghi"
PH_GIU = "giu"
PH_KHONG_THAY = "khong_thay"
PH_LOI = "loi"
TEN_PH_KQ = {PH_SE_GHI: "Sẽ ghi", PH_GIU: "Giữ nguyên", PH_KHONG_THAY: "Không thấy trên app", PH_LOI: "Cần sửa"}


def doc_bang_phep(dong, con_lai=False):
	"""THUẦN: bảng phép đã dùng (hoặc phép còn lại) thành (bản ghi, lỗi)."""
	cot, bat_buoc = (COT_PHEP_CON, COT_PHEP_CON_BAT_BUOC) if con_lai else (COT_PHEP, COT_PHEP_BAT_BUOC)
	i = -1
	for j, d in enumerate(dong[:10]):
		ten = {_o(x) for x in d}
		if all(c in ten for c in bat_buoc):
			i = j
			break
	if i < 0:
		return [], "Tệp không phải bảng phép %s (thiếu cột %s)." % ("còn lại" if con_lai else "đã dùng", ", ".join(bat_buoc))
	vi_tri = {}
	for j, t in enumerate(_o(x) for x in dong[i]):
		k = cot.get(t)
		if k and k not in vi_tri:
			vi_tri[k] = j
	ra = []
	for so, d in enumerate(dong[i + 1:], start=i + 2):
		r = {k: (d[j] if j < len(d) else None) for k, j in vi_tri.items()}
		if not any(_o(v) for v in r.values()):
			continue
		ban = {k: (v if k == "so" else _o(v)) for k, v in r.items()}
		ban["email"] = (ban.get("email") or "").lower()
		ban["so_dong"] = so
		ra.append(ban)
		if len(ra) > TOI_DA_DONG:
			return [], "Tệp có hơn %d dòng." % TOI_DA_DONG
	if not ra:
		return [], "Tệp không có dòng nào."
	return ra, ""


def so_phep(v):
	"""THUẦN: ô số ngày thành số (bội nửa ngày, 0 tới 366); rỗng là None; sai là False."""
	s = _o(v).replace(",", ".")
	if not s:
		return None
	try:
		x = float(s)
	except ValueError:
		return False
	if x < 0 or x > 366 or round(x * 2) != x * 2:
		return False
	return x


def ke_hoach_phep(ban_ghi, theo_email, ma_loai, nam, den=None):
	"""THUẦN: việc sẽ làm cho từng dòng. theo_email: email -> {ho_so, ho_ten, phep_ipos (chuỗi JSON)}.
	Cùng số đang có thì Giữ nguyên; khác thì Sẽ ghi (thay số cũ của đúng loại và năm).
	den: ngày cuối tháng mốc khi bảng là số phép CÒN LẠI."""
	from vagabond.yeu_cau_ns import doc_moc, doc_phep_ngoai
	dong, da = [], set()
	for r in ban_ghi:
		email = (r.get("email") or "").lower()
		x = so_phep(r.get("so"))
		ra = {"so_dong": r.get("so_dong"), "email": email, "ho_ten": r.get("ho_ten") or "", "so": None if x is None or x is False else x,
			"cu": None, "ho_so": "", "kq": PH_LOI, "ly_do": ""}
		h = theo_email.get(email)
		if email in da:
			ra["ly_do"] = "Email lặp lại trong bảng."
		elif not h:
			ra["kq"], ra["ly_do"] = PH_KHONG_THAY, "Không có hồ sơ nhân sự nào mang email này."
		elif x is None:
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], kq=PH_GIU, ly_do="Ô số ngày trống.")
		elif x is False:
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], ly_do="Số ngày phải từ 0 tới 366, bội của nửa ngày.")
		else:
			moc = doc_moc(h.get("phep_ipos"), ma_loai) if den else None
			cu = (moc or {}).get("so") if den else doc_phep_ngoai(h.get("phep_ipos"), ma_loai, nam)
			ra.update(ho_so=h["ho_so"], ho_ten=h["ho_ten"], cu=cu)
			if den and moc and moc["den"] > den:
				ra["ly_do"] = "Trên app đã có số còn lại của tháng %d/%d, mới hơn bảng này." % (moc["den"].month, moc["den"].year)
			elif (cu == x and moc["den"] == den) if moc else (not den and cu == x and (x == 0 or h.get("phep_ipos"))):
				ra.update(kq=PH_GIU, ly_do="Đã có đúng số này.")
			else:
				ra["kq"] = PH_SE_GHI
		da.add(email)
		dong.append(ra)
	dem = {}
	for d in dong:
		dem[d["kq"]] = dem.get(d["kq"], 0) + 1
	return {"dong": dong, "dem": dem, "nam": int(nam), "loai_nghi": ma_loai, "den": str(den) if den else ""}


def ghi_phep(tho, ma_loai, nam, so, nguoi, luc):
	"""THUẦN: ô phep_ipos mới (chuỗi JSON) sau khi ghi số của một loại trong một năm."""
	try:
		d = json.loads(tho or "{}") if not isinstance(tho, dict) else dict(tho)
		if not isinstance(d, dict):
			d = {}
	except ValueError:
		d = {}
	n = d.get(str(nam)) if isinstance(d.get(str(nam)), dict) else {}
	n[ma_loai] = {"so": so, "nguoi": nguoi, "luc": str(luc)[:16]}
	d[str(nam)] = n
	return json.dumps(d, ensure_ascii=False)


def ghi_moc(tho, ma_loai, den, so, nguoi, luc):
	"""THUẦN: ô phep_ipos mới sau khi ghi số phép CÒN LẠI của một loại tới hết ngày den."""
	try:
		d = json.loads(tho or "{}") if not isinstance(tho, dict) else dict(tho)
		if not isinstance(d, dict):
			d = {}
	except ValueError:
		d = {}
	m = d.get("moc") if isinstance(d.get("moc"), dict) else {}
	m[ma_loai] = {"den": str(den), "so": so, "nguoi": nguoi, "luc": str(luc)[:16]}
	d["moc"] = m
	return json.dumps(d, ensure_ascii=False)


def den_moc(thang, hom_nay):
	"""THUẦN: "2026-11" thành ngày cuối tháng; tháng chưa hết, hoặc cũ hơn 12 tháng thì None."""
	try:
		n, t = str(thang or "").split("-")
		dau = datetime.date(int(n), int(t), 1)
	except ValueError:
		return None
	den = (dau + datetime.timedelta(days=32)).replace(day=1) - datetime.timedelta(days=1)
	return den if den < hom_nay and (hom_nay - den).days <= 366 else None


def _loai_phep(ma):
	from vagabond import cham_cong as cc
	ln = next((x for x in cc._cd()["loai_nghi"] if x["ma"] == ma and x.get("hoat_dong")), None)
	if not ln:
		frappe.throw("Chọn loại nghỉ đang dùng trong Cài đặt chấm công.")
	if ln.get("ngay_nam") is None:
		frappe.throw("Loại nghỉ %s không giới hạn số ngày mỗi năm nên không cần nhập phép đã dùng." % ln["ten"])
	return ln


def _nam(nam):
	from vagabond import ho_so_nhan_su as hs_m
	hn = hs_m._hom_nay()
	try:
		n = int(nam or hn.year)
	except (TypeError, ValueError):
		frappe.throw("Năm không đúng.")
	if n not in (hn.year - 1, hn.year, hn.year + 1):
		frappe.throw("Chỉ nhập phép đã dùng của năm trước, năm nay hoặc năm sau.")
	return n


def _hien_co_phep(chi_hs=None):
	from vagabond import ho_so_nhan_su as hs_m
	loc = {"name": ["in", list(chi_hs) or [""]]} if chi_hs is not None else {}
	return {str(r.email).lower(): {"ho_so": r.name, "ho_ten": r.ho_ten, "phep_ipos": r.phep_ipos or ""}
		for r in frappe.get_all(hs_m.DT, filters=loc, fields=["name", "ho_ten", "email", "phep_ipos"], limit_page_length=0) if r.email}


def _ke_hoach_phep(tep, loai_nghi, nam, chi_hs=None, thang=None):
	from vagabond import ho_so_nhan_su as hs_m
	ln = _loai_phep(loai_nghi)
	con_lai, den = ln.get("cach_cong") == "thang", None
	if con_lai:
		den = den_moc(thang, hs_m._hom_nay())
		if not den:
			frappe.throw("Chọn tháng đã hết của bảng phép còn lại.")
	n = den.year if den else _nam(nam)
	ban_ghi, loi = doc_bang_phep(_doc_tep(tep), con_lai)
	if loi:
		frappe.throw(loi)
	kh = ke_hoach_phep(ban_ghi, _hien_co_phep(chi_hs), ln["ma"], n, den)
	kh["ten_loai"] = ln["ten"]
	return kh


@frappe.whitelist()
def loai_phep():
	"""Loại nghỉ có giới hạn ngày mỗi năm (chip chọn trên màn nhập phép)."""
	_kiem_quyen()
	from vagabond import cham_cong as cc
	from vagabond import ho_so_nhan_su as hs_m
	return {"loai": [{"ma": x["ma"], "ten": x["ten"], "ngay_nam": x["ngay_nam"], "cach_cong": x.get("cach_cong") or "nam"} for x in cc._cd()["loai_nghi"]
		if x.get("hoat_dong") and x.get("ngay_nam") is not None], "nam": hs_m._hom_nay().year, "thang": str(hs_m._hom_nay())[:7]}


@frappe.whitelist(methods=["POST"])
def chay_thu_phep(tep=None, loai_nghi=None, nam=None, thang=None):
	"""Chạy thử bảng phép đã dùng: không ghi gì."""
	_kiem_quyen()
	return _ke_hoach_phep(tep, loai_nghi, nam, thang=thang)


@frappe.whitelist(methods=["POST"])
def nhap_phep(tep=None, loai_nghi=None, nam=None, thang=None):
	"""Ghi phép đã dùng trên iPOS, hoặc số phép còn lại tới hết tháng mốc (loại nghỉ cộng dần). Khoá lượt chuyển hồ sơ và từng hồ sơ, tính lại kế hoạch SAU khoá
	(bấm hai lần thì lần sau thành Giữ nguyên)."""
	_kiem_quyen()
	return lam_nhap_phep(tep, loai_nghi, nam, thang=thang)


def lam_nhap_phep(tep, loai_nghi, nam, chi_hs=None, thang=None):
	from vagabond import ho_so_nhan_su as hs_m
	if not frappe.db.sql("select get_lock(%s, 20)", (KHOA,))[0][0]:
		frappe.throw("Đang có lượt chuyển hồ sơ khác chạy. Đợi một phút rồi bấm lại.")
	try:
		kh = _ke_hoach_phep(tep, loai_nghi, nam, chi_hs, thang)
		so = 0
		for d in kh["dong"]:
			if d["kq"] != PH_SE_GHI:
				continue
			doc = hs_m._doc_khoa(d["ho_so"])
			if kh["den"]:
				doc.phep_ipos = ghi_moc(doc.phep_ipos, kh["loai_nghi"], kh["den"], d["so"], frappe.session.user, hs_m._bay_gio())
				hs_m._ghi_nk(doc, "Nhập số phép còn lại", "%s tới %s: %s ngày" % (kh["ten_loai"], kh["den"], d["so"]))
			else:
				doc.phep_ipos = ghi_phep(doc.phep_ipos, kh["loai_nghi"], kh["nam"], d["so"], frappe.session.user, hs_m._bay_gio())
				hs_m._ghi_nk(doc, "Nhập phép đã dùng từ iPOS", "%s năm %d: %s ngày" % (kh["ten_loai"], kh["nam"], d["so"]))
			hs_m._luu(doc)
			so += 1
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))
	kh["da_ghi"] = so
	return kh
