# -*- coding: utf-8 -*-
"""Cửa máy chủ của Vagabond Atelier (#825): quyền, hạn mức, nhật ký, công tắc,
lịch cảnh báo.

Mỗi lần đọc, xem trước, lưu, mở, sửa, tắt và mỗi lượt chạy cảnh báo đều kiểm
lại ở đây: công tắc Atelier còn bật, người đang dùng còn quyền phân hệ, app là
của chính người đó. Cấu hình máy khách gửi lên luôn qua atelier_core.kiem_cau_hinh
trước khi lưu hay chạy. Atelier chỉ ĐỌC nghiệp vụ và chỉ GHI ba thứ: cấu hình
app cá nhân, nhật ký, cảnh báo nội bộ cho chính chủ app.

Phần thuần: atelier_core.py (đọc câu, kiểm cấu hình) và atelier_thu_mua.py (tính
tiền). Ca kiểm khung: khung/kiem_thu/thu_atelier_889.py; bench:
khung/kiem_that/thu_atelier_889.py.
"""

import json

import frappe
from frappe.utils import now_datetime, nowdate

from vagabond import atelier_core as ac
from vagabond import atelier_thu_mua as tm

DT_APP = "Vagabond Atelier App"
DT_NK = "Vagabond Atelier Nhat Ky"
DT_CD = "Vagabond Atelier Cai Dat"

TT_DUNG = "Đang dùng"
TT_TAT = "Đã tắt"

# Mặc định khi Cài đặt chưa ai lưu (đọc bằng "is None", số 0 người chọn là chặn).
TOI_DA_APP = 20
TOI_DA_LUOT_NGAY = 100

VIEC_TINH_LUOT = ("Xem trước", "Sửa bằng lời")

# Một chỗ khai phân hệ -> hàm kiểm quyền và bộ chạy. Marketing thêm sau (#760).
PHAN_HE_CHAY = {
	"thu_mua": {"chay": tm.chay},
}


# ------------------------------------------------------------------ cài đặt, quyền


def cai_dat():
	"""Đọc Cài đặt Atelier thẳng từ tabSingles để phân biệt ô trống với số 0."""
	gt = {}
	for r in frappe.db.sql("select field, value from `tabSingles` where doctype=%s", DT_CD, as_dict=True):
		gt[r.field] = r.value

	def so(k, md):
		v = gt.get(k)
		if v is None or str(v).strip() == "":
			return md
		try:
			return max(0, int(float(v)))
		except (TypeError, ValueError):
			return md

	return {"tat": str(gt.get("tat") or "0") == "1", "tat_canh_bao": str(gt.get("tat_canh_bao") or "0") == "1",
		"toi_da_app": so("toi_da_app", TOI_DA_APP), "toi_da_luot_ngay": so("toi_da_luot_ngay", TOI_DA_LUOT_NGAY)}


def duoc_phan_he(phan_he, nguoi=None):
	"""Người này có quyền phân hệ của app không (đọc vai thật mỗi lần gọi)."""
	if phan_he == "thu_mua":
		from vagabond import quyen_phan_he
		return quyen_phan_he.duoc_thu_mua(nguoi)
	return False


def _chan_neu_tat(cd=None):
	cd = cd or cai_dat()
	if cd["tat"]:
		frappe.throw("Vagabond Atelier đang tắt. Quản trị hệ thống bật lại ở Cài đặt Vagabond Atelier.",
			title="Atelier đang tắt")
	return cd


def _chan_quyen(phan_he="thu_mua"):
	if not duoc_phan_he(phan_he):
		frappe.throw("Tài khoản của bạn không còn quyền phân hệ %s nên không dùng được app này. "
			"Cần dùng thì báo quản trị hệ thống cấp lại chức vụ Thu mua." % ac.PHAN_HE.get(phan_he, {}).get("ten", phan_he),
			frappe.PermissionError)


def _khoa_nguoi(nguoi):
	"""Khoá hàng của người dùng để hai lần bấm cùng lúc đếm hạn mức nối tiếp nhau."""
	frappe.db.sql("select name from `tabUser` where name=%s for update", nguoi)


def _luot_hom_nay(nguoi):
	return frappe.db.count(DT_NK, {"nguoi": nguoi, "viec": ["in", list(VIEC_TINH_LUOT)],
		"creation": [">=", nowdate() + " 00:00:00"]})


def _so_app(nguoi):
	return frappe.db.count(DT_APP, {"owner": nguoi, "trang_thai": TT_DUNG})


def _ghi_nk(viec, app=None, ket_qua="", nguoi=None):
	d = frappe.get_doc({"doctype": DT_NK, "app": app, "nguoi": nguoi or frappe.session.user, "viec": viec,
		"ket_qua": (ket_qua or "")[:500]})
	d.flags.vgb_atelier = True
	d.insert(ignore_permissions=True)
	return d.name


def _app_cua_toi(name, khoa=False):
	"""App của CHÍNH người đang đăng nhập, còn quyền phân hệ. Không thì chặn,
	kể cả System Manager: app là cấu hình cá nhân, không mở chéo."""
	if not name or not frappe.db.exists(DT_APP, name):
		frappe.throw("Không tìm thấy app này. Có thể app đã bị tắt.", frappe.DoesNotExistError)
	if khoa:
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_APP, name)
	doc = frappe.get_doc(DT_APP, name)
	if doc.owner != frappe.session.user:
		_ghi_nk("Từ chối", ket_qua="Mở app của tài khoản khác")
		frappe.throw("App này là app cá nhân của tài khoản khác, bạn không mở được.", frappe.PermissionError)
	_chan_quyen(doc.phan_he)
	return doc


def _cau_hinh(doc):
	try:
		ch = json.loads(doc.cau_hinh or "{}")
	except ValueError:
		ch = {}
	return ch


def _doc_json(v):
	if v in (None, ""):
		return None
	if isinstance(v, dict):
		return v
	try:
		return json.loads(v)
	except (TypeError, ValueError):
		frappe.throw("Cấu hình gửi lên không đúng dạng.")


# ------------------------------------------------------------------ kết quả gửi màn


def _goi_ket_qua(kq):
	"""Chỉ gửi màn những ô màn cần, số đã tính sẵn ở máy chủ."""
	if not kq:
		return None

	def dong(d):
		return {k: d.get(k) for k in ("bao_gia", "ten_ncc", "ngay", "han", "xac_nhan", "het_han", "nguon", "so_goi",
			"uom", "tien_hang", "phi_giao", "vat", "vat_pt", "tong", "don_gia_cau", "gia_don_vi", "ty_le", "ly_do")}

	ra = {k: kq.get(k) for k in ("moc", "moc_chu", "moc_ghi_chu", "chenh", "phan_tram", "vuot", "ghi_chu", "don_vi",
		"gia_dang_mua", "vat_pt", "loi")}
	ra["mon"] = kq.get("mon")
	ra["dong"] = [dong(d) for d in kq.get("dong") or []]
	ra["loai"] = [dong(d) for d in kq.get("loai") or []]
	ra["tot_nhat"] = dong(kq["tot_nhat"]) if kq.get("tot_nhat") else None
	return ra


def _chay(ch):
	ph = PHAN_HE_CHAY.get(ch.get("phan_he") or "")
	if not ph:
		return {"loi": "Phân hệ chưa mở Atelier."}
	return ph["chay"](ch)


def _goi_app(doc, ch=None):
	ch = ch or _cau_hinh(doc)
	return {"name": doc.name, "ten": doc.ten, "loai": doc.loai, "phan_he": doc.phan_he, "mat_hang": doc.mat_hang,
		"canh_bao_chu": doc.canh_bao_chu or "", "canh_bao_luc": str(doc.canh_bao_luc or ""),
		"cau_hinh": ch, "mo_ta": ac.mo_ta(ch)}


# ------------------------------------------------------------------ đọc câu, xem trước


def _giai_mat_hang(ch, chu, chon):
	"""Điền mat_hang từ món người chọn hoặc cụm chữ. Trả (câu hỏi, lựa chọn)."""
	if chon:
		mon = tm.doc_mon(chon)
		if not mon:
			return ["Mặt hàng vừa chọn không còn trong danh mục."], []
		ch["mat_hang"], ch["mat_hang_ten"] = mon["ma"], mon["ten"]
		return [], []
	if not chu:
		return [], []
	ds = tm.tim_mon(chu)
	if len(ds) == 1:
		ch["mat_hang"], ch["mat_hang_ten"] = ds[0]["ma"], ds[0]["ten"]
		return [], []
	if not ds:
		return ["Không thấy mặt hàng mua vào nào tên \"%s\". Bạn gõ tên khác hoặc chọn trong danh mục." % chu[:60]], []
	return ["Có %d mặt hàng khớp \"%s\". Bạn chọn đúng mặt hàng." % (len(ds), chu[:60])], ds


@frappe.whitelist()
def xem_truoc(cau=None, cau_hinh=None, mat_hang=None, name=None, loai=None):
	"""Đọc câu thành cấu hình, kiểm, chạy thử trên dữ liệu thật của người có quyền.

	cau_hinh: bản nháp đang xem (máy khách giữ giữa hai lần sửa); name: app đang
	sửa; loai: người bấm chip chọn loại app (v898). Không lưu gì ngoài một dòng nhật ký
	tính hạn mức."""
	cd = _chan_neu_tat()
	nguoi = frappe.session.user
	goc = None
	if name:
		doc = _app_cua_toi(name)
		goc = _cau_hinh(doc)
	else:
		_chan_quyen("thu_mua")
	_khoa_nguoi(nguoi)
	if not ac.con_luot(_luot_hom_nay(nguoi), cd["toi_da_luot_ngay"]):
		frappe.throw("Hôm nay bạn đã dùng hết %d lượt xem trước của Vagabond Atelier. Mai dùng tiếp, "
			"hoặc báo quản trị hệ thống nâng hạn mức." % cd["toi_da_luot_ngay"], title="Hết lượt hôm nay")
	nhap = _doc_json(cau_hinh)
	cu = nhap if isinstance(nhap, dict) else (goc or {})
	viec = "Sửa bằng lời" if (cu.get("loai") or name) else "Xem trước"
	if loai and loai not in ac.LOAI:
		frappe.throw("Loại app không có trong Vagabond Atelier.")
	# v898: bấm chip loại app hay chọn mặt hàng trong danh mục thì không có câu: không hỏi
	# "Bạn mô tả app..." và không báo "Máy chưa hiểu điều muốn sửa".
	chi_bam = not (cau or "").strip() and bool(loai or mat_hang)
	doc_c = {"doi": {}, "mat_hang_chu": "", "hoi_lai": [], "tu_choi": ""} if chi_bam else ac.doc_cau(cau, cu)
	if loai:
		doc_c["doi"]["loai"] = loai
	if doc_c["tu_choi"]:
		_ghi_nk("Từ chối", app=name, ket_qua=doc_c["tu_choi"])
		return {"tu_choi": doc_c["tu_choi"], "cau_hinh": cu, "mo_ta": ac.mo_ta(cu) if cu.get("loai") else []}
	_ghi_nk(viec, app=name, ket_qua=json.dumps(doc_c["doi"], ensure_ascii=False, default=str)[:500])
	moi = ac.gop(cu, doc_c["doi"])
	if not moi.get("loai") and (mat_hang or doc_c["mat_hang_chu"]) and moi.get("so_luong") is not None:
		moi = ac.gop(moi, {"loai": "so_gia"})
	hoi = list(doc_c["hoi_lai"])
	cu_mh = cu.get("mat_hang")
	h2, lua_chon = _giai_mat_hang(moi, doc_c["mat_hang_chu"], mat_hang)
	hoi += h2
	if not moi.get("loai") and moi.get("mat_hang"):
		# v898: đã biết mặt hàng mà câu không nói loại thì so giá nhà cung cấp (việc chính của Thu mua),
		# khỏi hỏi lại. Muốn theo dõi giá thì bấm chip hoặc nói "theo dõi".
		moi = ac.gop(moi, {"loai": "so_gia"})
	if moi.get("loai") and (not moi.get("ten") or (cu_mh and cu_mh != moi.get("mat_hang") and moi.get("ten") == ac.ten_mac_dinh(cu))):
		moi["ten"] = ac.ten_mac_dinh(moi)
	if not chi_bam and cu.get("loai") and not doc_c["doi"] and not doc_c["mat_hang_chu"] and not mat_hang:
		hoi.append("Máy chưa hiểu điều muốn sửa. Ví dụ: Đổi thành 60 kg; chỉ lấy báo giá còn hạn; "
			"tính cả phí giao; báo khi giá giảm hơn 5%; đặt tên là So giá bơ.")
	ra = {"cau_hinh": moi, "hoi_lai": [], "lua_chon": lua_chon, "thay_doi": [], "mo_ta": [], "ket_qua": None,
		"luot_con": max(0, cd["toi_da_luot_ngay"] - _luot_hom_nay(nguoi))}
	if not moi.get("loai"):
		ra["hoi_lai"] = hoi + ac.hoi_lai(moi)
		return ra
	sach, loi = ac.kiem_cau_hinh(moi)
	thieu = ac.hoi_lai(moi)
	if loi or thieu or hoi:
		ra["hoi_lai"] = list(dict.fromkeys(hoi + thieu + [x for x in loi if not thieu]))
		ra["mo_ta"] = ac.mo_ta(dict(moi))
		ra["thay_doi"] = ac.thay_doi(cu, moi) if cu.get("loai") else []
		return ra
	if goc and sach.get("moc") == "gia_luc_luu" and not _doi_khoa_moc(goc, sach):
		for k in ("moc_gia", "moc_don_vi", "moc_ngay"):
			sach[k] = goc.get(k)
	elif sach.get("moc") == "gia_luc_luu":
		sach["moc_gia"] = sach["moc_don_vi"] = sach["moc_ngay"] = None
	kq = _chay(sach)
	ra["cau_hinh"] = sach
	ra["mo_ta"] = ac.mo_ta(sach)
	ra["thay_doi"] = ac.thay_doi(cu, sach) if cu.get("loai") else []
	ra["ket_qua"] = _goi_ket_qua(kq)
	ra["hoi_lai"] = list((kq or {}).get("hoi_lai") or [])
	if sach.get("canh_bao") and sach.get("moc") == "gia_dang_mua" and (kq or {}).get("moc") is None and not kq.get("hoi_lai"):
		ra["hoi_lai"].append("Chưa có mốc để báo: %s. Bạn chọn mốc khác, ví dụ: so với giá hôm nay, "
			"hoặc báo khi giá xuống dưới 250.000 đ/kg." % ((kq or {}).get("moc_ghi_chu") or "mặt hàng chưa có giá đang mua").lower())
	return ra


_KHOA_MOC = ("loai", "mat_hang", "so_luong", "don_vi", "vat", "phi_giao", "nguon", "chi_con_han")


def _doi_khoa_moc(a, b):
	return any(a.get(k) != b.get(k) for k in _KHOA_MOC)


# ------------------------------------------------------------------ lưu, mở, tắt


@frappe.whitelist()
def luu(cau_hinh=None, cau_goc=None, name=None):
	"""Lưu app cá nhân. Cấu hình kiểm lại toàn bộ ở đây, không tin máy khách."""
	cd = _chan_neu_tat()
	nguoi = frappe.session.user
	ch = _doc_json(cau_hinh) or {}
	sach, loi = ac.kiem_cau_hinh(ch)
	thieu = ac.hoi_lai(sach) if sach else []
	if loi or thieu:
		frappe.throw("Chưa lưu được app: " + " ".join(loi or thieu))
	_chan_quyen(sach["phan_he"])
	if not frappe.db.exists("Item", sach["mat_hang"]):
		frappe.throw("Mặt hàng không còn trong danh mục.")
	doc = None
	goc = {}
	_khoa_nguoi(nguoi)
	if name:
		doc = _app_cua_toi(name, khoa=True)
		if doc.trang_thai != TT_DUNG:
			frappe.throw("App này đã tắt, không sửa được nữa. Bạn tạo app mới.")
		goc = _cau_hinh(doc)
	elif not ac.con_luot(_so_app(nguoi), cd["toi_da_app"]):
		frappe.throw("Mỗi người giữ tối đa %d app. Tắt bớt app không dùng rồi tạo app mới." % cd["toi_da_app"],
			title="Đủ số app")
	kq = None
	if sach["moc"] == "gia_luc_luu":
		# Mốc "giá lúc lưu" do MÁY CHỦ chốt; số máy khách gửi lên bị bỏ qua.
		if goc and goc.get("moc") == "gia_luc_luu" and goc.get("moc_gia") and not _doi_khoa_moc(goc, sach):
			for k in ("moc_gia", "moc_don_vi", "moc_ngay"):
				sach[k] = goc.get(k)
		else:
			kq = _chay(sach)
			g, dv = tm.gia_chot_moc(sach, kq)
			if g is None:
				frappe.throw("Chưa có giá nào để làm mốc cho mặt hàng này. Bạn đặt giá mốc bằng lời, "
					"ví dụ: báo khi giá xuống dưới 250.000 đ/kg.", title="Thiếu mốc")
			sach.update({"moc_gia": g, "moc_don_vi": dv, "moc_ngay": nowdate()})
	if doc is None:
		doc = frappe.get_doc({"doctype": DT_APP, "trang_thai": TT_DUNG})
	doi = (not goc) or json.dumps(goc, sort_keys=True) != json.dumps(sach, sort_keys=True)
	doc.update({"ten": sach["ten"], "phan_he": sach["phan_he"], "loai": sach["loai"], "mat_hang": sach["mat_hang"],
		"cau_hinh": json.dumps(sach, ensure_ascii=False, sort_keys=True)})
	if cau_goc:
		cu_cau = (doc.cau_goc or "").strip()
		doc.cau_goc = ((cu_cau + "\n") if cu_cau else "") + str(cau_goc).strip()[:ac.DAI_CAU]
		doc.cau_goc = doc.cau_goc[-2000:]
	if doi:
		# Cấu hình đổi thì cảnh báo tính lại từ đầu cho cấu hình mới.
		doc.canh_bao_dau = ""
		doc.canh_bao_chu = ""
		doc.canh_bao_luc = None
	doc.flags.vgb_atelier = True
	doc.save(ignore_permissions=True) if not doc.is_new() else doc.insert(ignore_permissions=True)
	_ghi_nk("Lưu", app=doc.name, ket_qua=("Sửa" if name else "Tạo mới") + (" (đổi cấu hình)" if doi and name else ""))
	return _goi_app(doc, sach)


@frappe.whitelist()
def mo(name=None):
	"""Mở lại một app đã lưu: kiểm quyền, chạy trên dữ liệu hiện tại."""
	_chan_neu_tat()
	doc = _app_cua_toi(name)
	if doc.trang_thai != TT_DUNG:
		frappe.throw("App này đã tắt.", frappe.DoesNotExistError)
	ch = _cau_hinh(doc)
	sach, loi = ac.kiem_cau_hinh(ch)
	if loi:
		_ghi_nk("Mở", app=doc.name, ket_qua="Cấu hình không còn hợp lệ")
		return dict(_goi_app(doc, ch), loi=loi, ket_qua=None)
	kq = _chay(sach)
	_ghi_nk("Mở", app=doc.name)
	return dict(_goi_app(doc, sach), ket_qua=_goi_ket_qua(kq))


@frappe.whitelist()
def cua_toi(phan_he="thu_mua"):
	"""App đang dùng của người đang đăng nhập trong một phân hệ."""
	cd = cai_dat()
	duoc = duoc_phan_he(phan_he)
	ra = {"tat": cd["tat"], "duoc_tao": bool(duoc and not cd["tat"]), "toi_da_app": cd["toi_da_app"], "ds": []}
	if not duoc or cd["tat"]:
		return ra
	ra["ds"] = frappe.get_all(DT_APP, filters={"owner": frappe.session.user, "trang_thai": TT_DUNG, "phan_he": phan_he},
		fields=["name", "ten", "loai", "mat_hang", "canh_bao_chu", "canh_bao_luc"], order_by="modified desc",
		limit_page_length=0)
	return ra


@frappe.whitelist()
def tat(name=None):
	"""Tắt app (không xoá, giữ nhật ký). App đã tắt không mở, không cảnh báo."""
	_chan_neu_tat()
	doc = _app_cua_toi(name, khoa=True)
	if doc.trang_thai == TT_TAT:
		return {"name": doc.name, "trang_thai": TT_TAT}
	doc.trang_thai = TT_TAT
	doc.flags.vgb_atelier = True
	doc.save(ignore_permissions=True)
	_ghi_nk("Tắt", app=doc.name)
	return {"name": doc.name, "trang_thai": TT_TAT}


def o_ghim(cac_khoa, nguoi=None):
	"""Ô ghim "AT:<app>" còn dùng được của một người: {khoá: {ten, loai, canh_bao}}.
	App của người khác, app đã tắt, mất quyền phân hệ, Atelier tắt: không trả."""
	nguoi = nguoi or frappe.session.user
	ten = [k[3:] for k in cac_khoa or [] if isinstance(k, str) and k.startswith("AT:")]
	if not ten or cai_dat()["tat"]:
		return {}
	ra = {}
	for a in frappe.get_all(DT_APP, filters={"name": ["in", ten], "owner": nguoi, "trang_thai": TT_DUNG},
			fields=["name", "ten", "loai", "phan_he", "canh_bao_chu"], limit_page_length=0):
		if duoc_phan_he(a.phan_he, nguoi):
			ra["AT:" + a.name] = {"ten": a.ten, "loai": a.loai, "canh_bao": a.canh_bao_chu or ""}
	return ra


# ------------------------------------------------------------------ quyền đọc qua Desk, REST


def _la_he_thong(user):
	return user in ("Administrator",)


def dieu_kien_doc_app(user=None):
	"""permission_query_conditions: danh sách app qua Desk, /api/resource chỉ có app của chính mình,
	kể cả System Manager (Codex #848 P1). frappe.get_all của cửa Atelier không đi qua đây."""
	user = user or frappe.session.user
	if _la_he_thong(user):
		return ""
	return "`tab%s`.owner = %s" % (DT_APP, frappe.db.escape(user))


def co_quyen_doc_app(doc, ptype=None, user=None):
	"""has_permission: từng app chỉ chủ app. Trả False là chặn; True không cấp thêm quyền vai."""
	user = user or frappe.session.user
	return _la_he_thong(user) or doc.owner == user


def dieu_kien_doc_nk(user=None):
	user = user or frappe.session.user
	if _la_he_thong(user):
		return ""
	return "`tab%s`.nguoi = %s" % (DT_NK, frappe.db.escape(user))


def co_quyen_doc_nk(doc, ptype=None, user=None):
	user = user or frappe.session.user
	return _la_he_thong(user) or doc.nguoi == user


# ------------------------------------------------------------------ lịch cảnh báo


def chay_canh_bao(ds_app=None):
	"""Lịch mỗi giờ: chạy app bật cảnh báo, báo chính chủ khi vượt ngưỡng.

	ds_app: danh sách app cần chạy (ca bench truyền app của ca). Trả số lần báo."""
	cd = cai_dat()
	if cd["tat"] or cd["tat_canh_bao"]:
		return 0
	loc = {"trang_thai": TT_DUNG}
	if ds_app is not None:
		if not ds_app:
			return 0
		loc["name"] = ["in", list(ds_app)]
	da_bao = 0
	for a in frappe.get_all(DT_APP, filters=loc, fields=["name"], order_by="name asc", limit_page_length=0):
		try:
			da_bao += _canh_bao_mot(a.name)
		except Exception:
			frappe.log_error(title="atelier: chay canh bao %s" % a.name, message=frappe.get_traceback())
	return da_bao


def _canh_bao_mot(name):
	doc = frappe.get_doc(DT_APP, name)
	ch = _cau_hinh(doc)
	sach, loi = ac.kiem_cau_hinh(ch)
	if loi or not sach.get("canh_bao"):
		return 0
	nguoi = doc.owner
	if not frappe.db.get_value("User", nguoi, "enabled") or not duoc_phan_he(doc.phan_he, nguoi):
		if doc.canh_bao_dau != "mat-quyen":
			_luu_trang_thai(doc, "mat-quyen", "", None)
			_ghi_nk("Từ chối", app=doc.name, ket_qua="Lịch cảnh báo dừng: chủ app không còn quyền", nguoi=nguoi)
		return 0
	kq = _chay(sach)
	if not kq.get("vuot"):
		if doc.canh_bao_dau:
			_luu_trang_thai(doc, "", "", None)
		return 0
	dau = tm.dau_ket_qua(sach, kq)
	if dau == doc.canh_bao_dau:
		return 0
	chu = tm.chu_canh_bao(sach, kq)
	_luu_trang_thai(doc, dau, chu, now_datetime())
	n = frappe.get_doc({"doctype": "Notification Log", "for_user": nguoi, "type": "Alert", "subject": chu[:140],
		"email_content": chu, "document_type": DT_APP, "document_name": doc.name, "from_user": "Administrator"})
	n.insert(ignore_permissions=True)
	_ghi_nk("Cảnh báo", app=doc.name, ket_qua=chu, nguoi=nguoi)
	return 1


def _luu_trang_thai(doc, dau, chu, luc):
	frappe.db.set_value(DT_APP, doc.name, {"canh_bao_dau": dau, "canh_bao_chu": chu, "canh_bao_luc": luc},
		update_modified=False)
	doc.canh_bao_dau, doc.canh_bao_chu, doc.canh_bao_luc = dau, chu, luc

