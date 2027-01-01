# -*- coding: utf-8 -*-
"""Bảng thông báo ở phân hệ Nhân sự (anh Việt 30/12/2026).

Phần lớn tờ trên bảng hệ thống TỰ LẤY từ dữ liệu có sẵn, xong việc thì tờ tự gỡ: giấy bếp, ca sắp tới, hồ sơ còn thiếu, đơn chờ duyệt, lịch mới, ngày lễ.
Tin ghim tay chỉ cho điều app không biết, có ngày hết hạn. Giám đốc ghim cho cả công ty, quản lý ghim trong bộ phận mình.
Không đưa tiền, lương, việc riêng của người khác lên bảng: tờ của ai chỉ người đó thấy, máy chủ lọc trước khi trả."""

import datetime
import hashlib

import frappe
from frappe.utils import cint, get_datetime, getdate, now_datetime

from vagabond import bang_tin_thuan as T, cham_cong as cc
from vagabond.duong_app import ten_man

DT = "Vagabond Bang Tin"
DT_XEM = "Vagabond Bang Tin Xem"
VIEC_AI = "bang_tin_viet_gon"
DUONG = "/bep/phan-he-nhan-su?mo=%s"
CHUNG, NHAC = "chung", "nhac"
CONG_TY, BO_PHAN, NGUOI = "cong_ty", "bo_phan", "nguoi"
TOI_DA_NGAY = 60
NGAY_LE_TRUOC = 7
O = ["name", "loai", "tieu_de", "noi_dung", "noi_dung_html", "viec", "han", "bao", "ban", "pham_vi", "bo_phan", "nguoi", "thu", "tu_ngay", "den_ngay", "ghim_boi", "ghim_ten", "creation", "mon", "man"]


# ------------------------------------------------------------- thuần

def dung_thu(t, nay):
	"""THUẦN: tin nhắc theo thứ thì hôm nay có phải ngày hiện không. Ngày không hiện thì người nhận không mở được tin, nên không báo, không nhắc."""
	return not (t["loai"] == NHAC and t.get("thu")) or str(nay.weekday()) in t["thu"].split(",")


def thay_tin(t, toi, bo_phan, nay):
	"""THUẦN: người này có thấy tin hôm nay không. Người ghim luôn thấy tin mình còn hạn, để sửa hay gỡ."""
	if not (t["tu_ngay"] <= nay <= t["den_ngay"]):
		return False
	if t["ghim_boi"] == toi:
		return True
	if not dung_thu(t, nay):
		return False
	if t["pham_vi"] == CONG_TY:
		return True
	if t["pham_vi"] == BO_PHAN:
		return bool(bo_phan) and t["bo_phan"] == bo_phan
	return t["pham_vi"] == NGUOI and t["nguoi"] == toi


def kiem_tin(d, nay):
	"""THUẦN: kiểm tin người ghim gửi lên. Sai thì ValueError câu báo."""
	loai, pv = d.get("loai"), d.get("pham_vi")
	if loai not in (CHUNG, NHAC) or pv not in (CONG_TY, BO_PHAN, NGUOI):
		raise ValueError("Chọn lại loại tin và người thấy tin.")
	tua, viec = (" ".join(str(d.get(k) or "").split()) for k in ("tieu_de", "viec"))
	co_dang = T.sach_html(d.get("noi_dung"))
	nd = T.chu_tho(co_dang)
	if not tua:
		raise ValueError("Ghi tiêu đề tin.")
	if len(tua) > 80 or len(viec) > 140 or len(nd) > T.TOI_DA_CHU or len(co_dang) > T.TOI_DA_HTML:
		raise ValueError("Tiêu đề tối đa 80 chữ, việc cần làm 140 chữ, nội dung %d chữ." % T.TOI_DA_CHU)
	if not nd and "<img" not in co_dang:
		co_dang = ""
	man = str(d.get("man") or "")
	if man and not ten_man(man):
		raise ValueError("Chọn lại màn cần mở.")
	han, den = d.get("han") if viec else None, d.get("den_ngay")
	if han and (not isinstance(han, datetime.date) or (han < nay and han != d.get("han_cu"))):
		raise ValueError("Chọn hạn làm xong từ hôm nay trở đi.")
	# Tờ phải còn trên bảng tới hết hạn việc.
	if han and isinstance(den, datetime.date) and den < han:
		den = han
	if not isinstance(den, datetime.date) or den < nay:
		raise ValueError("Chọn ngày hết hạn từ hôm nay trở đi.")
	if (den - nay).days > TOI_DA_NGAY:
		raise ValueError("Tin ghim tối đa %d ngày." % TOI_DA_NGAY)
	thu = sorted({x for x in str(d.get("thu") or "").split(",") if x in set("0123456")}) if loai == NHAC else []
	if thu and not any(str((nay + datetime.timedelta(days=i)).weekday()) in thu for i in range((den - nay).days + 1)):
		raise ValueError("Từ hôm nay tới ngày hết hạn không có ngày nào trúng thứ đã chọn.")
	return {"loai": loai, "pham_vi": pv, "tieu_de": tua, "noi_dung": nd, "noi_dung_html": co_dang, "viec": viec, "han": han, "tu_ngay": nay, "den_ngay": den, "thu": ",".join(thu), "man": man}


def le_sap_toi(nay, co_san, them, bo):
	"""THUẦN: ngày lễ gần nhất trong vài ngày tới: (ngày, tên) hoặc None. co_san: [{ngay, ten}]."""
	ten = {x["ngay"]: x["ten"] for x in co_san}
	for x in them or []:
		ten.setdefault(str(x), "Ngày lễ")
	co = sorted(d for d in ten if d not in set(bo or []) and 0 <= (datetime.date.fromisoformat(d) - nay).days <= NGAY_LE_TRUOC)
	return (datetime.date.fromisoformat(co[0]), ten[co[0]]) if co else None


def xep(to):
	"""THUẦN: việc phải làm lên trước, tin để biết xuống sau; cùng mức thì giữ thứ tự đưa vào."""
	return sorted(to, key=lambda x: x["muc"])


# ------------------------------------------------------------- tờ hệ thống tự lấy

def _to(ma, muc, nhan, ten, phu="", mo=None, mau="trang", dinh="#3E8EDE", **k):
	return dict({"ma": ma, "muc": muc, "nhan": nhan, "ten": ten, "phu": phu, "mo": mo, "mau": mau, "dinh": dinh}, **k)


def _to_ho_so(hs, bg):
	from vagabond import ho_so_nhan_su as H

	cua = frappe.get_all(H.DT, filters={"nguoi_dung": frappe.session.user}, pluck="name", limit_page_length=0)
	# Tập vai trống: chỉ lấy việc trên hồ sơ của chính mình, không lấy hồ sơ mình duyệt.
	return [_to("hs:%s:%d" % (v["ma"], i), 3, "Hồ sơ của bạn", v["nhom"], v["phu"], v, "hong", "#E0533D")
		for i, v in enumerate(H.viec(frappe.session.user, set(), chi_ma=cua)[:2])] if cua else []


def _to_don(hs, bg):
	from vagabond import yeu_cau_ns

	ds = [v for v in yeu_cau_ns.viec(frappe.session.user, cc._vai()) if v.get("loai") == "yeu_cau_ns"]
	ra = [_to("don:%s" % v["ma"], 2, "Chờ bạn đồng ý", v["tieu_de"], v["phu"], v, "xanh", "#E0533D") for v in ds if v.get("mo") == "lich"]
	cho = [v for v in ds if v.get("mo") == "duyet"]
	if cho:
		mo = dict(cho[0], nhom_don="") if len(cho) > 1 else cho[0]
		ra.append(_to("duyet", 2, "Chờ bạn duyệt", "Đơn nhân sự", ", ".join("%s %s" % (v["tieu_de"], v["phu"]) for v in cho), mo, "xanh", "#E0533D"))
	return ra


def _to_ca(hs, bg):
	if not hs:
		return []
	nay = bg.date()
	ds = cc.dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [nay - datetime.timedelta(days=1), nay + datetime.timedelta(days=7)]], "trang_thai": cc.DA_GUI})
	con = sorted(((cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra), r) for r in ds if r.gio_vao and r.gio_ra and not r.ra_luc), key=lambda x: x[0][0])
	con = [(k, r) for k, r in con if k[1] > bg]
	if not con:
		return []
	(bd, _kt), r = con[0]
	phu = "%s, %s tới %s" % ("Hôm nay" if getdate(r.ngay) == nay else cc.ten_ngay(r.ngay), r.gio_vao, r.gio_ra)
	viec = cc._viec_cua_ca(hs, [r], bg) if bd.date() <= nay else None
	so = (viec["tong"] - viec["xong"]) if viec else 0
	return [_to("ca", 4, "Ca của bạn", phu, "Còn %d việc phải xong trong ca" % so if so > 0 else "", {"go": "NSCC" if bd.date() <= nay else "NSLV"}, "bacha", "#2E9E5B")]


def _to_lich(hs, bg):
	return [_to("lich:%s" % i, 5, "Lịch làm việc", v["tieu_de"], v["phu"], v, "bacha", "#2E9E5B") for i, v in enumerate(cc.viec_lich_moi()[:1])]


def _to_le(hs, bg):
	from vagabond import tang_ca

	cd, nay = cc._cd(), bg.date()
	le = le_sap_toi(nay, tang_ca.le_cua_nam(nay.year) + tang_ca.le_cua_nam(nay.year + 1), cd.get("ngay_le"), cd.get("bo_le"))
	return [_to("le", 6, "Ngày lễ", le[1], "Hôm nay" if le[0] == nay else cc.ten_ngay(le[0]), {"go": "NSLV"}, "trang", "#F2A93B")] if le else []


def _an_toan(viec, *a):
	"""Một nguồn hỏng thì bảng thiếu một tờ, không mất cả bảng."""
	try:
		return viec(*a)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bang_tin: %s" % viec.__name__)
		return []


# ------------------------------------------------------------- tin ghim tay

def _cua():
	"""Người này ghim được cho ai: (cả công ty?, mọi bộ phận?, các bộ phận)."""
	from vagabond import giay_nop

	if giay_nop.la_giam_doc():
		return True, True, set()
	tat, bp, _d = cc.quan_ly_cua()
	return False, tat, bp


def _ghim_duoc(cua):
	return 1 if cua[0] or cua[1] or cua[2] else 0


def _pv_cua(t, cua):
	"""Tin này nằm trong phạm vi người này quản không."""
	if cua[0]:
		return True
	if t["pham_vi"] == CONG_TY:
		return False
	from vagabond.ho_so_nhan_su import bo_phan_cua_tk

	bp = t["bo_phan"] if t["pham_vi"] == BO_PHAN else bo_phan_cua_tk(t["nguoi"])
	return cua[1] or bool(bp and bp in cua[2])


def _chuan(t):
	t.tu_ngay, t.den_ngay, t.han = getdate(t.tu_ngay), getdate(t.den_ngay), getdate(t.han) if t.han else None
	return t


def _tin(hs, cua):
	from vagabond.ho_so_nhan_su import bo_phan_cua_tk

	nay, toi = getdate(), frappe.session.user
	e = bo_phan_cua_tk(toi) or (hs.bo_phan if hs else "")
	ra = []
	ds = [t for t in map(_chuan, frappe.get_all(DT, filters={"den_ngay": [">=", nay], "go_luc": ["is", "not set"]}, fields=O, order_by="creation desc", limit_page_length=0))
		if thay_tin(t, toi, e, nay)]
	cua_toi = {r.tin: r for r in frappe.get_all(DT_XEM, filters={"nguoi": toi, "tin": ["in", [t.name for t in ds] or [""]]}, fields=["*"], limit_page_length=0)}
	for t in ds:
		r = cua_toi.get(t.name)
		xem_, xong = T.con_gia_tri(t, r, nay)
		cua_minh = t.ghim_boi == toi
		muc_lac = T.KHONG if cua_minh else T.lac(t.viec, t.han, xem_, xong, nay)
		chip = ("", "") if cua_minh else T.nhan_viec(t.viec, t.han, xem_, xong, nay)
		if t.mon and not cua_minh:
			muc_lac, chip = T.the_mon(muc_lac, chip, xong, bool(r and r.sai_ngay and getdate(r.sai_ngay) == nay))
		ai = "Cả công ty" if t.pham_vi == CONG_TY else _ten_bp(t.bo_phan) if t.pham_vi == BO_PHAN else ("Chỉ bạn thấy" if t.nguoi == toi else "Chỉ %s thấy" % _ten_nguoi(t.nguoi))
		sua = 1 if cua_minh or (_ghim_duoc(cua) and _pv_cua(t, cua)) else 0
		ra.append(_to("tin:" + t.name, 0 if muc_lac == T.MANH else 7 if t.viec and xong else 1 if t.pham_vi == NGUOI else 2, "Nhắc nhở" if t.loai == NHAC else "Món mới" if t.mon else "Thông báo", t.tieu_de, t.noi_dung,
			None, "hong" if t.loai == NHAC else "bacha" if t.mon else "trang", "#3E8EDE", tin=t.name, mon=1 if t.mon else 0, anh=_anh_mon(t.mon), ai=ai, boi=t.ghim_ten, den=str(t.den_ngay),
			go=sua, html=t.noi_dung_html or "", man=t.man or "", ten_man=ten_man(t.man), viec=t.viec or "", han=str(t.han or ""), luc=t.creation.strftime("%d/%m/%Y"), cua_minh=1 if cua_minh else 0,
			lac=muc_lac, chip=chip[0], chip_mau=chip[1], xem=1 if xem_ else 0, xong=1 if xong else 0, hoi=(r.hoi if r else "") or "", dap=(r.dap if r else "") or "",
			sua={"loai": t.loai, "pham_vi": t.pham_vi, "bo_phan": t.bo_phan or "", "nguoi": t.nguoi or "", "bao": cint(t.bao), "viec": t.viec or "", "han": str(t.han or ""), "man": t.man or "",
				"den_ngay": str(t.den_ngay), "thu": {i: 1 for i in (t.thu or "").split(",") if i}} if sua and not t.mon else None))
	return ra


def _anh_mon(phieu):
	return (frappe.db.get_value("Vagabond De Xuat Mon", phieu, "anh") or "") if phieu else ""


def _ten_bp(bp):
	from vagabond.onboard import _ten_bp as ten

	return ten(bp)


def _ten_nguoi(u):
	return frappe.db.get_value("User", u, "full_name") or "người nhận"


# ------------------------------------------------------------- cửa ngõ

@frappe.whitelist(methods=["POST"])
def lay():
	"""Mọi tờ trên bảng của người đang xem."""
	from vagabond import giay_nop

	hs, bg, cua = cc.toi(), cc._bay_gio(), _cua()
	to = []
	for viec in (_to_don, _to_ho_so, _to_ca, _to_lich, _to_le):
		to += _an_toan(viec, hs, bg)
	return {"giay": _an_toan(giay_nop.cho_bang), "to": xep(_an_toan(_tin, hs, cua) + to), "ghim": _ghim_duoc(cua), "thuong": 1 if giay_nop.xem_thuong() else 0}


@frappe.whitelist(methods=["POST"])
def khung_ghim():
	"""Các bộ phận, nhân viên mà người này ghim tin tới được."""
	cua = _cua()
	if not _ghim_duoc(cua):
		frappe.throw("Chỉ giám đốc và quản lý ghim tin được.", frappe.PermissionError)
	from vagabond.ho_so_nhan_su import tai_khoan_nv

	ds = frappe.get_all("Employee", filters={"status": "Active", "department": ["is", "set"] if cua[1] else ["in", list(cua[2]) or [""]]},
		fields=["name", "employee_name", "department"], order_by="employee_name asc", limit_page_length=0)
	tk = tai_khoan_nv([e.name for e in ds])
	bp = {b: _ten_bp(b) for b in {e.department for e in ds}}
	return {"cong_ty": 1 if cua[0] else 0, "bo_phan": [{"ma": b, "ten": t} for b, t in sorted(bp.items(), key=lambda x: x[1])],
		"nguoi": [{"ma": tk[e.name], "ten": e.employee_name, "bo_phan": bp[e.department]} for e in ds if e.name in tk]}


@frappe.whitelist(methods=["POST"])
def ghim(loai=None, pham_vi=None, bo_phan=None, nguoi=None, tieu_de=None, noi_dung=None, den_ngay=None, thu=None, viec=None, han=None, bao=None, dinh_dang=0, ma=None, man=None):
	"""Ghim tin mới, hoặc sửa tin đang trên bảng (ma). dinh_dang trống: app bản cũ còn mở gửi chữ trơn, chỉ báo điện thoại tin riêng một người như trước."""
	k, cu = khung_ghim(), _khoa_tin(ma) if ma else None
	if cu and cu.mon:
		frappe.throw("Thẻ món mới lấy từ phiếu đề xuất, không sửa ở đây. Muốn dời ngày mở bán thì mở thẻ.")
	try:
		d = kiem_tin({"loai": loai, "pham_vi": pham_vi, "tieu_de": tieu_de, "noi_dung": noi_dung if cint(dinh_dang) else T.tu_chu_tron(noi_dung), "viec": viec,
			"han": cc.ngay(han) if han else None, "han_cu": cu.han if cu else None, "den_ngay": cc.ngay(den_ngay) if den_ngay else None, "thu": thu, "man": (cu.man if cu else "") if man is None else man}, getdate())
	except ValueError as e:
		frappe.throw(str(e))
	if pham_vi == CONG_TY and not k["cong_ty"]:
		frappe.throw("Tin cho cả công ty do giám đốc ghim.", frappe.PermissionError)
	if pham_vi == BO_PHAN and bo_phan not in [x["ma"] for x in k["bo_phan"]]:
		frappe.throw("Chọn bộ phận bạn phụ trách.", frappe.PermissionError)
	if pham_vi == NGUOI and nguoi not in [x["ma"] for x in k["nguoi"]]:
		frappe.throw("Chọn nhân viên trong bộ phận bạn phụ trách.", frappe.PermissionError)
	toi = frappe.session.user
	d.update(bo_phan=bo_phan if pham_vi == BO_PHAN else None, nguoi=nguoi if pham_vi == NGUOI else None, bao=(1 if pham_vi == NGUOI else 0) if bao is None else cint(bao))
	if cu:
		doi = (cu.viec or "", cu.han) != (d["viec"], d["han"])
		del d["tu_ngay"]
		frappe.db.set_value(DT, cu.name, dict(d, ban=cint(cu.ban) + (1 if doi else 0)))
		ten = cu.name
	else:
		doc = frappe.get_doc(dict(d, doctype=DT, ghim_boi=toi, ghim_ten=_ten_nguoi(toi)))
		doc.flags.vgb_bang_tin = True
		doc.insert(ignore_permissions=True)
		ten, doi = doc.name, True
	if d["bao"] and doi:
		t = _chuan(frappe.db.get_value(DT, ten, O, as_dict=True))
		if dung_thu(t, getdate()):
			_bao([u for u in nguoi_nhan(t)[0] if u != toi], t)
	return lay()


def _khoa_tin(ma):
	"""Khoá một tin đang trên bảng mà người này được sửa, gỡ, theo dõi."""
	r = frappe.db.sql("select * from `tab%s` where name=%%s for update" % DT, (str(ma or ""),), as_dict=True)
	cua = _cua()
	if not r or r[0].go_luc or not (r[0].ghim_boi == frappe.session.user or (_ghim_duoc(cua) and _pv_cua(r[0], cua))):
		frappe.throw("Tin này đã gỡ, hoặc không phải tin bạn quản. Tải lại màn.", frappe.PermissionError)
	return _chuan(r[0])


# ------------------------------------------------------------- ai đã đọc, đã làm

def nguoi_nhan(t):
	"""Người phải đọc một tin, trừ người ghim: ({tài khoản: {ten, bo_phan}}, số nhân viên chưa có tài khoản app)."""
	from vagabond.ho_so_nhan_su import tai_khoan_nv

	if t.pham_vi == NGUOI:
		return ({} if t.nguoi == t.ghim_boi else {t.nguoi: {"ten": _ten_nguoi(t.nguoi), "bo_phan": ""}}), 0
	loc = {"status": "Active"}
	if t.pham_vi == BO_PHAN:
		loc["department"] = t.bo_phan or ""
	ds = frappe.get_all("Employee", filters=loc, fields=["name", "employee_name", "department"], order_by="employee_name asc", limit_page_length=0)
	tk = tai_khoan_nv([e.name for e in ds])
	bp = {b: _ten_bp(b) for b in {e.department for e in ds if e.department}}
	return {tk[e.name]: {"ten": e.employee_name, "bo_phan": bp.get(e.department, "")} for e in ds if tk.get(e.name) and tk[e.name] != t.ghim_boi}, sum(1 for e in ds if not tk.get(e.name))


def _tinh_hinh(t):
	"""Từng người nhận: đã đọc, đã xong, hỏi gì."""
	nay = getdate()
	nhan, khong = nguoi_nhan(t)
	co = {r.nguoi: r for r in frappe.get_all(DT_XEM, filters={"tin": t.name}, fields=["*"], limit_page_length=0)}
	ra = []
	for u, x in nhan.items():
		r = co.get(u) or frappe._dict()
		xem_, xong = T.con_gia_tri(t, r, nay)
		ra.append(dict(x, u=u, xem=1 if xem_ else 0, xong=1 if xong else 0, hoi=r.hoi or "", dap=r.dap or "", nhac_luc=get_datetime(r.nhac_luc) if r.nhac_luc else None, nhac_han=r.nhac_han))
	ra.sort(key=lambda x: (0 if x["hoi"] and not x["dap"] else 1 if not x["xem"] else 2 if t.viec and not x["xong"] else 3, x["ten"]))
	return ra, khong


def _dong_xem(tin, u):
	"""Khoá dòng đọc của một người với một tin, chưa có thì tạo. Hai máy cùng mở một lúc vẫn một dòng."""
	khoa = "%s-%s" % (tin, hashlib.sha1(u.encode()).hexdigest()[:16])
	doc = lambda: frappe.db.sql("select * from `tab%s` where name=%%s for update" % DT_XEM, (khoa,), as_dict=True)  # noqa: E731
	r = doc()
	if not r:
		moi = frappe.get_doc({"doctype": DT_XEM, "khoa": khoa, "tin": tin, "nguoi": u, "ban": -1})
		moi.flags.vgb_bang_tin = True
		moi.insert(ignore_permissions=True, ignore_if_duplicate=True)
		r = doc()
	return r[0]


def _tin_cua_toi(ma):
	"""Tin người này đang thấy trên bảng."""
	from vagabond.ho_so_nhan_su import bo_phan_cua_tk

	t = frappe.db.get_value(DT, {"name": str(ma or ""), "go_luc": ["is", "not set"]}, O, as_dict=True)
	hs, toi = cc.toi(), frappe.session.user
	if not t or not thay_tin(_chuan(t), toi, bo_phan_cua_tk(toi) or (hs.bo_phan if hs else ""), getdate()):
		frappe.throw("Tin này không còn trên bảng. Tải lại màn.", frappe.PermissionError)
	return t


@frappe.whitelist(methods=["POST"])
def xem(ma=None):
	"""Người xem vừa mở đọc tin: tờ thôi lắc."""
	t = _tin_cua_toi(ma)
	if t.ghim_boi != frappe.session.user:
		_ghi_xem(t)
	return {"xem": 1}


def _ghi_xem(t, **them):
	r, bay = _dong_xem(t.name, frappe.session.user), now_datetime()
	da_xem, da_xong = T.con_gia_tri(t, r, bay.date())
	ghi = dict({} if da_xem else {"xem_luc": bay, "ban": cint(t.ban)}, **({} if da_xong else {"xong_luc": None}))
	frappe.db.set_value(DT_XEM, r.name, dict(ghi, **them))
	return r


@frappe.whitelist(methods=["POST"])
def tra(ma=None, viec=None, chu=None):
	"""Người nhận trả lời một tin: xong, chua (bấm nhầm), hoi (chưa rõ, hỏi lại người ghim)."""
	from vagabond import thong_bao

	t, toi = _tin_cua_toi(ma), frappe.session.user
	if t.ghim_boi == toi:
		frappe.throw("Tin này do bạn ghim.")
	if viec in ("xong", "chua"):
		if not t.viec:
			frappe.throw("Tin này chỉ để biết, không có việc phải làm.")
		if t.mon:
			frappe.throw("Tải lại app rồi trả lời ba câu hỏi trên thẻ món.")
		_ghi_xem(t, xong_luc=now_datetime() if viec == "xong" else None)
	elif viec == "hoi":
		cau = " ".join(str(chu or "").split())[:300]
		if not cau:
			frappe.throw("Ghi chỗ bạn chưa rõ.")
		_ghi_xem(t, hoi=cau, hoi_luc=now_datetime(), dap=None, dap_luc=None)
		ten, u, tua = _ten_nguoi(toi), t.ghim_boi, t.tieu_de
		frappe.db.after_commit.add(lambda: thong_bao.gui(u, "%s hỏi về: %s" % (ten, tua), cau, DUONG % t.name, "bangtin-hoi:%s" % t.name))
	else:
		frappe.throw("Không rõ việc cần làm. Tải lại màn.")
	return lay()


@frappe.whitelist(methods=["POST"])
def theo_doi(ma=None):
	"""Người ghim, quản lý xem ai chưa đọc, ai chưa xong, ai đang hỏi."""
	t = _khoa_tin(ma)
	ds, khong = _tinh_hinh(t)
	return {"tong": len(ds), "xem": sum(x["xem"] for x in ds), "xong": sum(x["xong"] for x in ds), "khong_tk": khong, "viec": t.viec or "",
		"dong": [{k: x[k] for k in ("u", "ten", "bo_phan", "xem", "xong", "hoi", "dap")} for x in ds]}


@frappe.whitelist(methods=["POST"])
def nhac(ma=None):
	"""Nhắc lên điện thoại đúng những người chưa đọc hoặc chưa xong. Mỗi người cách nhau ít nhất ba giờ."""
	t = _khoa_tin(ma)
	if not dung_thu(t, getdate()):
		frappe.throw("Hôm nay tin này không hiện trên bảng của người nhận. Tới ngày hiện, hệ thống tự báo lúc 9 giờ sáng.")
	gui, vua = T.ai_can_nhac(_tinh_hinh(t)[0], t.viec, now_datetime())
	_danh_dau_nhac(t, gui)
	_bao(gui, t)
	return {"gui": len(gui), "vua": len(vua)}


def _danh_dau_nhac(t, ds, **them):
	for u in ds:
		frappe.db.set_value(DT_XEM, _dong_xem(t.name, u).name, dict({"nhac_luc": now_datetime()}, **them), update_modified=False)


@frappe.whitelist(methods=["POST"])
def dap(ma=None, nguoi=None, chu=None):
	"""Người ghim trả lời câu hỏi của một người nhận."""
	from vagabond import thong_bao

	t, cau = _khoa_tin(ma), " ".join(str(chu or "").split())[:500]
	if not cau:
		frappe.throw("Ghi câu trả lời.")
	r = frappe.db.get_value(DT_XEM, {"tin": t.name, "nguoi": str(nguoi or ""), "hoi": ["is", "set"]}, ["name", "nguoi"], as_dict=True)
	if not r:
		frappe.throw("Người này chưa hỏi gì. Tải lại màn.")
	frappe.db.set_value(DT_XEM, r.name, {"dap": cau, "dap_luc": now_datetime()})
	frappe.db.after_commit.add(lambda: thong_bao.gui(r.nguoi, "Trả lời: %s" % t.tieu_de, cau, DUONG % t.name, "bangtin-dap:%s" % t.name))
	return theo_doi(ma)


def _bao(ds, t):
	"""Báo lên điện thoại nhiều người, chạy nền để người ghim khỏi chờ. Ca bench thì không gửi ra ngoài."""
	if ds and not frappe.flags.get("vagabond_kiem_that"):
		frappe.enqueue("vagabond.bang_tin.gui_nhieu", queue="short", timeout=300, enqueue_after_commit=True, ds=ds, tieu_de=t.tieu_de,
			than=T.cau_bao(t.viec, t.han, t.noi_dung), duong=DUONG % t.name, tag="bangtin:%s" % t.name)


def gui_nhieu(ds, tieu_de, than, duong, tag):
	"""Việc nền của _bao."""
	from vagabond import thong_bao

	for u in ds:
		thong_bao.gui(u, tieu_de, than, duong, tag)


def nhac_han(chi=None):
	"""Lịch 9 giờ sáng: việc tới hạn hôm nay hoặc ngày mai mà chưa xong thì nhắc riêng người đó, mỗi hạn một lần. Tin nhắc theo thứ có bật Báo lên điện thoại
	thì mỗi ngày hiện báo một lần cho người chưa đọc. chi: danh sách tin của ca bench."""
	if frappe.flags.get("vagabond_kiem_that") and chi is None:
		return 0
	nay, so = getdate(), 0
	loc = {"den_ngay": [">=", nay], "go_luc": ["is", "not set"]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	for ten in frappe.get_all(DT, filters=loc, pluck="name", limit_page_length=0):
		try:
			t = _chuan(frappe.db.get_value(DT, ten, O, as_dict=True, for_update=True))
			toi_han = bool(t.viec and t.han and 0 <= (t.han - nay).days <= 1)
			luot = bool(t.loai == NHAC and t.thu and cint(t.bao) and t.creation.date() < nay)
			if not dung_thu(t, nay) or not (toi_han or luot):
				continue
			# Vừa ghim có báo, hay quản lý vừa bấm Nhắc, thì sáng nay không báo dồn. Lượt bị hoãn không đánh dấu đã nhắc hạn.
			bay = now_datetime()
			if cint(t.bao) and T.vua_bao(t.creation, bay):
				continue
			no = [x for x in _tinh_hinh(t)[0] if not x["xong"] and not T.vua_bao(x["nhac_luc"], bay)]
			han = [x["u"] for x in no if toi_han and (not x["nhac_han"] or getdate(x["nhac_han"]) != t.han)]
			moi = [x["u"] for x in no if luot and not x["xem"] and x["u"] not in han and not (x["nhac_luc"] and x["nhac_luc"].date() == nay)]
			_danh_dau_nhac(t, han, nhac_han=t.han)
			_danh_dau_nhac(t, moi)
			ds = han + moi
			_bao(ds, t)
			so += len(ds)
			if chi is None:
				frappe.db.commit()
		except Exception:
			if chi is not None:
				raise
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "bang_tin: nhac han %s" % ten)
	return so


@frappe.whitelist(methods=["POST"])
def viet_gon(tieu_de=None, noi_dung=None):
	"""AI rút thông báo thành một việc, một hạn để người ghim xem lại. Không tự ghim."""
	if not _ghim_duoc(_cua()):
		frappe.throw("Chỉ giám đốc và quản lý ghim tin được.", frappe.PermissionError)
	chu = T.chu_tho(T.sach_html(noi_dung))[:T.TOI_DA_CHU]
	if len(chu) < 20:
		frappe.throw("Viết nội dung thông báo trước, rồi bấm lại.")
	try:
		return T.doc_viet_gon(_goi_ai("Hôm nay là %s, %s.\nTiêu đề: %s\nThông báo:\n%s" % (cc.ten_ngay(getdate()), getdate(), str(tieu_de or "")[:80], chu)), getdate())
	except (ValueError, RuntimeError) as e:
		frappe.throw(str(e))


def _goi_ai(noi):
	try:
		import requests
	except ImportError:
		raise RuntimeError("Máy chủ thiếu thư viện gọi AI. Báo quản trị hệ thống.")
	from vagabond import mo_hinh_ai, tro_ly_loi
	from vagabond.lib import cfg, key

	khoa = key(cfg(), "tro_ly_khoa")
	if not khoa:
		raise RuntimeError("Chưa có khoá AI trong Cài đặt. Báo quản trị hệ thống.")
	try:
		r, mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_DOC_ANH, lambda m: mo_hinh_ai.than_yeu_cau(m, T.HE_THONG, noi, 1500, 0), 30, viec=VIEC_AI)
	except requests.exceptions.RequestException:
		raise RuntimeError("AI chưa trả lời. Bấm lại sau ít phút, hoặc ghi tay ô Việc cần làm.")
	if r.status_code >= 400:
		try:
			than = r.json()
		except ValueError:
			than = getattr(r, "text", "")[:2000]
		raise RuntimeError(tro_ly_loi.loi_mo_hinh(r.status_code, than, mo_hinh))
	return mo_hinh_ai.doc_chu(r.json())


@frappe.whitelist(methods=["POST"])
def go(ma=None):
	"""Gỡ tin khỏi bảng. Tin vẫn lưu để biết ai ghim, ai gỡ."""
	r = frappe.db.sql("select name, pham_vi, bo_phan, nguoi, ghim_boi, go_luc from `tab%s` where name=%%s for update" % DT, (str(ma or ""),), as_dict=True)
	toi, cua = frappe.session.user, _cua()
	if not r or not (r[0].ghim_boi == toi or (_ghim_duoc(cua) and _pv_cua(r[0], cua))):
		frappe.throw("Không gỡ được tin này. Tải lại màn.", frappe.PermissionError)
	if not r[0].go_luc:
		frappe.db.set_value(DT, r[0].name, {"go_luc": now_datetime(), "go_boi": toi})
	return lay()
