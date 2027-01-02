# -*- coding: utf-8 -*-
"""v1343 Món thử của R&D: bếp ghi giấy rồi chụp, máy lấy ảnh ở nhóm Zalo bếp, lưu từng lần thử, soạn phiếu xuất kho NHÁP.

Anh Việt chọn 01/01/2027: "Trước là đọc giấy, lưu từng lần thử, soạn phiếu xuất. Giấy thật đọc đúng rồi mới bật gợi ý lần thử sau."

Đường đi: giay_bep_zalo thấy ảnh có giấy thử món thì gọi `nhan_anh` (chỉ cất ảnh), cùng lượt chạy gọi `doc_cho` đọc kỹ. Tách hai bước
để lỗi ở đây không làm mất số của giấy bếp khác, và ảnh không mất khi máy đọc bận.

- Vagabond Anh Thu: một lô ảnh bếp gửi. Vagabond Lan Thu: một lần thử, tên bản ghi là mã in trên tờ. Món là Vagabond Gia Thu sẵn có.
  Để riêng chứ không làm bảng con của phiếu giá, vì tờ chờ xem lại chưa biết món nào, và ghi vào phiếu giá sẽ đá người đang sửa giá.
- Phiếu xuất luôn là NHÁP, mục đích Mẫu thử R&D. Ghi sổ vẫn là thao tác của quản lý kho ở màn Xuất dùng nội bộ.
- Số trên giấy chưa chắc thì không vào phiếu tới khi có người xác nhận.

v1410 Phiếu mẻ lớn (anh Việt chọn 02/01/2027 "Làm luôn"): R&D chốt Đạt trên tờ thử thì in phiếu đã nhân số cho bếp nướng mẻ lớn. Cùng bảng Lần thử,
cờ me_lon = 1, đánh số riêng, nên giấy gửi về đi chung đường đọc. Mẻ lớn không đổi kết luận của món và không tự soạn phiếu xuất kho."""

import json

import frappe
from frappe.utils import cint, flt, getdate

from vagabond import gia_von_tam as G, thu_mon_thuan as T
from vagabond.danh_ba_o import VAI

DT, DT_ANH, DT_MON = "Vagabond Lan Thu", "Vagabond Anh Thu", G.DT_THU
MUC_DICH = "rnd"
VIEC_AI = "doc_giay_thu"
TRAN_THANG = 400
LO_MOI_LUOT = 1
LAN_THU = 3
KHO_LAB = "Kho Lab - TV"
TRUONG_CHEP = ("nguoi", "cach_lam", "ra_duoc", "bo_di", "nhan_xet", "chot")


def _json(s, mac):
	try:
		v = json.loads(s) if s else mac
	except (TypeError, ValueError):
		return mac
	return v if isinstance(v, type(mac)) else mac


def _ghi(x):
	return json.dumps(x, ensure_ascii=False)


# ---------------------------------------------------------------- quyền

def _vai():
	return set(frappe.get_roles())


def _xem_gia():
	return bool(G.QUYEN_XEM & _vai())


def _kiem_xem():
	"""Cùng một bảng vai với ô Món đang thử ở trang chủ (danh_ba_o.VAI)."""
	from vagabond.quyen_vao import kiem_doc_o

	def cu():
		if not set(VAI["coQuyenMonThu"]) & _vai():
			frappe.throw("Phần này dành cho bếp, R&D và quản lý kho.", frappe.PermissionError)
	kiem_doc_o("MTHU", cu)


def _duoc_sua():
	"""Xác nhận số và xếp tờ: quản lý kho, người lập phiếu giá, người soạn công thức."""
	from vagabond import cong_thuc, xuat_kho

	return xuat_kho.duoc_duyet() or bool((G.QUYEN_CHOT | cong_thuc._vai_soan()) & _vai())


def _kiem_sua():
	_kiem_xem()
	if not _duoc_sua():
		frappe.throw("Chỉ quản lý kho, kế toán giá thành và người soạn công thức được xác nhận tờ thử.", frappe.PermissionError)


# ---------------------------------------------------------------- nhận ảnh từ nhóm Zalo

def ten_dang_thu():
	return frappe.get_all(DT_MON, filters={"da_bo": 0}, pluck="ten_mon", limit_page_length=0)


def nhan_anh(tep, luc):
	"""Cất một lô ảnh giấy thử. tep: [(byte, loại, khoá ảnh)]. Cùng giao dịch với lượt đọc giấy bếp, không commit."""
	d = frappe.get_doc({"doctype": DT_ANH, "luc": luc, "trang_thai": T.ANH_CHO, "so_lan_doc": 0, "anh": "[]"})
	d.insert(ignore_permissions=True)
	anh = []
	for i, (b, _loai, khoa) in enumerate(tep, 1):
		f = frappe.get_doc({"doctype": "File", "file_name": "giay-thu-%s-%d.jpg" % (d.name, i), "content": b, "is_private": 1,
			"attached_to_doctype": DT_ANH, "attached_to_name": d.name})
		f.save(ignore_permissions=True)
		anh.append({"tep": f.name, "khoa": khoa})
	frappe.db.set_value(DT_ANH, d.name, "anh", _ghi(anh), update_modified=False)
	return d.name


def _het_luot():
	k = "vgb:doc_giay_thu:%s" % frappe.utils.nowdate()[:7]
	n = frappe.cache().incrby(k, 1)
	frappe.cache().expire(k, 40 * 86400)
	return int(n or 0) > TRAN_THANG


def _goi_ai(anh):
	import base64

	import requests

	from vagabond import mo_hinh_ai, tro_ly_loi
	from vagabond import doc_so_cong_thuc as dsc

	khoa = dsc._khoa()
	if not khoa:
		raise RuntimeError("Hệ thống chưa bật phần đọc ảnh.")
	noi = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(b).decode()}} for b in anh]
	noi.append({"type": "text", "text": T.HOI % len(anh)})
	r, mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_DOC_ANH,
		lambda m: mo_hinh_ai.than_yeu_cau(m, T.HE_THONG, noi, 6000, 0), 80, viec=VIEC_AI)
	if r.status_code >= 400:
		try:
			than = r.json()
		except Exception:
			than = getattr(r, "text", "")[:2000]
		raise RuntimeError(tro_ly_loi.loi_mo_hinh(r.status_code, than, mo_hinh))
	v = dsc.lay_json(mo_hinh_ai.doc_chu(r.json()))
	if v is None:
		raise RuntimeError("Máy chưa đọc được giấy này.")
	return v


def doc_cho(cac=None):
	"""Đọc các lô ảnh đang chờ. Gọi trong lượt chạy 10 phút của giay_bep_zalo. cac: chỉ các lô này (ca bench)."""
	loc = {"trang_thai": T.ANH_CHO}
	if cac is not None:
		loc["name"] = ["in", cac]
	n = 0
	for ten in frappe.get_all(DT_ANH, filters=loc, pluck="name", order_by="luc asc, creation asc", limit_page_length=LO_MOI_LUOT):
		if _het_luot():
			break
		n += 1
		_doc_mot_lo(ten)
	return n


def _doc_mot_lo(ten):
	try:
		d = frappe.get_doc(DT_ANH, ten)
		cac_anh = _json(d.anh, [])
		tep = [frappe.get_doc("File", x["tep"]).get_content(encodings=[]) for x in cac_anh]
		nay = getdate(d.luc)
		cac_mon = T.bo_phieu_hang(T.doc_tra_loi(_goi_ai(tep), len(tep), nay), ten_dang_thu())
		if not cac_mon:
			raise RuntimeError("Ảnh không có dòng nguyên liệu hay tên món nào đọc được.")
		dung = _Dung()
		lan = [_nhan(m, [cac_anh[i - 1] for i in m["anh"]], dung) for m in cac_mon]
		frappe.db.set_value(DT_ANH, ten, {"trang_thai": T.ANH_XONG, "loi": ""})
		frappe.db.commit()
	except Exception as e:
		frappe.db.rollback()
		if not isinstance(e, RuntimeError):
			frappe.log_error(frappe.get_traceback(), "Món thử: đọc giấy")
		so = cint(frappe.db.get_value(DT_ANH, ten, "so_lan_doc")) + 1
		frappe.db.set_value(DT_ANH, ten, {"so_lan_doc": so, "loi": (str(e) if isinstance(e, RuntimeError) else "Lỗi khi lưu lần thử.")[:300],
			"trang_thai": T.ANH_HONG if so >= LAN_THU else T.ANH_CHO})
		frappe.db.commit()
		return
	for x in dict.fromkeys(lan):
		_soan_rieng(x)


# ---------------------------------------------------------------- xếp giấy vào lần thử

class _Dung:
	"""Tra mã nguyên liệu cho một lượt: một lần đọc bảng ký hiệu viết tắt."""

	def __init__(self):
		from vagabond import doc_so_cong_thuc as dsc, ky_hieu_bep as kh

		self.td = kh.tu_dien_site()
		self.tim = dsc._bo_nho(self.td)
		self.cach = lambda v: kh.cach_cua(self.td, v)

	def dong(self, ds, in_san):
		return [T.dung_dong(d, in_san, self.tim, self.cach, _dvt) for d in ds]


def _dvt(ma):
	return frappe.db.get_value("Item", ma, "stock_uom") or ""


def _khoa(ten, dt=DT):
	"""Khoá dòng rồi mới đọc. None nếu không có."""
	if not ten or not frappe.db.sql("select name from `tab%s` where name = %%s for update" % dt, (ten,)):
		return None
	return frappe.get_doc(dt, ten)


def _so_lan_moi(mon, me_lon=0):
	"""Số lần tiếp theo, tính cả tờ đã in và tờ đã bỏ để không hai tờ nào trùng số. Khoá món trước khi đếm. Mẻ lớn đếm riêng."""
	if not _khoa(mon, DT_MON):
		frappe.throw("Không tìm thấy món thử này.")
	return cint(frappe.db.sql("select max(lan) from `tab%s` where mon = %%s and ifnull(me_lon, 0) = %%s for update" % DT, (mon, me_lon))[0][0]) + 1


def _mon_moi(ten):
	d = frappe.new_doc(DT_MON)
	d.ten_mon = ten
	d.ghi_chu = "Hệ thống tạo từ giấy thử món của bếp."
	d.flags.ignore_permissions = True
	d.insert()
	return d.name


def _kho_theo_o(lay_o):
	"""Kho của ô Lấy ở. Không đánh dấu hay đánh dấu nhiều ô thì rỗng: người chọn, máy không đoán."""
	from vagabond import kho_san_xuat as K

	if len(lay_o) != 1:
		return ""
	kho = KHO_LAB if lay_o[0] == "Lab" else K.ten_kho_cua(lay_o[0], K.NGUYEN_LIEU)
	return kho if kho and _kho_dung(kho) else ""


def _kho_dung(kho):
	k = frappe.db.get_value("Warehouse", kho, ["is_group", "disabled"], as_dict=True)
	return bool(k and not cint(k.is_group) and not cint(k.disabled))


def _nhan(m, anh, dung):
	"""Lưu một món đọc được vào đúng lần thử. Trả tên lần thử."""
	to = _khoa(m["ma_to"]) if T.RE_MA_TO.match(m["ma_to"]) else None
	tin = {"mon": to.mon, "ten_mon": frappe.db.get_value(DT_MON, to.mon, "ten_mon") or to.ten_giay or "", "trang_thai": to.trang_thai, "me_lon": cint(to.me_lon)} if to else None
	cac_mon = frappe.get_all(DT_MON, filters={"da_bo": 0}, fields=["name", "ten_mon"], limit_page_length=0)
	q = T.xep(m, tin, cac_mon, lambda mon: frappe.db.count(DT, {"mon": mon, "ngay": m["ngay"], "trang_thai": T.DA_DOC, "me_lon": 0}))
	if q["viec"] == "to" and to.mon:
		return _dien(to, m, anh, dung)
	if q["viec"] == "to":
		# Mã của một tờ cũng đang chờ xem: gộp vào đó, vẫn để người xem.
		q = {"viec": "cho", "mon": "", "vi_sao": to.vi_sao or "Tờ này chưa rõ món"}
		return _dien(to, m, anh, dung, cho=q["vi_sao"])
	d = frappe.new_doc(DT)
	d.mon = q["mon"]
	if q["viec"] == "mon_moi":
		d.mon = _mon_moi(m["ten"])
	if q["viec"] != "cho":
		d.lan = _so_lan_moi(d.mon)
	elif m["me_lon"] or (tin and tin["me_lon"]):
		d.me_lon = 1  # người xếp tay cũng chỉ được xếp vào một phiếu mẻ lớn
	return _dien(d, m, anh, dung, cho=q["vi_sao"])


def _dien(d, m, anh, dung, cho=""):
	"""Điền số đọc được vào lần thử d (mới, tờ đã in, hoặc gửi lại) rồi lưu."""
	moi = dung.dong(m["dong"], _json(d.in_san, []))
	cu = _json(d.dong, [])
	tt = _phieu_cua(d)
	dong, lech = T.gop(cu, moi, {p for p, t in tt.items() if t == "so"})
	d.dong = _ghi(dong)
	if lech:
		d.lech = "\n".join(dict.fromkeys((d.lech or "").splitlines() + lech))[:2000]
	for k in TRUONG_CHEP:
		if m.get(k):
			d.set(k, m[k])
	d.nem = _ghi(dict(_json(d.nem, {}), **m["nem"]))
	d.ten_giay = m["ten"] or d.ten_giay
	d.ngay = d.ngay if d.trang_thai == T.DA_DOC else m["ngay"]
	if m["lay_o"]:
		d.lay_o = ", ".join(m["lay_o"])
	if not d.kho:
		d.kho = _kho_theo_o(m["lay_o"]) or None
	co = {x["tep"] for x in _json(d.anh, [])}
	d.anh = _ghi(_json(d.anh, []) + [x for x in anh if x["tep"] not in co])
	d.trang_thai = T.CHO_XEM if cho else T.DA_DOC
	d.vi_sao = cho
	return _luu(d)


def _luu(d):
	d.flags.ignore_permissions = True
	d.save()
	return d.name


# ---------------------------------------------------------------- phiếu xuất nháp

def _phieu_cua(d):
	"""{phiếu: "nhap" | "so" | "bo"} các phiếu xuất của lần thử, đọc có khoá vì kho có thể vừa bấm Ghi sổ."""
	ra = {}
	for p in _json(d.phieu, {}):
		r = frappe.db.get_value("Stock Entry", p, ["docstatus", "vgb_huy"], as_dict=True, for_update=True)
		ra[p] = "bo" if not r or r.docstatus == 2 or cint(r.vgb_huy) else ("so" if r.docstatus == 1 else "nhap")
	return ra


def _soan(ten, tay=False):
	"""Đưa các dòng đủ chắc vào phiếu xuất NHÁP của lần thử. Gọi lại bao nhiêu lần cũng ra một kết quả."""
	from vagabond import xuat_noi_bo

	d = _khoa(ten)
	if not d or d.trang_thai != T.DA_DOC or not d.kho:
		return ""
	so, tt = _json(d.phieu, {}), _phieu_cua(d)
	if cint(d.me_lon) and not so and not tay:
		return ""  # bánh mẻ lớn đem bán thì trừ kho khi ghi sản xuất, máy tự soạn nữa là trừ hai lần
	dong, nhap, moi = T.chia_phieu(_json(d.dong, []), tt, tay)
	if moi and not nhap:
		can = T.tong_theo_phieu(dong, "+")
		p = xuat_noi_bo.dung_nhap(d.kho, xuat_noi_bo.muc_dich_theo_ma(MUC_DICH), xuat_noi_bo.bo_phan_goi_y(MUC_DICH),
			"Món thử %s, %s %d, tờ %s" % (frappe.db.get_value(DT_MON, d.mon, "ten_mon"), "mẻ lớn" if cint(d.me_lon) else "lần", d.lan, d.name),
			[{"ma": m, "sl": sl, "them": _o_dvt(m)} for m, sl in can.items()], frappe.db.get_value("Warehouse", d.kho, "company"))
		for x in dong:
			if x["phieu"] == "+":
				x["phieu"] = p.name
		so[p.name] = can
		nhap = p.name
	lech = []
	for p, t in tt.items():
		if t == "nhap":
			can = T.tong_theo_phieu(dong, p)
			if can != so.get(p):
				loi, so[p] = _sua_nhap(p, so.get(p) or {}, can, d.kho)
				lech += loi
	d.dong, d.phieu = _ghi(dong), _ghi(so)
	if lech:
		d.lech = "\n".join(dict.fromkeys((d.lech or "").splitlines() + lech))[:2000]
	_luu(d)
	return nhap


def _o_dvt(ma):
	dvt = _dvt(ma)
	return {"uom": dvt, "stock_uom": dvt, "conversion_factor": 1}


def _sua_nhap(p, cu, can, kho):
	"""Đổi số trên phiếu nháp theo giấy gửi lại. Dòng kho đã tự sửa thì giữ số của kho và nêu ra.
	Trả (câu nêu ra, mốc mới). Dòng bị giữ thì mốc cũng giữ nguyên, không thì lần gửi sau sẽ tưởng kho chưa sửa mà ghi đè."""
	from vagabond import chung_tu

	se, lech, doi, moc = frappe.get_doc("Stock Entry", p), [], False, dict(can)
	mau = se.items[0] if se.items else None
	for ma in dict.fromkeys(list(cu) + list(can)):
		if cu.get(ma) == can.get(ma):
			continue
		r = [x for x in se.items if x.item_code == ma]
		if ma in cu and (len(r) != 1 or abs(flt(r[0].qty) - cu[ma]) > 0.0001):
			lech.append("%s: kho đã sửa trên phiếu %s nên giữ số của kho" % (frappe.db.get_value("Item", ma, "item_name") or ma, p))
			moc[ma] = cu[ma]
			continue
		doi = True
		if ma not in can:
			se.remove(r[0])
		elif r:
			r[0].qty = can[ma]
		else:
			se.append("items", dict(_o_dvt(ma), item_code=ma, qty=can[ma], s_warehouse=kho,
				expense_account=mau.expense_account if mau else None, cost_center=mau.cost_center if mau else None))
	if doi and not se.items:
		chung_tu.danh_dau_huy(frappe.get_doc("Stock Entry", p), "Tờ thử món không còn dòng nào phải xuất kho")
	elif doi:
		se.flags.ignore_permissions = True
		se.save()
	return lech, moc


def _soan_rieng(ten, tay=False):
	"""Soạn phiếu hỏng thì lần thử vẫn còn nguyên, màn nói rõ chưa soạn được và có nút làm lại."""
	dau = len(frappe.local.message_log or [])
	try:
		p = _soan(ten, tay)
		frappe.db.set_value(DT, ten, "loi_phieu", "", update_modified=False)
		frappe.db.commit()
		return p
	except Exception as e:
		frappe.db.rollback()
		frappe.local.message_log = (frappe.local.message_log or [])[:dau]
		frappe.log_error(frappe.get_traceback(), "Món thử: soạn phiếu xuất")
		cau = frappe.utils.strip_html(str(e))[:200] if isinstance(e, frappe.ValidationError) else "Hệ thống bận."
		frappe.db.set_value(DT, ten, "loi_phieu", "Chưa soạn được phiếu xuất. %s" % cau, update_modified=False)
		frappe.db.commit()
		return ""


# ---------------------------------------------------------------- màn

def _tien(cac):
	"""Tiền hàng của các danh sách dòng theo giá hôm nay: [{"tien", "thieu"}]. Chỉ gọi khi người xem được giá."""
	phieu = [{"dong": [{"item_code": x["ma"], "so_luong": x["sl"], "don_gia_tay": 0} for x in ds if x.get("ma") and (x.get("sl") or 0) > 0], "so_ra": 1} for ds in cac]
	return [{"tien": k["tong_me"], "thieu": k["thieu_so"] + sum(1 for x in ds if not x.get("ma") and not x.get("khong_xuat"))}
		for k, ds in zip(G._tinh_cac_phieu(phieu)[0], cac)]


def _gon(r):
	"""Một lần thử cho danh sách."""
	dong = _json(r.dong, [])
	return {"ten": r.name, "lan": r.lan, "ngay": str(r.ngay or ""), "trang_thai": r.trang_thai, "chot": r.chot or "", "nguoi": r.nguoi or "",
		"nem": [{"ten": t, "chon": n[k]} for n in [_json(r.nem, {})] for k, t, _c in T.NEM if n.get(k)], "cach_lam": r.cach_lam or "",
		"nhan_xet": r.nhan_xet or "", "so_dong": len(dong), "cho_xac": sum(1 for x in dong if not T.du_xuat(x) and not x.get("khong_xuat")),
		"phieu": list(_json(r.phieu, {})), "ten_giay": r.ten_giay or "", "vi_sao": r.vi_sao or "",
		"me_lon": cint(r.get("me_lon")), "nhan": flt(r.get("nhan"))}


O_GON = ["name", "mon", "lan", "ngay", "trang_thai", "chot", "nguoi", "nem", "cach_lam", "nhan_xet", "dong", "phieu", "ten_giay", "vi_sao", "creation", "me_lon", "nhan", "ra_duoc", "tu_lan"]
KET_LUAN = ("dang_thu", "chua_thu", "dat", "bo")


@frappe.whitelist()
def ds_mon(tu_khoa="", bat_dau=0, trang_thai="", nhom="", khoang=""):
	"""Danh sách món thử cho ô Món đang thử: cùng phiếu với tab Món thử của Giá vốn tạm tính, nhưng nói về các lần thử.
	Người không có quyền xem giá thì không nhận con số tiền nào."""
	from vagabond import tim_kiem
	from vagabond.bo_loc_luu import tri_sach

	_kiem_xem()
	gia = _xem_gia()
	tu, bd = G.chuan_trang(tu_khoa, bat_dau)
	_tt, nh, kh = G.chuan_loc_thu("", nhom, khoang)
	tt = tri_sach(trang_thai, KET_LUAN)
	loc = [["da_bo", "=", 0]]
	moc = G.moc_khoang(kh, getdate())
	if moc:
		loc.append(["modified", ">=", str(moc)])
	loc = tim_kiem.them_loc(loc, DT_MON, tu, ["name", "ten_mon"])
	ds = frappe.get_all(DT_MON, filters=loc, fields=["name", "ten_mon", "nhom"], order_by="modified desc", limit_page_length=G.TOI_DA_THU + 1)
	vuot, ds = len(ds) > G.TOI_DA_THU, ds[:G.TOI_DA_THU]
	lan, me = {}, {}
	for r in frappe.get_all(DT, filters={"mon": ["in", [d.name for d in ds] or [""]], "trang_thai": T.DA_DOC}, fields=O_GON, order_by="lan asc", limit_page_length=0):
		if r.get("me_lon"):
			me.setdefault(r.mon, []).append(r.tu_lan)
		else:
			lan.setdefault(r.mon, []).append(r)
	tat = []
	for d in ds:
		cac = lan.get(d.name) or []
		tat.append({"name": d.name, "ten_mon": d.ten_mon, "nhom": d.nhom or "", "trang_thai": T.ket_luan(cac), "so_lan": len(cac), "so_me_lon": (me.get(d.name) or []).count(cac[-1].name) if cac else 0,
			"gan": _gon(cac[-1]) if cac else None})
	ra = G.loc_trang_thu(tat, tt, nh, bd)
	if gia:
		co = [p for p in ra["ds"] if p["gan"]]
		for p, t in zip(co, _tien([_json(lan[p["name"]][-1].dong, []) for p in co]) if co else []):
			p["gan"].update(t)
	ra.update({"nhom_ban": G._nhom_ban(), "tu_khoa": tu, "bat_dau": bd, "trang_thai": tt, "nhom": nh, "khoang": kh, "tong": len(tat), "vuot": vuot,
		"xem_gia": gia, "sua_duoc": bool(G.QUYEN_CHOT & _vai()), "he_so": G._he_so_da_luu() if gia else {}, "cho": _dem_cho()})
	return ra


def _dem_cho():
	return frappe.db.count(DT, {"trang_thai": T.CHO_XEM}) + frappe.db.count(DT_ANH, {"trang_thai": T.ANH_HONG})


@frappe.whitelist()
def cac_lan(mon):
	"""Các lần thử của một món, mới trước."""
	_kiem_xem()
	d = frappe.db.get_value(DT_MON, mon, ["name", "ten_mon", "nhom", "da_bo"], as_dict=True)
	if not d:
		frappe.throw("Không tìm thấy món thử này.")
	tat = frappe.get_all(DT, filters={"mon": mon, "trang_thai": ["in", [T.DA_DOC, T.DA_IN]]}, fields=O_GON, order_by="lan desc", limit_page_length=0)
	rows, me = [r for r in tat if not r.me_lon], [r for r in tat if r.me_lon]
	doc = [r for r in rows if r.trang_thai == T.DA_DOC]
	ds = [_gon(r) for r in doc]
	gia = _xem_gia()
	for x, t in zip(ds, _tien([_json(r.dong, []) for r in doc]) if gia and doc else []):
		x.update(t)
	# Chỗ đổi so với lần liền trước, để nhìn một dòng là biết lần này thử gì.
	for i, x in enumerate(ds):
		x["doi"] = T.khac_lan_truoc(_json(doc[i].dong, []), _json(doc[i + 1].dong, [])) if i + 1 < len(doc) else []
	cho = lambda cac: [{"ten": r.name, "lan": r.lan, "ngay": str(getdate(r.creation)), "me_lon": cint(r.me_lon), "nhan": flt(r.nhan), "cu": 1 if r.me_lon and r.tu_lan != nay else 0} for r in cac if r.trang_thai == T.DA_IN]  # noqa: E731
	# Ba mẻ là ba mẻ của công thức đang chốt. R&D thử lại thì mẻ cũ chỉ còn để tra.
	nay = doc[0].name if doc else ""
	kl = T.ket_luan(list(reversed(doc)))
	return {"mon": d.name, "ten_mon": d.ten_mon, "nhom": d.nhom or "", "ket_luan": kl, "ds": ds, "xem_gia": gia, "to_cho": cho(rows),
		"me_lon": [dict(_gon(r), ra_duoc=r.ra_duoc or "", cu=0 if r.tu_lan == nay else 1) for r in me if r.trang_thai == T.DA_DOC],
		"me_da": sum(1 for r in me if r.trang_thai == T.DA_DOC and r.tu_lan == nay), "me_cho": cho(me), "me_du": T.ME_LON_DU,
		"me_trong": sum(1 for x in _san_me_lon(mon, 1)["dong"] if x["can_so"] is None) if kl == "dat" else 0,
		"nhan_san": [{"nhan": k, "ra": T.ra_nhan(doc[0].ra_duoc, k)} for k in T.NHAN_SAN] if kl == "dat" else []}


@frappe.whitelist()
def mot_lan(ten):
	"""Một lần thử: ảnh giấy, từng dòng, nếm, phiếu xuất."""
	_kiem_xem()
	r = frappe.db.get_value(DT, ten, O_GON + ["kho", "lay_o", "ra_duoc", "bo_di", "lech", "loi_phieu", "anh"], as_dict=True)
	if not r:
		frappe.throw("Không tìm thấy lần thử này.")
	dong, ra = _json(r.dong, []), _gon(r)
	phieu = []
	for p in _json(r.phieu, {}):
		s = frappe.db.get_value("Stock Entry", p, ["docstatus", "vgb_huy"], as_dict=True)
		phieu.append({"ten": p, "tt": "bo" if not s or s.docstatus == 2 or cint(s.vgb_huy) else ("so" if s.docstatus == 1 else "nhap")})
	anh_mon = {i.name: i.image or "" for i in frappe.get_all("Item", filters={"name": ["in", [x["ma"] for x in dong if x.get("ma")] or [""]]}, fields=["name", "image"], limit_page_length=0)}
	tt = {p["ten"]: p["tt"] for p in phieu}
	ra.update({"mon": r.mon or "", "ten_mon": frappe.db.get_value(DT_MON, r.mon, "ten_mon") if r.mon else "", "kho": r.kho or "", "lay_o": r.lay_o or "",
		"ra_duoc": r.ra_duoc or "", "bo_di": r.bo_di or "", "lech": [x for x in (r.lech or "").splitlines() if x], "loi_phieu": r.loi_phieu or "",
		"so_anh": len(_json(r.anh, [])), "phieu": phieu, "sua_duoc": _duoc_sua(), "xem_gia": _xem_gia(),
		"dong": [{"i": i, "ten": x["ten"], "viet": x["viet"], "dvt": x["dvt"], "ma": x["ma"], "ten_ma": x["ten_ma"], "sl": x["sl"], "dvt_kho": x["dvt_kho"],
			"du": 1 if T.du_xuat(x) else 0, "khong_xuat": x["khong_xuat"], "nhac": "" if x["xac"] or x["khong_xuat"] else x["nhac"], "chon": x["chon"],
			"anh": anh_mon.get(x["ma"], ""), "phieu": tt.get(x["phieu"] or "", ""), "khoa": 1 if tt.get(x["phieu"] or "") == "so" else 0} for i, x in enumerate(dong)]})
	if ra["xem_gia"]:
		ra.update(_tien([dong])[0])
	return ra


@frappe.whitelist()
def cho_xem():
	"""Giấy máy chưa xếp được vào món nào và ảnh chưa đọc được."""
	_kiem_xem()
	return {"to": [_gon(r) for r in frappe.get_all(DT, filters={"trang_thai": T.CHO_XEM}, fields=O_GON, order_by="creation desc", limit_page_length=0)],
		"anh": [{"ten": r.name, "luc": str(r.luc)[:16], "so_anh": len(_json(r.anh, [])), "loi": r.loi or ""} for r in
			frappe.get_all(DT_ANH, filters={"trang_thai": T.ANH_HONG}, fields=["name", "luc", "anh", "loi"], order_by="luc desc", limit_page_length=0)],
		"mon": frappe.get_all(DT_MON, filters={"da_bo": 0}, fields=["name", "ten_mon"], order_by="modified desc", limit_page_length=0), "sua_duoc": _duoc_sua()}


@frappe.whitelist()
def anh(ma=None, i=None):
	"""Ảnh tờ giấy. ma: lần thử hoặc lô ảnh chưa đọc được."""
	_kiem_xem()
	ma = str(ma or "")
	ds = _json(frappe.db.get_value(DT, ma, "anh") or frappe.db.get_value(DT_ANH, ma, "anh"), [])
	n = cint(i)
	if not 1 <= n <= len(ds):
		frappe.throw("Không còn ảnh này.", frappe.DoesNotExistError)
	b = frappe.get_doc("File", ds[n - 1]["tep"]).get_content(encodings=[])
	frappe.local.response.filename = "giay-thu.jpg"
	frappe.local.response.filecontent = b
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "inline"


def _lay_de_sua(ten, trang_thai=T.DA_DOC):
	_kiem_sua()
	d = _khoa(ten)
	if not d:
		frappe.throw("Không tìm thấy lần thử này.")
	if d.trang_thai != trang_thai:
		frappe.throw("Tờ này vừa được người khác xử lý. Mở lại để xem bản mới.")
	return d


@frappe.whitelist(methods=["POST"])
def xac_dong(ten, i, viet, ma=None, sl=None, khong_xuat=0):
	"""Người xem ảnh rồi xác nhận một dòng: đúng mã, đúng số theo đơn vị kho, hoặc dòng này không lấy từ kho.
	viet: số trên giấy lúc mở màn, lệch là giấy vừa được đọc lại."""
	from vagabond import de_xuat_cong_thuc as dx

	d = _lay_de_sua(ten)
	dong, n = _json(d.dong, []), cint(i)
	if not 0 <= n < len(dong) or str(viet) != str(dong[n]["viet"]):
		frappe.throw("Giấy này vừa được đọc lại. Mở lại để xem số mới.")
	x = dong[n]
	if _phieu_cua(d).get(x["phieu"] or "") == "so":
		frappe.throw("Dòng này đã ghi sổ kho nên không sửa được nữa.")
	if cint(khong_xuat):
		x.update(khong_xuat=1, xac=1)
	else:
		mon = next(iter(dx.ma_trong_nhom([str(ma or "")])), None)
		if not mon:
			frappe.throw("Chọn nguyên liệu hoặc bán thành phẩm trong danh sách.")
		try:
			so = float(sl)
		except (TypeError, ValueError):
			so = 0
		if not 0 < so <= 1000000:
			frappe.throw("Số lượng phải lớn hơn 0.")
		x.update(ma=mon["ma"], ten_ma=mon.get("ten") or mon["ma"], dvt_kho=_dvt(mon["ma"]), sl=round(so, 4), xac=1, khong_xuat=0)
	d.dong = _ghi(dong)
	_luu(d)
	frappe.db.commit()
	_soan_rieng(ten)
	return mot_lan(ten)


@frappe.whitelist()
def tim_ma(tu_khoa):
	"""Tìm nguyên liệu, bán thành phẩm cho dòng chưa rõ mã."""
	from vagabond import doc_so_cong_thuc as dsc

	_kiem_xem()
	tu = str(tu_khoa or "").strip()[:80]
	return [{"ma": u["ma"], "ten": u.get("ten") or u["ma"], "dvt": u.get("dvt") or ""} for u in dsc._ung_vien(tu)[:20]] if len(tu) >= 2 else []


@frappe.whitelist()
def ds_kho():
	from vagabond import xuat_kho

	_kiem_xem()
	return [{"ma": k.name, "ten": k.warehouse_name} for k in xuat_kho._kho_that(xuat_kho._cong_ty())]


@frappe.whitelist(methods=["POST"])
def chon_kho(ten, kho):
	d = _lay_de_sua(ten)
	if not _kho_dung(kho):
		frappe.throw("Kho này không còn dùng.")
	if kho != d.kho:
		if any(t != "bo" for t in _phieu_cua(d).values()):
			frappe.throw("Đã có phiếu xuất ở kho %s. Bỏ phiếu đó trước rồi đổi kho." % d.kho)
		d.kho = kho
		_luu(d)
		frappe.db.commit()
	_soan_rieng(ten, tay=True)
	return mot_lan(ten)


@frappe.whitelist(methods=["POST"])
def soan_lai(ten):
	"""Phiếu đã bị bỏ hoặc lần trước soạn hỏng: người bấm thì soạn lại."""
	_lay_de_sua(ten)
	frappe.db.commit()
	_soan_rieng(ten, tay=True)
	return mot_lan(ten)


@frappe.whitelist(methods=["POST"])
def xep_to(ten, mon=None, ten_moi=None, lan_cu=None):
	"""Tờ Chờ xem lại: vào lần mới của một món, món mới, hoặc là bản chụp lại của lần đã có."""
	d = _lay_de_sua(ten, T.CHO_XEM)
	if lan_cu:
		c = _khoa(lan_cu)
		if not c or c.trang_thai not in (T.DA_DOC, T.DA_IN) or not c.mon:
			frappe.throw("Không tìm thấy lần thử đã chọn.")
		if cint(d.me_lon) and not cint(c.me_lon):
			frappe.throw("Giấy này là phiếu mẻ lớn, số đã nhân lên. Chọn một phiếu mẻ lớn, không phải lần thử.")
		m = {k: d.get(k) for k in TRUONG_CHEP}
		tt = _phieu_cua(c)
		dong, lech = T.gop(_json(c.dong, []), _json(d.dong, []), {p for p, t in tt.items() if t == "so"})
		c.dong, c.nem = _ghi(dong), _ghi(dict(_json(c.nem, {}), **_json(d.nem, {})))
		c.lech = "\n".join(dict.fromkeys((c.lech or "").splitlines() + lech))[:2000]
		for k, v in m.items():
			if v:
				c.set(k, v)
		c.anh = _ghi(_json(c.anh, []) + _json(d.anh, []))
		c.kho, c.lay_o = c.kho or d.kho, c.lay_o or d.lay_o
		c.ngay = c.ngay if c.trang_thai == T.DA_DOC else d.ngay
		c.trang_thai = T.DA_DOC
		_luu(c)
		d.trang_thai, d.vi_sao = T.DA_BO, "Đã gộp vào tờ %s" % c.name
		_luu(d)
		dich = c.name
	elif cint(d.me_lon):
		frappe.throw("Giấy này là phiếu mẻ lớn. Chọn món rồi chọn đúng phiếu mẻ lớn đã in, hoặc bỏ tờ này.")
	else:
		if not mon:
			t = T.ten_mon_sach(ten_moi)
			if not T.khoa_ten(t):
				frappe.throw("Ghi tên món thử.")
			if any(T.khoa_ten(x) == T.khoa_ten(t) for x in ten_dang_thu()):
				frappe.throw("Đã có món thử tên này. Chọn món đó trong danh sách.")
			mon = _mon_moi(t)
		elif cint(frappe.db.get_value(DT_MON, mon, "da_bo")):
			frappe.throw("Món này đã bỏ. Chọn món khác.")
		d.mon, d.lan, d.trang_thai, d.vi_sao = mon, _so_lan_moi(mon), T.DA_DOC, ""
		_luu(d)
		dich = d.name
	frappe.db.commit()
	_soan_rieng(dich)
	return {"ten": dich}


@frappe.whitelist(methods=["POST"])
def bo_to(ten):
	"""Bỏ một tờ: giữ ảnh và số để tra lại, phiếu xuất còn nháp thì bỏ theo. Đã ghi sổ kho thì không bỏ được."""
	from vagabond import chung_tu

	_kiem_sua()
	a = _khoa(ten, DT_ANH)
	if a:
		if a.trang_thai == T.ANH_HONG:
			frappe.db.set_value(DT_ANH, ten, "trang_thai", T.DA_BO)
			frappe.db.commit()
		return {"ok": 1}
	d = _khoa(ten)
	if not d:
		frappe.throw("Không tìm thấy tờ này.")
	tt = _phieu_cua(d)
	if "so" in tt.values():
		frappe.throw("Phiếu xuất của lần thử này đã ghi sổ nên phải giữ lại.")
	for p, t in tt.items():
		if t == "nhap":
			chung_tu.danh_dau_huy(frappe.get_doc("Stock Entry", p), "Bỏ tờ thử món %s" % ten)
	d.trang_thai = T.DA_BO
	_luu(d)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def doc_lai(ten):
	_kiem_sua()
	a = _khoa(ten, DT_ANH)
	if not a or a.trang_thai != T.ANH_HONG:
		frappe.throw("Ảnh này vừa được người khác xử lý. Tải lại danh sách.")
	frappe.db.set_value(DT_ANH, ten, {"trang_thai": T.ANH_CHO, "so_lan_doc": LAN_THU - 1})
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def in_to(mon, in_lai=None):
	"""HTML tờ thử lần tiếp theo. in_lai: mã tờ đã in mà chưa ghi, in lại đúng tờ đó."""
	_kiem_xem()
	if in_lai:
		d = _khoa(in_lai)
		if not d or d.mon != mon or d.trang_thai != T.DA_IN or cint(d.me_lon):
			frappe.throw("Tờ này đã có giấy gửi về. In tờ mới.")
	else:
		lan = _so_lan_moi(mon)
		truoc = frappe.get_all(DT, filters={"mon": mon, "trang_thai": T.DA_DOC, "me_lon": 0}, fields=["dong"], order_by="lan desc", limit_page_length=1)
		dong = T.dong_in(_json(truoc[0].dong, [])) if truoc else T.dong_in(_dong_phieu_gia(mon))
		d = frappe.get_doc({"doctype": DT, "mon": mon, "lan": lan, "trang_thai": T.DA_IN, "in_san": _ghi(dong), "dong": "[]", "anh": "[]", "nem": "{}", "phieu": "{}"})
		_luu(d)
	frappe.db.commit()
	return {"html": T.html_to(d.name, frappe.db.get_value(DT_MON, mon, "ten_mon"), d.lan, _json(d.in_san, [])), "ten": d.name, "lan": d.lan}


def _goc_me_lon(mon):
	"""(mọi tờ đã đọc, các lần thử, lần thử gần nhất). Lần thử gần nhất phải chốt Đạt mới có phiếu mẻ lớn, in mới hay in lại."""
	tat = frappe.get_all(DT, filters={"mon": mon, "trang_thai": T.DA_DOC}, fields=O_GON, order_by="lan asc", limit_page_length=0)
	thu = [r for r in tat if not r.me_lon]
	if T.ket_luan(thu) != "dat":
		frappe.throw("Lần thử gần nhất chưa chốt Đạt. Đánh dấu ô Đạt trên tờ thử, chụp gửi lại nhóm Zalo rồi in phiếu mẻ lớn.")
	return tat, thu, thu[-1]


def _san_me_lon(mon, nhan):
	"""Nội dung in của phiếu mẻ lớn. Mẻ lớn trước của chính lần thử đó mà bếp đã chỉnh số thì theo số đã chỉnh."""
	tat, thu, goc = _goc_me_lon(mon)
	me = [r for r in tat if r.me_lon and r.tu_lan == goc.name]
	return {"nhan": nhan, "tu_lan": goc.lan, "goc": goc.name, "ra": T.ra_nhan(goc.ra_duoc, nhan), "nhan_xet": goc.nhan_xet or "",
		"cach_lam": [("%s %d" % (t, r.lan), r.cach_lam) for t, ds in (("Lần", thu), ("Mẻ lớn", me)) for r in ds if r.cach_lam],
		"dong": T.dong_me_lon(_json(goc.dong, []), nhan, [(_json(r.dong, []), flt(r.nhan)) for r in me])}


@frappe.whitelist(methods=["POST"])
def in_me_lon(mon, nhan=None, in_lai=None):
	"""HTML phiếu mẻ lớn: số của lần thử đã chốt Đạt nhân lên. in_lai: mã phiếu đã in mà chưa có giấy gửi về."""
	_kiem_xem()
	if in_lai:
		d = _khoa(in_lai)
		if not d or d.mon != mon or d.trang_thai != T.DA_IN or not cint(d.me_lon):
			frappe.throw("Phiếu này đã có giấy gửi về. In phiếu mới.")
		if d.tu_lan != _goc_me_lon(mon)[2].name:
			frappe.throw("Phiếu này in theo công thức cũ. Bếp trưởng đã chốt công thức khác, in phiếu mới.")
		san = _json(d.in_goc, {})
	else:
		k = T.chuan_nhan(nhan)
		if not k:
			frappe.throw("Chọn số lần nhân từ mẻ thử, lớn hơn 0 và không quá %d." % T.NHAN_TOI_DA)
		lan = _so_lan_moi(mon, 1)
		san = _san_me_lon(mon, k)
		d = frappe.get_doc({"doctype": DT, "mon": mon, "lan": lan, "me_lon": 1, "nhan": k, "tu_lan": san["goc"], "trang_thai": T.DA_IN, "in_goc": _ghi(san),
			"in_san": _ghi(san["dong"]), "dong": "[]", "anh": "[]", "nem": "{}", "phieu": "{}"})
		_luu(d)
	frappe.db.commit()
	return {"html": T.html_me_lon(d.name, frappe.db.get_value(DT_MON, mon, "ten_mon"), d.lan, san), "ten": d.name, "lan": d.lan}


def _dong_phieu_gia(mon):
	"""Chưa có lần thử nào thì lấy nguyên liệu người đã nhập ở phiếu giá."""
	return [{"ten": r["ten"], "so": r["so_luong"], "dvt": r["dvt"], "ma": r["item_code"] or "", "ten_ma": r["ten"], "dvt_kho": r["dvt"], "chac": 1}
		for r in G._doc_phieu(mon)["dong"] if r["ten"]]
