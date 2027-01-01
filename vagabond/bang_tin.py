# -*- coding: utf-8 -*-
"""Bảng thông báo ở phân hệ Nhân sự (anh Việt 30/12/2026).

Phần lớn tờ trên bảng hệ thống TỰ LẤY từ dữ liệu có sẵn, xong việc thì tờ tự gỡ: giấy bếp, ca sắp tới, hồ sơ còn thiếu, đơn chờ duyệt, lịch mới, ngày lễ.
Tin ghim tay chỉ cho điều app không biết, có ngày hết hạn. Giám đốc ghim cho cả công ty, quản lý ghim trong bộ phận mình.
Không đưa tiền, lương, việc riêng của người khác lên bảng: tờ của ai chỉ người đó thấy, máy chủ lọc trước khi trả."""

import datetime

import frappe
from frappe.utils import getdate, now_datetime

from vagabond import cham_cong as cc

DT = "Vagabond Bang Tin"
CHUNG, NHAC = "chung", "nhac"
CONG_TY, BO_PHAN, NGUOI = "cong_ty", "bo_phan", "nguoi"
TOI_DA_NGAY = 60
NGAY_LE_TRUOC = 7
O = ["name", "loai", "tieu_de", "noi_dung", "pham_vi", "bo_phan", "nguoi", "thu", "tu_ngay", "den_ngay", "ghim_boi", "ghim_ten"]


# ------------------------------------------------------------- thuần

def thay_tin(t, toi, bo_phan, nay):
	"""THUẦN: người này có thấy tin hôm nay không. Người ghim luôn thấy tin mình còn hạn, để sửa hay gỡ."""
	if not (t["tu_ngay"] <= nay <= t["den_ngay"]):
		return False
	if t["ghim_boi"] == toi:
		return True
	if t["loai"] == NHAC and t.get("thu") and str(nay.weekday()) not in t["thu"].split(","):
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
	tua, nd = " ".join(str(d.get("tieu_de") or "").split()), str(d.get("noi_dung") or "").strip()
	if not tua:
		raise ValueError("Ghi tiêu đề tin.")
	if len(tua) > 80 or len(nd) > 500:
		raise ValueError("Tiêu đề tối đa 80 chữ, nội dung tối đa 500 chữ.")
	den = d.get("den_ngay")
	if not isinstance(den, datetime.date) or den < nay:
		raise ValueError("Chọn ngày hết hạn từ hôm nay trở đi.")
	if (den - nay).days > TOI_DA_NGAY:
		raise ValueError("Tin ghim tối đa %d ngày." % TOI_DA_NGAY)
	thu = sorted({x for x in str(d.get("thu") or "").split(",") if x in set("0123456")}) if loai == NHAC else []
	if thu and not any(str((nay + datetime.timedelta(days=i)).weekday()) in thu for i in range((den - nay).days + 1)):
		raise ValueError("Từ hôm nay tới ngày hết hạn không có ngày nào trúng thứ đã chọn.")
	return {"loai": loai, "pham_vi": pv, "tieu_de": tua, "noi_dung": nd, "tu_ngay": nay, "den_ngay": den, "thu": ",".join(thu)}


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


def _tin(hs, cua):
	from vagabond.ho_so_nhan_su import bo_phan_cua_tk

	nay, toi = getdate(), frappe.session.user
	e = bo_phan_cua_tk(toi) or (hs.bo_phan if hs else "")
	ra = []
	for t in frappe.get_all(DT, filters={"den_ngay": [">=", nay], "go_luc": ["is", "not set"]}, fields=O, order_by="creation desc", limit_page_length=0):
		t.tu_ngay, t.den_ngay = getdate(t.tu_ngay), getdate(t.den_ngay)
		if not thay_tin(t, toi, e, nay):
			continue
		ai = "Cả công ty" if t.pham_vi == CONG_TY else _ten_bp(t.bo_phan) if t.pham_vi == BO_PHAN else ("Chỉ bạn thấy" if t.nguoi == toi else "Chỉ %s thấy" % _ten_nguoi(t.nguoi))
		ra.append(_to("tin:" + t.name, 1 if t.pham_vi == NGUOI else 2, "Nhắc nhở" if t.loai == NHAC else "Thông báo", t.tieu_de, t.noi_dung,
			None, "hong" if t.loai == NHAC else "trang", "#3E8EDE", tin=t.name, ai=ai, boi=t.ghim_ten, den=str(t.den_ngay),
			go=1 if t.ghim_boi == toi or (_ghim_duoc(cua) and _pv_cua(t, cua)) else 0))
	return ra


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
def ghim(loai=None, pham_vi=None, bo_phan=None, nguoi=None, tieu_de=None, noi_dung=None, den_ngay=None, thu=None):
	k = khung_ghim()
	try:
		d = kiem_tin({"loai": loai, "pham_vi": pham_vi, "tieu_de": tieu_de, "noi_dung": noi_dung, "den_ngay": cc.ngay(den_ngay) if den_ngay else None, "thu": thu}, getdate())
	except ValueError as e:
		frappe.throw(str(e))
	if pham_vi == CONG_TY and not k["cong_ty"]:
		frappe.throw("Tin cho cả công ty do giám đốc ghim.", frappe.PermissionError)
	if pham_vi == BO_PHAN and bo_phan not in [x["ma"] for x in k["bo_phan"]]:
		frappe.throw("Chọn bộ phận bạn phụ trách.", frappe.PermissionError)
	if pham_vi == NGUOI and nguoi not in [x["ma"] for x in k["nguoi"]]:
		frappe.throw("Chọn nhân viên trong bộ phận bạn phụ trách.", frappe.PermissionError)
	toi = frappe.session.user
	doc = frappe.get_doc(dict(d, doctype=DT, bo_phan=bo_phan if pham_vi == BO_PHAN else None, nguoi=nguoi if pham_vi == NGUOI else None,
		ghim_boi=toi, ghim_ten=_ten_nguoi(toi)))
	doc.flags.vgb_bang_tin = True
	doc.insert(ignore_permissions=True)
	if pham_vi == NGUOI and nguoi != toi:
		from vagabond import thong_bao

		frappe.db.after_commit.add(lambda: thong_bao.gui(nguoi, d["tieu_de"], d["noi_dung"] or "Xem trên Bảng thông báo ở Nhân sự.", "/bep/phan-he-nhan-su", "bangtin:%s" % doc.name))
	return lay()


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
