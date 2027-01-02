# -*- coding: utf-8 -*-
"""Món mới đủ thông tin thì tự lên web đúng ngày mở bán (anh Việt chọn 01/01/2027: "Máy tự bật đúng ngày mở bán").

Có mã là hệ thống đưa bánh vào trình biên tập web và điền các ô đang trống từ phiếu Đề xuất món mới. Tới ngày mở bán mà đủ ảnh, giá, mô tả, dị ứng,
bảo quản, hạn dùng thì bật; thiếu thì không bật, việc của đúng bộ phận còn mở nên vẫn bị nhắc mỗi sáng (mon_moi.nhac_sang).
Mỗi bánh chỉ tự bật MỘT lần. Marketing đã tự bật, tự ẩn (banh_web.luu) thì hệ thống thôi, không bao giờ bật lại. Không đụng bánh cũ đang ẩn."""

import json

import frappe
from frappe.utils import cint, flt, getdate, now_datetime

from vagabond import an_toan_mon as at, banh_web as W, size_mon

KHONG_BAN = {"web": "Món này không bán trên trang đặt bánh", "app_giao": "Món này không bán trên GrabFood, ShopeeFood"}


def _ma(mon):
	return [s["ma"] for s in mon["sizes"]]


def thieu(mon, bg):
	"""Món còn thiếu gì để khách thấy trên web: {"anh", "mo_ta", "gia", "an_toan": [...]}. Rỗng là đủ."""
	ra = {}
	if not W.doc_anh((bg or {}).get("anh")):
		ra["anh"] = ["ảnh bìa"]
	if not str((bg or {}).get("mo_ta") or "").strip():
		ra["mo_ta"] = ["mô tả"]
	gia = {r.name: flt(r.standard_rate) for r in frappe.get_all("Item", filters={"name": ["in", _ma(mon) or [""]]}, fields=["name", "standard_rate"], limit_page_length=0)}
	chua = [s["ngan"] for s in mon["sizes"] if gia.get(s["ma"], 0) <= 0]
	if chua or not mon["sizes"]:
		ra["gia"] = chua or ["mọi size"]
	an = thieu_an_toan(mon)
	if an:
		ra["an_toan"] = an
	return ra


def thieu_an_toan(mon):
	"""Các phần dị ứng, bảo quản, hạn dùng còn thiếu, gộp mọi mã của món."""
	con = set()
	for ma in _ma(mon):
		d = at.doc_mon(ma)
		con |= set(at.thieu_cho_khach(d["tt"], d["di_ung"]))
	return sorted(con)


def the(mon, khoa=0):
	"""Thẻ Bánh trên web của món, None khi chưa có. khoa: khoá dòng, đọc bản mới nhất."""
	r = frappe.db.sql("select * from `tab%s` where khoa=%%s%s" % (W.DT, " for update" if khoa else ""), (W.khoa_banh(mon["ten"]),), as_dict=True)
	return r[0] if r else None


def san_sang(mon):
	"""Phần Marketing đã xong: khách đang thấy, hoặc hệ thống đang hẹn ngày bật mà Marketing không còn nợ gì. Phần dị ứng là việc riêng của Bếp,
	không đòi Marketing; nhưng Bếp đã bấm Không cần thì hệ thống không tự bật được, Marketing phải tự bật."""
	bg = the(mon)
	if not bg or not str(bg.mo_ta or "").strip():
		return False
	return W.hien_duoc(bg) or bool(bg.tu_bat_ngay and not set(thieu(mon, bg)) - (set() if mon.get("bo_an_toan") else {"an_toan"}))


def dang_hen(mon):
	"""Bánh đang chờ ngày hệ thống tự bật, khách chưa thấy."""
	bg = the(mon)
	return bool(bg and bg.tu_bat_ngay and not W.hien_duoc(bg))


def _tu_lo(bg, tu_luc):
	"""THUẦN: hệ thống có được lo bánh này không. tu_luc: lúc thẻ món lên bảng. Bánh đã có từ trước mà đang ẩn là Marketing ẩn, không đụng."""
	if bg.get("may_thoi_luc") or cint(bg.get("mua_vu")) or bg.get("trang_thai") == W.DANG_HIEN:
		return False
	return bool(bg.get("tu_bat_ngay")) or bg.get("trang_thai") == W.CHO_ANH or bool(bg.get("dua_luc") and str(bg["dua_luc"])[:19] >= str(tu_luc)[:19])


# ------------------------------------------------------------- lúc món có mã

def ghi_an_toan(mon, nguoi_bep):
	"""Người đề xuất là Bếp thì dị ứng, bảo quản, hạn dùng họ khai là đã có người xác nhận, ghi thẳng vào món. Người khác khai thì chờ Bếp xem lại.
	Mã nào đã có đủ thì giữ nguyên."""
	p = mon["phieu"]
	if not (p["di_ung"] and p["moc_han"] and p["han_gio"] and p["bao_quan"]) or not nguoi_bep(p["nguoi_an_toan"]):
		return 0
	n = 0
	for ma in _ma(mon):
		d = at.doc_mon(ma)
		if not d["tt"].get("moc") and d["tt"].get("co_xn") is None:
			at.ghi_xac_nhan(ma, p)
			n += 1
	return n


def dung_the(t, mon):
	"""Đưa mọi mã vào thẻ web, điền ô đang trống, hẹn ngày tự bật. Trả thẻ web, None khi chưa đưa được (chưa có giá bán)."""
	ban = set(frappe.get_all("Item", filters={"name": ["in", _ma(mon) or [""]], "disabled": 0, "is_sales_item": 1, "standard_rate": [">", 0]}, pluck="name", limit_page_length=0))
	# Giữ thứ tự size của phiếu (nhỏ tới lớn): mã đầu là mã trang khách đọc trước.
	ma = [m for m in _ma(mon) if m in ban and not m.upper().startswith("BAWS")]
	if not ma:
		return None
	bg = the(mon, 1)
	for m in ma:
		if not bg or m not in W.tach_dong(bg.ma_hang):
			W.ghi_ma(m, nhac=0)
	bg = the(mon, 1)
	if not bg or not _tu_lo(bg, t.creation):
		return bg
	# Chỉ điền giúp lúc bắt đầu hẹn. Sau đó Marketing xoá ảnh hay chữ nào thì để trống, việc web mở lại chứ không tự điền lại thứ vừa bỏ.
	p, ghi = mon["phieu"] if not bg.tu_bat_ngay else {"cau_vi": "", "anh_web": ""}, {}
	if not str(bg.mo_ta or "").strip() and p["cau_vi"]:
		ghi["mo_ta"] = p["cau_vi"]
	if not str(bg.tang or "").strip() and mon["thanh_phan"] and not bg.tu_bat_ngay:
		ghi["tang"] = "\n".join(size_mon.tach_thanh_phan(mon["thanh_phan"])[:W.SO_TANG_TOI_DA])
	if not W.doc_anh(bg.anh) and p["anh_web"]:
		ghi["anh"] = json.dumps([{"url": p["anh_web"], "bam": W.bam_url(p["anh_web"])}], ensure_ascii=False)
		ghi["trang_thai"] = W.DA_AN
	if str(bg.tu_bat_ngay or "") != str(t.han):
		ghi["tu_bat_ngay"] = t.han
	if ghi:
		frappe.db.set_value(W.DT, bg.name, ghi)
		bg.update(ghi)
	return bg


# ------------------------------------------------------------- đúng ngày mở bán

def bat(t, mon):
	"""Tới ngày và đủ thì bật. Đọc lại sau khi khoá: Marketing vừa lưu thì theo bản của Marketing."""
	bg = the(mon, 1)
	if getdate(t.han) > getdate() or not bg or not bg.tu_bat_ngay or not _tu_lo(bg, t.creation) or thieu(mon, bg):
		return False
	frappe.db.set_value(W.DT, bg.name, {"trang_thai": W.DANG_HIEN, "tu_bat_ngay": None, "may_thoi_luc": now_datetime()})
	W.gan_anh_mon(dict(bg), chi_trong=True)
	from vagabond import indexnow

	indexnow.bao_doi("banh", bg.khoa)
	return True


def lo_mot(t, mon, viec):
	"""Một thẻ món: dựng thẻ web rồi bật nếu tới ngày. Việc web đã bỏ (Không cần) thì thôi. viec: các dòng việc của thẻ."""
	from vagabond import mon_moi as M

	w = next((v for v in viec if v.viec == "web"), None)
	# Khoá rồi đọc lại: Marketing vừa bấm Không cần thì lượt này không được hẹn lại.
	if not w or frappe.db.sql("select ifnull(bo, '') from `tab%s` where name=%%s for update" % M.DT, (w.name,))[0][0]:
		thoi(mon)
		return None
	return dung_the(t, mon) and bat(t, mon)


def thoi(mon):
	"""Bấm Không cần cho việc web: bỏ hẹn tự bật. Bấm nhầm, mở lại thì lượt sau hẹn lại."""
	bg = the(mon)
	if bg and bg.tu_bat_ngay:
		frappe.db.set_value(W.DT, bg.name, "tu_bat_ngay", None)


def quet(chi=None):
	"""Mỗi giờ. chi: danh sách thẻ món của ca bench. Một món hỏng thì ghi lỗi, món khác vẫn chạy."""
	from vagabond import mon_moi as M

	if frappe.flags.get("vagabond_kiem_that") and chi is None:
		return []
	from vagabond.loi_csdl import chet_giao_dich

	bat_xong, khoa, hong = [], set(), False
	for t in M._the_con(chi):
		diem = "vgb_mon_moi_web"
		frappe.db.savepoint(diem)
		try:
			M.du_viec(t)
			mon = M.du_lieu(t.mon)
			khoa.add(W.khoa_banh(mon["ten"]))
			ds = M._viec(t.name)
			if lo_mot(t, mon, ds):
				bat_xong.append(mon["ten"])
			M._tu_kiem(t, ds, mon)
		except Exception as e:
			if chi is not None or chet_giao_dich(e):
				raise
			frappe.db.rollback(save_point=diem)
			frappe.log_error(frappe.get_traceback(), "mon_moi_web: %s" % t.name)
			hong = True
	# Có món đọc hỏng thì danh sách chưa đủ, lượt này không bỏ hẹn của ai.
	if chi is None and not hong:
		bo_hen(khoa)
	return bat_xong


def bo_hen(con, trong=None):
	"""Thẻ món đã gỡ khỏi bảng thì bỏ hẹn tự bật của bánh đó. con: các khoá bánh còn được theo."""
	for r in frappe.get_all(W.DT, filters=dict({"tu_bat_ngay": ["is", "set"]}, **({"khoa": ["in", list(trong)]} if trong is not None else {})), fields=["name", "khoa"], limit_page_length=0):
		if r.khoa not in con:
			frappe.db.set_value(W.DT, r.name, "tu_bat_ngay", None)
