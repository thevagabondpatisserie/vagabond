"""v794 Phiếu biến động nhân sự: báo nghỉ việc, đổi lương, phụ cấp, cấp quản lý, loại nhân viên,
bộ phận, địa điểm. Có bước duyệt của Kế toán hoặc giám đốc.

Anh Việt chốt 11/12/2026 (docs/nhan-su/ke-hoach-tu-dong-thay-adecco-12-2026.md mục 4): Phòng Nhân
sự bên ngoài không thao tác trên app nữa; quản lý (người phụ trách bộ phận, người được gán ô Nhân
viên ở Quyền nhân sự) đề xuất, Kế toán hoặc giám đốc duyệt, máy áp vào đúng ngày hiệu lực và đưa
vào trang Biến động trong tháng của tệp tính lương.

Áp dụng:
- Thay đổi: từ ngày hiệu lực, ghi lên hồ sơ nhân sự và hồ sơ Nhân viên (bộ phận, cấp quản lý, loại
  nhân viên, địa điểm). Lương, phụ cấp nằm ở chính phiếu (nguồn "lương hiện tại" cho phiếu sau và
  tệp tính lương). Cấp quản lý khác Nhân viên thì cấp thêm quyền như màn Mời nhân viên (chỉ thêm, không thu).
- Nghỉ việc: duyệt xong huỷ ca sau ngày làm cuối chưa chấm; hết ngày làm cuối thì hồ sơ Nhân viên
  thành Đã nghỉ (Left, ngày nghỉ việc), tắt tài khoản app từ hôm sau. Ghi ngày nhân viên báo để
  tính số ngày báo trước (Điều 35 Bộ luật Lao động 2019). Không trừ lương (Điều 127).
"""
import datetime
import json

NGHI = "Nghỉ việc"
DOI = "Thay đổi"
LOAI = (NGHI, DOI)
CHO = "Chờ duyệt"
DUYET = "Đã duyệt"
AP = "Đã áp dụng"
TU_CHOI = "Từ chối"
HUY = "Đã huỷ"
MAU = {CHO: "y", DUYET: "b", AP: "g", TU_CHOI: "r", HUY: "x"}
CACH_LUONG = ("Theo tháng", "Theo giờ")
# Ô thay đổi: (mã, tên trên màn). Lương đi một cặp cách tính và số tiền.
O_DOI = (("cach_luong", "Cách tính lương"), ("luong", "Lương"), ("ten_phu_cap", "Tên phụ cấp"), ("phu_cap", "Phụ cấp"),
	("chuc_vu", "Cấp quản lý"), ("loai_nv", "Loại nhân viên"), ("bo_phan", "Bộ phận"), ("chi_nhanh", "Địa điểm"))
TEN_O = dict(O_DOI)
O_LUONG = ("cach_luong", "luong", "ten_phu_cap", "phu_cap")
LUI_TOI_DA = 62   # ngày hiệu lực lùi tối đa bao nhiêu ngày (ghi bù việc đã xảy ra)
TOI_DA_TIEN = 1000000000


# ------------------------------------------------------------- thuần

def _ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def _chu(v, toi_da=200):
	return " ".join(str(v if v is not None else "").split())[:toi_da]


def _tien(v):
	"""THUẦN: số tiền người gõ ("8.000.000", "8000000") thành số nguyên; rỗng là None; sai là False."""
	s = str(v if v is not None else "").replace(".", "").replace(",", "").replace(" ", "").replace("đ", "")
	if not s:
		return None
	try:
		n = int(float(s))
	except ValueError:
		return False
	return n if 0 <= n <= TOI_DA_TIEN else False


def kiem_phieu(loai, du, cu, hom_nay, chon):
	"""THUẦN: kiểm phiếu gửi lên. du: dữ liệu màn; cu: giá trị đang có của người đó (lương hiện tại
	và ô hồ sơ); chon: {chuc_vu: {mã: tên}, loai_nv: [..], bo_phan: {mã: tên}, chi_nhanh: [..]}.
	Trả (lỗi, giá trị để lưu {ngay_hieu_luc, ngay_bao, ly_do, moi})."""
	if loai not in LOAI:
		return "Chọn loại phiếu: Nghỉ việc hoặc Thay đổi.", None
	du = du if isinstance(du, dict) else {}
	hn = _ngay(hom_nay)
	ngay = _ngay(du.get("ngay_hieu_luc"))
	if not ngay:
		return ("Chọn ngày làm việc cuối cùng." if loai == NGHI else "Chọn ngày bắt đầu áp dụng."), None
	if (hn - ngay).days > LUI_TOI_DA:
		return "Ngày hiệu lực lùi quá %d ngày. Báo Kế toán ghi bù." % LUI_TOI_DA, None
	ly_do = _chu(du.get("ly_do"), 300)
	gt = {"ngay_hieu_luc": str(ngay), "ngay_bao": None, "ly_do": ly_do, "moi": {}}
	if loai == NGHI:
		if not ly_do:
			return "Ghi lý do nghỉ việc.", None
		bao = _ngay(du.get("ngay_bao")) if du.get("ngay_bao") else None
		if du.get("ngay_bao") and not bao:
			return "Ngày nhân viên báo nghỉ không đúng dạng.", None
		if bao and bao > ngay:
			return "Ngày báo nghỉ phải trước hoặc bằng ngày làm việc cuối.", None
		if bao and bao > hn:
			return "Ngày báo nghỉ chưa tới.", None
		gt["ngay_bao"] = str(bao) if bao else None
		return "", gt
	moi = {}
	cach = du.get("cach_luong")
	if cach not in (None, ""):
		if cach not in CACH_LUONG:
			return "Cách tính lương chỉ Theo tháng hoặc Theo giờ.", None
		moi["cach_luong"] = cach
	for o in ("luong", "phu_cap"):
		if du.get(o) not in (None, ""):
			n = _tien(du.get(o))
			if n is False:
				return "%s phải là số tiền (đồng), từ 0 tới 1 tỷ." % TEN_O[o], None
			moi[o] = n
	if "ten_phu_cap" in du and du.get("ten_phu_cap") is not None:
		moi["ten_phu_cap"] = _chu(du.get("ten_phu_cap"), 80)
	if moi.get("luong") is not None and not (moi.get("cach_luong") or (cu or {}).get("cach_luong")):
		return "Chọn cách tính lương (theo tháng hay theo giờ).", None
	if moi.get("luong") == 0:
		return "Lương mới phải lớn hơn 0.", None
	for o in ("chuc_vu", "loai_nv", "bo_phan", "chi_nhanh"):
		v = du.get(o)
		if v in (None, ""):
			continue
		hop = (chon or {}).get(o) or {}
		if v not in hop:
			return "%s không có trong danh sách." % TEN_O[o], None
		moi[o] = v
	cu = cu or {}
	moi = {k: v for k, v in moi.items() if v != cu.get(k)}
	if "luong" not in moi and "cach_luong" in moi and cu.get("luong"):
		# Đổi cách tính mà giữ số tiền cũ là sai đơn vị: bắt ghi lại số tiền.
		return "Đổi cách tính lương thì ghi lại số lương mới.", None
	if not moi:
		return "Chưa có ô nào khác giá trị hiện tại.", None
	gt["moi"] = moi
	return "", gt


def so_ngay_bao_truoc(ngay_bao, ngay_cuoi):
	"""THUẦN: số ngày từ ngày báo tới ngày làm cuối (None khi chưa ghi ngày báo)."""
	a, b = _ngay(ngay_bao), _ngay(ngay_cuoi)
	if not a or not b:
		return None
	return (b - a).days


def chu_bao_truoc(n):
	"""THUẦN: dòng phụ trên phiếu nghỉ việc. Luật (Điều 35 BLLĐ 2019) đòi 3, 30 hoặc 45 ngày tuỳ loại
	hợp đồng; app không biết loại hợp đồng nên chỉ nhắc khi dưới 30 ngày, người duyệt xét."""
	if n is None:
		return "Chưa ghi ngày nhân viên báo nghỉ", "x"
	if n < 30:
		return "Báo trước %d ngày, dưới 30 ngày: xét theo loại hợp đồng (Điều 35)" % n, "y"
	return "Báo trước %d ngày" % n, "g"


def den_han(loai, ngay_hieu_luc, hom_nay):
	"""THUẦN: phiếu đã duyệt tới lúc áp chưa. Thay đổi: từ ngày hiệu lực. Nghỉ việc: từ hôm sau ngày
	làm cuối (ngày làm cuối vẫn chấm công được)."""
	d, hn = _ngay(ngay_hieu_luc), _ngay(hom_nay)
	if not d or not hn:
		return False
	return hn > d if loai == NGHI else hn >= d


def chu_gia_tri(o, v, cu=None, chon=None):
	"""THUẦN: chữ của một ô trên màn và trong tệp tính lương."""
	cu = cu or {}
	if v in (None, ""):
		return "trống"
	if o in ("luong",):
		from vagabond.luong_ky import chu_luong
		return chu_luong(cu.get("cach_luong"), v)
	if o == "phu_cap":
		from vagabond.luong_ky import so_tien
		return "%s đ" % so_tien(v)
	ten = ((chon or {}).get(o) or {})
	if isinstance(ten, dict) and v in ten:
		return ten[v]
	return str(v)


def noi_dung(cu, moi, chon=None):
	"""THUẦN: "Lương: 8.000.000 đ/tháng thành 9.000.000 đ/tháng; Cấp quản lý: Nhân viên thành ..."."""
	cu, moi = cu or {}, moi or {}
	sau = dict(cu, **moi)
	ra = []
	for o, ten in O_DOI:
		if o not in moi or o == "cach_luong" and "luong" in moi:
			continue
		ra.append("%s: %s thành %s" % (ten, chu_gia_tri(o, cu.get(o), cu, chon), chu_gia_tri(o, moi[o], sau, chon)))
	return "; ".join(ra)


def kiem_xu_ly(tt, viec, la_kt_gd, la_nguoi_de_xuat, da_ap):
	"""THUẦN: (lỗi, trạng thái mới). Duyệt, từ chối: Kế toán hoặc giám đốc khi Chờ duyệt. Huỷ: người
	đề xuất khi Chờ duyệt; Kế toán, giám đốc khi Chờ duyệt hoặc Đã duyệt chưa áp."""
	if viec == "duyet":
		if not la_kt_gd:
			return "Chỉ Kế toán và giám đốc duyệt phiếu biến động.", None
		return ("", DUYET) if tt == CHO else ("Phiếu đang %s, không duyệt được." % tt, None)
	if viec == "tu_choi":
		if not la_kt_gd:
			return "Chỉ Kế toán và giám đốc từ chối phiếu biến động.", None
		return ("", TU_CHOI) if tt == CHO else ("Phiếu đang %s, không từ chối được." % tt, None)
	if viec == "huy":
		if tt == CHO and (la_kt_gd or la_nguoi_de_xuat):
			return "", HUY
		if tt == DUYET and la_kt_gd and not da_ap:
			return "", HUY
		return "Phiếu đang %s, không huỷ được." % tt, None
	return "Việc không hợp lệ.", None


def luong_tu(nguon):
	"""THUẦN: lương hiện tại từ các nguồn theo thứ tự ưu tiên: phiếu thay đổi đã áp mới nhất có lương,
	đánh giá thử việc Đạt, đề xuất onboard. nguon: [(tên nguồn, {cach_luong, luong, ten_phu_cap,
	phu_cap})]. Ô nào nguồn trước trống thì lấy nguồn sau."""
	ra = {"cach_luong": None, "luong": None, "ten_phu_cap": None, "phu_cap": None, "nguon": ""}
	for ten, d in nguon:
		if not d:
			continue
		for o in O_LUONG:
			if ra[o] in (None, "") and d.get(o) not in (None, ""):
				ra[o] = d[o]
				if o == "luong" and not ra["nguon"]:
					ra["nguon"] = ten
	return ra


# Đánh giá thử việc chỉ thành nguồn lương khi đã duyệt (Codex #744): bản nháp, chờ duyệt, trả lại không tính.
DG_DA_DUYET = ("Đã duyệt", "Đã gửi Phòng Nhân sự", "Hoàn tất")


def chon_danh_gia(ds, hom_nay):
	"""THUẦN: trong các đánh giá thử việc Đạt (mới trước), lấy bản đầu tiên đã duyệt và đã tới ngày chính
	thức (ô trống coi như đã tới). Không có thì None."""
	hn = str(hom_nay)[:10]
	for d in ds or []:
		if d.get("trang_thai") not in DG_DA_DUYET:
			continue
		nct = str(d.get("ngay_chinh_thuc") or "")[:10]
		if nct and nct > hn:
			continue
		return d
	return None


def luong_su_kien(ng, su_kien):
	"""THUẦN (Codex #744): lương ghi cho một sự kiện của tệp tính lương lấy đúng nguồn của sự kiện,
	không lấy lương hiện tại: vào làm theo đề xuất onboard; chính thức theo đánh giá thử việc Đạt (ô
	trống lấy onboard). Phiếu thay đổi về sau không làm đổi số của sự kiện cũ."""
	ng = ng or {}
	if su_kien == "vao":
		return luong_tu(list(ng.get("ob") or []))
	return luong_tu(list(ng.get("dg") or []) + list(ng.get("ob") or []))


def dong_cho_tep(p, ma_nv, chon=None):
	"""THUẦN: một phiếu thành dòng trang Biến động của tệp tính lương."""
	cu = p.get("cu") or {}
	moi = p.get("moi") or {}
	sau = dict(cu, **moi)
	if p["loai"] == NGHI:
		n = so_ngay_bao_truoc(p.get("ngay_bao"), p.get("ngay_hieu_luc"))
		nd = "Ngày làm việc cuối %s. Lý do: %s.%s" % (str(p["ngay_hieu_luc"])[:10], p.get("ly_do") or "",
			"" if n is None else " Báo trước %d ngày." % n)
		return {"loai": "Nghỉ việc", "ma": ma_nv, "ho_ten": p.get("ho_ten"), "bo_phan": p.get("ten_bo_phan"),
			"ngay": p["ngay_hieu_luc"], "noi_dung": nd, "luong_cu": chu_gia_tri("luong", cu.get("luong"), cu) if cu.get("luong") else "",
			"luong_moi": "", "phu_cap": ""}
	co_luong = any(o in moi for o in O_LUONG)
	return {"loai": "Đổi lương" if co_luong else "Thay đổi", "ma": ma_nv, "ho_ten": p.get("ho_ten"), "bo_phan": p.get("ten_bo_phan"),
		"ngay": p["ngay_hieu_luc"], "noi_dung": noi_dung(cu, moi, chon),
		"luong_cu": chu_gia_tri("luong", cu.get("luong"), cu) if cu.get("luong") else "",
		"luong_moi": chu_gia_tri("luong", sau.get("luong"), sau) if "luong" in moi or "cach_luong" in moi else "",
		"phu_cap": ("%s %s" % (sau.get("ten_phu_cap") or "", chu_gia_tri("phu_cap", sau.get("phu_cap")))).strip()
			if ("phu_cap" in moi or "ten_phu_cap" in moi) and sau.get("phu_cap") else ""}


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

DT = "Vagabond Bien Dong NS"
F = ["name", "loai", "trang_thai", "ho_so", "nhan_vien", "ho_ten", "bo_phan", "ten_bo_phan", "chi_nhanh", "ngay_hieu_luc", "ngay_bao",
	"ly_do", "cu", "moi", "nguoi_de_xuat", "luc_de_xuat", "nguoi_duyet", "luc_duyet", "ly_do_tu_choi", "ap_luc", "ap_ghi", "ban_luu",
	"nhat_ky", "creation"]


def _cc():
	from vagabond import cham_cong
	return cham_cong


def _hs_m():
	from vagabond import ho_so_nhan_su
	return ho_so_nhan_su


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def _hom_nay():
	return frappe.utils.getdate(frappe.utils.nowdate())


def _j(v, mac_dinh):
	if isinstance(v, (dict, list)):
		return v
	try:
		r = json.loads(v or "null")
	except ValueError:
		return mac_dinh
	return r if isinstance(r, type(mac_dinh)) else mac_dinh


def _ten_nguoi(u):
	from frappe.utils import get_fullname
	return get_fullname(u) if u else ""


def _pham_vi(vai=None):
	"""True: cả tiệm (Kế toán, giám đốc, Phòng Nhân sự xem); tập mã bộ phận; None: không có quyền."""
	return _cc().pham_vi_nv(vai)


def _kiem_xem():
	vai = _cc()._vai()
	pv = _pham_vi(vai)
	if pv is None:
		frappe.throw("Biến động nhân sự chỉ mở cho Kế toán, giám đốc, Phòng Nhân sự và người được gán ô Nhân viên ở Quyền nhân sự.",
			frappe.PermissionError)
	return vai, pv


def chi_xem(vai, la_kt_gd, pns_thao_tac):
	"""THUẦN (Codex #744): tài khoản Phòng Nhân sự khi công tắc thao tác trên app tắt chỉ XEM phiếu:
	không đề xuất, không huỷ. Kế toán, giám đốc luôn ghi được."""
	from vagabond.onboard import VAI_PNS
	return VAI_PNS in set(vai or ()) and not la_kt_gd and not pns_thao_tac


def _kiem_ghi(vai):
	from vagabond import onboard as ob_m
	if chi_xem(vai, _cc().la_ke_toan_gd(vai), ob_m.pns_thao_tac_duoc(vai)):
		frappe.throw("Phòng Nhân sự đang ở chế độ chỉ xem trên app (Cài đặt nhân sự). Quản lý bộ phận hoặc Kế toán lập phiếu.",
			frappe.PermissionError)


def _trong(pv, bo_phan):
	return pv is True or (bo_phan in (pv or set()))


def _thay_luong(vai):
	"""Người xem thấy lương: Kế toán, giám đốc, Phòng Nhân sự (tính lương), quản lý được gán ô Nhân viên
	(đề xuất lương như đề xuất onboard)."""
	return _pham_vi(vai) is not None


def chon_danh_muc():
	"""Danh mục cho ô chọn: cấp quản lý, loại nhân viên, bộ phận, địa điểm (theo tên trên hồ sơ)."""
	from vagabond import moi_nhan_vien as mnv
	from vagabond.onboard import _ten_bp
	hs_m = _hs_m()
	bp = {r.name: _ten_bp(r.name) for r in frappe.get_all("Department", filters={"disabled": 0, "is_group": 0}, fields=["name"],
		limit_page_length=0)}
	dd = sorted({str(x) for x in frappe.get_all(hs_m.DT, filters={"chi_nhanh": ["is", "set"]}, pluck="chi_nhanh", distinct=True,
		limit_page_length=0) if x} | {d["ten"] for d in (_cc()._cd().get("diem") or []) if d.get("ten")})
	return {"chuc_vu": {t: t for _k, t in mnv.CHUC_VU}, "loai_nv": {x: x for x in mnv.LOAI_NV}, "bo_phan": bp,
		"chi_nhanh": {x: x for x in dd}}


def nguon_luong(ho_so, onboard=None, bo=None, den_ngay=None):
	"""MỘT nơi đọc các nguồn lương của một người: {"phieu": [...], "dg": [...], "ob": [...]}, mỗi phần là
	danh sách (tên nguồn, dict lương) cho luong_tu. Lương hiện tại gộp cả ba; dòng tệp tính lương của
	từng sự kiện (Codex #744) chỉ lấy nguồn của đúng sự kiện đó. den_ngay (v944): chỉ tính nguồn có
	hiệu lực tới ngày đó, để bảng của tháng trước không mang lương mới đổi đầu tháng này."""
	nguon = []
	if ho_so:
		loc = {"loai": DOI, "trang_thai": AP, "ho_so": ho_so}
		if den_ngay:
			loc["ngay_hieu_luc"] = ["<=", str(den_ngay)[:10]]
		for p in frappe.get_all(DT, filters=loc, fields=["name", "moi"], order_by="ngay_hieu_luc desc, ap_luc desc", limit_page_length=0):
			if p.name == bo:
				continue
			m = _j(p.moi, {})
			if any(o in m for o in O_LUONG):
				nguon.append(("Phiếu %s" % p.name, {o: m.get(o) for o in O_LUONG}))
	from vagabond import thu_viec as tv
	dg = frappe.get_all(tv.DT, filters={"ho_so": ho_so, "ket_qua": tv.DAT, "luong_chinh_thuc": [">", 0], "trang_thai": ["in", list(DG_DA_DUYET)]},
		fields=["name", "trang_thai", "ngay_chinh_thuc", "luong_chinh_thuc", "ten_phu_cap", "phu_cap"], order_by="creation desc",
		limit_page_length=0) if ho_so else []
	dg = chon_danh_gia(dg, den_ngay or frappe.utils.nowdate())
	ob = None
	if onboard:
		ob = frappe.db.get_value("Vagabond Onboard", onboard, ["cach_tinh_luong", "luong_chinh_thuc", "luong_gio", "ten_phu_cap", "phu_cap"],
			as_dict=True)
	if dg:
		# Lương chính thức trong đánh giá thử việc luôn là lương tháng (thu_viec.van_ban ghi "/tháng"),
		# không theo cách tính của onboard (Codex #744).
		nguon.append(("Đánh giá thử việc", {"cach_luong": "Theo tháng", "luong": dg["luong_chinh_thuc"],
			"ten_phu_cap": dg.get("ten_phu_cap"), "phu_cap": dg.get("phu_cap")}))
	if ob:
		gio = (ob.cach_tinh_luong or "") == "Theo giờ"
		nguon.append(("Đề xuất onboard", {"cach_luong": ob.cach_tinh_luong, "luong": ob.luong_gio if gio else ob.luong_chinh_thuc,
			"ten_phu_cap": ob.ten_phu_cap, "phu_cap": ob.phu_cap}))
	return {"phieu": [x for x in nguon if x[0].startswith("Phiếu ")], "dg": [x for x in nguon if x[0] == "Đánh giá thử việc"],
		"ob": [x for x in nguon if x[0] == "Đề xuất onboard"]}


def luong_hien_tai(nhan_vien, ho_so, onboard=None, bo=None, den_ngay=None):
	"""MỘT nguồn cho lương hiện tại của một người (màn đề xuất, phiếu): phiếu đã áp mới nhất, rồi đánh
	giá thử việc Đạt đã duyệt và đã tới ngày chính thức, rồi đề xuất onboard."""
	n = nguon_luong(ho_so, onboard, bo, den_ngay)
	return luong_tu(n["phieu"] + n["dg"] + n["ob"])


def _cu_cua(hs, bo=None):
	ra = luong_hien_tai(hs.nhan_vien, hs.name, hs.onboard, bo)
	ra.update(chuc_vu=hs.chuc_vu or "", loai_nv=hs.loai_nv or "", bo_phan=hs.bo_phan or "", chi_nhanh=hs.chi_nhanh or "")
	return ra


def _hs(ma):
	hs_m = _hs_m()
	r = frappe.db.get_value(hs_m.DT, ma, ["name", "ho_ten", "nhan_vien", "bo_phan", "ten_bo_phan", "chi_nhanh", "chuc_vu", "loai_nv",
		"onboard", "nguoi_dung", "trang_thai"], as_dict=True) if ma else None
	if not r:
		frappe.throw("Không thấy hồ sơ nhân sự.")
	return r


def _dong(r, vai, nguoi, hn):
	cu, moi = _j(r.cu, {}), _j(r.moi, {})
	chu_bt = chu_bao_truoc(so_ngay_bao_truoc(r.ngay_bao, r.ngay_hieu_luc)) if r.loai == NGHI else None
	luong = _thay_luong(vai)
	if not luong:
		cu = {k: v for k, v in cu.items() if k not in O_LUONG}
		moi = {k: v for k, v in moi.items() if k not in O_LUONG}
	return {"ma": r.name, "loai": r.loai, "tt": r.trang_thai, "mau": MAU.get(r.trang_thai, "x"), "ho_ten": r.ho_ten,
		"nhan_vien": r.nhan_vien or "",
		"bo_phan": r.bo_phan or "", "ten_bo_phan": r.ten_bo_phan or "", "chi_nhanh": r.chi_nhanh or "", "ngay": str(r.ngay_hieu_luc or "")[:10],
		"ngay_bao": str(r.ngay_bao or "")[:10], "ly_do": r.ly_do or "", "noi_dung": noi_dung(cu, moi) if r.loai == DOI else "",
		"bao_truoc": chu_bt, "nguoi_de_xuat": _ten_nguoi(r.nguoi_de_xuat), "luc": str(r.luc_de_xuat or r.creation or "")[:16],
		"nguoi_duyet": _ten_nguoi(r.nguoi_duyet), "ly_do_tu_choi": r.ly_do_tu_choi or "", "ap_ghi": r.ap_ghi or "",
		"ap_luc": str(r.ap_luc or "")[:16], "ban_luu": int(r.ban_luu or 0), "nhat_ky": _j(r.nhat_ky, []),
		"duyet_duoc": 1 if (r.trang_thai == CHO and _cc().la_ke_toan_gd(vai)) else 0,
		"huy_duoc": 0 if kiem_xu_ly(r.trang_thai, "huy", _cc().la_ke_toan_gd(vai), r.nguoi_de_xuat == nguoi, bool(r.ap_luc))[0] else 1,
		"den_han": 1 if den_han(r.loai, r.ngay_hieu_luc, hn) else 0}


@frappe.whitelist()
def ds(tu=None, den=None):
	"""Màn Biến động nhân sự: phiếu trong phạm vi người xem (màn lọc chip trạng thái, loại, khoảng
	ngày). Đọc đủ, không giới hạn số dòng; khoảng ngày theo ngày hiệu lực (trống là mọi lúc)."""
	from vagabond.quyen_vao import kiem_doc_o, doc_chinh_sach_hieu_luc
	kiem_doc_o("NSBD", lambda: None)
	cs = doc_chinh_sach_hieu_luc("NSBD")
	if cs is not None and "NSBD" in cs.get("pham_vi", ()) and _pham_vi() is None:
		return _ds_chi_doc(tu, den)
	return _doc_ds(tu, den)


def _doc_ds(tu=None, den=None):
	vai, pv = _kiem_xem()
	loc = {}
	if tu or den:
		loc["ngay_hieu_luc"] = ["between", [_ngay(tu) or datetime.date(2000, 1, 1), _ngay(den) or datetime.date(2100, 1, 1)]]
	hn = _hom_nay()
	nguoi = frappe.session.user
	dong = [_dong(r, vai, nguoi, hn) for r in frappe.get_all(DT, filters=loc, fields=F, order_by="ngay_hieu_luc desc, creation desc",
		limit_page_length=0) if _trong(pv, r.bo_phan)]
	# v889 (ảnh duyệt bàn giao 2/4): phiếu nghỉ việc chưa xong hiện tài sản người đó còn giữ, để Kho thu
	# về trước ngày làm cuối. Không giữ lương, giấy tờ để ép trả.
	nghi = [x for x in dong if x["loai"] == NGHI and x["tt"] in (CHO, DUYET)]
	if nghi:
		from vagabond import tai_san_ban_giao
		con = tai_san_ban_giao.con_giu_theo_nv([x["nhan_vien"] for x in nghi])
		for x in nghi:
			x["tai_san"] = con.get(x["nhan_vien"]) or []
	from vagabond import onboard as ob_m
	kt = _cc().la_ke_toan_gd(vai)
	return {"dong": dong, "ke_toan": 1 if kt else 0, "hom_nay": str(hn), "luong": 1 if _thay_luong(vai) else 0,
		"ghi": 0 if chi_xem(vai, kt, ob_m.pns_thao_tac_duoc(vai)) else 1}


@frappe.whitelist()
def nguoi_chon():
	"""Người đề xuất được: hồ sơ có hồ sơ Nhân viên đang làm, trong phạm vi người xem."""
	vai, pv = _kiem_xem()
	hs_m = _hs_m()
	ds_hs = frappe.get_all(hs_m.DT, filters={"nhan_vien": ["is", "set"]}, fields=["name", "ho_ten", "nhan_vien", "bo_phan", "ten_bo_phan",
		"chi_nhanh", "chuc_vu"], order_by="ho_ten asc", limit_page_length=0)
	tt = {e.name: e.status for e in frappe.get_all("Employee", filters={"name": ["in", [r.nhan_vien for r in ds_hs] or [""]]},
		fields=["name", "status"], limit_page_length=0)}
	return {"nguoi": [{"ma": r.name, "ho_ten": r.ho_ten, "bo_phan": r.ten_bo_phan or r.bo_phan or "", "chi_nhanh": r.chi_nhanh or "",
		"chuc_vu": r.chuc_vu or ""} for r in ds_hs if tt.get(r.nhan_vien) == "Active" and _trong(pv, r.bo_phan)]}


@frappe.whitelist()
def cu_cua(ho_so=None):
	"""Giá trị hiện tại của một người cho màn đề xuất (lương chỉ cho người thấy lương)."""
	vai, pv = _kiem_xem()
	hs = _hs(ho_so)
	if not _trong(pv, hs.bo_phan):
		frappe.throw("Người này không thuộc bộ phận bạn quản lý.", frappe.PermissionError)
	cu = _cu_cua(hs)
	cho = frappe.db.get_value(DT, {"ho_so": hs.name, "trang_thai": ["in", [CHO, DUYET]]}, ["name", "loai", "trang_thai"], as_dict=True)
	return {"cu": cu, "chon": chon_danh_muc(), "ho_ten": hs.ho_ten, "dang_mo": cho or None}


@frappe.whitelist(methods=["POST"])
def tao(ho_so=None, loai=None, du_lieu=None):
	"""Quản lý đề xuất một phiếu. Khoá hồ sơ rồi mới đọc phiếu đang mở của người đó: mỗi người chỉ
	một phiếu chưa áp (bấm hai lần, hai người cùng đề xuất chỉ ra một phiếu)."""
	vai, pv = _kiem_xem()
	_kiem_ghi(vai)
	hs_m = _hs_m()
	doc_hs = hs_m._doc_khoa(ho_so)
	if not _trong(pv, doc_hs.bo_phan):
		frappe.throw("Người này không thuộc bộ phận bạn quản lý.", frappe.PermissionError)
	if not doc_hs.nhan_vien or frappe.db.get_value("Employee", doc_hs.nhan_vien, "status") != "Active":
		frappe.throw("Người này chưa có hồ sơ Nhân viên đang làm.")
	mo = frappe.db.get_value(DT, {"ho_so": doc_hs.name, "trang_thai": ["in", [CHO, DUYET]]}, ["name", "trang_thai"], as_dict=True)
	if mo:
		frappe.throw("Người này đã có phiếu %s đang %s. Mở phiếu đó để duyệt hoặc huỷ trước." % (mo.name, mo.trang_thai))
	du = _j(du_lieu, {})
	if not _thay_luong(vai):
		du = {k: v for k, v in du.items() if k not in O_LUONG}
	hs = _hs(doc_hs.name)
	cu = _cu_cua(hs)
	loi, gt = kiem_phieu(loai, du, cu, _hom_nay(), chon_danh_muc())
	if loi:
		frappe.throw(loi)
	doc = frappe.get_doc({"doctype": DT, "loai": loai, "trang_thai": CHO, "ho_so": hs.name, "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten,
		"bo_phan": hs.bo_phan, "ten_bo_phan": hs.ten_bo_phan, "chi_nhanh": hs.chi_nhanh, "ngay_hieu_luc": gt["ngay_hieu_luc"],
		"ngay_bao": gt["ngay_bao"], "ly_do": gt["ly_do"], "cu": json.dumps(cu, ensure_ascii=False, default=str),
		"moi": json.dumps(gt["moi"], ensure_ascii=False), "nguoi_de_xuat": frappe.session.user, "luc_de_xuat": _bay_gio(), "ban_luu": 0})
	_nk(doc, "Đề xuất", noi_dung(cu, gt["moi"]) if loai == DOI else "Ngày làm cuối %s" % gt["ngay_hieu_luc"])
	doc.flags.vgb_bien_dong = True
	doc.insert(ignore_permissions=True)
	_bao_cho_duyet(doc)
	return {"ok": 1, "ma": doc.name}


def _nk(doc, viec, ghi=""):
	nk = _j(doc.get("nhat_ky"), [])
	nk.append({"luc": str(_bay_gio())[:16], "nguoi": _ten_nguoi(frappe.session.user), "viec": viec, "ghi": str(ghi or "")[:300]})
	doc.nhat_ky = json.dumps(nk[-40:], ensure_ascii=False)


def _luu(doc):
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_bien_dong = True
	doc.save(ignore_permissions=True)


def _doc_khoa(ma):
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy phiếu biến động.")
	return frappe.get_doc(DT, ma)


@frappe.whitelist(methods=["POST"])
def xu_ly(ma=None, viec=None, ly_do=None, ban_luu=None):
	"""Duyệt, từ chối, huỷ. Khoá phiếu rồi mới đọc trạng thái; màn cũ (ban_luu lệch) thì bắt mở lại.
	Duyệt phiếu đã tới hạn thì áp ngay; nghỉ việc chưa tới hạn thì huỷ trước ca sau ngày làm cuối."""
	vai, pv = _kiem_xem()
	_kiem_ghi(vai)
	doc = _doc_khoa(ma)
	if not _trong(pv, doc.bo_phan):
		frappe.throw("Phiếu này không thuộc bộ phận bạn quản lý.", frappe.PermissionError)
	if ban_luu not in (None, "") and int(ban_luu) != int(doc.ban_luu or 0):
		frappe.throw("Phiếu vừa được xử lý ở nơi khác. Mở lại để xem.")
	loi, moi_tt = kiem_xu_ly(doc.trang_thai, viec, _cc().la_ke_toan_gd(vai), doc.nguoi_de_xuat == frappe.session.user, bool(doc.ap_luc))
	if loi:
		frappe.throw(loi, frappe.PermissionError if "Chỉ" in loi else frappe.ValidationError)
	ly = _chu(ly_do, 300)
	if viec == "tu_choi" and not ly:
		frappe.throw("Ghi lý do từ chối.")
	doc.trang_thai = moi_tt
	if viec == "duyet":
		doc.nguoi_duyet = frappe.session.user
		doc.luc_duyet = _bay_gio()
		_nk(doc, "Duyệt")
	elif viec == "tu_choi":
		doc.ly_do_tu_choi = ly
		_nk(doc, "Từ chối", ly)
	else:
		_nk(doc, "Huỷ", ly)
	_luu(doc)
	ghi = ""
	# Codex #744: duyệt KHÔNG đụng lịch. Ca sau ngày làm cuối chỉ bị bỏ lúc áp (_ap_nghi), nên huỷ phiếu
	# đã duyệt chưa tới hạn thì lịch còn nguyên.
	if viec == "duyet" and den_han(doc.loai, doc.ngay_hieu_luc, _hom_nay()):
		ghi = ap(doc.name)
	return {"ok": 1, "tt": frappe.db.get_value(DT, doc.name, "trang_thai"), "ghi": ghi}


def _huy_ca_sau(doc, chi_ma=None):
	"""Huỷ ca sau ngày làm cuối chưa chấm (Nháp thì xoá như nút bỏ người ở Xếp lịch). Trả câu ghi."""
	cc = _cc()
	if not doc.nhan_vien:
		return ""
	n = 0
	for r in cc.dong_lich({"nhan_vien": doc.nhan_vien, "ngay": [">", doc.ngay_hieu_luc],
			"trang_thai": ["in", [cc.NHAP, cc.DA_GUI, cc.DANG_KY, cc.CHO_DUYET]]}, chi_ma):
		khoa = frappe.db.sql("select name, vao_luc, ra_luc, trang_thai from `tab%s` where name=%%s for update" % cc.DT_LICH, (r.name,),
			as_dict=True)
		if not khoa or khoa[0].vao_luc or khoa[0].ra_luc or khoa[0].trang_thai == cc.HUY:
			continue
		if khoa[0].trang_thai in (cc.NHAP, cc.DANG_KY):
			frappe.delete_doc(cc.DT_LICH, r.name, ignore_permissions=True, force=True)
		else:
			cc._ghi_dong(r.name, {"trang_thai": cc.HUY})
		n += 1
	return "Đã bỏ %d ca sau ngày làm cuối." % n if n else ""


def ap(ma, chi_ma=None):
	"""Áp MỘT phiếu đã duyệt tới hạn. Khoá phiếu rồi đọc lại trạng thái: đã áp (lượt khác vừa làm),
	đã huỷ thì thôi. Lỗi ghi vào phiếu (ap_ghi) và Error Log, phiếu giữ Đã duyệt để lượt sau thử lại."""
	doc = _doc_khoa(ma)
	if doc.trang_thai != DUYET or not den_han(doc.loai, doc.ngay_hieu_luc, _hom_nay()):
		return ""
	frappe.db.savepoint("vgb_bien_dong_ap")
	try:
		ghi = _ap_nghi(doc, chi_ma) if doc.loai == NGHI else _ap_doi(doc)
	except Exception as ex:
		frappe.db.rollback(save_point="vgb_bien_dong_ap")
		frappe.log_error(frappe.get_traceback(), "bien_dong_ns: áp %s" % ma)
		doc = _doc_khoa(ma)
		doc.ap_ghi = ("Chưa áp được: %s" % frappe.utils.strip_html(str(ex)))[:300]
		_luu(doc)
		return doc.ap_ghi
	doc.trang_thai = AP
	doc.ap_luc = _bay_gio()
	doc.ap_ghi = ghi[:300]
	_nk(doc, "Áp dụng", ghi)
	_luu(doc)
	return ghi


def _dong_bo_tai_khoan(doc, h, bp):
	"""Codex #746: chuyển bộ phận phải đổi cả tài khoản app (User.custom_phong_ban, custom_bo_phan), vì lọc việc
	sản xuất và chọn người nhận yêu cầu đọc các ô đó. Dùng chung đường đổi bộ phận của màn Bộ phận."""
	from vagabond import bo_phan_ns as bpn, lich_su_ns
	nguon = {"nguon": lich_su_ns.NGUON_PHIEU, "hieu_luc": doc.ngay_hieu_luc}   # cùng ngày với các mục khác của phiếu (Codex #935)
	if doc.nhan_vien and frappe.db.exists("Employee", doc.nhan_vien):
		bpn._dat_bo_phan("E:%s" % doc.nhan_vien, bp or None, **nguon)
	elif h.nguoi_dung and h.nguoi_dung not in bpn.BO_QUA_USER and frappe.db.exists("User", h.nguoi_dung):
		bpn._dat_bo_phan("U:%s" % h.nguoi_dung, bp or None, **nguon)


def _ap_doi(doc):
	hs_m = _hs_m()
	moi = _j(doc.moi, {})
	h = hs_m._doc_khoa(doc.ho_so)
	ghi = []
	from vagabond import lich_su_ns
	from vagabond.onboard import _ten_bp
	from vagabond import moi_nhan_vien as mnv
	if "bo_phan" in moi:
		h.bo_phan = moi["bo_phan"]
		h.ten_bo_phan = _ten_bp(moi["bo_phan"])
	for o in ("chuc_vu", "loai_nv", "chi_nhanh"):
		if o in moi:
			h.set(o, moi[o])
	if any(o in moi for o in ("bo_phan", "chuc_vu", "loai_nv", "chi_nhanh")):
		hs_m._ghi_nk(h, "Áp phiếu biến động %s" % doc.name, noi_dung({}, {k: v for k, v in moi.items() if k not in O_LUONG}))
		h.flags.vgb_nguon = lich_su_ns.NGUON_PHIEU
		h.flags.vgb_hieu_luc = doc.ngay_hieu_luc
		hs_m._luu(h)
	if any(o in moi for o in O_LUONG):
		lich_su_ns.ghi_luong(h, _j(doc.cu, {}), moi, doc.ngay_hieu_luc)
	if doc.nhan_vien and frappe.db.exists("Employee", doc.nhan_vien):
		e = {}
		if "bo_phan" in moi:
			e["department"] = moi["bo_phan"]
		if e:
			frappe.db.set_value("Employee", doc.nhan_vien, e)
	if "bo_phan" in moi:
		_dong_bo_tai_khoan(doc, h, moi["bo_phan"])
	if "chuc_vu" in moi:
		cv = {t: k for k, t in mnv.CHUC_VU}.get(moi["chuc_vu"], "nhan_vien")
		diem = mnv.diem_theo_ten(moi.get("chi_nhanh") or h.chi_nhanh, mnv._diem_co()) if cv == "ql_diem" else ""
		bao = mnv._cap_quyen(h.nguoi_dung, cv, h.bo_phan, diem) if h.nguoi_dung else ""
		if bao:
			ghi.append(bao)
		elif cv == "nhan_vien":
			ghi.append("Quyền nhân sự cũ giữ nguyên; cần thu lại thì Kế toán sửa ở Quyền nhân sự.")
	if any(o in moi for o in O_LUONG):
		ghi.append("Lương mới dùng từ %s trong tệp tính lương." % str(doc.ngay_hieu_luc)[:10])
	return " ".join(ghi)


VAI_KHONG_TAT = ("System Manager", "Administrator", "Giám đốc", "AP Giám đốc")


def _ap_nghi(doc, chi_ma=None):
	ghi = [x for x in (_huy_ca_sau(doc, chi_ma),) if x]
	if doc.nhan_vien and frappe.db.exists("Employee", doc.nhan_vien):
		e = frappe.get_doc("Employee", doc.nhan_vien)
		if e.status != "Left":
			e.status = "Left"
			e.relieving_date = doc.ngay_hieu_luc
			e.flags.ignore_permissions = True
			e.save(ignore_permissions=True)
			ghi.append("Hồ sơ Nhân viên thành Đã nghỉ từ %s." % str(doc.ngay_hieu_luc)[:10])
	u = frappe.db.get_value(_hs_m().DT, doc.ho_so, "nguoi_dung")
	if u and u not in ("Administrator", "Guest"):
		vai = set(frappe.get_roles(u))
		if vai & set(VAI_KHONG_TAT):
			ghi.append("Tài khoản có vai quản trị hoặc giám đốc nên không tự tắt; quản trị tắt tay nếu cần.")
		elif int(frappe.db.get_value("User", u, "enabled") or 0):
			frappe.db.set_value("User", u, "enabled", 0)
			ghi.append("Đã tắt tài khoản app.")
	return " ".join(ghi)


def ap_den_han(chi_ma=None, chi_phieu=None):
	"""Hằng ngày 00:20: áp các phiếu đã duyệt tới hạn (nghỉ việc từ hôm sau ngày làm cuối, thay đổi
	từ ngày hiệu lực). chi_phieu, chi_ma: ca bench truyền phiếu và dòng lịch của ca."""
	loc = {"trang_thai": DUYET, "ngay_hieu_luc": ["<=", _hom_nay()]}
	if chi_phieu is not None:
		loc["name"] = ["in", list(chi_phieu) or [""]]
	so = 0
	for ma in frappe.get_all(DT, filters=loc, pluck="name", order_by="ngay_hieu_luc asc", limit_page_length=0):
		try:
			if ap(ma, chi_ma) and frappe.db.get_value(DT, ma, "trang_thai") == AP:
				so += 1
		except Exception:
			frappe.log_error(frappe.get_traceback(), "bien_dong_ns: áp %s" % ma)
	return {"ap": so}


def _bao_cho_duyet(doc):
	from vagabond import kenh_zalo
	from frappe.utils import get_url
	td = "Phiếu %s chờ Kế toán duyệt: %s" % (doc.loai.lower(), doc.ho_ten)
	dong = ["Bộ phận: %s" % (doc.ten_bo_phan or doc.bo_phan or ""), "Ngày %s: %s" % ("làm cuối" if doc.loai == NGHI else "hiệu lực",
		str(doc.ngay_hieu_luc)[:10]), "Người đề xuất: %s" % _ten_nguoi(doc.nguoi_de_xuat)]
	kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", td, dong, link=get_url("/bep/bien-dong-nhan-su"),
		khoa="ns-bien-dong:%s" % doc.name, ma_tin="ns_bien_dong")


def viec(nguoi, vai):
	"""Việc cần làm: phiếu biến động chờ Kế toán hoặc giám đốc duyệt (gom một dòng)."""
	if not _cc().la_ke_toan_gd(vai):
		return []
	from vagabond import viec_tu_dong as vtd
	ds_p = frappe.get_all(DT, filters={"trang_thai": CHO}, fields=["name", "ngay_hieu_luc"], limit_page_length=0)
	if not ds_p:
		return []
	d = vtd.dong_viec("yeu_cau_ns", "bien_dong", "Biến động nhân sự chờ duyệt", "%d phiếu nghỉ việc, đổi lương, cấp quản lý" % len(ds_p),
		min(r.ngay_hieu_luc for r in ds_p), False)
	d["mo"] = "bien_dong"
	return [d]


def _chu_phu_cap(l):
	from vagabond.luong_ky import so_tien
	return ("%s %s đ" % (l.get("ten_phu_cap") or "", so_tien(l["phu_cap"]))).strip() if l.get("phu_cap") else ""


def bien_dong_thang(thang, chi_nv=None):
	"""Dòng trang Biến động trong tháng của tệp tính lương: người mới vào làm, chính thức, nghỉ việc
	(có phiếu hoặc ghi ở thử việc), phiếu thay đổi đã duyệt có hiệu lực trong tháng."""
	cc = _cc()
	d0 = cc.ngay(thang + "-01")
	d1 = cc.cuoi_thang(d0)
	hs_m = _hs_m()
	from vagabond.onboard import _ten_bp
	from vagabond.luong_ky import chu_luong
	loc_nv = {"name": ["in", list(chi_nv) or [""]]} if chi_nv is not None else {}
	ra, co_phieu_nghi = [], set()
	loc_p = {"trang_thai": ["in", [DUYET, AP]], "ngay_hieu_luc": ["between", [d0, d1]]}
	if chi_nv is not None:
		loc_p["nhan_vien"] = ["in", list(chi_nv) or [""]]
	phieu = frappe.get_all(DT, filters=loc_p, fields=F, limit_page_length=0)
	nv_ids = {p.nhan_vien for p in phieu if p.nhan_vien}
	e_all = {}
	for k, loc in (("date_of_joining", "date_of_joining"), ("final_confirmation_date", "final_confirmation_date"),
			("relieving_date", "relieving_date")):
		for e in frappe.get_all("Employee", filters=dict(loc_nv, **{loc: ["between", [d0, d1]]}),
				fields=["name", "employee_number", "employee_name", "department", "date_of_joining", "final_confirmation_date",
				"relieving_date"], limit_page_length=0):
			e_all[e.name] = e
	ma = {e.name: e.employee_number for e in frappe.get_all("Employee", filters={"name": ["in", list(nv_ids | set(e_all)) or [""]]},
		fields=["name", "employee_number"], limit_page_length=0)}
	chon = {"chuc_vu": {}, "bo_phan": {}}
	for p in phieu:
		d = {"loai": p.loai, "ho_ten": p.ho_ten, "ten_bo_phan": p.ten_bo_phan or _ten_bp(p.bo_phan), "ngay_hieu_luc": p.ngay_hieu_luc,
			"ngay_bao": p.ngay_bao, "ly_do": p.ly_do, "cu": _j(p.cu, {}), "moi": _j(p.moi, {})}
		if d["moi"].get("bo_phan"):
			chon["bo_phan"][d["moi"]["bo_phan"]] = _ten_bp(d["moi"]["bo_phan"])
		if d["cu"].get("bo_phan"):
			chon["bo_phan"][d["cu"]["bo_phan"]] = _ten_bp(d["cu"]["bo_phan"])
		ra.append(dict(dong_cho_tep(d, ma.get(p.nhan_vien) or "", chon), nhan_vien=p.nhan_vien or ""))
		if p.loai == NGHI:
			co_phieu_nghi.add(p.nhan_vien)
	hs = {r.nhan_vien: r for r in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", list(e_all) or [""]]},
		fields=["name", "nhan_vien", "onboard", "ho_ten"], limit_page_length=0)}
	for e in e_all.values():
		h = hs.get(e.name)
		bp = _ten_bp(e.department) if e.department else ""
		base = {"nhan_vien": e.name, "ma": e.employee_number or e.name, "ho_ten": e.employee_name or (h.ho_ten if h else ""), "bo_phan": bp}
		ng = nguon_luong(h.name, h.onboard) if h else {"phieu": [], "dg": [], "ob": []}
		luong_vao, luong_ct = luong_su_kien(ng, "vao"), luong_su_kien(ng, "chinh_thuc")
		if e.date_of_joining and d0 <= cc.ngay(e.date_of_joining) <= d1:
			ob = frappe.db.get_value("Vagabond Onboard", h.onboard, ["ty_le_thu_viec", "thang_thu_viec"], as_dict=True) if h and h.onboard else None
			nd = "Vào làm"
			if ob and ob.thang_thu_viec:
				nd += ", thử việc %s tháng, hưởng %s%% lương" % (ob.thang_thu_viec, int(ob.ty_le_thu_viec or 100))
			ra.append(dict(base, loai="Người mới", ngay=e.date_of_joining, noi_dung=nd, luong_cu="",
				luong_moi=chu_luong(luong_vao.get("cach_luong"), luong_vao.get("luong")), phu_cap=_chu_phu_cap(luong_vao)))
		if e.final_confirmation_date and d0 <= cc.ngay(e.final_confirmation_date) <= d1:
			ra.append(dict(base, loai="Chính thức", ngay=e.final_confirmation_date, noi_dung="Hết thử việc, hưởng lương chính thức",
				luong_cu="", luong_moi=chu_luong(luong_ct.get("cach_luong"), luong_ct.get("luong")), phu_cap=_chu_phu_cap(luong_ct)))
		if e.relieving_date and d0 <= cc.ngay(e.relieving_date) <= d1 and e.name not in co_phieu_nghi:
			ra.append(dict(base, loai="Nghỉ việc", ngay=e.relieving_date, noi_dung="Ngày làm việc cuối %s (ghi ở thử việc hoặc hồ sơ Nhân viên)"
				% str(e.relieving_date)[:10], luong_cu="", luong_moi="", phu_cap=""))
	return ra


def _ds_chi_doc(tu, den):
	from vagabond.ncc import _cong_ty_doc
	from vagabond import ho_so_nhan_su as hs
	nv = {r["name"]: r for r in hs._tom_tat_cong_ty(_cong_ty_doc())}
	loc = {"ho_so": ["in", list(nv) or [""]]}
	if tu or den:
		loc["ngay_hieu_luc"] = ["between", [_ngay(tu) or datetime.date(2000, 1, 1), _ngay(den) or datetime.date(2100, 1, 1)]]
	ds = frappe.get_all(DT, filters=loc, fields=["name", "ho_so", "nhan_vien", "loai", "trang_thai", "ngay_hieu_luc"], order_by="ngay_hieu_luc desc", limit_page_length=0)
	return {"chi_doc": 1, "dong": [{"ma": r["name"], "ho_ten": nv[r["ho_so"]].get("ho_ten"),
		"ten_bo_phan": nv[r["ho_so"]].get("ten_bo_phan"), "loai": r.get("loai"), "tt": r.get("trang_thai"),
		"ngay": str(r.get("ngay_hieu_luc") or "")} for r in ds if r.get("nhan_vien") == nv[r["ho_so"]].get("nhan_vien")],
		"ghi": 0, "luong": 0, "ke_toan": 0, "hom_nay": str(_hom_nay())}


@frappe.whitelist()
def nguoi_chon_nsbd():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSBD", lambda: None)
	return nguoi_chon()


@frappe.whitelist()
def cu_cua_nsbd(ho_so=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSBD", lambda: None)
	return cu_cua(ho_so)
