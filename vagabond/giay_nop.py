# -*- coding: utf-8 -*-
"""Giấy bếp phải nộp, đã nộp, xung phong, nhắc, và chốt tuần thưởng (anh Việt 30/12/2026). Phép tính ở giay_nop_thuan.py.

- Bếp in tờ nào từ màn In giấy cho bếp thì tờ đó vào sổ `Vagabond To Nop`. In lại cùng món cùng ngày không thêm tờ.
- Máy đọc ảnh nhóm Zalo xong (giay_bep_zalo.py) thì lượt chạy 10 phút ở đây so với tờ còn thiếu rồi đánh dấu đã nộp.
- Thưởng: hệ thống KHÔNG tự chi. Giám đốc bấm Soạn phiếu thưởng, ra phiếu Thưởng nhân viên nháp đứng tên mình, xem rồi mới gửi.
  Tổng các tuần không vượt mức trần giám đốc đã duyệt."""

import datetime
import json

import frappe
from frappe.utils import cint, flt, get_datetime, getdate, now_datetime

from vagabond import cham_cong as cc, giay_nop_thuan as T

DT, DT_TH, DT_GIAY = "Vagabond To Nop", "Vagabond Thuong Giay", "Vagabond Giay Bep"
KHOA_TH = "vgb_thuong_giay"
O_TO = ["name", "ngay", "ngay_nhan", "bep", "loai", "ten", "mon", "nop_luc", "nop_boi", "nhan_boi", "nhan_ten", "bo_luc", "creation"]


def _ten_bep(bp):
	from vagabond.onboard import _ten_bp

	ten = _ten_bp(bp) if bp else ""
	return ten if ten.startswith("Bếp") else ""


def bep_cua_toi():
	"""Các bếp người này thấy: bếp của mình; giám đốc, Kế toán thấy mọi bếp đang có tờ hay có người."""
	hs = cc.toi()
	b = _ten_bep(hs.bo_phan) if hs else ""
	if b:
		return [b]
	return cac_bep() if la_giam_doc() else []


def cac_bep():
	return sorted({b for b in (_ten_bep(d) for d in frappe.get_all("Employee", filters={"status": "Active"}, pluck="department", limit_page_length=0)) if b})


def la_giam_doc():
	from vagabond.ho_so_nhan_su import VAI_GIAM_DOC

	return bool(set(frappe.get_roles()) & VAI_GIAM_DOC)


# ---------------------------------------------------------------- ghi tờ đã in

def ghi_in(cac, ngay_nhan=None):
	"""Ghi các tờ vừa in: [{loai, ten, bep, mon: [{ma, ten}]}]. Gọi sau khi đã dựng xong giấy. Lỗi ở đây không được làm hỏng lượt in."""
	if not cac:
		return
	try:
		frappe.db.savepoint("vgb_giay_nop")
		nhan = getdate(ngay_nhan) if ngay_nhan else None
		ngay = T.ngay_lam(nhan, now_datetime())
		hs, moi = cc.toi(), cac_bep()
		cua = _ten_bep(hs.bo_phan) if hs else ""
		thieu = [m["ma"] for x in cac if not x.get("bep") for m in x["mon"]]
		cua_mon = _bep_cua_mon(thieu) if thieu else {}
		dang = cac_to(ngay, ngay)
		for x in cac:
			bep = T.ghep_bep(x.get("bep") or next((cua_mon.get(m["ma"]) for m in x["mon"]), ""), moi) or cua
			if bep and x["loai"] == T.SO_LENH:
				cu = T.so_lenh_cu(x, nhan, [t for t in dang if t.bep == bep and t.loai == T.SO_LENH])
				if cu:
					_in_lai_trang(cu.name, x, nhan)
				else:
					_them(ngay, nhan, bep, x)
				continue
			if not bep or T.da_co(x["mon"], [t for t in dang if t.bep == bep and t.loai == x["loai"] and not t.bo_luc]):
				continue
			_them(ngay, nhan, bep, x)
			dang.append(frappe._dict(bep=bep, loai=x["loai"], mon=x["mon"], bo_luc=None))
		frappe.db.commit()
	except Exception:
		try:
			frappe.db.rollback(save_point="vgb_giay_nop")
		except Exception:
			frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "giay_nop: chưa ghi được tờ vừa in")


def _in_lai_trang(ten, x, nhan):
	"""In lại một trang Sổ lệnh, kể cả trang đã nộp: ghi thêm món mới, không bỏ món của bản in trước."""
	cu = json.loads(frappe.db.get_value(DT, ten, "mon", for_update=True) or "[]")
	cap = {"bo_luc": None, "bo_boi": None, "bo_ly_do": None}  # tờ đã bỏ mà in lại là có làm
	if len(x["mon"]) > 1:
		cap.update(ten=x["ten"][:140], mon=json.dumps(T.gop_mon(cu, x["mon"]), ensure_ascii=False), ngay_nhan=nhan)
	frappe.db.set_value(DT, ten, cap)


def _them(ngay, nhan, bep, x):
	# Sổ lệnh: khoá theo trang và ngày nhận, món trên trang có thể đổi khi in lại.
	khoa = T.khoa_to(ngay, bep, x["loai"], [x["mon"][0]["ma"], str(nhan or "")] if x["loai"] == T.SO_LENH else [m["ma"] for m in x["mon"]])
	cu = frappe.db.get_value(DT, {"khoa": khoa}, ["name", "bo_luc"], as_dict=True)
	if cu:
		if x["loai"] == T.SO_LENH:
			_in_lai_trang(cu.name, x, nhan)
		elif cu.bo_luc:  # tờ đã bỏ mà in lại là có làm
			frappe.db.set_value(DT, cu.name, {"bo_luc": None, "bo_boi": None, "bo_ly_do": None})
		return
	try:
		d = frappe.get_doc({"doctype": DT, "ngay": ngay, "ngay_nhan": nhan, "bep": bep, "loai": x["loai"], "ten": x["ten"][:140],
			"mon": json.dumps(x["mon"], ensure_ascii=False), "khoa": khoa})
		d.flags.vgb_to_nop = True
		d.insert(ignore_permissions=True)
	except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
		pass  # hai máy in cùng lúc: máy kia đã ghi


def _bep_cua_mon(cac_ma):
	"""{mã: bếp} theo ô Bếp phụ trách trên món, chưa khai thì theo nhóm hàng."""
	from vagabond.kho_san_xuat import _cay_nhom_hang, chu_bep_theo_nhom

	o = ["custom_bep_phu_trach"] if frappe.get_meta("Item").has_field("custom_bep_phu_trach") else []
	bep, cha = _cay_nhom_hang()
	return {i.name: (i.get("custom_bep_phu_trach") or "").strip() or chu_bep_theo_nhom(i.item_group, bep, cha)
		for i in frappe.get_all("Item", filters={"name": ["in", list(cac_ma)]}, fields=["name", "item_group"] + o, limit_page_length=0)}


def ghi_can_me(cac_phieu, ngay_nhan=None):
	"""Phiếu cân mẻ rời: mỗi bán thành phẩm một tờ. Phiếu thành phẩm không tính vì máy đọc ảnh chỉ nhận phiếu bán thành phẩm."""
	ghi_in([{"loai": T.CAN_ME, "ten": x["ten"], "mon": [{"ma": x["ma"], "ten": x["ten"]}]} for x in cac_phieu if not x.get("tp")], ngay_nhan)


def ghi_bo(cac, ngay_nhan):
	"""Giấy in theo bộ bánh: một tờ giấy là một tờ phải nộp, trên đó có nhiều bán thành phẩm."""
	ghi_in([dict(x, loai=T.CAN_ME) for x in cac], ngay_nhan)


def ghi_so_lenh(cac_trang=None, ngay_nhan=None):
	"""Sổ lệnh sản xuất. cac_trang: [(bếp, [món])] đúng như chia_so_lenh đã in, mỗi trang giấy một tờ phải nộp. Không có là tờ trống của bếp mình."""
	gom = {}
	for b, ds in cac_trang or [("", [])]:
		gom.setdefault(T.goc_bep(b), (b, []))[1].append(ds)  # "Pastry" và "Bếp Pastry" là một bếp, đánh số trang chung
	ghi_in([dict(x, bep=b) for b, ds in gom.values() for x in T.trang_so_lenh(ds, getdate(ngay_nhan) if ngay_nhan else None)], ngay_nhan)


# ---------------------------------------------------------------- đọc

def cac_to(tu, den, bep=None):
	loc = {"ngay": ["between", [tu, den]]}
	if bep:
		loc["bep"] = ["in", bep]
	ds = frappe.get_all(DT, filters=loc, fields=O_TO, order_by="loai desc, creation asc", limit_page_length=0)
	for t in ds:
		t.ngay = getdate(t.ngay)
		t.ngay_nhan = getdate(t.ngay_nhan) if t.ngay_nhan else None
		t.mon = json.loads(t.mon or "[]")
		t.nop_luc = get_datetime(t.nop_luc) if t.nop_luc else None
	return ds


def cai_dat():
	r = dict(frappe.db.sql("select field, value from `tabSingles` where doctype=%s", DT_TH))
	return {"bat": cint(r.get("bat")), "tu_tuan": getdate(r["tu_tuan"]) if r.get("tu_tuan") else None, "so_tuan": cint(r.get("so_tuan") or 2),
		"muc": int(flt(r.get("muc") or 50000)), "tran": int(flt(r.get("tran") or 2200000)), "so_ngay_dat": cint(r.get("so_ngay_dat") or 5),
		"da_soan": _json(r.get("da_soan")), "nhat_ky_nhac": _json(r.get("nhat_ky_nhac"))}


def _json(v):
	try:
		d = json.loads(v or "{}")
	except ValueError:
		return {}
	return d if isinstance(d, dict) else {}


def dang_doc_anh():
	"""Đã bật đọc ảnh nhóm Zalo bếp chưa. Chưa thì tờ nào cũng hiện thiếu, nên không nhắc ai."""
	from vagabond import zalo_gd as Z

	return 1 if cint(frappe.db.get_single_value(Z.DT, "bat")) and frappe.db.get_single_value(Z.DT, "giay_nhom") else 0


def cho_bang():
	"""Tờ giấy bếp trên Bảng thông báo của người đang xem."""
	bep = bep_cua_toi()
	if not bep:
		return []
	bay = now_datetime()
	nay, dau, qua = bay.date(), T.dau_tuan(bay.date()), bay.date() - datetime.timedelta(days=1)
	ds, cd = cac_to(min(dau, qua), nay, bep), cai_dat()
	toi, doc, ra = frappe.session.user, dang_doc_anh(), []
	for b in bep:
		cua = [t for t in ds if t.bep == b]
		# Giấy hôm qua còn nộp được tới trưa nay thì vẫn nằm trên bảng.
		tre = T.dem_ngay(cua, qua, bay)["thieu"] if bay <= T.han_nop(qua) else []
		n, tu = T.dem_ngay(cua, nay, bay), T.tuan(cua, dau, bay, cd["so_ngay_dat"])
		ra.append({"bep": b, "xong": n["xong"], "tong": n["tong"], "ngay": str(nay), "tuan": tu["ngay"], "cau": T.cau_tuan(tu["so"], cd["so_ngay_dat"] if cd["bat"] else 0), "doc": doc, "sua": _sua_duoc(b),
			"thieu": [{"ma": t.name, "ten": t.ten + (" (hôm qua)" if t.ngay == qua else ""), "nhan": t.nhan_ten or "", "cua_toi": 1 if t.nhan_boi == toi else 0} for t in tre + n["thieu"]]})
	return ra


def _sua_duoc(bep):
	"""Đánh dấu nộp tay, bỏ tờ: người phụ trách đúng bếp đó, giám đốc."""
	if la_giam_doc():
		return 1
	tat, bp, _diem = cc.quan_ly_cua()
	return 1 if tat or any(_ten_bep(x) == bep for x in bp) else 0


# ---------------------------------------------------------------- thao tác trên tờ

@frappe.whitelist(methods=["POST"])
def danh_dau(ma=None, viec=None, ly_do=None):
	"""viec: nhan (xung phong), thoi (thôi nhận), nop (quản lý xác nhận đã nộp), bo (hôm nay không làm món này)."""
	r = frappe.db.sql("select name, bep, ngay, nop_luc, nhan_boi, nhan_ten, bo_luc from `tab%s` where name=%%s for update" % DT, (str(ma or ""),), as_dict=True)
	if not r or r[0].bep not in bep_cua_toi():
		frappe.throw("Không thấy tờ này. Tải lại màn.", frappe.PermissionError)
	t, toi = r[0], frappe.session.user
	if t.nop_luc or t.bo_luc:
		frappe.throw("Tờ này đã xong rồi. Tải lại màn.")
	if viec == "nhan":
		if t.nhan_boi and t.nhan_boi != toi:
			frappe.throw("%s vừa nhận tờ này. Chọn tờ khác nhé." % (t.nhan_ten or "Người khác"))
		ten = frappe.db.get_value("User", toi, "full_name") or toi
		cap = {"nhan_boi": toi, "nhan_ten": ten, "nhan_luc": now_datetime()}
	elif viec == "thoi":
		if t.nhan_boi != toi:
			frappe.throw("Tờ này không phải bạn đang nhận.")
		cap = {"nhan_boi": None, "nhan_ten": None, "nhan_luc": None}
	elif viec in ("nop", "bo"):
		if not _sua_duoc(t.bep):
			frappe.throw("Chỉ quản lý bếp xác nhận được.", frappe.PermissionError)
		if viec == "nop":
			cap = {"nop_luc": now_datetime(), "nop_boi": toi}
		else:
			ly_do = " ".join(str(ly_do or "").split())[:200]
			if not ly_do:
				frappe.throw("Ghi lý do bỏ tờ này.")
			cap = {"bo_luc": now_datetime(), "bo_boi": toi, "bo_ly_do": ly_do}
	else:
		frappe.throw("Thao tác chưa đúng. Tải lại màn.")
	frappe.db.set_value(DT, t.name, cap)
	return {"giay": cho_bang()}


# ---------------------------------------------------------------- lượt chạy 10 phút

def quet():
	if frappe.flags.get("vagabond_kiem_that"):
		return
	khoa = ("vgb_giay_nop:%s" % frappe.local.site)[:64]
	if not cint((frappe.db.sql("select get_lock(%s, 0)", (khoa,)) or [[0]])[0][0]):
		return
	try:
		for viec in (khop_gan_day, nhac):
			try:
				viec()
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				frappe.log_error(frappe.get_traceback(), "giay_nop: %s" % viec.__name__)
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def khop_gan_day(chi_giay=None):
	"""So ảnh giấy ba ngày gần đây với tờ còn thiếu. chi_giay: ca bench chỉ đọc các lượt ảnh của ca."""
	nay = getdate()
	tu = nay - datetime.timedelta(days=3)
	to = cac_to(tu, nay + datetime.timedelta(days=1))
	if not any(not t.nop_luc and not t.bo_luc for t in to):
		return 0
	loc = {"luc": [">=", tu], "trang_thai": "Đã đọc"}
	if chi_giay is not None:
		loc["name"] = ["in", chi_giay]
	n = 0
	for g in frappe.get_all(DT_GIAY, filters=loc, fields=["name", "luc", "kq"], order_by="luc asc", limit_page_length=0):
		try:
			giay = json.loads(g.kq or "[]")
		except ValueError:
			continue
		luc = get_datetime(g.luc)
		for ten in T.khop(giay, luc, to):
			frappe.db.sql("update `tab%s` set nop_luc=%%s, giay=%%s where name=%%s and nop_luc is null and bo_luc is null" % DT, (g.luc, g.name, ten))
			next(t for t in to if t.name == ten).nop_luc = luc
			n += 1
	return n


def _dang_ca(bay):
	"""Nhân viên bếp đang trong ca: [{u, bep, bd, kt}]."""
	ds = cc.dong_lich({"ngay": ["between", [bay.date() - datetime.timedelta(days=1), bay.date()]], "trang_thai": cc.DA_GUI, "vao_luc": ["is", "set"], "ra_luc": ["is", "not set"]})
	tk = {e.name: e for e in frappe.get_all("Employee", filters={"name": ["in", [r.nhan_vien for r in ds] or [""]], "status": "Active"},
		fields=["name", "user_id", "department"], limit_page_length=0)}
	ra = []
	for r in ds:
		e = tk.get(r.nhan_vien)
		b = _ten_bep(e.department) if e and e.user_id else ""
		if b and r.gio_vao and r.gio_ra:
			bd, kt = cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)
			ra.append({"u": e.user_id, "bep": b, "bd": bd, "kt": kt})
	return ra


def nhac():
	from vagabond import thong_bao

	if not dang_doc_anh():
		return 0
	bay = now_datetime()
	thieu = {}
	for t in cac_to(bay.date(), bay.date()):
		if not t.nop_luc and not t.bo_luc:
			thieu.setdefault(t.bep, []).append(t.ten)
	if not thieu:
		return 0
	hom_qua = str(bay.date() - datetime.timedelta(days=1))
	nk = {k: v for k, v in cai_dat()["nhat_ky_nhac"].items() if str(v) >= hom_qua}
	ca = [c for c in _dang_ca(bay) if thieu.get(c["bep"])]
	bep = {c["u"]: c["bep"] for c in ca}
	gui = T.moc_nhac(ca, bay, nk)
	if not gui:
		return 0
	nk.update({k: str(bay.date()) for k, _u in gui})
	# Ghi sổ TRƯỚC khi gửi: hỏng giữa chừng thì sót một lời nhắc, không nhắc lặp.
	frappe.db.set_single_value(DT_TH, "nhat_ky_nhac", json.dumps(nk), update_modified=False)
	frappe.db.commit()
	for _k, u in gui:
		ten = thieu[bep[u]]
		thong_bao.gui(u, *T.cau_nhac(len(ten), ten), "/bep/phan-he-nhan-su", "giaybep")
	return len(gui)


# ---------------------------------------------------------------- thưởng

def xem_thuong():
	"""Đúng tập vai giám đốc của Thanh toán nội bộ: thấy phần này thì phải soạn và duyệt được phiếu thưởng."""
	from vagabond.de_nghi_chi import VAI_GIAM_DOC

	return bool(set(frappe.get_roles()) & VAI_GIAM_DOC)


def _kiem_gd():
	if not xem_thuong():
		frappe.throw("Phần thưởng chỉ giám đốc xem và soạn.", frappe.PermissionError)


def nguoi_bep(bep):
	"""Nhân viên đang làm của các bếp, trừ người giữ chức danh Giám đốc: [{nv, ten, bep}]."""
	ra = []
	for e in frappe.get_all("Employee", filters={"status": "Active"}, fields=["name", "employee_name", "department", "designation"], order_by="employee_name asc", limit_page_length=0):
		b = _ten_bep(e.department)
		if b in bep and (e.designation or "").strip().lower() != "giám đốc":
			ra.append({"nv": e.name, "ten": e.employee_name or e.name, "bep": b})
	return ra


def _duoc_thuong(thu_hai, bep):
	"""Người bếp đạt và có đi làm trong tuần."""
	ds = nguoi_bep(bep)
	co = {r.nhan_vien for r in frappe.get_all(cc.DT_LICH, filters={"ngay": ["between", [thu_hai, thu_hai + datetime.timedelta(days=6)]],
		"nhan_vien": ["in", [x["nv"] for x in ds] or [""]]}, fields=["nhan_vien", "vao_luc", "sua_vao"], limit_page_length=0) if r.vao_luc or r.sua_vao}
	return [x for x in ds if x["nv"] in co]


def _phieu_con(da_soan):
	"""{tuần: {phieu, tien}} chỉ các phiếu thưởng còn hiệu lực. Phiếu bị huỷ hay xoá thì tuần đó soạn lại được."""
	from vagabond import de_nghi_chi as dc

	ma = [v for v in da_soan.values() if v]
	if not ma:
		return {}
	ds = {r.name: flt(r.tien) for r in frappe.db.sql("""select p.name, sum(k.so_tien) as tien from `tabVagabond De Nghi Chi` p
		join `tabVagabond De Nghi Chi Dong` k on k.parent=p.name and k.parenttype='Vagabond De Nghi Chi'
		where p.name in %s and p.trang_thai != %s group by p.name""", (tuple(ma), dc.TT_HUY), as_dict=True)}
	return {t: {"phieu": p, "tien": ds[p]} for t, p in da_soan.items() if p in ds}


@frappe.whitelist()
def thuong():
	"""Giám đốc xem chương trình: dự trù tối đa, từng tuần đạt hay không, đã soạn phiếu nào."""
	_kiem_gd()
	cd, bay, bep = cai_dat(), now_datetime(), cac_bep()
	n, da = len(nguoi_bep(bep)), _phieu_con(cai_dat()["da_soan"])
	tuan = []
	for t in T.cac_tuan(cd["tu_tuan"], cd["so_tuan"]) if cd["bat"] else []:
		cua = cac_to(t, t + datetime.timedelta(days=5), bep)
		kq = {b: T.tuan([x for x in cua if x.bep == b], t, bay, cd["so_ngay_dat"]) for b in bep}
		ng = _duoc_thuong(t, [b for b in bep if kq[b]["dat"]])
		p = da.get(str(t)) or {}
		tuan.append({"tuan": str(t), "chot": 1 if T.tuan_chot_duoc(t, bay) else 0, "bep": [{"bep": b, "so": kq[b]["so"], "dat": kq[b]["dat"]} for b in bep],
			"tay": sum(1 for x in cua if x.nop_boi), "bo": sum(1 for x in cua if x.bo_luc), "so_nguoi": len(ng), "tien": len(ng) * cd["muc"], "phieu": p.get("phieu") or "", "da_chi": p.get("tien") or 0})
	return {"bat": cd["bat"], "tu_tuan": str(cd["tu_tuan"] or ""), "tuan_sau": str(T.dau_tuan(bay.date()) + datetime.timedelta(days=7)), "so_tuan": cd["so_tuan"], "muc": cd["muc"], "tran": cd["tran"], "so_ngay_dat": cd["so_ngay_dat"],
		"so_nguoi": n, "du_tru": T.du_tru(n, cd["muc"], cd["so_tuan"]), "da_chi": sum(x["tien"] for x in da.values()), "tuan": tuan}


@frappe.whitelist(methods=["POST"])
def luu_thuong(bat=0, tu_tuan=None, so_tuan=2, muc=0, tran=0, so_ngay_dat=5):
	_kiem_gd()
	d = {"tu_tuan": cc.ngay(tu_tuan), "so_tuan": cint(so_tuan), "muc": int(flt(muc)), "tran": int(flt(tran)), "so_ngay_dat": cint(so_ngay_dat)}
	if cint(bat):
		loi = T.loi_cai_dat(d, len(nguoi_bep(cac_bep())))
		if loi:
			frappe.throw(loi)
		for o, v in d.items():
			frappe.db.set_single_value(DT_TH, o, v)
	frappe.db.set_single_value(DT_TH, "bat", 1 if cint(bat) else 0)
	return thuong()


@frappe.whitelist(methods=["POST"])
def soan_phieu(tuan=None):
	"""Giám đốc bấm: soạn phiếu Thưởng nhân viên NHÁP cho một tuần. Không gửi, không duyệt, không vào lương cho tới khi giám đốc gửi phiếu."""
	_kiem_gd()
	from vagabond import de_nghi_chi as dc

	khoa = ("%s:%s" % (KHOA_TH, frappe.local.site))[:64]
	if not cint((frappe.db.sql("select get_lock(%s, 10)", (khoa,)) or [[0]])[0][0]):
		frappe.throw("Đang có người soạn phiếu thưởng. Thử lại sau vài giây.")
	try:
		frappe.db.commit()  # mở lượt đọc mới SAU khi giữ khoá, để thấy phiếu người trước vừa soạn
		t, bay, cd, bep = cc.ngay(tuan), now_datetime(), cai_dat(), cac_bep()
		con = _phieu_con(cd["da_soan"])
		if str(t) in con:
			return {"phieu": con[str(t)]["phieu"], "cu": 1}
		dat = []
		if t:
			cua = cac_to(t, t + datetime.timedelta(days=5), bep)
			dat = [b for b in bep if T.tuan([x for x in cua if x.bep == b], t, bay, cd["so_ngay_dat"])["dat"]]
		ng = _duoc_thuong(t, dat) if dat else []
		loi = T.loi_soan(t, cd, bay, len(ng), sum(x["tien"] for x in con.values()))
		if loi:
			frappe.throw(loi)
		cuoi = t + datetime.timedelta(days=5)
		# Phiếu và dấu tuần vào CÙNG một lượt ghi: hỏng giữa chừng thì không còn phiếu nào nằm lại ngoài mức trần.
		ma = dc.lap_phieu({"loai_nghiep_vu": dc.NV_THUONG, "ngay_su_kien": str(cuoi), "dien_giai": "Bếp nộp đủ giấy tuần %s tới %s" % (t.strftime("%d/%m"), cuoi.strftime("%d/%m")),
			"cac_khoan": [{"nhan_vien": x["nv"], "noi_dung": x["ten"], "so_tien": cd["muc"]} for x in ng]}).name
		frappe.db.set_single_value(DT_TH, "da_soan", json.dumps(dict(cd["da_soan"], **{str(t): ma})), update_modified=False)
		frappe.db.commit()
		return {"phieu": ma, "cu": 0}
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
