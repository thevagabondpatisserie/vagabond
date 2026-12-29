# -*- coding: utf-8 -*-
"""Đơn event, tea break có chi tiết gói (v930). Phần chạm hệ; phép thuần ở don_event_thuan.

Anh Việt chọn hướng A ngày 21/12/2026: lên đơn event trên app, thôi Pancake một mã gói.

Một đơn event là một Hop Dong Ban Hang có ma_event (EV2612-015), trạng thái Đang thực
hiện ngay khi lưu: màn Đơn tiệc / B2B, xuất nguyên liệu gắn dự án và lãi lỗ (tiec.py)
nhận luôn, không phải qua báo giá, ký, đổi trạng thái như hợp đồng.

Đợt 1 KHÔNG ghi sổ, không chạm kho, không chạm tiền: chỉ lưu đơn, lịch sử đổi, báo
bếp. Đề nghị thanh toán, QR, hoá đơn để đợt 2.
"""

import json

import frappe
from frappe.utils import cint, flt, now_datetime, nowdate

from vagabond import don_event_thuan as t

DT = "Hop Dong Ban Hang"

# Ai lên, sửa, huỷ đơn event: Sales và giám đốc (máy chủ chặn thật, màn chỉ ẩn nút).
QUYEN_SUA = {"System Manager", "Sales User", "Sales Manager", "Giám đốc"}
# Ai đồng ý cho khách đổi trong 24 giờ trước giờ giao: bếp trưởng, bếp phó, giám đốc.
QUYEN_BEP_TRUONG = {"System Manager", "Manufacturing Manager", "Bếp phó", "Giám đốc"}


def _vai():
	return set(frappe.get_roles())


def _vai_bo_phan():
	"""Vai của từng bộ phận có phần việc trên đơn event (một nguồn với ma trận Việc cần làm)."""
	from vagabond import viec_can_lam as vcl

	return {t.BP_THU_MUA: set(vcl.VAI_THU_MUA), t.BP_KE_TOAN: set(vcl.VAI_KE_TOAN),
		t.BP_MKT: set(vcl.VAI_MKT) | {"Giám đốc"}}


def _bo_phan_cua(vai=None):
	"""Các bộ phận người này làm phần việc được (Thu mua, Kế toán, Marketing)."""
	vai = _vai() if vai is None else set(vai)
	return [bp for bp, v in _vai_bo_phan().items() if (v | {"System Manager"}) & vai]


def _kiem_xem():
	from vagabond import hop_dong, tiec

	if (hop_dong.QUYEN | QUYEN_BEP_TRUONG) & _vai() or _bo_phan_cua():
		return
	tiec._duoc_xem()


def _kiem_sua():
	if not QUYEN_SUA & _vai():
		frappe.throw("Chỉ Sales và giám đốc lên, sửa đơn event.", frappe.PermissionError)


def _la_bep_truong():
	return bool(QUYEN_BEP_TRUONG & _vai())


def _la_bep():
	"""Người của bếp, kho: bấm Đã xem (Sales bấm thì dấu Bếp đã xem không còn đúng)."""
	from vagabond.xuat_kho import VAI_XUAT

	return bool((set(VAI_XUAT) | QUYEN_BEP_TRUONG) & _vai())


def _json(s, mac_dinh):
	if not s:
		return mac_dinh
	if isinstance(s, (dict, list)):
		return s
	try:
		return json.loads(s)
	except (TypeError, ValueError):
		return mac_dinh


def _ten_ma(ma):
	return (frappe.get_cached_value("Item", ma, "item_name") or ma) if ma else ""


def _mon_cua(doc):
	return [{
		"ma": r.item_code or "", "ten": r.ten or r.item_code or "", "sl": flt(r.sl), "dvt": r.dvt or "",
		"ghi_chu": r.ghi_chu or "", "lam_rieng": cint(r.lam_rieng),
		"mon_goc": r.get("mon_goc") or "", "ty_le": flt(r.get("ty_le")), "hop": r.get("hop") or "",
		"ten_goc": _ten_ma(r.get("mon_goc")), "ten_hop": _ten_ma(r.get("hop")),
		"co": t.ten_co(r.get("ty_le")) if r.get("mon_goc") else "",
	} for r in (doc.get("mon_event") or [])]


def _ban_cua(doc):
	"""Bản đang lưu, cùng dạng dữ liệu màn gửi lên (để so sánh)."""
	return {
		"ten": doc.ten or "", "ngay": str(doc.ngay_su_kien or "")[:10], "gio": doc.gio_giao or "",
		"dia_diem": doc.dia_diem_giao or "", "so_khach": cint(doc.so_khach), "gia_tri": flt(doc.gia_tri),
		"ghi_chu_bep": doc.ghi_chu_bep or "", "mon": _mon_cua(doc),
		"co_in": cint(doc.get("co_in")), "noi_dung_in": doc.get("noi_dung_in") or "",
	}


def _kiem_lam_tu(m, loi):
	"""Dòng làm từ món có sẵn: bánh gốc phải có công thức đang dùng (máy tính nguyên liệu theo nó),
	hộp phải là mã nhóm Bao bì. Kiểm ở cửa ghi duy nhất (sổ mẫu lỗi 12)."""
	from vagabond.de_xuat_cong_thuc import NHOM_BAO_BI
	from vagabond import tru_nvl_cong_thuc as tnv

	if m.get("mon_goc"):
		g = frappe.db.get_value("Item", m["mon_goc"], ["item_name", "disabled"], as_dict=True)
		if not g or cint(g.disabled):
			loi.append("Bánh gốc %s không có hoặc đã ngừng dùng." % m["mon_goc"])
		elif not tnv.bom_cua(m["mon_goc"]):
			loi.append("%s chưa có công thức đang dùng: máy không tính được nguyên liệu. Chọn bánh gốc khác, "
				"hoặc bỏ Làm từ món có sẵn." % (g.item_name or m["mon_goc"]))
		else:
			m["ten_goc"] = g.item_name or m["mon_goc"]
			if not m["ten"]:
				m["ten"] = "%s cỡ %s" % (m["ten_goc"], t.ten_co(m["ty_le"]))
			m["dvt"] = m["dvt"] or "cái"
	if m.get("hop"):
		h = frappe.db.get_value("Item", m["hop"], ["item_name", "disabled", "item_group"], as_dict=True)
		if not h or cint(h.disabled):
			loi.append("Hộp %s không có hoặc đã ngừng dùng." % m["hop"])
		elif h.item_group not in NHOM_BAO_BI:
			loi.append("%s không phải bao bì: chọn hộp trong nhóm Bao bì." % (h.item_name or m["hop"]))
		else:
			m["ten_hop"] = h.item_name or m["hop"]


def _chuan(du_lieu):
	"""Dữ liệu màn gửi lên -> bản sạch đã kiểm, hoặc throw lỗi người đọc được.

	Mã món và mã khách kiểm lại ở đây: đây là cửa ghi duy nhất của đơn event (sổ mẫu lỗi 12)."""
	d = _json(du_lieu, {})
	loi = []
	ten = " ".join(str(d.get("ten") or "").split())
	if not ten:
		loi.append("Thiếu tên event.")
	loai = d.get("loai") or "Teabreak"
	if loai not in t.TEN_LOAI:
		loi.append("Loại đơn không đúng.")
	ngay = str(d.get("ngay") or "")[:10]
	if not t._ngay(ngay):
		loi.append("Thiếu ngày giao.")
	gio = t.chuan_gio(d.get("gio"))
	if gio is None:
		loi.append("Giờ giao ghi dạng 08:00.")
		gio = ""
	so_khach = d.get("so_khach")
	so_khach = cint(so_khach) if so_khach not in (None, "") else 0
	if so_khach < 0:
		loi.append("Số khách không âm.")
	gia = d.get("gia_tri")
	gia = flt(gia) if gia not in (None, "") else 0
	if gia < 0:
		loi.append("Giá gói không âm.")
	mon, loi_mon = t.chuan_dong(d.get("mon"))
	loi += loi_mon
	if not mon and not loi_mon:
		loi.append("Chưa có món nào trong gói.")
	for m in mon:
		if not m["ma"]:
			_kiem_lam_tu(m, loi)
			continue
		it = frappe.db.get_value("Item", m["ma"], ["item_name", "disabled", "is_sales_item", "stock_uom"], as_dict=True)
		if not it:
			loi.append("Mã món %s không có trong danh mục." % m["ma"])
		elif cint(it.disabled) or not cint(it.is_sales_item):
			loi.append("Món %s đã ngừng bán hoặc không phải món bán." % (it.item_name or m["ma"]))
		else:
			m["ten"] = it.item_name or m["ma"]
			m["dvt"] = m["dvt"] or it.stock_uom or ""
	co_in = 1 if cint(d.get("co_in")) else 0
	noi_dung_in = str(d.get("noi_dung_in") or "").strip() if co_in else ""
	if co_in and not noi_dung_in:
		loi.append("Có in logo, thiệp: ghi nội dung in (chữ trên thiệp, logo của ai) để Marketing làm brief.")
	kh = str(d.get("khach_hang") or "").strip()
	ten_kh = " ".join(str(d.get("ten_khach") or "").split())
	sdt = " ".join(str(d.get("sdt_khach") or "").split())
	# v930 (anh Việt 21/12 trên canvas): khách công ty mới ghi tên công ty, mã số thuế ngay trên form.
	ten_cty = " ".join(str(d.get("ten_cty") or "").split())
	mst = t.chuan_mst(d.get("mst"))
	if kh and not frappe.db.exists("Customer", kh):
		loi.append("Khách %s không có trong danh mục khách." % kh)
	if not kh:
		if mst is None:
			loi.append("Mã số thuế phải 10 số (công ty), 12 số (hộ kinh doanh) hoặc 13 số (chi nhánh).")
		elif not mst and not sdt:
			loi.append("Chọn hồ sơ khách, hoặc ghi mã số thuế hay số điện thoại để máy nối hồ sơ khách.")
	if loi:
		frappe.throw("<br>".join(loi), title="Đơn event chưa lưu được")
	if not kh:
		kh = _noi_khach_cty(mst, ten_cty, sdt) if mst else _noi_khach(sdt, ten_kh)
	return {
		"ten": ten, "loai": loai, "ngay": ngay, "gio": gio,
		"dia_diem": " ".join(str(d.get("dia_diem") or "").split()), "so_khach": so_khach, "gia_tri": gia,
		"ghi_chu_bep": str(d.get("ghi_chu_bep") or "").strip(), "mon": mon, "khach_hang": kh,
		"ten_khach": ten_kh, "sdt_khach": sdt, "co_in": co_in, "noi_dung_in": noi_dung_in,
	}


def _noi_khach(sdt, ten):
	"""v930 (anh Việt 21/12 "phải map với thông tin khách trong hệ thống"): đơn chưa chọn hồ sơ khách thì
	nối theo số điện thoại (khách có sẵn theo Contact hay Customer.mobile_no), chưa có thì tạo khách mới,
	cùng một đường với đơn online (nhap_khach.khach_cho_don). Số sai dạng thì chặn, không lưu đơn trôi."""
	from vagabond import nhap_khach

	if not nhap_khach.sdt_chuan(sdt):
		frappe.throw("Số điện thoại %s chưa đúng dạng (10 số, bắt đầu bằng 0). Sửa lại, hoặc chọn hồ sơ khách." % sdt,
			title="Đơn event chưa lưu được")
	kh = nhap_khach.khach_cho_don(sdt, ten, nguon="Đơn event")
	if not kh:
		frappe.throw("Chưa nối được hồ sơ khách theo số %s. Bấm Hồ sơ khách để chọn tay." % sdt, title="Đơn event chưa lưu được")
	return kh


def _noi_khach_cty(mst, ten_cty, sdt):
	"""Khách công ty theo mã số thuế: có sẵn hồ sơ cùng mã thì nối (mã số thuế là một pháp nhân),
	chưa có thì tạo hồ sơ công ty mang mã số thuế và số điện thoại. Cùng phép dò trùng với Báo giá."""
	from vagabond import bao_gia

	trung = [x for x in bao_gia._tim_theo_mst(mst) if not cint(x.get("disabled"))]
	if trung:
		return trung[0]["name"]
	if not ten_cty:
		frappe.throw("Mã số thuế %s chưa có hồ sơ khách. Ghi tên công ty để máy tạo hồ sơ mới." % mst,
			title="Đơn event chưa lưu được")
	nhom = bao_gia.NHOM_KHACH_MOI
	if not frappe.db.exists("Customer Group", nhom):
		nhom = frappe.db.get_value("Customer Group", {"is_group": 0}, "name")
	so = mst if len(mst) != 13 else mst[:10] + "-" + mst[10:]
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": ten_cty, "customer_type": "Company",
		"customer_group": nhom, "tax_id": so, "mobile_no": sdt or None})
	kh.insert(ignore_permissions=True)
	return kh.name


def _ap(doc, b):
	"""Áp bản đơn đã kiểm vào doc. Mọi đường lưu bản mới (Sales lưu thẳng, bếp trưởng duyệt bản xin đổi) đi qua đây,
	nên phép chặn đổi khách khi đơn đã có tiền đặt ở đây (Codex #1002 vòng 2: bản xin đổi chờ bếp)."""
	if not doc.is_new() and (doc.khach_hang or "") != (b["khach_hang"] or ""):
		_chan_doi_khach(doc)
	doc.ten = b["ten"]
	doc.loai = b["loai"]
	doc.ngay_su_kien = b["ngay"]
	doc.gio_giao = b["gio"]
	doc.thoi_gian_giao = b["gio"]
	doc.dia_diem_giao = b["dia_diem"]
	doc.so_khach = b["so_khach"]
	doc.gia_tri = b["gia_tri"]
	doc.ghi_chu_bep = b["ghi_chu_bep"]
	doc.khach_hang = b["khach_hang"] or None
	doc.ten_khach = b["ten_khach"]
	doc.sdt_khach = b["sdt_khach"]
	# Màn Đơn tiệc / B2B đọc ô Mô tả làm thực đơn: giữ một nguồn là bảng món.
	doc.mo_ta = t.mo_ta_thuc_don(b["mon"])
	doc.co_in = cint(b.get("co_in"))
	doc.noi_dung_in = b.get("noi_dung_in") or ""
	doc.set("mon_event", [])
	for m in b["mon"]:
		doc.append("mon_event", {"item_code": m["ma"] or None, "ten": m["ten"], "sl": m["sl"], "dvt": m["dvt"],
			"ghi_chu": m["ghi_chu"], "lam_rieng": m["lam_rieng"], "mon_goc": m.get("mon_goc") or None,
			"ty_le": m.get("ty_le") or 0, "hop": m.get("hop") or None})


def _ghi_lich_su(doc, viec, thay_doi, nguoi=None):
	ls = _json(doc.get("lich_su_event"), [])
	ls.append({"ban": cint(doc.ban_so), "luc": str(now_datetime())[:16], "nguoi": nguoi or frappe.session.user,
		"viec": viec, "thay_doi": thay_doi or []})
	doc.lich_su_event = json.dumps(ls, ensure_ascii=False)


def _ten_nguoi(tk):
	if not tk:
		return ""
	return frappe.db.get_value("User", tk, "full_name") or str(tk).split("@")[0]


def _cho_tin(doc):
	b = _ban_cua(doc)
	b.update({"ma": doc.ma_event, "ban_so": cint(doc.ban_so)})
	return b


def _bao_bep(doc, kieu, thay_doi=None, ma_yc=None):
	"""Tin Zalo cho nhóm Bếp. Lỗi gửi không chặn lưu đơn (đơn đã ở trên app)."""
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	try:
		from vagabond import kenh_zalo
		from vagabond import viec_tu_dong as vtd

		tieu_de, dong = t.tin_bep(_cho_tin(doc), kieu, thay_doi)
		kenh_zalo.bao_hoac_ghi_loi("thong_bao", "san_xuat", tieu_de, dong,
			link=vtd._url("/event-sap-toi?mo=%s" % doc.name),
			khoa=t.khoa_tin_bep(doc.name, kieu, cint(doc.ban_so), ma_yc), nguon=doc.name, ma_tin="bep_event")
	except Exception as e:
		# Deadlock, chờ khoá quá hạn: MariaDB đã rollback cả giao dịch (kể cả đơn vừa lưu),
		# nên phải để lỗi đi lên, không báo lưu thành công (Codex #913 vòng 4).
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "don_event: báo bếp %s" % doc.name)


def _lay_khoa(ten):
	"""Đọc đơn SAU khoá dòng (sổ mẫu lỗi 1): hai người lưu cùng lúc thì người sau chờ."""
	if not ten or not frappe.db.exists(DT, ten):
		frappe.throw("Không thấy đơn event %s." % ten)
	frappe.db.sql("select name from `tabHop Dong Ban Hang` where name=%s for update", ten)
	doc = frappe.get_doc(DT, ten)
	if not doc.get("ma_event"):
		frappe.throw("Đây là hợp đồng, không phải đơn event: sửa ở màn Hợp đồng.")
	return doc


def _tom_tat(doc, hom_nay):
	cho = _json(doc.get("doi_cho_bep"), None)
	r = {
		"name": doc.name, "ma": doc.ma_event, "ten": doc.ten, "loai": doc.loai, "ten_loai": t.TEN_LOAI.get(doc.loai, doc.loai),
		"trang_thai": doc.trang_thai, "ngay": str(doc.ngay_su_kien or "")[:10], "gio": doc.gio_giao or "",
		"dia_diem": doc.dia_diem_giao or "", "so_khach": cint(doc.so_khach), "gia_tri": flt(doc.gia_tri),
		"khach_hang": doc.khach_hang or "", "ten_khach": doc.ten_khach or doc.khach_hang or "",
		"sdt_khach": doc.get("sdt_khach") or "", "ghi_chu_bep": doc.ghi_chu_bep or "",
		"ban_so": cint(doc.ban_so), "bep_xem_ban": cint(doc.bep_xem_ban), "cho_bep": 1 if cho else 0,
		"sales": _ten_nguoi(doc.get("nguoi_sales")), "mon": _mon_cua(doc),
		"co_in": cint(doc.get("co_in")), "noi_dung_in": doc.get("noi_dung_in") or "",
	}
	r["tt"] = t.tt_dong(r, hom_nay)
	return r


# ------------------------------------------------------------ cửa gọi từ app

@frappe.whitelist()
def danh_sach(tu=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("EVT", _kiem_xem)
	return _doc_danh_sach(tu, cong_ty=_cong_ty_doc_them())


@frappe.whitelist()
def danh_sach_evsap(tu=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("EVSAP", _kiem_xem)
	return _doc_danh_sach(tu, cong_ty=_cong_ty_doc_them())


def _doc_danh_sach(tu=None, cong_ty=None):
	"""Mọi đơn event từ 'tu' (mặc định 60 ngày trước) trở đi, không giới hạn số dòng
	(sổ mẫu lỗi 2: không chỉ trang đầu). Lọc chip ở màn, đếm chip khớp số dòng."""
	hom_nay = nowdate()
	tu = str(tu or "")[:10] or str(frappe.utils.add_days(hom_nay, -60))
	ten = frappe.get_all(DT, filters={"ma_event": ["is", "set"], "ngay_su_kien": [">=", tu]},
		pluck="name", order_by="ngay_su_kien asc", limit_page_length=0)
	if cong_ty is not None:
		duoc = set(_ten_doc_event(cong_ty))
		ten = [n for n in ten if n in duoc]
	rows = []
	for n in ten:
		doc = frappe.get_doc(DT, n)
		r = _tom_tat(doc, hom_nay)
		r["so_mon"] = len(r["mon"])
		r["mon_tom_tat"] = t.tom_tat_mon(r["mon"], 4)
		r["doi_chua_xem"] = t.doi_chua_xem(_json(doc.get("lich_su_event"), []), r["bep_xem_ban"])
		r["anh"] = ""
		if cong_ty is not None:
			_che_event(r)
		rows.append(r)
	_gan_anh(rows)
	return {"rows": rows, "dem": t.dem_tt(rows), "hom_nay": hom_nay, "tu": tu,
		"loai": [{"k": k, "ten": v} for k, v in t.LOAI], "tt": _tt_ds(),
		"sua": 1 if QUYEN_SUA & _vai() else 0, "bep_truong": 1 if _la_bep_truong() else 0}


def _tt_ds():
	return [{"k": k, "ten": n, "mau": m} for k, n, m in t.TT_DONG]


def _gan_anh(rows):
	ma = sorted({m["ma"] for r in rows for m in r["mon"] if m.get("ma")})
	if not ma:
		return
	anh = {i.name: i.image for i in frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "image"],
		limit_page_length=0) if i.image}
	for r in rows:
		for m in r["mon"]:
			m["anh"] = anh.get(m.get("ma"), "")
		r["anh"] = next((m["anh"] for m in r["mon"] if m.get("anh")), "")


@frappe.whitelist()
def chi_tiet(ten=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("EVT", _kiem_xem)
	return _doc_chi_tiet(ten, cong_ty=_cong_ty_doc_them())


@frappe.whitelist()
def chi_tiet_evsap(ten=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("EVSAP", _kiem_xem)
	return _doc_chi_tiet(ten, cong_ty=_cong_ty_doc_them())


def _doc_chi_tiet(ten=None, cong_ty=None):
	if cong_ty is not None and ten not in _ten_doc_event(cong_ty):
		frappe.throw("Đơn không thuộc phạm vi đang xem.", frappe.PermissionError)
	if not ten or not frappe.db.exists(DT, ten):
		frappe.throw("Không thấy đơn event %s." % ten)
	doc = frappe.get_doc(DT, ten)
	if not doc.get("ma_event"):
		frappe.throw("Đây là hợp đồng, không phải đơn event.")
	r = _tom_tat(doc, nowdate())
	_gan_anh([r])
	if cong_ty is not None:
		_che_event(r)
		r.update(sua=0, bep=0, bep_truong=0, ke_toan=0, viec=[], bo_phan=[], lich_su=[], cho=None, tt_ds=_tt_ds())
		return r
	ls = _json(doc.get("lich_su_event"), [])
	for x in ls:
		x["ten_nguoi"] = _ten_nguoi(x.get("nguoi"))
	r["doi_chua_xem"] = t.doi_chua_xem(ls, r["bep_xem_ban"])
	r["lich_su"] = list(reversed(ls))
	cho = _json(doc.get("doi_cho_bep"), None)
	if cho:
		cho["ten_nguoi"] = _ten_nguoi(cho.get("nguoi"))
	r["cho"] = cho
	r["khoa_sua"] = 1 if t.da_khoa_sua(r["ngay"], r["gio"], now_datetime()) else 0
	r["sua"] = 1 if (QUYEN_SUA & _vai()) and doc.trang_thai != t.TT_HUY else 0
	r["bep_truong"] = 1 if _la_bep_truong() else 0
	r["bep"] = 1 if _la_bep() else 0
	r["tt_ds"] = _tt_ds()
	r["viec"] = _viec_cua(doc, r)
	r["bo_phan"] = _bo_phan_cua()
	r["brief_in"] = doc.get("brief_in") or ""
	# Kế toán kiểm tên, mã số thuế xuất hoá đơn từ hồ sơ khách (một nguồn với hoá đơn).
	if doc.khach_hang:
		kh = frappe.db.get_value("Customer", doc.khach_hang, ["customer_name", "tax_id"], as_dict=True) or {}
		r["hd_ten"], r["hd_mst"] = kh.get("customer_name") or "", kh.get("tax_id") or ""
	if t.can_thu_mua(r["mon"]):
		r["nhu_cau"] = _nhu_cau(r["mon"])
	r["tien"] = _tien_don(doc)
	from vagabond import thu_tien

	r["ke_toan"] = 1 if thu_tien.la_ke_toan() else 0
	return r


# ------------------------------------------------------------ việc các bộ phận (v1019)

def _brief_cua(doc):
	ma = doc.get("brief_in")
	if not ma or not frappe.db.exists("Vagabond Brief Thiet Ke", ma):
		return {}
	return {"ma": ma, "trang_thai": frappe.db.get_value("Vagabond Brief Thiet Ke", ma, "trang_thai") or ""}


def _viec_cua(doc, r=None):
	"""Khối Việc các bộ phận: một nguồn phép tính là don_event_thuan.viec_bo_phan."""
	r = dict(r or _tom_tat(doc, nowdate()))
	r["cho_ghi_so"] = sum(1 for n in _tien_don(doc)["nap"] if not n["da_ghi"])
	luu = _json(doc.get("viec_bo_phan"), {})
	ra = t.viec_bo_phan(r, luu, _brief_cua(doc))
	for x in ra:
		l = luu.get(x["bp"]) or {}
		if l.get("nguoi"):
			x["nguoi"] = _ten_nguoi(l.get("nguoi"))
			x["luc"] = l.get("luc") or ""
	return ra


def _la_bao_bi(ma_ds):
	"""Hàm mã -> True nếu mã thuộc nhóm Bao bì (một nguồn NHOM_BAO_BI), đọc nhóm một lần cho cả danh sách."""
	from vagabond.de_xuat_cong_thuc import NHOM_BAO_BI

	ma_ds = [m for m in set(ma_ds) if m]
	bb = set(frappe.get_all("Item", filters={"name": ["in", ma_ds or [""]], "item_group": ["in", list(NHOM_BAO_BI)]},
		pluck="name", limit_page_length=0))
	return lambda ma: ma in bb


def _cong_thuc_cua(ma_goc):
	"""Công thức các bánh gốc, đã bỏ dòng bao bì (t.bo_bao_bi): hộp của đơn là hộp Sales chọn trên dòng."""
	from vagabond import tru_nvl_cong_thuc as tnv

	bom = {ma: tnv.bom_cua(ma) for ma in ma_goc}
	la_bb = _la_bao_bi([c for b in bom.values() if b for c, _q in b["tp"]])
	ra = {}
	for ma, b in bom.items():
		if b:
			ra[ma] = (flt(b["sl"]) or 1, [(c, flt(q)) for c, q in t.bo_bao_bi(b["tp"], la_bb)])
	return ra


def _ton(ma):
	"""Tồn thật cộng mọi kho (Bin), theo mã."""
	if not ma:
		return {}
	ra = {}
	for b in frappe.get_all("Bin", filters={"item_code": ["in", list(ma)]}, fields=["item_code", "actual_qty"],
			limit_page_length=0):
		ra[b.item_code] = ra.get(b.item_code, 0) + flt(b.actual_qty)
	return ra


def _nhu_cau(mon):
	"""Nguyên liệu và hộp đơn cần (dòng làm từ món có sẵn, dòng có hộp), kèm tồn và phần thiếu."""
	ct = _cong_thuc_cua({m["mon_goc"] for m in mon if m.get("mon_goc")})
	nvl, hop = t.nhu_cau_don(mon, ct)
	ma = [x[0] for x in nvl + hop]
	ton = _ton(ma)
	tt = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", ma or [""]]},
		fields=["name", "item_name", "stock_uom", "image"], limit_page_length=0)}
	thieu = {x[0] for x in t.thieu_hang(nvl + hop, ton)}

	def dong(ds, loai):
		return [{"ma": c, "ten": (tt.get(c) or {}).get("item_name") or c, "dvt": (tt.get(c) or {}).get("stock_uom") or "",
			"anh": (tt.get(c) or {}).get("image") or "", "can": round(q, 3), "ton": round(ton.get(c, 0), 3),
			"thieu": 1 if c in thieu else 0, "loai": loai} for c, q in ds]
	return dong(hop, "hop") + dong(nvl, "nvl")


@frappe.whitelist(methods=["POST"])
def bo_phan_bam(ten=None, nut=None, ban_so=None):
	"""Bộ phận bấm xong phần việc của mình trên đơn (Đủ hàng, Đã đặt mua phần thiếu, Đã kiểm, Đã cập nhật brief).

	ban_so là bản màn đang xem: đơn vừa đổi bản thì chặn, để không bấm xong cho bản mình chưa đọc (sổ mẫu lỗi 8)."""
	if nut not in t.NUT_BP:
		frappe.throw("Nút không đúng.")
	bp = t.NUT_BP[nut][0]
	if bp not in _bo_phan_cua():
		frappe.throw("Phần việc này của %s." % t.TEN_BP[bp], frappe.PermissionError)
	doc = _lay_khoa(ten)
	if doc.trang_thai == t.TT_HUY:
		frappe.throw("Đơn event %s đã huỷ." % doc.ma_event)
	if ban_so in (None, "") or cint(ban_so) != cint(doc.ban_so):
		frappe.throw("Đơn %s vừa được lưu bản %s. Mở lại đơn để xem phần đổi rồi bấm." % (doc.ma_event, cint(doc.ban_so)))
	r = _tom_tat(doc, nowdate())
	luu = t.bam_xong(_json(doc.get("viec_bo_phan"), {}), r, nut, frappe.session.user, str(now_datetime())[:16])
	frappe.db.set_value(DT, doc.name, "viec_bo_phan", json.dumps(luu, ensure_ascii=False), update_modified=False)
	return _doc_chi_tiet(doc.name)


def _tach_nguon(nguon):
	""""ev:<tên đơn>@<bản>" -> (tên đơn, bản hoặc None). Bản là bản đơn lúc Marketing mở form giao brief."""
	x = str(nguon or "")[3:]
	ten, _s, ban = x.partition("@")
	return ten, (cint(ban) if ban.strip().isdigit() else None)


def brief_cua_viec(nguon):
	"""brief_thiet_ke.tao gọi trước khi tạo brief từ đơn event: khoá đơn, đối bản, rồi đọc brief đã có.

	Codex #1002: form mở từ bản cũ (Sales vừa đổi nội dung in, ngày giao) thì chặn, để brief không mang yêu cầu cũ
	mà vẫn được tính là đã cập nhật. Brief đã duyệt mà khách đổi nội dung in (việc Marketing ra nút Giao brief)
	thì cho giao brief mới thay brief cũ: brief đã duyệt không sửa được nữa."""
	ten, ban = _tach_nguon(nguon)
	if not ten or not frappe.db.exists(DT, ten):
		frappe.throw("Không thấy đơn event %s." % ten)
	doc = _lay_khoa(ten)
	# Huỷ đơn không tăng bản: form mở từ trước vẫn khớp bản, phải chặn riêng (Codex #1012).
	if doc.trang_thai == t.TT_HUY:
		frappe.throw("Đơn event %s đã huỷ, không giao brief nữa." % doc.ma_event, title="Chưa giao brief")
	if ban is not None and ban != cint(doc.ban_so):
		frappe.throw("Đơn %s vừa được lưu bản %s, nội dung in có thể đã đổi. Mở lại đơn rồi bấm Giao brief thiết kế." % (
			doc.ma_event, cint(doc.ban_so)), title="Chưa giao brief")
	mkt = [x for x in _viec_cua(doc) if x["bp"] == t.BP_MKT]
	if mkt and "giao_brief" in mkt[0]["nut"]:
		return ""
	b = _brief_cua(doc)
	return b.get("ma") or ""


def noi_brief(nguon, brief):
	"""Brief in logo, thiệp vừa gửi từ đơn event: nối vào đơn và lưu dấu Marketing lúc giao."""
	ten, _ban = _tach_nguon(nguon)
	if not ten or not frappe.db.exists(DT, ten):
		return
	doc = _lay_khoa(ten)
	luu = t.gan_dau_brief(_json(doc.get("viec_bo_phan"), {}), _tom_tat(doc, nowdate()), frappe.session.user,
		str(now_datetime())[:16])
	frappe.db.set_value(DT, doc.name, {"brief_in": brief, "viec_bo_phan": json.dumps(luu, ensure_ascii=False)},
		update_modified=False)


# ------------------------------------------------------------ tiền của đơn (v1019)
#
# Anh Việt 24/12/2026: "Làm luôn cả tiền. không chỉ chuyển khoản qua QR không mà còn tất cả các phương
# thức thanh toán khác". Không đẻ đường tiền mới, nối ba đường có sẵn:
#   - Đề nghị thanh toán = Phiếu thanh toán hợp đồng (thu_hop_dong): cọc %, toàn bộ, số khác, QR mã đơn,
#     tờ PDF gửi khách. Đơn event là Hop Dong Ban Hang nên dùng nguyên.
#   - Khách chuyển khoản: kế toán ghi ở Sao kê chưa có chứng từ > Ghi là tiền khách trả trước, máy gợi ý
#     phiếu thanh toán theo mã đơn trong nội dung (sao_ke_duyet).
#   - Tiền mặt, quẹt thẻ Payoo, ShinhanBank, chuyển khoản khách gửi ảnh: Sales, thu ngân bấm "Ghi khách đã
#     trả" (màn Nạp tiền trả trước có sẵn, gắn đơn). Phiếu nạp nằm chờ, KẾ TOÁN GHI SỔ là thao tác duyệt.
# Ghi sổ phiếu nạp nào thì phiếu thanh toán của đơn cộng tiền (sao_ke_duyet.khi_ghi_so_phieu_nap).

def _phieu_tt(ten):
	from vagabond import thu_hop_dong as thd

	return frappe.get_all(thd.DT, filters={"hop_dong": ten}, fields=["name", "so_tien", "da_thu", "trang_thai",
		"muc_pt", "ngay_tao", "ngay_thu"], order_by="creation asc", limit_page_length=0)


def _phieu_nap(ds_tt):
	from vagabond.sao_ke_duyet import O_PHIEU_HD
	from vagabond import tra_truoc_khach as ttk

	if not ds_tt:
		return []
	return frappe.get_all("Payment Entry", filters={O_PHIEU_HD: ["in", ds_tt], "docstatus": ["<", 2]},
		fields=["name", "paid_amount", "docstatus", "posting_date", ttk.O_NGUON, "mode_of_payment", O_PHIEU_HD],
		order_by="creation asc", limit_page_length=0)


def _tien_don(doc):
	"""Khối Thanh toán của đơn: một nguồn tính là don_event_thuan.tien_don."""
	from vagabond import thu_hop_dong as thd
	from vagabond import tra_truoc_khach as ttk

	pt = _phieu_tt(doc.name)
	nap = _phieu_nap([p.name for p in pt])
	nhan = {x[0]: x[1] for x in ttk.NGUON_NAP}
	r = t.tien_don(flt(doc.gia_tri), [{"so_tien": flt(p.so_tien), "da_thu": flt(p.da_thu), "huy": p.trang_thai == thd.TT_HUY}
		for p in pt], [{"so_tien": flt(n.paid_amount), "docstatus": cint(n.docstatus)} for n in nap])
	r["phieu"] = [{"ma": p.name, "so_tien": flt(p.so_tien), "da_thu": flt(p.da_thu), "tt": thd.NHAN_TT.get(p.trang_thai, p.trang_thai),
		"xong": 1 if p.trang_thai == thd.TT_DA_THU else 0, "huy": 1 if p.trang_thai == thd.TT_HUY else 0,
		"ngay": str(p.ngay_tao or "")[:10]} for p in pt]
	r["nap"] = [{"ma": n.name, "so_tien": flt(n.paid_amount), "da_ghi": 1 if cint(n.docstatus) == 1 else 0,
		"cach": nhan.get(n.get(ttk.O_NGUON)) or n.mode_of_payment or "", "ngay": str(n.posting_date or "")[:10]} for n in nap]
	r["tra_sau"] = cint(doc.get("tra_sau_hd"))
	return r


def _chan_doi_khach(doc):
	"""Codex #1002: đơn đã có đề nghị thanh toán hoặc khoản khách trả thì không đổi hồ sơ khách. Khoản ứng trước
	trên sổ cái thuộc khách cũ, hoá đơn khách mới không cấn được; đơn sẽ báo đã thu sai người. Đọc sau khoá đơn."""
	td = _tien_don(doc)
	con = [p["ma"] for p in td["phieu"] if not p["huy"]] + [n["ma"] for n in td["nap"]]
	if con:
		frappe.throw("Đơn %s đã có đề nghị thanh toán hoặc khoản khách trả (%s) đứng tên khách cũ. Kế toán huỷ các phiếu "
			"đó trước, rồi mới đổi hồ sơ khách." % (doc.ma_event, ", ".join(con[:4]) + (" ..." if len(con) > 4 else "")),
			title="Chưa đổi khách được")


def phieu_cho_tien(ten, khach, tien):
	"""tra_truoc_khach gọi khi Sales, thu ngân ghi khách đã trả cho đơn event: chọn phiếu thanh toán đang
	chờ của đơn còn chứa được khoản này, không có thì máy lập phiếu đúng số đó. Chặn thu vượt giá gói.
	Đọc sau khoá dòng đơn (sổ mẫu lỗi 1): hai người ghi cùng lúc không cùng lọt qua phép chặn vượt."""
	from vagabond import thu_hop_dong as thd

	doc = _lay_khoa(ten)
	if doc.trang_thai == t.TT_HUY:
		frappe.throw("Đơn event %s đã huỷ, không ghi tiền vào đơn này." % doc.ma_event)
	if (doc.khach_hang or "") != (khach or ""):
		frappe.throw("Khách của phiếu khác khách của đơn %s." % doc.ma_event)
	tien_d = _tien_don(doc)
	ok, ly_do = t.xet_ghi_tien(tien, tien_d)
	if not ok:
		frappe.throw(ly_do, title="Chưa ghi được")
	cho = t.chon_phieu_cho(tien, tien_d["phieu"], _nap_cho_theo_phieu(tien_d))
	if cho:
		return cho
	gt = flt(doc.gia_tri)
	p = thd._lap_phieu(doc, round(tien * 100.0 / gt, 2) if gt else 0, tien, "Máy lập khi ghi khách đã trả cho đơn event.")
	return p.name


def _nap_cho_theo_phieu(tien_d):
	"""Tiền phiếu nạp CHƯA ghi sổ đang gắn từng phiếu thanh toán (chưa cộng vào đã thu)."""
	from vagabond.sao_ke_duyet import O_PHIEU_HD

	ra = {}
	for n in frappe.get_all("Payment Entry", filters={O_PHIEU_HD: ["in", [p["ma"] for p in tien_d["phieu"]] or [""]],
			"docstatus": 0}, fields=[O_PHIEU_HD, "paid_amount"], limit_page_length=0):
		ra[n.get(O_PHIEU_HD)] = ra.get(n.get(O_PHIEU_HD), 0) + flt(n.paid_amount)
	return ra


@frappe.whitelist(methods=["POST"])
def tra_sau(ten=None, bat=None, ban_so=None):
	"""Khách công ty trả sau khi nhận hoá đơn (công nợ): Sales đánh dấu, Kế toán thấy trên đơn."""
	_kiem_sua()
	doc = _lay_khoa(ten)
	if doc.trang_thai == t.TT_HUY:
		frappe.throw("Đơn event %s đã huỷ." % doc.ma_event)
	if ban_so in (None, "") or cint(ban_so) != cint(doc.ban_so):
		frappe.throw("Đơn %s vừa được lưu bản %s. Mở lại đơn rồi bấm." % (doc.ma_event, cint(doc.ban_so)))
	moi = 1 if cint(bat) else 0
	if moi != cint(doc.get("tra_sau_hd")):
		frappe.db.set_value(DT, doc.name, "tra_sau_hd", moi, update_modified=False)
		doc.add_comment("Comment", "Khách trả sau khi nhận hoá đơn" if moi else "Bỏ đánh dấu trả sau hoá đơn")
	return _doc_chi_tiet(doc.name)


@frappe.whitelist()
def tinh_mon(mon_goc=None, ty_le=None, sl=None, hop=None):
	"""Form lên đơn: món làm từ món có sẵn tốn bao nhiêu. Giá vốn một cái = giá vốn công thức bánh gốc
	nhân cỡ cộng giá hộp; giá gợi ý = giá bán lẻ bánh gốc nhân cỡ, làm tròn nghìn. Máy ước, Sales sửa giá gói."""
	_kiem_sua()
	from vagabond import tru_nvl_cong_thuc as tnv
	from vagabond.de_xuat_cong_thuc import _gia_ban

	tl = t.chuan_ty_le(ty_le)
	if not mon_goc or tl is None:
		return {}
	b = tnv.bom_cua(mon_goc)
	if not b:
		return {"loi": "Bánh này chưa có công thức đang dùng, máy chưa tính được nguyên liệu."}
	# Codex #1002: giá vốn tính trên các dòng công thức đã bỏ bao bì (cùng quy tắc nhu cầu, xuất cho event),
	# rồi cộng hộp Sales chọn. Không lấy total_cost của BOM vì nó gồm cả hộp của bánh bán lẻ.
	dong = [(r.item_code, flt(r.stock_qty), flt(r.amount)) for r in frappe.get_all("BOM Item",
		filters={"parent": b["ten"], "parenttype": "BOM"}, fields=["item_code", "stock_qty", "amount"], limit_page_length=0)]
	dong = t.bo_bao_bi(dong, _la_bao_bi([x[0] for x in dong]))
	von = t.von_lam_tu(dong, b["sl"], tl)
	gia_hop = flt(frappe.db.get_value("Item", hop, "valuation_rate")) if hop else 0
	ban = _gia_ban(mon_goc)
	return {"co": t.ten_co(tl), "von_cai": round(von + gia_hop), "von_hop": round(gia_hop),
		"goi_y_cai": int(round(ban * tl / 1000.0)) * 1000 if ban else 0,
		"so_nvl": len(dong), "sl": flt(sl)}


@frappe.whitelist()
def tim_hop(tim=None):
	"""Ô chọn hộp: mã nhóm Bao bì đang dùng, kèm ảnh và tồn."""
	_kiem_sua()
	from vagabond import tim_kiem
	from vagabond.de_xuat_cong_thuc import NHOM_BAO_BI

	loc = {"disabled": 0, "item_group": ["in", list(NHOM_BAO_BI)]}
	q = (tim or "").strip()
	if q:
		loc = tim_kiem.them_loc(loc, "Item", q, ["name", "item_name"])
	ds = frappe.get_all("Item", filters=loc, fields=["name", "item_name", "image", "stock_uom"],
		order_by="item_name asc", limit_page_length=40)
	ton = _ton([x.name for x in ds])
	return [{"ma": x.name, "ten": x.item_name or x.name, "anh": x.image or "", "dvt": x.stock_uom or "",
		"ton": ton.get(x.name, 0)} for x in ds]


def viec(nguoi, vai):
	"""Việc cần làm (loại don_event): đơn event sắp tới còn phần việc của bộ phận người xem.
	Đơn đã qua ngày giao, đã huỷ thì thôi. Quá hạn khi còn dưới 2 ngày tới ngày giao."""
	from vagabond import viec_tu_dong as vtd

	bp = _bo_phan_cua(vai)
	if not bp:
		return []
	hom_nay = nowdate()
	han = str(frappe.utils.add_days(hom_nay, 1))
	ra = []
	for n in frappe.get_all(DT, filters={"ma_event": ["is", "set"], "ngay_su_kien": [">=", hom_nay],
			"trang_thai": ["!=", t.TT_HUY]}, pluck="name", order_by="ngay_su_kien asc", limit_page_length=0):
		doc = frappe.get_doc(DT, n)
		for x in _viec_cua(doc):
			if x["bp"] not in bp or x.get("xong") or x.get("dang"):
				continue
			ngay = str(doc.ngay_su_kien or "")[:10]
			ra.append(vtd.dong_viec("don_event", doc.name, "%s: đơn event" % x["ten"],
				"%s · %s · giao %s · %s" % (doc.ma_event, doc.ten, ngay[8:10] + "/" + ngay[5:7], x["tt"]), ngay, ngay <= han))
	return ra


@frappe.whitelist(methods=["POST"])
def luu(du_lieu=None, ten=None, ban_so=None):
	"""Lên đơn mới, hoặc lưu bản mới khi khách đổi.

	ban_so là bản màn đang sửa: khác bản trên máy chủ thì đơn vừa được lưu ở máy khác,
	chặn để màn cũ không ghi đè màn mới (sổ mẫu lỗi 8). Trong 24 giờ trước giờ giao mà
	người lưu không phải bếp trưởng: bản đổi nằm chờ bếp trưởng đồng ý, đơn giữ nguyên."""
	_kiem_sua()
	b = _chuan(du_lieu)
	if not ten:
		return _tao(b)
	doc = _lay_khoa(ten)
	if doc.trang_thai == t.TT_HUY:
		frappe.throw("Đơn event %s đã huỷ, không sửa được." % doc.ma_event)
	if ban_so in (None, "") or cint(ban_so) != cint(doc.ban_so):
		frappe.throw("Đơn %s vừa được lưu bản %s ở máy khác. Mở lại đơn rồi sửa tiếp." % (doc.ma_event, cint(doc.ban_so)))
	thay_doi = t.so_sanh(_ban_cua(doc), b)
	loai_doi = doc.loai != b["loai"]
	kh_doi = (doc.khach_hang or "") != b["khach_hang"] or (doc.ten_khach or "") != b["ten_khach"] \
		or (doc.get("sdt_khach") or "") != b["sdt_khach"]
	if loai_doi:
		thay_doi.append("Loại %s → %s" % (t.TEN_LOAI.get(doc.loai, doc.loai), t.TEN_LOAI[b["loai"]]))
	if (doc.khach_hang or "") != b["khach_hang"]:
		_chan_doi_khach(doc)
	if not thay_doi and not kh_doi:
		return {"ten": doc.name, "ma": doc.ma_event, "ban_so": cint(doc.ban_so), "khong_doi": 1}
	# Đổi riêng giá gói không đổi việc bếp làm: không cần bếp trưởng, không báo Bếp (Codex #913 vòng 5).
	if t.cho_bep(thay_doi) and not _la_bep_truong() and t.da_khoa_sua(doc.ngay_su_kien, doc.gio_giao, now_datetime()):
		ma_yc = frappe.generate_hash(length=12)
		doc.doi_cho_bep = json.dumps({"du_lieu": b, "thay_doi": thay_doi, "nguoi": frappe.session.user,
			"luc": str(now_datetime())[:16], "ban_goc": cint(doc.ban_so),
			# Mã riêng của lần xin đổi này: bản xin đổi bị thay trong cùng phút vẫn khác mã (Codex #913).
			"ma_yc": ma_yc}, ensure_ascii=False)
		doc.flags.ignore_permissions = True
		doc.flags.don_event = True
		doc.save()
		_bao_bep(doc, "xin_doi", thay_doi, ma_yc=ma_yc)
		return {"ten": doc.name, "ma": doc.ma_event, "ban_so": cint(doc.ban_so), "cho_bep": 1, "thay_doi": thay_doi}
	_ap(doc, b)
	if thay_doi:
		doc.ban_so = cint(doc.ban_so) + 1
		_ghi_lich_su(doc, "%s %s" % (t.VIEC_BAN_MOI, doc.ban_so), thay_doi)
	else:
		_ghi_lich_su(doc, t.VIEC_SUA_KHACH, ["Thông tin người liên hệ"])
	# Bản xin đổi cũ (nếu có) bị bản mới này thay: Sales vừa lưu thẳng được (bếp trưởng, hoặc đã hết khoá).
	doc.doi_cho_bep = None
	doc.flags.ignore_permissions = True
	doc.flags.don_event = True
	doc.save()
	if t.cho_bep(thay_doi):
		_bao_bep(doc, "doi", thay_doi)
	return {"ten": doc.name, "ma": doc.ma_event, "ban_so": cint(doc.ban_so), "thay_doi": thay_doi}


def _tao(b):
	from frappe.model.naming import getseries

	hom_nay = nowdate()
	tien_to = t.tien_to_ma(hom_nay)
	doc = frappe.new_doc(DT)
	_ap(doc, b)
	doc.ma_event = tien_to + getseries(tien_to, t.SO_CHU_SO)
	doc.trang_thai = t.TT_CHAY
	doc.ngay_ky = hom_nay
	doc.ban_so = 1
	doc.bep_xem_ban = 0
	doc.nguoi_sales = frappe.session.user
	_ghi_lich_su(doc, "Lên đơn", [])
	doc.flags.ignore_permissions = True
	doc.flags.don_event = True
	doc.insert()
	_bao_bep(doc, "moi")
	return {"ten": doc.name, "ma": doc.ma_event, "ban_so": 1, "moi": 1}


@frappe.whitelist(methods=["POST"])
def bep_duyet_doi(ten=None, dong_y=None, ban_cho=None):
	"""Bếp trưởng đồng ý hoặc không cho khách đổi sát giờ. ban_cho: mã yêu cầu (ma_yc) của bản
	xin đổi màn đang xem, bắt buộc; bản xin đổi vừa bị thay bằng bản khác thì chặn (bấm nhầm bản)."""
	if not _la_bep_truong():
		frappe.throw("Chỉ bếp trưởng, bếp phó hoặc giám đốc đồng ý đổi sát giờ.", frappe.PermissionError)
	doc = _lay_khoa(ten)
	cho = _json(doc.get("doi_cho_bep"), None)
	if not cho:
		frappe.throw("Đơn %s không còn bản xin đổi nào (đã có người xử lý)." % doc.ma_event)
	if not t.dung_yeu_cau(cho, ban_cho):
		frappe.throw("Sales vừa gửi bản xin đổi khác. Mở lại đơn để xem bản mới.")
	if cint(cho.get("ban_goc")) != cint(doc.ban_so):
		frappe.throw("Đơn đã đổi sang bản %s sau khi xin đổi. Nhờ Sales gửi lại." % cint(doc.ban_so))
	doc.doi_cho_bep = None
	nguoi = cho.get("nguoi")
	if cint(dong_y):
		_ap(doc, cho["du_lieu"])
		doc.ban_so = cint(doc.ban_so) + 1
		_ghi_lich_su(doc, "%s %s (bếp trưởng đồng ý đổi sát giờ)" % (t.VIEC_BAN_MOI, doc.ban_so), cho.get("thay_doi"), nguoi=nguoi)
		# Người đồng ý là bếp: bản này bếp đã xem.
		doc.bep_xem_ban = doc.ban_so
	else:
		_ghi_lich_su(doc, "Bếp trưởng không đồng ý đổi sát giờ", cho.get("thay_doi"), nguoi=frappe.session.user)
	doc.flags.ignore_permissions = True
	doc.flags.don_event = True
	doc.save()
	return _doc_chi_tiet(doc.name)


@frappe.whitelist(methods=["POST"])
def bep_da_xem(ten=None, ban=None):
	"""Bếp bấm Đã xem bản N. Không lùi số, không vượt bản đang có."""
	if not _la_bep():
		frappe.throw("Chỉ người của bếp, kho bấm Đã xem.", frappe.PermissionError)
	doc = _lay_khoa(ten)
	moi = min(cint(ban) or cint(doc.ban_so), cint(doc.ban_so))
	if moi > cint(doc.bep_xem_ban):
		frappe.db.set_value(DT, doc.name, "bep_xem_ban", moi, update_modified=False)
	return {"ten": doc.name, "bep_xem_ban": max(moi, cint(doc.bep_xem_ban))}


@frappe.whitelist(methods=["POST"])
def huy(ten=None, ly_do=None):
	_kiem_sua()
	ly_do = " ".join(str(ly_do or "").split())
	if not ly_do:
		frappe.throw("Ghi lý do huỷ để bếp biết.")
	doc = _lay_khoa(ten)
	if doc.trang_thai == t.TT_HUY:
		return _doc_chi_tiet(doc.name)
	if frappe.db.exists("Stock Entry", {"vgb_hop_dong": doc.name, "docstatus": 1}):
		frappe.throw("Bếp đã xuất nguyên liệu cho đơn này. Báo bếp huỷ phiếu xuất trước, rồi mới huỷ đơn.")
	doc.trang_thai = t.TT_HUY
	doc.doi_cho_bep = None
	_ghi_lich_su(doc, "Huỷ đơn", [ly_do])
	doc.flags.ignore_permissions = True
	doc.flags.don_event = True
	doc.save()
	_bao_bep(doc, "huy")
	return _doc_chi_tiet(doc.name)


# ------------------------------------------------------------ ô chọn có tìm của form

@frappe.whitelist()
def tim_mon(tim=None):
	"""Ô Thêm món có mã: món đang bán, kèm ảnh. MỘT nguồn với ô Thêm món của Chat tư vấn khách
	(hop_thu_don._tim_mon), chỉ khác cửa quyền."""
	_kiem_sua()
	from vagabond import hop_thu_don

	return hop_thu_don._tim_mon(tim, 30)


@frappe.whitelist()
def tim_khach(tim=None):
	"""Ô chọn khách của đơn event: tìm theo tên, mã, mã số thuế, số điện thoại trên cả danh mục
	(không lọc ở máy khách trên tập đã cắt, xem bao_gia.tim_khach)."""
	_kiem_sua()
	from vagabond import tim_kiem

	q = (tim or "").strip()
	truong = ["name", "customer_name", "mobile_no"]
	loc = {"disabled": 0}
	if q:
		loc = tim_kiem.them_loc(loc, "Customer", q, ["name", "customer_name", "tax_id", "mobile_no"])
	return frappe.get_all("Customer", filters=loc, fields=truong,
		order_by="customer_name asc" if q else "modified desc", limit_page_length=40)


def _cong_ty_doc_them():
	from vagabond import hop_dong
	from vagabond.xuat_kho import VAI_XUAT
	if (hop_dong.QUYEN | QUYEN_BEP_TRUONG | set(VAI_XUAT) | {"AP Giám đốc", "Sales User"}) & _vai() or _bo_phan_cua():
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _ten_doc_event(cong_ty):
	"""Đơn chưa có công ty riêng: cần hoá đơn làm căn cứ, không nhận hồ sơ trộn công ty."""
	return [r[0] for r in frappe.db.sql("""select h.name from `tabHop Dong Ban Hang` h
		where ifnull(h.ma_event,'')!=''
		and exists (select 1 from `tabSales Invoice` s where s.custom_hop_dong=h.name and s.company=%s)
		and not exists (select 1 from `tabSales Invoice` s where s.custom_hop_dong=h.name and ifnull(s.company,'')!=%s)
		and not exists (select 1 from `tabPayment Entry` p join `tabVagabond Thu Hop Dong` t
		on t.name=p.vgb_phieu_thu_hd where t.hop_dong=h.name and ifnull(p.company,'')!=%s)""", (cong_ty, cong_ty, cong_ty))]


def _che_event(r):
	an = "Đang ẩn. Chỉ người có vai đọc đơn sự kiện xem được."
	r.update(chi_doc=1, sdt_khach=an, dia_diem=an, ghi_chu_bep="", noi_dung_in="", doi_chua_xem=[])
	for m in r.get("mon", []):
		m["ghi_chu"] = ""


@frappe.whitelist()
def danh_sach_chon():
	"""Bộ chọn phiếu nguyên liệu, không mở hồ sơ khách hoặc lịch sử đơn."""
	_kiem_xem()
	kq = _doc_danh_sach()
	return {"hom_nay": kq["hom_nay"], "rows": [
		{k: r[k] for k in ("name", "ten", "ma", "ngay", "gio", "tt", "so_khach", "mon_tom_tat", "ban_so")}
		for r in kq["rows"]]}


@frappe.whitelist()
def chi_tiet_viec(ten):
	"""Việc bộ phận chỉ mở đơn còn việc thuộc đúng vai đang có."""
	_kiem_xem()
	if ten not in {r["ma"] for r in viec(frappe.session.user, _vai())}:
		frappe.throw("Đơn không thuộc việc đang được giao.", frappe.PermissionError)
	return _doc_chi_tiet(ten)
