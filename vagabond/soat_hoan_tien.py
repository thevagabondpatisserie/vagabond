# -*- coding: utf-8 -*-
"""v1239 Soát phiếu hoàn tiền: phần chạm hệ. Phép xếp ở soat_hoan_tien_thuan.py.

CHỈ ĐỌC, trừ một việc: lúc Sales gửi phiếu, đoạn chat tìm được chép thành một ảnh riêng tư đính vào chính phiếu đó
(dinh_chat). Không ghi sổ, không đổi trạng thái phiếu, không chặn gửi (anh Việt chọn 30/12/2026).

Tìm chat theo thứ tự: đơn lên từ Madeleine; không có thì số điện thoại và hồ sơ khách trên đơn. Chat Zalo riêng của
nhân viên không bao giờ được chép hay nhắc tới ở đây."""

import hashlib
import json
import re

import frappe
from frappe.utils import add_days, cint, flt, get_datetime, now_datetime

from vagabond import soat_hoan_tien_thuan as t

DT_DON = "Vagabond Don Hop Thu"
NGAY_CHAT = 45
NGAY_TRUNG = 60
SO_TIN = 400
MOI_LUOT = 5


# ---------------------------------------------------------------- tiền thẻ, tiền mặt (hoan_tien.nguon_tien gọi)

VENDOR_THE = ("Shinhan POS", "Payoo")
NGAY_HOAN_THE = 60


def dong_the(si, cong_ty=None):
	"""Dòng báo cáo máy cà thẻ của một hoá đơn: dòng đã nối, cộng dòng hoàn cùng mã chuẩn chi chưa nối vào đâu.
	Bỏ dòng "Nối theo tiền" (hệ thống mới đoán, Kế toán chưa xác nhận), dòng đã thay, tệp bị từ chối."""
	from vagabond.doi_soat_vendor import DT_DONG, DT_NGUON
	from vagabond.hoan_tien import dong_hieu_luc

	if not frappe.db.exists("DocType", DT_DONG):
		return []
	truong = ["name", "ma_tham_chieu", "tien_hang", "loai", "ngay", "trang_thai_khop", "nguon", "vendor"]
	chung = {"vendor": ["in", list(VENDOR_THE)]}
	if cong_ty is not None:
		chung["company"] = cong_ty
	ds = frappe.get_all(DT_DONG, filters=dict(chung, sales_invoice=si.name, loai=["in", ["ban", "hoan"]],
		trang_thai_khop=["in", ["Đã nối", "Lệch tiền"]]), fields=truong, limit_page_length=0)
	for d in [x for x in ds if x.loai == "ban" and x.ma_tham_chieu]:
		co = {x.name for x in ds}
		ds += [x for x in frappe.get_all(DT_DONG, filters=dict(chung, vendor=d.vendor, loai="hoan", ma_tham_chieu=d.ma_tham_chieu,
			sales_invoice=["is", "not set"], ngay=["between", [d.ngay, add_days(d.ngay, NGAY_HOAN_THE)]]), fields=truong, limit_page_length=0) if x.name not in co]
	nguon = sorted({str(x.nguon) for x in ds if x.nguon})
	tu_choi = frappe.get_all(DT_NGUON, filters={"name": ["in", nguon], "duong_vao": "Từ chối"}, pluck="name", limit_page_length=0) if nguon else []
	return dong_hieu_luc(ds, tu_choi)


def _hd_chung_the(si, dong):
	"""Tiền các hoá đơn KHÁC còn hiệu lực trả chung lần quẹt này (cùng mã chuẩn chi, cùng phương thức thẻ, lệch tối đa 3 ngày)."""
	from vagabond.doi_soat_vendor import PT_THEO_KIEU
	from vagabond.thanh_toan_nhieu import BANG, DT_DONG as DT_TT

	pt = tuple(PT_THEO_KIEU["shinhan"]) + tuple(PT_THEO_KIEU["payoo"])
	ra = {}
	for d in dong:
		if d.loai != "ban" or not d.ma_tham_chieu:
			continue
		gan = {"docstatus": 1, "is_return": 0, "name": ["!=", si.name], "posting_date": ["between", [add_days(d.ngay, -3), add_days(d.ngay, 3)]]}
		if frappe.get_meta("Sales Invoice").has_field("vgb_huy"):
			gan["vgb_huy"] = 0
		con = {x.parent: x.so_tien for x in frappe.get_all(DT_TT, filters={"parenttype": "Sales Invoice", "parentfield": BANG, "pt": ["in", pt],
			"ma_tham_chieu": d.ma_tham_chieu, "parent": ["!=", si.name]}, fields=["parent", "so_tien"], limit_page_length=0)}
		for r in frappe.get_all("Sales Invoice", filters=dict(gan, vgb_ma_tham_chieu=d.ma_tham_chieu, vgb_pt_thanh_toan=["in", pt]),
			fields=["name", "grand_total"], limit_page_length=0):
			ra[r.name] = flt(con.get(r.name) or r.grand_total)
		if con:
			for n in frappe.get_all("Sales Invoice", filters=dict(gan, name=["in", list(con)]), pluck="name", limit_page_length=0):
				ra[n] = flt(con[n])
	return sum(ra.values())


def tien_the(si, cong_ty=None):
	try:
		dong = dong_the(si, cong_ty)
		return t.tien_the_cua_don(dong, _hd_chung_the(si, dong)) if dong else 0.0
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc bao cao may ca the")
		return 0.0


def tien_mat(si, da_thay):
	from vagabond.thanh_toan_nhieu import dong_cua

	return t.tien_mat_quay(si.get("vgb_pt_thanh_toan"), dong_cua(si.name), si.get("grand_total"), da_thay)


# ---------------------------------------------------------------- tìm chat

def _cac_ma(d, si):
	from vagabond.doi_soat_khop import cac_dang_so_don

	goc = [d.get("ma_don_pancake")] + ([si.get("custom_pancake_id"), si.get("custom_pancake_display_id")] if si else [])
	return sorted({y for x in goc if str(x or "").strip() for y in [str(x).strip()] + cac_dang_so_don(x)})


def _doc_duoc(cac_ht):
	"""MỘT cửa cho mọi đường tìm: bỏ chat Zalo riêng của nhân viên và nhóm chat (tin trong nhóm không phải lời của khách này)."""
	from vagabond import chat_rieng
	from vagabond import hop_thu_khach as H
	from vagabond.pancake_tin_thuan import la_nhom

	cac_ht = list(dict.fromkeys(x for x in cac_ht if x))
	if not cac_ht:
		return []
	co = {x.name for x in frappe.get_all(H.DT_HT, filters={"name": ["in", cac_ht]}, fields=["name", "kenh", "ma_khach_kenh"], limit_page_length=0)
		if x.kenh != chat_rieng.RIENG and not la_nhom(x.ma_khach_kenh)}
	return [x for x in cac_ht if x in co]


def _hoi_thoai(d, si, khach):
	"""Các khung chat của khách trên phiếu. Trả [] khi không có, hoặc chỉ có chat Zalo riêng, nhóm chat."""
	from vagabond import chat_rieng, gop_kenh
	from vagabond import hop_thu_khach as H
	from vagabond.khach_hang import la_khach_gop

	ma, ra = _cac_ma(d, si), []
	if ma:
		for o in ("don_pancake", "ma_don"):
			ra += frappe.get_all(DT_DON, filters={o: ["in", ma], "hoi_thoai": ["is", "set"]}, pluck="hoi_thoai", limit_page_length=0)
	if ra:
		return _doc_duoc([x for h in _doc_duoc(ra) for x in gop_kenh.nhom_cua(h)])
	loc = {"kenh": ["!=", chat_rieng.RIENG]}
	so = {re.sub(r"\D", "", str(x or ""))[-9:] for x in (d.get("sdt"), (khach or {}).get("sdt"))}
	for s in sorted(x for x in so if len(x) == 9):
		ra += frappe.get_all(H.DT_HT, filters=dict(loc, sdt=["like", "%" + s]), pluck="name", order_by="tin_cuoi_luc desc", limit_page_length=0)
	ma_kh = {x for x in (d.get("khach"), si.get("vgb_khach_no") if si else "") if x and not la_khach_gop(x)}
	if ma_kh:
		ra += frappe.get_all(H.DT_HT, filters=dict(loc, khach=["in", list(ma_kh)]), pluck="name", order_by="tin_cuoi_luc desc", limit_page_length=0)
	return _doc_duoc(ra)


def _tins(cac_ht, tu, den):
	"""Tin của các khung chat, cũ trước, đúng dạng phép thuần đọc. Câu nháp và câu gửi lỗi khách chưa nhận thì không phải bằng chứng."""
	from vagabond import hop_thu_khach as H

	if not cac_ht:
		return []
	ds = frappe.get_all(H.DT_TIN, filters=[["hoi_thoai", "in", cac_ht], ["chieu", "in", ["Vào", "Ra"]], ["trang_thai", "not in", ["Lỗi", "Chờ duyệt", "Đã bỏ"]],
		["luc", ">=", tu], ["luc", "<=", den]], fields=["name", "chieu", "loai", "noi_dung", "tep", "luc"], order_by="luc desc, creation desc", limit_page_length=SO_TIN)
	return [{"ma": x.name, "khach": 1 if x.chieu == "Vào" else 0, "loai": x.loai or "Chữ", "chu": x.noi_dung or "",
		"tep": x.tep if x.loai == "Ảnh" and str(x.tep or "").startswith("https://") else "",
		"luc": get_datetime(x.luc).strftime("%H:%M %d/%m")} for x in reversed(ds)]


# ---------------------------------------------------------------- đọc phiếu

def _trung(d):
	"""Phiếu hoàn khác còn hiệu lực: cùng đơn, hoặc cùng tài khoản và cùng số tiền trong 60 ngày."""
	from vagabond.hoan_tien import DT

	chung, ra = {"name": ["!=", d.name], "trang_thai": ["!=", "Da huy"]}, {}
	for o in ("hoa_don", "ma_don_pancake"):
		if d.get(o):
			for r in frappe.get_all(DT, filters=dict(chung, **{o: d.get(o)}), fields=["name", "so_tien"], limit_page_length=0):
				ra[r.name] = dict(r, cung_don=1)
	if d.get("so_tk"):
		moc = d.get("creation") or now_datetime()
		for r in frappe.get_all(DT, filters=dict(chung, so_tk=d.so_tk, so_tien=d.so_tien, creation=["between", [add_days(moc, -NGAY_TRUNG), add_days(moc, NGAY_TRUNG)]]),
			fields=["name", "so_tien"], limit_page_length=0):
			ra.setdefault(r.name, dict(r, cung_don=0))
	return sorted(ra.values(), key=lambda r: (-r["cung_don"], r["name"]))


def _da_tra(d, ten_khach):
	"""Tài khoản này đã nhận tiền hoàn thật của chính khách này: cùng hồ sơ khách (không phải khách lẻ dùng chung) hoặc cùng số điện thoại."""
	from vagabond.hoan_tien import DT, cung_khach
	from vagabond.khach_hang import la_khach_gop

	if not d.get("so_tk"):
		return False
	return any((r.khach == d.khach and not la_khach_gop(r.khach)) or cung_khach(r.sdt, d.sdt)
		for r in frappe.get_all(DT, filters={"so_tk": d.so_tk, "name": ["!=", d.name], "da_doi_soat": 1, "trang_thai": ["!=", "Da huy"]},
			fields=["khach", "sdt"], limit_page_length=0))


def _doc(d):
	"""(kết quả soát, đoạn chat) của một phiếu."""
	from vagabond import hoan_tien as ht
	from vagabond.huy_don import _tra_nh

	loai = str(d.get("loai_hoan") or "").strip()
	si = frappe.get_doc("Sales Invoice", d.hoa_don) if d.get("hoa_don") else None
	tong, nguon, ngay = 0.0, {}, d.get("creation") or now_datetime()
	if si:
		khach, tong, ngay = ht._khach_tren_don(si.name, si.customer), flt(si.grand_total), si.posting_date
		nguon = ht.nguon_tien(si, d.get("don_tra_tien") or "")
		nhan = sum(nguon.values())
	else:
		from vagabond.don_huy import DT as DH

		r = frappe.db.get_value(DH, {"ma_don": str(d.get("ma_don_pancake") or "").strip()}, ["ten_khach", "sdt", "tong_don", "da_nhan"], as_dict=True) or {}
		khach, tong, nhan = {"ten": r.get("ten_khach"), "sdt": r.get("sdt")}, flt(r.get("tong_don")), flt(r.get("da_nhan"))
	tins = _tins(_hoi_thoai(d, si, khach), add_days(ngay, -NGAY_CHAT), now_datetime())
	doan = t.tim_doan(tins, d.so_tien)
	kq, so = t.so_tai_khoan(d.get("so_tk"), tins, _tra_nh())
	x = {"loai": loai, "so_tien": flt(d.so_tien), "tong": tong, "nhan": nhan, "nguon": nguon, "so_tk": d.get("so_tk"),
		"chat": {"co": bool(tins), "y": doan["y"], "so": doan["so"], "luc": doan["luc"]},
		"tk": {"kq": kq, "so": so, "da_tra": _da_tra(d, khach), "ten": t.cung_ten(d.get("ten_tk"), khach.get("ten"))}, "trung": _trung(d)}
	return t.soat(x), doan["doan"]


def _cho_chi(ho_so):
	from vagabond.hoan_tien import DT

	d = frappe.get_doc(DT, ho_so) if ho_so and frappe.db.exists(DT, ho_so) else None
	return d if d and d.trang_thai == "Cho chi" and not cint(d.da_doi_soat) else None


# ---------------------------------------------------------------- cửa của app

@frappe.whitelist()
def mot(ho_so=None):
	"""Kết quả soát một phiếu đang chờ chi, kèm đoạn chat. Phiếu đã chi hay đã từ chối thì row rỗng."""
	from vagabond.ban_hang import _kiem_quyen_ban
	from vagabond.hoan_tien import _cong_ty_doc
	from vagabond.quyen_vao import kiem_doc_o

	kiem_doc_o("HT", _kiem_quyen_ban)
	# Người chỉ được thêm ô để xem (số tài khoản đã che) không nhận kết quả soát, vì có đoạn chat của khách.
	d = _cho_chi(ho_so) if _cong_ty_doc() is None else None
	if not d:
		return {"row": None}
	kq, doan = _doc(d)
	return {"row": dict(kq, ma=d.name, doan=[{k: x[k] for k in ("khach", "loai", "chu", "tep", "luc", "dam")} for x in doan])}


@frappe.whitelist()
def nhieu(ds=None):
	"""Kết quả gọn cho danh sách, tối đa 5 phiếu một lượt để màn không chờ. Phiếu đọc hỏng thì bỏ qua, danh sách vẫn mở."""
	from vagabond.ban_hang import _kiem_quyen_ban
	from vagabond.hoan_tien import _cong_ty_doc
	from vagabond.quyen_vao import kiem_doc_o

	kiem_doc_o("HT", _kiem_quyen_ban)
	if _cong_ty_doc() is not None:
		return {"ds": {}}
	ds = json.loads(ds) if isinstance(ds, str) else (ds or [])
	ra = {}
	for ma in list(dict.fromkeys(str(x) for x in ds))[:MOI_LUOT]:
		try:
			d = _cho_chi(ma)
			if d:
				kq = _doc(d)[0]
				ra[ma] = {"muc": kq["muc"], "cau": t.cau_ngan(kq)}
		except Exception as e:
			from vagabond.loi_csdl import chet_giao_dich

			if chet_giao_dich(e):
				raise
			frappe.log_error(frappe.get_traceback(), "soat_hoan_tien: soat danh sach")
	return {"ds": ra}


# ---------------------------------------------------------------- lúc Sales gửi phiếu

def dinh_chat(d, doan):
	"""Chép đoạn chat thành ảnh riêng tư đính vào phiếu, để căn cứ còn nguyên khi chat trôi đi. Cùng đoạn thì không đính hai lần."""
	from vagabond import anh_bang
	from vagabond.hoan_tien import DT, DAU_ANH_CHAT

	if not doan:
		return 0
	ten = DAU_ANH_CHAT + "%s-%s.png" % (d.name, hashlib.sha256(json.dumps([x["ma"] for x in doan]).encode()).hexdigest()[:10])
	if frappe.db.exists("File", {"attached_to_doctype": DT, "attached_to_name": d.name, "file_name": ten}):
		return 0
	anh = anh_bang.ve_doan_chat("Khung chat phiếu %s" % d.name, "Hệ thống chép từ Madeleine lúc %s" % now_datetime().strftime("%H:%M %d/%m/%Y"),
		[{"khach": x["khach"], "luc": x["luc"], "chu": x["chu"] if x["loai"] == "Chữ" else "[%s]" % x["loai"]} for x in doan])
	f = frappe.get_doc({"doctype": "File", "file_name": ten, "is_private": 1, "content": anh, "attached_to_doctype": DT, "attached_to_name": d.name})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	return 1


def luc_gui(ho_so):
	"""Gọi sau khi phiếu đã lập: đính đoạn chat, trả một câu kết quả cho tin báo Kế toán. Hỏng thì trả rỗng, phiếu vẫn gửi được."""
	from vagabond.loi_csdl import chet_giao_dich

	try:
		d = _cho_chi(ho_so)
		if not d:
			return ""
		kq, doan = _doc(d)
		try:
			dinh_chat(d, doan)
		except Exception as e:
			if chet_giao_dich(e):
				raise
			frappe.log_error(frappe.get_traceback(), "soat_hoan_tien: dinh doan chat")
		return t.cau_ngan(kq)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "soat_hoan_tien: soat luc gui")
		return ""
