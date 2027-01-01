# -*- coding: utf-8 -*-
"""Món bếp phải ghi giấy, đã ghi, xung phong, nhắc, và chốt tuần thưởng (anh Việt 30 và 31/12/2026). Phép tính ở giay_nop_thuan.py.

- Mỗi 10 phút, `lap_mon` đọc phiếu Yêu cầu sản xuất rồi ghi các món từng bếp phải ghi giấy hôm nay vào sổ `Vagabond To Nop`, mỗi món một dòng.
  Không chờ kế toán in giấy. Dòng loại khác `mon` là của cách đếm cũ theo tờ đã in, không đọc nữa.
- Máy đọc ảnh nhóm Zalo xong (giay_bep_zalo.py) thì cùng lượt chạy đó so với món còn thiếu rồi đánh dấu đã ghi.
- Thưởng: hệ thống KHÔNG tự chi. Giám đốc bấm Soạn phiếu thưởng, ra phiếu Thưởng nhân viên nháp đứng tên mình, xem rồi mới gửi.
  Tổng các tuần không vượt mức trần giám đốc đã duyệt."""

import datetime
import json

import frappe
from frappe.utils import cint, flt, get_datetime, getdate, now_datetime

from vagabond import cham_cong as cc, giay_nop_thuan as T

DT, DT_TH, DT_GIAY = "Vagabond To Nop", "Vagabond Thuong Giay", "Vagabond Giay Bep"
KHOA_TH = "vgb_thuong_giay"
TRUONG_MOI = {"Material Request": [{"fieldname": "vgb_luc_gui", "label": "Lúc gửi phiếu", "fieldtype": "Datetime", "insert_after": "vgb_don_dat", "read_only": 1, "no_copy": 1, "hidden": 1}]}
O_TO = ["name", "ngay", "bep", "loai", "ten", "mon", "nop_luc", "nop_boi", "nhan_boi", "nhan_ten", "bo_luc", "them"]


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


# ---------------------------------------------------------------- món phải ghi hôm nay

def ghi_luc_gui(doc, method=None):
	"""Material Request before_submit: phiếu lưu nháp chiều, gửi tối là việc của ngày mai, nên tính theo lúc gửi chứ không theo lúc tạo."""
	if doc.material_request_type == "Manufacture":
		doc.vgb_luc_gui = now_datetime()


def _mon_phieu(ngay):
	"""{mã: lượng} trên các phiếu Yêu cầu sản xuất bếp làm trong `ngay` (T.ngay_lam)."""
	truoc = datetime.datetime.combine(ngay - datetime.timedelta(days=1), datetime.time(T.GIO_SANG_NGAY))
	ra = {}
	for r in frappe.db.sql("""select mi.item_code as ma, mi.stock_qty as sl, mi.schedule_date as nhan, coalesce(mr.vgb_luc_gui, mr.creation) as lap
		from `tabMaterial Request Item` mi join `tabMaterial Request` mr on mr.name = mi.parent
		where mr.material_request_type = 'Manufacture' and mr.docstatus = 1 and mr.status != 'Stopped'
			and (mi.schedule_date = %s or coalesce(mr.vgb_luc_gui, mr.creation) >= %s)""", (ngay + datetime.timedelta(days=1), truoc), as_dict=True):
		if r.nhan and T.ngay_lam(getdate(r.nhan), get_datetime(r.lap)) == ngay:
			ra[r.ma] = ra.get(r.ma, 0) + flt(r.sl)
	return ra


def lap_mon():
	"""Soạn món phải ghi, bánh chỉ đếm số, món không cần ghi của từng bếp hôm nay. Phiếu tới thêm trong ngày thì soạn lại, từ 17 giờ thì thôi."""
	from vagabond import can_ba_lan, giay_bep

	bay, moi = now_datetime(), cac_bep()
	nay = bay.date()
	cu = _json(frappe.db.get_single_value(DT_TH, "ds_ngay"))
	if cu.get("ngay") == str(nay) and bay.hour >= T.GIO_SANG_NGAY:
		return
	k = giay_bep.bung_mon(_mon_phieu(nay))
	chua = {x["ma"] for x in k["khong_mon"]}
	ghi = [{"ma": x["ma"], "ten": T.ten_gon(x["ten"].split(" (bán thành phẩm, chưa")[0]) + " (chưa có công thức)", "moi": 1, "me": 0} for x in k["khong_mon"]]
	ghi += [{"ma": b["ma"], "ten": T.ten_gon(b["ten"]), "moi": 0, "me": flt(b["can"]) / flt(b["me"]) if flt(b["me"]) else 0} for b in k["chac"]]
	nho = [{"ma": b["ma"], "ten": T.ten_gon(b["ten"])} for b in k["nho"]]
	# Món đã cân đủ 3 lần thì thôi đòi giấy, chuyển sang phần không cần ghi.
	du = can_ba_lan.da_du([x["ma"] for x in ghi])
	nho, ghi = nho + [{"ma": x["ma"], "ten": x["ten"]} for x in ghi if x["ma"] in du], [x for x in ghi if x["ma"] not in du]
	banh = [{"ma": x["ma"], "ten": x["ten"]} for x in giay_bep._mon_so_lenh(k["mon"]) if x["ma"] not in chua]
	cua = {m: T.ghep_bep(b, moi) for m, b in _bep_cua_mon({x["ma"] for x in ghi + nho + banh}).items()}
	to = cac_to(min(T.dau_tuan(nay), nay - datetime.timedelta(days=1)), nay, moi) if moi else []
	lan, bang = _lan_ghi(nay), {}
	for b in moi:
		thuoc = lambda ds: [x for x in ds if cua.get(x["ma"]) == b]  # noqa: B023, E731
		can = thuoc(ghi)
		cac = _bo_phieu_huy([t for t in to if t.bep == b], nay, {x["ma"] for x in can})
		giao = T.giao_mon(can, cac, nay, lan)
		for x in giao:
			_them(nay, b, x["ma"], x["ten"])
		co = {T.ma_cua(t) for t in cac if t.ngay == nay} | {x["ma"] for x in giao}
		bang[b] = {"banh": sorted(x["ten"] for x in thuoc(banh)), "khong": sorted(x["ten"] for x in can + thuoc(nho) if x["ma"] not in co)}
	ds = {"ngay": str(nay), "bep": bang}
	if ds != cu:
		frappe.db.set_single_value(DT_TH, "ds_ngay", json.dumps(ds, ensure_ascii=False), update_modified=False)


def _bo_phieu_huy(cac, nay, can):
	"""Phiếu vừa huỷ hay đổi: xoá dòng hôm nay không còn cần mà chưa ai đụng tới. Trả các dòng còn lại."""
	thua = [t for t in cac if t.ngay == nay and T.ma_cua(t) not in can and not t.nop_luc and not t.bo_luc and not t.nhan_boi]
	if thua:
		frappe.db.sql("delete from `tab%s` where name in %%s and nop_luc is null and bo_luc is null and nhan_boi is null" % DT, (tuple(t.name for t in thua),))
	return [t for t in cac if t not in thua]


def _lan_ghi(nay):
	"""{mã: ngày ghi gần nhất} trong 60 ngày."""
	ra = {}
	for r in frappe.db.sql("select mon, max(ngay) as ngay from `tab%s` where loai=%%s and nop_luc is not null and ngay >= %%s group by mon" % DT,
			(T.MON, nay - datetime.timedelta(days=60)), as_dict=True):
		ma = T.ma_cua({"mon": json.loads(r.mon or "[]")})
		ra[ma] = max(getdate(r.ngay), ra.get(ma) or getdate(r.ngay))
	return ra


def _them(ngay, bep, ma, ten, nop_luc=None, giay=None):
	khoa = T.khoa_mon(ngay, bep, ma)
	if frappe.db.exists(DT, {"khoa": khoa}):
		return None
	d = frappe.get_doc({"doctype": DT, "ngay": ngay, "bep": bep, "loai": T.MON, "ten": ten[:140], "mon": json.dumps([{"ma": ma}]), "khoa": khoa,
		"nop_luc": nop_luc, "giay": giay, "them": 1 if nop_luc else 0})
	d.flags.vgb_to_nop = True
	d.insert(ignore_permissions=True)
	return d.name


def _bep_cua_mon(cac_ma):
	"""{mã: bếp} theo ô Bếp phụ trách trên món, chưa khai thì theo nhóm hàng."""
	from vagabond.kho_san_xuat import _cay_nhom_hang, chu_bep_theo_nhom

	o = ["custom_bep_phu_trach"] if frappe.get_meta("Item").has_field("custom_bep_phu_trach") else []
	bep, cha = _cay_nhom_hang()
	return {i.name: (i.get("custom_bep_phu_trach") or "").strip() or chu_bep_theo_nhom(i.item_group, bep, cha)
		for i in frappe.get_all("Item", filters={"name": ["in", list(cac_ma)]}, fields=["name", "item_group"] + o, limit_page_length=0)}


# ---------------------------------------------------------------- đọc

def cac_to(tu, den, bep=None):
	loc = {"loai": T.MON, "ngay": ["between", [tu, den]]}
	if bep:
		loc["bep"] = ["in", bep]
	ds = frappe.get_all(DT, filters=loc, fields=O_TO, order_by="creation asc, name asc", limit_page_length=0)
	for t in ds:
		t.ngay = getdate(t.ngay)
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
	"""Đã bật đọc ảnh nhóm Zalo bếp chưa. Chưa thì món nào cũng hiện thiếu, nên không nhắc ai và không gạch chéo ngày nào."""
	from vagabond import zalo_gd as Z

	return 1 if cint(frappe.db.get_single_value(Z.DT, "bat")) and frappe.db.get_single_value(Z.DT, "giay_nhom") else 0


def cho_bang():
	"""Tờ giấy bếp trên Bảng thông báo của người đang xem."""
	bep = bep_cua_toi()
	if not bep:
		return []
	bay = now_datetime()
	nay, dau, qua = bay.date(), T.dau_tuan(bay.date()), bay.date() - datetime.timedelta(days=1)
	ds, cd, soan = cac_to(min(dau, qua), nay, bep), cai_dat(), _json(frappe.db.get_single_value(DT_TH, "ds_ngay"))
	toi, doc, ra = frappe.session.user, dang_doc_anh(), []
	mon = lambda t: {"ma": t.name, "ten": t.ten, "xong": 1 if t.nop_luc else 0, "nhan": t.nhan_ten or "", "cua_toi": 1 if t.nhan_boi == toi else 0}  # noqa: E731
	for b in bep:
		cua, tay = [t for t in ds if t.bep == b], (soan.get("bep") or {}).get(b) or {}
		tu, hom, truoc = T.tuan(cua, dau, bay, cd["so_ngay_dat"]), T.dem_ngay(cua, nay, bay), T.dem_ngay(cua, qua, bay)
		ra.append({"bep": b, "sua": _sua_duoc(b), "chua": 0 if soan.get("ngay") == str(nay) else 1, "cau": T.cau_tuan(tu["so"], cd["so_ngay_dat"] if cd["bat"] else 0),
			"tuan": tu["ngay"] if doc else [dict(x, **{"in": 0}) for x in tu["ngay"]],
			# Ghi đủ số món rồi thì món chưa ghi thôi hiện, để bếp không phải ghi thêm.
			"can": hom["can"], "con": hom["con"], "phai": [mon(t) for t in hom["thieu"]] + [mon(t) for t in cua if t.ngay == nay and t.nop_luc and not t.bo_luc],
			# Giấy hôm qua còn nộp được tới trưa nay thì vẫn nằm trên bảng.
			"tre": [mon(t) for t in truoc["thieu"]] if bay <= T.han_nop(qua) else [], "tre_con": truoc["con"],
			"banh": tay.get("banh") or [], "khong": tay.get("khong") or []})
	return ra


def _sua_duoc(bep):
	"""Đánh dấu đã ghi, bỏ món: người phụ trách đúng bếp đó, giám đốc."""
	if la_giam_doc():
		return 1
	tat, bp, _diem = cc.quan_ly_cua()
	return 1 if tat or any(_ten_bep(x) == bep for x in bp) else 0


# ---------------------------------------------------------------- thao tác trên món

@frappe.whitelist(methods=["POST"])
def danh_dau(ma=None, viec=None, ly_do=None):
	"""viec: nhan (xung phong), thoi (thôi nhận), nop (quản lý xác nhận đã ghi), bo (hôm nay không làm món này)."""
	r = frappe.db.sql("select name, bep, ngay, nop_luc, nhan_boi, nhan_ten, bo_luc from `tab%s` where name=%%s for update" % DT, (str(ma or ""),), as_dict=True)
	if not r or r[0].bep not in bep_cua_toi():
		frappe.throw("Không thấy món này. Tải lại màn.", frappe.PermissionError)
	t, toi = r[0], frappe.session.user
	if t.nop_luc or t.bo_luc:
		frappe.throw("Món này đã ghi hoặc đã bỏ rồi. Tải lại màn.")
	if viec == "nhan":
		if t.nhan_boi and t.nhan_boi != toi:
			frappe.throw("%s vừa nhận món này. Chọn món khác nhé." % (t.nhan_ten or "Người khác"))
		ten = frappe.db.get_value("User", toi, "full_name") or toi
		cap = {"nhan_boi": toi, "nhan_ten": ten, "nhan_luc": now_datetime()}
	elif viec == "thoi":
		if t.nhan_boi != toi:
			frappe.throw("Món này không phải bạn đang nhận.")
		cap = {"nhan_boi": None, "nhan_ten": None, "nhan_luc": None}
	elif viec in ("nop", "bo"):
		if not _sua_duoc(t.bep):
			frappe.throw("Chỉ quản lý bếp xác nhận được.", frappe.PermissionError)
		if viec == "nop":
			cap = {"nop_luc": now_datetime(), "nop_boi": toi}
		else:
			ly_do = " ".join(str(ly_do or "").split())[:200]
			if not ly_do:
				frappe.throw("Ghi lý do bỏ món này.")
			cap = {"bo_luc": now_datetime(), "bo_boi": toi, "bo_ly_do": ly_do}
	else:
		frappe.throw("Thao tác chưa đúng. Tải lại màn.")
	frappe.db.set_value(DT, t.name, cap)
	return {"giay": cho_bang()}


# ---------------------------------------------------------------- lượt chạy 10 phút

def quet():
	if frappe.flags.get("vagabond_kiem_that"):
		return
	from vagabond import can_ba_lan

	khoa = ("vgb_giay_nop:%s" % frappe.local.site)[:64]
	if not cint((frappe.db.sql("select get_lock(%s, 0)", (khoa,)) or [[0]])[0][0]):
		return
	try:
		for viec in (khop_gan_day, lap_mon, nhac, can_ba_lan.doc_giay):
			try:
				viec()
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				frappe.log_error(frappe.get_traceback(), "giay_nop: %s" % viec.__name__)
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def _ma_thanh_pham(giay):
	"""Mã bánh in trên các phiếu cân mẻ THÀNH PHẨM của một lượt ảnh."""
	return {str(g["ma_btp"]).strip().upper() for g in giay if isinstance(g, dict) and g.get("loai") == "can_me" and g.get("thanh_pham") and g.get("ma_btp")}


def _danh_muc(to, banh=()):
	"""Danh mục tra tên viết tay: mọi bán thành phẩm cân gram đang dùng, cộng món đang có trên sổ (thành phẩm chưa có công thức)
	và bánh có mã in trên phiếu cân mẻ thành phẩm bếp gửi."""
	from vagabond.giay_bep_thuan import la_btp_can

	ds = {i.name: i.item_name for i in frappe.get_all("Item", filters={"name": ["like", "BTP%"], "disabled": 0}, fields=["name", "item_name", "stock_uom"], limit_page_length=0)
		if la_btp_can(i.name, i.item_name, i.stock_uom, 0)}
	con = ({T.ma_cua(t) for t in to} | set(banh)) - set(ds)
	ds.update({i.name: i.item_name for i in frappe.get_all("Item", filters={"name": ["in", sorted(con) or [""]]}, fields=["name", "item_name"], limit_page_length=0)})
	return T.danh_muc([{"ma": m, "ten": t or m} for m, t in ds.items()])


def khop_gan_day(chi_giay=None):
	"""So ảnh giấy ba ngày gần đây với món phải ghi. Món ghi thêm ngoài danh sách giao thì thêm một dòng đã ghi. chi_giay: ca bench chỉ đọc các lượt ảnh của ca."""
	nay = now_datetime().date()
	tu = nay - datetime.timedelta(days=3)
	loc = {"luc": [">=", tu], "trang_thai": "Đã đọc"}
	if chi_giay is not None:
		loc["name"] = ["in", chi_giay]
	cac = frappe.get_all(DT_GIAY, filters=loc, fields=["name", "luc", "kq"], order_by="luc asc", limit_page_length=0)
	if not cac:
		return 0
	moi, dau = cac_bep(), T.dau_tuan(tu - datetime.timedelta(days=1))
	to = cac_to(dau, nay, moi)
	doc = []
	for g in cac:
		try:
			doc.append((g, json.loads(g.kq or "[]") or []))
		except ValueError:
			continue
	dm, n = _danh_muc(to, {m for _g, giay in doc for m in _ma_thanh_pham(giay)}), 0
	for g, giay in doc:
		luc = get_datetime(g.luc)
		xong, them = T.khop(giay, luc, to, dm)
		for ten in xong:
			frappe.db.sql("update `tab%s` set nop_luc=%%s, giay=%%s where name=%%s and nop_luc is null and bo_luc is null" % DT, (g.luc, g.name, ten))
			next(t for t in to if t.name == ten).nop_luc = luc
			n += 1
		cua = _bep_cua_mon([x["ma"] for x in them]) if them else {}
		for x in them:
			b = T.ghep_bep(cua.get(x["ma"]), moi)
			ten = _them(x["ngay"], b, x["ma"], x["ten"], g.luc, g.name) if b else None
			if ten:
				to.append(frappe._dict(name=ten, ngay=x["ngay"], bep=b, mon=[{"ma": x["ma"]}], nop_luc=luc, bo_luc=None))
				n += 1
	return n


def _dang_ca(bay):
	"""Nhân viên bếp đang trong ca: [{u, bep, bd, kt}]."""
	from vagabond.ho_so_nhan_su import tai_khoan_nv

	ds = cc.dong_lich({"ngay": ["between", [bay.date() - datetime.timedelta(days=1), bay.date()]], "trang_thai": cc.DA_GUI, "vao_luc": ["is", "set"], "ra_luc": ["is", "not set"]})
	nv = {e.name: e for e in frappe.get_all("Employee", filters={"name": ["in", [r.nhan_vien for r in ds] or [""]], "status": "Active"},
		fields=["name", "department"], limit_page_length=0)}
	tk, ra = tai_khoan_nv(list(nv)), []
	for r in ds:
		u = tk.get(r.nhan_vien)
		b = _ten_bep(nv[r.nhan_vien].department) if u else ""
		if b and r.gio_vao and r.gio_ra:
			bd, kt = cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)
			ra.append({"u": u, "bep": b, "bd": bd, "kt": kt})
	return ra


def nhac():
	from vagabond import thong_bao

	if not dang_doc_anh():
		return 0
	bay = now_datetime()
	ds, thieu, con = cac_to(bay.date(), bay.date()), {}, {}
	for b in {t.bep for t in ds}:
		d = T.dem_ngay([t for t in ds if t.bep == b], bay.date(), bay)
		if d["con"]:
			thieu[b], con[b] = [t.ten for t in d["thieu"]], d["con"]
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
		thong_bao.gui(u, *T.cau_nhac(con[bep[u]], ten), "/bep/phan-he-nhan-su", "giaybep")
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
