# -*- coding: utf-8 -*-
"""v1251 Lấy ảnh giấy bếp từ nhóm Zalo của bếp, đọc số sẵn cho màn Kiểm bánh.

Anh Việt 30/12/2026: bếp không muốn đụng tay thêm; anh chọn "Lấy thẳng từ hai nhóm Zalo bếp": "Bếp gửi như đang gửi. Em làm thêm phần
đọc ảnh qua Zalo của anh, chỉ hai nhóm này. Sales xem số rồi bấm Ghi."

KHOÁ RIÊNG TƯ (đây là Zalo cá nhân của giám đốc, xem zalo_gd.py)
1. Chỉ đọc NHÓM chat chủ số Zalo đã tích ở Cài đặt của Tin Zalo. Chưa tích thì không đọc gì. Không nhận chat riêng một người.
2. Chỉ lấy ảnh, không lấy chữ. Ảnh không phải giấy bếp thì không lưu, chỉ nhớ dấu băm để khỏi đọc lại.
3. Ảnh giấy thử món của R&D giữ cùng lần thử (thu_mon.py), người xem được công thức mở được. Ảnh giấy bếp khác lưu trong 14 ngày, chỉ người ghi được Kiểm bánh mở được, qua cửa `anh`. Tên nhóm, mã nhóm lưu dạng mã hoá.
4. Phần này không gửi tin nào.

Không ghi số nào vào bảng. Người xem bấm Ghi thì đi đúng cửa giay_bep_so_banh.ghi."""

import hashlib
import io
import ipaddress
import json
import socket
import time
from urllib.parse import urlparse

import frappe
from frappe.utils import add_days, add_to_date, cint, get_datetime, getdate, now_datetime

from vagabond import giay_bep_so_banh as G, giay_bep_so_banh_thuan as T, pancake_tin as PT, zalo_gd as Z

DT = "Vagabond Giay Bep"
KHOA = "vgb_giay_bep_zalo"
XONG, HONG = "Đã đọc", "Chưa đọc được"
LO_MOI_LUOT = 2
LAN_THU = 3
GIU_NGAY = 14
# Chỉ hỏi tin hai ngày gần đây, giấy cũ hơn thì số đã đếm tay.
LUI = 2 * 86400
BYTE_TAI = 12 * 1024 * 1024


def nhom(c):
	"""Các nhóm chủ đã tích: {k: {ma, ten}}."""
	return {k: v for k, v in Z._mo(c.get("giay_nhom"), c.chu).items() if isinstance(v, dict) and v.get("ma")}


# ---------------------------------------------------------------- chủ số Zalo chọn nhóm

@frappe.whitelist(methods=["POST"])
@Z._kin
def khung():
	"""Danh sách NHÓM chat để chủ chọn nhóm bếp gửi giấy."""
	from vagabond import zalo_gd_hen as H

	c = Z._cd()
	Z._kiem(c)
	try:
		ds, du = H._khung(c, 1)
	except PT.LoiPancakeTin as e:
		frappe.throw(Z._loi(e), title="Chưa đọc được danh sách nhóm")
	dang = nhom(c)
	ra = [{"k": x["k"], "ten": x["ten"], "chon": 1 if x["k"] in dang else 0} for x in ds if cint(x.get("nhom"))]
	co = {x["k"] for x in ra}
	# Nhóm đã chọn mà lượt này Pancake không trả vẫn phải hiện, không thì chủ không bỏ chọn được.
	return {"du": du, "ds": ra + [{"k": k, "ten": v.get("ten") or "Nhóm chat", "chon": 1} for k, v in dang.items() if k not in co]}


@frappe.whitelist(methods=["POST"])
@Z._kin
def luu_nhom(ks=None):
	"""Chủ chọn nhóm. Danh sách trống là thôi đọc. Nhóm mới chọn thì lấy ảnh từ đầu ngày hôm nay."""
	from vagabond import zalo_gd_hen as H

	c = Z._cd()
	Z._kiem(c)
	ks = G._json(ks)
	if not isinstance(ks, list) or not all(isinstance(k, str) for k in ks):
		frappe.throw("Danh sách nhóm chưa đúng. Tải lại màn.")
	cu, moi = nhom(c), {}
	try:
		for k in ks:
			x = cu.get(k) or H._tim_khung(c, k)
			if not x or not (k in cu or cint(x.get("nhom"))):
				frappe.throw("Có nhóm không còn trên Pancake. Mở lại danh sách rồi chọn lại.")
			dau_ngay = int(time.time()) - int((now_datetime() - get_datetime(getdate())).total_seconds())
			moi[k] = {"ma": x["ma"], "ten": x["ten"], "tu": cint(x.get("tu")) or dau_ngay}
	except PT.LoiPancakeTin as e:
		frappe.throw(Z._loi(e), title="Chưa đọc được danh sách nhóm")
	frappe.db.set_single_value(Z.DT, "giay_nhom", Z._dong(moi, c.chu) if moi else "", update_modified=False)
	frappe.db.commit()
	return Z._goi_man(Z._cd())


# ---------------------------------------------------------------- lượt chạy

def quet():
	"""Cron 10 phút. Tờ quá hạn thì lượt nào cũng dọn; chưa chọn nhóm hay đang tắt thì dọn xong là dừng, không đọc chat."""
	if frappe.flags.get("vagabond_kiem_that"):
		return 0
	khoa = ("%s:%s" % (KHOA, frappe.local.site))[:64]
	if not cint((frappe.db.sql("select get_lock(%s, 0)", (khoa,)) or [[0]])[0][0]):
		return 0
	try:
		_don_cu()  # trước mọi điều kiện bật, tắt: tắt đọc nhóm rồi thì ảnh cũ vẫn phải xoá đúng hẹn
		if not cint(frappe.db.get_single_value(Z.DT, "bat")) or not frappe.db.get_single_value(Z.DT, "giay_nhom"):
			return 0
		return _mot_luot()
	finally:
		_doc_giay_thu()
		frappe.db.sql("select release_lock(%s)", (khoa,))


def _doc_giay_thu():
	"""Giấy thử món của R&D đã cất thì đọc kỹ ở bước riêng (thu_mon.py). Tắt đọc nhóm rồi vẫn đọc nốt ảnh đã nhận."""
	from vagabond import thu_mon

	try:
		thu_mon.doc_cho()
	except Exception as e:
		frappe.db.rollback()
		_loi_ghi("đọc được giấy thử món", e)


def _loi_ghi(viec, e):
	from vagabond import loi_gian

	loi_gian.ghi("Giấy bếp qua Zalo: chưa %s" % viec, Z._loi(e) if isinstance(e, PT.LoiPancakeTin) else "Loại lỗi: %s" % type(e).__name__, gio=6, fr=frappe)


def _mot_luot():
	c = Z._cd()
	if not cint(c.bat) or not Z._chu_con_dung(c.chu):
		return 0
	trang, tok, nho = c.trang, Z._tok(c), _nho(c)
	n = 0
	for v in nhom(c).values():
		tu = max(cint(v.get("tu")), int(time.time()) - LUI)
		try:
			ds, _dau = PT._tin_cua(trang, tok, v["ma"], tu)
		except Exception as e:
			frappe.db.rollback()
			_loi_ghi("đọc được nhóm chat", e)
			continue
		anh = [x for x in T.anh_trong_tin(ds, tu) if x["dau"] not in nho["da"]]
		for lo in T.chia_lo(anh, int(time.time() * 1000)):
			if n >= LO_MOI_LUOT:
				return n
			n += 1
			_mot_lo(c, nho, lo)
	return n


def _nho(c):
	d = Z._mo(frappe.db.get_single_value(Z.DT, "giay_nho", cache=False), c.chu)
	return {"da": list(d.get("da") or []), "loi": dict(d.get("loi") or {})}


def _luu_nho(c, nho):
	nho["da"] = nho["da"][-T.SO_NHO:]
	nho["loi"] = {k: v for k, v in nho["loi"].items() if k not in nho["da"]}
	frappe.db.set_single_value(Z.DT, "giay_nho", Z._dong(nho, c.chu), update_modified=False)


def _mot_lo(c, nho, lo):
	k = lo[0]["dau"]
	try:
		_doc_lo(nho, lo)
	except Exception as e:
		frappe.db.rollback()
		_loi_ghi("đọc được ảnh", e)
		nho["loi"][k] = cint(nho["loi"].get(k)) + 1
		if nho["loi"][k] < LAN_THU:
			_luu_nho(c, nho)
			frappe.db.commit()
			return
		_them({"trang_thai": HONG, "so_anh": len(lo)}, lo)
	nho["da"] += [x["dau"] for x in lo]
	_luu_nho(c, nho)
	frappe.db.commit()


def _luc(lo):
	return add_to_date(now_datetime(), seconds=-max(0, int(time.time() - lo[-1]["ms"] / 1000)))


def _them(cap, lo):
	d = frappe.get_doc(dict(cap, doctype=DT, luc=_luc(lo)))
	d.flags.vgb_giay_bep = True
	d.insert(ignore_permissions=True)
	return d


def _doc_lo(nho, lo):
	"""Tải ảnh, đọc số, lưu tờ nào là giấy bếp. Giấy thử món thì cất cho thu_mon đọc kỹ. Ảnh khác không lưu."""
	from vagabond import thu_mon

	tep, moi = [], []
	for x in lo:
		b = _tai(x["url"])
		h = "h:" + hashlib.sha256(b).hexdigest()[:32]
		# Bếp chuyển tiếp cùng ảnh sang nhóm kia: đọc một lần.
		if h in nho["da"] or h in moi:
			continue
		moi.append(h)
		b, loai = _nho_lai(b)
		tep.append((b, loai, "giay:" + h[2:18]))
	if tep:
		banh = _banh()
		if not banh:
			raise ValueError("chưa có bảng bánh")
		v = G._goi_ai(tep, banh)
		thu = T.anh_thu_mon(v, len(tep), thu_mon.ten_dang_thu())
		if thu:
			thu_mon.nhan_anh([tep[i - 1] for i in thu], _luc(lo))
		to = T.to_giay_bep(v, len(tep))
		if to:
			d = _them({"trang_thai": XONG, "banh": json.dumps(banh, ensure_ascii=False), "kq": json.dumps(to, ensure_ascii=False),
				"khoa": json.dumps([k for _b, _l, k in tep]), "xong": "[]"}, lo)
			anh = {}
			for i in sorted({t["anh"] for t in to if t.get("anh")}):
				b, loai, _k = tep[i - 1]
				f = frappe.get_doc({"doctype": "File", "file_name": "giay-bep-%s-%d.jpg" % (d.name, i), "content": b, "is_private": 1,
					"attached_to_doctype": DT, "attached_to_name": d.name})
				f.save(ignore_permissions=True)
				anh[str(i)] = f.name
			frappe.db.set_value(DT, d.name, {"anh": json.dumps(anh), "so_anh": len(anh)}, update_modified=False)
	nho["da"] += moi


def _banh():
	"""Bánh để AI ghép tên: bảng BTP và bảng Kiểm bánh từ hôm nay trở đi."""
	ten = {d.ma_hang: d.ten_banh or d.ma_hang for d in frappe.get_single("BTP Banh O").dong if d.ma_hang}
	for i in range(3):
		ma = "KB-%s" % getdate(add_days(getdate(), i))
		if frappe.db.exists("Kiem Banh Ngay", ma):
			ten.update({d.ma_hang: d.ten_banh or d.ma_hang for d in frappe.get_doc("Kiem Banh Ngay", ma).dong if d.ma_hang})
	return [{"ma": m, "ten": ten[m]} for m in sorted(ten)]


def _duong_sach(url):
	"""Địa chỉ ảnh do Pancake trả: chỉ https tới máy chủ công khai, không để kéo máy chủ của tiệm gọi vào mạng trong."""
	u = urlparse(str(url or ""))
	if u.scheme != "https" or not u.hostname or u.port not in (None, 443):
		raise ValueError("địa chỉ ảnh lạ")
	for x in socket.getaddrinfo(u.hostname, 443, proto=socket.IPPROTO_TCP):
		if not ipaddress.ip_address(x[4][0]).is_global:
			raise ValueError("địa chỉ ảnh lạ")
	return u.geturl()


def _tai(url):
	import requests

	han = time.monotonic() + 30
	with requests.get(_duong_sach(url), timeout=(5, 15), stream=True, allow_redirects=False) as r:
		if r.status_code != 200:
			raise ValueError("ảnh trả %s" % r.status_code)
		ra = b""
		for m in r.iter_content(65536):
			ra += m
			if len(ra) > BYTE_TAI or time.monotonic() > han:
				raise ValueError("ảnh quá nặng")
	return ra


def _nho_lai(b):
	"""Ảnh về JPEG cạnh dài tối đa 2200, xoay đúng chiều, bỏ thông tin máy chụp."""
	from PIL import Image, ImageOps

	with Image.open(io.BytesIO(b)) as g:
		a = ImageOps.exif_transpose(g).convert("RGB")
	a.thumbnail((2200, 2200))
	ra = io.BytesIO()
	a.save(ra, "JPEG", quality=85)
	return ra.getvalue(), "image/jpeg"


def _don_cu(cac=None):
	"""Xoá tờ quá 14 ngày cùng ảnh. `cac`: chỉ các tờ này (ca bench không đụng tờ thật)."""
	loc = {"luc": ["<", add_to_date(now_datetime(), days=-GIU_NGAY)]}
	if cac is not None:
		loc["name"] = ["in", cac]
	for ten in frappe.get_all(DT, filters=loc, pluck="name", limit_page_length=20):
		for f in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": ten}, pluck="name", limit_page_length=0):
			frappe.delete_doc("File", f, ignore_permissions=True, force=True)
		frappe.db.delete(DT, {"name": ten})
	frappe.db.commit()


# ---------------------------------------------------------------- màn Kiểm bánh

def _duoc():
	"""Sales ghi được cả BTP sẵn đọc từ giấy trong nhóm: anh Việt chọn "Sales xem số rồi bấm Ghi" để bếp khỏi đụng tay."""
	d = G._duoc()
	return {"sx": d["sx"], "btp": 1 if d["btp"] or d["sx"] else 0}


def _kiem_xem():
	d = _duoc()
	if not (d["sx"] or d["btp"]):
		frappe.throw("Phần này dành cho Bếp và Sales.", frappe.PermissionError)
	return d


@frappe.whitelist(methods=["POST"])
def cho(ngay=None):
	"""Số đọc từ giấy trong nhóm bếp còn chờ ghi cho bảng `ngay`. Không ghi gì."""
	duoc = _kiem_xem()
	ngay, nay = getdate(ngay), getdate()
	G._bang(ngay)
	cac = []
	for r in frappe.get_all(DT, filters={"luc": [">=", add_days(nay, -T.GIAY_LUI)]}, fields=["name", "luc", "trang_thai", "so_anh", "banh", "kq", "khoa", "xong"],
			order_by="luc asc, creation asc", limit_page_length=0):
		cac.append({"ten": r.name, "luc": getdate(r.luc), "hong": cint(r.so_anh) if r.trang_thai == HONG else 0, "banh": G._json(r.banh or "[]"),
			"to": G._json(r.kq or "[]"), "khoa": G._json(r.khoa or "[]"), "xong": G._json(r.xong or "[]")})
	kq = T.gop_giay(cac, ngay, nay)
	dong, du = G._soat(kq, ngay, nay, duoc)
	return {"ngay": str(ngay), "dong": dong, "la": kq["la"], "khac": 0, "du": du, "hong": kq["hong"]}


@frappe.whitelist()
def anh(ma=None, i=None):
	"""Ảnh tờ giấy để người xem so số."""
	_kiem_xem()
	ten = (G._json(frappe.db.get_value(DT, str(ma or ""), "anh") or "{}") or {}).get(str(cint(i)))
	if not ten:
		frappe.throw("Không còn ảnh này.", frappe.DoesNotExistError)
	b = frappe.get_doc("File", ten).get_content(encodings=[])
	frappe.local.response.filename = "giay-bep.jpg"
	frappe.local.response.filecontent = b
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "inline"


# ---------------------------------------------------------------- cho giay_bep_so_banh.ghi

def co_phieu(x):
	"""Dòng BTP này có thật trên một tờ hệ thống đã đọc từ nhóm bếp không: đúng tờ, đúng ảnh, đúng bánh."""
	for r in frappe.get_all(DT, filters={"name": ["in", x["phieu"]], "trang_thai": XONG}, fields=["banh", "kq", "khoa", "luc"], limit_page_length=0) if x["phieu"] else []:
		kq = T.ghep({"to": G._json(r.kq or "[]")}, G._json(r.banh or "[]"), G._json(r.khoa or "[]"), getdate(r.luc), getdate(r.luc))
		if any(y["o"] == "btp" and y["ma"] == x["ma"] and y["khoa"] == x["khoa"] for y in kq["dong"]):
			return True
	return False


def danh_dau(ds):
	"""Các dòng đã ghi thì không hiện lại, kể cả khi sau đó người sửa số trên bảng. Cùng giao dịch với lượt ghi."""
	theo = {}
	for x in ds:
		for p in x["phieu"]:
			theo.setdefault(p, set()).add(T.khoa_dong(x))
	for p in sorted(theo):
		r = frappe.db.sql("select xong from `tab%s` where name = %%s for update" % DT, (p,))
		if r:
			frappe.db.set_value(DT, p, "xong", json.dumps(sorted(set(G._json(r[0][0] or "[]")) | theo[p])), update_modified=False)
