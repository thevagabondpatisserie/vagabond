"""Phiếu phạt nhân sự (v1267, anh Việt chọn 30/12/2026: "Chỉ ghi lỗi, không tính tiền").

Phiếu lưu lỗi để đánh giá và xét thưởng Tết. KHÔNG trừ tiền (Điều 127 Bộ luật Lao động cấm phạt tiền,
cắt lương thay kỷ luật), KHÔNG trừ phép, không ghi vào công hay tệp tính lương. Quên Ra ca có luật riêng
(ca đó không công, người quên chọn trừ phép hoặc nghỉ không lương) nên không lập phiếu ở đây, tránh phạt hai lần.

Quản lý lập, Kế toán hoặc giám đốc duyệt; Kế toán, giám đốc tự lập thì ghi nhận luôn. Không ai lập, duyệt,
huỷ phiếu của chính mình. Duyệt xong nhân viên mới thấy phiếu ở Hồ sơ nhân sự của tôi, bấm Đã xem hoặc
gửi ý kiến. Phiếu nằm chung màn Biến động nhân sự (bien_dong_ns.ds), cùng phạm vi bộ phận.
"""

import datetime

CHO, DUYET, TU_CHOI, HUY = "Chờ duyệt", "Đã duyệt", "Từ chối", "Đã huỷ"
MAU = {CHO: "y", DUYET: "g", TU_CHOI: "r", HUY: "x"}
LOAI = "Phiếu phạt"   # tên loại trên màn Biến động nhân sự
MUON, SOM, NGHI, KHAC = "Đi muộn không xin phép", "Về sớm không xin phép", "Nghỉ không phép", "Lỗi khác"
LOI = (
	(MUON, "Vào ca trễ mà không có đơn xin đi muộn"),
	(SOM, "Ra ca trước giờ mà không có đơn xin về sớm"),
	(NGHI, "Có lịch mà không đi làm, không có đơn"),
	("Sai trang phục", "Thiếu đồng phục, bảng tên, nón, tạp dề"),
	("Không xong việc của ca", "Việc được giao trong ca bỏ dở, không báo"),
	("Vệ sinh, an toàn thực phẩm", "Sai quy định vệ sinh, bảo quản, hạn dùng"),
	("Làm hỏng, thất thoát", "Hư hỏng, mất hàng hoặc tài sản do bất cẩn"),
	("Thái độ, ứng xử", "Với khách hoặc với đồng nghiệp"),
	(KHAC, "Ghi rõ ở ô Sự việc"),
)
TEN_LOI = tuple(k for k, _m in LOI)
NGAY_GOI_Y = 14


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


def kiem(du, hom_nay):
	"""THUẦN: (lỗi, giá trị) của một phiếu sắp lập. Sự việc bắt buộc để nhân viên đọc hiểu được."""
	du = du or {}
	ngay, loi, mo_ta = _ngay(du.get("ngay")), str(du.get("loi") or "").strip(), str(du.get("mo_ta") or "").strip()[:500]
	if loi not in TEN_LOI:
		return "Chọn lỗi trong danh sách.", None
	if not ngay:
		return "Chọn ngày xảy ra.", None
	if ngay > hom_nay:
		return "Ngày xảy ra không được sau hôm nay.", None
	if not mo_ta:
		return "Ghi ngắn sự việc để nhân viên hiểu phiếu nói về việc gì.", None
	return "", {"ngay": ngay, "loi": loi, "mo_ta": mo_ta}


def trung(loi, dang_co):
	"""THUẦN: phiếu còn hiệu lực cùng người, cùng ngày, cùng lỗi. Lỗi khác thì một ngày có thể nhiều việc."""
	if loi == KHAC:
		return None
	for p in dang_co or []:
		if p.get("loi") == loi and p.get("trang_thai") in (CHO, DUYET):
			return p
	return None


def kiem_xu_ly(tt, viec, ke_toan, nguoi_lap, chinh_minh):
	"""THUẦN: (lỗi, trạng thái mới)."""
	if viec not in ("duyet", "tu_choi", "huy"):
		return "Thao tác không hợp lệ.", None
	if chinh_minh:
		return "Chỉ người khác mới xử lý được phiếu của bạn.", None
	if viec in ("duyet", "tu_choi"):
		if not ke_toan:
			return "Chỉ Kế toán hoặc giám đốc duyệt phiếu.", None
		if tt != CHO:
			return "Phiếu đang %s, không duyệt lại được." % tt, None
		return "", DUYET if viec == "duyet" else TU_CHOI
	if tt == CHO and (ke_toan or nguoi_lap):
		return "", HUY
	if tt == DUYET and ke_toan:
		return "", HUY
	if tt in (CHO, DUYET):
		return "Chỉ người lập (khi còn chờ duyệt), Kế toán hoặc giám đốc huỷ được phiếu.", None
	return "Phiếu đang %s, không huỷ được." % tt, None


def loi_tu_ca(t):
	"""THUẦN: các lỗi hệ thống thấy từ một ca đã tính (cham_cong.tinh_ca): [(lỗi, câu sự việc)].
	Giờ xin đi muộn, về sớm đã duyệt và phút cho phép đã trừ sẵn. Quên chấm có luật riêng nên bỏ qua."""
	k = (t or {}).get("k")
	if k == "nghi_khong_phep":
		return [(NGHI, "Có lịch %s nhưng không vào ca, không có đơn xin nghỉ.")]
	if k not in ("di_muon", "ve_som"):
		return []
	ra = []
	if int(t.get("muon") or 0) > 0:
		ra.append((MUON, "Vào ca %%s trễ %d phút, không có đơn xin đi muộn." % int(t["muon"])))
	if int(t.get("som") or 0) > 0:
		ra.append((SOM, "Ra ca %%s sớm %d phút, không có đơn xin về sớm." % int(t["som"])))
	return ra


def loc_goi_y(ca_tinh, co_don, phieu):
	"""THUẦN: gợi ý lập phiếu. ca_tinh: [(dòng lịch, ca đã tính)]; co_don: mã lịch còn đơn chờ duyệt;
	phieu: phiếu đã có, mọi trạng thái (đã từ chối, đã huỷ thì cũng không gợi ý lại việc đó)."""
	co_lich = {(p.get("lich_ca"), p.get("loi")) for p in phieu or [] if p.get("lich_ca")}
	co_ngay = {(p.get("nhan_vien"), str(p.get("ngay"))[:10], p.get("loi")) for p in phieu or []}
	ra = []
	for r, t in ca_tinh or []:
		if r.get("name") in co_don:
			continue
		for loi, cau in loi_tu_ca(t):
			ngay = str(r.get("ngay"))[:10]
			if (r.get("name"), loi) in co_lich or (r.get("nhan_vien"), ngay, loi) in co_ngay:
				continue
			ca = " ".join(x for x in (r.get("ten_ca") or "", "(%s - %s)" % (r.get("gio_vao") or "", r.get("gio_ra") or "")) if x)
			ra.append({"lich": r.get("name"), "nhan_vien": r.get("nhan_vien"), "ho_ten": r.get("ho_ten") or "", "bo_phan": r.get("bo_phan") or "",
				"ngay": ngay, "loi": loi, "mo_ta": cau % ca})
	return sorted(ra, key=lambda x: (x["ngay"], x["ho_ten"]), reverse=True)


def dem_nam(phieu, nam):
	"""THUẦN: {nhân viên: số phiếu Đã duyệt trong năm}, để đánh giá và xét thưởng Tết."""
	ra = {}
	for p in phieu or []:
		if p.get("trang_thai") == DUYET and str(p.get("ngay"))[:4] == str(nam):
			ra[p.get("nhan_vien")] = ra.get(p.get("nhan_vien"), 0) + 1
	return ra


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

DT = "Vagabond Phieu Phat"
F = ["name", "trang_thai", "ho_so", "nhan_vien", "ho_ten", "bo_phan", "ten_bo_phan", "ngay", "loi", "mo_ta", "lich_ca", "nguoi_de_xuat",
	"luc_de_xuat", "nguoi_duyet", "luc_duyet", "ly_do_tu_choi", "luc_xem", "y_kien", "luc_y_kien", "ban_luu", "creation"]


def _bd():
	from vagabond import bien_dong_ns
	return bien_dong_ns


def _nv_cua_toi():
	"""Mã Nhân viên của người đang đăng nhập: theo hồ sơ nhân sự và theo tài khoản trên Employee."""
	from vagabond import ho_so_nhan_su as hs_m
	u = frappe.session.user
	return {x for x in frappe.get_all(hs_m.DT, filters={"nguoi_dung": u, "nhan_vien": ["is", "set"]}, pluck="nhan_vien", limit_page_length=0)
		+ frappe.get_all("Employee", filters={"user_id": u}, pluck="name", limit_page_length=0) if x}


def dong_man(vai, pv, tu=None, den=None):
	"""Dòng phiếu phạt cho màn Biến động nhân sự, cùng khuôn bien_dong_ns._dong. Quyền xem đã kiểm ở
	bien_dong_ns.ds. Phiếu của chính người xem không nằm ở đây: họ đọc ở Hồ sơ nhân sự của tôi."""
	bd = _bd()
	loc = {"ngay": ["between", [_ngay(tu) or datetime.date(2000, 1, 1), _ngay(den) or datetime.date(2100, 1, 1)]]} if tu or den else {}
	cua_toi, kt, u = _nv_cua_toi(), bd._cc().la_ke_toan_gd(vai), frappe.session.user
	ds = [r for r in frappe.get_all(DT, filters=loc, fields=F, order_by="ngay desc, creation desc", limit_page_length=0)
		if bd._trong(pv, r.bo_phan) and r.nhan_vien not in cua_toi]
	nam = str(bd._hom_nay())[:4]
	dem = dem_nam(frappe.get_all(DT, filters={"trang_thai": DUYET, "nhan_vien": ["in", list({r.nhan_vien for r in ds}) or [""]],
		"ngay": ["between", [nam + "-01-01", nam + "-12-31"]]}, fields=["nhan_vien", "ngay", "trang_thai"], limit_page_length=0), nam)
	return [{"ma": r.name, "loai": LOAI, "tt": r.trang_thai, "mau": MAU.get(r.trang_thai, "x"), "ho_ten": r.ho_ten, "nhan_vien": r.nhan_vien,
		"bo_phan": r.bo_phan or "", "ten_bo_phan": r.ten_bo_phan or "", "ngay": str(r.ngay)[:10], "noi_dung": r.loi, "ly_do": r.mo_ta or "",
		"nguoi_de_xuat": bd._ten_nguoi(r.nguoi_de_xuat), "luc": str(r.luc_de_xuat or r.creation)[:16], "nguoi_duyet": bd._ten_nguoi(r.nguoi_duyet),
		"ly_do_tu_choi": r.ly_do_tu_choi or "", "luc_xem": str(r.luc_xem or "")[:16], "y_kien": r.y_kien or "", "ban_luu": int(r.ban_luu or 0),
		"nam": nam, "so_nam": dem.get(r.nhan_vien, 0), "duyet_duoc": 0 if kiem_xu_ly(r.trang_thai, "duyet", kt, False, False)[0] else 1,
		"huy_duoc": 0 if kiem_xu_ly(r.trang_thai, "huy", kt, r.nguoi_de_xuat == u, False)[0] else 1} for r in ds]


@frappe.whitelist()
def chon():
	"""Danh mục lỗi cho màn lập phiếu."""
	_bd()._kiem_xem()
	return {"loi": [{"k": k, "mo": m} for k, m in LOI], "hom_nay": str(_bd()._hom_nay())}


@frappe.whitelist()
def goi_y():
	"""Hệ thống soạn sẵn từ chấm công 14 ngày qua (tới hết hôm qua): đi muộn, về sớm, nghỉ không có đơn,
	chưa có phiếu. Chỉ gợi ý, quản lý xem rồi mới lập."""
	vai, pv = _bd()._kiem_xem()
	from vagabond import onboard as ob_m
	if _bd().chi_xem(vai, _bd()._cc().la_ke_toan_gd(vai), ob_m.pns_thao_tac_duoc(vai)):
		return {"dong": []}
	return {"dong": lam_goi_y(pv)}


def lam_goi_y(pv, chi_ma=None, cd=None, bay_gio=None):
	"""chi_ma, cd, bay_gio: ca bench truyền dòng lịch và cài đặt của ca."""
	from vagabond import ho_so_nhan_su as hs_m, yeu_cau_ns as yc
	cc = _bd()._cc()
	bg = bay_gio or cc._bay_gio()
	hn = bg.date()
	d0, d1 = hn - datetime.timedelta(days=NGAY_GOI_Y), hn - datetime.timedelta(days=1)
	cua_toi = _nv_cua_toi()
	lich = [r for r in cc.dong_lich({"ngay": ["between", [d0, d1]], "trang_thai": cc.DA_GUI}, chi_ma)
		if _bd()._trong(pv, r.bo_phan) and r.nhan_vien and r.nhan_vien not in cua_toi]
	if not lich:
		return []
	co_don = set(frappe.get_all(yc.DT, filters={"lich_ca": ["in", [r.name for r in lich]], "trang_thai": ["in", [yc.CHO_NHAN, yc.CHO_DUYET, yc.CHO_CAP_2]]},
		pluck="lich_ca", limit_page_length=0))
	nv = list({r.nhan_vien for r in lich})
	phieu = frappe.get_all(DT, filters={"nhan_vien": ["in", nv], "ngay": ["between", [d0, d1]]}, fields=["nhan_vien", "ngay", "loi", "lich_ca"],
		limit_page_length=0)
	hs = {r.nhan_vien: r for r in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", nv]}, fields=["name", "nhan_vien", "bo_phan", "ten_bo_phan"],
		order_by="creation asc", limit_page_length=0)}
	dang_lam = set(frappe.get_all("Employee", filters={"name": ["in", nv], "status": "Active"}, pluck="name", limit_page_length=0))
	ra = []
	for x in loc_goi_y(cc.tinh_nhieu(lich, cd, bg), co_don, phieu):
		r = hs.get(x["nhan_vien"])
		# Quyền lập phiếu xét theo bộ phận trên hồ sơ (tao): người vừa chuyển bộ phận thì không gợi ý cho quản lý cũ.
		if r and x["nhan_vien"] in dang_lam and _bd()._trong(pv, r.bo_phan):
			ra.append(dict(x, ho_so=r.name, ten_bo_phan=r.ten_bo_phan or ""))
	return ra


def _nk(doc, viec, ghi=""):
	_bd()._nk(doc, viec, ghi)


def _luu(doc, them=False):
	doc.flags.vgb_phieu_phat = True
	if them:
		return doc.insert(ignore_permissions=True)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	return doc.save(ignore_permissions=True)


def _doc_khoa(ma):
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy phiếu phạt.")
	return frappe.get_doc(DT, ma)


def _kiem_ban(doc, ban_luu):
	if ban_luu not in (None, "") and int(ban_luu) != int(doc.ban_luu or 0):
		frappe.throw("Phiếu vừa được xử lý ở nơi khác. Mở lại để xem.")


@frappe.whitelist(methods=["POST"])
def tao(ho_so=None, du_lieu=None):
	"""Lập phiếu. Khoá hồ sơ rồi mới đọc phiếu cùng ngày: bấm hai lần hay hai quản lý cùng lập chỉ ra một."""
	bd = _bd()
	vai, pv = bd._kiem_xem()
	bd._kiem_ghi(vai)
	hs = bd._hs_m()._doc_khoa(ho_so)
	if not bd._trong(pv, hs.bo_phan):
		frappe.throw("Người này không thuộc bộ phận bạn quản lý.", frappe.PermissionError)
	if not hs.nhan_vien or frappe.db.get_value("Employee", hs.nhan_vien, "status") != "Active":
		frappe.throw("Người này chưa có hồ sơ Nhân viên đang làm.")
	if hs.nhan_vien in _nv_cua_toi():
		frappe.throw("Không lập phiếu cho chính mình.", frappe.PermissionError)
	du = bd._j(du_lieu, {})
	loi, gt = kiem(du, bd._hom_nay())
	if loi:
		frappe.throw(loi)
	lich = str(du.get("lich") or "")[:140]
	if lich:
		r = frappe.db.get_value(bd._cc().DT_LICH, lich, ["nhan_vien", "ngay"], as_dict=True)
		if not r or r.nhan_vien != hs.nhan_vien or _ngay(r.ngay) != gt["ngay"]:
			lich = ""   # đã đổi người hoặc đổi ngày so với dòng gợi ý: phiếu tay
	cu = trung(gt["loi"], frappe.get_all(DT, filters={"nhan_vien": hs.nhan_vien, "ngay": gt["ngay"]}, fields=["name", "loi", "trang_thai"],
		limit_page_length=0))
	if cu:
		frappe.throw("Ngày này đã có phiếu %s cùng lỗi, đang %s." % (cu["name"], cu["trang_thai"]))
	kt = bd._cc().la_ke_toan_gd(vai)
	doc = frappe.get_doc(dict(gt, doctype=DT, trang_thai=DUYET if kt else CHO, ho_so=hs.name, nhan_vien=hs.nhan_vien, ho_ten=hs.ho_ten,
		bo_phan=hs.bo_phan, ten_bo_phan=hs.ten_bo_phan, lich_ca=lich, nguoi_de_xuat=frappe.session.user, luc_de_xuat=bd._bay_gio(), ban_luu=0))
	_nk(doc, "Lập phiếu", gt["loi"])
	if kt:
		doc.nguoi_duyet, doc.luc_duyet = frappe.session.user, bd._bay_gio()
	_luu(doc, True)
	if kt:
		_bao_nhan_vien(doc)
	return {"ok": 1, "ma": doc.name, "tt": doc.trang_thai}


@frappe.whitelist(methods=["POST"])
def xu_ly(ma=None, viec=None, ly_do=None, ban_luu=None):
	"""Duyệt, từ chối, huỷ. Khoá phiếu rồi mới đọc trạng thái."""
	bd = _bd()
	vai, pv = bd._kiem_xem()
	bd._kiem_ghi(vai)
	doc = _doc_khoa(ma)
	if not bd._trong(pv, doc.bo_phan):
		frappe.throw("Phiếu này không thuộc bộ phận bạn quản lý.", frappe.PermissionError)
	_kiem_ban(doc, ban_luu)
	loi, moi = kiem_xu_ly(doc.trang_thai, viec, bd._cc().la_ke_toan_gd(vai), doc.nguoi_de_xuat == frappe.session.user,
		doc.nhan_vien in _nv_cua_toi())
	if loi:
		frappe.throw(loi, frappe.PermissionError if loi.startswith("Chỉ") else frappe.ValidationError)
	ly = str(ly_do or "").strip()[:300]
	da_bao = doc.trang_thai == DUYET
	if (viec == "tu_choi" or da_bao) and not ly:
		frappe.throw("Ghi lý do %s." % ("từ chối" if viec == "tu_choi" else "huỷ, nhân viên sẽ đọc được"))
	doc.trang_thai = moi
	if viec == "duyet":
		doc.nguoi_duyet, doc.luc_duyet = frappe.session.user, bd._bay_gio()
	else:
		doc.ly_do_tu_choi = ly
	_nk(doc, {"duyet": "Duyệt", "tu_choi": "Từ chối", "huy": "Huỷ"}[viec], ly)
	_luu(doc)
	if viec == "duyet" or da_bao:
		_bao_nhan_vien(doc)
	return {"ok": 1, "tt": doc.trang_thai}


def _bao_nhan_vien(doc):
	"""Thông báo trên điện thoại của đúng người có phiếu. Không gửi nhóm Zalo nào. Hỏng thì chỉ ghi log,
	việc vẫn nằm ở Việc cần làm của họ."""
	try:
		from vagabond import ho_so_nhan_su as hs_m, thong_bao
		u = frappe.db.get_value(hs_m.DT, doc.ho_so, "nguoi_dung")
		if not u:
			return
		td = "Phiếu phạt đã huỷ" if doc.trang_thai == HUY else "Bạn có phiếu phạt"
		than = "%s, ngày %s. %s" % (doc.loi, _ngay(doc.ngay).strftime("%d/%m"),
			"Phiếu này không còn tính." if doc.trang_thai == HUY else "Không trừ tiền, không trừ phép. Bấm để xem và gửi ý kiến.")
		tag = "phieuphat:%s" % doc.name
		frappe.db.after_commit.add(lambda: thong_bao.gui(u, td, than, "/bep/ho-so-nhan-su", tag))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "phieu_phat_ns: báo nhân viên")


def cua_nguoi(nhan_vien):
	"""Phiếu chính người đó thấy: đã duyệt, hoặc từng duyệt rồi huỷ. Phiếu chờ duyệt, bị từ chối thì không."""
	if not nhan_vien:
		return []
	return [{"ma": r.name, "tt": r.trang_thai, "mau": "x" if r.trang_thai == HUY else "y", "ngay": str(r.ngay)[:10], "loi": r.loi, "mo_ta": r.mo_ta or "",
		"huy_vi": (r.ly_do_tu_choi or "") if r.trang_thai == HUY else "", "da_xem": 1 if r.luc_xem else 0, "y_kien": r.y_kien or "",
		"ban_luu": int(r.ban_luu or 0)} for r in frappe.get_all(DT, filters={"nhan_vien": nhan_vien, "trang_thai": ["in", [DUYET, HUY]],
		"luc_duyet": ["is", "set"]}, fields=F, order_by="ngay desc, creation desc", limit_page_length=0)]


@frappe.whitelist(methods=["POST"])
def phan_hoi(ma=None, y_kien=None, ban_luu=None):
	"""Nhân viên bấm Đã xem (y_kien trống) hoặc gửi ý kiến về phiếu của chính mình."""
	doc = _doc_khoa(ma)
	if doc.nhan_vien not in _nv_cua_toi() or not doc.luc_duyet or doc.trang_thai not in (DUYET, HUY):
		frappe.throw("Không thấy phiếu phạt của bạn.", frappe.PermissionError)
	_kiem_ban(doc, ban_luu)
	yk, luc = str(y_kien or "").strip()[:500], _bd()._bay_gio()
	if yk and doc.trang_thai != DUYET:
		frappe.throw("Phiếu đã huỷ, không cần gửi ý kiến nữa.")
	if not doc.luc_xem:
		doc.luc_xem = luc
	if yk:
		doc.y_kien, doc.luc_y_kien = yk, luc
	_nk(doc, "Nhân viên gửi ý kiến" if yk else "Nhân viên đã xem", yk)
	_luu(doc)
	return {"phieu": cua_nguoi(doc.nhan_vien)}


def viec(vai):
	"""Việc cần làm: phiếu chờ Kế toán, giám đốc duyệt (gom một dòng) và phiếu của mình chưa bấm Đã xem."""
	from vagabond import viec_tu_dong as vtd
	ra, cua_toi = [], _nv_cua_toi()
	if _bd()._cc().la_ke_toan_gd(vai):
		cho = [r for r in frappe.get_all(DT, filters={"trang_thai": CHO}, fields=["nhan_vien", "ngay"], limit_page_length=0) if r.nhan_vien not in cua_toi]
		if cho:
			d = vtd.dong_viec("yeu_cau_ns", "phieu_phat", "Phiếu phạt chờ duyệt", "%d phiếu quản lý lập" % len(cho), min(r.ngay for r in cho), False)
			ra.append(dict(d, mo="phieu_phat", tieu_de=LOAI))
	for r in (frappe.get_all(DT, filters={"nhan_vien": ["in", list(cua_toi)], "trang_thai": DUYET, "luc_xem": ["is", "not set"]},
			fields=["name", "loi", "ngay"], limit_page_length=0) if cua_toi else []):
		d = vtd.dong_viec("yeu_cau_ns", r.name, "Bạn có phiếu phạt chưa xem", "%s · %s" % (r.loi, _ngay(r.ngay).strftime("%d/%m")), r.ngay, False)
		ra.append(dict(d, mo="phieu_cua_toi", tieu_de=LOAI))
	return ra
