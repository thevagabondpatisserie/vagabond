"""Nhân sự bổ sung (v712, anh Việt chốt 03/12/2026, docs/nhan-su mục 10): tình trạng các nhóm của ô
Cài đặt nhân sự gom (10.2), Báo cáo nhân sự tổng quan (10.5) và mọi tệp Xuất Excel của Nhân sự (10.3).

Luật của tệp xuất (10.3): không có ảnh khuôn mặt, vị trí, lương, số giấy tờ, số tài khoản; chỉ gồm
người trong phạm vi của người bấm (dùng lại đúng hàm đọc của từng màn, không đọc riêng); bảng công
tháng chưa khoá kỳ thì dòng đầu tệp ghi rõ.

Phần đầu là phép THUẦN (không chạm Frappe), ca kiểm ở khung/kiem_thu/thu_nhan_su_them_712.py.
"""

import datetime
import json

from vagabond import cham_cong as cc

# ------------------------------------------------------------- thuần: tình trạng nhóm cài đặt

NHOM_CD = ("chung", "ho_so", "thu_viec", "diem", "ca", "cham", "yc", "bp", "quyen", "viec", "dt", "hh")


def tinh_trang_gom(cd, tho, so_mau=0, hh=None, viec=None, dt=None):
	"""THUẦN: nhãn (chữ, màu) của 11 nhóm (v752 thêm Công việc; viec: khối cong_viec đã gộp mặc định) trong ô Cài đặt nhân sự. cd: cài đặt chấm công đã gộp mặc
	định; tho: các ô Cài đặt nhân sự đã lưu (ô chưa lưu là None); hh: nhãn nhóm hoa hồng đã tính sẵn.
	Màu: g đã khai (kể cả đang dùng mặc định), r còn thiếu, x chưa khai."""
	tho = tho if isinstance(tho, dict) else {}
	tt = cc.tinh_trang_cai_dat(cd)
	ca = tt["ca"]
	if so_mau and ca[1] == "g":
		ca = ("%s, %d mẫu lịch" % (ca[0], so_mau), "g")
	quyen = len(cd.get("quyen") or {})
	return {
		"chung": ("Đã khai", "g") if str(tho.get("email_phong_nhan_su") or "").strip() else ("Thiếu email nhận", "r"),
		"ho_so": ("Đã chỉnh", "g") if tho.get("muc_ho_so") else ("Dùng mặc định", "g"),
		"thu_viec": ("Đã chỉnh", "g") if tho.get("tieu_chi_tv") else ("Dùng mặc định", "g"),
		"diem": tt["diem"],
		"ca": ca,
		"cham": ("Nhắc quên chấm: bật", "g") if cd.get("nhac_quen_cham") else ("Nhắc quên chấm: tắt", "g"),
		"yc": tt["loai_nghi"],
		"bp": tt["bo_phan"],
		"quyen": ("Đã gán %d tài khoản" % quyen, "g") if quyen else ("Chưa gán ai", "x"),
		"viec": nhan_cong_viec(viec),
		"dt": nhan_dao_tao(dt),
		"hh": tuple(hh) if hh else ("Chưa khai", "x"),
	}


def nhan_dao_tao(dem):
	"""THUẦN (v898): nhãn nhóm Pâtisserie University theo số câu hỏi từng trạng thái {cho_duyet, dung, bo}."""
	dem = dem or {}
	dung, cho = int(dem.get("dung") or 0), int(dem.get("cho_duyet") or 0)
	if cho:
		return ("%d câu chờ duyệt" % cho, "y")
	if dung:
		return ("%d câu đang dùng" % dung, "g")
	return ("Chưa có câu hỏi", "x")


def nhan_cong_viec(viec):
	"""THUẦN: nhãn nhóm Công việc (v752): số cấu hình đang bật, công tắc chặn Ra ca."""
	if not viec:
		return ("Chưa khai", "x")
	bat = len([q for q in viec.get("quy_tac") or [] if q.get("hoat_dong", 1)])
	if not bat:
		return ("Chưa giao việc nào", "x")
	return ("%d cấu hình, %s chặn Ra ca" % (bat, "có" if (viec.get("cai_dat") or {}).get("chan_ra") else "không"), "g")


# ------------------------------------------------------------- thuần: báo cáo tổng quan

TV_SAP_HET_NGAY = 30


def ds_thang(hom_nay, so=6):
	"""THUẦN: các tháng chọn được trên báo cáo, mới nhất trước."""
	d = cc.dau_thang(hom_nay)
	ra = []
	for _i in range(so):
		ra.append({"k": "%04d-%02d" % (d.year, d.month), "ten": "Tháng %d" % d.month})
		d = cc.dau_thang(d - datetime.timedelta(days=1))
	return ra


def _trong(v, d0, d1):
	d = cc.ngay(v)
	return bool(d and d0 <= d <= d1)


def nhan_bo_phan(t):
	"""THUẦN: nhãn một bộ phận trên báo cáo, từ tổng công của bộ phận."""
	# Cùng điều kiện "cần sửa" với bảng công tháng (cc.can_xem), không tính riêng ở đây.
	if cc.can_xem(t)[1] == "r":
		return "Cần sửa công", "r"
	if t["di_muon"] >= 3 and t["so_ca"] and t["di_muon"] * 10 > t["so_ca"]:
		return "Đi muộn nhiều", "y"
	return "Ổn", "g"


def tinh_bao_cao(nv, nghi_viec, ca_tinh, phep, d0, d1, hom_nay, ten_bp=None):
	"""THUẦN: gộp số liệu một tháng theo bộ phận.
	nv: dòng của ô Nhân viên (bo_phan, ten_bo_phan, nhom, ngay_vao, het_thu_viec, ho_ten, chu, mau).
	nghi_viec: [{bo_phan, ngay}] người có ngày làm cuối. ca_tinh: [(bo_phan, ca đã tính)].
	phep: [(bo_phan, số ngày nghỉ đã duyệt rơi trong tháng)]. Trả {bo_phan: [...], tong, thu_viec}."""
	ten_bp = dict(ten_bp or {})
	bp = {}

	def o(ma):
		return bp.setdefault(ma or "", {"ma": ma or "", "quan_so": 0, "moi": 0, "nghi": 0, "phep": 0, "ds": []})

	tv = []
	for r in nv or []:
		if r.get("ten_bo_phan"):
			ten_bp.setdefault(r.get("bo_phan") or "", r["ten_bo_phan"])
		x = o(r.get("bo_phan"))
		if r.get("nhom") != "nghi":
			x["quan_so"] += 1
			if _trong(r.get("ngay_vao"), d0, d1):
				x["moi"] += 1
		het = cc.ngay(r.get("het_thu_viec"))
		if r.get("nhom") == "thu_viec" and het and het <= hom_nay + datetime.timedelta(days=TV_SAP_HET_NGAY):
			qua = het < hom_nay
			tv.append({"ho_ten": r.get("ho_ten") or "", "ten_bo_phan": r.get("ten_bo_phan") or "", "het": str(het),
				"ngay": het.strftime("%d/%m"), "chu": "Quá hạn" if qua else "Còn %d ngày" % (het - hom_nay).days,
				"mau": "r" if qua else "y"})
	for r in nghi_viec or []:
		if _trong(r.get("ngay"), d0, d1):
			o(r.get("bo_phan"))["nghi"] += 1
	for ma, t in ca_tinh or []:
		o(ma)["ds"].append(t)
	for ma, n in phep or []:
		o(ma)["phep"] += n
	dong = []
	for ma, x in bp.items():
		t = cc.tong_hop(x.pop("ds"))
		chu, mau = nhan_bo_phan(t)
		x.update(ten=ten_bp.get(ma) or ma or "Chưa có bộ phận", gio_cong=t["gio"], di_muon=t["di_muon"], so_ca=t["so_ca"],
			quen_cham=t["quen_vao"] + t["quen_ra"], chu=chu, mau=mau)
		if not (x["quan_so"] or x["nghi"] or x["so_ca"] or x["phep"]):
			continue
		dong.append(x)
	dong.sort(key=lambda x: ({"r": 0, "y": 1, "g": 2}[x["mau"]], x["ten"]))
	tv.sort(key=lambda x: x["het"])
	return {"bo_phan": dong, "tong": tong_cua(dong), "thu_viec": tv}


def tong_cua(dong):
	"""THUẦN: dòng Cộng của các dòng bộ phận. MỘT chỗ cộng cho màn và tệp: tệp lọc chip nào thì
	cộng lại đúng các dòng đó (Codex #649)."""
	t = {"quan_so": 0, "moi": 0, "nghi": 0, "gio_cong": 0.0, "di_muon": 0, "phep": 0}
	for x in dong or []:
		for k in ("quan_so", "moi", "nghi", "di_muon", "phep"):
			t[k] += x[k]
		t["gio_cong"] = round(t["gio_cong"] + x["gio_cong"], 2)
	return t


# ------------------------------------------------------------- thuần: các bảng xuất Excel

# Chữ không được có trong tiêu đề cột của bất kỳ tệp xuất nào (10.3); ca kiểm dò đủ mọi bảng.
COT_CAM = ("lương", "ảnh", "vị trí", "toạ độ", "căn cước", "giấy tờ", "tài khoản", "số điện thoại", "địa chỉ")


def _dmy(v):
	d = cc.ngay(v)
	return d.strftime("%d/%m/%Y") if d else ""


def bang_ngay_xuat(dong, ngay_xem):
	"""THUẦN: bảng chấm công một ngày, mỗi ca một dòng."""
	ra = [["Bảng chấm công ngày %s" % _dmy(ngay_xem)],
		["Họ tên", "Bộ phận", "Ca", "Giờ ca", "Chấm vào", "Chấm ra", "Giờ vào đã sửa", "Giờ ra đã sửa", "Tình trạng", "Giờ công", "Công"]]
	for d in dong or []:
		ra.append([d.get("ho_ten") or "", d.get("ten_bo_phan") or d.get("bo_phan") or "", d.get("ten_ca") or "", d.get("gio") or "",
			d.get("vao") or "", d.get("ra") or "", d.get("sua_vao") or "", d.get("sua_ra") or "", d.get("chu") or "",
			d.get("gio_cong") or 0, d.get("cong") or 0])
	return ra


def nhan_vien_xuat(dong, hom_nay):
	"""THUẦN: danh sách nhân viên (không có lương, giấy tờ, liên lạc)."""
	ra = [["Danh sách nhân viên tới ngày %s" % _dmy(hom_nay)], ["Họ tên", "Bộ phận", "Chức danh", "Ngày vào làm", "Hết thử việc", "Tình trạng", "Ghi chú"]]
	for d in dong or []:
		ra.append([d.get("ho_ten") or "", d.get("ten_bo_phan") or d.get("bo_phan") or "", d.get("chuc_danh") or "", _dmy(d.get("ngay_vao")),
			_dmy(d.get("het_thu_viec")), d.get("chu") or "", d.get("phu") or ""])
	return ra


def lich_tuan_xuat(dong, tuan, ten_diem, ten_bp, ten_ca=None):
	"""THUẦN: lịch một tuần của một điểm làm và bộ phận, mỗi người mỗi ca một dòng."""
	bd = cc.ngay(tuan)
	ten_ca = ten_ca or {}
	ra = [["Lịch tuần %s tới %s. %s" % (_dmy(bd), _dmy(bd + datetime.timedelta(days=6)), " · ".join(x for x in (ten_diem, ten_bp) if x))],
		["Ngày", "Thứ", "Ca", "Giờ vào", "Giờ ra", "Họ tên", "Trạng thái"]]
	for d in sorted(dong or [], key=lambda x: (x.get("ngay") or "", x.get("gio_vao") or "", x.get("ho_ten") or "")):
		ng = cc.ngay(d.get("ngay"))
		ra.append([_dmy(ng), cc.THU[ng.weekday()] if ng else "", ten_ca.get(d.get("ca")) or ("Ca phát sinh" if d.get("phat_sinh") else ""),
			d.get("gio_vao") or "", d.get("gio_ra") or "", d.get("ho_ten") or "", d.get("trang_thai") or ""])
	return ra


def don_xuat(dong, tu, den, ten_bp=None):
	"""THUẦN: các đơn đã duyệt trong khoảng ngày, có cột Lý do (anh Việt chốt 03/12/2026)."""
	ten_bp = ten_bp or {}
	ra = [["Đơn đã duyệt từ %s tới %s" % (_dmy(tu), _dmy(den))], ["Ngày", "Họ tên", "Bộ phận", "Loại đơn", "Nội dung", "Lý do", "Gửi lúc"]]
	for d in dong or []:
		ra.append([_dmy(d.get("ngay")), d.get("ho_ten") or "", ten_bp.get(d.get("bo_phan")) or d.get("bo_phan") or "",
			d.get("ten_loai") or "", d.get("tom_tat") or "", d.get("ly_do") or "", d.get("creation") or ""])
	return ra


def bao_cao_xuat(bc):
	"""THUẦN: báo cáo nhân sự tổng quan: một bảng theo bộ phận, một bảng thử việc sắp hết hạn."""
	ra = [["Báo cáo nhân sự %s. Số liệu tính tới %s.%s" % (bc.get("ten_thang") or "", bc.get("tinh_toi") or "",
		(" Giờ công, đi muộn, phép chỉ tính %s." % bc["ten_diem"]) if bc.get("ten_diem") else "")],
		["Bộ phận", "Đang làm", "Người mới", "Nghỉ việc", "Giờ công", "Lần đi muộn", "Lần quên chấm", "Ngày phép đã dùng", "Tình trạng"]]
	for x in bc.get("bo_phan") or []:
		ra.append([x["ten"], x["quan_so"], x["moi"], x["nghi"], x["gio_cong"], x["di_muon"], x.get("quen_cham", 0), x["phep"], x["chu"]])
	t = bc.get("tong") or {}
	ra.append(["Cộng", t.get("quan_so", 0), t.get("moi", 0), t.get("nghi", 0), t.get("gio_cong", 0), t.get("di_muon", 0), "", t.get("phep", 0), ""])
	if bc.get("thu_viec"):
		ra += [[], ["Thử việc sắp hết hạn"], ["Họ tên", "Bộ phận", "Hết thử việc", "Tình trạng"]]
		for x in bc["thu_viec"]:
			ra.append([x["ho_ten"], x["ten_bo_phan"], _dmy(x.get("het")), x["chu"]])
	return ra


CHI_TOI_DA = 5000


def loc_theo_chi(dong, chi, khoa):
	"""THUẦN: giữ đúng các dòng màn đang hiện. chi: danh sách khoá app gửi lên (None là không lọc,
	danh sách rỗng là màn đang không có dòng nào). Chỉ THU HẸP tập dòng máy chủ đã lọc theo quyền,
	không bao giờ thêm dòng: khoá lạ bị bỏ qua. Trả (lỗi, dòng)."""
	if chi is None:
		return "", list(dong or [])
	if not isinstance(chi, list) or len(chi) > CHI_TOI_DA:
		return "Danh sách dòng cần xuất không đúng.", []
	giu = {str(x) for x in chi}
	return "", [d for d in dong or [] if str(d.get(khoa)) in giu]


def loc_bo_phan(dong, loc):
	"""THUẦN: lọc dòng bộ phận như chip trên màn (can: đỏ hoặc vàng; on: xanh)."""
	if loc == "can":
		return [x for x in dong if x["mau"] in ("r", "y")]
	if loc == "on":
		return [x for x in dong if x["mau"] == "g"]
	return list(dong)


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402


def _kiem_kt_gd():
	if not cc.la_ke_toan_gd():
		frappe.throw("Màn này chỉ mở cho Kế toán và giám đốc.", frappe.PermissionError)


@frappe.whitelist()
def cai_dat_tong_quan():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSCD", lambda: None)
	if not cc.la_cai_dat_ns():
		# Cửa cũ quyết định cả câu lỗi khi chưa áp dụng hoặc ngoài ảnh chụp.
		kiem_doc_o("NSCD", _doc_cai_dat_tong_quan)
		return cc._cai_dat_chi_doc()
	return _doc_cai_dat_tong_quan()


def _doc_cai_dat_tong_quan():
	"""Tình trạng 10 nhóm của ô Cài đặt nhân sự (chỉ đọc; sửa ở màn của từng nhóm)."""
	if not cc.la_cai_dat_ns():
		frappe.throw("Cài đặt nhân sự chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.", frappe.PermissionError)
	from vagabond import onboard
	hh = None
	try:
		from vagabond import kpi
		cf = kpi.cau_hinh()
		if cf.get("bac"):
			hh = ("Bậc cần xem lại", "r") if kpi.kiem_bac(cf.get("bac"), cf.get("san")) else ("Đã khai bậc", "g")
	except Exception:
		hh = None
	try:
		from vagabond import cong_viec
		viec = cong_viec.cai_dat()
	except Exception:
		viec = None
	try:
		from vagabond import dem_nhom
		dt = dem_nhom.dem_theo("Vagabond Cau Hoi Dao Tao", "trang_thai")
	except Exception:
		dt = None
	tinh = tinh_trang_gom(cc._cd(), onboard._cai_dat_tho(), len(cc._mau_tho()), hh, viec, dt)
	return {"tinh": {k: list(v) for k, v in tinh.items()}}


def lam_bao_cao(thang=None, diem=None, chi_hs=None, chi_nv=None, chi_lich=None, chi_yc=None, bay_gio=None, cd=None):
	"""Phần đọc của báo cáo (đã kiểm quyền ở chỗ gọi). chi_*: ca bench truyền đúng bản ghi của ca.
	diem: chỉ lọc giờ công, đi muộn, phép (lịch và yêu cầu có điểm làm); quân số tính toàn tiệm."""
	from vagabond import thu_viec, yeu_cau_ns as yc
	bg = cc.luc(bay_gio) or cc._bay_gio()
	hn = bg.date()
	d0 = cc.thang_xem(thang, hn) if thang else cc.dau_thang(hn)
	if not d0:
		frappe.throw("Tháng phải dạng 2026-11 và không sau tháng này.")
	d1 = cc.cuoi_thang(d0)
	cd = cd or cc._cd()
	ds_diem = [{"ma": d["ma"], "ten": d["ten"]} for d in cd["diem"] if d.get("hoat_dong")]
	if diem and diem not in [d["ma"] for d in ds_diem]:
		frappe.throw("Không thấy điểm làm.")
	nv = thu_viec.danh_sach_nv(cc._vai(), chi_hs=chi_hs, chi_nv=chi_nv)["dong"]
	loc_e = {"relieving_date": ["between", [d0, d1]]}
	if chi_nv is not None:
		loc_e["name"] = ["in", list(chi_nv) or [""]]
	nghi_viec = [{"bo_phan": e.department or "", "ngay": e.relieving_date} for e in frappe.get_all("Employee", filters=loc_e,
		fields=["name", "department", "relieving_date"], limit_page_length=0)]
	lich = cc.dong_lich({"ngay": ["between", [d0, d1]], "trang_thai": ["in", [cc.DA_GUI, cc.CHO_DUYET]]}, chi_lich)
	if diem:
		lich = [r for r in lich if r.diem == diem]
	ca_tinh = [(r.bo_phan or "", t) for r, t in cc.tinh_nhieu(lich, cd, bg)]
	loc_y = {"loai": "nghi", "trang_thai": yc.DA_DUYET, "tu_ngay": ["<=", d1], "den_ngay": [">=", d0]}
	if chi_yc is not None:
		loc_y["name"] = ["in", list(chi_yc) or [""]]
	phep = [(y.bo_phan or "", yc.so_ngay_trong(y.tu_ngay, y.den_ngay, d0, d1)) for y in frappe.get_all(yc.DT, filters=loc_y,
		fields=["bo_phan", "diem", "tu_ngay", "den_ngay"], limit_page_length=0) if not diem or y.diem == diem]
	from vagabond.onboard import _ten_bp
	ma_bp = {r.get("bo_phan") for r in nv} | {x["bo_phan"] for x in nghi_viec} | {m for m, _t in ca_tinh} | {m for m, _n in phep}
	kq = tinh_bao_cao(nv, nghi_viec, ca_tinh, phep, d0, d1, hn, {m: _ten_bp(m) for m in ma_bp if m})
	kq.update(thang="%04d-%02d" % (d0.year, d0.month), ten_thang="tháng %d/%d" % (d0.month, d0.year),
		tinh_toi=bg.strftime("%H:%M ngày %d/%m/%Y"), ds_thang=ds_thang(hn), ds_diem=ds_diem, diem=diem or "",
		ten_diem=next((d["ten"] for d in ds_diem if d["ma"] == diem), ""))
	return kq


@frappe.whitelist()
def bao_cao_tong_quan(thang=None, diem=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSBAO", _kiem_kt_gd)
	if not cc.la_ke_toan_gd():
		return _bao_cao_chi_doc(thang, diem)
	return lam_bao_cao(thang, diem)


def _tep(dong, ten_tep, ten_trang):
	import base64
	from frappe.utils.xlsxutils import make_xlsx
	return {"ten": ten_tep, "tep": base64.b64encode(make_xlsx(dong, ten_trang).getvalue()).decode(), "so_dong": max(0, len(dong) - 2)}


def _chi(dong, ts, khoa):
	loi, ra = loc_theo_chi(dong, ts.get("chi"), khoa)
	if loi:
		frappe.throw(loi)
	return ra


LOAI_XUAT = ("cong_ngay", "nhan_vien", "lich_tuan", "don_da_duyet", "bao_cao")


@frappe.whitelist(methods=["POST"])
def xuat_excel(loai=None, tham_so=None):
	"""Một cửa cho các tệp Excel của Nhân sự (bảng công tháng giữ ở cham_cong.xuat). Mỗi loại gọi lại
	đúng hàm của màn tương ứng, nên quyền và phạm vi người xem trùng với màn."""
	from vagabond.quyen_vao import kiem_doc_o
	if loai == "nhan_vien":
		kiem_doc_o("NSNV", lambda: None)
	if loai == "bao_cao":
		kiem_doc_o("NSBAO", lambda: None)
	return _xuat_excel(loai, tham_so)


def _xuat_excel(loai=None, tham_so=None):
	ts = json.loads(tham_so) if isinstance(tham_so, str) and tham_so else (tham_so or {})
	if not isinstance(ts, dict) or loai not in LOAI_XUAT:
		frappe.throw("Không rõ cần xuất bảng nào.")
	from vagabond.onboard import _ten_bp
	if loai == "cong_ngay":
		kq = cc.bang_cong("hom_nay", ts.get("ngay"))
		dong = _chi(kq["dong"], ts, "ma")
		for d in dong:
			d["ten_bo_phan"] = _ten_bp(d["bo_phan"]) if d.get("bo_phan") else ""
		return _tep(bang_ngay_xuat(dong, kq["ngay"]), "cham-cong-%s.xlsx" % kq["ngay"], "Cham cong ngay")
	if loai == "nhan_vien":
		from vagabond import thu_viec
		thu_viec._kiem_nv(thu_viec._vai())
		kq = thu_viec._doc_nhan_vien(thu_viec._vai())
		return _tep(nhan_vien_xuat(_chi(kq["dong"], ts, "k"), kq["hom_nay"]), "nhan-vien-%s.xlsx" % kq["hom_nay"], "Nhan vien")
	if loai == "lich_tuan":
		kq = cc.xep_lich_xem(ts.get("tuan"), ts.get("diem"), ts.get("bo_phan"))
		ten_diem = next((d["ten"] for d in kq["ds_diem"] if d["ma"] == kq["diem"]), "")
		ten_bp = next((b["ten"] for b in kq["ds_bo_phan"] if b["ma"] == kq["bo_phan"]), "")
		return _tep(lich_tuan_xuat(kq["dong"], kq["tuan"], ten_diem, ten_bp, {c["ma"]: c["ten"] for c in kq["ca"]}),
			"lich-tuan-%s.xlsx" % kq["tuan"], "Lich tuan")
	if loai == "don_da_duyet":
		from vagabond import yeu_cau_ns as yc
		# Cùng khoảng ngày mặc định với màn (ds_duyet không tham số), rồi giữ đúng các đơn đang hiện.
		kq = yc.ds_duyet("da_duyet")
		dong = _chi([d for d in kq["dong"] if d["tt"] == yc.DA_DUYET], ts, "ma")
		ngay_ds = sorted(cc.ngay(d["ngay"]) for d in dong if cc.ngay(d["ngay"])) or [cc._hom_nay()]
		tu, den = ngay_ds[0], ngay_ds[-1]
		return _tep(don_xuat(dong, tu, den, {d["bo_phan"]: _ten_bp(d["bo_phan"]) for d in dong if d.get("bo_phan")}),
			"don-da-duyet-%s-%s.xlsx" % (tu, den), "Don da duyet")
	_kiem_kt_gd()
	bc = lam_bao_cao(ts.get("thang"), ts.get("diem"))
	bc["bo_phan"] = loc_bo_phan(bc["bo_phan"], ts.get("loc"))
	bc["tong"] = tong_cua(bc["bo_phan"])
	return _tep(bao_cao_xuat(bc), "bao-cao-nhan-su-%s.xlsx" % bc["thang"], "Bao cao nhan su")


@frappe.whitelist(methods=["POST"])
def xuat_nhan_vien(tham_so=None):
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond import thu_viec
	kiem_doc_o("NSNV", lambda: None)
	thu_viec._kiem_nv(thu_viec._vai())
	return _xuat_excel("nhan_vien", tham_so)


@frappe.whitelist(methods=["POST"])
def xuat_bao_cao(tham_so=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSBAO", lambda: None)
	_kiem_kt_gd()
	return _xuat_excel("bao_cao", tham_so)


def _bao_cao_chi_doc(thang, diem):
	from vagabond.ncc import _cong_ty_doc
	from vagabond import ho_so_nhan_su as hs, yeu_cau_ns as yc
	ct = _cong_ty_doc()
	from vagabond.bo_phan_chung import ma_cong_ty
	bp = ma_cong_ty(cong_ty=ct)
	nv = frappe.get_all("Employee", filters={"company": ct}, pluck="name", limit_page_length=0)
	hoso = [r["name"] for r in hs._tom_tat_cong_ty(ct)]
	loc = {"nhan_vien": ["in", nv or [""]], "bo_phan": ["in", bp or [""]]}
	lich = frappe.get_all(cc.DT_LICH, filters=loc, pluck="name", limit_page_length=0)
	ycau = frappe.get_all(yc.DT, filters=loc, pluck="name", limit_page_length=0)
	d = lam_bao_cao(thang, diem, chi_hs=hoso, chi_nv=nv, chi_lich=lich, chi_yc=ycau)
	# Chỉ số lượng và ngày, không chuyển tiếp cấu hình điểm hoặc nhận xét.
	return {"chi_doc": 1, "thang": d["thang"], "bo_phan": [{k: r.get(k) for k in
		("ma", "ten", "quan_so", "moi", "nghi", "phep", "gio_cong", "di_muon", "so_ca", "quen_cham")}
		for r in d.get("bo_phan") or []], "thu_viec": [{k: r.get(k) for k in ("ho_ten", "ten_bo_phan", "het")}
		for r in d.get("thu_viec") or []]}
