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

from vagabond import atelier_ai_thuan as aith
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
# Phân hệ tạo được app. "chung" (v941, anh Việt 22/12/2026) là App AI của mọi bộ phận: không có bộ chạy
# app dựng sẵn nên không nằm trong PHAN_HE_CHAY.
PHAN_HE_TAO = tuple(PHAN_HE_CHAY) + ("chung",)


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
	if phan_he == "chung":
		return la_noi_bo(nguoi)
	return False


def la_noi_bo(nguoi=None):
	"""Tài khoản của người làm ở tiệm, đang bật (v941). Một phép với màn Sổ tay và Quản lý người dùng
	(nguoi_dung.trong_pham_vi_quan_ly): tài khoản nội bộ luôn qua; tài khoản web chỉ qua khi giữ vai trong
	gói chức vụ. Khách hàng, nhà cung cấp đăng nhập cổng web thì không."""
	from vagabond.nguoi_dung import trong_pham_vi_quan_ly

	nguoi = nguoi or frappe.session.user
	if nguoi in (None, "", "Guest"):
		return False
	u = frappe.db.get_value("User", nguoi, ["enabled", "user_type"], as_dict=True)
	if not u or not u.enabled:
		return False
	return bool(trong_pham_vi_quan_ly(u.user_type, frappe.get_roles(nguoi)))


def _chan_neu_tat(cd=None):
	cd = cd or cai_dat()
	if cd["tat"]:
		frappe.throw("Vagabond Atelier đang tắt. Quản trị hệ thống bật lại ở Cài đặt Vagabond Atelier.",
			title="Atelier đang tắt")
	return cd


def _chan_quyen(phan_he="thu_mua"):
	if phan_he == "chung" and not duoc_phan_he(phan_he):
		frappe.throw("App chỉ mở cho tài khoản nhân viên của tiệm đang dùng.", frappe.PermissionError)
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


def bo_phan_cua(nguoi):
	"""Bộ phận đang ghi của một tài khoản (User.custom_phong_ban, rồi custom_bo_phan), đọc mỗi lần gọi."""
	from vagabond import nguoi_dung
	return nguoi_dung._bo_phan_cua(nguoi) or ""


def _cung_bo_phan(doc, nguoi, bp_nguoi=None, nho=None):
	"""App đang chia sẻ và người này cùng bộ phận với chủ app (bộ phận đọc lúc này, không lưu sẵn)."""
	if not doc.get("chia_se"):
		return False
	bp = bo_phan_cua(nguoi) if bp_nguoi is None else bp_nguoi
	if not bp:
		return False
	nho = {} if nho is None else nho
	if doc.owner not in nho:
		nho[doc.owner] = bo_phan_cua(doc.owner)
	return nho[doc.owner] == bp


def _app_dung_duoc(name):
	"""App người đang đăng nhập MỞ được: app của chính mình, hoặc app đang chia sẻ cho bộ phận của mình
	(v900, anh Việt chọn 18/12: chủ app bấm Chia sẻ là cả bộ phận dùng ngay, người khác chỉ dùng, không sửa).
	Trả (doc, la_chu). Sửa, tắt, tìm nguồn, gửi email vẫn chỉ qua _app_cua_toi."""
	if not name or not frappe.db.exists(DT_APP, name):
		frappe.throw("Không tìm thấy app này. Có thể app đã bị tắt.", frappe.DoesNotExistError)
	doc = frappe.get_doc(DT_APP, name)
	if doc.owner == frappe.session.user:
		_chan_quyen(doc.phan_he)
		return doc, True
	if doc.trang_thai != TT_DUNG or not _cung_bo_phan(doc, frappe.session.user):
		_ghi_nk("Từ chối", ket_qua="Mở app của tài khoản khác, không chia sẻ cho bộ phận này")
		frappe.throw("App này là app của tài khoản khác và không chia sẻ cho bộ phận của bạn.", frappe.PermissionError)
	_chan_quyen(doc.phan_he)
	return doc, False


def _ten_nguoi(nguoi):
	return frappe.db.get_value("User", nguoi, "full_name") or nguoi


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


def _goi_app(doc, ch=None, nguon=True):
	ch = ch or _cau_hinh(doc)
	return {"name": doc.name, "ten": doc.ten, "loai": doc.loai, "phan_he": doc.phan_he, "mat_hang": doc.mat_hang,
		"canh_bao_chu": doc.canh_bao_chu or "", "canh_bao_luc": str(doc.canh_bao_luc or ""),
		"cau_hinh": ch, "mo_ta": ac.mo_ta(ch), "nguon": _goi_nguon(doc, ch) if (nguon and not doc.is_new()) else None}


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
	elif not duoc_phan_he("thu_mua"):
		# v941 (anh Việt 22/12/2026): người ngoài Thu mua tạo app thì mọi câu là App AI của mọi bộ phận.
		# So giá, Theo dõi giá vẫn chỉ cho Thu mua (đọc báo giá nhà cung cấp).
		_chan_quyen("chung")
		if loai or mat_hang:
			frappe.throw("So giá và Theo dõi giá chỉ mở cho người làm Thu mua. Bạn tả việc app cần làm để tạo App AI.",
				frappe.PermissionError)
		cau_s = str(cau or "").strip()
		if not cau_s:
			frappe.throw("Bạn nói hoặc gõ việc app cần làm.")
		return {"app_ai": {"cau": cau_s[:aith.DAI_LOI_DAN]}}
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
	if not name and not cu.get("loai") and not chi_bam and not loai and not mat_hang and _la_app_ai(cau, doc_c):
		# v917 (anh Việt 19/12): câu không nói so giá hay theo dõi giá của một mặt hàng có trong danh mục là
		# việc tự do của App AI, không đòi chọn mặt hàng nữa. Màn chuyển sang bản xem trước App AI.
		return {"app_ai": {"cau": str(cau or "").strip()[:aith.DAI_LOI_DAN]}}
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


def _la_app_ai(cau, doc_c):
	"""Câu tạo app mới là việc của App AI: không nói thẳng so giá, theo dõi giá, và cụm mặt hàng (nếu có)
	không khớp mặt hàng mua vào nào trong danh mục."""
	if aith.la_viec_gia_ro(cau):
		return False
	chu = (doc_c.get("mat_hang_chu") or "").strip()
	return not (chu and tm.tim_mon(chu))


_KHOA_MOC = ("loai", "mat_hang", "so_luong", "don_vi", "vat", "phi_giao", "nguon", "chi_con_han")


def _doi_khoa_moc(a, b):
	return any(a.get(k) != b.get(k) for k in _KHOA_MOC)


def _doi_tim(a, b):
	"""v899: tiêu chí tìm trên mạng đổi (loại bên bán, khu vực, mặt hàng). Cấu hình cũ chưa có khoá
	thì so theo mặc định, nên lưu lại không đổi gì không tính là đổi."""
	return ac.tieu_chi_tim(a) != ac.tieu_chi_tim(b) or a.get("mat_hang") != b.get("mat_hang")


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
		if doc.loai == aith.LOAI:
			frappe.throw("App AI sửa ở màn App AI.")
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
	# v899: sửa bằng lời đổi tiêu chí tìm trên mạng ("chỉ tìm nhà nhập khẩu") hay đổi mặt hàng thì máy tìm
	# lại luôn, nếu app đã từng tìm. Hết lượt hay thiếu khoá AI thì giữ kết quả cũ, không chặn việc lưu.
	if goc and goc.get("mat_hang") != sach.get("mat_hang") and _ds_nguon(doc):
		# Codex #862: đổi mặt hàng thì dòng còn chờ duyệt của mặt hàng cũ bỏ ngay, kể cả khi chưa tìm lại được.
		ds = _tw().bo_cho_khac_mat_hang(_ds_nguon(doc), sach.get("mat_hang"))
		_ghi_nguon(doc.name, ds)
		doc.nguon_web = json.dumps(ds, ensure_ascii=False)
	if goc and (doc.get("nguon_tim_luc") or _ds_nguon(doc)) and _doi_tim(goc, sach):
		try:
			# Codex #862: lượt cũ đang chạy theo tiêu chí cũ thì thay bằng lượt mới (lượt cũ tự bỏ qua).
			_bat_dau_tim(doc, sach, thay=True)
		except frappe.ValidationError:
			frappe.clear_messages()
	return _goi_app(doc, sach)


@frappe.whitelist()
def mo(name=None):
	"""Mở lại một app đã lưu: kiểm quyền, chạy trên dữ liệu hiện tại."""
	_chan_neu_tat()
	if name and frappe.db.get_value(DT_APP, name, "loai") == aith.LOAI:
		from vagabond import atelier_ai
		return atelier_ai.mo_app(name)
	doc, la_chu = _app_dung_duoc(name)
	if doc.trang_thai != TT_DUNG:
		frappe.throw("App này đã tắt.", frappe.DoesNotExistError)
	ch = _cau_hinh(doc)
	sach, loi = ac.kiem_cau_hinh(ch)
	# v900: người dùng chung chỉ xem kết quả; nguồn tìm trên mạng, Nhận, email xin báo giá là việc của chủ app.
	chung = {"cua_toi": la_chu, "chia_se": bool(doc.chia_se), "chu_ten": "" if la_chu else _ten_nguoi(doc.owner),
		"bo_phan": bo_phan_cua(doc.owner) if (la_chu or doc.chia_se) else ""}
	if loi:
		_ghi_nk("Mở", app=doc.name, ket_qua="Cấu hình không còn hợp lệ")
		ra = dict(_goi_app(doc, ch, nguon=la_chu), loi=loi, ket_qua=None)
	else:
		kq = _chay(sach)
		_ghi_nk("Mở", app=doc.name, ket_qua="" if la_chu else "App chia sẻ của " + doc.owner)
		ra = dict(_goi_app(doc, sach, nguon=la_chu), ket_qua=_goi_ket_qua(kq))
	ra.update(chung)
	return ra


@frappe.whitelist(methods=["POST"])
def chia_se(name=None, bat=1):
	"""Chủ app bật hoặc tắt chia sẻ cho bộ phận của mình. Chỉ chủ app; app phải đang dùng."""
	_chan_neu_tat()
	bat = str(bat).strip().lower() not in ("0", "false", "")
	doc = _app_cua_toi(name, khoa=True)
	if doc.trang_thai != TT_DUNG:
		frappe.throw("App này đã tắt, không chia sẻ được.")
	bp = bo_phan_cua(doc.owner)
	if bat and not bp:
		frappe.throw("Tài khoản của bạn chưa ghi bộ phận nên chưa chia sẻ được. Nhờ quản trị hệ thống ghi bộ phận "
			"trong màn Quản lý người dùng rồi bấm Chia sẻ lại.", title="Chưa có bộ phận")
	if bool(doc.chia_se) != bat:
		doc.chia_se = 1 if bat else 0
		doc.chia_se_luc = now_datetime() if bat else None
		doc.flags.vgb_atelier = True
		doc.save(ignore_permissions=True)
		_ghi_nk("Chia sẻ" if bat else "Thôi chia sẻ", app=doc.name, ket_qua=bp if bat else "")
	return {"name": doc.name, "chia_se": bool(doc.chia_se), "bo_phan": bp}


def _phan_he_duoc(nguoi=None):
	return [p for p in PHAN_HE_TAO if duoc_phan_he(p, nguoi)]


def duoc_tao(nguoi=None):
	"""Người này tạo được app Atelier không (Atelier bật, có ít nhất một phân hệ). Trang chủ, trợ lý đọc."""
	return bool(not cai_dat()["tat"] and _phan_he_duoc(nguoi))


def _anh_mon(ds):
	ma = list({a.mat_hang for a in ds if a.get("mat_hang")})
	if not ma:
		return {}
	return {r.name: r.image or "" for r in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "image"],
		limit_page_length=0)}


def _app_bo_phan(nguoi, cac_ph):
	"""App người khác đang chia sẻ cho bộ phận của người này, trong phân hệ người này có quyền."""
	bp = bo_phan_cua(nguoi)
	if not bp or not cac_ph:
		return []
	nho = {}
	ra = []
	for a in frappe.get_all(DT_APP, filters={"chia_se": 1, "trang_thai": TT_DUNG, "owner": ["!=", nguoi],
			"phan_he": ["in", cac_ph]}, fields=["name", "ten", "loai", "phan_he", "mat_hang", "owner", "chia_se",
			"canh_bao_chu", "chia_se_luc", "modified", "lich"], order_by="chia_se_luc desc", limit_page_length=0):
		if _cung_bo_phan(a, nguoi, bp, nho):
			ra.append(a)
	return ra


def _ngay_app(a, la_chu):
	"""Ngày cho hàng chip khoảng ngày của ô App: app của tôi theo lần sửa cuối, app bộ phận theo lúc được chia sẻ."""
	m = (a.get("modified") if la_chu else (a.get("chia_se_luc") or a.get("modified")))
	return str(m)[:10] if m else ""


def _app_ai_co_ket_qua_moi(nguoi, cac_app):
	"""App AI có lần chạy xong của CHÍNH người này mà người này chưa mở xem."""
	if not cac_app:
		return set()
	return {r.app for r in frappe.get_all("Vagabond Atelier Lan Chay", filters={"app": ["in", cac_app], "nguoi": nguoi,
		"trang_thai": aith.TT_XONG, "da_xem": 0}, fields=["app"], limit_page_length=0)}


@frappe.whitelist()
def ds_app():
	"""Ô App trên trang chủ (v900): app của tôi, app bộ phận chia sẻ, câu gợi ý. Mỗi dòng có chủ, trạng thái."""
	cd = cai_dat()
	nguoi = frappe.session.user
	ph = _phan_he_duoc(nguoi)
	ra = {"tat": cd["tat"], "duoc_tao": bool(ph and not cd["tat"]), "bo_phan": bo_phan_cua(nguoi),
		"cua_toi": [], "bo_phan_ds": [], "goi_y": []}
	if cd["tat"] or not ph:
		return ra
	toi = frappe.get_all(DT_APP, filters={"owner": nguoi, "trang_thai": TT_DUNG, "phan_he": ["in", ph]},
		fields=["name", "ten", "loai", "phan_he", "mat_hang", "chia_se", "canh_bao_chu", "modified", "lich"], order_by="modified desc",
		limit_page_length=0)
	chung = _app_bo_phan(nguoi, ph)
	anh = _anh_mon(toi + chung)
	ten_chu = {}
	for a in chung:
		if a.owner not in ten_chu:
			ten_chu[a.owner] = _ten_nguoi(a.owner)

	moi = _app_ai_co_ket_qua_moi(nguoi, [a.name for a in toi + chung if a.loai == aith.LOAI])

	def dong(a, la_chu):
		return {"name": a.name, "ten": a.ten, "loai": a.loai, "phan_he": a.phan_he, "anh": anh.get(a.mat_hang, ""),
			"chia_se": bool(a.chia_se), "canh_bao_chu": a.canh_bao_chu or "", "cua_toi": la_chu,
			"chu_ten": "" if la_chu else ten_chu.get(a.owner, a.owner), "ngay": _ngay_app(a, la_chu),
			"lich": aith.LICH.get(a.get("lich") or "", {}).get("ten", "") if a.loai == aith.LOAI else "",
			"moi": a.name in moi}

	ra["cua_toi"] = [dong(a, True) for a in toi]
	ra["bo_phan_ds"] = [dong(a, False) for a in chung]
	ra["goi_y"] = ac.goi_y(ph)
	return ra


@frappe.whitelist()
def hieu_cau(cau=None):
	"""Trợ lý ở mọi màn (v900): câu gõ hay nói có phải xin tạo app không, người này tạo được không.
	Chỉ đọc câu bằng luật trong hệ thống, không gửi câu ra ngoài, không ghi gì."""
	cau = str(cau or "").strip()[:ac.DAI_CAU]
	cd = cai_dat()
	tao = ac.la_cau_tao_app(cau) or ac.xin_app_chua_co(cau)
	# v917: câu xin app không nói thẳng so giá, theo dõi giá thì là App AI tự do (trước đây báo "chưa có").
	# v941: người ngoài Thu mua nói so giá cũng đi App AI (So giá dựng sẵn chỉ cho Thu mua).
	app_ai = tao and (not aith.la_viec_gia_ro(cau) or not duoc_phan_he("thu_mua"))
	duoc = bool(not cd["tat"] and _phan_he_duoc())
	ly_do = ""
	if tao and not duoc:
		ly_do = ("Vagabond Atelier đang tắt. Quản trị hệ thống bật lại ở Cài đặt Vagabond Atelier." if cd["tat"] else
			"Tạo app mở cho tài khoản nhân viên của tiệm. Tài khoản này chưa có chức vụ, báo quản trị hệ thống xếp chức vụ.")
	return {"tao_app": tao, "chua_co": False, "duoc": duoc, "loai": aith.LOAI if app_ai else "",
		"cau": ac.bo_chu_tao_app(cau) if tao else cau, "ly_do": ly_do}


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
	App đã tắt, mất quyền phân hệ, Atelier tắt, app người khác không (còn) chia sẻ cho bộ phận này: không trả.
	v900: app bộ phận chia sẻ ghim được; cảnh báo vượt ngưỡng chỉ hiện trên ô của chủ app."""
	nguoi = nguoi or frappe.session.user
	ten = [k[3:] for k in cac_khoa or [] if isinstance(k, str) and k.startswith("AT:")]
	if not ten or cai_dat()["tat"]:
		return {}
	ra = {}
	nho = {}
	bp = None
	for a in frappe.get_all(DT_APP, filters={"name": ["in", ten], "trang_thai": TT_DUNG},
			fields=["name", "ten", "loai", "phan_he", "canh_bao_chu", "owner", "chia_se"], limit_page_length=0):
		la_chu = a.owner == nguoi
		if not la_chu:
			if not a.chia_se:
				continue
			if bp is None:
				bp = bo_phan_cua(nguoi)
			if not _cung_bo_phan(a, nguoi, bp, nho):
				continue
		if duoc_phan_he(a.phan_he, nguoi):
			ra["AT:" + a.name] = {"ten": a.ten, "loai": a.loai, "canh_bao": (a.canh_bao_chu or "") if la_chu else "",
				"chung": 0 if la_chu else 1}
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
	loc = {"trang_thai": TT_DUNG, "loai": ["!=", aith.LOAI]}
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



# ------------------------------------------------------------------ v899: tìm nhà cung cấp sỉ trên mạng
#
# Anh Việt 18/12/2026 chọn "Máy tự tìm, Thu mua duyệt": máy tìm nhà nhập khẩu, nhà phân phối
# sỉ trên mạng cho mặt hàng của app; mỗi dòng chờ Thu mua bấm Nhận mới thành nhà cung cấp và
# Báo giá nhà cung cấp NHÁP (giá tham khảo có nguồn). Email xin báo giá máy chỉ soạn, Thu mua
# bấm Gửi mới đi. Ra ngoài chỉ có tên mặt hàng, loại bên bán, khu vực. Phần thuần:
# atelier_tim_web.py.

VIEC_TIM_WEB = "Tìm trên mạng"
VIEC_NHAN = "Nhận nguồn"
VIEC_BO = "Bỏ nguồn"
VIEC_EMAIL = "Gửi email"
TT_TIM_DANG = "dang_tim"
TT_TIM_XONG = "xong"
TT_TIM_LOI = "loi"
TOI_DA_EMAIL_NGAY = 20
GIO_GUI_LAI = 24


def _tw():
	from vagabond import atelier_tim_web as tw
	return tw


def _ds_nguon(doc):
	try:
		ds = json.loads(doc.get("nguon_web") or "[]")
	except ValueError:
		ds = []
	return [d for d in ds if isinstance(d, dict)] if isinstance(ds, list) else []


def _ghi_nguon(name, ds=None, **o):
	v = dict(o)
	if ds is not None:
		v["nguon_web"] = json.dumps(ds, ensure_ascii=False)
	frappe.db.set_value(DT_APP, name, v, update_modified=False)


def _dem_viec_hom_nay(nguoi, viec):
	return frappe.db.count(DT_NK, {"nguoi": nguoi, "viec": viec, "creation": [">=", nowdate() + " 00:00:00"]})


def _tim_ket(doc):
	"""Đang tìm mà quá PHUT_KET phút: việc nền đã chết (máy chủ khởi động lại...), cho tìm lại."""
	if doc.get("nguon_tim_trang_thai") != TT_TIM_DANG or not doc.get("nguon_tim_luc"):
		return False
	from frappe.utils import get_datetime
	return (now_datetime() - get_datetime(doc.nguon_tim_luc)).total_seconds() > _tw().PHUT_KET * 60


def _uom_mon(ma):
	"""Đơn vị của mặt hàng (đơn vị kho và đơn vị quy đổi đã khai) để Thu mua chọn khi nhận giá."""
	kho = frappe.db.get_value("Item", ma, "stock_uom")
	ra = [{"uom": kho, "he_so": 1.0}] if kho else []
	for r in frappe.get_all("UOM Conversion Detail", filters={"parent": ma, "parenttype": "Item"},
			fields=["uom", "conversion_factor"], order_by="idx asc", limit_page_length=0):
		if r.uom and r.uom != kho and float(r.conversion_factor or 0) > 0:
			ra.append({"uom": r.uom, "he_so": float(r.conversion_factor)})
	return ra


def _ncc_trung_ten(ten):
	"""Nhà cung cấp sẵn có cùng tên (không phân biệt hoa thường). Chỉ để gợi ý nối, không tự nối."""
	ten = (ten or "").strip()
	if not ten:
		return None
	r = frappe.db.sql("select name, supplier_name from `tabSupplier` where lower(supplier_name)=lower(%s) and disabled=0 limit 1",
		ten, as_dict=True)
	return {"ma": r[0].name, "ten": r[0].supplier_name} if r else None


def _goi_nguon(doc, ch=None):
	tw = _tw()
	ch = ch or _cau_hinh(doc)
	ds = tw.cua_mat_hang(_ds_nguon(doc), doc.mat_hang)
	tt = doc.get("nguon_tim_trang_thai") or ""
	loi = doc.get("nguon_tim_loi") or ""
	if _tim_ket(doc):
		tt, loi = TT_TIM_LOI, "Lần tìm trước chưa xong mà đã dừng. Bấm Tìm lại."
	dong = []
	for d in ds:
		x = {k: d.get(k) for k in ("k", "ten", "loai", "website", "email", "dien_thoai", "dia_chi", "gia", "don_vi_gia",
			"thuong_hieu", "nguon_url", "ghi_chu", "trang_thai", "ncc", "ncc_ten", "bao_gia", "email_luc", "email_toi")}
		x["loai_chu"] = tw.LOAI_BEN.get(d.get("loai") or "", "")
		if (d.get("trang_thai") or "cho") == "cho":
			x["trung"] = _ncc_trung_ten(d.get("ten"))
		dong.append(x)
	nguoi = frappe.session.user
	return {"trang_thai": tt, "luc": str(doc.get("nguon_tim_luc") or ""), "loi": loi, "tieu_chi": tw.mo_ta_tieu_chi(ch),
		"dong": dong, "dem": tw.dem(ds), "uom": _uom_mon(doc.mat_hang) if doc.mat_hang else [],
		"luot_con": max(0, tw.TOI_DA_TIM_NGAY - _dem_viec_hom_nay(nguoi, VIEC_TIM_WEB))}


def _bat_dau_tim(doc, ch, thay=False):
	"""Đặt trạng thái đang tìm và xếp việc nền. Gọi khi đã khoá dòng app. thay=True (tiêu chí vừa đổi):
	đang có lượt chạy thì vẫn xếp lượt mới, đổi dấu nguon_tim_luc nên lượt cũ trả về sẽ bị bỏ qua."""
	tw = _tw()
	nguoi = frappe.session.user
	if doc.get("nguon_tim_trang_thai") == TT_TIM_DANG and not _tim_ket(doc) and not thay:
		return False
	if _dem_viec_hom_nay(nguoi, VIEC_TIM_WEB) >= tw.TOI_DA_TIM_NGAY:
		frappe.throw("Hôm nay bạn đã tìm trên mạng đủ %d lần. Mai tìm tiếp." % tw.TOI_DA_TIM_NGAY, title="Hết lượt tìm")
	from vagabond.lib import cfg, key
	if not key(cfg(), "tro_ly_khoa"):
		frappe.throw("Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý) nên chưa tìm trên mạng được. Báo quản trị hệ thống.")
	luc = now_datetime()
	_ghi_nguon(doc.name, nguon_tim_trang_thai=TT_TIM_DANG, nguon_tim_luc=luc, nguon_tim_loi="")
	doc.nguon_tim_trang_thai, doc.nguon_tim_luc, doc.nguon_tim_loi = TT_TIM_DANG, luc, ""
	_ghi_nk(VIEC_TIM_WEB, app=doc.name, ket_qua=tw.mo_ta_tieu_chi(ch))
	frappe.enqueue("vagabond.atelier.chay_tim_nguon", queue="long", timeout=600, enqueue_after_commit=True,
		name=doc.name, nguoi=nguoi, luc=str(luc))
	return True


@frappe.whitelist(methods=["POST"])
def tim_nguon(name=None):
	"""Bấm Tìm trên mạng: xếp việc nền tìm nhà cung cấp sỉ. "Đã xếp" chưa phải "đã xong": màn hỏi
	lại bằng nguon() tới khi trạng thái là xong hoặc lỗi. Bấm hai lần khi đang tìm thì không xếp thêm."""
	_chan_neu_tat()
	doc = _app_cua_toi(name, khoa=True)
	if doc.trang_thai != TT_DUNG:
		frappe.throw("App này đã tắt.")
	ch, loi = ac.kiem_cau_hinh(_cau_hinh(doc))
	if loi:
		frappe.throw("Cấu hình app không còn hợp lệ: " + " ".join(loi))
	_khoa_nguoi(frappe.session.user)
	_bat_dau_tim(doc, ch)
	return _goi_nguon(doc, ch)


@frappe.whitelist()
def nguon(name=None):
	"""Danh sách nhà cung cấp tìm trên mạng của app và trạng thái lần tìm."""
	_chan_neu_tat()
	doc = _app_cua_toi(name)
	return _goi_nguon(doc)


def _goi_ai_tim(ten_mat_hang, ch):
	"""Gọi AI có công cụ tìm web. Trả chữ trả lời cuối. Lỗi thì RuntimeError câu báo."""
	tw = _tw()
	try:
		import requests
	except ImportError:
		raise RuntimeError("Máy chủ thiếu thư viện gọi AI.")
	from vagabond import mo_hinh_ai, tro_ly_loi
	from vagabond.lib import cfg, key
	c = cfg()
	khoa = key(c, "tro_ly_khoa")
	if not khoa:
		raise RuntimeError("Chưa có khoá AI trong Cài đặt (ô khoá Trợ lý).")
	mo_hinh = mo_hinh_ai.chon_mo_hinh(c.get("tro_ly_mo_hinh"))
	truoc = None
	for _vong in range(tw.VONG_TOI_DA):
		r, mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh, lambda m: tw.than(m, ten_mat_hang, ch, truoc),
			tw.CHO_GIAY, viec="atelier_tim_web")
		if r.status_code >= 400:
			try:
				than = r.json()
			except Exception:
				than = getattr(r, "text", "")[:2000]
			raise RuntimeError(tro_ly_loi.loi_mo_hinh(r.status_code, than, mo_hinh))
		j = r.json() or {}
		if j.get("stop_reason") == "pause_turn":
			truoc = (truoc or []) + list(j.get("content") or [])
			continue
		return tw.chu_tra_loi(j)
	raise RuntimeError("Tìm quá lâu chưa xong. Bấm Tìm lại.")


def chay_tim_nguon(name, nguoi, luc=None, goi_ai=None):
	"""Việc nền: tìm, đọc, gộp với danh sách cũ, ghi lại. goi_ai để ca bench thay lời gọi mạng.

	Kiểm lại mọi điều kiện ở đây (công tắc, chủ app, quyền phân hệ thật của chủ app): giữa lúc
	xếp và lúc chạy có thể đã đổi."""
	tw = _tw()
	try:
		doc = frappe.get_doc(DT_APP, name)
		if luc and str(doc.nguon_tim_luc or "") != str(luc):
			return "bo-qua"
		if cai_dat()["tat"] or doc.trang_thai != TT_DUNG or doc.owner != nguoi or not duoc_phan_he(doc.phan_he, nguoi):
			raise RuntimeError("App đã tắt hoặc bạn không còn quyền Thu mua.")
		ch, loi = ac.kiem_cau_hinh(_cau_hinh(doc))
		if loi:
			raise RuntimeError("Cấu hình app không còn hợp lệ.")
		ten = frappe.db.get_value("Item", ch["mat_hang"], "item_name") or ch.get("mat_hang_ten") or ch["mat_hang"]
		chu = (goi_ai or _goi_ai_tim)(ten, ch)
		ds, bo = tw.doc_ket_qua(chu, ch)
		if ds is None:
			raise RuntimeError("Máy chưa đọc được kết quả tìm. Bấm Tìm lại.")
		ds = tw.gan_mat_hang(ds, ch["mat_hang"])
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_APP, name)
		doc.reload()
		if luc and str(doc.nguon_tim_luc or "") != str(luc):
			return "bo-qua"
		# Codex #862: tiêu chí hay mặt hàng đổi trong lúc AI chạy mà chưa xếp được lượt thay (hết lượt,
		# thiếu khoá): không ghi kết quả theo tiêu chí cũ dưới nhãn tiêu chí mới.
		ch_nay, _l = ac.kiem_cau_hinh(_cau_hinh(doc))
		if _doi_tim(ch, ch_nay):
			raise RuntimeError("Tiêu chí tìm đã đổi trong lúc máy đang tìm. Bấm Tìm lại.")
		moi = tw.gop(_ds_nguon(doc), ds)
		ghi = ""
		if not ds:
			ghi = "Chưa thấy bên bán sỉ nào đúng tiêu chí. Thử bỏ bớt điều kiện, ví dụ: tìm toàn quốc."
		elif bo:
			ghi = "Đã bỏ %d kết quả là bán lẻ, sàn thương mại điện tử hoặc thiếu trang nguồn." % bo
		_ghi_nguon(name, moi, nguon_tim_trang_thai=TT_TIM_XONG, nguon_tim_loi=ghi)
		frappe.db.commit()
		return "xong"
	except Exception as e:
		frappe.db.rollback()
		# Codex #862: lượt cũ (đã có lượt mới thay) lỗi thì không ghi lỗi đè lên trạng thái của lượt mới.
		if luc and str(frappe.db.get_value(DT_APP, name, "nguon_tim_luc") or "") != str(luc):
			return "bo-qua"
		frappe.log_error(title="atelier: tim tren mang %s" % name, message=frappe.get_traceback())
		cau = str(e) if isinstance(e, (RuntimeError, frappe.ValidationError)) else "Tìm trên mạng chưa được. Bấm Tìm lại."
		try:
			_ghi_nguon(name, nguon_tim_trang_thai=TT_TIM_LOI, nguon_tim_loi=cau[:300])
			frappe.db.commit()
		except Exception:
			pass
		return "loi"


def _dong_cua_toi(name, k, khoa=True):
	doc = _app_cua_toi(name, khoa=khoa)
	if doc.trang_thai != TT_DUNG:
		frappe.throw("App này đã tắt.")
	ds = _ds_nguon(doc)
	d = _tw().tim_dong(ds, k)
	if not d:
		frappe.throw("Không còn dòng này trong danh sách tìm trên mạng. Bấm làm mới.")
	if d.get("mh") != doc.mat_hang:
		# Codex #862: dòng tìm cho mặt hàng trước khi đổi; không lập báo giá, không xin báo giá cho mặt hàng mới.
		frappe.throw("Dòng này tìm cho mặt hàng trước khi app đổi mặt hàng. Bấm Tìm lại cho mặt hàng mới.")
	return doc, ds, d


@frappe.whitelist(methods=["POST"])
def nhan_nguon(name=None, k=None, ncc=None, uom=None):
	"""Thu mua nhận một dòng tìm trên mạng: nối với nhà cung cấp (vừa tạo ở màn Tạo nhà cung cấp, hoặc
	sẵn có), và nếu dòng có giá công khai và Thu mua chọn đơn vị thì lập Báo giá nhà cung cấp NHÁP
	(giá tham khảo, ghi nguồn). Không gửi, không ghi sổ. Bấm hai lần không lập hai báo giá."""
	_chan_neu_tat()
	doc, ds, d = _dong_cua_toi(name, k)
	if d.get("trang_thai") == "nhan":
		return _goi_nguon(doc)
	if not ncc or not frappe.db.exists("Supplier", ncc):
		frappe.throw("Chưa có nhà cung cấp để nối. Lập hồ sơ nhà cung cấp trước.")
	if frappe.db.get_value("Supplier", ncc, "disabled"):
		frappe.throw("Nhà cung cấp này đang ngừng dùng.")
	ch = _cau_hinh(doc)
	bao_gia = None
	if uom:
		if not d.get("gia"):
			frappe.throw("Dòng này không có giá công khai để lập báo giá.")
		hs = {u["uom"]: u["he_so"] for u in _uom_mon(doc.mat_hang)}
		if uom not in hs:
			frappe.throw("Đơn vị %s không thuộc mặt hàng này. Chọn lại đơn vị." % uom)
		bao_gia = _lap_bao_gia_tham_khao(ncc, doc.mat_hang, uom, hs[uom], d)
	d.update({"trang_thai": "nhan", "ncc": ncc, "ncc_ten": frappe.db.get_value("Supplier", ncc, "supplier_name") or ncc,
		"bao_gia": bao_gia or "", "luc_nhan": str(now_datetime())})
	_ghi_nguon(doc.name, ds)
	doc.nguon_web = json.dumps(ds, ensure_ascii=False)
	_ghi_nk(VIEC_NHAN, app=doc.name, ket_qua="%s -> %s%s" % (d.get("ten"), ncc, (", báo giá nháp " + bao_gia) if bao_gia else ""))
	return _goi_nguon(doc, ch)


def _cong_ty():
	return frappe.defaults.get_user_default("Company") or frappe.db.get_single_value("Global Defaults", "default_company")


def _lap_bao_gia_tham_khao(ncc, mat_hang, uom, he_so, d):
	"""Báo giá nhà cung cấp NHÁP một dòng, 1 đơn vị, đúng giá công khai. Nháp là giá tham khảo
	(#825 comment 7769857733); không gửi, không ghi sổ."""
	tw = _tw()
	sq = frappe.get_doc({
		"doctype": "Supplier Quotation",
		"supplier": ncc,
		"company": _cong_ty(),
		"transaction_date": nowdate(),
		"items": [{"item_code": mat_hang, "qty": 1, "uom": uom, "conversion_factor": he_so, "rate": d["gia"]}],
		"terms": tw.ghi_nguon_bao_gia(d, nowdate()),
	})
	sq.insert(ignore_permissions=True)
	return sq.name


@frappe.whitelist(methods=["POST"])
def bo_nguon(name=None, k=None, khoi_phuc=0):
	"""Bỏ qua một dòng (hoặc khôi phục về chờ duyệt). Dòng đã nhận thì không đổi ở đây."""
	_chan_neu_tat()
	doc, ds, d = _dong_cua_toi(name, k)
	if d.get("trang_thai") == "nhan":
		frappe.throw("Dòng này đã nhận làm nhà cung cấp, không bỏ qua được nữa.")
	d["trang_thai"] = "cho" if frappe.utils.cint(khoi_phuc) else "bo"
	_ghi_nguon(doc.name, ds)
	doc.nguon_web = json.dumps(ds, ensure_ascii=False)
	_ghi_nk(VIEC_BO, app=doc.name, ket_qua=("Khôi phục " if d["trang_thai"] == "cho" else "Bỏ qua ") + (d.get("ten") or ""))
	return _goi_nguon(doc)


def _email_ncc(ncc):
	e = frappe.db.get_value("Supplier", ncc, "email_id") if frappe.get_meta("Supplier").has_field("email_id") else None
	return e or ""


@frappe.whitelist()
def soan_email(name=None, k=None):
	"""Bản nháp email xin báo giá cho một dòng đã nhận. Chỉ soạn, không gửi."""
	_chan_neu_tat()
	doc, _ds, d = _dong_cua_toi(name, k, khoa=False)
	if d.get("trang_thai") != "nhan" or not d.get("ncc"):
		frappe.throw("Nhận dòng này làm nhà cung cấp trước rồi mới soạn email.")
	u = frappe.db.get_value("User", frappe.session.user, ["full_name", "email"], as_dict=True) or {}
	cty = frappe.db.get_value("Company", _cong_ty(), "company_name") or _cong_ty() or ""
	ban = _tw().soan_email(d, _cau_hinh(doc), cty, u.get("full_name") or "", u.get("email") or "")
	if not ban["toi"]:
		ban["toi"] = _email_ncc(d["ncc"])
	ban["da_gui"] = d.get("email_luc") or ""
	return ban


@frappe.whitelist(methods=["POST"])
def gui_email(name=None, k=None, toi=None, tieu_de=None, noi_dung=None, gui_lai=0):
	"""Thu mua bấm Gửi: gửi email xin báo giá (bản sao cho chính người gửi), ghi vào dòng thời gian
	của nhà cung cấp. Email đi qua hàng đợi thư: trả "đã xếp gửi", không phải "đã tới"."""
	_chan_neu_tat()
	tw = _tw()
	doc, ds, d = _dong_cua_toi(name, k)
	if d.get("trang_thai") != "nhan" or not d.get("ncc"):
		frappe.throw("Nhận dòng này làm nhà cung cấp trước rồi mới gửi email.")
	nguoi = frappe.session.user
	ds_toi, loi = tw.kiem_email(toi, tieu_de, noi_dung)
	if loi:
		frappe.throw(" ".join(loi))
	if d.get("email_luc") and not frappe.utils.cint(gui_lai):
		from frappe.utils import get_datetime
		if (now_datetime() - get_datetime(d["email_luc"])).total_seconds() < GIO_GUI_LAI * 3600:
			return {"hoi_gui_lai": 1, "da_gui": d["email_luc"]}
	_khoa_nguoi(nguoi)
	if _dem_viec_hom_nay(nguoi, VIEC_EMAIL) >= TOI_DA_EMAIL_NGAY:
		frappe.throw("Hôm nay bạn đã gửi đủ %d email xin báo giá từ Atelier. Mai gửi tiếp." % TOI_DA_EMAIL_NGAY)
	cc = frappe.db.get_value("User", nguoi, "email") or ""
	_gui_thu(d["ncc"], ds_toi, str(tieu_de).strip()[:140], _thu_xin_bao_gia(tieu_de, noi_dung), cc if tw.email_dung(cc) else "")
	d.update({"email_luc": str(now_datetime()), "email_toi": ", ".join(ds_toi)})
	_ghi_nguon(doc.name, ds)
	doc.nguon_web = json.dumps(ds, ensure_ascii=False)
	_ghi_nk(VIEC_EMAIL, app=doc.name, ket_qua="%s: %s" % (d.get("ncc"), ", ".join(ds_toi)))
	return dict(_goi_nguon(doc), da_xep=1)


def _thu_xin_bao_gia(tieu_de, noi_dung):
	"""Chữ thu mua soạn, bọc khuôn thư chung với banner Yêu cầu báo giá."""
	from vagabond import thu_khung as tk

	return tk.khung(str(tieu_de or "").strip(), _tw().html_email(noi_dung), chan="ncc", nhan="Yêu cầu báo giá",
		banner="yeu_cau_bao_gia")


def _gui_thu(ncc, toi, tieu_de, html, cc):
	"""Một nguồn gửi thư của Atelier: Communication gắn vào nhà cung cấp, gửi qua hàng đợi thư."""
	try:
		from frappe.core.doctype.communication.email import _make as lam
	except ImportError:
		from frappe.core.doctype.communication.email import make as lam
	return lam(doctype="Supplier", name=ncc, content=html, subject=tieu_de, recipients=", ".join(toi), cc=cc or None,
		sent_or_received="Sent", communication_medium="Email", send_email=True)
