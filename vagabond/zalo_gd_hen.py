# -*- coding: utf-8 -*-
"""v1222 Tin hẹn gửi từ Zalo của giám đốc: tin soạn sẵn, giám đốc duyệt trên điện thoại, máy chủ gửi đúng giờ.

Anh Việt 30/12/2026: "Đã nối là để không phải mở máy mà". Trước bản này app chỉ trả lời được cuộc vừa có tin tới.

KHOÁ
1. Tài khoản có vai VAI_SOAN chỉ THÊM được bản chờ duyệt và hỏi trạng thái của bản đó. Không đọc được tin, danh sách chat, kết quả duyệt.
2. Chỉ chủ số Zalo duyệt được, và duyệt đúng chữ, đúng khung chat, đúng giờ đang thấy trên màn: máy chủ ghi lại cái màn gửi lên.
3. Tin chưa duyệt không bao giờ gửi. Mỗi đoạn ghi Đang gửi và lưu TRƯỚC khi gọi Pancake; mất phản hồi thì dừng ở Chưa rõ, không gửi lại.
4. Nội dung, người nhận lưu dạng mã hoá theo tên chủ; gửi xong hay bỏ thì xoá."""

import json
import time

import frappe
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

from vagabond import chat_rieng, pancake_tin as PT, pancake_tin_thuan as P, zalo_gd as Z, zalo_gd_thuan as T

DT = "Vagabond Zalo Giam Doc Hen"
VAI_SOAN = "VGB - Soạn Zalo giám đốc"
TRAN_CHO_DUYET = 50
TRAN_GIAY = 30
# Quá giờ hẹn chừng này (đang tắt, máy chủ nghỉ) thì hỏi lại chủ, không gửi tin đã cũ.
QUA_HAN = 3
KHUNG_NGAY = 180
KHOA_KHUNG = "vgb_zalo_gd_khung"


def _khoa_dong(ma, chu):
	d = frappe.db.sql("select * from `tab%s` where name = %%s and chu = %%s for update" % DT, (ma, chu), as_dict=True) if isinstance(ma, str) else []
	return d[0] if d else None


def _luu(ma, cap):
	frappe.db.set_value(DT, ma, cap)


def _het(trang_thai):
	return {"trang_thai": trang_thai, "kin": "", "gui_luc": None, "da_bao": 1}


def _gio(v):
	try:
		return get_datetime(str(v).replace("T", " ")) if v else None
	except Exception:
		return None


# ---------------------------------------------------------------- cửa đưa tin soạn sẵn vào

def _kiem_soan(c):
	u = chat_rieng.nguoi_xem()
	if not u or not (VAI_SOAN in frappe.get_roles(u) or Z._la_chu(c)):
		frappe.throw("Tài khoản này không đưa tin soạn sẵn vào được.", frappe.PermissionError)


@frappe.whitelist(methods=["POST"])
@Z._kin
def them(nguoi=None, chu=None, hen=None):
	"""Thêm một bản chờ duyệt. Gửi lại y nguyên thì vẫn là bản cũ, không thành hai tin."""
	c = Z._cd()
	_kiem_soan(c)
	if not Z._chu_con_dung(c.chu):
		frappe.throw("Chưa có giám đốc nào nối Zalo.")
	nguoi, gio = str(nguoi or "").strip()[:140], _gio(hen)
	cac, loi = T.tach_doan(chu)
	if loi or not nguoi or not gio:
		frappe.throw(loi or "Thiếu người nhận hoặc giờ gửi.")
	ma = T.ten_dong(c.chu, json.dumps([nguoi, cac, str(gio)[:16]], ensure_ascii=False))
	# Khoá cài đặt: hai lời gọi trùng nhau không cùng thêm một bản, và trần đếm đúng.
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (Z.DT,))
	cu = _khoa_dong(ma, c.chu)
	if cu:
		return {"ma": ma, "tt": cu.trang_thai}
	if len(frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": T.CHO_DUYET}, pluck="name", limit_page_length=0)) >= TRAN_CHO_DUYET:
		frappe.throw("Đang có quá nhiều tin chờ duyệt.")
	d = frappe.get_doc({"doctype": DT, "chu": c.chu, "trang_thai": T.CHO_DUYET, "hen": gio, "da_bao": 0,
		"kin": Z._dong({"nguoi": nguoi, "chu": T.ghep_doan(cac)}, c.chu)})
	d.name = ma
	d.flags.vgb_zalo_gd = True
	d.insert(ignore_permissions=True, set_name=ma)
	frappe.db.commit()
	return {"ma": ma, "tt": T.CHO_DUYET}


@frappe.whitelist(methods=["POST"])
@Z._kin
def tinh_trang(ma=None):
	c = Z._cd()
	_kiem_soan(c)
	return {"tt": (frappe.db.get_value(DT, ma, "trang_thai") if isinstance(ma, str) else None) or ""}


# ---------------------------------------------------------------- màn của chủ

def _danh_ba(c):
	return Z._mo(c.get("danh_ba"), c.chu)


def ds(c):
	"""Tin hẹn còn việc, cho khối Tin Zalo. Người gọi đã kiểm chủ."""
	ba, ra = _danh_ba(c), []
	for x in frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": ["in", T.HEN_MO]}, fields=["name", "trang_thai", "hen", "kin"], order_by="hen asc, creation asc",
			limit_page_length=0):
		d = Z._mo(x.kin, c.chu)
		nho = ba.get(T.gon_ten(d.get("nguoi"))) or {}
		ra.append({"ma": x.name, "tt": x.trang_thai, "hen": str(x.hen or "")[:16], "nguoi": d.get("nguoi") or "", "k": d.get("k") or nho.get("k") or "",
			"ten": d.get("ten") or nho.get("ten") or "", "chu": d.get("chu") or "", "loi": d.get("loi") or ""})
	return ra


def _khung(c, moi=0):
	"""Mọi khung chat Pancake trả, mới trước. (danh sách, đủ hay chưa). Nhớ tạm 15 phút, đã mã hoá."""
	khoa = "%s:%s" % (KHOA_KHUNG, T.ten_dong(c.chu, c.trang))
	nho = None if cint(moi) else Z._mo(frappe.cache().get_value(khoa), c.chu)
	if nho and nho.get("ds"):
		return nho["ds"], nho.get("du")
	tok, ra, cuoi, du, han = Z._tok(c), {}, None, 0, time.monotonic() + TRAN_GIAY
	while time.monotonic() < han:
		ts = {"type": "INBOX", "since": int(time.time()) - KHUNG_NGAY * 86400, "until": int(time.time()) + 60, "order_by": "updated_at"}
		if cuoi:
			ts["last_conversation_id"] = cuoi
		trang = PT._goi("GET", "pages/%s/conversations" % c.trang, tok, ts, phien="v2").get("conversations") or []
		moi_ = [h for h in trang if h.get("id") and h["id"] not in ra]
		for h in moi_:
			ra[h["id"]] = h
		if len(trang) < P.TRANG_HT or not moi_:
			du = 1
			break
		cuoi = trang[-1]["id"]
	kq = []
	for h in ra.values():
		ten = P.ten_khach(h, c.trang)
		if ten and not P.bo_hoi_thoai(P.RIENG, h, c.trang):
			kq.append({"k": T.ten_dong(c.chu, h["id"]), "ma": h["id"], "ten": ten, "nhom": 1 if P.ma_nhom(h) else 0})
	if kq:
		frappe.cache().set_value(khoa, Z._dong({"ds": kq, "du": du}, c.chu), expires_in_sec=900)
	return kq, du


@frappe.whitelist(methods=["POST"])
@Z._kin
def khung(moi=0):
	"""Danh sách khung chat để chủ chọn người nhận."""
	c = Z._cd()
	Z._kiem(c)
	try:
		ra, du = _khung(c, moi)
	except PT.LoiPancakeTin as e:
		frappe.throw(Z._loi(e), title="Chưa đọc được danh sách chat")
	return {"du": du, "ds": [{"k": x["k"], "ten": x["ten"], "nhom": x["nhom"]} for x in ra]}


def _tim_khung(c, k):
	for moi in (0, 1):
		for x in _khung(c, moi)[0]:
			if x["k"] == k:
				return x
	return None


@frappe.whitelist(methods=["POST"])
@Z._kin
def duyet(tin=None):
	"""Chủ duyệt một hay nhiều tin. Hỏng một tin thì không tin nào được duyệt."""
	c = Z._cd()
	Z._kiem(c)
	if not cint(c.bat):
		frappe.throw("Phần Tin Zalo đang tắt nên máy chủ không gửi được. Bật ở Cài đặt rồi duyệt.")
	try:
		cac = json.loads(tin) if isinstance(tin, str) else tin
	except ValueError:
		cac = None
	if not isinstance(cac, list) or not cac or len(cac) > TRAN_CHO_DUYET or not all(isinstance(x, dict) for x in cac):
		frappe.throw("Chưa có tin nào để duyệt.")
	ba, nay, ghi = _danh_ba(c), now_datetime(), {}
	try:
		# Hỏi Pancake xong hết rồi mới khoá dòng, để không giữ khoá trong lúc chờ mạng.
		dich = {x.get("k"): _tim_khung(c, x.get("k")) for x in cac if isinstance(x.get("k"), str) and x.get("k")}
	except PT.LoiPancakeTin as e:
		frappe.throw(Z._loi(e), title="Chưa kiểm được người nhận")
	for x in cac:
		d, den, gio = _khoa_dong(x.get("ma"), c.chu), dich.get(x.get("k") if isinstance(x.get("k"), str) else ""), _gio(x.get("hen"))
		doan, loi = T.tach_doan(x.get("chu"))
		if not d or d.trang_thai not in (T.CHO_DUYET, T.DA_DUYET):
			frappe.throw("Có tin đã gửi, đang gửi hoặc đã bỏ. Tải lại màn rồi duyệt lại.")
		if loi or not den or not gio:
			frappe.throw(loi or ("Chọn lại người nhận: không thấy khung chat này trên Pancake." if gio else "Chọn ngày giờ gửi."))
		cu = Z._mo(d.kin, c.chu)
		ba[T.gon_ten(cu.get("nguoi"))] = {"k": den["k"], "ten": den["ten"]}
		ghi[d.name] = {"trang_thai": T.DA_DUYET, "hen": max(gio, nay), "da_bao": 1, "gui_luc": None,
			"kin": Z._dong({"nguoi": cu.get("nguoi"), "k": den["k"], "ten": den["ten"], "ht": den["ma"], "chu": T.ghep_doan(doan)}, c.chu)}
	for ma, cap in ghi.items():
		_luu(ma, cap)
	frappe.db.set_single_value(Z.DT, "danh_ba", Z._dong(ba, c.chu), update_modified=False)
	frappe.db.commit()
	return Z._goi_man(c)


@frappe.whitelist(methods=["POST"])
@Z._kin
def bo(ma=None):
	"""Không gửi tin này nữa. Tin đang gửi dở thì không rút được."""
	c = Z._cd()
	Z._kiem(c)
	d = _khoa_dong(ma, c.chu)
	if not d or d.trang_thai not in (T.CHO_DUYET, T.DA_DUYET, T.CHUA_RO):
		frappe.throw("Tin này đang gửi hoặc đã xong nên không bỏ được. Tải lại màn.")
	_luu(d.name, _het(T.XONG if d.trang_thai == T.CHUA_RO else T.DA_BO))
	frappe.db.commit()
	return Z._goi_man(c)


# ---------------------------------------------------------------- lịch gửi, gọi từ zalo_gd.quet (đã giữ khoá lượt chạy)

def gui_den_gio(c):
	nay = now_datetime()
	for x in frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": T.DANG_GUI, "gui_luc": ["<", add_to_date(nay, minutes=-Z.TREO_GUI)]}, pluck="name", limit_page_length=0):
		_luu(x, {"trang_thai": T.CHUA_RO, "da_bao": 0})
	frappe.db.commit()
	n, han = 0, time.monotonic() + TRAN_GIAY
	for x in frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": T.DA_DUYET, "hen": ["<=", nay]}, pluck="name", order_by="hen asc, creation asc", limit_page_length=0):
		if time.monotonic() > han:
			break
		n += _gui_mot(c, x)
	return n


def _gui_mot(c, ma):
	d = _khoa_dong(ma, c.chu)
	nay = now_datetime()
	# Đọc lại dưới khoá: chủ có thể vừa rút hay vừa dời giờ.
	if not d or d.trang_thai != T.DA_DUYET or get_datetime(d.hen) > nay:
		frappe.db.commit()
		return 0
	nd = Z._mo(d.kin, c.chu)
	doan = T.tach_doan(nd.get("chu"))[0]
	if get_datetime(d.hen) < add_to_date(nay, hours=-QUA_HAN) or not (doan and nd.get("ht")):
		_luu(ma, {"trang_thai": T.CHO_DUYET, "da_bao": 0, "kin": Z._dong(dict(nd, loi="Đã quá giờ hẹn nên chưa gửi. Chọn giờ mới rồi duyệt lại."), c.chu)})
		frappe.db.commit()
		return 0
	tong = len(doan)
	while doan:
		_luu(ma, {"trang_thai": T.DANG_GUI, "gui_luc": now_datetime(), "kin": Z._dong(dict(nd, chu=T.ghep_doan(doan), loi=""), c.chu)})
		frappe.db.commit()
		da = "Đã gửi %d trên %d đoạn. " % (tong - len(doan), tong) if len(doan) < tong else ""
		try:
			Z._dang(c, nd["ht"], doan[0])
		except (PT.LoiMang, PT.LoiMayChu):
			loi = da + "Mất phản hồi từ Pancake nên chưa rõ đoạn đầu dưới đây đã tới chưa. Mở Zalo kiểm lại, còn thiếu thì gửi trên Zalo."
			_luu(ma, {"trang_thai": T.CHUA_RO, "gui_luc": None, "da_bao": 0, "kin": Z._dong(dict(nd, chu=T.ghep_doan(doan), loi=loi), c.chu)})
			frappe.db.commit()
			return 0
		except PT.LoiPancakeTin as e:
			_luu(ma, {"trang_thai": T.CHO_DUYET, "gui_luc": None, "da_bao": 0, "kin": Z._dong(dict(nd, chu=T.ghep_doan(doan), loi=da + Z._loi(e)), c.chu)})
			frappe.db.commit()
			return 0
		doan = doan[1:]
	_luu(ma, _het(T.XONG))
	frappe.db.commit()
	return 1


def bao(c):
	"""Chuông cho chủ: có tin chờ duyệt, hay tin hẹn chưa gửi được. Không ghi nội dung, không ghi người nhận."""
	from vagabond import thong_bao

	if not T.trong_gio(now_datetime()):
		return 0
	cac = frappe.get_all(DT, filters={"chu": c.chu, "trang_thai": ["in", (T.CHO_DUYET, T.CHUA_RO)], "da_bao": 0}, pluck="name", limit_page_length=0)
	if not cac:
		return 0
	for x in cac:
		_luu(x, {"da_bao": 1})
	frappe.db.commit()
	thong_bao.gui(c.chu, "Tin hẹn gửi Zalo", "%d tin cần xem. Mở để duyệt." % len(cac), "/hom-nay-giam-doc", tag="zalo-giam-doc-hen")
	return len(cac)
