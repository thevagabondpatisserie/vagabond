# -*- coding: utf-8 -*-
"""Món mới tự lan tới mọi người và theo việc mở bán tới khi xong (anh Việt 31/12/2026).

Kế toán duyệt phiếu Đề xuất món mới là hệ thống tự ghim thẻ món lên Bảng thông báo của cả công ty, ai cũng trả lời ba câu hỏi nhanh để thuộc món;
đồng thời chia việc mở bán cho Bếp, Thu mua, Marketing, Sales, tự đánh dấu việc nào app nhìn thấy là đã xong, còn lại nhắc riêng người phụ trách mỗi sáng.
Chỉ nhắc, không chặn bán hàng. Gỡ thẻ khỏi bảng là thôi theo việc của món đó."""

import datetime

import frappe
from frappe.utils import cint, flt, getdate, now_datetime

from vagabond import bang_tin as B, mon_moi_thuan as T, size_mon

DT = "Vagabond Viec Mon Moi"
DX = "Vagabond De Xuat Mon"
O_PHIEU = ["cau_vi", "di_ung", "moc_han", "han_gio", "bao_quan", "kenh_ban", "anh_web"]
VIEC_TIN = "Đọc thẻ món rồi trả lời ba câu hỏi"
GIAM_DOC = ("Giám đốc", "AP Giám đốc")


# ------------------------------------------------------------- dữ liệu món

def _phieu_cung_mon(ten):
	"""Các phiếu đã có mã của đúng món này (nhiều phiếu lẻ, mỗi phiếu một size, vẫn là một món)."""
	goc = T.chu(size_mon.tach_ten(ten)[0])
	ds = frappe.get_all(DX, filters={"trang_thai": "Đã tạo mã", "ten_mon": ["like", "%" + size_mon.tach_ten(ten)[0] + "%"]}, fields=["name", "ten_mon", "nhom", "anh", "thanh_phan", "ma_mon", "gia_ban", "quy_cach", "nguoi_de_xuat"] + O_PHIEU, order_by="ngay_duyet asc", limit_page_length=0)
	return [p for p in ds if T.chu(size_mon.tach_ten(p.ten_mon)[0]) == goc]


def du_lieu(phieu):
	"""Thẻ món: tên, hình, thành phần, từng size với mã và giá đang bán."""
	p0 = frappe.db.get_value(DX, phieu, ["ten_mon", "nhom"], as_dict=True)
	if not p0:
		frappe.throw("Không thấy phiếu đề xuất của món này.")
	cac, con = _phieu_cung_mon(p0.ten_mon), {}
	for r in frappe.get_all("Vagabond De Xuat Mon Size", filters={"parent": ["in", [p.name for p in cac] or [""]], "parenttype": DX}, fields=["parent", "khoa_size", "gia_ban", "ma_mon"], order_by="idx asc", limit_page_length=0):
		con.setdefault(r.parent, []).append(r)
	size = {}
	for p in cac:
		k_cu = (size_mon.doc(p.quy_cach) or [size_mon.MOT_CO])[0]
		for r in con.get(p.name) or [frappe._dict(khoa_size=k_cu, gia_ban=p.gia_ban, ma_mon=p.ma_mon)]:
			if r.ma_mon:
				size[r.ma_mon] = {"k": r.khoa_size or size_mon.MOT_CO, "ngan": size_mon.ngan(r.khoa_size or size_mon.MOT_CO), "ma": r.ma_mon, "gia": cint(r.gia_ban)}
	it = {x.name: x for x in frappe.get_all("Item", filters={"name": ["in", list(size) or [""]]}, fields=["name", "image"], limit_page_length=0)}
	for g in frappe.get_all("Item Price", filters={"item_code": ["in", list(size) or [""]], "selling": 1, "price_list": "Standard Selling"}, fields=["item_code", "price_list_rate"], order_by="price_list_rate asc", limit_page_length=0):
		if flt(g.price_list_rate) > 0:
			size[g.item_code]["gia"] = cint(g.price_list_rate)
	ds = sorted(size.values(), key=lambda s: size_mon.thu_tu(s["k"]))
	anh = next((it[s["ma"]].image for s in ds if it.get(s["ma"]) and it[s["ma"]].image), "") or next((p.anh for p in cac if p.anh), "")
	return {"phieu": _phan_khach(cac), "ten": size_mon.tach_ten(p0.ten_mon)[0], "nhom": p0.nhom, "anh": anh, "thanh_phan": next((p.thanh_phan for p in reversed(cac) if p.thanh_phan), ""), "sizes": ds}


def _phan_khach(cac):
	"""Phần khách đọc ghi trên các phiếu của món, phiếu duyệt sau đứng trước. Bốn ô an toàn lấy trọn của một phiếu, không ghép nửa nọ nửa kia."""
	moi = list(reversed(cac))
	lay = lambda o: next((p.get(o) for p in moi if p.get(o)), "")  # noqa: E731
	an = next((p for p in moi if p.di_ung and p.moc_han and p.bao_quan and cint(p.han_gio)), None) or next((p for p in moi if p.di_ung or p.moc_han or p.bao_quan or cint(p.han_gio)), None) or frappe._dict()
	return {"cau_vi": lay("cau_vi"), "anh_web": next((p.anh for p in moi if cint(p.anh_web) and p.anh), ""), "di_ung": an.di_ung or "", "moc_han": an.moc_han or "", "han_gio": cint(an.han_gio), "bao_quan": an.bao_quan or "",
		"nguoi_an_toan": an.nguoi_de_xuat or "", "kenh_ban": next((p.kenh_ban or "" for p in moi), "")}


def _tp_khac():
	"""Thành phần của các món khác, dùng làm đáp án nhiễu."""
	return list({x: 1 for r in frappe.get_all(DX, filters={"thanh_phan": ["is", "set"]}, fields=["thanh_phan"], order_by="creation asc", limit_page_length=0) for x in size_mon.tach_thanh_phan(r.thanh_phan)})


def _cau(t, mon):
	"""Ba câu hỏi của người đang xem, mỗi ngày trộn lại một lần."""
	khac = [{"ten": size_mon.tach_ten(r.item_name)[0], "ma": r.name} for r in
		frappe.get_all("Item", filters={"item_group": mon["nhom"], "disabled": 0, "is_sales_item": 1, "name": ["not in", [s["ma"] for s in mon["sizes"]] or [""]]}, fields=["name", "item_name"], order_by="name asc", limit_page_length=0)]
	return T.cau_hoi(mon, khac, _tp_khac(), "%s|%s|%s" % (t.name, frappe.session.user, getdate()))


# ------------------------------------------------------------- tự lan khi có mã

def phat_an_toan(doc):
	"""Gọi ngay sau khi Kế toán duyệt. Lỗi ở phần báo tin không được làm hỏng việc tạo mã."""
	# Ca bench khác duyệt phiếu của nó thì không ghim thẻ lên bảng của cả công ty.
	if frappe.flags.get("vagabond_kiem_that") and not frappe.flags.get("vgb_ca_mon_moi"):
		return None
	diem = "vgb_mon_moi"
	frappe.db.savepoint(diem)
	try:
		return _phat(doc, 1)
	except Exception:
		frappe.db.rollback(save_point=diem)
		frappe.log_error(frappe.get_traceback(), "mon_moi: phat %s" % doc.name)


def _the_dang_ghim(ten, khoa=0):
	"""Thẻ của đúng món này còn trên bảng. khoa: đọc bản mới nhất, dùng trước khi tạo thẻ."""
	goc = T.chu(size_mon.tach_ten(ten)[0])
	for r in frappe.db.sql("select b.name, p.ten_mon from `tab%s` b join `tab%s` p on p.name=b.mon where b.go_luc is null and b.den_ngay>=%%s and p.ten_mon like %%s order by b.creation%s" % (B.DT, DX, " for update" if khoa else ""), (getdate(), "%" + size_mon.tach_ten(ten)[0] + "%"), as_dict=True):
		if T.chu(size_mon.tach_ten(r.ten_mon)[0]) == goc:
			return r.name


def _phat(doc, them_ma=0):
	"""them_ma: Kế toán vừa tạo mã mới cho món (bấm Báo cả công ty thì không)."""
	# Hai phiếu cùng một món (mỗi phiếu một size) duyệt cùng lúc vẫn ra một thẻ.
	frappe.db.sql("select name from `tabDocType` where name=%s for update", (DT,))
	co = _the_dang_ghim(doc.ten_mon, 1)
	if co:
		if them_ma:
			t = B._chuan(frappe.db.get_value(B.DT, co, B.O, as_dict=True))
			for ma, ghi in T.mo_lai(_viec(co), t.han, getdate()).items():
				frappe.db.set_value(DT, ma, ghi)
			_len_web(t, doc.name)
		return co
	nay = getdate()
	ngay = T.ngay_mo_ban(getdate(doc.ngay_ban) if doc.get("ngay_ban") else None, nay)[0]
	ten = size_mon.tach_ten(doc.ten_mon)[0]
	tin = frappe.get_doc({"doctype": B.DT, "loai": B.CHUNG, "pham_vi": B.CONG_TY, "mon": doc.name, "tieu_de": ("Món mới: %s" % ten)[:140], "noi_dung": "", "viec": VIEC_TIN, "han": ngay,
		"tu_ngay": nay, "den_ngay": ngay + datetime.timedelta(days=T.SAU_MO_BAN), "bao": 1, "ghim_boi": doc.nguoi_de_xuat, "ghim_ten": B._ten_nguoi(doc.nguoi_de_xuat)})
	tin.flags.vgb_bang_tin = True
	tin.insert(ignore_permissions=True)
	t = B._chuan(frappe.db.get_value(B.DT, tin.name, B.O, as_dict=True))
	du_viec(t)
	_len_web(t, doc.name)
	B._bao(list(B.nguoi_nhan(t)[0]), t)
	return tin.name


def du_viec(t):
	"""Thẻ món có đủ mọi việc của T.VIEC: thẻ mới, và thẻ ghim từ trước khi có thêm việc. Việc của kênh món không bán thì đánh dấu không cần."""
	from vagabond import de_xuat_mon as D, mon_moi_web
	from vagabond.ho_so_nhan_su import bo_phan_cua_tk

	co = set(frappe.get_all(DT, filters={"tin": t.name}, pluck="viec", limit_page_length=0))
	con = [x for x in T.VIEC if x[0] not in co]
	if not con:
		return 0
	p = frappe.db.get_value(DX, t.mon, ["nguoi_de_xuat", "kenh_ban"], as_dict=True) or frappe._dict()
	phong, cua = _phong(), bo_phan_cua_tk(p.nguoi_de_xuat)
	for ma, bp, _ten, _lui, _may, _cach in con:
		v = frappe.get_doc({"doctype": DT, "khoa": "%s-%s" % (t.name, ma), "tin": t.name, "viec": ma, "bo_phan": bp, "phong": cua if cua in phong.get(bp, []) else "", "han": T.han_viec(ma, t.han, getdate()),
			"bo": "" if ma not in mon_moi_web.KHONG_BAN or D.ban_o(p.kenh_ban, ma) else mon_moi_web.KHONG_BAN[ma]})
		v.flags.vgb_mon_moi = True
		v.insert(ignore_permissions=True)
	return len(con)


def _len_web(t, phieu):
	"""Món vừa có mã: ghi dị ứng, bảo quản nếu Bếp đã khai, dựng thẻ web. Hỏng phần này không được làm mất thẻ món; lịch mỗi giờ làm lại."""
	from vagabond import chuan_bao_quan, mon_moi_web
	from vagabond.ho_so_nhan_su import bo_phan_cua_tk

	mon, diem = du_lieu(phieu), "vgb_mon_moi_len_web"
	frappe.db.savepoint(diem)
	try:
		mon_moi_web.ghi_an_toan(mon, lambda u: bool(u) and bo_phan_cua_tk(u) in _phong().get(T.BEP, []))
		# Bếp chưa khai thì theo chuẩn chung, không bắt Bếp tra từng món (anh Việt 02/01/2027).
		chuan_bao_quan.ap([s["ma"] for s in mon["sizes"] if s.get("ma")])
		mon_moi_web.lo_mot(t, mon, _viec(t.name))
	except Exception:
		frappe.db.rollback(save_point=diem)
		frappe.log_error(frappe.get_traceback(), "mon_moi: len web %s" % phieu)
	_tu_kiem(t, _viec(t.name), mon)


@frappe.whitelist(methods=["POST"])
def bao_ca_cong_ty(phieu=None):
	"""Nút trên phiếu đã có mã mà chưa có thẻ (phiếu duyệt trước bản này, hoặc thẻ đã gỡ)."""
	from vagabond import de_xuat_mon as D

	doc = D._doc_khoa(phieu)
	if not (D.la_duyet() or doc.nguoi_de_xuat == frappe.session.user):
		frappe.throw("Phiếu này của người khác.", frappe.PermissionError)
	if doc.trang_thai != D.TT_XONG:
		frappe.throw("Phiếu có mã rồi mới báo cả công ty được.")
	return {"tin": _phat(doc)}


# ------------------------------------------------------------- việc mở bán

def _phong():
	"""{mã bộ phận của việc: [phòng ban]} theo tên phòng ban trên site."""
	from vagabond.bo_phan_chung import ds_bo_phan

	ds = ds_bo_phan()
	return {bp: [d["ma"] for d in ds if d["ten"] in ten_ds] for bp, ten_ds in T.PHONG.items()}


def _viec(tin):
	ds = frappe.get_all(DT, filters={"tin": tin}, fields=["*"], limit_page_length=0)
	for v in ds:
		v.han = getdate(v.han)
	thu = [x[0] for x in T.VIEC]
	return sorted((v for v in ds if v.viec in T.THEO_MA), key=lambda v: thu.index(v.viec))


def _khoa_viec(ma):
	r = frappe.db.sql("select * from `tab%s` where name=%%s for update" % DT, (str(ma or ""),), as_dict=True)
	if not r or r[0].viec not in T.THEO_MA:
		frappe.throw("Không thấy việc này. Tải lại màn.")
	r[0].han = getdate(r[0].han)
	return r[0], B._tin_cua_toi(r[0].tin)


def da_xong_theo_app(ma_viec, mon):
	"""App nhìn dữ liệu có sẵn, việc này đã xong chưa. Việc app không nhìn được thì False."""
	ma = [s["ma"] for s in mon["sizes"]]
	if not ma:
		return False
	if ma_viec == "cong_thuc":
		return len(set(frappe.get_all("BOM", filters={"item": ["in", ma], "docstatus": 1, "is_active": 1}, pluck="item", limit_page_length=0))) == len(set(ma))
	if ma_viec == "anh":
		return frappe.db.count("Item", {"name": ["in", ma], "image": ["is", "set"]}) == len(set(ma))
	if ma_viec == "web":
		from vagabond import mon_moi_web

		return mon_moi_web.san_sang(mon)
	if ma_viec == "an_toan":
		from vagabond import mon_moi_web

		return not mon_moi_web.thieu_an_toan(mon)
	if ma_viec == "bai_dang":
		from vagabond import bai_dang as D, mon_moi_buoc

		return any(b.trang_thai in D.TT_DA_DUYET for b in mon_moi_buoc.bai_cua_mon(mon))
	return False


def _tu_kiem(t, ds, mon):
	"""Đánh dấu việc app thấy đã xong; việc app đã tự đánh dấu mà nay không còn đủ (xoá ảnh, huỷ công thức) thì mở lại. Người bấm Đã xong thì giữ.
	Việc web chỉ mở lại khi còn đang hẹn tự bật: Marketing đã tự ẩn bánh thì thôi. Một nguồn đọc hỏng thì việc đó coi như chưa xong, không mất cả thẻ."""
	from vagabond import mon_moi_web

	mon = dict(mon, bo_an_toan=any(v.viec == "an_toan" and v.bo for v in ds))
	for v in ds:
		if (v.xong_luc and not v.may) or v.bo or not T.THEO_MA[v.viec][4]:
			continue
		try:
			xong = da_xong_theo_app(v.viec, mon)
			giu = bool(v.xong_luc) and not xong and v.viec == "web" and not mon_moi_web.dang_hen(mon)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "mon_moi: tu kiem %s" % v.viec)
			continue
		if v.xong_luc:
			if not xong and not giu:
				ghi = T.mo_mot(v, getdate(t.han), getdate())
				v.update(ghi)
				frappe.db.set_value(DT, v.name, ghi)
		elif xong:
			v.xong_luc, v.may = now_datetime(), 1
			frappe.db.set_value(DT, v.name, {"xong_luc": v.xong_luc, "may": 1})
	return ds


class _Nguoi:
	"""Ai lo việc của bộ phận nào. Đọc danh mục một lần cho mọi việc trong lượt."""

	def __init__(self):
		from vagabond import cham_cong as cc
		from vagabond.ho_so_nhan_su import tai_khoan_nv

		self.cd, self.phong = cc._cd(), _phong()
		nv = frappe.get_all("Employee", filters={"status": "Active", "department": ["in", [d for ds in self.phong.values() for d in ds] or [""]]}, fields=["name", "department"], order_by="name asc", limit_page_length=0)
		tk = tai_khoan_nv([e.name for e in nv])
		self.nv = {}
		for e in nv:
			if tk.get(e.name):
				self.nv.setdefault(e.department, []).append(tk[e.name])
		self.cu = {}

	def cac_phong(self, v):
		return [v.phong] if v.phong in self.phong.get(v.bo_phan, []) else self.phong.get(v.bo_phan, [])

	def trong(self, v):
		return sorted({u for d in self.cac_phong(v) for u in self.nv.get(d, [])})

	def quan_ly(self, v):
		from vagabond.bao_cham_cong import nguoi_quan_ly

		bat = lambda u: frappe.db.get_value("User", u, "enabled")  # noqa: E731
		return sorted(u for u in {u for d in self.cac_phong(v) for u in nguoi_quan_ly(self.cd, d, None)} if bat(u))

	def lo(self, v, phu_trach=0):
		"""Người phải làm: người đã nhận hay được giao; người lần trước làm đúng việc này; quản lý bộ phận; rồi cả bộ phận.
		phu_trach=1: chỉ người phụ trách, không lan ra cả bộ phận (việc giữ Ra ca)."""
		if v.nguoi and frappe.db.get_value("User", v.nguoi, "enabled"):
			return [v.nguoi]
		trong = self.trong(v)
		if v.viec not in self.cu:
			self.cu[v.viec] = frappe.get_all(DT, filters={"viec": v.viec, "xong_boi": ["is", "set"]}, pluck="xong_boi", order_by="xong_luc desc", limit_page_length=0)
		truoc = next((u for u in self.cu[v.viec] if u in trong), None)
		return [truoc] if truoc else self.quan_ly(v) or ([] if phu_trach else trong)


def _giam_doc():
	from vagabond import giao_viec

	return giao_viec._nguoi_theo_vai(list(GIAM_DOC))


def _duoc(v, ng, u=None):
	"""(làm được, giao được): người trong bộ phận, người đang giữ, quản lý bộ phận, giám đốc."""
	from vagabond import giay_nop

	u = u or frappe.session.user
	ql = u in ng.quan_ly(v) or giay_nop.la_giam_doc()
	return ql or u == v.nguoi or u in ng.trong(v), ql


def _cho_man(t):
	from vagabond import de_xuat_mon as D, mon_moi_buoc, mon_moi_web

	mon, nay, toi = du_lieu(t.mon), getdate(), frappe.session.user
	ds, ng = _tu_kiem(t, _viec(t.name), mon), _Nguoi()
	ra = []
	for v in ds:
		_ma, _bp, ten, _lui, may, cach = T.THEO_MA[v.viec]
		lam, giao = _duoc(v, ng)
		con = not v.xong_luc and not v.bo
		# Marketing chuẩn bị xong, bánh đang chờ ngày tự bật: vẫn bỏ được (Không cần) tới lúc khách thấy.
		hen = bool(lam and v.viec == "web" and v.xong_luc and v.may and mon_moi_web.dang_hen(mon))
		chip = T.chip_viec(v, nay)
		lo = ng.lo(v) if con else []
		v.ngay_ban = t.han
		ra.append({"ma": v.name, "ten": ten, "bo_phan": T.TEN_BP[v.bo_phan], "cach": cach, "may": may, "chip": chip[0], "chip_mau": chip[1], "xong": 1 if v.xong_luc else 0, "bo": v.bo or "",
			"ai": ("Hệ thống tự kiểm" if v.may else B._ten_nguoi(v.xong_boi)) if v.xong_luc else B._ten_nguoi(lo[0]) if len(lo) == 1 else "Chưa ai nhận" if con else "",
			"cua_toi": 1 if con and toi in lo else 0, "lam": 1 if lam and (con or not v.may) else 0, "nhan": 1 if lam and con and v.nguoi != toi else 0, "giao": 1 if giao and con else 0, "hen": 1 if hen else 0,
			"buoc": mon_moi_buoc.cua_viec(v, mon, ng) if lam and (con or hen) else []})
	r = frappe.db.get_value(B.DT_XEM, {"tin": t.name, "nguoi": toi}, "sai_ngay")
	return {"mon": mon, "ngay_ban": str(t.han), "viec": ra, "xong": sum(1 for x in ra if x["xong"] or x["bo"]), "sai_nay": 1 if r and getdate(r) == nay else 0,
		"doi_ngay": 1 if t.ghim_boi == toi or D.la_duyet() else 0}


# ------------------------------------------------------------- cửa ngõ

def _the(ma):
	t = B._tin_cua_toi(ma)
	if not t.mon:
		frappe.throw("Tin này không phải thẻ món mới. Tải lại màn.")
	return t


@frappe.whitelist(methods=["POST"])
def the(ma=None):
	"""Thẻ món và việc mở bán của cả công ty. Ai thấy thẻ trên bảng thì đọc được."""
	return _cho_man(_the(ma))


@frappe.whitelist(methods=["POST"])
def can_hoc():
	"""Bài Món mới trong Pâtisserie University: các món còn trên bảng, người này đã thuộc món nào."""
	from vagabond import cham_cong as cc

	ds = [x for x in B._tin(cc.toi(), (False, False, set())) if x["mon"] and not x["cua_minh"]]
	return {"mon": [{"tin": x["tin"], "ten": x["ten"], "anh": x["anh"], "han": x["han"], "xong": x["xong"], "chip": x["chip"], "chip_mau": x["chip_mau"]} for x in sorted(ds, key=lambda x: (x["xong"], x["han"]))]}


@frappe.whitelist(methods=["POST"])
def hoi(ma=None):
	"""Ba câu hỏi nhanh, không kèm đáp án."""
	t = _the(ma)
	mon = du_lieu(t.mon)
	return {"ten": mon["ten"], "cau": _cau(t, mon)}


@frappe.whitelist(methods=["POST"])
def tra_loi(ma=None, tra_loi=None):
	"""Chấm ba câu. Đúng cả ba là thuộc món, tờ thôi lắc. Sai thì xem đáp án, hôm sau trả lời lại."""
	t = _the(ma)
	if t.ghim_boi == frappe.session.user:
		frappe.throw("Món này do bạn đề xuất, không cần trả lời.")
	r, nay = B._dong_xem(t.name, frappe.session.user), getdate()
	if B.T.con_gia_tri(t, r, nay)[1]:
		return {"dung": 1, "cau": {}, "bang": B.lay()}
	if r.sai_ngay and getdate(r.sai_ngay) == nay:
		frappe.throw("Hôm nay bạn đã trả lời rồi. Đọc lại thẻ, ngày mai trả lời lại.")
	mon = du_lieu(t.mon)
	try:
		tl = frappe.parse_json(tra_loi or "{}")
	except ValueError:
		tl = {}
	kq = T.cham(mon, tl if isinstance(tl, dict) else {}, [c["cau"] for c in _cau(t, mon)])
	dung = all(x[0] for x in kq.values())
	B._ghi_xem(t, **({"xong_luc": now_datetime()} if dung else {"sai_ngay": nay}))
	return {"dung": 1 if dung else 0, "cau": {k: {"dung": 1 if x[0] else 0, "dap": x[1]} for k, x in kq.items()}, "bang": B.lay()}


def _bo_hen_duoc(v, t):
	"""Việc web hệ thống đã đánh dấu xong mà bánh còn chờ ngày tự bật."""
	from vagabond import mon_moi_web

	return bool(v.viec == "web" and v.xong_luc and v.may and mon_moi_web.dang_hen(du_lieu(t.mon)))


@frappe.whitelist(methods=["POST"])
def lam(ma=None, viec=None, ly_do=None):
	"""Một việc mở bán: nhan (nhận về mình), xong, lai (bấm nhầm), bo (món này không cần việc đó)."""
	v, t = _khoa_viec(ma)
	if not _duoc(v, _Nguoi())[0]:
		frappe.throw("Việc này của %s. Nhờ quản lý bộ phận đó giao cho bạn." % T.TEN_BP[v.bo_phan], frappe.PermissionError)
	toi, con = frappe.session.user, not v.xong_luc and not v.bo
	if viec == "nhan" and con:
		ghi = {"nguoi": toi}
	elif viec == "xong" and con:
		if T.THEO_MA[v.viec][4]:
			frappe.throw("Việc này hệ thống tự đánh dấu. %s" % T.THEO_MA[v.viec][5])
		ghi = {"xong_luc": now_datetime(), "xong_boi": toi, "may": 0}
	elif viec == "bo" and (con or _bo_hen_duoc(v, t)):
		cau = " ".join(str(ly_do or "").split())[:140]
		if not cau:
			frappe.throw("Ghi lý do món này không cần việc đó.")
		ghi = {"bo": cau, "nguoi": toi, "xong_luc": None, "may": 0}
	elif viec == "lai" and not con and not v.may:
		ghi = {"xong_luc": None, "xong_boi": None, "bo": None}
	else:
		frappe.throw("Việc này vừa có người khác cập nhật. Tải lại màn.")
	frappe.db.set_value(DT, v.name, ghi)
	if v.viec == "web":
		_len_web(t, t.mon)
	return _cho_man(t)


@frappe.whitelist(methods=["POST"])
def nguoi_giao(ma=None):
	"""Người trong bộ phận để quản lý giao việc."""
	v, _t = _khoa_viec(ma)
	ng = _Nguoi()
	if not _duoc(v, ng)[1]:
		frappe.throw("Chỉ quản lý bộ phận hoặc giám đốc giao được việc này.", frappe.PermissionError)
	return [{"ma": u, "ten": B._ten_nguoi(u)} for u in sorted(set(ng.trong(v)) | set(ng.quan_ly(v)))]


@frappe.whitelist(methods=["POST"])
def giao(ma=None, nguoi=None):
	"""Quản lý giao một việc cho đúng một người trong bộ phận, người đó nhận tin trên điện thoại."""
	if nguoi not in [x["ma"] for x in nguoi_giao(ma)]:
		frappe.throw("Chọn nhân viên trong bộ phận.")
	v, t = _khoa_viec(ma)
	if v.xong_luc or v.bo:
		frappe.throw("Việc này đã xong. Tải lại màn.")
	frappe.db.set_value(DT, v.name, "nguoi", nguoi)
	if nguoi != frappe.session.user:
		_gui({nguoi: (t.tieu_de, "Bạn được giao: %s. Hạn %02d/%02d" % (T.THEO_MA[v.viec][2], v.han.day, v.han.month))}, t.name)
	return _cho_man(t)


@frappe.whitelist(methods=["POST"])
def doi_ngay(ma=None, ngay=None):
	"""Dời ngày mở bán: hạn mọi việc chưa xong tính lại theo ngày mới."""
	from vagabond import cham_cong as cc, de_xuat_mon as D

	frappe.db.sql("select name from `tab%s` where name=%%s for update" % B.DT, (str(ma or ""),))
	t, nay, moi = _the(ma), getdate(), cc.ngay(ngay)
	if t.ghim_boi != frappe.session.user and not D.la_duyet():
		frappe.throw("Chỉ người đề xuất, Kế toán hoặc giám đốc dời được ngày mở bán.", frappe.PermissionError)
	if not moi or moi < nay or (moi - nay).days > B.TOI_DA_NGAY:
		frappe.throw("Chọn ngày mở bán từ hôm nay, trong vòng %d ngày." % B.TOI_DA_NGAY)
	frappe.db.set_value(B.DT, t.name, {"han": moi, "den_ngay": moi + datetime.timedelta(days=T.SAU_MO_BAN)})
	frappe.db.set_value(DX, t.mon, "ngay_ban", moi)
	for v in _viec(t.name):
		if not v.xong_luc and not v.bo:
			frappe.db.set_value(DT, v.name, "han", T.han_viec(v.viec, moi, nay))
	_len_web(_the(ma), t.mon)
	return _cho_man(_the(ma))


# ------------------------------------------------------------- Việc cần làm và nhắc mỗi sáng

def _the_con(chi=None):
	"""Các thẻ món còn trên bảng."""
	loc = {"mon": ["is", "set"], "go_luc": ["is", "not set"], "den_ngay": [">=", getdate()]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	return [B._chuan(t) for t in frappe.get_all(B.DT, filters=loc, fields=B.O, order_by="creation asc", limit_page_length=0)]


def viec_cua(u):
	"""Việc mở bán đang chờ đúng người này: [(thẻ, việc, tên việc)]."""
	the_ = _the_con()
	if not the_:
		return []
	ng = _Nguoi()
	return [(t, v, T.THEO_MA[v.viec][2]) for t in the_ for v in _viec(t.name) if not v.xong_luc and not v.bo and u in ng.lo(v)]


def nhac_sang(chi=None):
	"""Lịch 9 giờ sáng. App tự kiểm việc nào đã xong, còn lại nhắc: người phụ trách, trễ một ngày thêm quản lý, trễ ba ngày thêm giám đốc.
	Mỗi việc mỗi ngày nhắc một lần. chi: danh sách thẻ của ca bench."""
	if frappe.flags.get("vagabond_kiem_that") and chi is None:
		return {}
	nay, ng, gd, dong = getdate(), None, None, []
	for t in _the_con(chi):
		diem = "vgb_mon_moi_nhac"
		frappe.db.savepoint(diem)
		try:
			ng = ng or _Nguoi()
			cua_the, ten = [], frappe.db.get_value(DX, t.mon, "ten_mon")
			for v in _tu_kiem(t, _viec(t.name), du_lieu(t.mon)):
				bac = T.bac_nhac(v.han, nay)
				if v.xong_luc or v.bo or not bac:
					continue
				# Khoá rồi đọc lại: hai lượt chạy trùng giờ, hay người vừa bấm Đã xong, thì không nhắc.
				r = frappe.db.sql("select nhac_ngay, xong_luc, bo from `tab%s` where name=%%s for update" % DT, (v.name,), as_dict=True)[0]
				if r.xong_luc or r.bo or (r.nhac_ngay and getdate(r.nhac_ngay) == nay):
					continue
				viec, tre, lo = T.THEO_MA[v.viec][2], (nay - v.han).days, ng.lo(v)
				cua_the += [(u, ten, viec, tre, "") for u in lo]
				tren = set(ng.quan_ly(v)) if bac >= 2 else set()
				if bac >= 3 or not lo:
					gd = _giam_doc() if gd is None else gd
					tren |= set(gd)
				cua_the += [(u, ten, viec, tre, T.TEN_BP[v.bo_phan]) for u in sorted(tren - set(lo))]
				frappe.db.set_value(DT, v.name, "nhac_ngay", nay, update_modified=False)
			dong += cua_the
		except Exception:
			if chi is not None:
				raise
			frappe.db.rollback(save_point=diem)
			frappe.log_error(frappe.get_traceback(), "mon_moi: nhac %s" % t.name)
	tin = T.gop_nhac(dong)
	_gui(tin, None)
	return tin


def _gui(tin, the_):
	"""Gửi lên điện thoại, chạy nền. tin: {tài khoản: (tiêu đề, thân)}. Ca bench thì không gửi ra ngoài."""
	if tin and not frappe.flags.get("vagabond_kiem_that"):
		frappe.enqueue("vagabond.mon_moi.gui_nen", queue="short", timeout=300, enqueue_after_commit=True, tin=tin, duong=B.DUONG % the_ if the_ else "/bep/viec-can-lam", nhan="monmoi:%s" % (the_ or getdate()))


def gui_nen(tin, duong, nhan):
	from vagabond import thong_bao

	for u, (tua, than) in tin.items():
		thong_bao.gui(u, tua, than, duong, nhan)
