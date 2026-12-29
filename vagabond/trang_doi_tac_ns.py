"""v944 Trang Biến động nhân sự cho Phòng Nhân sự bên ngoài: hr.thevagabondpatisserie.com.

Anh Việt 22/12/2026: Phòng Nhân sự có trang riêng, tự đăng nhập, xem nhân sự đúng lúc này, không vào
app nội bộ. Nhân viên sửa hồ sơ thì trang tự có, có lịch sử, cuối tháng Kế toán chốt.

- Tài khoản theo email do Kế toán cấp, KHÔNG phải tài khoản của app (không tạo User), nên không có
  đường nào từ đây vào app hay Desk. Đăng nhập bằng mã 6 số gửi về đúng email đó, sống 10 phút, sai 5
  lần là bỏ. Phiên 12 giờ; Kế toán tắt tài khoản thì phiên đang mở hết hiệu lực ngay.
- Chỉ xem và tải. Không có hàm nào ở đây ghi vào hồ sơ, công hay lương.
- Danh sách không mang số căn cước, tài khoản, mã số thuế; mở từng người mới có và có ghi nhật ký.
- Tháng đã chốt đọc bản chụp lúc khoá kỳ (luong_ky.chup), tháng đang mở đọc số lúc này.
- Trả lời lúc xin mã luôn giống nhau dù email có được cấp hay không, để không dò được danh sách.
"""
import datetime
import re

MA_SONG_PHUT = 10
MA_SAI_TOI_DA = 5
MA_MOI_30_PHUT = 5
PHIEN_GIO = 12
SO_THANG = 4
RE_EMAIL = re.compile(r"^[^@\s,;<>\"']+@[^@\s,;<>\"']+\.[a-z]{2,}$")
CAU_GUI = "Nếu email này được cấp quyền, mã đăng nhập đã được gửi tới hộp thư. Mã dùng trong 10 phút."


# ------------------------------------------------------------- thuần

def chuan_email(v):
	"""THUẦN: email chữ thường, "" nếu sai dạng."""
	e = str(v or "").strip().lower()
	return e if len(e) <= 140 and RE_EMAIL.match(e) else ""


def la_trang(host, duong, mien):
	"""THUẦN: trang nhân sự CHỈ có ở "/" của tên miền hr. Không có đường nào trên tên miền khách, app
	hay ERP mở được trang này (anh Việt 22/12/2026: link nội bộ và link khách từng bị lẫn)."""
	h = str(host or "").split(":")[0].strip().lower()
	d = str(duong or "").strip("/ ")
	return h == mien and d == ""


def cac_thang(hom_nay, so=SO_THANG):
	"""THUẦN: các tháng chọn được, mới trước."""
	ra, d = [], hom_nay.replace(day=1)
	for _i in range(so):
		ra.append(d.strftime("%Y-%m"))
		d = (d - datetime.timedelta(days=1)).replace(day=1)
	return ra


def ket_luan_ma(r, bam_gui, bay_gio):
	"""THUẦN: kết quả đối mã với dòng mã đã khoá: "" là đúng, còn lại là lý do."""
	if not r or r.get("da_dung") or r["het_han"] <= bay_gio:
		return "het_han"
	if int(r.get("so_lan_sai") or 0) >= MA_SAI_TOI_DA:
		return "sai_qua_nhieu"
	return "" if r["bam"] == bam_gui else "sai"


def tom_tat(nguoi, thang):
	"""THUẦN: bốn số lớn trên đầu trang."""
	from vagabond import bang_ns as b
	return {"dang_lam": sum(1 for n in nguoi if n["nhom"] != b.NGHI), "moi": sum(1 for n in nguoi if str(n.get("ngay_vao") or "")[:7] == thang),
		"nghi": sum(1 for n in nguoi if str(n.get("ngay_nghi") or "")[:7] == thang), "thieu": sum(1 for n in nguoi if n["nhom"] == b.THIEU)}


# ------------------------------------------------------------- phần chạm Frappe

import hmac  # noqa: E402
import os  # noqa: E402
import secrets  # noqa: E402

import frappe  # noqa: E402
from frappe.rate_limiter import rate_limit  # noqa: E402

DT = "Vagabond Doi Tac NS"
DT_PHIEN = "Vagabond Phien Doi Tac"
DT_NK = "Vagabond Nhat Ky Doi Tac"
BANG_MOC = ("Vagabond Ho So Nhan Su", "Employee", "Vagabond Lich Su NS", "Vagabond Bien Dong NS", "Vagabond Yeu Cau Nhan Su",
	"Vagabond Lich Ca", "Vagabond Ky Cong", "Vagabond Onboard", "Vagabond Danh Gia Thu Viec")


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def _bam(chuoi):
	from vagabond.dang_nhap import _bam as b
	return b("doi-tac-ns:%s" % chuoi)


def _luu(doc, them=False):
	doc.flags.vgb_doi_tac = True
	return doc.insert(ignore_permissions=True) if them else doc.save(ignore_permissions=True)


def _nk(dt, email, viec, chi_tiet=""):
	_luu(frappe.get_doc({"doctype": DT_NK, "doi_tac": dt, "email": email, "viec": viec, "chi_tiet": str(chi_tiet or "")[:140],
		"luc": _bay_gio()}), True)


# ---------- đăng nhập

@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=12, seconds=600)
def gui_ma(email=None):
	"""Gửi mã đăng nhập. Luôn trả cùng một câu."""
	e = chuan_email(email)
	if e:
		_phat_ma(e)
	return {"ok": 1, "cau": CAU_GUI}


def _phat_ma(e):
	"""Khoá dòng tài khoản rồi mới đếm, để hai lượt cùng lúc không vượt trần số mã."""
	r = frappe.db.sql("select name, ten from `tab%s` where email=%%s and hoat_dong=1 for update" % DT, (e,), as_dict=True)
	if not r:
		return None
	bg = _bay_gio()
	if frappe.db.count(DT_PHIEN, {"doi_tac": r[0].name, "loai": "Mã", "creation": [">", bg - datetime.timedelta(minutes=30)]}) >= MA_MOI_30_PHUT:
		return None
	ma = "".join(secrets.choice("0123456789") for _ in range(6))
	_luu(frappe.get_doc({"doctype": DT_PHIEN, "doi_tac": r[0].name, "loai": "Mã", "bam": _bam("%s:%s" % (r[0].name, ma)),
		"het_han": bg + datetime.timedelta(minutes=MA_SONG_PHUT)}), True)
	if not getattr(frappe.flags, "vagabond_kiem_that", False):
		frappe.enqueue("vagabond.trang_doi_tac_ns.gui_thu_ma", queue="short", email=e, ten=r[0].ten, ma=ma, enqueue_after_commit=True)
	return ma


def gui_thu_ma(email, ten, ma):
	from vagabond import thu_khung as t
	than = t.doan("Xin chào %s," % t.h(ten or email)) + t.doan("Mã đăng nhập trang Biến động nhân sự của The Vagabond:") + \
		t.o_kem('<span style="font-size:28px;font-weight:700;letter-spacing:6px">%s</span>' % t.h(ma)) + \
		t.doan("Mã dùng được trong %d phút, một lần. Nếu bạn không yêu cầu mã này thì bỏ qua thư." % MA_SONG_PHUT)
	frappe.sendmail(recipients=[email], subject="Mã đăng nhập trang nhân sự The Vagabond", now=True,
		message=t.khung("Mã đăng nhập", than, chan="ncc", nhan="Trang nhân sự", banner="du_lieu_tinh_luong"))


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def xac_thuc(email=None, ma=None):
	"""Đối mã, trả mã phiên. Trang giữ mã phiên trong thẻ trình duyệt, đóng thẻ là mất."""
	e = chuan_email(email)
	so = re.sub(r"\D", "", str(ma or ""))
	r = frappe.db.sql("select name, ten from `tab%s` where email=%%s and hoat_dong=1 for update" % DT, (e,), as_dict=True) if e and len(so) == 6 else []
	if not r:
		return {"ok": 0, "ly_do": "sai"}
	dt, bg = r[0], _bay_gio()
	m = frappe.db.sql("select name, bam, so_lan_sai, da_dung, het_han from `tab%s` where doi_tac=%%s and loai='Mã' order by creation desc "
		"limit 1 for update" % DT_PHIEN, (dt.name,), as_dict=True)
	ly = ket_luan_ma(m[0] if m else None, _bam("%s:%s" % (dt.name, so)), bg)
	if ly:
		if ly == "sai":
			frappe.db.set_value(DT_PHIEN, m[0].name, "so_lan_sai", int(m[0].so_lan_sai or 0) + 1)
		return {"ok": 0, "ly_do": ly}
	frappe.db.set_value(DT_PHIEN, m[0].name, "da_dung", 1)
	tok = secrets.token_urlsafe(48)
	_luu(frappe.get_doc({"doctype": DT_PHIEN, "doi_tac": dt.name, "loai": "Phiên", "bam": _bam(tok),
		"het_han": bg + datetime.timedelta(hours=PHIEN_GIO)}), True)
	frappe.db.set_value(DT, dt.name, "lan_cuoi", bg)
	_nk(dt.name, e, "Đăng nhập")
	return {"ok": 1, "token": tok, "email": e}


def _phien(token):
	"""Tài khoản của phiên còn hạn và còn được cấp, không thì None."""
	if not token:
		return None
	r = frappe.db.get_value(DT_PHIEN, {"bam": _bam(token), "loai": "Phiên", "het_han": [">", _bay_gio()]}, ["name", "doi_tac", "bam"], as_dict=True)
	if not r or not hmac.compare_digest(str(r.bam), _bam(token)):
		return None
	d = frappe.db.get_value(DT, r.doi_tac, ["name", "email", "ten", "hoat_dong"], as_dict=True)
	return d if d and int(d.hoat_dong or 0) else None


HET_PHIEN = {"ok": 0, "ly_do": "chua_dang_nhap"}


@frappe.whitelist(allow_guest=True, methods=["POST"])
def thoat(token=None):
	for d in frappe.get_all(DT_PHIEN, filters={"bam": _bam(token), "loai": "Phiên"}, pluck="name") if token else []:
		frappe.delete_doc(DT_PHIEN, d, ignore_permissions=True, force=True)
	return {"ok": 1}


# ---------- số liệu

def _moc(thang):
	"""Dấu của số liệu lúc này: bảng nào có dòng thêm, sửa, xoá thì dấu đổi. Rẻ để trang hỏi mỗi phút."""
	phan = []
	for b in BANG_MOC:
		r = frappe.db.sql("select count(*), max(modified) from `tab%s`" % b)[0]
		phan.append("%s:%s" % (r[0], r[1]))
	return _bam("|".join([thang, str(_bay_gio().date())] + phan))[:24]


def _lay(thang):
	"""(số liệu nhân sự, kỳ) của tháng: đã chốt thì bản chụp, chưa thì lúc này."""
	from vagabond import bang_ns, luong_ky
	ky = luong_ky._ky(thang) or {}
	khoa, ban = int(ky.get("khoa") or 0), int(ky.get("ban") or 0)
	chot = luong_ky.ban_chot(thang, ban) if khoa else None
	return (chot["ns"] if chot else bang_ns.du_lieu(thang)), {"khoa": khoa, "ban": ban, "luc": str(ky.get("khoa_luc") or "")[:16],
		"tu_dong": int(ky.get("tu_dong") or 0)}


def _ky_thang(ds):
	"""Trạng thái khoá của từng tháng, cho mục Tệp đã chốt."""
	from vagabond import luong_ky
	ra = []
	for t in ds:
		k = luong_ky._ky(t) or {}
		ra.append({"thang": t, "khoa": int(k.get("khoa") or 0), "ban": int(k.get("ban") or 0), "luc": str(k.get("khoa_luc") or "")[:16]})
	return ra


def _thang(thang):
	from vagabond import cham_cong as cc
	ds = cac_thang(cc._hom_nay())
	return (thang if thang in ds else ds[0]), ds


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=600, seconds=600)
def du_lieu(token=None, thang=None, moc=None):
	"""Danh sách của tháng. moc: dấu của lần trước, chưa đổi gì thì chỉ trả khong_doi."""
	p = _phien(token)
	if not p:
		return HET_PHIEN
	from vagabond import bang_ns, cham_cong as cc
	thang, ds = _thang(thang)
	m = _moc(thang)
	luc = str(_bay_gio())[:16]
	if moc and moc == m:
		return {"ok": 1, "khong_doi": 1, "luc": luc}
	d, ky = _lay(thang)
	return {"ok": 1, "moc": m, "luc": luc, "email": p.email, "thang": thang, "cac_thang": ds, "ky": ky, "ky_thang": _ky_thang(ds),
		"ngay_khoa": int(cc._cd().get("ngay_khoa_ky") or 0), "so": tom_tat(d["nguoi"], thang),
		"nguoi": [bang_ns.cho_danh_sach(n) for n in d["nguoi"]], "thay_doi": [bang_ns.doi_cho_danh_sach(x) for x in d["thay_doi"]]}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=300, seconds=600)
def chi_tiet(token=None, nhan_vien=None, thang=None):
	"""Đủ thông tin một người, kèm lịch sử sửa. Mỗi lần mở ghi một dòng nhật ký."""
	p = _phien(token)
	if not p:
		return HET_PHIEN
	from vagabond import bang_ns, lich_su_ns
	thang, _ds = _thang(thang)
	d, ky = _lay(thang)
	n = next((x for x in d["nguoi"] if x["nhan_vien"] == nhan_vien), None)
	if not n:
		return {"ok": 0, "ly_do": "khong_thay"}
	if ky["khoa"]:
		ls = [x for x in d["thay_doi"] if x["nhan_vien"] == nhan_vien]
	else:
		ls = [lich_su_ns.mot_dong(x, n["ma"]) for x in lich_su_ns.ds(nhan_vien=nhan_vien, gioi_han=50)]
	_nk(p.name, p.email, "Xem hồ sơ", n["ma"])
	return {"ok": 1, "nguoi": dict(n, thieu=bang_ns.thieu_gi(n)), "cham": d["cham"].get(nhan_vien) or {}, "lich_su": ls}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def tai_excel(token=None, thang=None):
	"""Tệp theo cấu trúc bảng lương. Tháng đã chốt là đúng bản chốt, chưa chốt thì ghi rõ tạm tính."""
	p = _phien(token)
	if not p:
		return HET_PHIEN
	import base64
	from vagabond import luong_ky
	thang, _ds = _thang(thang)
	ky = luong_ky._ky(thang) or {}
	khoa, ban = int(ky.get("khoa") or 0), int(ky.get("ban") or 0)
	tep, _so = luong_ky.lam_tep(thang, ban, kin=False, tam=not khoa)
	_nk(p.name, p.email, "Tải Excel", "%s %s" % (thang, "bản %d" % ban if khoa else "tạm tính"))
	return {"ok": 1, "ten": luong_ky.ten_tep(thang, ban) if khoa else "tam-tinh-%s.xlsx" % thang, "tep": base64.b64encode(tep).decode()}


# ---------- Kế toán cấp tài khoản (trong app)

def _kiem_ke_toan():
	from vagabond import cham_cong as cc
	if not cc.la_ke_toan_gd():
		frappe.throw("Chỉ Kế toán và giám đốc quản lý trang nhân sự.", frappe.PermissionError)


@frappe.whitelist()
def quan_ly():
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("NSBC", lambda: None)
	return _doc_quan_ly()


def _doc_quan_ly():
	"""Màn Trang nhân sự: đường link, người được cấp, tài khoản nhận lương chờ xác nhận, ai còn thiếu gì."""
	_kiem_ke_toan()
	from vagabond import bang_ns, cham_cong as cc, lich_su_ns
	from vagabond.ten_mien import MIEN_NS
	d = bang_ns.du_lieu(cc._hom_nay().strftime("%Y-%m"))
	return {"link": "https://%s" % MIEN_NS, "ds": [{"ma": r.name, "email": r.email, "ten": r.ten or "", "hoat_dong": int(r.hoat_dong or 0),
		"lan_cuoi": str(r.lan_cuoi or "")[:16]} for r in frappe.get_all(DT, fields=["name", "email", "ten", "hoat_dong", "lan_cuoi"],
		order_by="hoat_dong desc, creation asc", limit_page_length=0)], "cho": lich_su_ns.cho_xac_nhan(),
		"thieu": [{"ho_ten": n["ho_ten"], "bo_phan": n["bo_phan"], "thieu": bang_ns.thieu_gi(n)} for n in d["nguoi"] if n["nhom"] == bang_ns.THIEU],
		"nguoi": bang_ns.chon_nguoi()}


@frappe.whitelist(methods=["POST"])
def hien_nguoi(ma=None, hien=1):
	"""Kế toán chọn một nhân viên có trên trang và tệp gửi Phòng Nhân sự hay không. Bản đã chốt giữ nguyên."""
	_kiem_ke_toan()
	from vagabond import ho_so_nhan_su as hs_m
	if not ma or not frappe.db.exists(hs_m.DT, ma):
		frappe.throw("Không thấy hồ sơ này.")
	doc = hs_m._doc_khoa(ma)
	doc.trang_ns = "Hiện" if str(hien) in ("1", "true", "True") else "Ẩn"
	hs_m._luu(doc)
	return _doc_quan_ly()


@frappe.whitelist(methods=["POST"])
def cap(email=None, ten=None):
	"""Cấp quyền xem cho một email. Máy không tự gửi thư: Kế toán báo người đó mở link rồi nhập email."""
	_kiem_ke_toan()
	e = chuan_email(email)
	if not e:
		frappe.throw("Email chưa đúng. Ví dụ đúng: ten@congty.com.")
	ten = " ".join(str(ten or "").split())[:100]
	if not ten:
		frappe.throw("Ghi tên người dùng tài khoản này.")
	cu = frappe.db.sql("select name, hoat_dong from `tab%s` where email=%%s for update" % DT, (e,), as_dict=True)
	if cu:
		if int(cu[0].hoat_dong or 0):
			frappe.throw("Email này đã được cấp rồi.")
		return bat_tat(cu[0].name, 1)
	try:
		_luu(frappe.get_doc({"doctype": DT, "email": e, "ten": ten, "hoat_dong": 1, "nguoi_moi": frappe.session.user}), True)
	except frappe.DuplicateEntryError:
		frappe.throw("Email này đã được cấp rồi.")
	return _doc_quan_ly()


@frappe.whitelist(methods=["POST"])
def bat_tat(ma=None, hoat_dong=0):
	"""Tắt thì xoá luôn mã và phiên đang mở của người đó."""
	_kiem_ke_toan()
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy tài khoản này.")
	doc = frappe.get_doc(DT, ma)
	doc.hoat_dong = 1 if str(hoat_dong) in ("1", "true", "True") else 0
	_luu(doc)
	if not doc.hoat_dong:
		frappe.db.delete(DT_PHIEN, {"doi_tac": ma})
	return _doc_quan_ly()


def don_dep():
	"""Hằng đêm: xoá mã và phiên đã hết hạn."""
	frappe.db.delete(DT_PHIEN, {"het_han": ["<", _bay_gio() - datetime.timedelta(days=1)]})


# ---------- dựng trang

def dung_html():
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "doi_tac_ns.html"), encoding="utf-8") as f:
		return f.read()


try:
	from frappe.website.page_renderers.base_renderer import BaseRenderer
except Exception:  # bộ kiểm khung không có Frappe
	BaseRenderer = object


class TrangDoiTacNS(BaseRenderer):
	"""Phát trang ở "/" của tên miền hr. Trang rỗng, số liệu chỉ tải sau khi đăng nhập."""

	def __init__(self, path=None, http_status_code=None):
		self.path = str(path or "").strip("/ ")
		self.http_status_code = http_status_code or 200
		self.headers = None
		self.dung_trang = False
		try:
			from vagabond.ten_mien import MIEN_NS
			req = getattr(frappe.local, "request", None)
			self.dung_trang = bool(req) and la_trang(req.host, req.path, MIEN_NS)
		except Exception:
			self.dung_trang = False

	def can_render(self):
		return self.dung_trang

	def render(self):
		from werkzeug.wrappers import Response
		r = Response(dung_html(), mimetype="text/html")
		r.headers["Cache-Control"] = "no-store"
		r.headers["X-Robots-Tag"] = "noindex, nofollow"
		r.headers["X-Frame-Options"] = "DENY"
		r.headers["Referrer-Policy"] = "no-referrer"
		return r
