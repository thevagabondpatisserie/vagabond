# -*- coding: utf-8 -*-
"""v1229 Trưởng phòng Sales ảo, tên Éclair Tôm Tươi: phần chạm hệ (anh Việt 30/12/2026 "cần một trưởng phòng online", chọn làm luôn đợt 1 và 2).

Không có màn riêng: việc nằm ở Việc hôm nay và Việc của ca, báo cáo nằm ở Hôm nay của giám đốc.
- Chỉ hiện (mặc định): máy tính sẵn việc và người sẽ nhận, không giao, không nhắn ai.
- Tự giao: giao cho Sales đang trong ca, nhắc một lần, hết ca hay vẫn chưa làm thì chuyển quản lý Sales.
- Tắt: không tính, không báo cáo tối.
Chỉ Giám đốc đổi được. Việc theo ca (đếm bánh, phân công, đòi tiền) đi cùng công tắc này, xem viec_he_thong.MA_SALES.
Không nhắn nhóm Zalo, không đọc nội dung chat, không chấm điểm ai, không ghi sổ.
"""

import datetime
import json

import frappe
from frappe.utils import get_datetime, now_datetime, nowdate

from vagabond import dieu_hanh_sales_thuan as T

KHOA = "dieu_hanh_sales"  # nằm trong khối Công việc của Cài đặt nhân sự, cạnh việc của ca
KHOA_TOI = "vgb_dieu_hanh_sales_toi"


def _pt():
	from vagabond import phan_tich
	return phan_tich


def cai_dat():
	from vagabond import cong_viec
	return T.lay(cong_viec._tho().get(KHOA))


def la_giam_doc():
	return bool(_pt().VAI_GIAM_DOC & set(frappe.get_roles()))


def _luu(che_do=None):
	"""Đổi công tắc (che_do trống: giữ chế độ, chỉ ghi ngày bắt đầu) cùng khoá với Cài đặt công việc, nên người đang sửa phần khác không làm mất. Trả cài đặt mới."""
	from vagabond import cong_viec as cv, viec_he_thong as ht

	if not frappe.db.sql("select get_lock('vgb_cai_dat_cong_viec', 10)")[0][0]:
		frappe.throw("Đang có người lưu cài đặt công việc. Đợi vài giây rồi bấm lại.")
	try:
		tho, luc = cv._tho(khoa=True), str(now_datetime())[:19]
		cu = T.lay(tho.get(KHOA))
		che_do = che_do or cu["che_do"]
		tho[KHOA] = {"che_do": che_do, "tu": cu["tu"] if cu["tu"] and cu["che_do"] == che_do else luc}
		dang = ht.lay(tho.get("he_thong"))  # việc đang Khoá Ra ca thì giữ Khoá
		_loi, tho["he_thong"] = ht.doi(tho.get("he_thong"), {ma: (dang[ma]["che_do"] or ht.NHAC) if che_do == T.GIAO else ht.TAT for ma in ht.MA_SALES}, luc)
		frappe.db.set_single_value(cv._cc().DT_CD, {"cong_viec": json.dumps(tho, ensure_ascii=False), "ban_cong_viec": cv._ban(khoa=True) + 1})
		frappe.db.commit()
		return T.lay(tho[KHOA])
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cong_viec')")


# --------------------------------------------------------------- ai nhận

def _dang_ca(bay_gio):
	"""{tài khoản} bộ phận Sales đã Vào ca, chưa Ra ca, theo thứ tự vào ca. Người chưa chấm công thì không giao."""
	from vagabond import cham_cong as cc, ho_so_nhan_su as hs

	nay = bay_gio.date()
	dong = [r for r in cc.dong_lich({"ngay": ["between", [nay - datetime.timedelta(days=1), nay]], "trang_thai": cc.DA_GUI})
		if r.vao_luc and not r.ra_luc and T.la_sales(r.bo_phan)
		and bay_gio < cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)[1]]
	if not dong:
		return []
	tk = {h.nhan_vien: h.nguoi_dung for h in frappe.get_all(hs.DT, filters={"nhan_vien": ["in", [r.nhan_vien for r in dong]], "nguoi_dung": ["is", "set"]},
		fields=["nhan_vien", "nguoi_dung"], limit_page_length=0)}
	return list(dict.fromkeys(tk[r.nhan_vien] for r in sorted(dong, key=lambda r: str(r.vao_luc)) if r.nhan_vien in tk))


def _theo_vai(vai, chi=None):
	"""chi: chỉ xét các tài khoản này (ca kiểm truyền vào để không đọc tài khoản thật)."""
	return {r[0] for r in frappe.db.sql("""select distinct u.name from `tabUser` u join `tabHas Role` r on r.parent = u.name and r.parenttype = 'User'
		where u.enabled = 1 and u.user_type = 'System User' and u.name not in ('Administrator', 'Guest') and r.role in %(vai)s""" + (" and u.name in %(chi)s" if chi else ""), {"vai": tuple(vai), "chi": tuple(chi or ())})}


def _quan_ly_sales(gd):
	"""Tài khoản quản lý phòng Sales, đọc bộ phận và quyền ở Nhân sự. Cùng nguồn với tin vào ca, ra ca."""
	from vagabond import bao_cham_cong, cham_cong as cc, ho_so_nhan_su as hs

	co_vai = sorted(_theo_vai(("Sales Manager",)) - gd)
	bp, cd = {u: hs.bo_phan_cua_tk(u) for u in co_vai}, cc._cd()
	quan = set()
	# Tên bộ phận có thể chỉ nằm trong phạm vi ở Quyền nhân sự, chưa khai ở thẻ bộ phận nào.
	khai = {b for v in (cd.get("quyen") or {}).values() for b in (v or {}).get("bo_phan") or []}
	for ten in {x for x in set(bp.values()) | set(cd.get("bo_phan") or {}) | khai if T.la_sales(x)}:
		quan |= bao_cham_cong.nguoi_quan_ly(cd, ten, None)
	return T.quan_ly_that(co_vai, bp, quan)


def nguoi(bay_gio=None):
	"""(Sales đang trong ca có đủ quyền, quản lý Sales). Giám đốc có vai quản lý cũng không bị máy giao việc."""
	pt, ca = _pt(), _dang_ca(bay_gio or now_datetime())
	gd, lam = _theo_vai(pt.VAI_GIAM_DOC), _theo_vai(("Sales User",))
	ql = _quan_ly_sales(gd)
	return [u for u in ca if u in lam and u not in gd and u not in ql], sorted(ql, key=lambda u: (u not in ca, u))


# -------------------------------------------------------------- việc nào

def _viec_dang_can(bang):
	"""Nhận định của Sales trên bảng Việc hôm nay mà chưa ai giao, chưa bỏ qua, chưa vừa xong."""
	pt = _pt()
	nd = [x for x in (bang or {}).get("nhan_dinh") or [] if x["luat"] in T.LUAT_SALES + T.LUAT_QUAN_LY]
	return pt.chia_theo_viec(nd, pt._viec_bang_sang(), pt._hom_nay())


def _viec_may(**loc):
	"""Task máy đã giao, kèm người đang giữ (nguoi) và mọi người từng nhận, kể cả đã xong hay đã chuyển đi (tung_nhan)."""
	ds = frappe.get_all("Task", filters=dict({"vgb_may_giao": 1}, **loc), fields=["name", "subject", "status", "creation", "modified", "completed_on", "completed_by", "vgb_goi_y_khoa", "vgb_goi_y_luat", "vgb_may_nhac", "vgb_may_len"],
		order_by="creation asc", limit_page_length=0)
	giu, tung = {}, {}
	for t in frappe.get_all("ToDo", filters={"reference_type": "Task", "reference_name": ["in", [d.name for d in ds] or [""]]},
			fields=["reference_name", "allocated_to", "status"], limit_page_length=0):
		tung.setdefault(t.reference_name, set()).add(t.allocated_to)
		if t.status == "Open":
			giu.setdefault(t.reference_name, []).append(t.allocated_to)
	for d in ds:
		d.nguoi, d.tung_nhan = giu.get(d.name, []), tung.get(d.name, set())
	return ds


def _da_nhan_hom_nay():
	"""{tài khoản: số việc máy giao hôm nay}. Đếm cả việc đã xong: trần là trần trong ngày, làm nhanh không phải nhận thêm."""
	ra = {}
	for d in _viec_may(creation=[">=", nowdate() + " 00:00:00"]):
		for u in d.tung_nhan:
			ra[u] = ra.get(u, 0) + 1
	return ra


def du_kien(bang, bay_gio=None):
	"""[{khoa, tieu_de, nguoi, vi}] máy định giao lúc này. Chỉ đọc."""
	# Một việc mỗi ngày máy giao một lần: người ta báo xong mà số chưa đổi thì việc hiện lại ở Cần giao cho quản lý xem.
	da = {d.vgb_goi_y_khoa for d in _viec_may(creation=[">=", nowdate() + " 00:00:00"])}
	viec = [x for x in _viec_dang_can(bang) if x["khoa"] not in da]
	if not viec:
		return []
	ten = {x["khoa"]: x["tieu_de"] for x in viec}
	return [dict(x, tieu_de=ten[x["khoa"]]) for x in T.chia(viec, *nguoi(bay_gio), _da_nhan_hom_nay())]


# ------------------------------------------------------------- lịch chạy

def quet():
	"""Lịch mỗi 30 phút gọi vào đây. Hỏng thì phải để lại dấu: bộ lập lịch tự nuốt lỗi khi lịch không bật nhật ký."""
	try:
		return _quet()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "dieu_hanh_sales: lượt quét hỏng")
		return {"giao": 0}


def _quet(ghi_xuong=True):
	"""Trong giờ bán: tính lại phần bánh mùa của Việc hôm nay; chế độ Tự giao thì giao, nhắc, chuyển quản lý."""
	bay_gio = now_datetime()
	cd = cai_dat()
	if not T.GIO_TU <= bay_gio.hour < T.GIO_DEN:
		return {"giao": 0}
	if cd["che_do"] != T.TAT and not cd["tu"] and ghi_xuong:
		cd = _luu()  # lượt đầu sau khi lên bản này: ghi ngày bắt đầu chạy thử
	bang = _pt().lam_moi_mua()
	if cd["che_do"] != T.GIAO:
		return {"giao": 0}
	ra = {"giao": 0}
	for ten, ham in (("tu_xong", _tu_xong), ("tiep", lambda: _nhac_va_len(bay_gio))):
		ra[ten] = ham()
		if ghi_xuong:
			frappe.db.commit()  # bước sau hỏng thì việc đã đóng ở bước trước vẫn còn
	viec = {x["khoa"]: x for x in _viec_dang_can(bang)}
	for x in du_kien(bang, bay_gio):
		if not x["nguoi"] or (x["vi"] == T.VI_HET_NGUOI and bay_gio.hour < T.GIO_QUAN_LY):
			continue
		try:
			ra["giao"] += (_pt()._tao_viec(viec[x["khoa"]], [x["nguoi"]], _pt()._hom_nay(), may=1, ghi_xuong=ghi_xuong) or {}).get("so_nguoi") or 0
		except frappe.ValidationError:
			frappe.clear_messages()  # vừa có người giao hay bỏ qua đúng việc này trên màn
	return ra


def _tu_xong():
	"""Số đã đúng lại thì việc máy giao tự đóng, không bắt Sales bấm thêm. Chỉ việc máy giao, người giao tay thì để người báo."""
	from vagabond import mua_vu_dem

	ds, n = _viec_may(status=["in", list(_pt().TASK_MO)], vgb_goi_y_luat=["in", list(T.LUAT_TU_XONG)]), 0
	th = mua_vu_dem.tinh_hinh() if ds else []
	for d in ds:
		vi = T.vi_sao_xong(d.vgb_goi_y_khoa, th, _pt().CON_NHIEU)
		if vi:
			n += _mot_viec(lambda: _dong_viec(d, vi))
	return n


def _dong_viec(d, vi):
	t = frappe.get_doc("Task", d.name)
	t.status, t.completed_on, t.vgb_goi_y_ket_qua = "Completed", nowdate(), "%s tự kiểm: %s." % (T.TEN_GON, vi)
	t.completed_by = d.nguoi[0] if d.nguoi else None
	t.flags.ignore_permissions = True
	t.save()
	return 1


def _mot_viec(ham):
	"""Một việc hỏng thì lùi riêng việc đó và ghi lỗi, không chặn các việc sau ở mọi lượt quét."""
	from vagabond.loi_csdl import chet_giao_dich

	frappe.db.savepoint("vgb_dhs")
	try:
		return ham() or 0
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point="vgb_dhs")
		frappe.log_error(frappe.get_traceback(), "dieu_hanh_sales: một việc máy giao không xử được")
		return 0


def _nhac_va_len(bay_gio):
	pt, n = _pt(), 0
	ca, ql = nguoi(bay_gio)
	trong = set(_dang_ca(bay_gio))
	for d in _viec_may(status=["in", list(pt.TASK_MO)]):
		buoc = T.buoc_tiep({"giao_luc": get_datetime(d.creation), "dang_lam": d.status == "Working", "nhac": get_datetime(d.vgb_may_nhac) if d.vgb_may_nhac else None,
			"len": d.vgb_may_len, "nguoi": d.nguoi}, trong | set(ql), bay_gio)
		if buoc:
			n += _mot_viec(lambda: _mot_buoc(d, buoc, ql, bay_gio))
	return n


def _mot_buoc(d, buoc, ql, bay_gio):
	pt = _pt()
	if buoc == "nhac":
		frappe.db.set_value("Task", d.name, "vgb_may_nhac", bay_gio, update_modified=False)
		pt._bao_viec(d.name, d.subject, d.nguoi, T.TEN_GON + " nhắc việc")
		return 1
	if not ql or set(d.nguoi) & set(ql) or pt._chuyen(d.name, ql[:1]) is None:
		return 0
	frappe.db.set_value("Task", d.name, "vgb_may_len", bay_gio, update_modified=False)
	pt._bao_viec(d.name, d.subject, ql[:1], T.TEN_GON + ": việc Sales chưa xong")
	return 1


# --------------------------------------------------------------- báo cáo

def _thu(ham):
	"""Một phần đọc hỏng hay người xem thiếu quyền thì None, báo cáo vẫn ra các dòng còn lại."""
	from vagabond import hom_nay_gd
	ok, kq = hom_nay_gd._im_lang(ham)
	return kq if ok else None


def don_hom_nay():
	"""Đơn giao hôm nay theo đúng ô số của màn Đơn hàng. thieu: tên nguồn đơn chưa đọc được, để báo cáo không coi số thiếu là số đủ."""
	from vagabond import so_don

	nay = nowdate()
	kq = so_don.danh_sach(nay, nay)
	rows, ten = [r for r in kq["rows"] if "huy" not in (r.get("o") or [])], {x["k"]: x["ten"] for x in kq["nguon"]}
	return {"thieu": [ten.get(x["nguon"], x["nguon"]) for x in kq["an"]], "tong": len(rows), "gan": sum("gan" in r["o"] for r in rows), "tra": sum("tra" in r["o"] for r in rows)}


def khach_cho_lau(chi=None):
	"""Số khách chờ quá hai giờ. Chỉ đếm, không đọc nội dung; chat riêng bị loại. chi: chỉ xét các hội thoại này (ca bench)."""
	from vagabond import hop_thu_khach as H, khach_cho, viec_he_thong as ht

	bg = now_datetime()
	den = bg - datetime.timedelta(hours=ht.CHO_KHACH_GIO)
	cho = [x["ht"] for x in khach_cho._ds(H.cd(), bg, chi) if get_datetime(x["tu"]) <= den]
	return frappe.db.count(H.DT_HT, {"name": ["in", cho], "kenh": ["!=", H.t.P.RIENG]}) if cho else 0


def _so_viec(dinh):
	nay = _viec_may(creation=[">=", nowdate() + " 00:00:00"])
	return {"giao": len(nay), "xong": sum(d.status == "Completed" for d in nay), "mo": len(_viec_may(status=["in", list(_pt().TASK_MO)])), "dinh": len(dinh)}


def _viec_sales():
	"""Mọi việc bánh mùa của Sales, máy giao hay người giao: đang mở, và xong trong hôm nay."""
	pt = _pt()
	loc = {"vgb_may_giao": ["in", [0, 1]], "vgb_goi_y_luat": ["in", list(T.LUAT_SALES + T.LUAT_QUAN_LY)]}
	ds = _viec_may(status=["in", list(pt.TASK_MO)], **loc) + _viec_may(status="Completed", completed_on=nowdate(), **loc)
	ten = pt._ten_nguoi([u for d in ds for u in d.tung_nhan | {d.completed_by}])

	def luc(v):
		v = str(v)
		return v[11:16] if v[:10] == nowdate() else "%s/%s" % (v[8:10], v[5:7])
	return [{"name": d.name, "tieu_de": d.subject, "status": d.status, "nhac": d.vgb_may_nhac, "len": d.vgb_may_len, "luc": luc(d.modified if d.status == "Completed" else d.creation),
		"nguoi": ", ".join(ten.get(u, u) for u in sorted(d.nguoi or ({d.completed_by} if d.completed_by else d.tung_nhan)))} for d in ds]


def _doc():
	from vagabond import mua_vu_dem

	cd = cai_dat()
	if cd["che_do"] == T.TAT:
		return dict(cd, dong=[], quyet=[], dinh=[], o=[], thanh=[], cot=[])
	pt = _pt()
	mua = _thu(mua_vu_dem.tinh_hinh)
	bang = {"nhan_dinh": pt.nhan_dinh_mua(mua)} if mua is not None else None
	dinh = _thu(lambda: du_kien(bang)) if bang else None
	d = dict(cd, mua=mua, don=_thu(don_hom_nay), khach=_thu(khach_cho_lau), dinh=dinh or [], viec=None if dinh is None else _thu(lambda: _so_viec(dinh)))
	ten = pt._ten_nguoi([x["nguoi"] for x in d["dinh"]])
	viec = _thu(_viec_sales)
	for x in d["dinh"]:
		x["ten"] = ten.get(x["nguoi"], "")
	return dict(cd, dong=T.nam_dong(d), quyet=T.can_quyet(d, pt._hom_nay()), o=T.o_so(d), thanh=T.thanh_banh(mua),
		cot=None if viec is None or dinh is None else T.cot_viec(d["dinh"], viec),
		dinh=[{"tieu_de": x["tieu_de"], "nguoi": ten.get(x["nguoi"], ""), "vi": x["vi"]} for x in d["dinh"]])


@frappe.whitelist()
def bao_cao():
	"""Khối Phòng Sales trên Hôm nay của giám đốc: năm dòng, việc cần quyết, việc máy định giao. Chỉ đọc."""
	from vagabond import hom_nay_gd

	hom_nay_gd._kiem()
	return dict(_doc(), chon=[{"k": k, "ten": t} for k, t in T.CHE_DO], luc=str(now_datetime())[11:16])


@frappe.whitelist(methods=["POST"])
def dat_che_do(che_do=None):
	"""Một công tắc cho cả trưởng phòng Sales ảo. Chỉ Giám đốc."""
	if not la_giam_doc():
		frappe.throw("Chỉ Giám đốc hoặc AP Giám đốc đổi được chế độ này.", frappe.PermissionError)
	if che_do not in (T.TAT, T.HIEN, T.GIAO):
		frappe.throw("Chọn một trong ba: Chỉ hiện, Tự giao, Tắt.")
	_luu(che_do)
	return bao_cao()


def gui_toi():
	"""21 giờ: một thông báo cho giám đốc, bấm vào là tới khối Phòng Sales. Mỗi ngày một lần."""
	from vagabond import thong_bao

	if cai_dat()["che_do"] == T.TAT or frappe.cache.get_value(KHOA_TOI) == nowdate():
		return 0
	frappe.cache.set_value(KHOA_TOI, nowdate(), expires_in_sec=86400)
	d = _doc()
	tieu_de, than = T.tin_toi(d["dong"], d["quyet"])
	return sum((thong_bao.gui(u, tieu_de, than, "/hom-nay-giam-doc", "sales-toi", giu_phut=120) or {}).get("gui") or 0 for u in sorted(_theo_vai(("Giám đốc", "AP Giám đốc"))))
