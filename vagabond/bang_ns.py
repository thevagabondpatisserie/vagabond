"""v944 MỘT nguồn số liệu nhân sự của một tháng: trang nhân sự cho Phòng Nhân sự, tệp Excel theo cấu
trúc bảng lương và bản chụp lúc khoá kỳ đều đọc du_lieu() ở đây, nên ba nơi luôn cùng một số.

Người trong tháng: nhân viên đang làm đã vào làm tới cuối tháng, và người nghỉ việc trong tháng. Lương
lấy theo mức có hiệu lực tới cuối tháng đó (bien_dong_ns.nguon_luong, den_ngay). Phép năm cùng công
thức với màn Xin nghỉ (yeu_cau_ns.con_phep), chỉ khác là tính ngày đã nghỉ tới hết tháng đang xem.
"""
import datetime

NGHI = "Đã nghỉ"
THIEU = "Còn thiếu"
VUA_DOI = "Vừa đổi"
DU = "Đủ thông tin"
MAU = {NGHI: "x", THIEU: "r", VUA_DOI: "y", DU: "g"}
MUC_CAN = (("email", "email"), ("so_cccd", "số căn cước"), ("ngay_sinh", "ngày sinh"), ("so_tai_khoan", "tài khoản nhận lương"),
	("luong", "lương"))
VUA_DOI_NGAY = 7
# Số chỉ hiện khi mở từng người (có ghi nhật ký), không đi trong danh sách.
KIN = ("so_cccd", "ngay_cap", "so_tai_khoan", "chu_tai_khoan", "ma_so_thue", "thuong_tru", "noi_o", "nguoi_phu_thuoc", "hon_nhan")


# ------------------------------------------------------------- thuần

def thieu_gi(n):
	"""THUẦN: các mục còn thiếu để làm lương và hợp đồng."""
	return [ten for o, ten in MUC_CAN if not n.get(o)]


def duoc_hien(chon, bo_phan):
	"""THUẦN: người này có nằm trên trang và tệp gửi Phòng Nhân sự không. Kế toán chọn thì theo Kế toán;
	chưa chọn thì bộ phận Giám đốc ẩn, còn lại hiện."""
	if chon in ("Hiện", "Ẩn"):
		return chon == "Hiện"
	return " ".join(str(bo_phan or "").lower().split()) != "giám đốc"


def tinh_trang(n, vua_doi=""):
	"""THUẦN: (nhóm, chữ trên dòng). Thứ tự: đã nghỉ, còn thiếu, vừa đổi, đủ."""
	if n.get("ngay_nghi"):
		d = str(n["ngay_nghi"])[:10]
		return NGHI, "Nghỉ từ %s/%s" % (d[8:10], d[5:7])
	t = thieu_gi(n)
	if t:
		return THIEU, "Thiếu %s" % t[0] if len(t) == 1 else "Thiếu %d mục" % len(t)
	if vua_doi:
		return VUA_DOI, "Vừa đổi %s" % vua_doi.lower()
	return DU, DU


def trong_thang(vao, nghi, trang_thai, d0, d1):
	"""THUẦN: người này có nằm trong bảng của tháng [d0, d1] không."""
	if vao and vao > d1:
		return False
	if nghi and nghi < d0:
		return False
	return trang_thai == "Active" or bool(nghi)


def loai_phep_nam(loai):
	"""THUẦN: loại nghỉ là phép năm: có lương, có số ngày mỗi năm; ưu tiên tên có chữ phép."""
	ds = [l for l in loai or [] if l.get("hoat_dong", 1) and l.get("co_luong") and l.get("ngay_nam")]
	return next((l for l in ds if "phép" in str(l.get("ten") or "").lower()), ds[0] if ds else None)


def ap_dung(ln, loai_nv):
	"""THUẦN: loại nghỉ có áp cho loại nhân viên này không (cùng luật với yeu_cau_ns.phep_cua)."""
	toan = str(loai_nv or "").lower().startswith("toàn")
	return not ((ln.get("ap_dung") == "toan_tg" and not toan) or (ln.get("ap_dung") == "ban_tg" and toan))


def rai_nghi(yeu_cau, d0, d1):
	"""THUẦN: {nhân viên: {ngày: (mã loại, tên loại)}} của các yêu cầu nghỉ rơi trong [d0, d1]."""
	ra = {}
	for r in yeu_cau:
		a, b = max(r["tu_ngay"], d0), min(r["den_ngay"], d1)
		while a <= b:
			ra.setdefault(r["nhan_vien"], {})[a] = (r["loai_nghi"], r.get("ten_loai_nghi") or "")
			a += datetime.timedelta(days=1)
	return ra


def o_cham(dong, nghi_ngay, co_luong):
	"""THUẦN: ô từng ngày của trang chấm công: số giờ làm, hoặc ký hiệu nghỉ. Ngày có cả giờ làm và nghỉ
	thì ghi số giờ. dong: các ca của một người; nghi_ngay: {ngày: (mã, tên)}; co_luong: {mã: 0/1}."""
	from vagabond.tep_luong_mau import ma_nghi
	ra = {d.day: ma_nghi(ten, co_luong.get(ma, 1)) for d, (ma, ten) in (nghi_ngay or {}).items()}
	gio = {}
	for x in dong or []:
		g = float(x.get("gio_cong") or 0)
		if g > 0:
			k = int(str(x["ngay"])[8:10])
			gio[k] = round(gio.get(k, 0) + g, 2)
	ra.update(gio)
	return ra


def cho_danh_sach(n):
	"""THUẦN: một người trong danh sách của trang: bỏ mọi số kín, chỉ nói đủ hay thiếu."""
	return dict({k: v for k, v in n.items() if k not in KIN}, thieu=thieu_gi(n), du_muc=len(MUC_CAN) - len(thieu_gi(n)), tong_muc=len(MUC_CAN))


def doi_cho_danh_sach(x):
	"""THUẦN: một dòng lịch sử đi kèm danh sách. Mục thuộc số kín chỉ nói đã đổi; giá trị trước, sau chỉ
	có khi mở từng người (có ghi nhật ký)."""
	if x.get("muc") not in KIN + ("tai_khoan",):
		return x
	return dict(x, cu="", moi="Đã đổi, mở hồ sơ để xem")


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

O_HS = ["name", "nhan_vien", "ho_ten", "email", "sdt", "ngay_sinh", "gioi_tinh", "thuong_tru", "noi_o", "so_cccd", "ngay_cap",
	"ngan_hang", "so_tai_khoan", "chu_tai_khoan", "ma_so_thue", "nguoi_phu_thuoc", "hon_nhan", "ten_bo_phan", "bo_phan", "chi_nhanh",
	"chuc_vu", "loai_nv", "het_thu_viec", "onboard", "phep_ipos", "trang_ns"]


def an(nv):
	"""Những nhân viên (mã Employee) KHÔNG đưa ra ngoài. Một nguồn cho trang nhân sự và tệp tính lương."""
	from vagabond import ho_so_nhan_su as hs_m
	hs = {r.nhan_vien: r for r in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", list(nv) or [""]]},
		fields=["nhan_vien", "trang_ns", "ten_bo_phan"], order_by="creation asc", limit_page_length=0)}
	return {k for k, r in hs.items() if not duoc_hien(r.trang_ns, r.ten_bo_phan)}


def chon_nguoi(chi_hs=None):
	"""Mọi hồ sơ của người đang làm, kèm đang hiện hay ẩn: danh sách cho Kế toán chọn. chi_hs: hồ sơ của ca bench."""
	from vagabond import ho_so_nhan_su as hs_m
	loc = {"name": ["in", list(chi_hs) or [""]]} if chi_hs is not None else {}
	hs = frappe.get_all(hs_m.DT, filters=loc, fields=["name", "nhan_vien", "ho_ten", "ten_bo_phan", "trang_ns"], limit_page_length=0)
	dang = set(frappe.get_all("Employee", filters={"status": "Active", "name": ["in", [r.nhan_vien for r in hs if r.nhan_vien] or [""]]},
		pluck="name", limit_page_length=0))
	ra = [{"ma": r.name, "ho_ten": r.ho_ten or "", "bo_phan": r.ten_bo_phan or "", "hien": 1 if duoc_hien(r.trang_ns, r.ten_bo_phan) else 0}
		for r in hs if r.nhan_vien in dang]
	return sorted(ra, key=lambda x: (x["hien"], x["ho_ten"]))


def _chu_ngay(v):
	return str(v)[:10] if v else ""


def du_lieu(thang, chi_ma=None, chi_nv=None, them_nv=(), bang=None, khoang=None):
	"""Số liệu của tháng "yyyy-mm". chi_ma, chi_nv: dòng lịch và nhân viên của ca bench.
	them_nv: người phải có mặt dù đã nghỉ trước tháng, vì còn khoản tiền trả trong tháng (v1041, thưởng).
	bang (v1343, bang_cong_ngay): bảng công {nhân viên: dòng} đã lọc theo quyền của người xuất; người có trong đó luôn được giữ.
	khoang: (đầu, cuối) khi kỳ là một tuần, có thể vắt qua hai tháng."""
	from vagabond import bien_dong_ns as bd, cham_cong as cc, ho_so_nhan_su as hs_m, lich_su_ns as ls, yeu_cau_ns as yc
	from vagabond.onboard import _ten_bp
	d0 = cc.ngay(thang + "-01")
	d1 = cc.cuoi_thang(d0)
	if khoang:
		d0, d1 = khoang
	loc = {"name": ["in", list(chi_nv) or [""]]} if chi_nv is not None else {}
	nv = [e for e in frappe.get_all("Employee", filters=loc, fields=["name", "employee_number", "employee_name", "status", "department",
		"designation", "date_of_joining", "relieving_date", "final_confirmation_date"], limit_page_length=0)
		if trong_thang(e.date_of_joining, e.relieving_date, e.status, d0, d1) or e.name in them_nv]
	bo = an([e.name for e in nv]) - set(bang or ())
	nv = [e for e in nv if e.name not in bo]
	ma_nv = [e.name for e in nv]
	hs = {}
	for r in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", ma_nv or [""]]}, fields=O_HS, order_by="creation asc", limit_page_length=0):
		hs[r.nhan_vien] = r
	ob = {r.name: r for r in frappe.get_all("Vagabond Onboard", filters={"name": ["in", [h.onboard for h in hs.values() if h.onboard] or [""]]},
		fields=["name", "thoi_han_hd", "chuc_danh", "noi_lam"], limit_page_length=0)}

	dau_nam = datetime.date(d1.year, 1, 1)
	xin = frappe.get_all(yc.DT, filters={"loai": "nghi", "trang_thai": yc.DA_DUYET, "nhan_vien": ["in", ma_nv or [""]],
		"tu_ngay": ["<=", d1], "den_ngay": [">=", min(d0, dau_nam, yc.CONG_TU)]}, fields=["nhan_vien", "loai_nghi", "ten_loai_nghi", "tu_ngay", "den_ngay"],
		limit_page_length=0)
	loai = cc._cd()["loai_nghi"]
	co_luong = {l["ma"]: l.get("co_luong") for l in loai}
	phep = loai_phep_nam(loai)
	nghi_thang = rai_nghi(xin, d0, d1)
	if bang is None:
		bang = {n["nhan_vien"]: n for n in cc.lam_bang_cong("thang", thang=thang, chi_ma=chi_ma, pv=(True, set(), set()))["nguoi"]}

	doi = ls.ds(d0, d1, chi_nv=ma_nv)
	hn = cc._hom_nay()
	moc = str(hn - datetime.timedelta(days=VUA_DOI_NGAY))
	vua = {}
	for x in doi:
		if str(x.luc)[:10] >= moc:
			vua.setdefault(x.nhan_vien, x.ten_muc)
	ly_do = {r.nhan_vien: r.ly_do for r in frappe.get_all(bd.DT, filters={"loai": bd.NGHI, "trang_thai": ["in", [bd.DUYET, bd.AP]],
		"nhan_vien": ["in", ma_nv or [""]]}, fields=["nhan_vien", "ly_do"], limit_page_length=0)}

	nguoi, cham = [], {}
	for e in nv:
		h = hs.get(e.name) or frappe._dict()
		o = ob.get(h.onboard) or frappe._dict()
		l = bd.luong_hien_tai(e.name, h.name, h.onboard, den_ngay=d1) if h.name else {}
		gio = str(l.get("cach_luong") or "") == "Theo giờ"
		tong = (bang.get(e.name) or {}).get("tong") or {}
		nghi = e.relieving_date if e.relieving_date and e.relieving_date <= d1 else None  # nghỉ ở tháng sau thì tháng này vẫn là đang làm
		thu_viec = yc.dang_thu_viec(h.het_thu_viec, e.final_confirmation_date, min(d1, max(d0, hn)))
		n = {k: (_chu_ngay(h.get(k)) if k in ("ngay_sinh", "ngay_cap", "het_thu_viec") else (h.get(k) or "")) for k in O_HS
			if k not in ("name", "phep_ipos", "trang_ns", "bo_phan", "ten_bo_phan", "onboard")}
		# Ô "chuc_vu" của dòng này là cột Position của Phòng Nhân sự: chức danh (Designer...), chưa chọn chức danh thì
		# ghi cấp quản lý như trước. Giữ tên khoá vì bản chốt các tháng trước đã lưu theo khoá này.
		n.update(nhan_vien=e.name, ma=e.employee_number or e.name, ho_ten=h.ho_ten or e.employee_name or "",
			bo_phan=h.ten_bo_phan or (_ten_bp(e.department) if e.department else ""), dia_diem=h.chi_nhanh or o.noi_lam or "",
			chuc_vu=e.designation or h.chuc_vu or o.chuc_danh or "", loai=h.loai_nv or "", tinh_trang="Thử việc" if thu_viec else "Chính thức",
			ngay_vao=_chu_ngay(e.date_of_joining), ngay_nghi=_chu_ngay(nghi), ngay_chinh_thuc=_chu_ngay(e.final_confirmation_date),
			ly_do_nghi=(ly_do.get(e.name) or "") if nghi else "", han_hd=o.thoi_han_hd or "",
			cach_luong=("Lương theo giờ" if gio else "Lương theo tháng") if l.get("luong") else "", luong=float(l.get("luong") or 0) or None,
			luong_gio=float(l.get("luong") or 0) or None if gio else None, ten_phu_cap=l.get("ten_phu_cap") or "",
			phu_cap_so=float(l.get("phu_cap") or 0) or None, cong=tong.get("cong"), gio=tong.get("gio"))
		n.update(_phep(yc, phep, h, e, xin, dau_nam, d1, thu_viec))
		cham[e.name] = o_cham((bang.get(e.name) or {}).get("dong"), nghi_thang.get(e.name), co_luong)
		n["nhom"], n["chu"] = tinh_trang(n, vua.get(e.name) or "")
		n["mau"] = MAU[n["nhom"]]
		nguoi.append(n)
	nguoi.sort(key=lambda x: (x["ho_ten"] or "", x["ma"]))
	ma = {n["nhan_vien"]: n["ma"] for n in nguoi}
	thay_doi = [ls.mot_dong(x, ma.get(x.nhan_vien, "")) for x in doi]
	return {"thang": thang, "nguoi": nguoi, "cham": cham, "thay_doi": thay_doi}


def _phep(yc, ln, h, e, xin, dau_nam, d1, thu_viec):
	"""Phép năm của một người tới hết ngày d1. Loại nghỉ không áp cho người này thì để trống, không ghi 0."""
	trong = {"phep_nam": None, "phep_con": None, "phep_thang": None, "phep_theo_thang": []}
	if not ln or not ap_dung(ln, h.get("loai_nv")):
		return trong
	nv, theo = e.name, [0] * d1.month
	for ngay in (rai_nghi([r for r in xin if r["nhan_vien"] == nv and r["loai_nghi"] == ln["ma"]], dau_nam, d1).get(nv) or {}):
		theo[ngay.month - 1] += 1
	goc = yc.goc_phep(h.get("phep_ipos"), ln["ma"], e.date_of_joining, thu_viec) if ln.get("cach_cong") == "thang" else None
	if goc:
		if d1 < goc["den"]:
			return dict(trong, phep_nam=ln["ngay_nam"], phep_thang=theo[-1], phep_theo_thang=theo)
		khoang = [(r["tu_ngay"], r["den_ngay"]) for r in xin if r["nhan_vien"] == nv and r["loai_nghi"] == ln["ma"]]
		k = yc.con_dan(ln, goc, yc.theo_thang(khoang, goc["den"], d1), d1)
		return {"phep_nam": k["ngay_nam"], "phep_con": None if k["thu_viec"] else k["con_nam"], "phep_thang": theo[-1], "phep_theo_thang": theo}
	k = yc.con_phep(ln, sum(theo), theo[-1], 0, yc.doc_phep_ngoai(h.get("phep_ipos"), ln["ma"], d1.year))
	return {"phep_nam": k["ngay_nam"], "phep_con": k["con_nam"], "phep_thang": theo[-1], "phep_theo_thang": theo}
