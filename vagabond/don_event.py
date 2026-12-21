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


def _kiem_xem():
	from vagabond import hop_dong, tiec

	if (hop_dong.QUYEN | QUYEN_BEP_TRUONG) & _vai():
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


def _mon_cua(doc):
	return [{
		"ma": r.item_code or "", "ten": r.ten or r.item_code or "", "sl": flt(r.sl), "dvt": r.dvt or "",
		"ghi_chu": r.ghi_chu or "", "lam_rieng": cint(r.lam_rieng),
	} for r in (doc.get("mon_event") or [])]


def _ban_cua(doc):
	"""Bản đang lưu, cùng dạng dữ liệu màn gửi lên (để so sánh)."""
	return {
		"ten": doc.ten or "", "ngay": str(doc.ngay_su_kien or "")[:10], "gio": doc.gio_giao or "",
		"dia_diem": doc.dia_diem_giao or "", "so_khach": cint(doc.so_khach), "gia_tri": flt(doc.gia_tri),
		"ghi_chu_bep": doc.ghi_chu_bep or "", "mon": _mon_cua(doc),
	}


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
			continue
		it = frappe.db.get_value("Item", m["ma"], ["item_name", "disabled", "is_sales_item", "stock_uom"], as_dict=True)
		if not it:
			loi.append("Mã món %s không có trong danh mục." % m["ma"])
		elif cint(it.disabled) or not cint(it.is_sales_item):
			loi.append("Món %s đã ngừng bán hoặc không phải món bán." % (it.item_name or m["ma"]))
		else:
			m["ten"] = it.item_name or m["ma"]
			m["dvt"] = m["dvt"] or it.stock_uom or ""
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
		"ten_khach": ten_kh, "sdt_khach": sdt,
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
	doc.set("mon_event", [])
	for m in b["mon"]:
		doc.append("mon_event", {"item_code": m["ma"] or None, "ten": m["ten"], "sl": m["sl"], "dvt": m["dvt"],
			"ghi_chu": m["ghi_chu"], "lam_rieng": m["lam_rieng"]})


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
	}
	r["tt"] = t.tt_dong(r, hom_nay)
	return r


# ------------------------------------------------------------ cửa gọi từ app

@frappe.whitelist()
def danh_sach(tu=None):
	"""Mọi đơn event từ 'tu' (mặc định 60 ngày trước) trở đi, không giới hạn số dòng
	(sổ mẫu lỗi 2: không chỉ trang đầu). Lọc chip ở màn, đếm chip khớp số dòng."""
	_kiem_xem()
	hom_nay = nowdate()
	tu = str(tu or "")[:10] or str(frappe.utils.add_days(hom_nay, -60))
	ten = frappe.get_all(DT, filters={"ma_event": ["is", "set"], "ngay_su_kien": [">=", tu]},
		pluck="name", order_by="ngay_su_kien asc", limit_page_length=0)
	rows = []
	for n in ten:
		doc = frappe.get_doc(DT, n)
		r = _tom_tat(doc, hom_nay)
		r["so_mon"] = len(r["mon"])
		r["mon_tom_tat"] = t.tom_tat_mon(r["mon"], 4)
		r["doi_chua_xem"] = t.doi_chua_xem(_json(doc.get("lich_su_event"), []), r["bep_xem_ban"])
		r["anh"] = ""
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
	_kiem_xem()
	if not ten or not frappe.db.exists(DT, ten):
		frappe.throw("Không thấy đơn event %s." % ten)
	doc = frappe.get_doc(DT, ten)
	if not doc.get("ma_event"):
		frappe.throw("Đây là hợp đồng, không phải đơn event.")
	r = _tom_tat(doc, nowdate())
	_gan_anh([r])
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
	return r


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
	return chi_tiet(doc.name)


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
		return chi_tiet(doc.name)
	if frappe.db.exists("Stock Entry", {"vgb_hop_dong": doc.name, "docstatus": 1}):
		frappe.throw("Bếp đã xuất nguyên liệu cho đơn này. Báo bếp huỷ phiếu xuất trước, rồi mới huỷ đơn.")
	doc.trang_thai = t.TT_HUY
	doc.doi_cho_bep = None
	_ghi_lich_su(doc, "Huỷ đơn", [ly_do])
	doc.flags.ignore_permissions = True
	doc.flags.don_event = True
	doc.save()
	_bao_bep(doc, "huy")
	return chi_tiet(doc.name)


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
